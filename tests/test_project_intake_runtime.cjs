const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '../srt1_platform/pwa/experience.html'), 'utf8');
function load(name, globals) {
  const source = html.match(new RegExp('^(?:async )?function ' + name + '\\([\\s\\S]*?^}', 'm'));
  assert.ok(source, name);
  return vm.runInNewContext(source[0] + '\n' + name, globals);
}

test('selecting a folder launches that repository, not the active workspace', async () => {
  const launched = [];
  const chooseFolder = load('chooseFolder', {
    projectMenu: { classList: { remove() {} } },
    addUserMessage() {}, addSystemMessage() {}, loadWorkspace() {},
    repositoryRecordFrom: (result) => result.registered_repository,
    postJson: async () => ({
      status: 'registered',
      registered_repository: { repo_id: 'chosen', name: 'Project' },
      active_repository: { repo_id: 'old', name: 'Project' },
    }),
    launchProject: async (id) => { launched.push(id); },
  });
  await chooseFolder();
  assert.deepEqual(launched, ['chosen']);
});

test('a same-name repository on the wrong runtime cannot open as the selected project', async () => {
  const redirects = [];
  const messages = [];
  const wait = load('waitForRepositoryUnderstanding', {
    fetch: async () => ({ ok: true, json: async () => ({
      repo_id: 'old', manifest_hash: 'abc', repo: 'Project', synopsis: 'Wrong repo', files: 2,
    }) }),
    window: { location: { port: '7484', assign: (url) => redirects.push(url) } },
    repositoryRuntimeUrl: () => 'wrong-runtime',
    sessionStorage: { removeItem() {}, setItem() {} },
    pendingActivationStorageKey: 'pending',
    addSystemMessage: (message) => messages.push(message),
    setTimeout: (fn) => fn(),
  });
  await wait(7485, { repo_id: 'chosen', name: 'Project' });
  assert.deepEqual(redirects, []);
  assert.match(messages.join(' '), /different repository/i);
});

test('only matched indexed evidence permits opening the selected runtime', async () => {
  const redirects = [];
  let manifest = '';
  const wait = load('waitForRepositoryUnderstanding', {
    fetch: async () => ({ ok: true, json: async () => ({
      repo_id: 'chosen', manifest_hash: manifest, synopsis: 'Selected project', files: 2,
    }) }),
    window: { location: { port: '7484', assign: (url) => redirects.push(url) } },
    repositoryRuntimeUrl: (_port, record) => record.repo_id,
    sessionStorage: { removeItem() {}, setItem() {} },
    pendingActivationStorageKey: 'pending',
    addSystemMessage() {},
    setTimeout: (fn) => fn(),
  });
  await wait(7485, { repo_id: 'chosen' });
  assert.deepEqual(redirects, []);
  manifest = 'indexed';
  await wait(7485, { repo_id: 'chosen' });
  assert.deepEqual(redirects, ['chosen']);
});
