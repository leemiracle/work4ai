<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .github/PULL_REQUEST_TEMPLATE.md
- CHANGELOG.md
- CODESTYLE.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- LICENSE.txt
- MonoGame.Framework/Properties/AssemblyInfo.cs
- README-packages.md
- README.md
- REQUIREMENTS.md

</details>



MonoGame is an open-source, cross-platform re-implementation of Microsoft's XNA 4.x Framework [README.md:24-26](). It provides a comprehensive set of managed APIs and tooling for game development, allowing developers to build high-performance 2D and 3D games targeting desktop PCs, mobile devices, and gaming consoles using C# [README.md:24-43]().

## Purpose and Scope

This overview introduces the MonoGame framework, its high-level architecture, core systems, and development workflow. MonoGame enables developers to:
- Structure applications around a centralized game loop and modular component system [MonoGame.Framework/Properties/AssemblyInfo.cs:1-24]()
- Render hardware-accelerated 2D and 3D graphics across multiple platform backends [README.md:33-43]()
- Manage assets via a unified content building and runtime loading pipeline [README-packages.md:106-107]()
- Capture input uniformly across mice, keyboards, touch surfaces, and gamepads [CHANGELOG.md:50-52]()
- Execute platform-independent audio playback and mathematical operations [CHANGELOG.md:22-23]()

For details on building the source tree, required tooling, and directory layout, see [Getting Started and Repository Layout](#1.1). For information regarding the contribution workflow and coding standards, see [Contributing and Code Style](#1.2).

Sources: [README.md:24-43](), [MonoGame.Framework/Properties/AssemblyInfo.cs:1-24]()

---

## Framework Architecture

The framework is anchored by the central `Game` class (`MonoGame.Framework/Game.cs`), which coordinates subsystem initialization, manages the frame timing loop, and hosts platform-specific windowing and context implementations (`MonoGame.Framework/GamePlatform.cs`).

### Diagram: High-Level Architecture Entities
```mermaid
graph TD
    subgraph "Core Infrastructure"
        Game["Game"]
        GamePlatform["GamePlatform"]
        GameWindow["GameWindow"]
        GameComponentCollection["GameComponentCollection"]
    end

    subgraph "Runtime Subsystems"
        GraphicsDeviceManager["GraphicsDeviceManager"]
        GraphicsDevice["GraphicsDevice"]
        ContentManager["ContentManager"]
    end

    Game --> GamePlatform
    GamePlatform --> GameWindow
    Game --> GameComponentCollection
    Game --> GraphicsDeviceManager
    GraphicsDeviceManager --> GraphicsDevice
    Game --> ContentManager
```
Sources: [README.md:110-111](), [MonoGame.Framework/Properties/AssemblyInfo.cs:22-23]()

---

## Getting Started and Repository Layout

Building MonoGame from source requires a .NET SDK (minimum .NET 8, .NET 9+ recommended) [REQUIREMENTS.md:9](), Git with recursive submodules [README.md:103](), and platform-specific build dependencies such as Premake5 [REQUIREMENTS.md:54](). The codebase is structured into core runtime libraries, content tools, native interop components, and automated test suites.

For a comprehensive guide on setting up the workspace, prerequisite workloads, and mapping the root directory layout (`MonoGame.Framework`, `Content.Pipeline`, `Tools`, `native`, `Tests`, `build`, `Templates`), see [Getting Started and Repository Layout](#1.1).

Sources: [README.md:103-111](), [REQUIREMENTS.md:9-58]()

---

## Contributing and Code Style

MonoGame welcomes community contributions submitted against the `develop` branch via standard GitHub pull request workflows [CONTRIBUTING.md:11](). Contributors are expected to follow established Microsoft C# coding guidelines [CODESTYLE.md:7](), include unit tests for bug fixes or features [CONTRIBUTING.md:37](), and certify that contributions are original work [CONTRIBUTING.md:27-30]().

> [!IMPORTANT]
> The use of generative AI or Large Language Models (LLMs) for creating code, documentation, or content assets is strictly prohibited [CONTRIBUTING.md:30]().

For details on the review process, issue templates, coding style rules, and the Code of Conduct, see [Contributing and Code Style](#1.2).

Sources: [CONTRIBUTING.md:11-81](), [CODESTYLE.md:7-12](), [CODE_OF_CONDUCT.md:1-14]()

---

