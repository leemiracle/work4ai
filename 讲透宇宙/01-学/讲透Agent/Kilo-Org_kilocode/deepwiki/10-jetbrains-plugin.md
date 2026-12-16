<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 10 JetBrains Plugin · fetched 2026-11-13 -->

# JetBrains Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/prepare-jetbrains-release.yml](.github/workflows/prepare-jetbrains-release.yml)
- [.github/workflows/publish-jetbrains-bundled.yml](.github/workflows/publish-jetbrains-bundled.yml)
- [.github/workflows/publish-jetbrains.yml](.github/workflows/publish-jetbrains.yml)
- [.kilo/skills/icon-jetbrains/SKILL.md](.kilo/skills/icon-jetbrains/SKILL.md)
- [.kilo/skills/icon-jetbrains/examples.md](.kilo/skills/icon-jetbrains/examples.md)
- [.kilo/skills/icon-jetbrains/palette.md](.kilo/skills/icon-jetbrains/palette.md)
- [.kilo/skills/release-jetbrains/script/check-pin.ts](.kilo/skills/release-jetbrains/script/check-pin.ts)
- [.kilo/skills/release-jetbrains/script/pin-common.ts](.kilo/skills/release-jetbrains/script/pin-common.ts)
- [.kilo/skills/release-jetbrains/script/set-pin.ts](.kilo/skills/release-jetbrains/script/set-pin.ts)
- [.opencode/opencode.jsonc](.opencode/opencode.jsonc)
- [AGENTS.md](AGENTS.md)
- [packages/kilo-jetbrains/AGENTS.md](packages/kilo-jetbrains/AGENTS.md)
- [packages/kilo-jetbrains/CHANGELOG.md](packages/kilo-jetbrains/CHANGELOG.md)
- [packages/kilo-jetbrains/README.md](packages/kilo-jetbrains/README.md)
- [packages/kilo-jetbrains/RELEASING.md](packages/kilo-jetbrains/RELEASING.md)
- [packages/kilo-jetbrains/backend/build.gradle.kts](packages/kilo-jetbrains/backend/build.gradle.kts)
- [packages/kilo-jetbrains/backend/src/main/kotlin/ai/kilocode/backend/cli/KiloProps.kt](packages/kilo-jetbrains/backend/src/main/kotlin/ai/kilocode/backend/cli/KiloProps.kt)
- [packages/kilo-jetbrains/backend/src/main/kotlin/ai/kilocode/backend/cli/KiloRepoCli.kt](packages/kilo-jetbrains/backend/src/main/kotlin/ai/kilocode/backend/cli/KiloRepoCli.kt)
- [packages/kilo-jetbrains/backend/src/test/kotlin/ai/kilocode/backend/cli/KiloRepoCliTest.kt](packages/kilo-jetbrains/backend/src/test/kotlin/ai/kilocode/backend/cli/KiloRepoCliTest.kt)
- [packages/kilo-jetbrains/build-tasks/src/main/kotlin/GenerateOpenApiSpecTask.kt](packages/kilo-jetbrains/build-tasks/src/main/kotlin/GenerateOpenApiSpecTask.kt)
- [packages/kilo-jetbrains/build-tasks/src/main/kotlin/StageRepoCliTask.kt](packages/kilo-jetbrains/build-tasks/src/main/kotlin/StageRepoCliTask.kt)
- [packages/kilo-jetbrains/build.gradle.kts](packages/kilo-jetbrains/build.gradle.kts)
- [packages/kilo-jetbrains/gradle.properties](packages/kilo-jetbrains/gradle.properties)
- [packages/kilo-jetbrains/package.json](packages/kilo-jetbrains/package.json)
- [packages/kilo-jetbrains/script/build-version.sh](packages/kilo-jetbrains/script/build-version.sh)
- [packages/kilo-vscode/script/sbom.ts](packages/kilo-vscode/script/sbom.ts)
- [packages/opencode/AGENTS.md](packages/opencode/AGENTS.md)
- [script/jetbrains-release-pr.ts](script/jetbrains-release-pr.ts)
- [script/jetbrains-release-validate.ts](script/jetbrains-release-validate.ts)
- [script/kilocode/sbom/scan.ts](script/kilocode/sbom/scan.ts)

</details>



## Purpose and scope

`packages/kilo-jetbrains` is the IntelliJ Platform plugin package for Kilo. It provides an IDE client for the Kilo CLI and uses a split-mode architecture that separates shared contracts, frontend UI, and backend services. This parent page outlines those boundaries, the build and CLI packaging model, and the release path; the child pages cover implementation details. [packages/kilo-jetbrains/README.md:1-5]() [packages/kilo-jetbrains/AGENTS.md:5-13]()

