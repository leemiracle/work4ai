<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 10 Build, CI/CD, and Code Quality · fetched 2026-11-16 -->

# Build, CI/CD, and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/standard-schema-dependency.md](.changeset/standard-schema-dependency.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/coverage-gate-core.test.ts](scripts/coverage-gate-core.test.ts)
- [scripts/coverage-gate-core.ts](scripts/coverage-gate-core.ts)
- [scripts/coverage-gate-v8.ts](scripts/coverage-gate-v8.ts)
- [scripts/coverage-gate.ts](scripts/coverage-gate.ts)
- [tests/publicTypeDependencies.test.ts](tests/publicTypeDependencies.test.ts)

</details>



## Purpose and Scope

This page provides an overview of the build pipeline, continuous integration and deployment (CI/CD) pipelines, release orchestration via Changesets, and code quality-gate tooling in `scripts/` [package.json:57-84](). Sandcastle maintains rigorous standards through automated typechecking, build verification, public API reports, lint ratchets, and coverage floors.

As a parent page, this overview covers the high-level architecture. For detailed technical specifications, see the child pages:
- [Build and Package Configuration](#10.1)
- [Quality Gates: Lint Ratchet and Coverage](#10.2)
- [GitHub Actions and Release Process](#10.3)
- [Documentation, ADRs, and Design Notes](#10.4)

Sources: [package.json:57-84](), [.github/workflows/ci.yml:1-63]()

---

## Build and Package Configuration

The build pipeline compiles TypeScript sources from `src/` into distributable CJS/ESM modules in `dist/` using `tsup` [package.json:58](). Package configuration defines an explicit export map for core entrypoints and optional sandbox providers [package.json:8-53](), binary mapping for the `sandcastle` CLI [package.json:54-56](), peer dependencies for isolated container providers [package.json:131-137](), and post-build verification scripts such as public type checks and API reports [package.json:59,82-83]().

For details on `package.json` scripts, export maps, `tsconfig.json`/`tsup.config.ts`, dist output, public API exports and api-report, peer dependencies, and dependency-cruiser checks, see [Build and Package Configuration](#10.1).

```mermaid
graph TD
  subgraph "Build_Pipeline"
    ["package.json"] -- "runs" --> ["tsup"]
    ["tsup"] -- "compiles" --> ["src/index.ts"]
    ["src/index.ts"] -- "outputs" --> ["dist_directory"]
    ["postbuild"] -- "runs" --> ["scripts/check-public-types-effect-free.mjs"]
  end

  subgraph "Code_Entity_Space"
    ["tsup"] --> ["package.json_build_script"]
    ["dist_directory"] --> ["package.json_exports"]
    ["scripts/check-public-types-effect-free.mjs"] --> ["package.json_postbuild"]
  end
```

Sources: [package.json:1-158]()

---

## Quality Gates: Lint Ratchet and Coverage

Sandcastle enforces strict code quality through custom ratchet scripts located in `scripts/` [package.json:66-81](). The lint ratchet tracks and prevents regression against established baseline rule violations across source files, test casts, and git configurations. Concurrently, coverage gates ensure that refactored or migrated legacy test suites maintain line-coverage floors enforced via Istanbul and V8 raw coverage mapping [scripts/coverage-gate.ts:1-32]().

For details on `lint-ratchet.ts`, baseline JSON files, `coverage-gate.ts`, `coverage-floor.ts`, oxlint/biome configurations, and `.sandcastle/CODING_STANDARDS.md`, see [Quality Gates: Lint Ratchet and Coverage](#10.2).

```mermaid
graph TD
  subgraph "Quality_Gate_Toolset"
    ["npm_run_lint"] -- "invokes" --> ["scripts/lint-ratchet.ts"]
    ["npm_run_coverage_gate"] -- "invokes" --> ["scripts/coverage-gate.ts"]
    ["scripts/coverage-gate.ts"] -- "reads" --> ["scripts/coverage-gate-core.ts"]
    ["scripts/coverage-gate.ts"] -- "uses" --> ["scripts/coverage-gate-v8.ts"]
  end

  subgraph "Verification_Space"
    ["scripts/lint-ratchet.ts"] -- "checks" --> ["package.json"]
    ["scripts/coverage-gate.ts"] -- "validates" --> ["src/"]
  end
```

Sources: [package.json:66-81](), [scripts/coverage-gate.ts:1-53](), [scripts/coverage-gate-core.ts:1-5]()

---

## GitHub Actions and Release Process

Continuous integration workflows execute on GitHub Actions across Linux (`ubuntu-latest`), Windows (`windows-latest`), and macOS (`macos-latest`) runners [.github/workflows/ci.yml:26,72,97](). These jobs validate formatting via Biome [,.github/workflows/ci.yml:36](), enforce Bubblewrap containment constraints on Linux [.github/workflows/ci.yml:41-46](), execute typechecking [.github/workflows/ci.yml:47](), generate API reports [.github/workflows/ci.yml:56](), and run Vitest project suites [.github/workflows/ci.yml:61,89,105](). Additionally, Changesets handles versioning and publishing to npm [package.json:73](), while self-hosted agent workflows automate issue implementation and code review.

For details on the CI workflow, Changesets-driven release workflow, and agent-driven workflows (`implement`, `implement-pr`, `review`, `explore`, `update-branch`), see [GitHub Actions and Release Process](#10.3).

```mermaid
graph TD
  subgraph "GitHub_Actions_Workflows"
        [".github/workflows/ci.yml"] -- "runs on push/PR" --> ["ubuntu-latest"]
        [".github/workflows/ci.yml"] -- "runs on windows" --> ["windows-latest"]
        [".github/workflows/ci.yml"] -- "runs on macos" --> ["macos-latest"]
  end

  subgraph "Release_And_Agents"
        ["Changesets"] -- "publishes via" --> ["package.json"]
        ["Agent_Workflows"] -- "triggers" --> ["implement.ts"]
  end
```

Sources: [.github/workflows/ci.yml:1-105](), [package.json:73]()

---

## Documentation, ADRs, and Design Notes

Project knowledge is preserved through structured markdown documentation stored in `docs/` and `.sandcastle/`. This includes user guides (`docs/guide/`), contributor documents (`docs/agents/`), Architecture Decision Records (`docs/adr/`), and temporary design notes (`ideas/`, `plans/`, `research/`).

For details on the markdown documentation set, `toc.json`, contributor guides, and the ADR index, see [Documentation, ADRs, and Design Notes](#10.4).

Sources: [.sandcastle/implement-prompt.md:1-62]()

---

