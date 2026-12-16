<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [blog/app-use.md](blog/app-use.md)
- [blog/bringing-computer-use-to-the-web.md](blog/bringing-computer-use-to-the-web.md)
- [blog/build-your-own-operator-on-macos-1.md](blog/build-your-own-operator-on-macos-1.md)
- [blog/build-your-own-operator-on-macos-2.md](blog/build-your-own-operator-on-macos-2.md)
- [blog/cloud-windows-ga-macos-preview.md](blog/cloud-windows-ga-macos-preview.md)
- [blog/composite-agents.md](blog/composite-agents.md)
- [blog/computer-use-agents-for-growth-hacking.md](blog/computer-use-agents-for-growth-hacking.md)
- [blog/cua-hackathon.md](blog/cua-hackathon.md)
- [blog/cua-vlm-router.md](blog/cua-vlm-router.md)
- [blog/hud-agent-evals.md](blog/hud-agent-evals.md)
- [blog/human-in-the-loop.md](blog/human-in-the-loop.md)
- [blog/inside-macos-window-internals.md](blog/inside-macos-window-internals.md)
- [blog/introducing-cua-cloud-containers.md](blog/introducing-cua-cloud-containers.md)
- [blog/lume-to-containerization.md](blog/lume-to-containerization.md)
- [blog/sandboxed-python-execution.md](blog/sandboxed-python-execution.md)
- [blog/training-computer-use-models-trajectories-1.md](blog/training-computer-use-models-trajectories-1.md)
- [blog/ubuntu-docker-support.md](blog/ubuntu-docker-support.md)
- [blog/windows-sandbox.md](blog/windows-sandbox.md)
- [docs/README.md](docs/README.md)
- [docs/component-release-workflow.md](docs/component-release-workflow.md)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [libs/cua-bench/tasks/winarena_adapter/infra/docs/Development-Tips.md](libs/cua-bench/tasks/winarena_adapter/infra/docs/Development-Tips.md)
- [libs/cua-driver/tests/runners/windows-sandbox/README.md](libs/cua-driver/tests/runners/windows-sandbox/README.md)
- [libs/cua-driver/tests/runners/windows-sandbox/run-tests-in-sandbox.ps1](libs/cua-driver/tests/runners/windows-sandbox/run-tests-in-sandbox.ps1)
- [libs/cua-driver/tests/runners/windows-sandbox/sandbox-runner.ps1](libs/cua-driver/tests/runners/windows-sandbox/sandbox-runner.ps1)
- [libs/cua-driver/tests/runners/windows/README.md](libs/cua-driver/tests/runners/windows/README.md)
- [libs/cua-driver/tests/runners/windows/run-all.ps1](libs/cua-driver/tests/runners/windows/run-all.ps1)
- [libs/lume/README.md](libs/lume/README.md)
- [libs/lume/src/Server/Server.swift](libs/lume/src/Server/Server.swift)
- [libs/lumier/.dockerignore](libs/lumier/.dockerignore)
- [libs/lumier/Dockerfile](libs/lumier/Dockerfile)
- [libs/lumier/README.md](libs/lumier/README.md)
- [libs/lumier/src/bin/entry.sh](libs/lumier/src/bin/entry.sh)
- [libs/lumier/src/config/constants.sh](libs/lumier/src/config/constants.sh)
- [libs/lumier/src/hooks/on-logon.sh](libs/lumier/src/hooks/on-logon.sh)
- [libs/lumier/src/lib/utils.sh](libs/lumier/src/lib/utils.sh)
- [libs/lumier/src/lib/vm.sh](libs/lumier/src/lib/vm.sh)
- [scripts/docs-generators/runner.test.ts](scripts/docs-generators/runner.test.ts)
- [scripts/docs-generators/runner.ts](scripts/docs-generators/runner.ts)

</details>



Cua is an open-source framework and platform for building and orchestrating Computer-Use Agents (CUAs)—autonomous AI systems that interact with native desktop applications, browsers, and operating system interfaces through visual understanding and action execution. The platform unifies local virtual machines, background computer-use drivers, core SDKs in Rust, Python, and TypeScript, and specialized decision models.

This page introduces the high-level architecture of the Cua platform, its core subsystems, execution environments, evaluation frameworks, and repository resources.

Sources: [README.md:1-110](), [docs/content/docs/index.mdx:1-40]()

## Core Platform Pillars

The Cua ecosystem is structured around several tightly integrated components:

