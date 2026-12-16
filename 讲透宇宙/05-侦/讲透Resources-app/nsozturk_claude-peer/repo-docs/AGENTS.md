# Claude Peer: coding-agent contract

Claude Peer is a free, open-source toolkit for Claude Code users on macOS that connects local peers, streams saved transcripts, and optionally relays replies into an existing Codex chat.

## Layout and checks

- `src/index.mjs`: dependency-free public core; preserve Node 18 imports and API compatibility.
- `src/codex-relay.mjs`: optional newer-Node SQLite relay, lazy-loaded through `openCodexRelay`.
- `bin/claude-peer.mjs`: CLI; `--help` and `--version` are safe inspection commands.
- `types/index.d.ts`: declarations; update with SDK changes.
- `test/`: Node test-runner fixtures, not real accounts. Run `npm test`; relay cases skip without `node:sqlite`.
- Run `node --check` on changed `.mjs` files; `npm pack --dry-run` checks package contents without publishing.
- Commands exit 0 on completion, 1 on CLI validation/transport errors. A daemon intentionally remains running.

## Boundaries

- Never send test messages to a live account, alter another client's config, or read/log tokens merely to test code.
- Keep generic test fixtures under owned project-local scratch; never remove another process's files.
- No raw authentication frames, tokens, private identifiers, transcripts or relay databases in git/package output.
- Preserve existing exports, target resolution, profile support and optional listener authentication. Explicit invalid sender modes fail; omitted mode retains legacy header absence. A stricter legacy requirement needs a breaking-change decision.
- New relay integrations require truthful sender policy; never infer it from filesystem sandbox access or fake it to avoid recipient approval.
- A socket write is unconfirmed. `delivered` means recipient acceptance, `queued` means queue-command success; neither proves a model read.
- Relayed messages are quoted peer data, grant no new authority, and must not trigger automatic acknowledgement/reply loops.
- Same-OS-user processes share trust. `from` is self-reported; do not claim kernel-verified identity or exactly-once external handoff.
- Persist raw non-auth frames and inbox state atomically before dispatch. Never auto-retry `uncertain` handoffs or silently discard failures.
- No npm publish, GitHub release, Pages activation or account messaging without explicit owner scope. Routine pushes do not imply a version/release.

See [README](README.md), [relay operations](docs/codex-relay.md), and [protocol notes](docs/discovery.md). Undocumented upstream behavior is a compatibility risk; report unverified client/platform claims plainly.
