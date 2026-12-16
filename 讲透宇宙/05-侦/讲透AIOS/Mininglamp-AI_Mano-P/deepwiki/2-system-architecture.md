<!-- source: DeepWiki mcp.deepwiki.com · repo Mininglamp-AI/Mano-P · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/opensource_architecture_en.png](pics/opensource_architecture_en.png)
- [pics/opensource_architecture_zh.png](pics/opensource_architecture_zh.png)

</details>



Mano-P is built on a specialized **two-layer architecture** designed to bridge high-level natural language intent with low-level GUI manipulation. The system bifurcates operations between a **Client Execution Layer** (responsible for environmental interaction) and an **Inference Layer** (responsible for visual perception and planning). 

This architecture supports a flexible deployment model where inference can occur entirely on-device (Local Mode) or via a dedicated cloud endpoint (Cloud Mode), ensuring a balance between data privacy and computational throughput.

---

## High-Level Architecture Overview

The system operates as a closed-loop agent. It transforms user requirements into a sequence of visual observations and discrete actions.

### Two-Layer Structure
1.  **Client Execution Layer**: Handles screen capture, UI element pruning, and the execution of mouse/keyboard events. It manages the local environment state.
2.  **Inference Layer**: Houses the GUI-VLA (Vision-Language-Action) models. It processes visual inputs to generate the next logical step in a task.

### System Flow Diagram
The following diagram illustrates how the system components interact to bridge the gap between Natural Language and the GUI environment.

**Mano-P Component Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Task (Natural Language)"]
    end

    subgraph "Client Execution Layer (Local Device)"
        CUA["mano-cua (CLI Tool)"]
        Capture["Screen Capture Module"]
        Pruner["GSPruning (Visual Token Pruning)"]
        Executor["Action Executor (PyAutoGUI/Quartz)"]
    end

    subgraph "Inference Layer (Local or Cloud)"
        direction TB
        LocalModel["Mano-SDK (Local M4/Compute Stick)"]
        CloudModel["mano.mininglamp.com (Cloud API)"]
    end

    UserIntent --> CUA
    CUA --> Capture
    Capture --> Pruner
    Pruner --> LocalModel
    Pruner --> CloudModel
    LocalModel --> Executor
    CloudModel --> Executor
    Executor --> CUA
```
**Sources:** [README.md:34-54](), [README_CN.md:34-54]()

---

## Inference Modes: Local vs. Cloud

Mano-P is uniquely optimized for **Edge Deployment**, allowing the full Vision-Language-Action loop to run without internet connectivity.

### Local Mode (Privacy First)
Designed for high-security environments, Local Mode ensures that all screenshots and task data remain on the host machine.
*   **Hardware Support**: Optimized for Apple Silicon (M4 chip with 32GB+ RAM) and specialized USB 4.0 computing sticks.
*   **Optimization**: Utilizes `w4a16` mixed-precision quantization to fit large models into limited memory (approx. 4.3GB peak).
*   **Performance**: Achieves up to 476 tokens/s prefill on M4 Pro hardware.

### Cloud Mode (High Throughput)
For devices lacking local AI acceleration, Mano-P can route inference to `mano.mininglamp.com`. In this mode, only the task description and pruned screenshots are transmitted.

For more details on hardware and performance, see [Edge Deployment and Hardware Requirements](#2.2).

**Sources:** [README.md:58-62](), [README_CN.md:40-43](), [README_CN.md:57-61]()

---

## The Closed-Loop Execution Lifecycle

Mano-P employs a **"Think-Act-Verify"** loop to ensure task robustness. This cycle allows the agent to recover from UI errors or unexpected pop-ups.

### The Five-Stage Loop
1.  **Capture**: The system takes a high-resolution screenshot of the primary display.
2.  **Prune (GSPruning)**: The `GSPruning` algorithm reduces visual tokens by 75–87.5% while preserving critical UI spatial anchors.
3.  **Inference**: The VLA model analyzes the pruned image and task history to "Think" (reasoning) and "Act" (predicting coordinates and event types).
4.  **Action**: The predicted action (e.g., `click`, `type`, `scroll`) is executed via the local OS accessibility APIs.
5.  **Verify**: The system captures a new state to confirm the action had the intended effect.

For a deep dive into the logic of this loop, see [Execution Loop and Inference Modes](#2.1).

**Sources:** [README.md:52-54](), [README_CN.md:51-54]()

---

## Security and Data Constraints

The architecture is governed by a strict security model to prevent unauthorized data exfiltration:
*   **Single-Task Constraint**: The agent focuses on one primary display and one task at a time to prevent cross-context data leakage.
*   **Open-Source Auditability**: The core execution logic is open-source under Apache 2.0, allowing users to verify how screenshots are handled.
*   **User Confirmation**: Sensitive operations can be configured to require manual user approval via the Status Panel overlay.

For details on the security implementation, see [Data Privacy and Security Model](#2.3).

**Sources:** [README.md:41-41](), [README_CN.md:40-40]()

---

## Component Mapping (Code Space)

This diagram maps architectural concepts to the specific entities and endpoints used in the Mano-P codebase.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Local Codebase"
        CLI["mano-cua"]
        SDK["Mano-SDK"]
        PruneAlg["GSPruning Algorithm"]
    end

    subgraph "External/Hardware"
        CloudAPI["mano.mininglamp.com"]
        M4["Apple M4 / USB 4.0 Stick"]
    end

    CLI -- "calls" --> PruneAlg
    CLI -- "initializes" --> SDK
    SDK -- "runs on" --> M4
    CLI -- "optional fallback" --> CloudAPI
```
**Sources:** [README.md:40-43](), [README_CN.md:40-43]()

---

## Related Pages
*   [Execution Loop and Inference Modes](#2.1) — Detailed breakdown of the Capture-Prune-Inference-Action-Verify cycle.
*   [Edge Deployment and Hardware Requirements](#2.2) — Technical specifications for M4 and computing stick deployment.
*   [Data Privacy and Security Model](#2.3) — In-depth look at the local-first security architecture.

---

