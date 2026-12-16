# Examples

Two real CLIs the `website-to-cli` skill produced from captured browser traffic.
Both are zero-dependency Bun scripts.

## `crates.ts` — crates.io (Rust package registry)

Built from three captured page loads (search, crate detail, versions). Three commands:

```bash
bun crates.ts search "http client"     # matching crates
bun crates.ts info tokio               # one crate's details
bun crates.ts versions tokio           # recent versions
bun crates.ts info tokio --json | jq   # pipe anywhere
```

Notes discovered from the real traffic: crates.io enforces a User-Agent policy (the
CLI sends one), and `default_version` is the true "latest" (`max_version` can be a
bogus `0.0.0`).

## `hn.ts` — Hacker News search

Built from one captured search on `hn.algolia.com` — whose frontend posts directly to
Algolia's search API.

```bash
bun hn.ts search "rust"
bun hn.ts search "rust" --json | jq -r '.[0].title'
```

The Algolia app-id/api-key in the file are the **public, search-only** keys embedded
in Hacker News's own frontend (shipped to every browser) — not secrets.

---

Run any of these against the live sites. Both respect the source sites' public APIs.
