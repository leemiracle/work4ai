<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 1 Artemis Overview · fetched 2026-11-19 -->

# Artemis Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/assets/androidworld_benchmark_comparison.png](docs/assets/androidworld_benchmark_comparison.png)
- [docs/assets/androidworld_leaderboard.png](docs/assets/androidworld_leaderboard.png)
- [docs/assets/artemis-banner-cn.png](docs/assets/artemis-banner-cn.png)
- [docs/assets/artemis-banner-en.png](docs/assets/artemis-banner-en.png)
- [docs/assets/artemis-banner-raw.jpg](docs/assets/artemis-banner-raw.jpg)
- [docs/assets/artemis-banner.png](docs/assets/artemis-banner.png)
- [docs/assets/artemis_architecture_diagram.png](docs/assets/artemis_architecture_diagram.png)
- [docs/assets/generate_banner.py](docs/assets/generate_banner.py)
- [docs/assets/workflow-1-prompt.png](docs/assets/workflow-1-prompt.png)
- [docs/assets/workflow-2-plan.png](docs/assets/workflow-2-plan.png)
- [docs/assets/workflow-3-exec.png](docs/assets/workflow-3-exec.png)
- [docs/assets/workflow-4-report.png](docs/assets/workflow-4-report.png)

</details>



Artemis is an autonomous mobile automation framework designed to let AI assistants and test suites operate real Android devices with human-like perception and decision-making [README.md:6-7](). It bridges the gap between high-level natural language intent and low-level device manipulation, achieving a 99%+ task completion rate on the industry-standard **AndroidWorld** benchmark [README.md:24-24](), [README.md:41-41]().

## Key Capabilities

*   **Cross-App Automation**: Artemis executes testing workflows and everyday tasks on Android based on natural language instructions [README.md:36-36](). It uses a multi-agent system to decompose complex, cross-app tasks (e.g., "Set a route in Maps and then play music on YouTube") into executable steps [README.md:31-32]().
*   **Multimodal Targeting**: The framework employs a "Dynamic-First, Coordinate-Fallback" engine, prioritizing element indices when available and falling back to coordinate and visual locating for custom interfaces. This ensures resilience against UI changes and resolution drift [README.md:37-37]().
*   **Self-Healing Execution**: A proprietary **Safety Net** mechanism monitors for interfering system popups or notification obstructions, automatically clearing them to maintain execution flow [README_CN.md:40-40]().
*   **Optimistic Pipeline**: To reduce latency, Artemis uses an asynchronous pipeline that decouples heavy LLM reasoning from device interactions, enabling step execution in as little as 3–5 seconds [README.md:39-39]().
*   **IDE Integration (MCP)**: Through the **Model Context Protocol (MCP)**, Artemis allows developers to drive physical devices directly from AI-powered IDEs like Antigravity, Claude Code, Cursor, and Windsurf [README.md:38-38](), [README.md:114-114]().

## System Architecture

Artemis is organized into several distinct layers, ranging from high-level agent orchestration to low-level hardware communication.

### Natural Language to Code Mapping

The following diagram illustrates how high-level concepts map to specific code entities within the Artemis framework.

**Entity Mapping: Intent to Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Check my battery level'"]
        Intent["Natural Language Intent"]
    end

    subgraph "Code Entity Space"
        AgentClass["Agent (sdk/artemis/agent.py)"]
        Pipeline["Pipeline (core/runtime/pipeline.py)"]
        Context["ArtemisContext (core/runtime/context.py)"]
        GraphRunner["GraphRunner (core/agents/pro/graph.py)"]
        ReactiveRunner["ReactiveRunner (core/agents/flash/runner.py)"]
        UnifiedController["UnifiedMobileController (core/device/controller.py)"]
    end

    Task --> AgentClass
    AgentClass --> Pipeline
    Pipeline --> Context
    Context --> GraphRunner
    Context --> ReactiveRunner
    GraphRunner --> UnifiedController
    ReactiveRunner --> UnifiedController
```
Sources: [sdk/artemis/agent.py:1-50](), [core/runtime/pipeline.py:1-40](), [core/runtime/context.py:1-30](), [core/agents/pro/graph.py:1-25](), [core/agents/flash/runner.py:1-25](), [core/device/controller.py:1-30]()

### Core Subsystems Relationship

The framework's internal flow is managed by the `Pipeline`, which coordinates between the AI agents and the physical device layer.

**Artemis Subsystem Interconnect**
```mermaid
graph LR
    subgraph "Interface Layer"
        CLI["CLI (artemis run)"]
        SDK["Python SDK (Agent.run)"]
        MCP["MCP Server (mcp_server/)"]
    end

    subgraph "Orchestration"
        Pipeline["Pipeline"]
        DataEngine["DataEngine (SQLite)"]
    end

    subgraph "Intelligence (Agents)"
        Flash["Flash Mode (Reactive)"]
        Pro["Pro Mode (LangGraph)"]
    end

    subgraph "Device Control"
        Driver["AndroidAdbDriver"]
        UIAuto["UIAutomatorClient"]
    end

    CLI & SDK & MCP --> Pipeline
    Pipeline <--> Flash & Pro
    Pipeline --> DataEngine
    Flash & Pro --> Driver
    Driver --> UIAuto
```
Sources: [README.md:105-108](), [core/runtime/pipeline.py:50-100](), [core/data_engine/engine.py:1-30](), [core/device/driver/android_adb.py:1-40]()

## Supported Interfaces

Artemis provides multiple ways to interact with its automation engine:

| Interface | Primary Use Case | Key Code Entry Point |
| :--- | :--- | :--- |
| **CLI** | Manual task execution and debugging | `artemis/cli/main.py` |
| **Python SDK** | Integrating Artemis into custom scripts | `sdk/artemis/agent.py` |
| **Web UI** | Real-time monitoring and trace replay | `admin_console/server.py` |
| **MCP Server** | Driving devices from AI-powered IDEs | `mcp_server/server.py` |

## Getting Started

To begin using Artemis, you must have an Android device with USB Debugging enabled or an emulator running. The framework provides a one-click setup script (`start.sh` or `start.bat`) that handles all toolchain dependencies including ADB, scrcpy, FFmpeg, and Python (`uv`) [README.md:78-81]().

For detailed setup instructions, see **[Getting Started & Installation](#1.1)**.

## Configuration

Artemis behavior, including model selection (Gemini, Claude, GPT-4o) and agent parameters, is controlled via the `artemis.jsonc` file [README.md:23-23]().

For a full reference of settings, see **[Configuration Reference](#1.2)**.

---
**Child Sections:**
*   [Getting Started & Installation](#1.1)
*   [Configuration Reference](#1.2)

---

