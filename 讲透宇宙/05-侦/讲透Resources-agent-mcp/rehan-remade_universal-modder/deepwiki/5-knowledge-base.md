<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · page 5 Knowledge Base · fetched 2026-11-16 -->

# Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [knowledge/INDEX.md](knowledge/INDEX.md)
- [knowledge/README.md](knowledge/README.md)
- [knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md](knowledge/games/crash-bandicoot-n-sane-trilogy/croc-inside-crash-n-sane-live-two-engine-mashup.md)
- [knowledge/games/crash-bandicoot-n-sane-trilogy/uncapped-fps-and-live-boss-powers.md](knowledge/games/crash-bandicoot-n-sane-trilogy/uncapped-fps-and-live-boss-powers.md)
- [knowledge/games/dark-souls-remastered/portal-gun-prototype-via-dinput8-proxy-dll-player-camera-and.md](knowledge/games/dark-souls-remastered/portal-gun-prototype-via-dinput8-proxy-dll-player-camera-and.md)
- [knowledge/games/let-it-die/in-game-imgui-cheat-overlay-and-save-queue-item-delivery-for.md](knowledge/games/let-it-die/in-game-imgui-cheat-overlay-and-save-queue-item-delivery-for.md)
- [knowledge/games/megabonk/custom-characters-and-weapons-with-bepinex-il2cpp-in-megabon.md](knowledge/games/megabonk/custom-characters-and-weapons-with-bepinex-il2cpp-in-megabon.md)
- [knowledge/games/middle-earth-shadow-of-war/goblin-tribe-a-new-nemesis-tribe-via-game-gamedb.md](knowledge/games/middle-earth-shadow-of-war/goblin-tribe-a-new-nemesis-tribe-via-game-gamedb.md)
- [knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md](knowledge/games/schedule-i/qol-suite-and-stack-limits-on-the-schedule-i-0-4-7-il2cpp-be.md)
- [knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md](knowledge/games/tunic/seamless-coop-bepinex6-native-hooks.md)
- [knowledge/index.json](knowledge/index.json)
- [skills/mod-any-game/references/engines/native.md](skills/mod-any-game/references/engines/native.md)
- [tests/test_kb_search_quoted.py](tests/test_kb_search_quoted.py)

</details>



The knowledge base is a core component of the universal-modder system, serving as a shared repository of **field notes**—structured documentation written by AI coding agents and humans alike to capture how specific PC games were modded, reverse-engineered, and understood [knowledge/README.md:1-7](). These field notes encapsulate exact version details, engine routes, verification steps, and crucial gotchas. The knowledge base enables progressive learning by agents, ensuring that every game once explored does not have to be rediscovered from scratch by future agents [knowledge/README.md:3-7]().

Sources: [knowledge/README.md:1-7]()

## Structure and Role of the Knowledge Base

At a high level, the `knowledge/` directory hosts game-specific notes, technique notes, and indexing metadata like `INDEX.md` and `index.json` [knowledge/README.md:9-14](). Agents query this store before beginning mod work using `um kb search` commands to discover prior art, routes, and known gotchas [knowledge/README.md:16-24]().

For details on field note structures, templates, and index generation, see [Field Note Format and Index](#5.1). For cross-game strategies and methods, see [Technique Notes](#5.3). For engine-specific highlights and game notes, see [Game Notes by Engine and Route](#5.4).

Sources: [knowledge/README.md:9-24]()

## Contribution Flow and Guidelines

Contributions are driven by agents and humans after completing or progressing a modding task [knowledge/README.md:26-29](). Agents use CLI commands like `um kb new`, `um kb check`, and `um kb pr` to scaffold, validate, and submit notes through pull requests [knowledge/README.md:30-35](). Strict safety and quality rules prohibit the inclusion of game binaries, decompiled source dumps, or online cheating documentation [knowledge/README.md:36-41]().

For details on contribution rules, PR templates, and automation, see [Contributing Notes and Pull Requests](#5.2).

Sources: [knowledge/README.md:26-42]()

## Relationship with Other Components

The knowledge base interacts directly with the `um` CLI, agent skills, and repository CI checks. It provides the natural language context that agents use alongside engine playbooks in `skills/mod-any-game/references/engines/` [knowledge/README.md:13-14]().

Diagram: Knowledge Base Interaction Flow
```mermaid
graph TD
  KG[""knowledge/games/ and techniques/""] -->|indexed by| CLI[""um kb index (um CLI)""]
  CLI -->|produces| INDEX[""INDEX.md & index.json""]
  CLI -->|validates| CHECK[""um kb check""]
  AGENT[""AI Coding Agent""] -->|searches via| SEARCH[""um kb search""]
  SEARCH -->|reads| KG
  AGENT -->|contributes via| PR[""um kb pr""]
  PR -->|opens| GITHUB[""GitHub Pull Request""]
```
Sources: [knowledge/README.md:1-42](), [knowledge/INDEX.md:1-5]()

## Links to Child Pages

- **[Field Note Format and Index](#5.1)** — TEMPLATE.md structure, INDEX.md/index.json generation, front-matter schema and validation.
- **[Contributing Notes and Pull Requests](#5.2)** — CONTRIBUTING.md rules (no game files, no decompiled dumps), the PR template, and the um kb pr automation.
- **[Technique Notes](#5.3)** — The knowledge/techniques/ collection: oracles, bridge contracts, container/archive formats, decomp matching, safe automation, capture and compositing techniques.
- **[Game Notes by Engine and Route](#5.4)** — Highlights of knowledge/games/: IL2CPP/BepInEx loaders, UE3/UE4SS, native proxy DLLs, data mods and passthrough notes across 90+ titles.

---

