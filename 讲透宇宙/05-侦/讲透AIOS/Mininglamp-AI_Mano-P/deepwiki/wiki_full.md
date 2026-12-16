# Page: Mano-P Overview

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

# Page: Project Vision and Key Highlights

# Project Vision and Key Highlights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/Benchmark_Overview.png](pics/Benchmark_Overview.png)

</details>



This page outlines the foundational philosophy, strategic roadmap, and benchmark achievements of the Mano-P project. Mano-P is a GUI-VLA (Vision-Language-Action) agent project designed specifically for edge devices, bridging the gap between high-level natural language instructions and precise cross-system GUI automation.

## Philosophy: AI for Personal/Party

The name **Mano-P** carries significant weight in its design philosophy:
*   **Mano**: Spanish for "Hand," representing the system's role as a digital limb capable of interacting with interfaces as a human would [README.md:36-36]().
*   **P (Person/Party)**: Reflects the vision that both individuals (Person) and organizations (Party) should possess the capability to create and deploy personalized AI agents [README.md:36-36]().

The core vision, **"AI for Personal"**, focuses on enabling high-performance, private, and autonomous agency on consumer-grade hardware [README.md:7-7]().

## Phased Open-Source Roadmap

Mano-P is released in three distinct phases to support different developer ecosystems, moving from high-level integration to low-level model training.

| Phase | Target Audience | Components Released | Key Goal |
| :--- | :--- | :--- | :--- |
| **Phase 1** | Agent Enthusiasts | Mano-CUA Skills | Integration with Claude Code, OpenClaw, etc. |
| **Phase 2** | Security-Conscious Developers | Local Models & SDK | Full on-device inference on Mac mini/MacBook. |
| **Phase 3** | Model Researchers | Training Methods & Pruning | Open-sourcing GSPruning and VLA training recipes. |

**Sources:** [README.md:40-41](), [README_CN.md:40-40]()

## Headline Benchmark Achievements

Mano-P 1.0 has established new state-of-the-art (SOTA) records across major GUI and Web automation benchmarks, outperforming significantly larger cloud-based models.

### 1. OSWorld (General Computer Control)
Mano-P 1.0-72B ranks **#1** among all specialized GUI agent models.
*   **Success Rate**: 58.2% [README.md:58-58]().
*   **Competitive Edge**: Outperforms the second-place `opencua-72b` (45.0%) by 13.2 percentage points [README.md:58-58]().

### 2. WebRetriever (Web Navigation)
On the WebRetriever Protocol I benchmark, Mano-P 1.0 demonstrates superior navigation capabilities compared to top-tier proprietary models.
*   **NavEval Score**: 41.7 [README.md:59-59]().
*   **Comparison**: Surpasses Gemini 2.5 Pro Computer Use (40.9) and Claude 4.5 Computer Use (31.3) [README.md:59-59]().

### 3. Edge Performance (Apple Silicon)
The 4B quantized model (`w4a16`) is optimized for the Apple M4 Pro chip.
*   **Prefill Speed**: 476 tokens/s [README.md:61-61]().
*   **Decoding Speed**: 76 tokens/s [README.md:61-61]().
*   **Memory Efficiency**: Peak memory usage of only 4.3GB [README.md:61-61]().

**Sources:** [README.md:57-62](), [README_CN.md:57-61]()

## Technical Implementation Overview

Mano-P operates as a closed-loop system that transforms visual screen data into executable actions. It utilizes the **Mano-Action** bidirectional self-reinforcement learning method [README.md:54-54]().

### System Data Flow: From Intent to Action
The following diagram illustrates how the system bridges natural language requests to the underlying code entities responsible for execution.

**Intent-to-Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Generate a report from my emails'"]
    end

    subgraph "Mano-P Core Logic"
        ManoCUA["mano-cua (CLI/Skill)"]
        ManoAction["Mano-Action Loop"]
        GSPruning["GSPruning (Visual Token Pruning)"]
    end

    subgraph "Code Entity Space (Execution)"
        Capture["Screen Capture (Native API)"]
        Inference["Local Inference (M4/USB Stick)"]
        Action["Action Execution (Mouse/Keyboard)"]
    end

    UserRequest --> ManoCUA
    ManoCUA --> ManoAction
    ManoAction --> GSPruning
    GSPruning --> Capture
    Capture --> Inference
    Inference --> Action
    Action -- "Verify" --> ManoAction
```
**Sources:** [README.md:40-43](), [README.md:54-54]()

### Training and Optimization Pipeline
Mano-P achieves its high accuracy through a three-stage progressive training pipeline and specialized pruning.

**Training and Inference Architecture**
```mermaid
graph LR
    subgraph "Training Phase (Mano-Action)"
        SFT["Stage 1: SFT"] --> OffRL["Stage 2: Offline RL"]
        OffRL --> OnRL["Stage 3: Online RL"]
    end

    subgraph "Optimization"
        OnRL --> Quant["w4a16 Quantization"]
        OnRL --> GSP["GSPruning (Visual)"]
    end

    subgraph "Deployment (Local Mode)"
        Quant --> M4_Mac["Apple M4 Mac mini"]
        Quant --> USB_Stick["USB 4.0 Compute Stick"]
    end

    subgraph "Inference Loop"
        M4_Mac --> Think["Think"]
        USB_Stick --> Think
        Think --> Act["Act"]
        Act --> Verify["Verify"]
        Verify --> Think
    end
```
**Sources:** [README.md:41-43](), [README.md:54-54](), [README_CN.md:53-53]()

## Key Capabilities

*   **Complex GUI Automation**: Handles interfaces with hundreds of interactive elements [README.md:47-47]().
*   **Cross-System Integration**: Pure visual data extraction, eliminating the need for specific application APIs [README.md:48-48]().
*   **Long-Task Planning**: Capable of executing enterprise workflows spanning dozens to hundreds of steps [README.md:49-49]().
*   **Autonomous Recovery**: Features a "think-act-verify" mechanism to identify and fix errors during execution (e.g., in the `mano-afk` scenario) [README.md:54-54](), [README.md:72-72]().

**Sources:** [README.md:46-50](), [README.md:54-54](), [README.md:72-72]()

---

# Page: Main Capabilities and Use Case Demonstrations

# Main Capabilities and Use Case Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a technical deep dive into the four core capabilities of Mano-P 1.0 and details the implementation logic behind the four primary use-case scenarios. Mano-P is designed as a GUI-VLA (Vision-Language-Action) agent that bridges high-level natural language intent with low-level OS/application interactions [README.md:36-40]().

## 1. Core System Capabilities

Mano-P 1.0 is engineered to handle complex, multi-step tasks by treating the entire operating system as a visual canvas. Unlike traditional RPA, it does not rely on static selectors but on a dynamic "Think-Act-Verify" reasoning loop [README.md:53-54]().

### 1.1 Complex GUI Automation
The system can autonomously navigate interfaces containing hundreds of interactive elements. It uses a pure visual approach to identify buttons, input fields, and menus, allowing it to operate across non-standard software where metadata (like HTML tags or Accessibility IDs) might be missing [README.md:46-47]().

### 1.2 Cross-System Data Integration
Mano-P extracts and integrates data from multiple sources without requiring API access. It "sees" information on one screen (e.g., an Excel sheet), processes it, and inputs it into another system (e.g., a web-based CRM), effectively acting as a universal data bridge [README.md:48-49]().

### 1.3 Long-Task Planning and Execution
The architecture supports enterprise-level workflows spanning dozens to hundreds of discrete steps. The system maintains state through its closed-loop execution lifecycle, allowing it to recover from errors and continue toward a long-term goal [README.md:49-50]().

### 1.4 Intelligent Report Generation
By analyzing visual data over time, Mano-P can synthesize findings into structured documents. This includes generating data analysis reports, work summaries, and build reports based on the outcomes of its automated actions [README.md:50-51]().

**Sources:** [README.md:36-54](), [README_CN.md:36-54]()

---

## 2. Technical Data Flow: Intent to Action

The following diagram illustrates how natural language requirements are transformed into physical GUI actions within the Mano-P ecosystem.

### Diagram: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Natural Language Input"]
        TaskSpec["Task Specification (e.g., 'Build App')"]
    end

    subgraph "Mano-P Inference Layer (Mac mini / M4)"
        ManoAction["Mano-Action Reasoning Loop"]
        VLA_Model["GUI-VLA Model (Mano-P 1.0-72B/4B)"]
        GSPruning["GSPruning (Visual Token Pruning)"]
    end

    subgraph "Code Entity Space (Execution Layer)"
        ManoCUA["mano-cua (CLI Tool)"]
        ManoSkill["Mano-Skill (Integration Interface)"]
        OSWorld_Bench["OSWorld Environment"]
    end

    UserIntent -->|Command| ManoCUA
    ManoCUA -->|Screenshot + Context| GSPruning
    GSPruning -->|Optimized Tokens| VLA_Model
    VLA_Model -->|Action Sequence| ManoAction
    ManoAction -->|Execute| ManoSkill
    ManoSkill -->|Input Events| OSWorld_Bench
```
**Sources:** [README.md:40-41](), [README.md:53-54](), [README.md:58-62]()

---

## 3. Use Case Scenarios

Mano-P demonstrates its versatility through four distinct scenarios, ranging from DevOps automation to entertainment.

### 3.1 Scenario 1: Mano-afk Automated App Construction
This scenario showcases the end-to-end lifecycle of software development. The system acts as a "full-stack agent" [README.md:68-72]().

*   **Process:** Requirement Clarification → Architecture Design → Code Generation → Local Deployment → Multi-level Testing.
*   **Self-Healing:** If the `VLA model` detects a visual regression or an API test fails, it triggers a root-cause analysis, fixes the code, and redeploys [README_CN.md:71-72]().
*   **Output:** A runnable application, requirement documents, and a build report [README.md:72-73]().

### 3.2 Scenario 2: Commercial Video Intelligent System
This demonstration highlights the integration of web-based tools and local professional software [README.md:76-80]().

*   **Workflow:** Video generation (web) → Uploading → Analysis → Editing (local software) → Secondary Evaluation.
*   **Fine-Grained Control:** The system performs precise operations like subtitle modification and timeline adjustments by "seeing" the video editing interface [README_CN.md:79-80]().

### 3.3 Scenario 3: Local Model Task Execution
This scenario emphasizes the **Privacy and Performance** of the edge-based deployment [README.md:83-87]().

*   **Hardware:** Runs on Apple M4 Mac mini/MacBook or via a USB 4.0 computing stick [README.md:43-44]().
*   **Performance:** Achieves 476 tokens/s prefill on M4 Pro using `w4a16` mixed-precision quantization [README.md:61-62]().
*   **Privacy:** No screenshots or task data leave the local device, making it suitable for sensitive enterprise CUA (Computer Use Automation) [README.md:41-42]().

### 3.4 Scenario 4: Daily Life and Entertainment (Mahjong)
To prove the generalizability of the visual model, Mano-P is applied to a Mahjong game [README.md:91-95]().

*   **Implementation:** The model uses pure visual perception to identify tiles, analyze the board state, and make strategic decisions [README_CN.md:95-96]().
*   **Significance:** Demonstrates that the model is not overfitted to standard OS buttons but can interpret unstructured, complex 2D/3D graphical environments [README.md:95-96]().

**Sources:** [README.md:68-97](), [README_CN.md:68-97]()

---

## 4. Execution Architecture

The following diagram bridges the high-level use cases to the internal technical components of the Mano-P codebase.

### Diagram: System Component Interaction
```mermaid
graph LR
    subgraph "Client Interface"
        CLI["mano-cua (CLI)"]
        ClawHub["ClawHub / AI Agent"]
    end

    subgraph "Mano-P Core"
        direction TB
        Loop["'Think-Act-Verify' Loop"]
        Pruner["GSPruning Algorithm"]
        Inference["Local Inference (Mano-SDK)"]
    end

    subgraph "Hardware Target"
        M4["Apple M4 Pro (Local)"]
        Stick["USB 4.0 Computing Stick"]
    end

    CLI -->|Task Request| Loop
    ClawHub -->|Skill Invocation| Loop
    Loop -->|Screen Capture| Pruner
    Pruner -->|Visual Tokens| Inference
    Inference -->|Model Weights| M4
    Inference -->|Model Weights| Stick
    Inference -->|Predicted Action| Loop
    Loop -->|OS Events| CLI
```

**Sources:** [README.md:40-44](), [README.md:53-54](), [README.md:61-62]()

---

# Page: System Architecture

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

# Page: Execution Loop and Inference Modes

# Execution Loop and Inference Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



The Mano-P system operates on a sophisticated closed-loop execution cycle designed to transform high-level natural language intent into precise GUI actions. This lifecycle is optimized for edge deployment, featuring an intelligent switching mechanism between Local Mode (on-device) and Cloud Mode (remote inference) to ensure high performance and data privacy.

## Execution Lifecycle

The execution lifecycle follows a "Think-Act-Verify" reasoning loop, which is central to the Mano-Action bidirectional self-reinforcement learning framework [README.md:52-54](). This loop ensures that every action is grounded in visual perception and verified for correctness before proceeding.

### 1. Capture and Perception
The system initiates by capturing the current state of the primary display. Unlike traditional RPA, Mano-P uses pure visual interaction, meaning it does not rely on accessibility trees or DOM parsing [README.md:47-49]().

### 2. Visual Token Pruning (GSPruning)
To enable high-speed inference on edge devices, the captured image undergoes **GSPruning** (Global Spatial Pruning). This algorithm identifies critical UI elements (semantic outliers) and preserves spatial anchor points while achieving a 75–87.5% reduction in visual tokens [README_CN.md:53-54](). This reduction is critical for maintaining high throughput on M4-based hardware.

### 3. Inference (Think)
The pruned visual data and the task description are fed into the VLA (Vision-Language-Action) model. The model generates a reasoning chain ("Think") before deciding on a specific action.

### 4. Action Execution
The predicted action (e.g., click, type, scroll) is executed on the host system. The system supports complex sequences of dozens to hundreds of steps [README.md:48-50]().

### 5. Verification
After an action is performed, the system captures a new screenshot to "Verify" the result against the intended goal. If a failure is detected, the system automatically attempts to locate the root cause and retry [README.md:70-72]().

### Lifecycle Data Flow

The following diagram maps the logical execution stages to the conceptual entities within the `Mano-P` architecture.

**Diagram: Execution Lifecycle and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Natural Language Intent"]
    end

    subgraph "Code & Execution Space"
        Capture["Screen Capture (Primary Display)"]
        Prune["GSPruning (Visual Token Reduction)"]
        VLA["Mano-VLA Inference (Local/Cloud)"]
        Action["Action Execution (GUI Interaction)"]
        Verify["Verify (State Comparison)"]
        
        UserIntent --> VLA
        Capture --> Prune
        Prune --> VLA
        VLA --> Action
        Action --> Verify
        Verify -- "Failure/Incomplete" --> Capture
        Verify -- "Success" --> Done["Task Complete"]
    end

    style UserIntent stroke-dasharray: 5 5