Sources: [packages/kilo-jetbrains/README.md:1-5](); [packages/kilo-jetbrains/AGENTS.md:5-13]()

---

## Architecture Overview

The plugin is organized as three Gradle modules: `shared/`, `frontend/`, and `backend/`. The root `plugin.xml` supplies metadata and module `<content>` wiring; module descriptors register their own services and extensions. In broad terms, the frontend presents the IDE experience, the backend connects to CLI services, and the shared module carries the boundary between them. [packages/kilo-jetbrains/AGENTS.md:5-13]()

**From plugin responsibilities to module descriptors**

```mermaid
flowchart LR
    subgraph "Plugin responsibilities"
        A["IDE-facing UI"]
        B["Frontend/backend boundary"]
        C["CLI and workspace services"]
    end
    subgraph "Gradle module descriptors"
        D["kilo.jetbrains.frontend.xml"]
        E["kilo.jetbrains.shared.xml"]
        F["kilo.jetbrains.backend.xml"]
    end
    A --> D
    B --> E
    C --> F
```

Sources: [packages/kilo-jetbrains/AGENTS.md:5-13]()

**From user-facing product to repository package**

```mermaid
flowchart LR
    A["Kilo coding assistant in JetBrains IDEs"]
    B["packages/kilo-jetbrains"]
    C["Gradle IntelliJ Platform plugin"]
    D["kilo serve CLI backend"]
    A --> B
    B --> C
    C --> D
```

The README identifies the package as an AI coding agent plugin for JetBrains IDEs and describes the backend’s use of a pinned Kilo CLI release. [packages/kilo-jetbrains/README.md:1-5]() [packages/kilo-jetbrains/README.md:47-55]()

Sources: [packages/kilo-jetbrains/README.md:1-5](); [packages/kilo-jetbrains/README.md:47-55]()

### Module structure

The three modules are `shared/`, `frontend/`, and `backend/`, with descriptors `kilo.jetbrains.shared.xml`, `kilo.jetbrains.frontend.xml`, and `kilo.jetbrains.backend.xml`. These descriptors must stay aligned with the `<content>` block in the root `plugin.xml`. [packages/kilo-jetbrains/AGENTS.md:5-13]()

