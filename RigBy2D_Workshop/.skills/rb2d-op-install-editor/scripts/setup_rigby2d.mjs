// Install Rigby2D: clone the repo, install its npm packages, fetch the
// Windows release binary, and register the MCP server in the project's
// .mcp.json.
//
// Idempotent: an existing checkout is updated, not re-cloned.
//
// Usage:
//   node setup_rigby2d.mjs --workspace <workspace> [--project <project-root>]
//                          [--no-download] [--no-register]
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const flag = (name) => args.includes('--' + name);

const workspace = path.resolve(opt('workspace', process.cwd()));
const project = path.resolve(opt('project', workspace));
const repo = path.resolve(opt('repo',
  process.env.RIGBY2D_HOME
    ?? path.join(workspace, 'tools', 'rigby2d')));
const REPO_URL = 'https://github.com/jaisurya-dev-art/rigby2d.git';
const BRANCH = 'develop';

const run = (cmd, cmdArgs, cwd = process.cwd()) => {
  console.log(`$ ${cmd} ${cmdArgs.join(' ')}`);
  return execFileSync(cmd, cmdArgs, { cwd, stdio: 'inherit' });
};

const step = (n, msg) => console.log(`\n=== [${n}] ${msg} ===`);

// ---- 1. the repository ----------------------------------------------------
step(1, 'clone or update the repository');
if (fs.existsSync(path.join(repo, '.git'))) {
  console.log('already cloned, fetching');
  run('git', ['fetch', '--depth', '1', 'origin', BRANCH], repo);
  run('git', ['checkout', 'BRANCH'], repo);
  run('git', ['pull', '--ff-only'], repo);
} else {
  fs.mkdirSync(path.dirname(repo), { recursive: true });
  run('git', ['clone', '--depth', '1', '--branch', BRANCH, REPO_URL, repo]);
}

// ---- 2. node dependencies -------------------------------------------------
step(2, 'npm install (ag-psd for PSD import, Pyodide for run_script)');
if (!fs.existsSync(path.join(repo, 'node_modules', 'ag-psd'))) {
  run('npm', ['install'], repo);
} else {
  console.log('node_modules already present, skipping');
}

// ---- 3. the release binary ------------------------------------------------
step(3, 'download the Windows release binary');
if (flag('no-download')) {
  console.log('skipped (--no-download)');
} else {
  const rel = await latestRelease();
  if (rel) {
    const asset = rel.assets.find((a) => /^Rigby2D_.*_x64_portable\.exe$/i.test(a.name))
      || rel.assets.find((a) => /\.exe$/i.test(a.name));
    if (asset) {
      const dest = path.join(repo, asset.name);
      if (!fs.existsSync(dest) || fs.statSync(dest).size !== asset.size) {
        console.log(`fetching ${asset.name} (${(asset.size / 1e6).toFixed(1)} MB)`);
        run('curl', ['-sL', '-o', dest, asset.browser_download_url]);
      } else {
        console.log(`${asset.name} already present`);
      }
      console.log(`release: ${rel.tag_name}`);
    } else {
      console.log('no Windows executable asset in this release');
    }
  }
}

// ---- 4. register the MCP server -------------------------------------------
step(4, 'register the MCP server in .mcp.json');
if (flag('no-register')) {
  console.log('skipped (--no-register)');
} else {
  const mcpPath = path.join(project, '.mcp.json');
  let cfg = { mcpServers: {} };
  if (fs.existsSync(mcpPath)) {
    try {
      cfg = JSON.parse(fs.readFileSync(mcpPath, 'utf8'));
      cfg.mcpServers ??= {};
    } catch (e) {
      console.log(`warning: ${mcpPath} is not valid JSON (${e.message}); rewriting it`);
      cfg = { mcpServers: {} };
    }
  }
  cfg.mcpServers.rigby2d = {
    type: 'stdio',
    command: 'node',
    args: [path.join(repo, 'src', 'mcp', 'server.js').replace(/\\/g, '/'),
      '--root', workspace.replace(/\\/g, '/')],
    env: {},
  };
  fs.writeFileSync(mcpPath, JSON.stringify(cfg, null, 2) + '\n');
  console.log(`wrote ${mcpPath}`);
  console.log('the user must reconnect the MCP server (or restart Claude Code) for the tools to appear');
}

console.log('\nRigby2D is ready. Next: scripts/mcp_handshake.mjs to prove the server answers.');

async function latestRelease() {
  try {
    const res = await fetch('https://api.github.com/repos/jaisurya-dev-art/rigby2d/releases?per_page=1');
    if (!res.ok) return null;
    const list = await res.json();
    return list[0] ?? null;
  } catch (e) {
    console.log(`could not query the releases API (${e.message}); skipping the binary download`);
    return null;
  }
}
