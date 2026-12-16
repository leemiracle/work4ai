<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 2 CLI Reference (`ft`) · fetched 2026-11-19 -->

# CLI Reference (`ft`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [python/freetoken/launch.py](python/freetoken/launch.py)

</details>



The `ft` command-line interface is the primary entry point for interacting with the FreeToken ecosystem. It provides a unified toolset for serving models, managing runtime resources, integrating with coding agents, and calibrating hardware performance.

## Command Overview

The `ft` binary follows a subcommand pattern: `ft <command> [args]`. All commands support the `--help` flag for inline documentation [docs/cli.md:1-18]().

| Command | Purpose |
| :--- | :--- |
| `ft serve` | Starts the inference engine and API server (OpenAI/Anthropic compatible) |
| `ft shell` | Interactive TUI for chatting with a local or remote server |
| `ft ctl` | Control-plane utility for live status queries and pool resizing |
| `ft daemon` | Torch-free supervisor for persistent engine management |
| `ft launch` | Automated configuration and launching of third-party coding agents |
| `ft checkpoint` | Conversion utility for HuggingFace to FTW (FreeToken Weight) format |
| `ft bench bw` | Hardware calibration for hybrid MoE execution |

### System Mapping: CLI to Code Entities

The following diagram maps CLI subcommands to their respective implementation entry points and core configuration classes.

**CLI Entry Point Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["ft CLI"]
        SERVE["Server Subcommand"]
        CTL["Control Subcommand"]
        LAUNCH["Agent Launcher"]
    end

    subgraph "Code Entity Space"
        FT_MAIN["freetoken.main:main"]
        S_ARGS["ServerArgs class"]
        E_ARGS["EngineConfig class"]
        F_MGR["FrontendManager class"]
        L_CTX["LaunchContext class"]
    end

    CLI --> FT_MAIN
    FT_MAIN -->|"ft serve"| S_ARGS
    S_ARGS -->|"Inherits"| E_ARGS
    FT_MAIN -->|"ft ctl"| F_MGR
    FT_MAIN -->|"ft launch"| L_CTX
```
Sources: [python/freetoken/server/args.py:14-15](), [python/freetoken/launch.py:66-72](), [docs/cli.md:7-14]()

---

## Core Subcommands

### `ft serve` and Server Configuration
`ft serve` initializes the `Engine` and starts the HTTP frontend. While it requires only the `--model` flag, it offers extensive tuning for memory ratios, attention backends, and Mixture-of-Experts (MoE) execution strategies [docs/cli.md:20-28]().

For detailed flag references, automatic backend resolution, memory sizing, and multimodal flags, see [`ft serve` and Server Configuration](#2.1).

### `ft shell`, `ft ctl`, and `ft daemon`
These tools manage the operational lifecycle of the server:
*   **`ft shell`**: An interactive terminal interface that connects to a running server or launches an inline session [docs/cli.md:10]().
*   **`ft ctl`**: A control-plane tool that communicates with the server via HTTP to query stats or trigger live resource adjustments [docs/cli.md:11]().
*   **`ft daemon`**: A torch-free supervisor designed for long-running deployments.

For usage patterns, control-plane APIs, and daemon supervision details, see [`ft shell`, `ft ctl`, and `ft daemon`](#2.2).

### `ft launch`: Coding Agent Integration
`ft launch` simplifies the use of local LLMs with coding agents like **Claude Code**, **Codex**, and **OpenCode**. It handles environment sanitization by clearing cloud API keys (e.g., `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) to prevent accidental billing, configuration patching, and context-window synchronization [python/freetoken/launch.py:37-47](), [docs/cli.md:12]().

For a complete guide on how agent integrations are configured, see [`ft launch`: Coding Agent Integration](#2.3).

### `ft checkpoint` and `ft bench bw`
These utilities optimize the data path between storage, RAM, and GPU:
*   **`ft checkpoint`**: Converts HuggingFace `safetensors` into the `FTW` format, which supports `O_DIRECT` aligned loading for near-line-speed model initialization [docs/cli.md:13]().
*   **`ft bench bw`**: Profiles PCIe and host-RAM bandwidth to calibrate the `hybrid` MoE backend [docs/cli.md:14]().

For conversion guides and benchmarking procedures, see [`ft checkpoint` and `ft bench bw`](#2.4).

---

## System Integration Diagram

This diagram illustrates how the various CLI tools interact with the core FreeToken Engine and the underlying hardware.

**CLI to Engine Interaction**
```mermaid
graph LR
    subgraph "User Interface"
        USER_CMD["ft serve/ctl"]
    end

    subgraph "FreeToken Engine"
        SCHED["Scheduler class"]
        C_MGR["CacheManager class"]
        MOE_EXEC["CpuMoeExecutor / Fused Kernels"]
    end

    subgraph "Hardware"
        GPU["VRAM / GPU"]
        CPU["Host RAM / CPU"]
    end

    USER_CMD -->|"Configures"| SCHED
    USER_CMD -->|"Resizes via /v1/cache/rebuild"| C_MGR
    USER_CMD -->|"Profiles (bench bw)"| MOE_EXEC
    MOE_EXEC -->|"Offload Weights"| CPU
    MOE_EXEC -->|"Compute"| GPU
```
Sources: [python/freetoken/scheduler/cache.py:32-63](), [docs/cli.md:70-90](), [python/freetoken/server/args.py:80-93]()

---

