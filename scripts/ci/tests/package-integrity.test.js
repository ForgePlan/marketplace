'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const { buildCatalog, evaluateMarketplace } = require('../catalog-check.js');
const { checkResources, checkManifestExamples } = require('../package-contract-check.js');

function fixture(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'package-integrity-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  return root;
}

function write(root, file, content) {
  const target = path.join(root, file);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, content);
  return target;
}

test('catalog rejects a stale or omitted version even when plugin names match', t => {
  const root = fixture(t);
  write(root, 'plugins/probe/.claude-plugin/plugin.json', JSON.stringify({ name: 'probe', version: '2.0.0' }));
  write(root, '.claude-plugin/marketplace.json', JSON.stringify({ metadata: { version: '1.0.0' }, plugins: [] }));
  const catalog = buildCatalog(root);
  for (const [version, expected] of [['2.0.0', true], ['1.0.0', false], [undefined, false]]) {
    const checks = evaluateMarketplace(JSON.stringify({ plugins: [{ name: 'probe', version }] }), catalog);
    assert.equal(checks.find(check => check.label === 'probe version').ok, expected);
  }
});

test('interop rejects resolving aliases to another skill, including another plugin', t => {
  const root = fixture(t);
  const gate = write(root, 'scripts/ci/interop-skills-check.js', fs.readFileSync(path.join(__dirname, '../interop-skills-check.js')));
  write(root, 'plugins/probe/skills/first/SKILL.md', 'first');
  write(root, 'plugins/probe/skills/second/SKILL.md', 'second');
  write(root, 'plugins/other/skills/first/SKILL.md', 'other first');
  fs.mkdirSync(path.join(root, 'plugins/probe/.agents/skills'), { recursive: true });
  fs.mkdirSync(path.join(root, 'plugins/other/.agents/skills'), { recursive: true });
  fs.symlinkSync('../../skills/first', path.join(root, 'plugins/other/.agents/skills/first'));
  fs.symlinkSync('../../skills/second', path.join(root, 'plugins/probe/.agents/skills/second'));
  const link = path.join(root, 'plugins/probe/.agents/skills/first');
  const run = () => spawnSync(process.execPath, [gate], { encoding: 'utf8' });
  fs.symlinkSync('../../skills/first', link);
  assert.equal(run().status, 0);
  for (const target of ['../../skills/second', '../../../other/skills/first']) {
    fs.unlinkSync(link);
    fs.symlinkSync(target, link);
    const result = run();
    assert.equal(result.status, 1);
    assert.match(result.stderr, /not the canonical skills\/first/);
  }
  fs.unlinkSync(link);
  fs.symlinkSync('../../skills/missing', link);
  assert.match(run().stderr, /DANGLING/);
  fs.unlinkSync(link);
  fs.mkdirSync(link);
  assert.match(run().stderr, /not a symlink/);
});

test('report resources resolve relative to the installed skill, not the repository', t => {
  const root = fixture(t);
  const skill = path.join(root, 'skill');
  const doc = write(root, 'skill/SKILL.md', '`sections/01-templates/build-summary.md`');
  write(root, 'skill/sections/01-templates/build-summary.md', 'template');
  assert.deepEqual(checkResources(doc, skill, 'report'), []);
  fs.writeFileSync(doc, '`01-templates/build-summary.md`');
  assert.match(checkResources(doc, skill, 'report').join('\n'), /missing packaged resource/);
});

test('token resource must exist inside the installed skill even if an external file resolves', t => {
  const root = fixture(t);
  const skill = path.join(root, 'skill');
  const upstream = '[upstream source](https://example.test/site/css/tokens.css)';
  const doc = write(root, 'skill/SKILL.md',
    `Read \`tokens.css\` via [tokens](references/themes/tokens.css). ${upstream}`);
  const css = write(root, 'skill/references/themes/tokens.css', ':root {}');
  assert.deepEqual(checkResources(doc, skill, 'tokens'), []);
  fs.unlinkSync(css);
  assert.match(checkResources(doc, skill, 'tokens').join('\n'), /missing packaged resource/);
  write(root, 'site/css/tokens.css', ':root {}');
  fs.writeFileSync(doc, '[tokens](../site/css/tokens.css)');
  assert.match(checkResources(doc, skill, 'tokens').join('\n'), /escapes the installed skill/);
  fs.writeFileSync(doc, upstream);
  assert.match(checkResources(doc, skill, 'tokens').join('\n'), /no tokens resource references checked/);
});

test('manifest examples reject unsupported advice but allow prohibitions in prose', () => {
  const block = value => '```json\n' + JSON.stringify(value) + '\n```';
  assert.deepEqual(checkManifestExamples('Do not add `category` or `components`.\n' + block({ name: 'probe' })), []);
  for (const field of ['category', 'components']) {
    assert.match(checkManifestExamples(block({ [field]: 'example' })).join('\n'), /unsupported plugin manifest field/);
  }
  assert.match(checkManifestExamples('```json\n"components": {}\n```').join('\n'), /invalid manifest JSON/);
  assert.match(checkManifestExamples('No examples.').join('\n'), /no manifest JSON examples/);
});
