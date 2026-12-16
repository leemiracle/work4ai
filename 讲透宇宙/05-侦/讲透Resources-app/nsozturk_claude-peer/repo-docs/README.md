<p align="center">
  <img src="assets/banner.png" alt="claude-peer — Local peers. Explicit permissions. Honest receipts." width="100%">
</p>

<p align="center">
  <a href="package.json"><img src="https://img.shields.io/badge/source-v1.0.0-8b9aff" alt="Source package version 1.0.0"></a>
  <a href="#requirements"><img src="https://img.shields.io/badge/core-Node_18%2B-70d6b0" alt="Core Node 18+"></a>
  <a href="#codex-relay"><img src="https://img.shields.io/badge/relay-Node_22.13%2B-70d6b0" alt="Relay Node 22.13+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-8b9aff" alt="MIT license"></a>
  <a href="package.json"><img src="https://img.shields.io/badge/runtime_dependencies-0-70d6b0" alt="Zero runtime dependencies"></a>
  <a href="AGENTS.md"><img src="https://img.shields.io/badge/agent_guide-included-8b9aff" alt="Agent guide included"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> · <a href="#codex-relay">Codex relay</a> · <a href="#sdk">SDK</a> · <a href="#delivery-and-permissions">Delivery & permissions</a> · <a href="#troubleshooting">Troubleshooting</a>
</p>

<p align="center"><code>claude-code</code> <code>local-ipc</code> <code>unix-sockets</code> <code>codex</code> <code>agent-messaging</code></p>

# claude-peer

Claude Peer is a free, open-source toolkit for Claude Code users on macOS that connects local peers, streams saved transcripts, and optionally relays replies into an existing Codex chat.

Use it to send a message to a running session, expose your own script as a discoverable peer, or watch the transcript as it changes. The optional Codex relay persists incoming frames before handing them to a local queue command, with duplicate detection and explicit handling of uncertain deliveries.

**This uses an undocumented local Claude protocol.** It is independent of Anthropic and OpenAI. Upstream updates can change discovery, permission checks, receipts, or UI behavior. A completed socket write is **not** evidence that a model read your message.

## Requirements

| Component | Requirement |
|---|---|
| Core SDK / CLI | Node.js 18+; Unix domain sockets; local Claude session registry |
| Codex relay | Node.js 22.13+ or 24+ with built-in `node:sqlite` |
| Claude | A running session exposing `messagingSocketPath` under its config directory |
| Codex destination | An existing desktop chat and a `codex` executable supporting `queue --thread … --message …` |
| Host | macOS is the observed integration environment; Linux is not verified; Windows is unsupported |

The protocol was originally inspected against Claude Code 2.1.318 and a macOS Claude Desktop installation. That is historical compatibility evidence, not a minimum-version or all-future-versions guarantee. Transcript streaming only shows entries actually saved by your client; it cannot expose unavailable internal reasoning.

No additional messaging API key, HTTP relay, or runtime dependency is required. Claude/Codex themselves still need their normal accounts and permissions. The `codex queue` capability is not provided by this package; check your local build before enabling the relay.

## Quick start

Install from the repository. The npm registry returned 404 for `claude-peer` when checked on 2026-11-10, so `npm install claude-peer` and `npx claude-peer` are not the documented route.

```bash
git clone https://github.com/nsozturk/claude-peer.git
cd claude-peer
npm test
node bin/claude-peer.mjs list
```

Optionally install this checkout as a global command:

```bash
npm install -g .
claude-peer --help
```

Pick a session from `list`, then send a message using its PID or session ID:

```bash
claude-peer send --to 12345 \
  --from-name my-worker --from-mode prompting \
  --message 'Please summarize the current task.'
```

`prompting` means this **sender** asks for tool approval. Use `bypass` only when the sender's actual approval policy allows it to act without permission prompts. Filesystem sandbox access alone does not determine that policy.

To receive replies and delivery receipts, keep a peer listener running:

```bash
claude-peer agent --name my-worker \
  --to 12345 --from-mode prompting \
  --message 'Reply with SendMessage to this message’s from address.'
```

The agent supplies its own reply address and session ID. Claude can discover it via `ListPeers` and reply using `SendMessage` when the client's native peer tools are available.

Other useful commands:

```bash
claude-peer list --json
claude-peer stream --to 12345 --tail 10 --from-mode prompting
claude-peer rename --to 12345 --name 'Reviewing tests'
```

`stream` tails the saved transcript and retains its interactive stdin-send behavior. Each line entered on stdin sends a message to that target; use redirected/closed stdin when you only want to observe it. `rename` writes a control frame; the recipient decides whether to execute it.

## Codex relay

The two directions have different entry points: **send** writes your outbound question to Claude; the **persistent relay** receives Claude's reply and queues it into the existing Codex chat. It does not mirror every Codex turn or generate automatic replies.