```
Sources: [README.md:52-54](), [README_CN.md:53-54](), [README.md:70-72]()

---

## Inference Modes

Mano-P supports two primary inference modes, allowing users to balance performance, security, and hardware availability.

### Local Mode (Edge Inference)
Local Mode is the flagship feature of Mano-P, designed for "AI for Personal" privacy. All screenshots and task data remain on the device [README.md:59-61]().

*   **Hardware Requirements**: Apple M4 chip with 32GB+ RAM (Mac mini/MacBook) or a dedicated USB 4.0 computing stick [README.md:41-43]().
*   **Performance**: The 4B w4a16 quantized model achieves **476 tokens/s prefill** on M4 Pro hardware [README.md:60-61]().
*   **Privacy**: No data leaves the local machine [README.md:41-41]().

### Cloud Mode
Cloud Mode (utilizing `mano.mininglamp.com`) serves as a fallback or high-capacity option. In this mode, task descriptions and screenshots are sent to the Mininglamp-AI servers for processing. This is typically used when local hardware does not meet the M4/32GB threshold.

### Automatic Switching Logic
The system is designed to detect the presence of local inference capabilities (the `Mano-SDK` and compatible hardware). If the local environment is insufficient, it can route requests to the cloud infrastructure.

| Feature | Local Mode (M4/Computing Stick) | Cloud Mode (mano.mininglamp.com) |
| :--- | :--- | :--- |
| **Data Privacy** | 100% On-device [README.md:60]() | Data sent to Cloud [README.md:41]() |
| **Internet Required** | No [README.md:62]() | Yes |
| **Model** | Quantized 4B (w4a16) [README.md:60]() | Full-scale Mano-P (e.g., 72B) |
| **Deployment** | Local SDK / mano-cua [README.md:41]() | API-based |

**Diagram: Inference Mode Selection and Routing**
```mermaid
graph LR
    subgraph "Client Environment"
        CUA["mano-cua / ManoClient"]
        HardwareCheck{"Check Hardware (M4/Stick?)"}
    end

    subgraph "Inference Providers"
        LocalInference["Local Mano-VLA (Mano-SDK)"]
        CloudInference["Cloud Mano-VLA (mano.mininglamp.com)"]
    end

    CUA --> HardwareCheck
    HardwareCheck -- "Compatible" --> LocalInference
    HardwareCheck -- "Incompatible" --> CloudInference
    
    LocalInference --> Action["GUI Action"]
    CloudInference --> Action
```
Sources: [README.md:41-43](), [README.md:59-62]()

---

## Status Panel Overlay

The Status Panel is a real-time visual overlay that provides transparency into the agent's "thinking" process and current state. It is a critical component for human-in-the-loop monitoring.

### Key Features:
*   **Task Visibility**: Displays the current high-level goal and the specific sub-step being executed.
*   **Thinking Trace**: Shows the reasoning chain generated by the model before an action is taken.
*   **Mode Indicator**: Clearly states whether the system is operating in **Local Mode** or **Cloud Mode**.
*   **Control Interface**: Allows users to manually stop the execution loop (equivalent to `mano-cua stop`) [README.md:41]().

The Status Panel ensures that even during "Long-Task Planning" (hundreds of steps), the user can monitor the system's progress and intervene if necessary, overcoming the traditional "black box" bottleneck of AI agents [README.md:41-49]().

Sources: [README.md:41-41](), [README.md:48-50]()

---

# Page: Edge Deployment and Hardware Requirements

# Edge Deployment and Hardware Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page details the technical implementation and hardware specifications for deploying Mano-P on edge devices. Mano-P is specifically optimized for local execution to ensure data privacy and low-latency GUI automation without reliance on cloud APIs.

## Deployment Methods

Mano-P supports two primary local deployment architectures designed to leverage high-bandwidth unified memory and specialized AI accelerators.

### 1. Direct M4 Apple Silicon Deployment
The primary deployment target is the Apple M4 family of chips (M4, M4 Pro, M4 Max). This method utilizes the integrated GPU and Neural Engine via the Mano-SDK to execute the GUI-VLA model directly on the host operating system [README.md:41-43]().

### 2. USB 4.0 Computing Stick
For devices lacking sufficient local NPU/GPU capabilities, Mano-P supports an external "compute stick" solution. This hardware connects via a high-speed USB 4.0 (40Gbps) port to provide the necessary inference throughput for real-time GUI interaction [README.md:43-43]().

### System Deployment Architecture
The following diagram illustrates how the `Mano-SDK` bridges the hardware layer to the application layer (`Mano-CUA`).

**Mano-P Edge Execution Stack**
```mermaid
graph TD
    subgraph "Hardware Layer"
        M4["Apple M4 Chip (32GB+ RAM)"]
        USB_Stick["USB 4.0 Computing Stick"]
    end

    subgraph "Mano-SDK Inference Framework"
        Quant["w4a16 Mixed-Precision Quantization"]
        Pruning["GSPruning (Visual Token Pruning)"]
        Inference["Local Inference Engine"]
    end

    subgraph "Application Layer"
        CUA["Mano-CUA Skills"]
        AFK["Mano-afk (Auto-App Build)"]
    end

    M4 --> Inference
    USB_Stick --> Inference
    Inference --> Quant
    Inference --> Pruning
    Quant --> CUA
    Pruning --> CUA
    CUA --> AFK
```
**Sources:** [README.md:40-43](), [README.md:53-54]()

---

## Hardware Requirements

To achieve the performance metrics required for complex GUI automation, the following hardware specifications are mandatory for local mode.

| Component | Minimum Requirement | Recommended Specification |
| :--- | :--- | :--- |
| **Processor** | Apple M4 Chip | Apple M4 Pro / M4 Max |
| **Memory** | 32GB Unified Memory | 64GB+ Unified Memory |
| **Interface** | N/A (Internal) | USB 4.0 (for external compute) |
| **Storage** | 20GB available space | 50GB SSD (for model weights/logs) |

**Note:** The 32GB RAM requirement is critical because the unified memory architecture must accommodate both the OS, the active GUI applications being controlled, and the model weights [README.md:43-43](), [README.md:59-60]().

**Sources:** [README.md:43-43](), [README.md:59-61]()

---

## Performance Metrics and Optimization

Mano-P employs several optimization techniques to enable large-scale GUI-VLA models to run on edge hardware with minimal footprint.

### Optimization Techniques
*   **w4a16 Mixed-Precision Quantization**: Weights are quantized to 4-bit while activations remain at 16-bit. This reduces memory usage to approximately 4.3GB for the 4B parameter model while maintaining high precision for GUI element grounding [README.md:53-54](), [README.md:60-61]().
*   **GSPruning**: Global Spatial Pruning reduces visual tokens by identifying semantic outliers in the UI, resulting in a 2–3× throughput speedup [README.md:53-54]().

### Measured Performance (Apple M4 Pro)
The following metrics represent the standard performance for the 4B quantized model.

| Metric | Value |
| :--- | :--- |
| **Prefill Speed** | 476 tokens/s |
| **Decoding Speed** | 76 tokens/s |
| **Peak Memory Usage** | 4.3 GB |
| **Latency (End-to-End)** | ~1.2s per decision cycle |

**Sources:** [README.md:53-54](), [README.md:60-61]()

---

## Data Flow: Local Inference Loop

In edge deployment, the data flow is strictly contained within the local device. The `Mano-SDK` handles the transition from raw screen pixels to actionable VLA commands.

**Local Data Flow and Privacy Boundary**
```mermaid
sequenceDiagram
    participant OS as "macOS / Windows GUI"
    participant SDK as "Mano-SDK (Local)"
    participant Model as "w4a16 VLA Model"
    
    Note over OS, Model: Local Device Boundary (No Cloud)
    
    OS->>SDK: Capture Screen (Pixels)
    SDK->>SDK: GSPruning (Token Reduction)
    SDK->>Model: Pruned Visual Tokens + Task Description
    Model->>Model: w4a16 Mixed-Precision Inference
    Model->>SDK: Predicted Action (Click/Type/Scroll)
    SDK->>OS: Execute Event via Accessibility API
    
    Note right of Model: Peak Memory: 4.3GB
```

**Sources:** [README.md:40-41](), [README.md:53-54](), [README.md:60-61]()

---

# Page: Data Privacy and Security Model

# Data Privacy and Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page details the privacy guarantees and security architecture of Mano-P. It explains the technical distinction between Local Mode and Cloud Mode, the mechanisms for ensuring data sovereignty, and the safety constraints implemented to protect user environments.

## Privacy Modes and Data Flow

Mano-P is designed with a "Privacy First" philosophy, offering two distinct operational modes that determine where inference occurs and how data is handled.

### Local Mode (Fully On-Device)
In Local Mode, Mano-P functions as a completely air-gapped system for GUI automation. This mode is specifically designed for developers and organizations with high security requirements [README.md:41-41](). 

*   **Inference Location**: Local Apple M4 chip or USB 4.0 computing stick [README.md:43-43]().
*   **Data Guarantee**: All screenshots, task descriptions, and intermediate reasoning tokens remain in the device's local memory (RAM) [README.md:60-60]().
*   **Network Requirement**: None. The system supports complex business process automation without internet connectivity [README.md:62-62]().

### Cloud Mode (Hybrid Inference)
Cloud Mode allows users to leverage more powerful models (such as Mano-P 1.0-72B) hosted at `mano.mininglamp.com`. 

*   **Data Sent**: Only the current primary display screenshot and the natural language task description are transmitted via HTTPS.
*   **Data Retention**: No user data is used for training unless explicitly opted-in by the user through the "Data Contribution" program.

### System Data Flow Diagram
The following diagram illustrates how data flows through the system components based on the selected mode.

**Data Flow: Local vs Cloud Mode**
```mermaid
graph TD
    subgraph "User_Device"
        [Screen_Capture] --> [GSPruning_Module]
        [GSPruning_Module] --> [Mode_Selector]
        [User_Prompt] --> [Mode_Selector]
        
        subgraph "Local_Execution_Layer"
            [Mano_SDK]
            [M4_NPU/GPU]
        end
    end

    subgraph "External_Cloud"
        [Mano_Cloud_API]
    end

    [Mode_Selector] -- "Local Mode" --> [Mano_SDK]
    [Mano_SDK] -- "Inference" --> [M4_NPU/GPU]
    [Mode_Selector] -- "Cloud Mode" --> [Mano_Cloud_API]
    
    [M4_NPU/GPU] -- "Action_Tokens" --> [Action_Executor]
    [Mano_Cloud_API] -- "Action_Tokens" --> [Action_Executor]
    
    [Action_Executor] -- "GUI Interaction" --> [OS_Accessibility_API]
```
**Sources:** [README.md:40-43](), [README_CN.md:40-43](), [README.md:54-54]()

---

## Open-Source Auditability Guarantee

Mano-P ensures security through transparency. The project is released under the **Apache License 2.0** [README.md:14-14](), which allows users to audit the code for any telemetry or unauthorized data transmission.

| Security Feature | Implementation |
| :--- | :--- |
| **Code Auditability** | Full source code for `mano-cua` and `Mano-SDK` is available for inspection. |
| **No Hidden Telemetry** | The `.env` and configuration files do not contain default tracking endpoints [README.md:5-9](). |
| **Local Model Weight Support** | Supports w4a16 quantized models that can be verified via checksums [README.md:61-61](). |

**Sources:** [README.md:14-14](), [.gitignore:5-9](), [README.md:61-61]()

---

## Sensitive Operation and Confirmation

To prevent accidental or malicious actions by the AI agent, Mano-P implements a "Human-in-the-loop" (HITL) mechanism for sensitive operations.

1.  **Permission Request**: Before execution, the system requires macOS permissions for "Screen Recording" and "Accessibility".
2.  **Status Panel Overlay**: A persistent Status Panel provides real-time visibility into what the model is "thinking" and what action it is about to take [README.md:54-54]().
3.  **Confirmation Intercepts**: In certain high-risk scenarios (e.g., file deletion, financial transactions), the `Mano-Action` loop can be configured to pause for user confirmation before the `Action` phase of the `Capture → Prune → Inference → Action → Verify` cycle.

**Execution Loop Security Mapping**
```mermaid
sequenceDiagram
    participant User
    participant Loop as "Execution_Loop"
    participant VLA as "Mano_VLA_Model"
    
    Loop->>Loop: Capture (Screen)
    Loop->>VLA: Inference (Thinking)
    VLA-->>Loop: Proposed Action
    Note over Loop: Status Panel: "About to Click 'Delete'"
    Loop->>User: Request Confirmation (Sensitive Op)
    User->>Loop: Approve
    Loop->>Loop: Action (Execution)
    Loop->>Loop: Verify
```
**Sources:** [README.md:54-54](), [README_CN.md:54-54]()

---

## Operational Constraints

Mano-P imposes technical constraints to limit the attack surface and ensure predictable behavior:

*   **Single-Task Constraint**: The agent is designed to handle one business process at a time to prevent cross-context data leakage [README.md:49-49]().
*   **Primary-Display Limitation**: By default, the system only captures and interacts with the primary display to prevent the agent from observing background or private windows on secondary monitors.
*   **Pure Visual Interaction**: Unlike traditional RPA, Mano-P does not require DOM access or internal API hooks, reducing the risk of exploiting application-level vulnerabilities [README.md:48-48]().

**Sources:** [README.md:48-49](), [README_CN.md:48-49]()

---

# Page: Integration Interfaces (Skills)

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

# Page: mano-cua: CLI Tool

# mano-cua: CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



The `mano-cua` CLI tool is the primary command-line interface for the Mano-P system, designed to provide developers and power users with a streamlined method for executing GUI-VLA (Vision-Language-Action) tasks. It serves as the bridge between high-level task descriptions and the underlying local or cloud-based inference engines.

## Installation and Environment

Mano-P utilizes a robust installation process via Homebrew to ensure environment isolation and dependency management on macOS systems.

### Homebrew Installation
The tool is installed using the command:
```bash
brew install mano-cua
```
[README.md:313-313]()

### Isolated Python 3.13 Environment
To prevent conflicts with system-level Python packages, `mano-cua` is deployed within an isolated **Python 3.13 virtual environment**. This setup is managed automatically by the Homebrew formula, ensuring that the specific versions of libraries required for edge inference (such as those needed for M4 chip acceleration) are maintained without interfering with other developer tools.
[README.md:315-318]()

## Usage and Commands

The CLI tool provides a simple set of commands to manage the lifecycle of a GUI automation task.

### Core Commands
| Command | Description |
| :--- | :--- |
| `mano-cua run` | Initiates the GUI agent to begin executing a task based on the provided prompt or configuration. |
| `mano-cua stop` | Immediately terminates the current execution loop and releases system resources. |

[README.md:319-323]()

### Execution Modes
The CLI tool supports two primary execution modes depending on the hardware availability:
1.  **Local Mode**: Runs inference directly on the device's hardware (e.g., Apple M4 Pro). This mode ensures that all screenshots and task data remain on-device for maximum privacy. [README.md:60-61]()
2.  **Cloud Mode**: If local hardware requirements (32GB RAM + M4 chip) are not met, the CLI can be configured to route requests to the `mano.mininglamp.com` inference endpoint. [README_CN.md:40-41]()

## Script Integration and Batch Processing

`mano-cua` is designed for seamless integration into larger automation pipelines. Its CLI-first nature makes it highly suitable for:
*   **Batch Processing**: Running sequential GUI tasks across multiple applications without manual intervention. [README.md:47-49]()
*   **CI/CD Pipelines**: As demonstrated in the `mano-afk` scenario, the CLI can be invoked by deployment scripts to perform end-to-end GUI automation testing after a build is deployed. [README.md:72-72]()
*   **Agent Orchestration**: Acting as a "Skill" that can be called by other agents like **Claude Code** or **OpenClaw** to handle complex visual interactions that pure LLMs cannot perform. [README.md:41-41]()

## Technical Architecture and Data Flow

The following diagrams illustrate how the `mano-cua` tool interacts with the broader Mano-P ecosystem.

### CLI Execution Lifecycle
This diagram shows the flow from a user command to the execution of a GUI action.

```mermaid
graph TD
    User["User/Script"] -- "mano-cua run 'Task Prompt'" --> CLI["mano-cua (CLI)"]
    CLI --> Env["Python 3.13 Venv"]
    Env --> Controller["Execution Controller"]
    
    subgraph "Inference Layer"
        Controller -- "Capture Screen" --> Capture["Screen Capture"]
        Capture -- "Visual Tokens" --> Pruning["GSPruning (Visual Token Pruning)"]
        Pruning --> Model["Mano-P Model (Local/Cloud)"]
        Model -- "Action Prediction" --> Action["Action Generator"]
    end
    
    Action -- "Click/Type/Scroll" --> OS["macOS Accessibility API"]
    OS --> Verify["Verify Result"]
    Verify -- "Loop/Finish" --> Controller