For the backend services and shared RPC layer, see [JetBrains Build and Backend Services](#10.1). For the Swing/Kotlin frontend and session experience, see [JetBrains Session UI](#10.2). [packages/kilo-jetbrains/AGENTS.md:5-13]()

Sources: [packages/kilo-jetbrains/AGENTS.md:5-13]()

---

## Gradle Build System and CLI Bundling

The package uses Gradle and the IntelliJ Platform Gradle plugin. The root build configuration defines plugin version selection, release checks, and changelog handling. The backend build config generates an OpenAPI specification and Kotlin client sources, and defines tasks for obtaining or staging CLI assets. [packages/kilo-jetbrains/build.gradle.kts:88-103]() [packages/kilo-jetbrains/build.gradle.kts:134-154]() [packages/kilo-jetbrains/backend/build.gradle.kts:19-27]() [packages/kilo-jetbrains/backend/build.gradle.kts:64-76]() [packages/kilo-jetbrains/backend/build.gradle.kts:100-127]()

| Build concern | High-level behavior |
|---|---|
| Plugin version | Selected from Gradle properties or a `jetbrains/v<version>` tag; production builds require a valid release version. |
| CLI mode | `kilo.cli.pinned` defaults to `true`; unpinned local-repository CLI mode is development-only and blocked for production builds. |
| CLI assets | Backend tasks can generate a CLI OpenAPI spec, build and stage a local CLI, stage pinned release assets, or write checksums. |
| Local run | `runIdeSplitMode` launches the split frontend/backend sandbox; `runIde` is for a monolithic sandbox. |
| Local checks | The package documents `./gradlew typecheck` and `./gradlew test`. |

Sources: [packages/kilo-jetbrains/build.gradle.kts:88-103](); [packages/kilo-jetbrains/backend/build.gradle.kts:19-27](); [packages/kilo-jetbrains/backend/build.gradle.kts:64-127](); [packages/kilo-jetbrains/README.md:85-99](); [packages/kilo-jetbrains/AGENTS.md:67-77]()

### CLI packaging modes

For ordinary local and production builds, the README says the plugin archive does not bundle CLI binaries: the backend downloads the pinned release for the host platform when connecting. The backend build also defines tasks for staging a local repository CLI or pinned release assets, with the pinned setting required for release builds. [packages/kilo-jetbrains/README.md:47-75]() [packages/kilo-jetbrains/backend/build.gradle.kts:25-27]() [packages/kilo-jetbrains/backend/build.gradle.kts:78-117]() [packages/kilo-jetbrains/gradle.properties:3-6]()

Sources: [packages/kilo-jetbrains/README.md:47-75](); [packages/kilo-jetbrains/backend/build.gradle.kts:25-27](); [packages/kilo-jetbrains/backend/build.gradle.kts:78-117](); [packages/kilo-jetbrains/gradle.properties:3-6]()

### Release workflow

The `publish-jetbrains` workflow runs for an eligible merged release PR or a manual dispatch. It validates release metadata, checks out the release tag, installs the build toolchain, verifies publishing secrets, then builds, signs, and verifies the plugin before preparing release notes and resolving the archive. [`.github/workflows/publish-jetbrains.yml:36-67]() [`.github/workflows/publish-jetbrains.yml:93-117]() [`.github/workflows/publish-jetbrains.yml:143-183]()

For detailed Gradle tasks, backend service responsibilities, CLI parsing, and release/CI behavior, see [JetBrains Build and Backend Services](#10.1). [packages/kilo-jetbrains/AGENTS.md:67-77]()

Sources: [`.github/workflows/publish-jetbrains.yml:36-67](); [`.github/workflows/publish-jetbrains.yml:93-117](); [`.github/workflows/publish-jetbrains.yml:143-183](); [packages/kilo-jetbrains/AGENTS.md:67-77]()

---

## Session UI and Component Model

The frontend is a Kotlin/Swing module. The package guidance requires standard Swing and IntelliJ Platform components, and directs UI work to use the Event Dispatch Thread (EDT); it also describes an incremental component model rather than rebuilding the UI for every state change. [packages/kilo-jetbrains/AGENTS.md:27-35]() [packages/kilo-jetbrains/AGENTS.md:56-65]()

**From session experience to frontend implementation area**

```mermaid
flowchart LR
    subgraph "Session experience"
        A["Chat transcript"]
        B["Prompt and interaction"]
        C["IDE-native presentation"]
    end
    subgraph "Plugin architecture"
        D["frontend module"]
        E["shared module boundary"]
    end
    A --> D
    B --> D
    C --> D
    D --> E
```

Sources: [packages/kilo-jetbrains/AGENTS.md:5-13](); [packages/kilo-jetbrains/AGENTS.md:27-35]()

For the session controllers and views, rendering, prompt UI, settings, history, and localization, see [JetBrains Session UI](#10.2). [packages/kilo-jetbrains/AGENTS.md:79-87]()

Sources: [packages/kilo-jetbrains/AGENTS.md:79-87]()

---

## Agent Manager Integration

The JetBrains Agent Manager is a child-page topic covering worktree orchestration and session-oriented UI. This overview links it as a companion feature area without detailing its controllers or panels. [packages/kilo-jetbrains/AGENTS.md:5-13]()

For `AgentManagerPanel`, `WorktreeController`, worktree RPC, session editor panels, and active list views, see [JetBrains Agent Manager](#10.3). [packages/kilo-jetbrains/AGENTS.md:5-13]()

Sources: [packages/kilo-jetbrains/AGENTS.md:5-13]()

---

## Child Pages

- [JetBrains Build and Backend Services](#10.1) — Gradle build, backend services, shared RPC API, CLI data and binary handling, and CI/publish workflows. [packages/kilo-jetbrains/backend/build.gradle.kts:19-27]() [packages/kilo-jetbrains/AGENTS.md:67-77]()
- [JetBrains Session UI](#10.2) — Swing/Kotlin session interface, message and tool views, markdown, prompt controls, settings, history, and localization. [packages/kilo-jetbrains/AGENTS.md:27-35]() [packages/kilo-jetbrains/AGENTS.md:79-87]()
- [JetBrains Agent Manager](#10.3) — Agent Manager panels, worktree control, worktree RPC, session editor panels, and active lists. [packages/kilo-jetbrains/AGENTS.md:5-13]()

Sources: [packages/kilo-jetbrains/backend/build.gradle.kts:19-27](); [packages/kilo-jetbrains/AGENTS.md:5-13](); [packages/kilo-jetbrains/AGENTS.md:27-35](); [packages/kilo-jetbrains/AGENTS.md:67-87]()

---

