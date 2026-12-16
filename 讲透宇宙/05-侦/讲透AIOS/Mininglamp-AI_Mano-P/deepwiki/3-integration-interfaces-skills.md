<!-- source: DeepWiki mcp.deepwiki.com · repo Mininglamp-AI/Mano-P · page 3 Integration Interfaces (Skills) · fetched 2026-11-16 -->

# Integration Interfaces (Skills)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



Mano-P provides three distinct usage forms through the **Mano-Skill** ecosystem to cater to different developer needs, ranging from AI agent integration to local SDK development. These interfaces allow users to leverage the GUI-VLA model's capabilities for complex automation and cross-system data integration [README.md:40-41]().

### Three Usage Forms

The integration is divided into three progressive phases, each targeting a specific developer audience:

1.  **Mano-CUA (CLI Tool)**: Targeted at Agent enthusiasts and script developers. It provides a command-line interface to execute Computer Use Agent (CUA) tasks, helping overcome manual intervention bottlenecks [README.md:41-41]().
2.  **Mano-Client (Python SDK)**: Targeted at developers with high security requirements. This interface provides local SDK components to build custom skills and tools that run inference entirely on-device (e.g., Mac mini) [README.md:41-41]().
3.  **Mano-Skill (Agent Integration)**: Targeted at users of AI agents like Claude Code or OpenClaw. This allows external agents to autonomously invoke Mano-P as a tool/skill [README.md:41-41]().

### Integration Ecosystem Overview

The following diagram illustrates how different developer interfaces interact with the underlying Mano-P execution layer.

**Mano-P Integration Flow**
```mermaid
graph TD
    subgraph "Developer Space"
        CLI["mano-cua (CLI)"]
        SDK["ManoClient (Python SDK)"]
        Agent["AI Agents (Claude Code/OpenClaw)"]
    end

    subgraph "Mano-P Execution Layer"
        Skill["Mano-Skill Interface"]
        VLA["GUI-VLA Model (Mano-P 1.0)"]
        Loop["Execution Loop (Think-Act-Verify)"]
    end

    CLI --> Skill
    SDK --> Skill
    Agent --> Skill
    Skill --> VLA
    VLA --> Loop
    Loop --> OS["macOS GUI / Apps"]
```
Sources: [README.md:40-43](), [README.md:53-54]()

---

## 3.1 mano-cua: CLI Tool

The `mano-cua` tool is a command-line interface designed for quick deployment and batch processing. It is installed via Homebrew and manages its own isolated Python 3.13 virtual environment to ensure stability. It is the primary interface for users who want to run automated tasks via shell scripts or manual terminal commands.

For details, see [mano-cua: CLI Tool](#3.1).

**Sources:** [README.md:41-41]()

---

## 3.2 mano-client: Python SDK

The `mano-client` is a planned Python SDK that provides a high-level programmatic interface to the Mano-P system. By using the `ManoClient` class, developers can integrate GUI automation directly into their Python applications. It supports both synchronous and asynchronous execution modes, allowing for complex task orchestration and real-time feedback through callbacks.

For details, see [mano-client: Python SDK](#3.2).

**Sources:** [README.md:41-41]()

---

## 3.3 mano-skill: ClawHub / AI Agent Integration

Mano-Skill enables seamless integration with the AI agent ecosystem. It can be installed via the ClawHub CLI or manually added to agent command directories. This interface allows agents like Claude Code to perceive the screen and perform actions autonomously, bridging the gap between natural language reasoning and desktop GUI execution.

For details, see [mano-skill: ClawHub / AI Agent Integration](#3.3).

**Sources:** [README.md:41-41]()

---

## Permission Requirements and Status Panel

To function correctly, all Mano-P interfaces require specific macOS system permissions and provide visual feedback via a Status Panel.

### System Permissions
Because Mano-P operates through "pure visual interaction" [README.md:48-48](), it requires:
*   **Screen Recording**: Necessary for the model to capture screenshots for the "Capture" phase of the execution loop [README.md:54-54]().
*   **Accessibility**: Required to simulate mouse clicks, keystrokes, and other GUI interactions across the system.

### Status Panel
During execution, Mano-P displays an overlay known as the **Status Panel**. This panel provides real-time transparency into the agent's "Think-Act-Verify" reasoning cycle [README.md:54-54]().

**Interface to System Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Task["'Open Excel and create a report'"]
    end

    subgraph "Code Entity Space"
        ManoSkill["Mano-Skill / Tool Definition"]
        Inference["Inference (mano.mininglamp.com or Local)"]
        Action["Action Execution (Mouse/Keyboard)"]
    end

    Task --> ManoSkill
    ManoSkill --> Inference
    Inference --> Action
    Action -- "Visual Feedback" --> Panel["Status Panel Overlay"]
```
Sources: [README.md:47-50](), [README.md:54-54](), [README.md:60-60]()

---

