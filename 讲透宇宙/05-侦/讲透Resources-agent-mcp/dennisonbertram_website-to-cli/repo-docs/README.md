# website-to-cli

**Turn any website into a fast, beautiful command-line client.**

A [Claude Code](https://claude.com/claude-code) / agent skill that drives a browser
**once** to learn a site's private API, then generates a typed terminal client that
calls those endpoints directly — faster than browser automation, scriptable, and
pipeable into `jq`.

🌐 **[Landing page & demo →](https://dennisonbertram.github.io/website-to-cli/)**

> Based on the trick [@jlongster](https://twitter.com/jlongster) shared: let an agent
> drive a browser, record network requests to a HAR file, then derive a client for the
> site instead of driving the browser every time.

---

## Install

With [skills.sh](https://skills.sh) — one command:

```bash
# Install into the current project, for Claude Code
npx skills add dennisonbertram/website-to-cli -a claude-code

# …or globally, available in every project
npx skills add dennisonbertram/website-to-cli -a claude-code -g

# See what's in the repo without installing
npx skills add dennisonbertram/website-to-cli --list
```

skills.sh supports 70+ agents (Claude Code, Codex, Cursor, OpenCode, …) — swap
`-a claude-code` for your agent, or drop `-a` to pick interactively.

**Manual install:** copy `skills/website-to-cli/` into your agent's skills directory
(e.g. `.claude/skills/` for a project, `~/.claude/skills/` for global).

## Use

Once installed, just ask your agent:

```
make a CLI for news.ycombinator.com
build me a client for the crates.io API
turn this site into a command-line tool: <url>
```

The skill runs a three-phase method:

| Phase | What happens | Tool |
| --- | --- | --- |
| **1. Capture** | Drive a headless/headed browser through the features you want; record all traffic to a HAR (with response bodies + session). | `scripts/capture.ts` |
| **2. Analyze** | Strip analytics/static noise; recover the real endpoints — method, path template, params, request/response shapes, auth headers. | `scripts/analyze-har.ts` |
| **3. Build** | Fill a zero-dependency, pretty CLI template pointed at those endpoints. Colored & aligned by default; exact JSON with `--json`. | `templates/cli.ts` |

The browser is used only in Phase 1. The generated CLI never needs it again.

## What it looks like

A CLI the skill built for **crates.io** (the Rust package registry), from three
captured page loads — search, crate detail, versions:

```console
$ crates info tokio
crate        tokio  1.53.0
description  An event-driven, non-blocking I/O platform for writing async apps.
downloads    810,732,335 (190,888,616 recent)
homepage     https://tokio.rs
repository   https://github.com/tokio-rs/tokio

$ crates search serde --json | jq -r '.[0] | "\(.name)  \(.downloads)"'
serde  1174796480
```

Pretty by default; `--json` emits exact, uncolored JSON so it pipes straight into
`jq`. Two runnable examples live in [`examples/`](examples/): `crates.ts` and `hn.ts`
(Hacker News search).

## What's in this repo

```
skills/website-to-cli/       the skill (installed by skills.sh)
  SKILL.md                   the three-phase method
  scripts/capture.ts         headed + headless (--auto) HAR recorder
  scripts/analyze-har.ts     HAR → clean endpoint map (has --self-test)
  templates/cli.ts           zero-dependency beautiful CLI skeleton
  reference/                 capture recipes & the CLI aesthetic
examples/                    crates.ts, hn.ts — real CLIs the skill produced
docs/                        the GitHub Pages landing page
```

## Requirements

- [Bun](https://bun.sh) (the scripts and template are Bun-native; the CLI template
  has zero npm dependencies).
- [Playwright](https://playwright.dev) for capture — `bun add -D playwright && bunx
  playwright install chromium` (first time only). Or skip it and export a HAR from
  your browser's DevTools ("Save all as HAR with content").

## Responsible use

This recovers a site's *undocumented* API and automates it. Only capture sites you
own or are permitted to automate, respect each site's Terms of Service, and never
bypass auth, paywalls, or bot defenses. Captured cookies/tokens belong in `.env`
(git-ignored), never in code.

## License

MIT — see [LICENSE](LICENSE).