```mermaid
flowchart LR
    S[Your script / Codex agent] -->|send + reply address| C[Claude session]
    C -->|SendMessage| P[claude-peer listener]
    P --> D[(SQLite raw frames + inbox)]
    D -->|codex queue| Q[Existing Codex chat]
    C -. saved JSONL .-> T[Transcript stream]
```

First verify the destination CLI supports the needed subcommand:

```bash
codex queue --help
```

Start the relay with identifiers you explicitly chose. Substitute your Claude session ID and existing Codex thread UUID:

```bash
claude-peer agent --name codex-peer \
  --to YOUR_CLAUDE_SESSION_ID \
  --from-mode prompting \
  --codex-thread YOUR_CODEX_THREAD_UUID \
  --relay-db ./data/raw_claude_peer.sqlite
```

Startup sends no initial message unless you also supply `--message`. It prints the listener's `uds:…` address; find its generated session ID in `claude-peer list --json`. Keep it running, then send in a second terminal using those **current listener identifiers**:

```bash
claude-peer send --to YOUR_CLAUDE_SESSION_ID \
  --from-name codex-peer --from-mode prompting \
  --from-address uds:/tmp/cc-socks/RELAY_PID.sock \
  --from-session RELAY_SESSION_ID \
  --message 'Discuss the current task; reply with SendMessage to this message’s from address.'
```

Claude's reply appears as quoted **Claude → ChatGPT** peer content in the selected Codex chat. A busy chat may process it on a later turn. Queued means the queue command succeeded; it does not mean read or answered.

- Only the selected source socket's text `user`/`message` frames are forwarded.
- Controls, authentication frames, unrelated sources, and duplicates do not become chat prompts.
- Raw non-auth frames and inbox rows commit atomically before dispatch. Auth frames/tokens are never retained.
- Re-running the same command and DB resumes `pending`/known pre-spawn `failed` rows, and skips `queued`, `rejected`, and `uncertain` rows.
- Interrupted handoffs and ambiguous command failures become `uncertain`; inspect the destination before deciding on a manual resend.
- One live owner per source/thread binding **in that database** is allowed. Use the same DB on restart; different databases do not share duplicate/owner protection.
- No automatic acknowledgement, reply loop, service installation, or new chat creation occurs.

See [relay operations and recovery](docs/codex-relay.md) for status inspection, logs, limits, and restart details.

## SDK

To use the checkout as a dependency in another project:

```bash
npm install /absolute/path/to/claude-peer
```

ES modules and TypeScript declarations are included:

```javascript
import {
  startPeerAgentDaemon,
  sendMessageToSession,
  formatDeliveryReceipt,
} from 'claude-peer';

const peer = await startPeerAgentDaemon({
  name: 'review-worker',
  requireAuth: true,
  onMessage: (frame) => console.log('Peer content:', frame.message?.content),
  onControl: (frame) => {
    const receipt = formatDeliveryReceipt(frame);
    if (receipt) console.log(receipt);
  },
});

const result = await sendMessageToSession({
  target: 12345,
  message: 'Review this task; reply to the supplied from address.',
  fromAddress: peer.address,
  fromSessionId: peer.sessionId,
  fromName: peer.name,
  fromMode: 'prompting',
});

console.log(result.msgId, result.receipt); // unconfirmed: socket write only
// Call peer.cleanup() when this process no longer needs to receive replies.
```

`startPeerAgentDaemon` registers this process, not a second model. Run one daemon per process because the registry and socket are PID-based. `requireAuth` is opt-in for legacy SDK compatibility; enable it when receiving sensitive work. The CLI always enables it in Codex relay mode.

`openCodexRelay(options)` is an async, lazily loaded SDK entry point for custom integrations. Pair it with `requireAuth: true` and `onFrame: (frame, rawLine) => relay.receive(frame, rawLine)`, and close it during shutdown. Handle `receive()` rejections in that callback so disk/dispatch failures are reported. Core imports do not load `node:sqlite`. See [types](types/index.d.ts) and [examples](examples) for the full surface.

## Delivery and permissions

| Observation | What it proves |
|---|---|
| `Frame written; receipt unconfirmed` | The local socket write completed |
| `HELD` receipt | Recipient approval is required; not delivered |
| `DELIVERED` receipt | The recipient accepted it; no model read or reply confirmed |
| `DENIED` / `REFUSED` / `DROPPED` / `EXPIRED` | Not delivered |
| Relay `QUEUED` | The external queue command exited successfully |
| Actual reply | That particular exchange reached a responding peer |

Receipts carry `orig_msg_id` so asynchronous updates can be correlated. One-shot `send` does not start a listener; use `agent` or an existing reply address for receipts.

