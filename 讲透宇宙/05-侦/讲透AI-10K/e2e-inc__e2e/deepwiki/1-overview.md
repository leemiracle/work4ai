<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/examples-registry.yml](.github/workflows/examples-registry.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/site.yml](.github/workflows/site.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/mobile-benchmark/package.json](apps/mobile-benchmark/package.json)
- [apps/testbed/package.json](apps/testbed/package.json)
- [apps/web-benchmark/package.json](apps/web-benchmark/package.json)
- [docs/ci.mdx](docs/ci.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/index.mdx](docs/index.mdx)
- [docs/package.json](docs/package.json)
- [examples/icons/angular.svg](examples/icons/angular.svg)
- [package.json](package.json)
- [packages/decision/package.json](packages/decision/package.json)
- [packages/e2e/package.json](packages/e2e/package.json)
- [packages/kernel/package.json](packages/kernel/package.json)
- [packages/limrun/package.json](packages/limrun/package.json)
- [packages/mobile/package.json](packages/mobile/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/check-docs-examples.ts](scripts/check-docs-examples.ts)

</details>



`e2e` is an agentic end-to-end testing framework designed for web and mobile applications [README.md:15-15]. It bridges natural-language intent with deterministic test authoring, allowing developers to drive applications using AI agents while asserting exact application state with traditional locators and assertions in the same test file [README.md:15-28].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Goal["Natural Language Instruction ('upgrade to Pro')"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AgentAct["agent.act() [packages/e2e/src/agent/]"]
        ScreenQuery["screen.getByRole() [packages/e2e/src/locator/]"]
        Runner["Runner Engine [packages/e2e/src/run/]"]
        WebPkg["@e2e-dev/web [packages/web/]"]
        MobPkg["@e2e-dev/mobile [packages/mobile/]"]
    end

    Goal --> AgentAct
    AgentAct --> Runner
    ScreenQuery --> Runner
    Runner --> WebPkg
    Runner --> MobPkg
```

Sources: [README.md:15-28], [AGENTS.md:37-96], [packages/e2e/package.json:42-58]

## High-Level Architecture

The core framework is housed within the `packages/e2e` package, providing the test runner, CLI, SDK entrypoints, and the execution engine socket [AGENTS.md:37-59]. Platform capabilities (such as browser automation or mobile device emulation) are modularized into independent engine packages like `@e2e-dev/web` and `@e2e-dev/mobile` [AGENTS.md:77-92]. These packages communicate with core via well-defined wire contracts and JSON-RPC protocols [AGENTS.md:97-103], ensuring that core runner logic remains strictly decoupled from platform-specific automation implementations.

```mermaid
graph TD
    subgraph MonorepoLayout ["Monorepo Topology"]
        Root["e2e-monorepo [package.json]"]
        CorePkg["e2e [packages/e2e/]"]
        WebPkg["@e2e-dev/web [packages/web/]"]
        MobPkg["@e2e-dev/mobile [packages/mobile/]"]
        DecisionPkg["@e2e-dev/decision [packages/decision/]"]
        TestbedApp["apps/testbed [apps/testbed/]"]
    end

    Root --> CorePkg
    Root --> WebPkg
    Root --> MobPkg
    Root --> DecisionPkg
    Root --> TestbedApp
    CorePkg -.-> WebPkg
    CorePkg -.-> MobPkg
```

Sources: [CONTRIBUTING.md:88-98], [AGENTS.md:32-110], [package.json:11-40]

## Child Pages

The documentation is organized into focused child pages covering specific subsystems:

- **[Getting Started](#1.1)** — Installation guides, `npx e2e init` scaffolding, quickstart tutorials, `e2e.config.ts` setup, writing your first test, and using `e2e doctor`. For details, see [Getting Started](#1.1).
- **[Core Concepts](#1.2)** — Targets, engines, agent steps vs. locators, test verdicts, replay caching, fixtures, and page object model patterns. For details, see [Core Concepts](#1.2).
- **[Monorepo & Workspace Topology](#1.3)** — `pnpm` workspace structure, package boundaries across `packages/`, `apps/`, and `examples/`, build and release scripts, and changesets management. For details, see [Monorepo & Workspace Topology](#1.3).

Sources: [CONTRIBUTING.md:86-105], [README.md:38-44], [AGENTS.md:32-110]

---

