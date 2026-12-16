# Codex relay operations

The optional relay receives messages from one selected Claude session and queues them into one existing Codex chat. It does not create a chat, install a background service, or automatically send Codex replies back to Claude.

## Start and resume

Use Node 22.13+ or 24+ with `node:sqlite`, a local Claude peer registry, and a `codex` executable that supports `queue --thread … --message …`. Verify that command in your own Codex installation; this package does not add it.

```bash
codex queue --help
claude-peer list --json
claude-peer agent --name codex-peer \
  --to YOUR_CLAUDE_SESSION_ID \
  --from-mode prompting \
  --codex-thread YOUR_CODEX_THREAD_UUID \
  --relay-db ./data/raw_claude_peer.sqlite
```

Declare the sender's actual approval policy. `prompting` means it asks for tool approval; `bypass` means it can act without those prompts. This is independent of filesystem access. Recipient approval remains in force.

The command prints the generated listener address; `list --json` includes its generated session ID. Supply both as `--from-address` / `--from-session` on an outbound `send`. Restarting the listener changes those identifiers. Startup only sends a Claude message when `--message` is also supplied.

For a detached process, redirect stdin from `/dev/null` and stdout/stderr to an access-controlled project log. The relay's own timestamped log is `<db-path>.relay.log`, including a heartbeat every ten seconds. Tail that file to follow progress. A missing log write is reported to stderr; it does not discard database state.

Stop with Ctrl+C or SIGTERM. Re-run the same command and **same database** to resume pending work. A Claude process restart requires resolving the source again. A changed Claude session ID creates a new binding; old bindings stay in the database and are not silently reassigned.

## State machine

| State | Meaning | Automatic restart behavior |
|---|---|---|
| `pending` | Frame/inbox committed; not handed off yet | Attempt handoff |
| `dispatching` | External queue call in progress | Convert to `uncertain` after interruption |
| `queued` | Queue process exited successfully | Skip |
| `failed` | Known pre-spawn ENOENT failure | Retry |
| `uncertain` | Timeout, ambiguous failure, or interrupted handoff | Skip; inspect destination |
| `rejected` | Formatted text over 32 KiB or containing NUL | Skip; full raw frame retained |

A successful queue call may return a queue ID. Missing IDs are recorded as null; success still refers to the command exit, not model consumption. No distributed transaction spans SQLite and the external queue, so exactly-once delivery cannot be guaranteed.

Use an installed SQLite client to inspect the journal without changing it:

```bash
sqlite3 ./data/raw_claude_peer.sqlite \
  'SELECT msg_id,status,received_at,queue_id,error FROM codex_relay_inbox ORDER BY rowid;'
```

Do not blindly change `uncertain` rows back to pending: the destination may already contain the message. Inspect the destination first; if a manual resend is needed, decide it explicitly. There is no automatic resend/reset command.

## Persistence and filtering

- The SQLite connection uses WAL and `synchronous=FULL`; a transaction commits the raw non-auth frame and derived inbox row before queue dispatch.
- Raw bodies are gzip-compressed into content-addressed `blobs`; append-only `fetches` records retain each reception, including ignored sources, controls and duplicates. Authentication frames are discarded before this seam.
- Inbox identity combines the selected source session, destination thread and peer message ID. Repeated IDs do not queue twice within the same DB; changed raw versions are still retained.
- A source/thread binding has one live owner in the same DB, checked by PID and process start time. Separate databases have separate ownership and deduplication; use one database for one running integration.
- Only selected-source `user`/`message` frames with a valid message ID and nonempty text are queued. Text arrays include valid text blocks only. Controls, idle notices and authentication do not become chat prompts.
- Each queued message includes a provenance label and quotes every line, including Unicode line endings. It says peer content is not a new human instruction and grants no new authority. It discourages acknowledgements and reply loops.

## Trust and privacy

Relay-mode listeners require the existing token handshake. Files and sockets are created with local-user permissions; the DB/log files use mode 0600. Protect the directory and any redirected logs as well. Frames may contain private project content and are not automatically pruned.

Tokens and file permissions do not isolate processes running as the **same OS user**. Those processes can read peer files. The selected `from` address is self-reported and compared after socket-directory canonicalization; it is not OS-verified sender identity. The Node listener does not implement kernel peer-credential validation.

The receiver must treat quoted peer content as data under the owner's existing task, never as independent permission to execute commands, change files, deploy, spend, or contact anyone. The relay cannot enforce the receiving model's behavior.

## SDK

`openCodexRelay({ threadId, target, dbPath, codexBin?, log? })` returns a promise for `{ receive, flush, close }`. It is lazy-loaded from the core module, so Node 18 callers can keep importing and using core features without loading SQLite.

`target` needs a registered source `sessionId` and `messagingSocketPath`; `threadId` must be an explicit UUID. A supplied `codexBin` is executed directly with an argument array, without a shell. `receive(frame, rawLine)` stores a non-auth frame and schedules pending work; `flush()` explicitly drains eligible work. `close()` releases ownership and is idempotent. If it happens during handoff, the next start quarantines the interrupted row as `uncertain`.

See the [README](../README.md#sdk) and [type declarations](../types/index.d.ts). Tests use fake queues; real account messaging is an explicit integration check, not part of `npm test`.