**Sender modes describe policy; they do not grant permissions.** Do not claim `prompting` for a sender that actually bypasses approval. Recipient approval/hold rules still apply. `--raw` only removes the XML wrapper; it does not bypass authentication or recipient checks.

**Public v1 compatibility:** existing SDK/CLI sends that omit `fromMode` retain the original absent `from-mode` attribute, including raw sends. No default policy is inferred. Explicit invalid modes now fail before socket I/O. New integrations should declare their real policy; the new Codex relay requires it. Strict rejection of omission in the legacy send API would require a separate breaking-change decision.

The local tokens and file permissions are a **same-OS-user trust boundary**. Another process running as your OS user can read the same registry/key files and forge the self-reported `from` address. The relay checks that address against its selected source, but does not prove independent process identity. The Node listener does not implement Claude's native kernel peer-credential checks.

Relayed content is labeled and quoted as peer data, not a new human instruction. It grants no new authority to edit files, run jobs, deploy, spend, or contact others. The receiving agent must maintain that boundary. Raw frames/transcripts may contain private project data; keep relay databases and logs local and access-controlled.

## CLI reference

| Command | Useful flags |
|---|---|
| `list` | `--json` |
| `send` | `--to`, `--message` / `-m`, `--from-name`, `--from-mode`, `--from-address`, `--from-session`, `--priority next\|now`, `--raw` |
| `agent` | `--name`, optional `--to` + `--message`, `--from-mode`, `--notify-idle`, `--codex-thread`, `--relay-db` |
| `stream` | `--to`, `--tail N`, `--all`, `--raw-json`, `--from-mode` |
| `rename` | `--to`, `--name` |

Targets accept a PID, full/prefix session ID, case-insensitive name match, or direct existing `.sock` path. Prefer a full session ID or PID when names overlap; the current resolver chooses the first match. `CLAUDE_CONFIG_DIR` selects another Claude profile and is read when the module loads.

## Troubleshooting

| Symptom | Check |
|---|---|
| No sessions listed | Claude must be running, with a local registry in the same profile; inspect `CLAUDE_CONFIG_DIR` |
| Socket unreachable | Re-run `list`; process restarts change PIDs, socket paths, and listener IDs |
| Write succeeded, no answer | Check actual receipts and the recipient UI; approval may be pending |
| No reply route | Include the running listener's exact `from` address; one-shot `send` has no listener |
| Relay says Node upgrade required | Use Node 22.13+ or 24+ with `node:sqlite`; core commands still work on Node 18+ |
| No `codex queue` command | Install/use a Codex build that supplies it, or keep using the generic peer listener |
| Message is `uncertain` | Inspect the destination before resending; automatic retries intentionally stop here |
| Relay already running | Stop its existing owner cleanly; restart with the same DB |

## FAQ

### Is this an official Claude or Codex API?

No. It is an independent adapter for an undocumented local Claude peer protocol, plus an optional adapter for a local Codex queue command. Compatibility must be checked against your installed clients.

### Does it need root or another API key?

No. Run as the same OS user as the intended sessions. Your normal client accounts, model usage, and recipient permissions still apply.

### Does it guarantee delivery or exactly-once execution?

No. Receipts distinguish socket writes, recipient acceptance, and queue handoff. The relay deduplicates within its journal and quarantines uncertain handoffs; it cannot atomically commit both its SQLite transaction and an external Codex queue.

### Can it stream every model's hidden reasoning?

No. It reads local transcript JSONL entries. Only content the client writes there is available, and transcript formats can change.

### How does it compare with MCP, SDK subprocesses, or shared files?

MCP exposes tools to a client; it is not this peer inbox. An SDK/subprocess integration starts and owns a model session; Claude Peer addresses already-running local sessions. Shared files can serve as a mailbox without depending on private socket internals, but need their own polling and routing. Choose the supported client API when it fits your task; use this project when direct local peer access is the feature you need.

## Development

```bash
npm test
node --check src/index.mjs
node --check src/codex-relay.mjs
node --check bin/claude-peer.mjs
npm pack --dry-run
```

Tests use isolated local fixtures and a fake Codex executable, not live-account messages. Relay tests skip when `node:sqlite` is unavailable; run them on Node 22.13+ or 24+ to exercise the durable path. Current automated coverage includes permission validation, legacy omission behavior, receipts, auth, source filtering, quoting, duplicates, restart, rejected text, disk failures, and uncertain handoffs.

More: [protocol notes](docs/discovery.md) · [relay operations](docs/codex-relay.md) · [coding-agent guide](AGENTS.md) · [reusable agent rule](GLOBAL_AGENT_RULE.md).

## License

[MIT](LICENSE). Independent project; Claude, Anthropic, Codex, and OpenAI names are used for identification, without endorsement.
