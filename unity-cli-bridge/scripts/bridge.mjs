import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import net from 'node:net';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';

const limit = 16 * 1024 * 1024;
const canonical = p => { const v = fs.realpathSync(p).replaceAll('\\', '/').replace(/\/$/, ''); return process.platform === 'win32' ? v.toLowerCase() : v; };
export function discover(project, directory = process.env.UNITY_CLI_EDITORS_DIR || path.join(os.homedir(), '.unity-cli', 'editors')) {
  const target = canonical(project);
  if (!fs.existsSync(directory)) throw new Error('BRIDGE_NOT_FOUND: no discovery directory; install the nested bridge package and open Unity.');
  const matches = [];
  for (const name of fs.readdirSync(directory).filter(n => n.endsWith('.json'))) {
    try {
      const item = JSON.parse(fs.readFileSync(path.join(directory, name), 'utf8'));
      if (canonical(item.projectPath) !== target) continue;
      if (!Number.isInteger(item.pid) || item.pid <= 0) continue;
      try { process.kill(item.pid, 0); } catch (e) { if (e.code !== 'EPERM') continue; }
      if (item.schemaVersion !== 1 || !Number.isInteger(item.port) || item.port < 1 || item.port > 65535) continue;
      if (!['127.0.0.1', '::1', 'localhost'].includes(item.host)) throw new Error('NONLOCAL_ENDPOINT');
      if (!item.authToken) continue;
      matches.push(item);
    } catch (e) { if (e.message === 'NONLOCAL_ENDPOINT') throw e; }
  }
  if (matches.length !== 1) throw new Error(`BRIDGE_DISCOVERY: expected one live Editor for this project, found ${matches.length}.`);
  return matches[0];
}
export function call(endpoint, type, params = {}, timeoutMs = 15000) {
  if (!params || Array.isArray(params) || typeof params !== 'object') throw new Error('Parameters must be a JSON object');
  return new Promise((resolve, reject) => {
    const id = crypto.randomUUID();
    const body = Buffer.from(JSON.stringify({ id, type, params, authToken: endpoint.authToken }));
    if (body.length > limit) return reject(new Error('Request too large'));
    const header = Buffer.alloc(4); header.writeInt32BE(body.length);
    const socket = net.createConnection({ host: endpoint.host, port: endpoint.port });
    let buffer = Buffer.alloc(0), done = false;
    const finish = (error, value) => { if (done) return; done = true; clearTimeout(timer); socket.destroy(); error ? reject(error) : resolve(value); };
    const timer = setTimeout(() => finish(new Error('TIMEOUT: outcome unknown; inspect scene/job before retrying any mutation.')), timeoutMs);
    socket.on('error', e => finish(new Error(`CONNECTION_ERROR: ${e.code || 'socket failure'}`)));
    socket.on('connect', () => socket.write(Buffer.concat([header, body])));
    socket.on('close', () => { if (!done) finish(new Error('CONNECTION_CLOSED: outcome unknown')); });
    socket.on('data', chunk => {
      buffer = Buffer.concat([buffer, chunk]);
      if (buffer.length < 4) return;
      const size = buffer.readInt32BE(0);
      if (size < 1 || size > limit) return finish(new Error('INVALID_FRAME_LENGTH'));
      if (buffer.length < size + 4) return;
      try {
        const response = JSON.parse(buffer.subarray(4, size + 4).toString('utf8'));
        if (response.id !== id) throw new Error('RESPONSE_ID_MISMATCH');
        finish(null, response);
      } catch { finish(new Error('INVALID_RESPONSE: invalid JSON or mismatched request id')); }
    });
  });
}
async function main() {
  const [project, tool, ...args] = process.argv.slice(2);
  if (!project || !tool || args.length > 1) throw new Error('Usage: node bridge.mjs PROJECT TOOL [JSON | @payload.json]. TOOL=discover prints redacted connection metadata.');
  const endpoint = discover(project);
  if (tool === 'discover') {
    const { pid, projectPath, host, port, unityVersion, bridgeVersion, state } = endpoint;
    console.log(JSON.stringify({ pid, projectPath, host, port, unityVersion, bridgeVersion, state }, null, 2)); return;
  }
  const input = args[0] || '{}';
  const params = JSON.parse(input.startsWith('@') ? fs.readFileSync(input.slice(1), 'utf8') : input);
  // Verify project identity on the actual socket endpoint before sending the requested operation.
  const ping = await call(endpoint, 'ping');
  if (ping.status !== 'success' || !ping.result?.projectPath || canonical(ping.result.projectPath) !== canonical(project)) throw new Error('TARGET_VERIFICATION_FAILED');
  const response = tool === 'ping' ? ping : await call(endpoint, tool, params);
  // Some handlers embed errors inside a successful transport response.
  const failed = response.status !== 'success' || Boolean(response.result?.error) || response.result?.success === false;
  console.log(JSON.stringify({ success: !failed, command: tool, data: response.result ?? null,
    errors: failed ? [{ code: response.code || response.result?.code || 'BRIDGE_ERROR', message: response.error || response.result?.error || 'Tool failed' }] : [],
    warnings: response.warnings || [], editorState: response.editorState }, null, 2));
  if (failed) process.exitCode = 1;
}
if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) main().catch(() => {
  // Exceptions can contain user payloads. Only display controlled diagnostics.
  console.error(JSON.stringify({ success: false, errors: [{ code: 'BRIDGE_CLIENT_ERROR', message: 'Connection/discovery/payload failed. Check project, bridge installation, JSON and Editor state; do not retry mutations blindly.' }] }));
  process.exitCode = 1;
});
