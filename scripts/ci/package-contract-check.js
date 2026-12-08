#!/usr/bin/env node
'use strict';

// Deliberately bounded to the audited report routers, Hallmark token links and
// cc-best manifest examples. This is NOT a general scan of prose/code examples.
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '../..');

function checkResources(file, skillRoot, kind) {
  const text = fs.readFileSync(file, 'utf8');
  const targets = new Set();
  const relevant = kind === 'report'
    ? /^(?:sections\/)?(?:00-anchors|01-templates|03-anti-patterns)\/[^\s]+\.md$/
    : /(?:^|\/)tokens\.css$/;
  for (const match of text.matchAll(/`([^`\n]+)`|\[[^\]\n]*\]\(([^)\s]+)\)/g)) {
    const target = match[1] || match[2];
    // Upstream citations are provenance, not installed resources.
    if (/^(?:https?:)?\/\//i.test(target)) continue;
    // A bare `tokens.css` mention names the asset; only a link declares its path.
    if (kind === 'tokens' && match[1]) continue;
    if (relevant.test(target)) targets.add(target);
  }
  const problems = [];
  if (targets.size === 0) problems.push(`${file}: no ${kind} resource references checked`);
  const root = fs.realpathSync(skillRoot);
  for (const target of targets) {
    const resolved = path.resolve(path.dirname(file), target);
    if (!fs.existsSync(resolved) || !fs.statSync(resolved).isFile()) {
      problems.push(`${file}: missing packaged resource ${target}`);
      continue;
    }
    const relative = path.relative(root, fs.realpathSync(resolved));
    if (relative === '..' || relative.startsWith(`..${path.sep}`) || path.isAbsolute(relative)) {
      problems.push(`${file}: resource ${target} escapes the installed skill`);
    }
  }
  return problems;
}

function checkManifestExamples(text) {
  const problems = [];
  let examples = 0;
  for (const match of text.matchAll(/^```json\s*\n([\s\S]*?)^```/gm)) {
    examples++;
    let example;
    try {
      example = JSON.parse(match[1]);
    } catch (error) {
      problems.push(`invalid manifest JSON example: ${error.message}`);
      continue;
    }
    for (const field of ['category', 'components']) {
      if (Object.hasOwn(example, field)) {
        problems.push(`unsupported plugin manifest field "${field}" in recommended JSON`);
      }
    }
  }
  if (examples === 0) problems.push('no manifest JSON examples checked');
  return problems;
}

function checkPackageContracts(root = ROOT) {
  const problems = [];
  for (const plugin of ['dev-toolkit', 'fpl-skills']) {
    const skill = path.join(root, 'plugins', plugin, 'skills/forge-report');
    problems.push(...checkResources(path.join(skill, 'SKILL.md'), skill, 'report'));
  }
  const hallmark = path.join(root, 'plugins/slopocop-design/skills/hallmark');
  problems.push(...checkResources(path.join(hallmark, 'SKILL.md'), hallmark, 'tokens'));
  const themes = path.join(hallmark, 'references/themes');
  for (const entry of fs.readdirSync(themes, { withFileTypes: true })) {
    if (entry.isFile() && entry.name.endsWith('.md')) {
      // Theme prose without a token link has no token dependency to validate.
      const file = path.join(themes, entry.name);
      if (fs.readFileSync(file, 'utf8').includes('tokens.css')) {
        problems.push(...checkResources(file, hallmark, 'tokens'));
      }
    }
  }
  const guide = path.join(root, 'plugins/cc-best/skills/cc-best/sections/plugins/manifest.md');
  problems.push(...checkManifestExamples(fs.readFileSync(guide, 'utf8')).map(p => `${guide}: ${p}`));
  return problems;
}

if (require.main === module) {
  const problems = checkPackageContracts();
  for (const problem of problems) console.error(problem);
  if (problems.length) process.exitCode = 1;
  else console.log('Package contracts OK: two report routers, Hallmark token links, cc-best manifest examples.');
}

module.exports = { checkResources, checkManifestExamples, checkPackageContracts };