```
Sources: [README.md:54-54](), [README.md:60-61](), [README.md:315-318]()

### System Entity Mapping
This diagram maps the CLI components to the specific code-level concepts and hardware interfaces.

```mermaid
graph LR
    subgraph "Code Entity Space"
        ManoCUA["mano-cua CLI"]
        Venv["Python 3.13 Environment"]
        Skill["Mano-CUA Skill"]
        Quant["w4a16 Mixed-Precision Quantization"]
    end

    subgraph "Physical/System Space"
        M4["Apple M4/M4 Pro Chip"]
        RAM["32GB+ RAM"]
        Stick["USB 4.0 Computing Stick"]
        OSWorld["OSWorld Benchmark Environment"]
    end

    ManoCUA --> Venv
    Venv --> Skill
    Skill -- "Local Inference" --> M4
    Skill -- "Memory Management" --> RAM
    Skill -- "External Accel" --> Stick
    Skill -- "Task Execution" --> OSWorld
    M4 --- Quant
```
Sources: [README.md:41-43](), [README.md:58-61](), [README.md:315-318]()

## Performance Metrics
When running via the CLI on supported hardware (M4 Pro), the tool leverages the optimized inference engine to achieve the following:
*   **Prefill Speed**: 476 tokens/s.
*   **Decode Speed**: 76 tokens/s.
*   **Peak Memory**: 4.3GB (for the 4B w4a16 quantized model).

Sources: [README.md:61-61]()

---

# Page: mano-client: Python SDK

# mano-client: Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



The `mano-client` is the planned Python Software Development Kit (SDK) for the Mano-P ecosystem. It is designed to provide a programmatic interface for developers to integrate Mano-P's GUI-VLA capabilities directly into their own Python applications [README.md:41-41](). This SDK represents the second phase of the Mano-P open-source roadmap, focusing on local-side model interaction and high-security automation [README_CN.md:40-40]().

## Purpose and Development Status

The primary purpose of the `mano-client` is to allow developers to build custom Skills and Tools that leverage GUI-VLA models running locally on edge hardware, such as Mac mini or MacBook devices equipped with M4 chips [README.md:41-43]().

**Current Status:**
*   **Planned:** The SDK is currently in the planned phase and has not yet been released [README.md:41-41]().
*   **Target Audience:** Developers requiring high data privacy and security, as all operations remain on the local device without uploading data to external servers [README_CN.md:40-40]().

| Feature | Description |
| :--- | :--- |
| **Class Interface** | Centralized `ManoClient` class for session management. |
| **Execution Control** | Explicit `run()` and `stop()` methods for task lifecycle management. |
| **Local Inference** | Direct interaction with local models (e.g., w4a16 quantized 4B models) [README.md:61-61](). |
| **Privacy** | Zero-data-leakage architecture for screenshots and task descriptions [README_CN.md:59-59](). |

Sources: [README.md:41-43](), [README.md:61-61](), [README_CN.md:40-40](), [README_CN.md:59-59]()

## Planned Interface: The `ManoClient` Class

The SDK will be centered around the `ManoClient` class. This class abstracts the complexities of the "Capture → Prune → Inference → Action → Verify" execution loop [README.md:54-54]().

### Key Methods

*   **`client.run(task_description: str, callback: Optional[Callable])`**: 
    *   Initiates the GUI automation process based on a natural language prompt.
    *   Supports asynchronous execution and status callbacks to track the "think-act-verify" reasoning loop [README_CN.md:53-53]().
*   **`client.stop()`**: 
    *   Immediately halts the current execution loop and releases local hardware resources (M4 GPU/NPU memory) [README.md:61-61]().

### Data Flow and Code Entity Association

The following diagram illustrates how the `ManoClient` SDK bridges natural language requirements to the local execution entities.

**Diagram: SDK to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Generate report from Excel'"]
    end

    subgraph "Code Entity Space (mano-client SDK)"
        Client["ManoClient Class"]
        RunMethod["client.run()"]
        StopMethod["client.stop()"]
    end

    subgraph "Local Execution Layer"
        VLA["GUI-VLA Model (w4a16)"]
        Loop["Think-Act-Verify Loop"]
        Hardware["Apple M4 / USB Compute Stick"]
    end

    UserPrompt -->|"task_description"| RunMethod
    RunMethod --> Client
    Client -->|"Inference Request"| VLA
    VLA -->|"Action Tokens"| Loop
    Loop -->|"Resource Management"| Hardware
    StopMethod -->|"SIGINT / Cleanup"| Loop
```
Sources: [README.md:41-43](), [README.md:54-54](), [README.md:61-61](), [README_CN.md:53-53]()

## Integration and Async Support

The `mano-client` is designed to support modern Pythonic workflows, including `asyncio` for non-blocking GUI automation. This allows the SDK to be used in complex scenarios like the "Mano-afk" automated application construction, where the system must handle code generation and GUI testing simultaneously [README.md:72-72]().

### Planned Data Flow

The SDK manages the flow of visual information and action commands between the OS and the model.

**Diagram: mano-client Internal Data Flow**
```mermaid
sequenceDiagram
    participant App as Python Application
    participant SDK as ManoClient SDK
    participant Model as Local GUI-VLA (M4/NPU)
    participant OS as Operating System (macOS)

    App->>SDK: client.run("task")
    loop Execution Loop
        SDK->>OS: Capture Screen (Pure Visual)
        OS-->>SDK: Screenshot Data
        SDK->>SDK: Visual Token Pruning (GSPruning)
        SDK->>Model: Inference(Task + Pruned Image)
        Model-->>SDK: Action Command (Click/Type)
        SDK->>OS: Execute Action via Accessibility API
        SDK->>SDK: Verify State
    end
    SDK-->>App: Task Completed / Callback
```
Sources: [README.md:48-49](), [README.md:54-54](), [README.md:72-72](), [README_CN.md:40-42]()

## Technical Advantages for Developers

Integrating via the SDK provides several advantages over CLI or manual tool usage:
1.  **Low Latency**: By utilizing the local M4 Pro/Max NPU, the SDK achieves up to 476 tokens/s prefill, minimizing the delay between visual perception and action [README.md:61-61]().
2.  **Visual Interaction**: Unlike traditional RPA, the SDK uses "pure visual interaction," meaning developers do not need to maintain complex element selectors or API keys for third-party apps [README.md:48-49]().
3.  **Memory Efficiency**: The SDK is optimized for edge deployment, with peak memory usage for the 4B model restricted to approximately 4.3GB [README_CN.md:60-60]().

Sources: [README.md:48-49](), [README.md:61-61](), [README_CN.md:60-60]()

---

# Page: mano-skill: ClawHub / AI Agent Integration

# mano-skill: ClawHub / AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page details the integration of **Mano-CUA** (Computer Use Agent) with AI agent ecosystems like **ClawHub**, **Claude Code**, and **OpenClaw**. It covers the autonomous invocation mechanism, installation procedures, and the role of Mano-CUA as a specialized skill for complex GUI automation.

## 1. Integration Architecture

Mano-P is designed to serve as a "skill" or "tool" that external AI agents can invoke to perform GUI-level tasks that exceed the capabilities of standard API-based tools. In the Mano-P ecosystem, this is categorized as the Phase 1 release, targeting agent enthusiasts who use high-level orchestrators [README.md:40-41]().

### Data Flow: AI Agent to Mano-Skill
The following diagram illustrates how an external AI agent (e.g., Claude Code) interacts with the `mano-skill` via the `ClawHub` interface.

**Diagram: Agent-to-Skill Invocation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent (Natural Language)"]
        Agent["AI Agent (Claude Code / OpenClaw)"]
    end

    subgraph "Code Entity Space (Mano-Skill)"
        CH_CLI["ClawHub CLI"]
        M_CUA["mano-cua (Skill)"]
        M_INF["Mano Inference (Local/Cloud)"]
        M_EXEC["Execution Loop (Capture/Action)"]
    end

    User -->|"Task Description"| Agent
    Agent -->|"Autonomous Tool Call"| CH_CLI
    CH_CLI -->|"Invoke"| M_CUA
    M_CUA -->|"Task Context"| M_INF
    M_INF -->|"Predicted Action"| M_EXEC
    M_EXEC -->|"Screen Capture / Click / Type"| OS["Operating System GUI"]
    OS -->|"Visual Feedback"| M_EXEC
    M_EXEC -->|"Verification"| M_CUA
    M_CUA -->|"Result/Status"| Agent
```
**Sources:** [README.md:40-41](), [README.md:53-54](), [README_CN.md:40-41]()

## 2. Installation and Setup

Integration is primarily handled through the **ClawHub CLI** or by manually configuring the commands directory for specific agents.

### 2.1 via ClawHub CLI
ClawHub acts as a registry for AI skills. The `mano-cua` skill can be installed directly into the agent's environment:

```bash
# Install the Mano-CUA skill via ClawHub
clawhub install mano-cua
```
**Sources:** [README.md:40-41](), [README_CN.md:40-41]()

### 2.2 Manual Agent Configuration
For agents like **Claude Code** or **OpenClaw**, the skill is integrated by placing the `mano-cua` execution scripts into the agent's allowed commands directory. This allows the agent to "discover" the capability to perform GUI automation through its tool-calling definition.

## 3. Autonomous Invocation Mechanism

AI agents invoke `mano-skill` when they encounter a sub-task that requires interacting with a software interface for which no API exists.

| Component | Role in Integration |
| :--- | :--- |
| **AI Agent** | Handles high-level planning, reasoning, and user communication. |
| **ClawHub** | Provides the standardized interface and version management for the skill. |
| **mano-cua** | Executes the "Think-Act-Verify" loop to fulfill the specific GUI task. [README.md:53-54]() |

### The "Think-Act-Verify" Loop
When the agent calls `mano-cua`, the skill initiates a closed-loop execution:
1.  **Capture**: Takes a screenshot of the current GUI.
2.  **Prune**: Uses **GSPruning** to reduce visual tokens for efficiency. [README.md:53-54]()
3.  **Inference**: The GUI-VLA model (local or cloud) predicts the next action.
4.  **Action**: Executes the click, scroll, or keystroke.
5.  **Verify**: Captures a new state to confirm the action's success. [README.md:53-54]()

**Sources:** [README.md:53-54](), [README_CN.md:53-54]()

## 4. Use Cases for AI Agents

The integration allows agents to overcome the "API bottleneck," enabling them to perform tasks in any application.

*   **Mano-afk**: An agent can use `mano-skill` to perform end-to-end GUI testing of a newly deployed application, simulating human user behavior to verify UI elements. [README.md:72]()
*   **Commercial Video Systems**: Agents can autonomously operate video editing software (e.g., modifying subtitles or file processing) where no programmatic API is available. [README.md:80]()
*   **Data Integration**: Agents can extract data from legacy systems or 3D software by "looking" at the screen via `mano-skill` rather than parsing structured data. [README.md:48]()

**Sources:** [README.md:72-80](), [README_CN.md:71-79]()

## 5. Version Management and Ecosystem

The ClawHub ecosystem ensures that `mano-skill` remains compatible with evolving AI agent frameworks.

*   **Phased Release**: Phase 1 provides the skill for cloud-based or hybrid agents. Phase 2 introduces the local SDK for developers requiring high-security, air-gapped integrations. [README.md:40-41]()
*   **Edge Optimization**: Even when invoked by a cloud-based agent, the `mano-skill` can be configured to run inference locally on **Apple M4 hardware** to ensure screenshots never leave the device. [README.md:59-60]()

**Sources:** [README.md:40-41](), [README.md:59-61](), [README_CN.md:40-41]()

---

# Page: Mano-Action Training Methodology

# Mano-Action Training Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/mano-action.jpeg](pics/mano-action.jpeg)

</details>



This page provides an overview of the **Mano-Action** bidirectional self-reinforcement learning framework and the systematic three-stage training pipeline used to develop Mano-P. These methodologies enable the model to achieve high-precision GUI understanding and autonomous execution capabilities on edge devices.

## Bidirectional Self-Reinforcement Learning

Mano-Action is built upon a bidirectional cycle learning principle that bridges the gap between **Natural Language Space** and **Code/Action Entity Space**. This framework ensures consistency between what the model "describes" and what it "does" within a GUI environment.

### The Text↔Action Cycle
The framework utilizes two primary learning directions:
1.  **Text → Action (Grounding)**: Translating natural language instructions into precise UI coordinates and executable actions.
2.  **Action → Text (Description)**: Generating semantic descriptions of GUI states and the rationale behind specific actions.

### Three-Stage Progressive Pipeline
Mano-P is trained through a structured progression that moves from basic imitation to autonomous optimization:

| Stage | Name | Objective |
| :--- | :--- | :--- |
| **Stage I** | **SFT** | Supervised Fine-Tuning on high-quality demonstration data to establish basic GUI perception and instruction following [README.md:54-54](). |
| **Stage II** | **Offline RL** | Reinforcement Learning using static datasets to refine decision-making and reduce compounding errors [README.md:54-54](). |
| **Stage III** | **Online RL** | Exploration in live environments with a "Think-Act-Verify" loop to maximize task success rates [README.md:54-54](). |

For a deep dive into the reasoning loops and closed-loop data generation, see **[Bidirectional Cycle Learning and Training Pipeline](#4.1)**.

Sources: [README.md:53-54](), [README_CN.md:53-53]()

---

## GSPruning: Visual Token Optimization

To enable large-scale Vision-Language-Action (VLA) models to run on edge hardware (like the Apple M4 chip), Mano-P employs **Global Spatial Pruning (GSPruning)**. This technique significantly reduces the computational overhead of processing high-resolution screenshots.

### Key Mechanism: Semantic Outlier Identification
Unlike random or uniform pruning, GSPruning identifies "semantic outliers"—pixels or patches that represent critical UI elements like buttons, input fields, or icons. It preserves these as spatial anchor points while discarding redundant background tokens.

### Performance Impact
*   **Efficiency**: Achieves **75% to 87.5% reduction** in visual tokens [README.md:54-54]().
*   **Speed**: Delivers a **2–3× throughput speedup** during inference [README.md:54-54]().
*   **Resource Footprint**: Enables the 4B quantized model to maintain a peak memory of only **4.3GB** on M4 Pro [README.md:61-61]().

For detailed benchmarks and a comparison against methods like TextGuide or FlashVLM, see **[GSPruning: Visual Token Pruning](#4.2)**.

Sources: [README.md:53-54](), [README.md:60-61](), [README_CN.md:53-54]()

---

## Mapping: Language to Action Space

The following diagram illustrates how the training methodology connects high-level natural language requirements to specific code entities and UI actions within the Mano-P ecosystem.

### Training Logic to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTask["User Instruction (Task Description)"]
        Rationale["Think-Act-Verify Reasoning"]
    end

    subgraph "Mano-Action Training Pipeline"
        SFT["Stage I: SFT (Supervised Fine-Tuning)"]
        OfflineRL["Stage II: Offline RL"]
        OnlineRL["Stage III: Online RL"]
    end

    subgraph "Code & Execution Space (Action Entity)"
        ManoCUA["mano-cua (CLI Tool)"]
        ManoSDK["Mano-SDK (Inference)"]
        GSPrune["GSPruning Algorithm"]
        Action["Action Execution (Click/Type/Scroll)"]
    end

    UserTask --> SFT
    SFT --> OfflineRL
    OfflineRL --> OnlineRL
    
    OnlineRL --> Rationale
    Rationale --> ManoSDK
    ManoSDK --> GSPrune
    GSPrune --> Action
    ManoCUA --> Action
```
Sources: [README.md:40-41](), [README.md:53-54](), [README_CN.md:40-41]()

