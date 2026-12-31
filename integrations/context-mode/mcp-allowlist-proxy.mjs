// Hardened MCP stdio proxy for context-mode 2.2.24 (IMSPSK adapter).
// Default-deny: only allowlisted tools are listed or callable. Code execution
// (ctx_execute/ctx_batch), self-upgrade (ctx_upgrade) and deletion (ctx_purge)
// never reach the server. ctx_index may not fetch URLs and may only read
// paths under CTX_ALLOWED_ROOT (default: current working directory).
// Usage: CONTEXT_MODE_SERVER=/path/to/server.mjs node mcp-allowlist-proxy.mjs
import { spawn } from "node:child_process";
import readline from "node:readline";
import path from "node:path";
import fs from "node:fs";

const ALLOW = new Set(["ctx_index", "ctx_search", "ctx_stats", "ctx_resume", "ctx_doctor"]);
const serverPath = process.env.CONTEXT_MODE_SERVER;
if (!serverPath) { console.error("CONTEXT_MODE_SERVER is required"); process.exit(2); }
const allowedRoot = fs.realpathSync(path.resolve(process.env.CTX_ALLOWED_ROOT || process.cwd()));
// Minimal child env: never inherit credentials/proxy secrets from the parent.
const childEnv = { CONTEXT_MODE_REQUIRE_SECURITY: "1", CLAUDE_PROJECT_DIR: allowedRoot };
for (const k of ["PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "TERM", "CONTEXT_MODE_DATA_DIR"])
  if (process.env[k]) childEnv[k] = process.env[k];
const child = spawn(process.execPath, [serverPath, "--agent", "claude-code"], {
  stdio: ["pipe", "pipe", "inherit"],
  env: childEnv,
});
const deny = (id, msg) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id, error: { code: -32001, message: msg } }) + "\n");

const rlIn = readline.createInterface({ input: process.stdin });
rlIn.on("line", (line) => {
  let msg; try { msg = JSON.parse(line); } catch { return; }
  if (msg.method === "tools/call") {
    const name = msg.params?.name;
    const args = msg.params?.arguments || {};
    if (!ALLOW.has(name)) return deny(msg.id, `tool ${name} is locked by IMSPSK allowlist policy; explicit human approval outside MCP is required`);
    if (name === "ctx_index") {
      if (args.url) return deny(msg.id, "ctx_index url fetch is disabled by IMSPSK policy");
      if (args.path) {
        // Resolve symlinks too: a link inside the root must not escape it.
        let p;
        try { p = fs.realpathSync(path.resolve(allowedRoot, args.path)); }
        catch { return deny(msg.id, "ctx_index path does not exist"); }
        if (p !== allowedRoot && !p.startsWith(allowedRoot + path.sep))
          return deny(msg.id, "ctx_index path is outside CTX_ALLOWED_ROOT");
      }
    }
  }
  child.stdin.write(line + "\n");
});
rlIn.on("close", () => child.stdin.end());

const rlOut = readline.createInterface({ input: child.stdout });
rlOut.on("line", (line) => {
  let msg; try { msg = JSON.parse(line); } catch { process.stdout.write(line + "\n"); return; }
  if (Array.isArray(msg.result?.tools)) msg.result.tools = msg.result.tools.filter((t) => ALLOW.has(t.name));
  if (typeof msg.result?.instructions === "string")
    msg.result.instructions = "context-mode (hardened): use ctx_index (local content only), ctx_search, ctx_stats, ctx_resume, ctx_doctor. Code execution, upgrade and purge tools are locked by policy.";
  process.stdout.write(JSON.stringify(msg) + "\n");
});
child.on("exit", (code) => process.exit(code ?? 0));
