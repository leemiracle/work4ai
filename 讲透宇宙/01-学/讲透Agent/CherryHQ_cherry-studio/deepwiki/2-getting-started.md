<!-- source: DeepWiki mcp.deepwiki.com · repo CherryHQ/cherry-studio · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gh-create-pr/SKILL.md](.agents/skills/gh-create-pr/SKILL.md)
- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/0_bug_report.yml](.github/ISSUE_TEMPLATE/0_bug_report.yml)
- [.github/ISSUE_TEMPLATE/1_feature_request.yml](.github/ISSUE_TEMPLATE/1_feature_request.yml)
- [.github/ISSUE_TEMPLATE/2_question.yml](.github/ISSUE_TEMPLATE/2_question.yml)
- [.github/ISSUE_TEMPLATE/3_others.yml](.github/ISSUE_TEMPLATE/3_others.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/issue-management.yml](.github/workflows/issue-management.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/main/core/application/README.md](src/main/core/application/README.md)
- [src/main/core/lifecycle/README.md](src/main/core/lifecycle/README.md)

</details>



This page serves as the entry point for users and developers working with Cherry Studio. It provides a high-level guide to initial setup, development prerequisites, project organization, and contribution workflows. For detailed step-by-step procedures or in-depth technical documentation, please refer to the corresponding child pages.

Sources: [README.md:1-8](), [CONTRIBUTING.md:1-5]()

## 2.1. Installation and Setup

Cherry Studio is a cross-platform desktop client available on Windows, macOS, and Linux, supporting multiple LLM providers out of the box. End users can run the application without complex environment setup, leveraging pre-built binaries [README.md:37,84]().

On first launch, users configure provider API keys or connect to local inference runtimes like Ollama or LM Studio for local model support [README.md:55-57](). This step is essential to enable AI interactions and model integrations.

