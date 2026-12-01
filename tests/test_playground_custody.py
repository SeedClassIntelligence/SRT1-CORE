import unittest
from pathlib import Path
from html.parser import HTMLParser


class PlaygroundActions(HTMLParser):
    def __init__(self):
        super().__init__()
        self.actions = set()

    def handle_starttag(self, tag, attrs):
        if tag == "button":
            self.actions.add(dict(attrs).get("data-custody-action"))


class PlaygroundCustodyTests(unittest.TestCase):
    def test_selected_workcell_exposes_open_and_end_access_actions(self):
        page = Path(__file__).resolve().parents[1] / "srt1_platform/pwa/experience.html"
        parser = PlaygroundActions()
        parser.feed(page.read_text(encoding="utf-8"))
        self.assertTrue({"open-readonly", "end-access"} <= parser.actions)