<!-- source: DeepWiki mcp.deepwiki.com · repo Mininglamp-AI/Mano-P · page 1 Mano-P Overview · fetched 2026-11-16 -->

# Mano-P Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/logo.png](pics/logo.png)
- [pics/opensource_architecture_en.png](pics/opensource_architecture_en.png)
- [pics/opensource_architecture_zh.png](pics/opensource_architecture_zh.png)

</details>



**Mano-P** (where "Mano" is Spanish for "hand" and "P" stands for **Person** and **Party**) is a specialized GUI-VLA (Vision-Language-Action) agent project designed specifically for edge devices [README.md:36-40](). It represents a shift towards "AI for Personal," enabling individuals and organizations to deploy high-performance, private, and autonomous agents that interact with graphical user interfaces just as a human would.

The project bridges the gap between complex natural language instructions and precise execution in the **Code Entity Space** by utilizing a pure visual interaction model, eliminating the need for application-specific APIs [README.md:48-49]().

## Project Vision and Roadmap

Mano-P is developed with a vision of human-machine collaboration where personalized AI handles the "heavy lifting" of digital tasks [README_CN.md:36-37](). The project follows a three-phase open-source release strategy to cater to different developer needs:

| Phase | Target | Focus |
| :--- | :--- | :--- |
| **Phase 1** | Agent Enthusiasts | **Mano-CUA Skills**: Integration with tools like `Claude Code` and `OpenClaw` [README.md:41-42](). |
| **Phase 2** | Security-Conscious Developers | **Local SDK & Models**: Full local inference on Mac hardware (M4) to ensure data privacy [README.md:41-42](). |
| **Phase 3** | Advanced Researchers | **Training & Optimization**: Release of training methodologies, pruning (GSPruning), and quantization techniques [README.md:41-42](). |

For more details on the philosophy and roadmap, see [Project Vision and Key Highlights](#1.1).

## Main Capabilities

Mano-P 1.0 delivers four core capabilities that enable it to function as a robust digital assistant:

1.  **Complex GUI Automation**: Autonomous interaction with interfaces containing hundreds of elements [README.md:47]().
2.  **Cross-System Data Integration**: Extracting data via visual perception across different apps without APIs [README.md:48]().
3.  **Long-Task Planning**: Execution of enterprise-level workflows spanning dozens to hundreds of steps [README.md:49]().
4.  **Intelligent Report Generation**: Automatic creation of structured documents and summaries from task outcomes [README.md:50]().

For demonstrations of these capabilities in scenarios like `mano-afk` or commercial video systems, see [Main Capabilities and Use Case Demonstrations](#1.2).

## System and Code Entity Mapping

Mano-P operates by translating natural language goals into a sequence of executable actions. The following diagram illustrates how the system maps high-level intent to the underlying code entities and hardware execution layers.

### System Interaction Logic
This diagram bridges the user's intent to the `Mano-Action` training logic and the local `Mano-SDK` execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Instruction (Task Description)"]
    end

    subgraph "Inference & Logic (Code Entity Space)"
        VLA_Model["Mano-P 1.0 VLA Model"]
        ActionLoop["'Think-Act-Verify' Loop"]
        GSPruning["GSPruning (Visual Token Pruning)"]
        Quant["w4a16 Mixed-Precision Quantization"]
    end

    subgraph "Execution & Hardware"
        M4_Chip["Apple M4/M4 Pro Hardware"]
        ManoSDK["Mano-SDK Inference Framework"]
        LocalOS["MacOS GUI (Screen/Accessibility)"]
    end

    UserIntent -->|"Natural Language Input"| VLA_Model
    VLA_Model --> ActionLoop
    ActionLoop --> GSPruning
    GSPruning --> Quant
    Quant -->|"Inference Result"| ManoSDK
    ManoSDK -->|"GUI Action"| LocalOS
    LocalOS -->|"Visual Feedback (Screenshot)"| ActionLoop
```
Sources: [README.md:54-55](), [README.md:61-62](), [README_CN.md:40-41]()

## Technical Architecture Overview

Mano-P utilizes a two-layer architecture consisting of a **Client Execution Layer** and an **Inference Layer**. It is optimized for edge deployment, specifically targeting Apple Silicon (M4) and dedicated computing sticks [README.md:43-44]().

### Edge Deployment Performance
The system is optimized for high-speed local execution, achieving significant throughput even with large parameter models.

| Metric | Performance (Apple M4 Pro) |
| :--- | :--- |
| **Prefill Speed** | 476 tokens/s [README.md:61]() |
| **Decode Speed** | 76 tokens/s [README.md:61]() |
| **Peak Memory** | 4.3GB [README.md:61]() |
| **Quantization** | w4a16 mixed-precision [README.md:54]() |

### Closed-Loop Execution
The system follows a strict "Think-Act-Verify" cycle. This ensures that every action taken on the GUI is validated against the intended outcome before proceeding [README.md:54]().

```mermaid
graph LR
    subgraph "Execution Cycle"
        Capture["Screen Capture"]
        Prune["GSPruning"]
        Inference["Model Inference (Think)"]
        Action["GUI Action (Act)"]
        Verify["Verification (Verify)"]
    end

    Capture --> Prune
    Prune --> Inference
    Inference --> Action
    Action --> Verify
    Verify -- "Incomplete" --> Capture
    Verify -- "Success" --> End["Task Complete"]
```
Sources: [README.md:54-55](), [README_CN.md:53-54]()

## Benchmarks and Performance

Mano-P 1.0 has achieved industry-leading results across several Computer Use Agent (CUA) and Browser Use Agent (BUA) benchmarks:

*   **OSWorld**: Ranked **#1** among specialized GUI agent models with a **58.2% success rate**, outperforming competitors by over 13 percentage points [README.md:58]().
*   **WebRetriever**: Scored **41.7 NavEval**, surpassing major cloud models like Gemini 2.5 Pro and Claude 4.5 Computer Use [README.md:59]().

Detailed performance metrics across Perception, Cognition, and Saliency benchmarks can be found in the [Benchmark Performance](#5) child pages.

## Navigation

*   [Project Vision and Key Highlights](#1.1)
*   [Main Capabilities and Use Case Demonstrations](#1.2)
*   [System Architecture](#2)
*   [Integration Interfaces (Skills)](#3)
*   [Mano-Action Training Methodology](#4)

---
**Sources:**
- [README.md:1-63]()
- [README_CN.md:1-63]()

---