For platform-specific installation instructions, system requirements, and first-run configuration guidance, see the dedicated page [Installation and Setup](#2.1).

Sources: [README.md:37-58]()

---

## 2.2. Build and Development

Developers looking to build or develop Cherry Studio locally must ensure Node.js and `pnpm` versions align with those pinned in the `package.json` manifest to maintain compatibility and consistent environment setup [CLAUDE.md:66]().

The build system revolves around `electron-vite`, which coordinates bundling and packaging for the multi-process Electron architecture. Development scripts include `dev` for hot-reload development, `build` for production packaging, and `release` for creating distributable app versions.

Versioning and change management utilize `.changeset/` directories, which orchestrate semantic version bumps and changelog generation. Platform-specific assets and binaries reside in the `build/` directory.

The monorepo is organized as a `pnpm` workspace, consolidating multiple packages, including core application parts and UI components.

**Build Pipeline & Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        DevServer["Development Server"]
        ProductionBuild["Production Build Pipeline"]
        PackageVersioning["Package Versioning"]
    end

    subgraph "Code_Entity_Space"
        DevScript["package.json (scripts)"]
        BuildScript["package.json (scripts)"]
        ViteConfig["electron.vite.config.ts"]
        ChangesetDir[".changeset/"]
        BuildAssetsDir["build/"]
    end

    DevServer --> DevScript
    ProductionBuild --> BuildScript
    ProductionBuild --> ViteConfig
    PackageVersioning --> ChangesetDir
    ProductionBuild --> BuildAssetsDir
```

For comprehensive detail on environment setup, build commands, the Electron-Vite pipeline, changelogs, and mono-repo workspace layout, see [Build and Development](#2.2).

Sources: [CLAUDE.md:66-72](), [CONTRIBUTING.md:27-29](), [electon.vite.config.ts:1-89]()

---

## 2.3. Project Structure

Cherry Studio is organized as a monorepo containing the various Electron application layers along with shared and packaged resources.

- **Main process source code** resides under `src/main`—the backend Electron core.
- **Renderer process** (frontend UI) is in `src/renderer`.
- **Preload scripts** that bridge main and renderer securely live in `src/preload`.
- **Shared monorepo packages** like UI components, AI SDK modules, and provider registries are contained in the `packages/` directory.
- Configuration files such as `tsconfig.node.json` and `tsconfig.web.json` define compiler settings for server and client code respectively.

**Monorepo Layout & Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        MainProcess["Main Process Logic"]
        RendererFrontend["Frontend UI"]
        IPCBridge["IPC Security Bridge (Preload)"]
        SharedPackages["Shared Monorepo Packages"]
    end

    subgraph "Code_Entity_Space"
        MainDir["src/main/main.ts"]
        RendererDir["src/renderer/"]
        PreloadDir["src/preload/preload.ts"]
        PackagesDir["packages/ui/"]
        ConfigMain["tsconfig.node.json"]
        ConfigWeb["tsconfig.web.json"]
    end

    MainProcess --> MainDir
    RendererFrontend --> RendererDir
    IPCBridge --> PreloadDir
    SharedPackages --> PackagesDir
    MainDir --> ConfigMain
    RendererDir --> ConfigWeb
```

For an in-depth exposition of the monorepo structure, directory roles, and key configs, see [Project Structure](#2.3).

Sources: [electron.vite.config.ts:92-107](), [tsconfig.node.json:8-25](), [tsconfig.web.json:9-26]()

---

## 2.4. Contributing Guidelines

Contributing to Cherry Studio involves adherence to a structured branching strategy targeting the `main` branch for active development, and the use of cryptographically signed commits with Developer Certificate of Origin (DCO) sign-off [CLAUDE.md:58-60](), [CONTRIBUTING.md:52-59]().

Automated workflows validate commits and handle issue and pull request lifecycle management. The repository contains skill directories such as `.agents/skills/` and `.claude/skills/` to provide programmable developer assistant tooling.

A notable example is the `gh-create-pr` skill, which automates pull-request creation by populating the required sections of the repository's pull request template defined in `.github/pull_request_template.md`, ensuring compliance with repository policy [.agents/skills/gh-create-pr/SKILL.md:1-102](), [.github/pull_request_template.md:1-61]().

For detailed instructions on contributing code, branching strategy, working with skills, participation in the Developer Co-creation Program, and release process, see [Contributing Guidelines](#2.4).

Sources: [CLAUDE.md:58-60](), [CONTRIBUTING.md:52-59](), [.github/pull_request_template.md:1-61](), [.agents/skills/gh-create-pr/SKILL.md:1-102]()

---

# Summary Diagram: "Getting Started" Topics & Code Artefacts

```mermaid
graph TB
    subgraph "Getting Started Sections"
        Install["2.1 Installation and Setup"]
        BuildDev["2.2 Build and Development"]
        ProjectStruct["2.3 Project Structure"]
        Contrib["2.4 Contributing Guidelines"]
    end

    subgraph "Code/Resource Artefacts"
        Readme["README.md"]
        Claude["CLAUDE.md"]
        ContribDoc["CONTRIBUTING.md"]
        PrTemplate[".github/pull_request_template.md"]
        SkillsDir[".agents/skills/gh-create-pr/SKILL.md"]
        BuildScripts["package.json scripts"]
        ViteConf["electron.vite.config.ts"]
        TsConfigNode["tsconfig.node.json"]
        TsConfigWeb["tsconfig.web.json"]
        SrcMain["src/main/"]
        SrcRenderer["src/renderer/"]
        SrcPreload["src/preload/"]
        PackagesDir["packages/"]
    end

    Install -->|User Setup Guide| Readme
    BuildDev --> BuildScripts
    BuildDev --> ViteConf
    BuildDev --> Claude
    ProjectStruct --> SrcMain
    ProjectStruct --> SrcRenderer
    ProjectStruct --> SrcPreload
    ProjectStruct --> PackagesDir
    ProjectStruct --> TsConfigNode
    ProjectStruct --> TsConfigWeb
    Contrib --> ContribDoc
    Contrib --> PrTemplate
    Contrib --> SkillsDir
    Contrib --> Claude
```

Sources: All above sources

---

This page forms the gateway to more detailed technical and operational documentation. Please refer to each linked child page for step-by-step instructions, code exploration, and development workflow details.

---