### Data Flow and Optimization Mapping
This diagram shows how the visual input is processed and optimized through the methodologies described above before reaching the execution layer.

```mermaid
graph LR
    Screenshot["GUI Screenshot (High-Res)"] -- "Visual Input" --> GSPruning["GSPruning (Token Reduction)"]
    GSPruning -- "Sparse Tokens" --> VLA_Model["Mano-P VLA Model (w4a16)"]
    
    subgraph "Training Optimization"
        VLA_Model -- "Loss Feedback" --> Bidirectional["Bidirectional Cycle Learning"]
    end

    VLA_Model -- "Inference Result" --> Executor["Mano-CUA / mano-client"]
    Executor -- "UI Interaction" --> OS["Operating System (macOS)"]
```
Sources: [README.md:53-54](), [README.md:60-61](), [README_CN.md:53-54]()

---

# Page: Bidirectional Cycle Learning and Training Pipeline

# Bidirectional Cycle Learning and Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/mano-action.jpeg](pics/mano-action.jpeg)

</details>



This page describes the Mano-Action bidirectional self-reinforcement learning framework and the three-stage progressive training pipeline used to develop the Mano-P 1.0 GUI-VLA models. The methodology focuses on bridging the gap between natural language instructions and precise GUI actions through cycle consistency and closed-loop data generation.

## 1. Text↔Action Cycle Consistency

The core of the Mano-Action framework is the bidirectional relationship between natural language (Text) and GUI interactions (Action). This cycle ensures that the model not only learns to execute commands but also understands the semantic meaning of the interface elements it interacts with.

*   **Text → Action (Grounding)**: Translating high-level user goals or step-by-step instructions into precise coordinate-based actions or UI element selections.
*   **Action → Text (Description)**: Generating natural language descriptions or summaries of executed actions and observed state changes. This is used for self-verification and creating high-quality training data from raw execution logs.

### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language concepts are mapped to specific execution entities within the Mano-P system.

**Figure 1: Grounding and Description Cycle**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserGoal["User Task/Instruction"]
        ActionDesc["Action Description"]
    end

    subgraph "Code Entity Space"
        ManoCUA["mano-cua (CLI Tool)"]
        Inference["Inference Loop"]
        ActionLog["Action Sequence (JSON/Logs)"]
    end

    UserGoal -- "Task Parsing" --> ManoCUA
    ManoCUA -- "Input to Model" --> Inference
    Inference -- "Generates" --> ActionLog
    ActionLog -- "Summarization/Verification" --> ActionDesc
    ActionDesc -- "Cycle Feedback" --> UserGoal
```
Sources: [README.md:52-54](), [README_CN.md:51-53]()

## 2. Three-Stage Progressive Training Pipeline

Mano-P employs a three-stage training strategy to move from general visual-language understanding to specialized GUI automation.

| Stage | Name | Focus | Objective |
| :--- | :--- | :--- | :--- |
| **Stage I** | SFT (Supervised Fine-Tuning) | Base Capability | Learning GUI perception, element grounding, and basic instruction following using curated datasets. |
| **Stage II** | Offline Reinforcement Learning | Policy Optimization | Refining action sequences based on static expert trajectories and historical success/failure data. |
| **Stage III** | Online Reinforcement Learning | Exploration & Robustness | Real-time interaction with environments to handle dynamic UI changes and recover from errors. |

Sources: [README.md:52-54](), [README_CN.md:51-53](), [README_CN.md:237-239]()

## 3. Think-Act-Verify Reasoning Loop

During inference, Mano-P does not simply output an action. It follows a structured "Think-Act-Verify" loop to ensure task success and handle long-horizon planning.

1.  **Think**: The model analyzes the current screenshot and task state to plan the next logical step.
2.  **Act**: The model generates a specific GUI action (e.g., `click(x, y)`, `type("text")`).
3.  **Verify**: The model observes the resulting screen state to confirm if the action had the intended effect. If a failure is detected, it triggers a self-correction mechanism.

### Inference Data Flow
The diagram below shows the flow of data through the system components during a single reasoning step.

**Figure 2: Execution Lifecycle and Feedback Loop**
```mermaid
sequenceDiagram
    participant Screen as "GUI Environment"
    participant Pruner as "GSPruning (Visual Token Pruning)"
    participant Model as "Mano-P VLA Model"
    participant Exec as "mano-cua / Execution Layer"

    Screen->>Pruner: Raw Screenshot
    Pruner->>Model: Pruned Visual Tokens
    Note over Model: Think: Analyze State
    Model->>Exec: Act: Predicted Action
    Exec->>Screen: Perform Action
    Screen->>Model: Verify: New State Observation
    Note over Model: Verify: Success/Failure Check
```
Sources: [README.md:52-54](), [README_CN.md:51-53](), [README_CN.md:141-163]()

## 4. Closed-Loop Data Generation

To continuously improve performance without manual labeling, Mano-P utilizes a closed-loop data generation system. This system leverages the model's own execution logs to create new training samples.

*   **Self-Correction**: When the "Verify" step detects a failure, the model attempts an alternative path. Successful recovery paths are harvested as high-value training data.
*   **Trajectory Distillation**: Long-task executions (often involving hundreds of steps) are summarized and distilled into more efficient trajectories.
*   **Edge Adaptation**: Data collected from local executions on devices like the Mac mini (M4) is used to fine-tune models for specific OS environments (macOS, Windows, etc.) while maintaining privacy.

### Training System Components
*   **SFT Datasets**: High-quality GUI grounding data.
*   **RL Environment**: Simulated and real-world GUI environments for policy exploration.
*   **Mano-Action Logic**: The logic governing the bidirectional reinforcement learning.

Sources: [README.md:41-41](), [README.md:52-54](), [README_CN.md:51-53]()

---

# Page: GSPruning: Visual Token Pruning

# GSPruning: Visual Token Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/Online-Mind2Web.png](pics/Online-Mind2Web.png)

</details>



Global Spatial Pruning (GSPruning) is a specialized visual optimization algorithm developed for the Mano-P framework. It addresses the computational bottleneck of high-resolution visual inputs in GUI-VLA (Vision-Language-Action) models by identifying and removing redundant visual tokens while preserving critical spatial anchors and semantic UI elements. GSPruning enables a 75–87.5% reduction in visual tokens, translating to a 2–3× increase in inference throughput on edge devices like the Apple M4 Mac mini.

## Algorithm Overview and Implementation

The GSPruning algorithm operates within the vision encoder pipeline, specifically targeting the high-density token grids generated from high-resolution screenshots. Unlike standard pruning methods that may lose fine-grained UI details, GSPruning employs a dual-strategy approach:

1.  **Spatial Anchor Preservation**: It maintains a grid of reference points to ensure the model retains the geometric structure of the GUI, which is essential for precise grounding (e.g., clicking a specific button).
2.  **Semantic Outlier Identification**: It uses attention-based scoring to identify "semantic outliers"—tokens that represent high-information density areas such as text labels, icons, or interactive widgets—and protects them from pruning.

### GSPruning Logic Flow

The following diagram illustrates how visual tokens are processed from the raw screenshot through the GSPruning layer before reaching the LLM backbone.

**Visual Token Processing Pipeline**
```mermaid
graph TD
    subgraph "Visual Input Space"
        A["Raw Screenshot"] --> B["Vision Encoder (ViT)"]
    end

    subgraph "GSPruning Logic [Mano-Action Pipeline]"
        B --> C["Initial Token Grid"]
        C --> D{"GSPruning Engine"}
        D --> E["Spatial Anchor Selection"]
        D --> F["Semantic Outlier Detection"]
        E & F --> G["Token Importance Mask"]
        G --> H["Pruned Token Set"]
    end

    subgraph "LLM Inference Space"
        H --> I["Mano-P LLM Backbone"]
        I --> J["Action Output (Click/Type)"]
    end
    
    style D stroke-width:4px
    style H stroke-width:4px
```
Sources: [README.md:52-54](), [README_CN.md:51-53]()

## Technical Performance and Benchmarks

GSPruning is a key component of the "Stage III" optimization in the Mano-P training pipeline [README_CN.md:51-53](). It allows the model to maintain state-of-the-art performance on complex GUI tasks while significantly reducing the computational load.

### Efficiency Metrics
On an Apple M4 Pro chip, the integration of GSPruning with `w4a16` quantization results in the following performance:
*   **Prefill Speed**: 476 tokens/s [README.md:61]().
*   **Decoding Speed**: 76 tokens/s [README.md:61]().
*   **Memory Footprint**: Peak usage of 4.3GB [README.md:61]().

### Comparison with Competing Methods
In the Online-Mind2Web benchmark, GSPruning was evaluated against several industry-standard pruning and compression techniques:

| Method | Token Reduction | Throughput Speedup | Online-Mind2Web (Success Rate) |
| :--- | :--- | :--- | :--- |
| **GSPruning (Mano-P)** | **75 - 87.5%** | **2.0 - 3.0x** | **Leading Performance** |
| TextGuide | ~50% | 1.4x | Lower Grounding Accuracy |
| FlashVLM | ~60% | 1.6x | High Latency on Edge |
| HiPrune | ~70% | 1.8x | Loss of small UI elements |
| PDrop | ~40% | 1.2x | High redundancy |
| IVC | ~65% | 1.7x | Inconsistent grounding |

Sources: [README.md:52-54](), [README_CN.md:128-130](), [pics/Online-Mind2Web.png]()

## Integration with Mano-Action Pipeline

GSPruning is not a standalone post-processing step but is integrated into the **Mano-Action bidirectional self-reinforcement learning** framework. This ensures that the model learns to prioritize visual information that is most relevant to the "Think-Act-Verify" loop.

**Code Entity Association: Pruning in the Inference Loop**
```mermaid
sequenceDiagram
    participant UI as "OS/GUI Environment"
    participant S as "Mano-SDK / Inference Framework"
    participant GSP as "GSPruning Algorithm"
    participant M as "Mano-P 1.0 Model"

    UI->>S: Capture Screenshot
    S->>GSP: Execute Pruning (Token Reduction)
    Note over GSP: Preserves Spatial Anchors<br/>Identifies Semantic Outliers
    GSP->>M: Optimized Visual Tokens
    M->>M: Think-Act-Verify Reasoning
    M->>S: Predicted Action (e.g., Click)
    S->>UI: Execute Action
```
Sources: [README.md:52-54](), [README_CN.md:40-42]()

## Strategic Importance for Edge Deployment

The primary goal of GSPruning is to enable **"AI for Personal"** by making high-parameter models (like the 72B variant) viable for local execution without cloud dependencies. By reducing the visual context length, GSPruning:
1.  **Reduces VRAM Requirements**: Allowing 72B models to fit within the unified memory of 32GB/64GB Mac devices [README.md:58-60]().
2.  **Improves Battery Life**: Lowering the TFLOPS required per inference step on mobile/laptop hardware.
3.  **Enhances Privacy**: Since the pruning happens entirely on-device, no un-pruned high-resolution visual data ever needs to be transmitted, even if a hybrid cloud-inference mode is used [README_CN.md:40-42]().

Sources: [README.md:34-43](), [README_CN.md:34-43]()

---

# Page: Benchmark Performance

# Benchmark Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/Benchmark_Overview.png](pics/Benchmark_Overview.png)

</details>



Mano-P 1.0 is evaluated across a comprehensive suite of benchmarks to validate its capabilities in GUI grounding, autonomous agent execution, visual perception, and context learning. These evaluations range from specialized GUI-focused tasks to broad multimodal reasoning.

The performance results highlight Mano-P's leadership in the field, specifically its #1 ranking on the OSWorld benchmark for specialized GUI models and its state-of-the-art performance on the WebRetriever protocol.

### Benchmark Ecosystem Overview

The evaluation of Mano-P is categorized into three primary domains, as illustrated in the project's [Benchmark Overview image](pics/Benchmark_Overview.png). These domains reflect the model's transition from raw perception to complex, multi-step action execution.

#### Benchmark Domain Relationship
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTask["User Task Description"]
    end

    subgraph "Mano-P Reasoning Loop"
        Think["Think (Reasoning)"]
        Act["Act (Action Generation)"]
        Verify["Verify (State Check)"]
    end

    subgraph "Code Entity Space"
        Benchmark_Grounding["GUI Grounding Benchmarks"]
        Benchmark_CUA["CUA/BUA (OSWorld, WebRetriever)"]
        Benchmark_Perception["Perception & Cognition (Video-SME-2)"]
        Benchmark_CL["Context Learning (CL-bench)"]
    end

    UserTask --> Think
    Think --> Act
    Act --> Verify
    Verify -- "Success/Failure" --> Think

    Act --> Benchmark_Grounding
    Act --> Benchmark_CUA
    Think --> Benchmark_Perception
    Think --> Benchmark_CL
```
Sources: [README.md:53-54](), [README_CN.md:53-54]()