- **Cua Spaces:** A desktop application (`apps/cua-spaces-macos`, `libs/cua-spacesd`) that provisions full desktop environments (macOS VMs, Linux, and Omarchy images) locally or in cloud environments for humans and agents. It supports features like app teleportation, multi-cursor multiplayer, and agent-ready in-VM daemons [README.md:67-90]().
- **Cua Driver (`cua-driver`):** A cross-platform Rust background computer-use daemon (`libs/cua-driver`) that operates native desktop apps and browsers on macOS, Windows, and Linux via accessibility APIs (AX/SkyLight, UIA/Win32, AT-SPI/X11/Wayland) without stealing foreground focus [README.md:93-112]().
- **Cua Rust SDK & CLI (`libs/cua`):** The core Rust workspace powering the `cua` command-line interface, sandbox/space management, agent threads, mesh networking, keyvault, and media streaming protocols [AGENTS.md:55-57]().
- **Agent & Sandbox SDKs:** High-level abstractions (`cua-agent`, `cua-sandbox`) providing `ComputerAgent`, `Sandbox`, and `Computer` classes for managing agent execution loops, screenshot parsing, model communication, and environment lifecycles [blog/build-your-own-operator-on-macos-2.md:7-40]().
- **Lume VM Management (`libs/lume`):** A Swift-based CLI and framework for creating and managing macOS and Linux virtual machines on Apple Silicon using Apple's `Virtualization.framework`, complete with unattended installation presets and HTTP API endpoints [libs/lume/README.md:1-50](), [libs/lume/src/Server/Server.swift:1-160]().
- **CUA-S1 Specialist Models (`libs/cua-s1`):** Small, specialized System-1 decision models and LoRA adapters optimized for rapid GUI decision-making and pixel-level element grounding [README.md:60-63]().
- **Cua Bench (`libs/cua-bench`):** A benchmarking framework providing Gym-like environment interfaces (`Environment`), task lifecycles, and evaluation pipelines for agent validation and reinforcement learning (`libs/cua-bench-rl`) [README.md:48-61]().

Sources: [README.md:25-112](), [libs/lume/README.md:1-50](), [libs/lume/src/Server/Server.swift:1-160]()

## System Architecture & Code Entity Mapping

The following diagram bridges conceptual platform components ("Natural Language Space") to their concrete implementation classes and directories ("Code Entity Space").

### Platform Component to Code Entity Mapping

```mermaid
graph TB
    subgraph "Python SDK Layer - libs/python"
        CA["ComputerAgent\n(libs/python/cua_agent/agent.py)"]
        Comp["Computer\n(libs/python/cua_computer/computer.py)"]
        SB["Sandbox\n(libs/python/cua_sandbox/sandbox.py)"]
    end

    subgraph "Rust Core & Driver - libs/cua"
        CLI["cua CLI\n(libs/cua/crates/cua-cli)"]
        Daemon["cua-driver\n(libs/cua-driver)"]
        Server["cua-spacesd\n(libs/cua/crates/cua-spacesd)"]
    end

    subgraph "VM & Container Management"
        LumeCtrl["LumeController\n(libs/lume/src/Lume.swift)"]
        VMM["cua-vmm\n(libs/cua/crates/cua-vmm)"]
    end

    CA -->|"invokes tool loop"| Comp
    Comp -->|"communicates via HTTP/WS"| Server
    SB -->|"provisions via"| VMM
    CLI -->|"manages VMs via"| LumeCtrl
    Daemon -->|"synthesizes input via"| Server
```

Sources: [README.md:67-112](), [AGENTS.md:49-60](), [libs/lume/src/Server/Server.swift:126-180]()

## Execution Data Flow

When a `ComputerAgent` executes a task, actions flow through the high-level Python SDK, cross the transport layer, hit the in-VM daemon or background driver, and invoke native operating system accessibility primitives.

### Action Execution Data Flow

```mermaid
sequenceDiagram
    participant Agent as "ComputerAgent\n(cua_agent)"
    participant Comp as "Computer\n(cua_computer)"
    participant Transport as "Sandbox Transport\n(HTTP/WS API)"
    participant Daemon as "cua-spacesd / driver\n(libs/cua-spacesd)"
    participant OS as "OS Accessibility API\n(AX / UIA / AT-SPI)"

    Agent->>Comp: "run(task_instruction)"
    Comp->>Transport: "POST /cmd {action: 'click', x, y}"
    Transport->>Daemon: "gRPC / HTTP Request"
    Daemon->>OS: "Synthesize Input Event"
    OS-->>Daemon: "Execution Result"
    Daemon-->>Transport: "JSON Response {status: 'ok'}"
    Transport-->>Comp: "Return Result"
    Comp-->>Agent: "Action Completed"
```

Sources: [blog/build-your-own-operator-on-macos-2.md:130-155](), [libs/lume/src/Server/Server.swift:36-87]()

## Repository Directory Structure & Reference Resources

The Cua repository is organized into distinct subdirectories supporting development, documentation, and extension:

| Directory | Purpose |
| :--- | :--- |
| `docs/` | Curated user guides, API references, Diátaxis-structured documentation, and Next.js/Fumadocs site source [docs/README.md:1-98]() |
| `blog/` | Developer tutorials, architectural deep dives (e.g., VLM router, operator builds), and release announcements [blog/cua-vlm-router.md:1-190](), [blog/build-your-own-operator-on-macos-2.md:1-155]() |
| `docs/rfcs/` | Architectural design proposals, protocol definitions, and specification documents [AGENTS.md:17-25]() |
| `samples/` & `examples/` | Standalone demonstration applications, TypeScript/Swift/Python scenarios, and multi-cursor driver demos [README.md:25-61]() |
| `skills/` | Pre-packaged agent skill sets and capability manifests [AGENTS.md:55-60]() |

Sources: [docs/README.md:1-98](), [blog/cua-vlm-router.md:1-190](), [AGENTS.md:17-60]()

---

