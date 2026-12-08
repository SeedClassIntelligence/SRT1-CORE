import json
import tempfile
import unittest
from pathlib import Path

from unittest.mock import Mock, patch

from srt1_platform.assistant_adapters import (
    AssistantAdapterRegistry,
    AnthropicAssistantAdapter,
    CustomHTTPAssistantAdapter,
    FileHandoffAssistantAdapter,
    GeminiAssistantAdapter,
    OpenAICompatibleAssistantAdapter,
    WorkCellExecutionRequest,
)
from srt1_platform.execution_bridge import DispatchMethod, SCIADispatchBridge


class ExecutionBridgeCoreTests(unittest.TestCase):
    def test_dispatch_seed_file_based_records_active_dispatch(self):
        with tempfile.TemporaryDirectory() as repo:
            bridge = SCIADispatchBridge(repo_path=repo)
            bridge.configure(dispatch_methods=[DispatchMethod.FILE_BASED])
            bridge.set_callbacks(get_file_hashes=lambda: [("app.py", "hash1")])

            result = bridge.dispatch_seed("seed_1", "Improve app", blueprint="Do it safely")

            self.assertTrue(result["dispatched"])
            self.assertIn(DispatchMethod.FILE_BASED, result["methods"])
            self.assertIn("seed_1", bridge._active_dispatches)
            self.assertEqual(bridge._file_snapshots["seed_1"], {"app.py": "hash1"})

            pending = Path(repo) / ".srt1" / "pending_seed.md"
            self.assertTrue(pending.exists())
            self.assertIn("Improve app", pending.read_text(encoding="utf-8"))

    def test_handle_completion_preserves_dispatch_info_without_verification_owner(self):
        with tempfile.TemporaryDirectory() as repo:
            bridge = SCIADispatchBridge(repo_path=repo)
            bridge._active_dispatches["seed_1"] = {
                "intent": "Improve app",
                "methods": [DispatchMethod.FILE_BASED],
            }

            bridge._handle_completion(
                seed_id="seed_1",
                method="manual",
                files_modified=["app.py"],
                summary="Done",
            )

            completion_path = Path(repo) / ".srt1" / "completed_seeds" / "seed_1_completed.json"
            completion = json.loads(completion_path.read_text(encoding="utf-8"))

            self.assertEqual(completion["seed_id"], "seed_1")
            self.assertEqual(completion["dispatch_info"]["intent"], "Improve app")
            self.assertNotIn("verification", completion)

    def test_bridge_webhook_reports_proposal_not_seed_acceptance(self):
        with tempfile.TemporaryDirectory() as repo:
            bridge = SCIADispatchBridge(repo_path=repo)
            bridge.webhook_url = "http://127.0.0.1/notification"
            with patch("urllib.request.urlopen", return_value=Mock()) as send:
                bridge._handle_completion("seed_1", ["app.py"], "Ready", "manual")
            payload = json.loads(send.call_args.args[0].data)
            self.assertEqual(payload["event"], "seed_completion_proposed")

    def test_codex_assistant_adapter_writes_bounded_workcell_handoff(self):
        with tempfile.TemporaryDirectory() as repo:
            workcell_package = Path(repo) / ".srt1" / "workcells" / "seed_1"
            workcell_package.mkdir(parents=True)
            bridge = SCIADispatchBridge(repo_path=repo)
            bridge.configure(
                dispatch_methods=[DispatchMethod.ASSISTANT_ADAPTER],
                assistant_adapters=[{"type": "codex"}],
            )

            result = bridge.dispatch_seed(
                "seed_1",
                "Improve app.py only",
                blueprint="Change app.py safely",
                blueprint_meta={
                    "workcell_package_path": str(workcell_package),
                    "allowed_paths": ["app.py"],
                    "restricted_paths": [".git/", "private/"],
                },
            )

            adapter_result = result["methods"][DispatchMethod.ASSISTANT_ADAPTER]
            self.assertTrue(adapter_result["success"])
            codex = adapter_result["adapters"]["codex"]
            self.assertEqual(codex["status"], "dispatched")

            request_path = Path(codex["request_path"])
            instruction_path = Path(codex["instruction_path"])
            self.assertTrue(request_path.exists())
            self.assertTrue(instruction_path.exists())

            payload = json.loads(request_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["seed_id"], "seed_1")
            self.assertEqual(payload["workcell_package_path"], str(workcell_package))
            self.assertEqual(payload["allowed_paths"], ["app.py"])
            self.assertTrue(payload["contract"]["must_stay_inside_allowed_paths"])

            instructions = instruction_path.read_text(encoding="utf-8")
            self.assertIn("SRT-1 Codex WorkCell Handoff", instructions)
            self.assertIn("Improve app.py only", instructions)
            self.assertIn("app.py", instructions)

    def test_workcell_dispatch_adapter_override_does_not_mutate_global_adapters(self):
        with tempfile.TemporaryDirectory() as repo:
            bridge = SCIADispatchBridge(repo_path=repo)
            bridge.configure(dispatch_methods=[DispatchMethod.FILE_BASED], assistant_adapters=[])

            result = bridge.dispatch_seed(
                "seed_per_workcell",
                "Update app.py",
                blueprint_meta={"allowed_paths": ["app.py"]},
                execution_context={"allowed_paths": ["app.py"]},
                assistant_adapters=[{"type": "file_context", "name": "workcell_assistant"}],
            )

            self.assertIn(DispatchMethod.ASSISTANT_ADAPTER, result["methods"])
            self.assertEqual(
                result["methods"][DispatchMethod.ASSISTANT_ADAPTER]["adapters"]["workcell_assistant"]["status"],
                "dispatched",
            )
            self.assertEqual(bridge.assistant_adapters, [])

    def test_unknown_assistant_adapter_fails_closed(self):
        with tempfile.TemporaryDirectory() as repo:
            bridge = SCIADispatchBridge(repo_path=repo)
            bridge.configure(
                dispatch_methods=[DispatchMethod.ASSISTANT_ADAPTER],
                assistant_adapters=[{"type": "mystery_model"}],
            )

            result = bridge.dispatch_seed("seed_1", "Improve app", blueprint_meta={"allowed_paths": ["app.py"]})

            adapter_result = result["methods"][DispatchMethod.ASSISTANT_ADAPTER]
            self.assertFalse(adapter_result["success"])
            self.assertEqual(adapter_result["adapters"]["mystery_model"]["status"], "degraded")


    def test_assistant_adapter_dispatch_without_allowed_paths_fails_closed(self):
        with tempfile.TemporaryDirectory() as repo:
            bridge = SCIADispatchBridge(repo_path=repo)
            bridge.configure(
                dispatch_methods=[DispatchMethod.ASSISTANT_ADAPTER],
                assistant_adapters=[{"type": "codex"}],
            )

            result = bridge.dispatch_seed("seed_no_scope", "Improve app")

        adapter_result = result["methods"][DispatchMethod.ASSISTANT_ADAPTER]
        self.assertFalse(adapter_result["success"])
        self.assertIn("allowed paths", adapter_result["error"])
    def test_file_handoff_does_not_persist_transient_credentials(self):
        with tempfile.TemporaryDirectory() as repo:
            request = WorkCellExecutionRequest(
                seed_id="seed_secure",
                intent="Use assistant safely",
                srt1_dir=str(Path(repo) / ".srt1"),
                transient_credentials={"openai": "sk-test-secret"},
            )

            result = FileHandoffAssistantAdapter().dispatch(request)

            self.assertEqual(result.status, "dispatched")
            payload = Path(result.request_path).read_text(encoding="utf-8")
            instructions = Path(result.instruction_path).read_text(encoding="utf-8")
            self.assertNotIn("sk-test-secret", payload)
            self.assertNotIn("transient_credentials", payload)
            self.assertNotIn("sk-test-secret", instructions)

    def test_custom_http_uses_transient_credential_without_serializing_it(self):
        captured = {}

        class FakeResponse:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def read(self):
                return b'{"ok": true}'

        def fake_urlopen(request, timeout=0):
            captured["authorization"] = request.get_header("Authorization")
            captured["credential_mode"] = request.get_header("X-srt1-credential-mode")
            captured["credential_provider"] = request.get_header("X-srt1-credential-provider")
            captured["body"] = request.data.decode("utf-8")
            return FakeResponse()

        request = WorkCellExecutionRequest(
            seed_id="seed_http",
            intent="Dispatch through local adapter",
            metadata={"credential_provider": "openai"},
            transient_credentials={"openai": "sk-test-secret"},
        )

        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            result = CustomHTTPAssistantAdapter(
                endpoint="http://127.0.0.1:9999/workcell"
            ).dispatch(request)

        self.assertEqual(result.status, "dispatched")
        self.assertEqual(captured["authorization"], "Bearer sk-test-secret")
        self.assertEqual(captured["credential_mode"], "session")
        self.assertEqual(captured["credential_provider"], "openai")
        self.assertNotIn("sk-test-secret", captured["body"])
        self.assertNotIn("transient_credentials", captured["body"])


    def test_openai_compatible_provider_uses_transient_key_without_serializing_it(self):
        captured = {}

        class FakeResponse:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def read(self):
                return b'{"choices":[{"message":{"content":"proposed change"}}]}'

        def fake_urlopen(request, timeout=0):
            captured["authorization"] = request.get_header("Authorization")
            captured["credential_mode"] = request.get_header("X-srt1-credential-mode")
            captured["credential_provider"] = request.get_header("X-srt1-credential-provider")
            captured["body"] = request.data.decode("utf-8")
            return FakeResponse()

        request = WorkCellExecutionRequest(
            seed_id="seed_provider",
            intent="Improve app safely",
            blueprint="Use WorkCell only",
            allowed_paths=["app.py"],
            restricted_paths=[".git/"],
            metadata={
                "write_validation_endpoint": "/api/v1/workcells/seed_provider/validate-writes",
                "runtime_control_endpoints": {"cancel": "/api/v1/workcells/seed_provider/cancel"},
            },
            transient_credentials={"openai": "sk-test-secret"},
        )

        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            result = OpenAICompatibleAssistantAdapter(
                provider="openai",
                endpoint="https://api.openai.test/v1/chat/completions",
                model="test-model",
            ).dispatch(request)

        self.assertEqual(result.status, "dispatched")
        self.assertEqual(captured["authorization"], "Bearer sk-test-secret")
        self.assertEqual(captured["credential_mode"], "session")
        self.assertEqual(captured["credential_provider"], "openai")
        self.assertIn("app.py", captured["body"])
        self.assertIn("validate-writes", captured["body"])
        self.assertIn("runtime_ack_endpoint", captured["body"])
        self.assertIn("proposed_changes", captured["body"])
        self.assertIn("new_content", captured["body"])
        self.assertIn("must_respect_pause_stop_cancel", captured["body"])
        self.assertNotIn("sk-test-secret", captured["body"])
        self.assertFalse(result.response["secret_persisted"])

    def test_provider_project_conversation_is_grounded_and_has_no_write_contract(self):
        captured = {}

        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, exc_type, exc, tb): return False
            def read(self):
                return b'{"choices":[{"message":{"content":"{\\"message\\":\\"Grounded answer\\"}"}}]}'

        def fake_urlopen(request, timeout=0):
            captured["body"] = request.data.decode("utf-8")
            return FakeResponse()

        request = WorkCellExecutionRequest(
            seed_id="project_conversation",
            intent="What is this project designed to do?",
            blueprint='{"synopsis":"Known repository evidence"}',
            allowed_paths=["__conversation_only_no_write_scope__"],
            restricted_paths=["*"],
            metadata={"conversation_only": True, "conversation_history": []},
            transient_credentials={"together": "session-secret"},
        )
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            result = OpenAICompatibleAssistantAdapter(
                provider="together", endpoint="https://api.together.test/v1/chat/completions", model="test-model"
            ).dispatch(request)

        self.assertEqual(result.status, "dispatched")
        self.assertIn("Known repository evidence", captured["body"])
        self.assertIn("discussion_only", captured["body"])
        self.assertIn("must_not_write_files", captured["body"])
        self.assertIn("plain-spoken project partner", captured["body"])
        self.assertIn("Do not sound like a backend audit report", captured["body"])
        self.assertIn("avoid_repeating_prior_answers", captured["body"])
        self.assertIn("Do not volunteer duplicate-function or test-detail findings", captured["body"])
        self.assertNotIn("proposed_changes", captured["body"])
        self.assertNotIn("session-secret", captured["body"])
        self.assertNotIn("sk-test-secret", captured["body"])
        self.assertFalse(result.response["secret_persisted"])

    def test_provider_registry_returns_sanitized_degraded_result_on_runtime_failure(self):
        request = WorkCellExecutionRequest(
            seed_id="project_conversation",
            intent="Explain the project",
            blueprint='{"synopsis":"Known repository evidence"}',
            allowed_paths=["__conversation_only_no_write_scope__"],
            restricted_paths=["*"],
            metadata={"conversation_only": True},
            transient_credentials={"together": "session-secret"},
        )
        registry = AssistantAdapterRegistry([{
            "type": "openai_compatible",
            "provider": "together",
            "endpoint": "https://api.together.test/v1/chat/completions",
            "model": "test-model",
        }])

        with patch.object(
            OpenAICompatibleAssistantAdapter,
            "dispatch",
            side_effect=RuntimeError("session-secret must never escape"),
        ):
            result = registry.dispatch_all(request)["openai_compatible"]

        self.assertEqual(result["status"], "degraded")
        self.assertIn("failed", result["message"])
        self.assertNotIn("session-secret", result["message"])

    def test_anthropic_native_provider_uses_messages_contract_and_transient_key(self):
        captured = {}

        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, exc_type, exc, tb): return False
            def read(self):
                return json.dumps({
                    "content": [{"type": "text", "text": '{"proposed_changes": []}'}]
                }).encode("utf-8")

        def fake_urlopen(request, timeout=0):
            captured["headers"] = {key.lower(): value for key, value in request.header_items()}
            captured["body"] = json.loads(request.data.decode("utf-8"))
            return FakeResponse()

        request = WorkCellExecutionRequest(
            seed_id="seed_anthropic",
            intent="Update app.py safely",
            allowed_paths=["app.py"],
            transient_credentials={"anthropic": "anthropic-test-secret"},
        )
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            result = AnthropicAssistantAdapter(model="claude-test").dispatch(request)

        self.assertEqual(result.status, "dispatched")
        self.assertEqual(captured["headers"]["x-api-key"], "anthropic-test-secret")
        self.assertEqual(captured["headers"]["anthropic-version"], "2023-06-01")
        self.assertEqual(captured["body"]["messages"][0]["role"], "user")
        self.assertIn("proposed_changes", captured["body"]["system"])
        self.assertNotIn("anthropic-test-secret", json.dumps(captured["body"]))
        self.assertEqual(
            result.response["result"]["choices"][0]["message"]["content"],
            '{"proposed_changes": []}',
        )
        self.assertFalse(result.response["secret_persisted"])

    def test_gemini_native_provider_uses_generate_content_and_transient_key(self):
        captured = {}

        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, exc_type, exc, tb): return False
            def read(self):
                return json.dumps({
                    "candidates": [{
                        "content": {"parts": [{"text": '{"proposed_changes": []}'}]}
                    }]
                }).encode("utf-8")

        def fake_urlopen(request, timeout=0):
            captured["url"] = request.full_url
            captured["headers"] = {key.lower(): value for key, value in request.header_items()}
            captured["body"] = json.loads(request.data.decode("utf-8"))
            return FakeResponse()

        request = WorkCellExecutionRequest(
            seed_id="seed_gemini",
            intent="Update app.py safely",
            allowed_paths=["app.py"],
            transient_credentials={"gemini": "gemini-test-secret"},
        )
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            result = GeminiAssistantAdapter(model="gemini-test").dispatch(request)

        self.assertEqual(result.status, "dispatched")
        self.assertIn("gemini-test:generateContent", captured["url"])
        self.assertEqual(captured["headers"]["x-goog-api-key"], "gemini-test-secret")
        self.assertEqual(captured["body"]["contents"][0]["role"], "user")
        self.assertEqual(captured["body"]["generationConfig"]["responseMimeType"], "application/json")
        self.assertNotIn("gemini-test-secret", json.dumps(captured["body"]))
        self.assertEqual(
            result.response["result"]["choices"][0]["message"]["content"],
            '{"proposed_changes": []}',
        )
        self.assertFalse(result.response["secret_persisted"])

    def test_native_providers_fail_closed_without_key_or_scope(self):
        scoped = WorkCellExecutionRequest(seed_id="seed_native", intent="Work", allowed_paths=["app.py"])
        unscoped = WorkCellExecutionRequest(
            seed_id="seed_native",
            intent="Work",
            transient_credentials={"anthropic": "secret"},
        )
        self.assertEqual(AnthropicAssistantAdapter().dispatch(scoped).status, "degraded")
        self.assertEqual(AnthropicAssistantAdapter().dispatch(unscoped).status, "degraded")
        self.assertEqual(GeminiAssistantAdapter().dispatch(scoped).status, "degraded")

    def test_openai_compatible_provider_fails_closed_without_key_or_scope(self):
        scoped = WorkCellExecutionRequest(
            seed_id="seed_provider",
            intent="Improve app safely",
            allowed_paths=["app.py"],
        )
        unscoped = WorkCellExecutionRequest(
            seed_id="seed_provider",
            intent="Improve app safely",
            transient_credentials={"openai": "sk-test-secret"},
        )

        no_key = OpenAICompatibleAssistantAdapter(provider="openai").dispatch(scoped)
        no_scope = OpenAICompatibleAssistantAdapter(provider="openai").dispatch(unscoped)

        self.assertEqual(no_key.status, "degraded")
        self.assertIn("credential", no_key.message)
        self.assertEqual(no_scope.status, "degraded")
        self.assertIn("allowed paths", no_scope.message)


    def test_provider_result_is_stored_as_change_proposal_without_applying_files(self):
        with tempfile.TemporaryDirectory() as repo:
            app = Path(repo) / "app.py"
            app.write_text("old = True\n", encoding="utf-8")
            bridge = SCIADispatchBridge(repo_path=repo)
            provider_result = {
                "provider": "openai",
                "model": "test-model",
                "result": {
                    "choices": [{
                        "message": {
                            "content": json.dumps({
                                "proposed_changes": [{
                                    "file_path": "app.py",
                                    "action": "MODIFY",
                                    "rationale": "Update app safely",
                                }]
                            })
                        }
                    }]
                },
            }

            proposals = bridge._capture_provider_change_proposals(
                seed_id="seed_provider",
                intent="Improve app safely",
                adapter_results={"openai_compatible": {"status": "dispatched", "response": provider_result}},
                allowed_paths=["app.py"],
            )

            record = json.loads(Path(proposals[0]["proposal_path"]).read_text(encoding="utf-8"))
            self.assertEqual(app.read_text(encoding="utf-8"), "old = True\n")
            self.assertEqual(proposals[0]["status"], "awaiting_review")
            self.assertFalse(record["applied"])
            self.assertEqual(record["proposal"]["files_write"], ["app.py"])
            self.assertTrue(record["boundary_validation"]["allowed"])

    def test_provider_change_proposal_rejects_out_of_workcell_paths(self):
        with tempfile.TemporaryDirectory() as repo:
            bridge = SCIADispatchBridge(repo_path=repo)
            provider_result = {
                "provider": "openai",
                "result": {
                    "proposed_changes": [{
                        "file_path": "other.py",
                        "action": "MODIFY",
                    }]
                },
            }

            proposals = bridge._capture_provider_change_proposals(
                seed_id="seed_provider",
                intent="Improve app safely",
                adapter_results={"openai_compatible": {"status": "dispatched", "response": provider_result}},
                allowed_paths=["app.py"],
            )

            record = json.loads(Path(proposals[0]["proposal_path"]).read_text(encoding="utf-8"))
            self.assertEqual(proposals[0]["status"], "rejected")
            self.assertFalse(record["boundary_validation"]["allowed"])
            self.assertEqual(record["boundary_validation"]["violations"], ["other.py"])


    def test_change_proposal_store_lists_and_reviews_without_applying(self):
        from srt1_platform.change_proposal import ChangeProposalStore

        with tempfile.TemporaryDirectory() as repo:
            store = ChangeProposalStore(repo_path=repo)
            record = store.create_from_provider_result(
                queue_seed_id="seed_review",
                objective="Improve app safely",
                provider_result={"proposed_changes": [{"file_path": "app.py", "action": "MODIFY"}]},
                allowed_paths=["app.py"],
            )
            proposal_id = record["proposal"]["proposal_id"]

            listed = store.list_proposals(queue_seed_id="seed_review")
            approved = store.review_proposal(proposal_id, action="approve", actor="test")
            fetched = store.get_proposal(proposal_id)

        self.assertEqual(listed["count"], 1)
        self.assertEqual(approved["status"], "approved")
        self.assertFalse(approved["applied"])
        self.assertEqual(fetched["status"], "approved")
        self.assertFalse(fetched["applied"])


    def test_change_proposal_apply_requires_approval_and_content(self):
        from srt1_platform.change_proposal import ChangeProposalStore

        with tempfile.TemporaryDirectory() as repo:
            app = Path(repo) / "app.py"
            app.write_text("old = True\n", encoding="utf-8")
            store = ChangeProposalStore(repo_path=repo)
            record = store.create_from_provider_result(
                queue_seed_id="seed_apply",
                objective="Apply safely",
                provider_result={"proposed_changes": [{"file_path": "app.py", "action": "MODIFY", "new_content": "new = True\n"}]},
                allowed_paths=["app.py"],
            )
            proposal_id = record["proposal"]["proposal_id"]

            blocked = store.apply_proposal(proposal_id)
            store.review_proposal(proposal_id, action="approve")
            applied = store.apply_proposal(proposal_id)

            self.assertEqual(blocked["status"], "blocked")
            self.assertEqual(applied["status"], "completed")
            self.assertTrue(applied["applied"])
            self.assertEqual(app.read_text(encoding="utf-8"), "new = True\n")
            self.assertEqual(applied["verification"]["verdict"], "VERIFIED")

    def test_change_proposal_apply_blocks_missing_machine_readable_content(self):
        from srt1_platform.change_proposal import ChangeProposalStore

        with tempfile.TemporaryDirectory() as repo:
            app = Path(repo) / "app.py"
            app.write_text("old = True\n", encoding="utf-8")
            store = ChangeProposalStore(repo_path=repo)
            record = store.create_from_provider_result(
                queue_seed_id="seed_apply",
                objective="Apply safely",
                provider_result={"proposed_changes": [{"file_path": "app.py", "action": "MODIFY"}]},
                allowed_paths=["app.py"],
            )
            proposal_id = record["proposal"]["proposal_id"]
            store.review_proposal(proposal_id, action="approve")
            result = store.apply_proposal(proposal_id)

            self.assertEqual(result["status"], "blocked")
            self.assertIn("new_content", result["error"])
            self.assertEqual(app.read_text(encoding="utf-8"), "old = True\n")


    def test_change_proposal_rolls_back_when_structural_verification_fails(self):
        from srt1_platform.change_proposal import ChangeProposalStore

        with tempfile.TemporaryDirectory() as repo:
            app = Path(repo) / "app.py"
            app.write_text("value = 'safe'\n", encoding="utf-8")
            store = ChangeProposalStore(repo_path=repo)
            record = store.create_from_provider_result(
                queue_seed_id="seed_rollback",
                objective="Reject invalid Python",
                provider_result={"proposed_changes": [{
                    "file_path": "app.py",
                    "action": "MODIFY",
                    "new_content": "def broken(:\n",
                }]},
                allowed_paths=["app.py"],
            )
            proposal_id = record["proposal"]["proposal_id"]
            store.review_proposal(proposal_id, action="approve")

            result = store.apply_proposal(proposal_id)

            self.assertEqual(result["status"], "returned")
            self.assertFalse(result["applied"])
            self.assertTrue(result["rollback_performed"])
            self.assertEqual(result["verification"]["verdict"], "FAILED")
            self.assertTrue(result["verification"]["evidence_id"].startswith("verify_"))
            self.assertEqual(app.read_text(encoding="utf-8"), "value = 'safe'\n")

if __name__ == "__main__":
    unittest.main()