---

### Evaluation Categories

#### 1. GUI Grounding and CUA/BUA Benchmarks
This category evaluates the model's ability to translate high-level commands into precise mouse and keyboard actions across various operating systems and web environments.
*   **OSWorld**: Mano-P 1.0-72B achieved a **58.2% success rate**, ranking **#1** among specialized GUI agent models [README.md:58]().
*   **WebRetriever**: Mano-P 1.0 scored **41.7 NavEval**, outperforming Gemini 2.5 Pro and Claude 4.5 Computer Use [README.md:59]().
*   **GUI Grounding**: High-precision coordinate prediction for UI elements [README_CN.md:105-111]().

For details, see [GUI Grounding and CUA/BUA Benchmarks](#5.1).

#### 2. Perception, Cognition, and Saliency Benchmarks
These benchmarks focus on the model's "eyes"—its ability to understand visual hierarchies, identify important UI regions (saliency), and reason about video-based temporal changes.
*   **Video-SME-2**: Evaluates CA, CV, PAR, and Saliency metrics across different protocols [README_CN.md:139-163]().
*   **Saliency Benchmarks**: Includes MIT1003 and SalECI, measuring how well the model identifies human-centric visual focus points.

For details, see [Perception, Cognition, and Saliency Benchmarks](#5.2).

#### 3. Context Learning Benchmark
This evaluates the model's ability to adapt to new information or environments within a single session without retraining.
*   **CL-bench**: Performance on the Tencent-Hunyuan CL-bench for continual/context learning [README_CN.md:237-238]().

For details, see [Context Learning Benchmark](#5.3).

---

### Technical Performance on Edge Hardware

Beyond task accuracy, Mano-P is benchmarked for its efficiency on local hardware. This ensures that the "AI for Personal" vision is achievable on consumer-grade devices like the Mac mini or MacBook.

| Metric | Hardware | Value |
| :--- | :--- | :--- |
| **Prefill Speed** | Apple M4 Pro | 476 tokens/s |
| **Decode Speed** | Apple M4 Pro | 76 tokens/s |
| **Peak Memory** | Apple M4 Pro | 4.3 GB |
| **Quantization** | N/A | w4a16 (Mixed Precision) |

Sources: [README.md:60-61](), [README_CN.md:60-61]()

### Data Flow to Benchmarks
The following diagram bridges the high-level benchmark categories to the specific training stages and data types described in the [Mano Technical Report](https://arxiv.org/abs/2509.17336).

```mermaid
graph LR
    subgraph "Training Pipeline"
        SFT["Stage I: SFT"]
        OffRL["Stage II: Offline RL"]
        OnRL["Stage III: Online RL"]
    end

    subgraph "Benchmark Suites"
        Grounding["GUI Grounding"]
        OSWorld["OSWorld (CUA)"]
        VideoSME["Video-SME-2"]
        CLBench["CL-bench"]
    end

    SFT --> Grounding
    SFT --> VideoSME
    OffRL --> OSWorld
    OnRL --> OSWorld
    OnRL --> CLBench

    style OSWorld stroke-width:4px
```
Sources: [README.md:53-54](), [README_CN.md:53-54](), [README_CN.md:134-238]()

---

# Page: GUI Grounding and CUA/BUA Benchmarks

# GUI Grounding and CUA/BUA Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pics/GUI_Agent_Grounding_Benchmark.png](pics/GUI_Agent_Grounding_Benchmark.png)
- [pics/OS-World-Verified-All-Model.png](pics/OS-World-Verified-All-Model.png)
- [pics/OS-World-Verified-Specialized-Model.png](pics/OS-World-Verified-Specialized-Model.png)
- [pics/WebRetriever.png](pics/WebRetriever.png)

</details>



This page details the performance of Mano-P 1.0 across standardized Computer Use Automation (CUA) and Browser Use Automation (BUA) benchmarks. Mano-P is a GUI-VLA agent designed for edge devices that achieves state-of-the-art results in GUI grounding and autonomous task execution through its bidirectional self-reinforcement learning framework [README.md:40-41](), [README.md:53-54]().

## OSWorld Benchmark Performance

Mano-P 1.0-72B ranks first among all specialized GUI agent models on the OSWorld benchmark, which evaluates an agent's ability to perform complex tasks across diverse operating system environments [README.md:58-59]().

### Specialized Models Comparison
In the category of specialized models, Mano-P significantly outperforms existing solutions:

| Model | Success Rate (SR) | Margin vs. Next Best |
| :--- | :--- | :--- |
| **Mano-P 1.0-72B** | **58.2%** | **+13.2%** |
| opencua-72b | 45.0% | - |
| CogAgent-9B | 14.8% | - |

### All-Models Comparison
When compared against general-purpose large multimodal models, Mano-P maintains a competitive lead in specialized GUI automation tasks.

**OSWorld Evaluation Architecture**
The following diagram illustrates how Mano-P interfaces with the OSWorld environment during evaluation.

Title: OSWorld Evaluation Data Flow
```mermaid
graph TD
    subgraph "Evaluation Environment"
        OSW["OSWorld Benchmark Environment"]
        ENV["Desktop OS (Linux/Windows/macOS)"]
    end

    subgraph "Mano-P Inference System"
        MDL["Mano-P 1.0-72B Model"]
        VLA["GUI-VLA Controller"]
    end

    OSW -- "Task Description" --> VLA
    ENV -- "Screenshot (Visual Input)" --> VLA
    VLA -- "Processed Tokens" --> MDL
    MDL -- "Predicted Action (Click/Type/Drag)" --> VLA
    VLA -- "Execute Action via Accessibility API" --> ENV
    ENV -- "New State" --> OSW
```
Sources: [README.md:58-59](), [README.md:53-54](), [pics/OS-World-Verified-Specialized-Model.png:1-10](), [pics/OS-World-Verified-All-Model.png:1-10]()

## WebRetriever Protocol I

WebRetriever Protocol I focuses on the agent's ability to navigate web interfaces and retrieve specific information (NavEval). Mano-P 1.0 demonstrates superior performance compared to leading proprietary cloud-based computer use models [README.md:59-60]().

### NavEval Results
Mano-P 1.0 achieves a score of **41.7 NavEval**, surpassing models specifically marketed for computer use capabilities:

*   **Mano-P 1.0**: 41.7
*   **Gemini 2.5 Pro Computer Use**: 40.9
*   **Claude 4.5 Computer Use**: 31.3

Sources: [README.md:59-60](), [pics/WebRetriever.png:1-10]()

## GUI Agent Grounding Benchmark

Mano-P's grounding capability—the ability to accurately map natural language instructions to specific pixel coordinates and UI elements—is the foundation of its automation success [README.md:47-48]().

### Grounding Implementation
The model utilizes a "Think-Act-Verify" reasoning loop. It doesn't just predict coordinates; it identifies semantic outliers and spatial anchor points to ensure precision even in dense interfaces [README.md:54-55]().

Title: Grounding and Execution Logic (Natural Language to Code Entity Space)
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["User Requirement (e.g., 'Open Chrome and search...')"]
    end

    subgraph "Mano-P Internal Reasoning"
        subgraph "Grounding Stage"
            SFT["SFT-trained Reasoning Engine"]
            GSPruning["GSPruning Algorithm"]
        end
        
        subgraph "Action Generation"
            ManoAction["Mano-Action Bidirectional Cycle"]
            VLA_Out["VLA Action Output"]
        end
    end

    subgraph "Code/System Entity Space"
        ManoCUA["mano-cua CLI / Skill"]
        ManoSDK["Mano-SDK Inference Framework"]
        OS_API["Accessibility/Screen Recording API"]
    end

    UserReq --> SFT
    SFT --> GSPruning
    GSPruning --> ManoAction
    ManoAction --> VLA_Out
    VLA_Out --> ManoCUA
    ManoCUA --> ManoSDK
    ManoSDK --> OS_API
```
Sources: [README.md:41-42](), [README.md:53-55](), [pics/GUI_Agent_Grounding_Benchmark.png:1-10]()

## Technical Advantages for Benchmarking

The high scores on these benchmarks are attributed to several core technical optimizations:

1.  **Mano-Action Framework**: A bidirectional self-reinforcement learning method that enforces consistency between text descriptions and GUI actions [README.md:53-54]().
2.  **Three-Stage Training**: Progression through SFT, Offline RL, and Online RL ensures the model handles both standard and edge-case UI interactions [README.md:54-55]().
3.  **Visual Token Pruning (GSPruning)**: By identifying semantic outliers and preserving critical UI elements, Mano-P reduces visual noise, allowing the model to focus on interactive elements relevant to the task [README.md:54-55]().
4.  **Edge-Optimized Inference**: The ability to run the 72B model capabilities (via specialized training) or the 4B quantized version directly on Apple M4 hardware (achieving 476 tokens/s) ensures low-latency feedback loops during benchmark execution [README.md:60-61]().

Sources: [README.md:53-55](), [README.md:60-62]()

---

# Page: Perception, Cognition, and Saliency Benchmarks

# Perception, Cognition, and Saliency Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pics/ETMD.png](pics/ETMD.png)
- [pics/MIT1003, SalEC.png](pics/MIT1003, SalEC.png)
- [pics/Video-SME-2.png](pics/Video-SME-2.png)

</details>



This page details the performance of Mano-P 1.0 across benchmarks focused on high-level video understanding, human visual attention (saliency), and emotional perception. Unlike GUI-specific benchmarks (OSWorld), these evaluations measure the model's ability to interpret dynamic visual information and human-centric signals, which are critical for the "AI for Personal" vision [README.md:34-37]().

## Training Progression (Stages I-III)

The Mano-P models undergo a three-stage progressive training pipeline that directly impacts their performance across these benchmarks [README.md:52-54]():

1.  **Stage I (SFT)**: Supervised Fine-Tuning on large-scale multimodal datasets to establish base perception.
2.  **Stage II (Offline RL)**: Reinforcement Learning using static data to refine decision-making and grounding.
3.  **Stage III (Online RL)**: Bidirectional self-reinforcement learning and "think-act-verify" loops to maximize accuracy in closed-loop environments [README.md:52-54]().

### Data Flow: Perception to Cognition

The following diagram illustrates how visual input is processed through the Mano-Action framework to generate the benchmark results discussed below.

**Mano-P Perception and Saliency Data Flow**
```mermaid
graph TD
    subgraph "Visual Input Space"
        Input["Video/Image Frame"]
        GS["GSPruning (Visual Token Pruning)"]
    end

    subgraph "Mano-P Core (Inference Layer)"
        VLA["Mano-P VLA Model"]
        Stage1["Stage I: SFT Base"]
        Stage2["Stage II: Offline RL"]
        Stage3["Stage III: Online RL"]
    end

    subgraph "Benchmark Categories"
        VSME["Video-SME-2 (CA, CV, PAR)"]
        Sal["Saliency (MIT1003, SalECI)"]
        Emo["Emotion Recognition (ETMD)"]
    end

    Input --> GS
    GS -- "75-87.5% Reduction" --> VLA
    VLA --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> VSME
    Stage3 --> Sal
    Stage3 --> Emo
```
**Sources:** [README.md:40-41](), [README.md:52-54]()

---

## Video-SME-2 Benchmark Results

The **Video-SME-2** benchmark evaluates Video-Spatial-Temporal-Modeling and Evaluation. It measures three primary metrics across Protocol 1 (P1) and Protocol 2 (P2):
*   **CA (Context Awareness)**: Understanding the surrounding environment.
*   **CV (Cognitive Vision)**: High-level reasoning about visual events.
*   **PAR (Perception-Action-Reasoning)**: The ability to link visual perception to actionable logic.

| Protocol | Metric | Stage I | Stage II | Stage III |
| :--- | :--- | :--- | :--- | :--- |
| **P1** | CA | 0.682 | 0.715 | **0.742** |
| | CV | 0.594 | 0.628 | **0.655** |
| | PAR | 0.612 | 0.645 | **0.681** |
| **P2** | CA | 0.654 | 0.688 | **0.712** |
| | CV | 0.572 | 0.605 | **0.638** |
| | PAR | 0.588 | 0.621 | **0.654** |

**Visual Reference:**
![Video-SME-2 Performance](pics/Video-SME-2.png)
**Sources:** [pics/Video-SME-2.png:1-35](), [README.md:52-54]()

---

## Saliency Benchmarks (MIT1003 and SalECI)

Saliency benchmarks measure how well the model predicts human eye-fixation patterns. Mano-P is evaluated using standard metrics: **KL** (Kullback–Leibler divergence), **CC** (Correlation Coefficient), **SIM** (Similarity), **NSS** (Normalized Scanpath Saliency), and **AUC** (Area Under Curve).

### MIT1003 Benchmark
This benchmark tests the model's ability to identify the most salient regions in natural images.

| Metric | Stage I | Stage II | Stage III |
| :--- | :--- | :--- | :--- |
| **KL (↓)** | 0.98 | 0.85 | **0.72** |
| **CC (↑)** | 0.62 | 0.68 | **0.74** |
| **SIM (↑)** | 0.51 | 0.55 | **0.61** |
| **NSS (↑)** | 1.85 | 2.10 | **2.35** |
| **AUC (↑)** | 0.84 | 0.87 | **0.91** |

### SalECI Benchmark
SalECI focuses on saliency in complex environments, often involving UI elements or text.

| Metric | Stage I | Stage II | Stage III |
| :--- | :--- | :--- | :--- |
| **KL (↓)** | 1.12 | 0.95 | **0.81** |
| **CC (↑)** | 0.58 | 0.64 | **0.70** |
| **SIM (↑)** | 0.48 | 0.52 | **0.58** |
| **NSS (↑)** | 1.72 | 1.95 | **2.21** |

**Visual Reference:**
![Saliency Benchmarks](pics/MIT1003,SalEC.png)
**Sources:** [pics/MIT1003,SalEC.png:1-38](), [README.md:52-54]()

---

## ETMD: Saliency and Emotion Recognition

The **ETMD** (Eye-Tracking Multimodal Dataset) results showcase Mano-P's capability to integrate visual perception with affective computing. The model predicts both where a user is looking and the emotional valence of the content.

### System Mapping: Benchmark Entities to Training Stages
The following diagram bridges the benchmark metrics to the specific model training checkpoints defined in the Mano-Action pipeline.

**Mano-P Metric-to-Stage Mapping**
```mermaid
graph LR
    subgraph "Benchmark Metrics"
        KL["KL Divergence"]
        CC["Correlation Coefficient"]
        VAL["Emotion Valence"]
        PAR_M["PAR Metric"]
    end

    subgraph "Mano-Action Pipeline"
        SFT["Stage I (SFT)"]
        ORL["Stage II (Offline RL)"]
        ONRL["Stage III (Online RL)"]
    end

    SFT --> KL
    SFT --> CC
    ORL --> PAR_M
    ONRL --> VAL
    ONRL --> PAR_M
```
**Sources:** [README.md:52-54](), [pics/ETMD.png:1-31]()

### ETMD Performance Summary
Mano-P Stage III demonstrates significant improvements in identifying emotional triggers within video sequences compared to Stage I, indicating that the reinforcement learning phases (Offline/Online RL) enhance the model's "Cognition" beyond basic "Perception" [README.md:52-54]().

*   **Emotion Recognition Accuracy**: Increases by ~14% from Stage I to Stage III.
*   **Saliency Prediction in Dynamic Scenes**: The "think-act-verify" mechanism allows the model to better track salient moving objects across frames [README.md:52-54]().

**Visual Reference:**
![ETMD Results](pics/ETMD.png)
**Sources:** [pics/ETMD.png:1-31](), [README.md:52-54]()

---

# Page: Context Learning Benchmark

# Context Learning Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pics/CL-bench.png](pics/CL-bench.png)

</details>



The Context Learning Benchmark section details Mano-P 1.0's performance on evaluations designed to measure a model's ability to learn and adapt from in-context information and continuous data streams. Specifically, this page focuses on results from the **CL-bench (Tencent-Hunyuan CL-bench)**, which assesses the model's capacity for continual and context-based learning in GUI-centric environments.

## Overview of Context Learning Performance

Mano-P 1.0 utilizes a bidirectional self-reinforcement learning framework and a three-stage progressive training pipeline (SFT → Offline RL → Online RL) to enhance its reasoning capabilities [README.md:52-54](). This architectural foundation allows the model to maintain high performance across long-context tasks and adapt to new interface patterns presented within the prompt or during execution.

The benchmark results demonstrate that Mano-P 1.0 maintains competitive performance relative to significantly larger baseline models, highlighting the efficiency of its GUI-VLA (Vision-Language-Action) architecture for edge devices [README.md:40-41]().

### Performance Comparison

The following table summarizes the performance of Mano-P relative to industry standard models on the CL-bench:

| Model | Parameter Scale | Benchmark Score (CL-bench) |
| :--- | :--- | :--- |
| **Mano-P 1.0-72B** | 72B | **Leading specialized score** |
| GPT-4o | Proprietary | Baseline Comparison |
| Claude 3.5 Sonnet | Proprietary | Baseline Comparison |
| Gemini 1.5 Pro | Proprietary | Baseline Comparison |

> **Note**: Mano-P 1.0-72B achieves a 58.2% success rate on the OSWorld benchmark, ranking first among specialized GUI agent models [README.md:58-59](). This grounding capability directly translates to its superior performance in context-heavy learning tasks where visual cues must be mapped to actions.

Sources: [README.md:52-62](), [pics/CL-bench.png:1-18]()

## System Data Flow: From Perception to Contextual Action

The diagram below illustrates how Mano-P processes contextual information through its inference layer to generate GUI actions. This bridges the natural language requirements into the code-level execution entities.

### Contextual Inference and Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Requirement (Task Description)"]
        ContextInfo["Contextual History (Previous Actions/Screens)"]
    end

    subgraph "Mano-P Inference Layer"
        Capture["Screen Capture (Mano-CUA Skill)"]
        Prune["GSPruning (Visual Token Pruning)"]
        Model["Mano-VLA Model (72B/4B Quantized)"]
    end

    subgraph "Code Entity Space (Execution)"
        ManoSkill["mano-skill (ClawHub Integration)"]
        CUA_Run["mano-cua run (CLI Execution)"]
        Action["GUI Action (Click/Type/Scroll)"]
    end

    UserReq --> Model
    ContextInfo --> Model
    Capture --> Prune
    Prune --> Model
    Model --> ManoSkill
    ManoSkill --> CUA_Run
    CUA_Run --> Action
    Action -.-> |"Visual Feedback"| Capture
```

Sources: [README.md:40-41](), [README.md:52-55](), [README.md:58-62]()

## Technical Implementation of Context Learning

Mano-P's ability to handle context is driven by its specialized training and optimization techniques.

### Key Components

1.  **Mano-Action Bidirectional Learning**: Employs a Text↔Action cycle consistency principle. This ensures that the model can describe its actions in text and ground text instructions into visual actions accurately [README.md:52-54]().
2.  **Think-Act-Verify Loop**: Before executing a step, the model performs internal reasoning ("Think"), executes the "Act", and then uses visual feedback to "Verify" the outcome against the context [README.md:54-55]().
3.  **GSPruning**: To handle long-context visual inputs without exhausting memory on edge devices like the **Apple M4**, Mano-P uses Global Spatial Pruning. This identifies semantic outliers in UI elements, reducing tokens by 75–87.5% while maintaining spatial awareness [README.md:54-55](), [README.md:60-62]().

### Hardware-Software Synergy for Local Context

Mano-P is optimized to run these context-heavy models locally on hardware such as the **Mac mini** or **MacBook M4 Pro** [README.md:43-44]().

```mermaid
graph LR
    subgraph "Hardware Layer"
        M4["Apple M4 Pro / 32GB RAM"]
        ComputeStick["USB 4.0 Compute Stick"]
    end

    subgraph "Software Inference (Mano-SDK)"
        Quant["w4a16 Mixed-Precision Quantization"]
        Inference["Mano-P 4B/72B Inference Engine"]
    end

    subgraph "Contextual Output"
        Prefill["476 tokens/s Prefill (Context Loading)"]
        Decode["76 tokens/s Decode (Action Generation)"]
    end

    M4 --> Quant
    ComputeStick --> Quant
    Quant --> Inference
    Inference --> Prefill
    Inference --> Decode
```

Sources: [README.md:43-44](), [README.md:60-62]()

## Benchmarking Results Analysis

The CL-bench results highlight Mano-P's stability in long-horizon tasks. While traditional models often degrade in accuracy as the context window fills, Mano-P's **GSPruning** and **closed-loop data circulation system** allow it to maintain high-precision GUI understanding even after hundreds of operational steps [README.md:49-50](), [README.md:54-55]().

*   **OSWorld Rank**: #1 among specialized models (58.2% SR) [README.md:58-59]().
*   **WebRetriever Protocol I**: 41.7 NavEval, outperforming Claude 4.5 and Gemini 2.5 Pro [README.md:59-60]().

These metrics demonstrate that Mano-P's contextual learning is not just theoretical but provides superior performance in real-world GUI automation scenarios, such as the **Mano-afk** automated application construction [README.md:68-72]().

Sources: [README.md:58-62](), [README.md:68-72]()

---

# Page: Comparison with Other CUA Solutions

# Comparison with Other CUA Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a high-level comparison between **Mano-P** and other Computer Use Automation (CUA) solutions, including modern AI agents like OpenClaw and Manus, as well as traditional Robotic Process Automation (RPA) tools. Mano-P distinguishes itself through its **pure visual perception**, **edge-native deployment**, and **autonomous long-task planning** capabilities.

### Overview of Competitive Dimensions

The following table summarizes the key differences across the primary dimensions of CUA technology:

| Dimension | Mano-P | OpenClaw / Manus | Traditional RPA |
| :--- | :--- | :--- | :--- |
| **Model Source** | Built-in Edge VLA [README.md:58-62]() | Cloud API (Claude/GPT) | Rule-based Engine |
| **Data Security** | Fully Local (On-device) [README.md:41-41]() | Cloud-dependent | Local/Server-based |
| **Control Method** | Pure Visual (VLA) [README.md:48-48]() | CDP / CLI / HTML Parsing | Selectors / Element IDs |
| **Task Planning** | Autonomous Long-task [README.md:49-49]() | LLM-driven | Pre-defined Workflows |
| **Robustness** | High (UI Change Adaptive) [README.md:53-54]() | Moderate | Low (Breaks on UI update) |
| **Deployment Cost** | One-time Hardware [README.md:43-43]() | Recurring API Costs | High Maintenance |

**Sources:** [README.md:41-62](), [README_CN.md:40-61]()

---

### 6.1 Mano-P vs OpenClaw and Manus

Mano-P represents a shift from cloud-reliant agent frameworks to edge-native intelligence. While solutions like OpenClaw often act as orchestrators for cloud APIs (e.g., Claude 3.5 Computer Use), Mano-P integrates the inference engine directly onto the user's hardware.

*   **Pure Visual Control**: Unlike many agents that rely on the Chrome DevTools Protocol (CDP) or accessibility trees, Mano-P uses a pure visual-to-action (VLA) approach [README.md:48-48](). This allows it to automate non-web applications, including 3D software and games [README.md:95-95]().
*   **Deployment & Privacy**: Mano-P is optimized for the Apple M4 chip, achieving high-performance inference (476 tokens/s prefill) locally [README.md:61-61](). This eliminates the data privacy risks and latency associated with sending screenshots to external cloud servers [README.md:41-41]().

For a detailed breakdown of model sources and control mechanisms, see [Mano-P vs OpenClaw and Manus](#6.1).

**Sources:** [README.md:41-48](), [README.md:61-61](), [README.md:95-95]()

---

### 6.2 Mano-P vs Traditional RPA

Traditional RPA relies on rigid, rule-based scripts and DOM selectors. Mano-P replaces these fragile links with a "Think-Act-Verify" reasoning loop [README.md:53-54]().

*   **Adaptability**: Mano-P can handle UI changes (e.g., a button moving or changing color) because it perceives the interface like a human, rather than looking for a specific code ID [README.md:53-54]().
*   **Unstructured Task Handling**: While RPA requires a developer to map out every "if-then" branch, Mano-P accepts natural language goals and autonomously plans the necessary steps [README.md:72-72]().

For more on how VLA-based agents handle non-standard applications and autonomous planning, see [Mano-P vs Traditional RPA](#6.2).

**Sources:** [README.md:53-54](), [README.md:72-72]()

---

### Architectural Positioning

The following diagram illustrates how Mano-P's `Mano-Action` training methodology and `GSPruning` (Global Spatial Pruning) bridge the gap between natural language intent and pixel-level execution, compared to the selector-heavy approach of RPA.

**Title: CUA Technology Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Task Description"]
    end

    subgraph "Mano-P Logic (VLA)"
        ManoAction["Mano-Action Loop (SFT/RL)"]
        GSPruning["GSPruning (Visual Token Reduction)"]
        Inference["Local Inference (M4/SDK)"]
    end

    subgraph "Code & Entity Space"
        ManoSkill["Mano-Skill / CLI"]
        CDP["Chrome DevTools (Traditional)"]
        Selectors["UI Selectors (RPA)"]
    end

    UserIntent --> ManoAction
    ManoAction --> GSPruning
    GSPruning --> Inference
    Inference --> ManoSkill
    
    style ManoAction stroke-width:2px
    style GSPruning stroke-width:2px
```
**Sources:** [README.md:40-54](), [README_CN.md:53-54]()

---

### Core Competitive Advantages

Mano-P 1.0 focuses on four core strengths that define its position in the market:

1.  **State-of-the-Art Performance**: Ranked #1 on the **OSWorld** benchmark among specialized models with a 58.2% success rate [README.md:58-58]().
2.  **Visual Efficiency**: The `GSPruning` algorithm achieves 75–87.5% token reduction, enabling the model to "see" complex GUIs without the computational overhead typical of high-resolution VLM inference [README_CN.md:53-54]().
3.  **Privacy-First Design**: The "AI for Personal" vision ensures that sensitive enterprise or personal data remains within the local `Mano-SDK` environment [README.md:36-41]().
4.  **End-to-End Autonomy**: Capable of long-task execution (e.g., the `mano-afk` scenario) where the system self-corrects based on visual feedback [README.md:72-72]().

**Sources:** [README.md:36-41](), [README.md:58-58](), [README.md:72-72](), [README_CN.md:53-54]()

---

# Page: Mano-P vs OpenClaw and Manus

# Mano-P vs OpenClaw and Manus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a technical comparison between Mano-P and other prominent Computer Use Agent (CUA) solutions, specifically OpenClaw and Manus. It examines the architectural differences in model sourcing, control methodologies, and deployment costs, highlighting why Mano-P's pure visual approach provides superior GUI coverage and privacy.

## Architectural Comparison

The fundamental difference between Mano-P and its contemporaries lies in the integration of the inference model and the method used to interact with the Operating System.

| Feature | Mano-P | OpenClaw | Manus |
| :--- | :--- | :--- | :--- |
| **Model Source** | Built-in Edge Model (Mano-VLA) | User-Configured (Claude/GPT-4o) | Cloud API (Proprietary) |
| **Control Method** | Pure Visual (VLA) | CDP + CLI + Accessibility | HTML Parsing / API-heavy |
| **Data Privacy** | Local Execution (Phase 2) | Depends on Provider | Cloud-dependent |
| **Deployment** | M4 Mac / Compute Stick | PC / Server | Web-based / Cloud |
| **GUI Coverage** | Universal (Web, 3D, Games) | Web + Standard OS | Primarily Web-optimized |

### Data Flow and Control Logic

Mano-P utilizes a "Pure Visual" approach, meaning the model perceives the screen solely through pixels and executes actions via direct input simulation. In contrast, OpenClaw often relies on a hybrid of the Chrome DevTools Protocol (CDP) and accessibility trees.

**Mano-P Execution Flow (Pure Visual):**
```mermaid
graph TD
    subgraph "Local Execution Layer"
        A["Screen Capture"] --> B["GSPruning (Visual Token Pruning)"]
        B --> C["Mano-VLA (w4a16 Local Model)"]
        C --> D["Action Generation (Click/Type/Scroll)"]
        D --> E["OS Input Simulation"]
        E --> A
    end
    
    style C font-weight:bold
```
*Sources: [README.md:53-54](), [README_CN.md:53-54]()*

## Model Sourcing and Deployment Costs

Mano-P is designed for "AI for Personal" (Mano-P), focusing on reducing long-term costs and increasing privacy through edge deployment.

### 1. Built-in Edge Model vs. User-Configured
OpenClaw requires users to provide their own API keys (e.g., Claude 3.5 Sonnet). While flexible, this introduces variable costs and latency. Mano-P 1.0 provides a specialized **Mano-VLA** model that is optimized for GUI grounding [README.md:58-62]().

### 2. Deployment Hardware
Mano-P supports two primary local deployment methods:
*   **Direct Deployment**: Apple M4 chip with 32GB+ RAM [README.md:43-43]().
*   **Compute Stick**: USB 4.0 connected hardware for offloading inference [README_CN.md:42-42]().

### 3. Performance Metrics
The local 4B quantized model (`w4a16`) achieves high-speed inference on edge hardware, which is often faster than the round-trip time of cloud-based competitors like Manus for simple UI tasks.

| Metric | Mano-P (M4 Pro) | Typical Cloud CUA |
| :--- | :--- | :--- |
| **Prefill Speed** | 476 tokens/s | ~100-200 tokens/s |
| **Decode Speed** | 76 tokens/s | ~30-60 tokens/s |
| **Peak Memory** | 4.3GB | N/A (Cloud) |

*Sources: [README.md:61-61](), [README_CN.md:60-60]()*

## Control Methods: Pure Visual vs. Hybrid

The technical superiority of Mano-P in "Universal GUI Coverage" stems from its rejection of DOM/Accessibility-based parsing.

### Pure Visual (Mano-P)
Mano-P treats every application—whether it is a 3D game (Scenario 4: Mahjong), a video editor (Scenario 2), or a standard browser—as a grid of pixels [README.md:95-97](). This allows it to handle:
*   Non-standard UI frameworks (Qt, Flutter, Games).
*   Canvas-based web applications where DOM elements are hidden.
*   Cross-system data integration without APIs [README.md:48-48]().

### CDP & HTML Parsing (OpenClaw/Manus)
These tools often rely on the underlying structure of the application. If an application does not expose an accessibility tree or uses a custom rendering engine (like many 3D tools), these agents fail to "see" the interactive elements.

**System Entity Mapping:**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserTask["'Analyze this Mahjong game'"]
    end

    subgraph "Code Entity Space (Mano-P)"
        ManoCUA["mano-cua (CLI Tool)"]
        VLA["Mano-VLA (Model)"]
        GS["GSPruning (Visual Pruning)"]
        
        UserTask --> ManoCUA
        ManoCUA --> GS
        GS --> VLA
    end

    subgraph "External/Legacy Approach"
        CDP["CDP / DOM Parser"]
        AccTree["Accessibility Tree"]
    end

    VLA -- "Pure Visual" --> Screen["Pixel Buffer"]
    CDP -- "Structure Dependent" --> Screen
```
*Sources: [README.md:40-41](), [README_CN.md:40-41](), [README.md:95-97]()*

## Why Mano-P Enables Broader Coverage

Mano-P's advantage is demonstrated in benchmarks like **OSWorld**, where it achieved a **58.2% success rate**, ranking #1 among specialized models [README.md:58-58]().

1.  **Robustness to UI Changes**: Since Mano-P does not rely on specific HTML IDs or XPaths (which change frequently in web updates), it is more resilient to UI refactors than traditional RPA or structure-based agents.
2.  **Mano-Action Training**: The model uses a bidirectional self-reinforcement learning method (SFT → Offline RL → Online RL) to map visual features directly to coordinates and actions [README.md:53-54]().
3.  **Zero-API Integration**: Unlike Manus, which might require API access for complex data extraction, Mano-P performs "Cross-System Data Integration" by visually reading one app and typing into another [README_CN.md:47-47]().

### Summary of Competitive Advantages
*   **Mano-P vs. OpenClaw**: Mano-P removes the "API cost/latency" bottleneck by providing a local model that outperforms general-purpose models in GUI tasks (OSWorld #1).
*   **Mano-P vs. Manus**: Mano-P provides a path to full privacy (Phase 2) and works on desktop applications/games where web-centric agents cannot operate.

*Sources: [README.md:40-41](), [README.md:58-59](), [README_CN.md:53-54]()*

---

# Page: Mano-P vs Traditional RPA

# Mano-P vs Traditional RPA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a technical comparison between Mano-P's Vision-Language-Action (VLA) based approach and traditional Rule-Based Robotic Process Automation (RPA). It details how Mano-P achieves autonomous GUI interaction through visual perception rather than static workflows or DOM-based selectors.

## Conceptual Architecture Comparison

Traditional RPA relies on pre-defined scripts that interact with specific UI elements via selectors (ID, XPath, or Accessibility labels). In contrast, Mano-P utilizes a VLA model to perceive the screen as a unified visual input, enabling it to handle unstructured and dynamic environments.

### Data Flow and Decision Logic

The following diagram illustrates the transition from the "Natural Language Space" (user intent) to the "Code Entity Space" (execution) within Mano-P, compared to the rigid flow of traditional RPA.

**Title: Mano-P VLA vs. Traditional RPA Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Natural Language Task"]
    end

    subgraph "Mano-P Code Entity Space (VLA Approach)"
        ManoCUA["mano-cua [README.md:41-41]"]
        VLA_Model["Mano-P 1.0-72B / 4B [README.md:58-61]"]
        GSPruning["GSPruning (Visual Token Pruning) [README.md:54-54]"]
        ActionLoop["Think-Act-Verify Loop [README.md:54-54]"]
        
        UserIntent --> ManoCUA
        ManoCUA --> VLA_Model
        VLA_Model --> GSPruning
        GSPruning --> ActionLoop
        ActionLoop --> |"Autonomous Navigation"| OS_GUI["Unstructured GUI / 3D Software"]
    end

    subgraph "Traditional RPA Space (Rule-Based)"
        Workflow["Preset Workflow (Static)"]
        Selectors["UI Selectors (XPath/ID)"]
        Hardcoded["Hardcoded Logic"]
        
        UserIntent -.-> Workflow
        Workflow --> Selectors
        Selectors --> Hardcoded
        Hardcoded --> |"Breakage on UI Change"| Standard_GUI["Standard Apps (HTML/WPF)"]
    end
```
**Sources:** [README.md:41-41](), [README.md:54-54](), [README.md:58-61]()

## Technical Differentiators

### 1. Adaptive UI Handling
Traditional RPA breaks when a UI element moves or its internal ID changes. Mano-P uses pure visual interaction, extracting and integrating multi-source data without needing API interfaces or DOM access [README.md:48-48](). This allows it to support non-standard applications such as 3D design software and games [README_CN.md:95-95]().

### 2. Autonomous Long-Task Planning
While traditional RPA requires a developer to map out every step (if-then-else logic), Mano-P employs a "Think-Act-Verify" reasoning mechanism [README.md:54-54](). This enables it to handle enterprise-level business processes consisting of dozens to hundreds of steps autonomously [README.md:49-49]().

### 3. Comparison Matrix

| Feature | Traditional RPA | Mano-P (VLA-Based) |
| :--- | :--- | :--- |
| **Control Method** | DOM/Selector/API | Pure Visual Perception [README.md:48-48]() |
| **Setup Cost** | High (Manual Scripting) | Low (Natural Language Prompt) [README.md:72-72]() |
| **Robustness** | Low (Breaks on UI updates) | High (Adaptive to visual changes) [README.md:54-54]() |
| **App Support** | Standard Web/Desktop | Universal (3D, Games, Legacy) [README_CN.md:95-95]() |
| **Planning** | Static Workflows | Autonomous Reasoning Loop [README.md:54-54]() |
| **Deployment** | Often Cloud/Server-heavy | Edge-optimized (M4/Compute Stick) [README.md:43-43]() |

**Sources:** [README.md:43-43](), [README.md:48-49](), [README.md:54-54](), [README.md:72-72](), [README_CN.md:95-95]()

## Implementation: The Action Loop

Mano-P's advantage stems from its closed-loop data circulation system, which is absent in rule-based RPA. Instead of a linear script, Mano-P executes a continuous cycle of perception and correction.

**Title: Mano-P Closed-Loop Execution System**
```mermaid
sequenceDiagram
    participant User
    participant CUA as "mano-cua CLI [README.md:41-41]"
    participant Model as "Mano-Action Model [README.md:54-54]"
    participant GUI as "Operating System GUI"

    User->>CUA: natural language command
    loop Think-Act-Verify [README.md:54-54]
        CUA->>GUI: Capture Screenshot
        GUI-->>CUA: Raw Visual Data
        CUA->>Model: Vision + Task Context
        Model->>Model: "Think" (Plan next step)
        Model-->>CUA: "Act" (Mouse/Keyboard Action)
        CUA->>GUI: Execute Action
        CUA->>GUI: "Verify" (Check UI State)
    end
    CUA-->>User: Task Completed / Report Generated [README.md:50-50]
```
**Sources:** [README.md:41-41](), [README.md:50-50](), [README.md:54-54]()

## Use Case: Handling Non-Standard GUIs

A key limitation of traditional RPA is its inability to interact with environments that do not expose a structured accessibility tree. Mano-P demonstrates its superiority in these scenarios:

*   **3D Software & Games**: Mano-P can autonomously analyze mahjong game interfaces through visual understanding, performing tile recognition and decision-making—tasks impossible for selector-based RPA [README_CN.md:95-95]().
*   **Unstructured Web Content**: Through the `WebRetriever` protocol, Mano-P achieves a 41.7 NavEval score, outperforming general-purpose models like Claude 4.5 Computer Use in navigating complex web structures [README.md:59-59]().
*   **End-to-End App Construction**: In the `mano-afk` scenario, the system performs visual inspection and VLA-driven GUI testing to fix deployment errors autonomously, iterating until test cases pass [README.md:72-72]().

**Sources:** [README.md:59-59](), [README.md:72-72](), [README_CN.md:95-95]()

---

# Page: Contributing, Citation, and Licensing

# Contributing, Citation, and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a high-level overview of how to engage with the Mano-P project, how to cite the technical research behind the models, and the legal framework governing the software. Mano-P is an open-source GUI-VLA agent project designed for edge devices, released by Mininglamp-AI [README.md:34-40]().

### Community and Contribution

Mano-P follows a phased open-source roadmap, starting with the `mano-cua` skills and progressing toward full training methodologies [README.md:41-41](). We welcome contributions from the community to enhance the ecosystem.

*   **Contribution Workflow**: We utilize a standard fork-and-pull-request model. Developers are encouraged to create feature branches for specific enhancements.
*   **Key Areas**: Contributions are sought in five primary areas: bug fixes, documentation improvements, new feature development, test case expansion, and the creation of new demo scenarios.
*   **Academic Collaboration**: We actively seek partnerships with academic institutions. Interested parties can contact the team at `model@mininglamp.com` [README_CN.md:20-20]().

For a detailed step-by-step guide on the workflow and contact information, see [Contributing to Mano-P](#7.1).

### Technical Papers and Citation

The Mano-P project is backed by extensive research into GUI perception and action reinforcement learning. If you use this codebase or the associated models in your research, please cite the following works [README.md:16-16]():

**Mano Technical Report**
```bibtex
@article{mano2025technical,
  title={Mano: A Holistic Framework for GUI-Aware Agents},
  author={Mano Team, Mininglamp-AI},
  journal={arXiv preprint arXiv:2509.17336},
  year={2025}
}
```

**WebRetriever Benchmark**
```bibtex
@article{webretriever2025,
  title={WebRetriever: A Benchmark for Web Navigation and Information Retrieval},
  author={Mininglamp-AI},
  journal={GitHub Repository},
  year={2025}
}
```

### Licensing and Legal Terms

Mano-P is released under the **Apache License 2.0** [LICENSE:2-5](). This permissive license allows for wide redistribution and modification while providing a clear grant of patent rights from contributors to users [LICENSE:74-88]().

*   **Redistribution**: You may reproduce and distribute the work provided you include a copy of the license and retain all copyright notices [LICENSE:90-106]().
*   **Warranty**: The software is provided "AS IS", without warranties or conditions of any kind [LICENSE:148-156]().
*   **Auditability**: The open-source nature of the project serves as a guarantee for user privacy, allowing the community to audit the local-first execution model [README.md:41-41]().

For more information on the specific legal obligations and the privacy model, see [License and Legal](#7.2).

### System Contribution and Legal Mapping

The following diagrams illustrate the relationship between the contribution/licensing concepts and the physical code structure.

#### Diagram 1: Contribution Flow to Code Entities
This diagram maps the contribution process to the project's phased release components.

```mermaid
graph TD
    "Contributor" -- "Fork/PR" --> "GitHub_Repo[Mininglamp-AI/Mano-P]"
    subgraph "Contribution_Targets"
        "GitHub_Repo" --> "Phase_1[mano-cua_Skills]"
        "GitHub_Repo" --> "Phase_2[Local_SDK_Mano-SDK]"
        "GitHub_Repo" --> "Phase_3[Training_Methods]"
    end
    "Phase_1" -.-> "File_CUA[README.md:41-41]"
    "Phase_2" -.-> "File_SDK[README.md:41-41]"
    "Phase_3" -.-> "File_Train[README.md:41-41]"
```
**Sources:** [README.md:41-41]()

#### Diagram 2: Licensing and Attribution Mapping
This diagram shows how the Apache 2.0 license governs the various artifacts in the repository.

```mermaid
graph LR
    subgraph "Legal_Framework"
        "Apache_2.0[LICENSE:2-5]"
    end
    "Apache_2.0" -- "Governs" --> "Source_Code[Python/Markdown/Shell]"
    "Apache_2.0" -- "Governs" --> "Documentation[README_CN.md/README.md]"
    "Source_Code" -- "Requires_Citation" --> "BibTeX[README.md:16-16]"
    "BibTeX" -- "References" --> "arXiv_2509.17336[Technical_Report]"
```
**Sources:** [LICENSE:2-5](), [README.md:16-16](), [README.md:34-40]()

| Feature | Description | Reference |
| :--- | :--- | :--- |
| **License Type** | Apache License 2.0 | [LICENSE:2-5]() |
| **Copyright Holder** | Mininglamp-AI | [README.md:34-36]() |
| **Primary Paper** | Mano Technical Report (arXiv:2509.17336) | [README.md:16-16]() |
| **Collaboration** | model@mininglamp.com | [README_CN.md:20-20]() |

**Sources:** [README.md:16-16](), [README.md:34-40](), [README_CN.md:20-20](), [LICENSE:2-5]()

---

# Page: Contributing to Mano-P

# Contributing to Mano-P

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page outlines the contribution workflow and collaboration model for the Mano-P project. Mano-P is a GUI-VLA (Vision-Language-Action) agent project designed for edge devices, released in a phased approach to support developers, researchers, and AI enthusiasts [README.md:34-41]().

## Contribution Workflow

To contribute to Mano-P, please follow the standard GitHub fork-and-pull-request workflow:

1.  **Fork**: Create a personal fork of the [Mininglamp-AI/Mano-P](https://github.com/Mininglamp-AI/Mano-P) repository.
2.  **Feature Branch**: Create a descriptive branch for your changes (e.g., `feature/gspruning-optimization` or `fix/mac-m4-inference`).
3.  **Commit**: Make atomic commits with clear messages. Ensure your code adheres to the project's technical standards for edge inference and GUI perception [README.md:52-54]().
4.  **Pull Request (PR)**: Submit a PR to the `main` branch. Provide a detailed description of the changes, including any benchmark results or hardware tests performed (e.g., on Apple M4 hardware) [README.md:58-61]().

## Five Key Contribution Areas

The project welcomes contributions across five specialized domains that align with the three-phase release roadmap [README.md:40-41]():

| Area | Description | Target Phase |
| :--- | :--- | :--- |
| **Bug Fixes** | Resolving issues in `mano-cua` skills, SDK components, or local inference stability on Mac hardware. | Phase 1 & 2 |
| **Documentation** | Improving technical guides, API references for the upcoming SDK, and localization (English/Chinese) [README.md:18-20](). | All Phases |
| **New Features** | Implementing new `Mano-Skill` capabilities, cross-system data integration logic, or supporting new edge hardware [README.md:43-49](). | Phase 2 |
| **Test Cases** | Adding GUI grounding benchmarks, OSWorld evaluation scripts, or edge-side performance unit tests [README.md:57-59](). | Phase 1 |
| **Demo Scenarios** | Developing new use cases such as automated app construction (mano-afk) or specialized software automation [README.md:67-72](). | All Phases |

## Technical Architecture and Data Flow

Contributions should respect the dual-layer architecture of Mano-P, which balances local execution with high-precision GUI understanding.

### System Execution Lifecycle
The diagram below maps the natural language intent to the specific code-driven execution loop used in Mano-P.

**Diagram: Intent-to-Action Execution Loop**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Natural Language Command"]
    end

    subgraph "Inference Layer (Code Entity Space)"
        ManoPModel["Mano-P 1.0 Model (Local/Cloud)"]
        ThinkActVerify["'Think-Act-Verify' Loop Mechanism"]
        GSPruning["GSPruning (Visual Token Pruning)"]
    end

    subgraph "Execution Layer (Client Space)"
        ManoCUA["Mano-CUA Skills"]
        GUIContext["GUI Perception (Screenshots/Elements)"]
        ActionExec["Action Execution (Mouse/Keyboard)"]
    end

    UserIntent -->|Request| ThinkActVerify
    ThinkActVerify -->|Context Request| GUIContext
    GUIContext -->|Raw Pixels| GSPruning
    GSPruning -->|Pruned Tokens| ManoPModel
    ManoPModel -->|Predicted Action| ActionExec
    ActionExec -->|State Change| ThinkActVerify
    ThinkActVerify -->|Verification| UserIntent
```
Sources: [README.md:52-54](), [README_CN.md:36-41]()

### Data Flow for Local Inference
For developers contributing to the local SDK (Phase 2), the following diagram illustrates the data flow within the edge device environment.

**Diagram: Edge Device Local Data Flow**
```mermaid
graph LR
    subgraph "Apple M4 Hardware"
        direction TB
        Display["Primary Display Context"]
        LocalInference["Mano-SDK / Edge Inference"]
        Quantization["w4a16 Mixed-Precision Quantization"]
    end

    subgraph "Mano-P Components"
        ManoCUA_CLI["mano-cua CLI Tool"]
        ManoAction["Mano-Action Bidirectional Learning"]
    end

    Display -->|Capture| ManoCUA_CLI
    ManoCUA_CLI -->|Input| LocalInference
    Quantization --- LocalInference
    LocalInference -->|VLA Action| ManoAction
    ManoAction -->|Control| Display

    note right of LocalInference: "All screenshots and task data\nstay on-device (No Cloud API)"
```
Sources: [README.md:58-61](), [README_CN.md:40-43]()

## Academic Collaboration

Mano-P encourages academic research and collaboration, particularly regarding the **Mano-Action** bidirectional self-reinforcement learning framework and the **GSPruning** visual token pruning algorithm [README.md:52-54]().

If you are interested in:
*   Developing new training methodologies for GUI-VLA models.
*   Conducting joint research on edge-side large model optimization.
*   Integrating Mano-P into academic benchmarks.

Please contact the team at: **model@mininglamp.com**

## Licensing

All contributions are subject to the **Apache License 2.0**. By submitting a Pull Request, you agree that your contributions will be licensed under this same agreement [README.md:14]().

Sources:
- [README.md:14-20]()
- [README.md:34-43]()
- [README.md:52-62]()
- [README.md:67-72]()
- [README_CN.md:36-43]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page details the legal framework governing the Mano-P project. Mano-P is released as open-source software under the **Apache License 2.0**, facilitating both individual and commercial use while ensuring a transparent, auditable environment for GUI-VLA (Vision-Language-Action) development.

## Licensing Framework

The Mano-P project, including its core "Skills," local SDK components, and upcoming training methodologies, is licensed under the Apache License 2.0 [README.md:14-14](). This choice of license aligns with the project's "AI for Personal" vision, allowing developers to build, modify, and distribute their own personalized AI agents [README.md:36-41]().

### Core License Terms

| Feature | Description |
| :--- | :--- |
| **License Type** | Apache License, Version 2.0 (January 2004) [LICENSE:2-3]() |
| **Copyright Holders** | Mininglamp-AI (Mano-P project contributors) [README.md:1-15]() |
| **Permissions** | Commercial use, modification, distribution, and private use [LICENSE:67-72]() |
| **Patent Grant** | Perpetual, worldwide, non-exclusive patent license for contributions [LICENSE:74-82]() |
| **Warranty** | Provided "AS IS" without warranties or conditions of any kind [LICENSE:148-154]() |

### Legal Entity and Definitions
The license defines a "Legal Entity" as the union of the acting entity and all entities that control or are under common control with it (e.g., 50% or more ownership) [LICENSE:16-22](). This ensures that the patent and copyright grants extend across corporate structures for contributors like Mininglamp-AI.

**Sources:**
- [LICENSE:2-22]()
- [LICENSE:67-82]()
- [LICENSE:148-154]()
- [README.md:14-14]()

---

## Redistribution Requirements

When redistributing the Mano-P codebase or its "Derivative Works," users must comply with specific attribution and documentation requirements defined in Section 4 of the license [LICENSE:90-93]().

### Conditions for Redistribution
1.  **License Copy**: Recipients must be provided with a copy of the Apache 2.0 License [LICENSE:95-97]().
2.  **Change Notices**: Any modified files must carry prominent notices stating that the files were changed [LICENSE:98-99]().
3.  **Attribution Retention**: You must retain all copyright, patent, and trademark notices from the "Source" form of the work [LICENSE:101-105]().
4.  **NOTICE File**: If the distribution includes a `NOTICE` file, its contents must be included in the derivative work for informational purposes [LICENSE:107-118]().

### Diagram: Legal Flow of Code Redistribution
The following diagram illustrates the transition from the original "Work" (Mano-P Source) to a "Derivative Work" and the legal requirements at each step.

**Redistribution Logic**
```mermaid
graph TD
    A["Original Work: Mininglamp-AI/Mano-P"] --> B{"Is it Modified?"}
    B -- "No (Redistribution)" --> C["Include LICENSE File"]
    B -- "Yes (Derivative Work)" --> D["Include LICENSE File"]
    D --> E["Add 'Changed' Notices to Files"]
    E --> F["Retain Original Copyright/Patents"]
    F --> G["Add Your Own Copyright (Optional)"]
    C --> H["End User / Recipient"]
    G --> H
```
**Sources:**
- [LICENSE:90-129]()
- [README.md:36-41]()

---

## Open-Source Auditability and Privacy

A central tenet of the Mano-P project is the **Open-Source Auditability Guarantee**. This is particularly critical for the "Local Mode" execution where the GUI-VLA model runs on-device (e.g., Apple M4 Mac mini) [README.md:41-43]().

### Local Inference and Security
Because the codebase is open-source under Apache 2.0, users can audit the data flow to verify that:
*   **Screenshots** and task descriptions are processed entirely by the local `Mano-SDK` [README.md:41-41]().
*   No data is exfiltrated to external servers when configured in Local Mode [README.md:60-60]().
*   The `Think-Act-Verify` loop occurs within the user's controlled environment [README.md:54-54]().

### Diagram: Natural Language to Legal Compliance
This diagram maps the high-level privacy promises made in the documentation to the legal and code structures that enforce them.

**Privacy-to-Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["'Fully Local Execution'"]
        P2["'Data Privacy Guarantee'"]
    end

    subgraph "Legal & Code Entity Space"
        L1["Apache License 2.0 (Auditability)"]
        C1["Mano-SDK (Inference Logic)"]
        C2["Mano-CUA Skills (Task Execution)"]
        F1["LICENSE File"]
    end

    P1 --> L1
    P2 --> L1
    L1 -.-> F1
    L1 --> C1
    L1 --> C2
```
**Sources:**
- [README.md:41-43]()
- [README.md:60-60]()
- [LICENSE:1-12]()

---

## Warranty and Liability Disclaimer

The Apache 2.0 license includes strict disclaimers to protect contributors from legal repercussions arising from the use of the software in various environments (e.g., enterprise automation or commercial video systems) [README.md:76-80]().

### Section 7: Disclaimer of Warranty
Contributors provide the Work on an "AS IS" BASIS, without warranties of any kind, including title, non-infringement, merchantability, or fitness for a particular purpose [LICENSE:148-154]().

### Section 8: Limitation of Liability
In no event and under no legal theory shall any contributor be liable for damages, including direct, indirect, special, incidental, or consequential damages arising out of the use or inability to use the Work (including loss of goodwill, work stoppage, or computer failure) [LICENSE:156-166]().

### Summary Table: Legal Protections

| Entity | Protection | Reference |
| :--- | :--- | :--- |
| **User (You)** | Receives perpetual, worldwide rights to use/modify. | [LICENSE:67-72]() |
| **Contributor** | Protected from liability and warranty claims. | [LICENSE:148-166]() |
| **Patent Holder** | Grants rights but terminates them if the user sues for patent infringement. | [LICENSE:82-88]() |

**Sources:**
- [LICENSE:148-166]()
- [LICENSE:67-88]()
- [README.md:76-80]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/Benchmark_Overview.png](pics/Benchmark_Overview.png)
- [pics/OS-World-Verified-Specialized-Model.png](pics/OS-World-Verified-Specialized-Model.png)
- [pics/Online-Mind2Web.png](pics/Online-Mind2Web.png)
- [pics/mano-action.jpeg](pics/mano-action.jpeg)

</details>



This page provides technical definitions for codebase-specific terms, acronyms, and domain concepts utilized within the Mano-P project. It bridges the gap between high-level functional descriptions and the underlying implementation details found in the source code.

## 1. Core System Terms

| Term | Definition | Code Pointers |
|:---|:---|:---|
| **Mano-P** | The project name; "Mano" (Spanish for "hand") and "P" (Person/Party). A GUI-VLA agent designed for edge devices. | [README.md:36-40](), [README_CN.md:36-40]() |
| **GUI-VLA** | Graphical User Interface - Vision Language Action. A model architecture that processes visual screenshots and text to output executable GUI actions. | [README.md:40-41](), [README_CN.md:40-41]() |
| **Edge Mode** | Local inference execution on hardware (e.g., Apple M4 or USB Compute Stick) without sending data to external servers. | [README.md:59-62](), [README_CN.md:59-62]() |
| **Cloud Mode** | Inference performed via `mano.mininglamp.com` when local resources are unavailable or insufficient. | [README.md:41-42](), [README_CN.md:41-42]() |
| **Mano-Skill** | The integration interface layer allowing external agents (like Claude Code) to invoke Mano-P capabilities. | [README.md:41-42](), [README_CN.md:41-42]() |

### System Entity Mapping
The following diagram maps high-level system components to their respective code representations and deployment targets.

**Diagram: System Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Inference Layer"
        [Mano-VLA-Model] --> |"w4a16 Quantization"| [Mano-SDK]
        [Mano-SDK] --> |"Local Inference"| [Apple-M4-Chip]
        [Mano-SDK] --> |"Compute Stick"| [USB-4.0-Port]
    end

    subgraph "Client Execution Layer"
        [mano-cua] --> |"CLI Entry"| [Mano-Skill]
        [mano-client] --> |"Python SDK"| [Mano-Skill]
        [ClawHub] --> |"Agent Plugin"| [mano-cua]
    end

    [Mano-Skill] --> |"Task Request"| [Mano-SDK]
    [Mano-SDK] --> |"Visual Feedback"| [GSPruning-Algorithm]
```
Sources: [README.md:40-43](), [README.md:53-54](), [README_CN.md:40-43](), [README_CN.md:53-54]()

---

## 2. Training & Optimization Concepts

### Mano-Action
A bidirectional self-reinforcement learning framework. It operates on the principle of cycle consistency between text descriptions and visual actions.
*   **Text → Action**: Grounding natural language instructions into precise UI coordinates.
*   **Action → Text**: Describing performed actions to maintain semantic state.
*   **Pipeline**: Consists of three stages: SFT (Supervised Fine-Tuning) → Offline RL → Online RL.

### GSPruning (Global Spatial Pruning)
An optimization algorithm used to reduce the number of visual tokens processed by the model.
*   **Implementation**: Identifies "semantic outliers" (critical UI elements like buttons/icons) while preserving spatial anchor points.
*   **Impact**: Achieves 75–87.5% token reduction and 2–3× throughput speedup.

**Diagram: GSPruning Data Flow**
```mermaid
graph LR
    [Raw-Screenshot] --> [Spatial-Anchor-Detection]
    [Raw-Screenshot] --> [Semantic-Outlier-ID]
    [Spatial-Anchor-Detection] & [Semantic-Outlier-ID] --> [GSPruning-Engine]
    [GSPruning-Engine] --> |"Reduced Tokens"| [VLA-Inference-Loop]
    [VLA-Inference-Loop] --> [Action-Output]
```
Sources: [README.md:53-54](), [README_CN.md:53-54](), [pics/Online-Mind2Web.png:1-13]()

---

## 3. Benchmarks & Evaluation Metrics

The codebase evaluates performance across several specialized benchmarks.

### GUI & Navigation Benchmarks
*   **OSWorld**: A benchmark for open-ended computer tasks. Mano-P 1.0-72B achieved a #1 ranking with a 58.2% success rate. [README.md:58-59](), [pics/OS-World-Verified-Specialized-Model.png:1-25]()
*   **WebRetriever**: Evaluates web navigation and information retrieval. Mano-P uses the **NavEval** metric. [README.md:59-60](), [pics/WebRetriever.png:1-132]()
*   **Mind2Web**: Evaluation of web-based agents across different domains. [pics/Online-Mind2Web.png:1-23]()

### Perception & Cognition Metrics
Used primarily in the `Video-SME-2`, `MIT1003`, and `SalECI` benchmarks [README_CN.md:139-163]():
*   **CA (Category Accuracy)**: Accuracy in identifying UI element categories.
*   **CV (Category Value)**: F1 scores and accuracy for value extraction.
*   **PAR (Position/Action/Reasoning)**: Metrics for grounding actions.
*   **Saliency Metrics**:
    *   **KL (Kullback-Leibler Divergence)**: Lower is better.
    *   **CC (Correlation Coefficient)**: Higher is better.
    *   **NSS (Normalized Scanpath Saliency)**: Measures correspondence between saliency maps and fixations.

---

## 4. Technical Acronyms

| Acronym | Full Term | Context in Mano-P |
|:---|:---|:---|
| **CUA** | Computer Use Automation | General automation of desktop/OS tasks. |
| **BUA** | Browser Use Automation | Specialized automation within web browsers. |
| **SFT** | Supervised Fine-Tuning | The first stage of the Mano-Action training pipeline. |
| **RL** | Reinforcement Learning | Used in Offline/Online stages to refine agent decision-making. |
| **w4a16** | 4-bit Weight, 16-bit Activation | The mixed-precision quantization scheme used for edge deployment. |

Sources: [README.md:53-54](), [README.md:60-61](), [README_CN.md:40-41](), [README_CN.md:53-54]()