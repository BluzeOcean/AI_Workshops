// Prove the Rigby2D MCP server really works: spawn it over stdio, send
// initialize -> notifications/initialized -> tools/list, and report what came
// back.
//
// A server that merely starts is not proof. This exercises the stdio framing,
// the protocol version and the tool registry.
//
// Usage: node mcp_handshake.mjs --workspace <workspace> [--server <path>]
import { spawn } from 'node:child_process';
import path from 'node:path';

const args = process.argv.slice(2);
const opt = (name, fallback = null) => {
  const i = args.indexOf('--' + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};

const workspace = path.resolve(opt('workspace', process.cwd()));
const server = path.resolve(opt('server',
  path.join(process.env.RIGBY2D_HOME ?? path.join(workspace, 'tools', 'rigby2d'),
            'src', 'mcp', 'server.js')));

if (!server.endsWith('server.js')) {
  console.error(`server not found: ${server}`);
  process.exit(2);
}

const child = spawn('node', [server, '--root', workspace], { stdio: ['pipe', 'pipe', 'pipe'] });

let buf = '';
let sawInit = false;
let sawTools = false;
const timer = setTimeout(() => {
  console.error('TIMEOUT: the server did not answer within 30 s');
  child.kill();
  process.exit(1);
}, 30000);

child.stdout.on('data', (d) => {
  buf += d.toString();
  let i;
  while ((i = buf.indexOf('\n')) !== -1) {
    const line = buf.slice(0, i).trim();
    buf = buf.slice(i + 1);
    if (!line) continue;
    let msg;
    try { msg = JSON.parse(line); } catch { continue; }

    if (msg.id === 1) {
      if (msg.error) {
        console.error('initialize failed:', JSON.stringify(msg.error));
        clearTimeout(timer);
        child.kill();
        process.exit(1);
      }
      sawInit = true;
      console.log(`initialize -> ${JSON.stringify(msg.result.serverInfo)}  protocol ${msg.result.protocolVersion}`);
      child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }) + '\n');
      child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: 2, method: 'tools/list', params: {} }) + '\n');
    }
    if (msg.id === 2) {
      if (msg.error) {
        console.error('tools/list failed:', JSON.stringify(msg.error));
        clearTimeout(timer);
        child.kill();
        process.exit(1);
      }
      sawTools = true;
      const names = msg.result.tools.map((t) => t.name);
      console.log(`tools/list -> ${names.length} tools`);
      console.log(names.join(' '));
      clearTimeout(timer);
      child.kill();
      process.exit(sawInit && sawTools ? 0 : 1);
    }
  }
});

child.stderr.on('data', (d) => process.stderr.write('[server] ' + d));

child.on('error', (e) => {
  console.error('could not start the server:', e.message);
  clearTimeout(timer);
  process.exit(1);
});

child.stdin.write(JSON.stringify({
  jsonrpc: '2.0', id: 1, method: 'initialize',
  params: {
    protocolVersion: '2024-11-05',
    capabilities: {},
    clientInfo: { name: 'mcp-handshake-check', version: '1.0.0' },
  },
}) + '\n');
