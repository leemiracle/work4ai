<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · page 7 Repository Infrastructure · fetched 2026-11-16 -->

# Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/engines/misc-engines.md](.agents/skills/mod-any-game/references/engines/misc-engines.md)
- [.claude/skills/mod-any-game/references/engines/misc-engines.md](.claude/skills/mod-any-game/references/engines/misc-engines.md)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/media/badges/discord.png](docs/media/badges/discord.png)
- [knowledge/TEMPLATE.md](knowledge/TEMPLATE.md)
- [knowledge/games/project-zomboid/b42-20-modlist-preset-and-world-load-errors.md](knowledge/games/project-zomboid/b42-20-modlist-preset-and-world-load-errors.md)
- [knowledge/games/the-dark-legions/reloaded-single-dll-fix.md](knowledge/games/the-dark-legions/reloaded-single-dll-fix.md)
- [knowledge/games/world-of-warcraft/client-texture-crashes-and-mpq.md](knowledge/games/world-of-warcraft/client-texture-crashes-and-mpq.md)
- [knowledge/games/world-of-warcraft/hd-character-customization.md](knowledge/games/world-of-warcraft/hd-character-customization.md)
- [knowledge/games/world-of-warcraft/retail-armour-on-the-335a-client.md](knowledge/games/world-of-warcraft/retail-armour-on-the-335a-client.md)
- [skills/mod-any-game/references/engines/misc-engines.md](skills/mod-any-game/references/engines/misc-engines.md)

</details>



This section outlines the core infrastructure supporting the *universal-modder* repository. It covers essential aspects such as Continuous Integration (CI) for automated testing, management of branding and documentation media, licensing terms, and developer conventions. This page gives a high-level overview of these foundational elements and points to dedicated child pages for detailed information.

---

## Continuous Integration (CI) and Tests

The repository employs GitHub Actions for its CI pipeline, primarily defined in `[.github/workflows/test.yml:1-27]`. This workflow runs on every push and pull request, executing a comprehensive suite of automated checks across the codebase, including `tests/` and CLI command groups. Key steps in the workflow include checking out code, setting up `astral-sh/setup-uv`, installing `ffmpeg`, running `pytest` on `tests/`, verifying CLI help pages, and checking the knowledge base and publishing rules.

```mermaid
---
title: "CI Pipeline Execution Flow"
---
flowchart TD
  A["Push / Pull Request"] --> B["GitHub Actions workflow [.github/workflows/test.yml:1-27]"]
  B --> C["Setup UV environment [astral-sh/setup-uv@v4]"]
  C --> D["Install ffmpeg via apt [test.yml:14-20]"]
  D --> E["Run pytest suite [tests/]"]
  E --> F["Verify CLI group help flags [bin/um]"]
  F --> G["Validate knowledge base [bin/um kb check --index]"]
  G --> H["Publish guardrails check [bin/um publish check .]"]
```

Sources: `[.github/workflows/test.yml:1-26]()`

For a comprehensive explanation of the CI setup, test suites, and how CLI and knowledge base checks are implemented, see child page [CI and Tests](#7.1).

---

## Branding, Docs Media and Licensing

The repository contains a set of media assets used for branding and documentation, including banners, logos, wordmarks, badges (e.g., `docs/media/badges/discord.png`), and pipeline illustrations. These assets live in the `docs/media/` directory and are referenced throughout the documentation and project websites to establish a consistent visual identity alongside automated workflows like star-chart generators.

The project is released under the [MIT License](), providing a permissive framework for using, modifying, and distributing the codebase and its documentation media.

```mermaid
---
title: "Repository Media and License Mapping"
---
flowchart LR
  subgraph "Media & Branding Space"
    M1["Docs Media Directory [docs/media/]"]
    M2["Badges and Icons [docs/media/badges/discord.png]"]
  end
  subgraph "Governance Space"
    L1["MIT License [LICENSE]"]
  end
  M1 -. "Visual Identity" .-> L1
  M2 -. "Project Badges" .-> L1
```

Sources: `[docs/media/badges/discord.png:1-15]()`, `[LICENSE]()`

Full details about the available media assets, their placement, font usage, star-chart workflows, and the terms that govern their use are documented in the child page [Branding, Docs Media and Licensing](#7.2).

---

## Developer Conventions and Ecosystem Integration

The repository infrastructure is structured to support the modular components of the *universal-modder* framework:

- **Agent Skills**: Defined under `skills/` and `.agents/skills/`.
- **CLI Tooling**: Python scripts under `um/` exposed via `bin/um`.
- **Knowledge Base**: Markdown field notes stored in `knowledge/`.

The CI pipeline guarantees that changes across skills, CLI modules, and knowledge base indexes adhere to repository standards before merging.

```mermaid
---
title: "Infrastructure to Core Components Binding"
---
graph LR
  subgraph "Infrastructure [.github/workflows/test.yml]"
    CI["test.yml Pipeline"]
    LIC["MIT License [LICENSE]"]
  end

  subgraph "Core Components"
    SK["Agent Skills [skills/]"]
    CL["CLI Tooling [um/]"]
    KB["Knowledge Base [knowledge/]"]
  end

  CI --> SK
  CI --> CL
  CI --> KB
  LIC -. governs .-> SK
  LIC -. governs .-> CL
  LIC -. governs .-> KB
```

Sources: `[.github/workflows/test.yml:1-26]()`, `[LICENSE]()`

---

## Navigation to Detailed Child Pages

This page serves as a gateway to the deeper technical documentation on repository infrastructure elements:

- For full details on the automation and CI testing mechanisms, including the test directory layout and knowledge base check commands, see [CI and Tests](#7.1).
- For extensive coverage on branding media assets, fonts, documentation images, star-charts, and the licensing framework, see [Branding, Docs Media and Licensing](#7.2).

---

# Summary

The *universal-modder* repository infrastructure brings together automated CI pipelines (`test.yml`), curated visual branding assets (`docs/media/`), and a permissive MIT license (`LICENSE`). These foundational elements ensure that agent skills, CLI tooling, and the shared knowledge base remain robust, consistent, and open for community contribution.

---

Sources:  
- `[.github/workflows/test.yml:1-26]()`  
- `[docs/media/badges/discord.png:1-15]()`  
- `[LICENSE]()`

---

