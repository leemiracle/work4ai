# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/index.html](docs/index.html)
- [docs/zh.html](docs/zh.html)

</details>



`drawio-skill` is a professional-grade diagramming extension designed for AI coding agents. It enables agents to transform natural language descriptions into structured, high-quality `.drawio` XML files and export them to various image formats using the native draw.io desktop CLI. Unlike basic LLM diagram generation, this skill enforces strict layout rules, provides specialized presets for technical domains like Machine Learning and System Architecture, and implements a vision-based self-check loop to ensure visual clarity.

### System Concept to Code Mapping

The following diagram illustrates how high-level user intent is processed through the skill's core components and code entities.

**Diagram: NL Space to Code Entity Space (Pipeline)**

```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserPrompt"["User Prompt: 'Draw a microservices architecture'"]
    end

    subgraph "Code Entity Space"
        "SKILL.md"["SKILL.md: Instructions & Logic"]
        "XML_Gen"["mxGraph XML Generation"]
        "CLI_Export"["draw.io Desktop CLI"]
        "SelfCheck"["Vision-based Self-Check Loop"]
        "Styles"["styles/schema.json & presets"]
    end

    "UserPrompt" --> "SKILL.md"
    "SKILL.md" -- "Resolves Preset" --> "Styles"
    "SKILL.md" -- "Generates" --> "XML_Gen"
    "XML_Gen" -- "Invokes" --> "CLI_Export"
    "CLI_Export" -- "Output PNG" --> "SelfCheck"
    "SelfCheck" -- "Auto-fix XML" --> "XML_Gen"
```
**Sources:** [README.md:7-18](), [README.md:95-99](), [README_CN.md:7-18]()

---

### Core Capabilities

The skill provides several advanced features that differentiate it from native agent diagramming:

*   **Production-Grade Layouts:** Implements grid-aligned coordinates (10px snapping), complexity-scaled spacing, and dedicated routing corridors for connectors [README.md:12](), [README.md:43-44]().
*   **Specialized Presets:** Includes 6 built-in types: ERD, UML Class, Sequence, Architecture, ML/Deep Learning, and Flowchart [README.md:9]().
*   **Vision-Based QA:** Automatically reads exported PNGs to detect and fix 6 categories of visual defects, such as overlapping shapes or clipped labels [README.md:40](), [README.md:79]().
*   **Animated Data Flows:** Supports `flowAnimation=1` for SVG and desktop exports to visualize pipelines and data movement [README.md:10]().
*   **Style Learning:** Users can teach the skill a specific visual style by providing an existing `.drawio` file or image [README.md:17]().

For a detailed breakdown of these capabilities, see **[Feature Highlights & Diagram Types](#1.2)**.

---

### Multi-Platform Integration

`drawio-skill` is designed to be "zero-config" and works across all major AI agent platforms that support the Agent Skills format. It primarily relies on the `SKILL.md` file for logic and the `draw.io` desktop application for rendering.

**Diagram: Platform Integration & Entry Points**

```mermaid
graph LR
    subgraph "Agent Platforms"
        "ClaudeCode"["Claude Code"]
        "Opencode"["Opencode / OpenClaw"]
        "Codex"["OpenAI Codex"]
    end

    subgraph "Skill Implementation"
        "SKILL_MD"["SKILL.md (Core Logic)"]
        "OpenAI_YAML"["agents/openai.yaml (Sidecar)"]
        "Metadata"["metadata.openclaw / metadata.hermes"]
    end

    "ClaudeCode" --> "SKILL_MD"
    "Opencode" --> "SKILL_MD"
    "Opencode" --> "Metadata"
    "Codex" --> "OpenAI_YAML"
    "SKILL_MD" -- "Depends on" --> "Drawio_CLI"["draw.io Desktop CLI"]
```
**Sources:** [README.md:22-31](), [README_CN.md:22-31]()

| Platform | Configuration Method | Default Path |
| :--- | :--- | :--- |
| **Claude Code** | Native `SKILL.md` | `~/.claude/skills/` |
| **Opencode** | Native `SKILL.md` | `~/.config/opencode/skills/` |
| **OpenClaw** | `metadata.openclaw` in `SKILL.md` | `~/.openclaw/skills/` |
| **OpenAI Codex** | `agents/openai.yaml` sidecar | `~/.agents/skills/` |

For installation steps on your specific platform, see **[Getting Started & Installation](#1.1)**.

---

### Comparison with Native Agents

| Feature | Native Agent (LLM only) | drawio-skill |
| :--- | :--- | :--- |
| **Self-check** | No | Yes (reads PNG and auto-fixes) [README.md:40]() |
| **Grid Alignment** | No | Yes (10px snap) [README.md:44]() |
| **ML Diagrams** | Basic | Yes (Tensor shapes, layer colors) [README.md:47]() |
| **Iterative Loop** | Manual re-prompt | Automated 5-round loop [README.md:41]() |
| **Browser Fallback** | No | Yes (diagrams.net URL generation) [README.md:52]() |

**Sources:** [README.md:37-53](), [README_CN.md:37-53]()

---

### Next Steps

*   **[Getting Started & Installation](#1.1)**: Install the skill and the required draw.io CLI.
*   **[Feature Highlights & Diagram Types](#1.2)**: Learn about the specific diagram types and layout conventions supported by the skill.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [agents/openai.yaml](agents/openai.yaml)
- [docs/index.html](docs/index.html)

</details>



This page provides a comprehensive guide to installing the `drawio-skill` across various AI agent platforms and setting up the necessary local environment. The skill transforms natural language into professional diagrams by orchestrating the `draw.io` desktop CLI for high-fidelity exports and visual self-correction.

## Prerequisites: draw.io Desktop CLI

The core engine of `drawio-skill` is the native `draw.io` (diagrams.net) desktop application. It is used to render XML into image formats (PNG, SVG, PDF, JPG) and perform layout verification.

### macOS Installation
The recommended method is via Homebrew, which automatically adds the `drawio` binary to your PATH.
```bash
# Install via Homebrew
brew install --cask drawio

# Verify installation
drawio --version
```
[README.md:105-113]()

### Windows Installation
1. Download the installer from the [official releases](https://github.com/jgraph/drawio-desktop/releases).
2. Install the application.
3. If the executable is not in your PATH, you must provide the full path to the agent (usually `C:\Program Files\draw.io\draw.io.exe`).
```powershell
# Verify installation
"C:\Program Files\draw.io\draw.io.exe" --version
```
[README.md:115-122]()

### Linux Installation
For Linux environments, especially servers or CI/CD pipelines, `xvfb` is required for headless rendering.
```bash
# Install dependencies (Debian/Ubuntu)
sudo apt install xvfb

# Verify installation with headless wrapper
xvfb-run -a drawio --version
```
[README.md:124-132]()

---

## Installation Across Agent Platforms

The `drawio-skill` follows the [Agent Skills](https://agentskills.io) specification, allowing it to be dropped into various agent environments with minimal configuration.

### Platform Support Matrix

| Platform | Configuration File | Installation Root |
| :--- | :--- | :--- |
| **Claude Code** | `SKILL.md` | `~/.claude/skills/` |
| **Opencode** | `SKILL.md` | `~/.config/opencode/skills/` |
| **OpenClaw** | `SKILL.md` | `~/.openclaw/skills/` |
| **Hermes Agent** | `SKILL.md` | `~/.hermes/skills/design/` |
| **OpenAI Codex** | `agents/openai.yaml` | `~/.agents/skills/` |

[README.md:20-31](), [README_CN.md:220-228]()

### Step-by-Step Setup

#### 1. Claude Code & Opencode
Claude Code looks for skills in a specific hidden directory. Opencode is compatible with Claude Code paths but has its own native location as well.
```bash
# Global installation
git clone https://github.com/Agents365-ai/drawio-skill.git ~/.claude/skills/drawio-skill
```
[README_CN.md:142-162]()

#### 2. OpenClaw / ClawHub
OpenClaw users can use the `clawhub` CLI for automated installation, which handles the `metadata.openclaw` namespace and dependency gating.
```bash
clawhub install drawio-pro-skill
```
[README_CN.md:164-175]()

#### 3. OpenAI Codex
Codex utilizes the `agents/openai.yaml` sidecar file to define the interface and capabilities.
```bash
git clone https://github.com/Agents365-ai/drawio-skill.git ~/.agents/skills/drawio-skill
```
[README_CN.md:192-200](), [agents/openai.yaml:1-20]()

---

## System Architecture & Data Flow

The following diagrams illustrate how the "Natural Language Space" (user intent) is translated into "Code Entity Space" (files and CLI tools) during the installation and initialization phase.

### Diagram 1: Installation & Dependency Resolution
This diagram shows how the agent identifies the skill and verifies the environment.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User: 'Draw a system architecture'"]
    end

    subgraph "Code_Entity_Space"
        Agent["AI Agent (Claude/Opencode/Claw)"]
        SkillMD["SKILL.md (Entry Point)"]
        OpenAIYaml["agents/openai.yaml (Codex Metadata)"]
        DrawioCLI["draw.io Desktop CLI (External Binary)"]
        
        Agent -- "Scans directories" --> SkillMD
        Agent -- "Reads metadata" --> OpenAIYaml
        SkillMD -- "anyBins check" --> DrawioCLI
    end

    User --> Agent
    Agent -- "Triggers" --> SkillMD
```
Sources: [README.md:20-31](), [agents/openai.yaml:1-5](), [README_CN.md:140-200]()

### Diagram 2: Execution Pipeline Initialization
Once installed, the skill follows a specific initialization sequence to ensure the environment is ready for generation.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Trigger["Implicit/Explicit Trigger"]
    end

    subgraph "Code_Entity_Space"
        Step0["Step 0: git pull (Auto-update)"]
        Step1["Step 1: check_dependencies"]
        Step2["Step 2: resolve_preset"]
        Export["drawio --export"]

        Trigger --> Step0
        Step0 --> Step1
        Step1 --> Step2
        Step2 --> Export
    end
```
Sources: [README.md:95-99](), [README_CN.md:229-231]()

---

## Verification and Auto-Update

### Verification
To verify the setup, ask your agent:
> "Draw a simple flowchart of a login process and export it as PNG."

The skill is successful if:
1. It creates a `.drawio` file.
2. It invokes the `drawio` CLI.
3. It provides a preview image or a browser fallback link if the CLI fails. [README.md:13-15]()

### Auto-Update Mechanism
The skill includes a "Step 0" auto-update mechanism. Every 24 hours, upon the first invocation, it performs a `git pull` in its installation directory to ensure the latest layout rules and presets are active. [README_CN.md:229-231]()

**Sources:**
- [README.md:105-132]() (Platform Installation)
- [README.md:20-31]() (Platform Support)
- [README_CN.md:140-200]() (Detailed Installation Paths)
- [agents/openai.yaml:1-20]() (Codex Integration)
- [README_CN.md:229-231]() (Update Logic)

---

# Page: Feature Highlights & Diagram Types

# Feature Highlights & Diagram Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/demo-erd.drawio](assets/demo-erd.drawio)
- [assets/demo-ml.drawio](assets/demo-ml.drawio)
- [assets/demo-sequence.drawio](assets/demo-sequence.drawio)
- [assets/demo-uml-class.drawio](assets/demo-uml-class.drawio)
- [docs/zh.html](docs/zh.html)

</details>



This page provides a technical overview of the built-in diagram presets and functional highlights of `drawio-skill`. It describes how the system categorizes architectural and data structures into specific visual dialects, and how it ensures high-quality output through automated feedback loops and fallback mechanisms.

## Built-in Diagram Presets

The skill includes six specialized presets. Each preset defines a unique set of `mxGraph` XML shapes, styling rules, and layout logic to match industry standards.

| Preset | Primary Use Case | Key Visual Elements |
|:---|:---|:---|
| **Architecture** | Microservices, Cloud (AWS/GCP), Topology | Tier-based swimlanes, hub-center strategy, semantic color coding [README.md:88-88](). |
| **ML/Deep Learning** | Neural Networks, Model Pipelines | Tensor shape annotations `(B, C, H, W)`, layer-specific colors [README.md:11-11](). |
| **ERD** | Database Schema, Data Modeling | Table containers, PK/FK notation, crow's foot or dashed connectors [README.md:92-92](). |
| **UML Class** | Software Design, OOP Structures | Class boxes with attribute/method compartments, inheritance arrows [README.md:91-91](). |
| **Sequence** | Interaction Flows, Protocols | Lifelines, activation boxes, synchronous/asynchronous message arrows [README.md:91-91](). |
| **Flowchart** | Business Logic, Decision Trees | Diamonds (decisions), parallelograms (I/O), rectangles (process) [README.md:90-90](). |

### Machine Learning (ML) Specialization
The ML preset is specifically designed for academic and technical documentation. It implements a color-coded system for layer types (e.g., CNN, LSTM, Transformer) and mandates tensor shape documentation [README.md:81-81]().

**Diagram: ML Preset Data Flow**
```mermaid
graph TD
    "Input_NL"["Natural Language Description"] -- "Preset Resolution" --> "ML_Preset_Logic"
    subgraph "Code Entity: ML Generator"
        "ML_Preset_Logic"["ML Preset Rules"] -- "Apply" --> "Tensor_Annotator"["Tensor Shape Annotation (B,C,H,W)"]
        "ML_Preset_Logic" -- "Apply" --> "Layer_Styler"["Layer-type Color Coding"]
    end
    "Tensor_Annotator" --> "MX_XML"["mxGraph XML Output"]
    "Layer_Styler" --> "MX_XML"
```
Sources: [README.md:11-11](), [README.md:89-89]()

## Visual Quality & Layout Rules

The skill enforces strict layout constraints to ensure professional-grade output without manual intervention.

*   **Grid Snapping:** All coordinates are snapped to 10px multiples to ensure clean alignment [README.md:12-12]().
*   **Animated Connectors:** Data-flow and pipeline diagrams utilize `flowAnimation=1` for SVG and desktop exports, providing visual cues for data direction [README.md:10-10]().
*   **Complexity-Scaled Spacing:** The system adjusts the distance between nodes based on the total component count to prevent overcrowding [README.md:43-43]().
*   **Routing Corridors:** Edge routing logic uses waypoint corridors to avoid overlapping with unrelated shapes [README.md:49-49]().

## Self-Check Loop & Review Iteration

A core differentiator of `drawio-skill` is its vision-based Quality Assurance (QA) cycle. The skill does not just generate XML; it validates the rendered result.

1.  **Export:** The `drawio` CLI renders the XML to a PNG [README.md:8-8]().
2.  **Vision Check:** The agent reads the PNG to detect 6 specific visual defects:
    *   Overlapping shapes.
    *   Clipped labels.
    *   Missing connections.
    *   Off-canvas shapes.
    *   Edge-shape overlap.
    *   Stacked edges [README.md:40-40]().
3.  **Auto-Fix:** The skill performs up to 2 rounds of automated XML adjustments to resolve these issues before the user sees the first draft [README.md:79-79]().
4.  **User Loop:** Users can provide feedback for up to 5 rounds of targeted refinements [README.md:41-41]().

**Diagram: Iterative Review Pipeline**
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant S as drawio-skill (SKILL.md)
    participant C as draw.io Desktop CLI
    
    A->>S: "Generate Architecture Diagram"
    S->>S: Generate Initial XML
    S->>C: Export to PNG
    C-->>S: PNG File
    S->>S: Self-Check (Vision-based)
    Note over S: Detects Overlaps/Clipping
    S->>S: Auto-Fix XML (Round 1-2)
    S->>A: Deliver Final PNG + .drawio
    A->>S: User Feedback: "Move DB to left"
    S->>S: Targeted XML Edit (Round 1-5)
    S->>A: Deliver Updated Diagram
```
Sources: [README.md:7-15](), [README.md:40-41](), [README.md:79-79]()

## Style Presets (v1.3+)

Users can train the skill on their specific visual brand. By providing an existing `.drawio` file or an image, the skill extracts the palette, font choices, and edge styles [README.md:17-17]().

*   **Learning:** The skill analyzes frequency of `style=` attributes and quantifies colors into a 7-color semantic system [README.md:48-48]().
*   **Persistence:** Styles are saved by name in `~/.drawio-skill/styles/` and can be invoked in future prompts [README.md:17-17]().

## Fallback & Integration

To ensure the skill remains functional across different environments, it includes a browser-based fallback mechanism.

*   **Browser Fallback:** If the `draw.io` desktop CLI is unavailable (e.g., in a restricted CI/CD environment), the skill generates a `diagrams.net` URL using Raw Deflate + Base64 encoding of the XML [README.md:13-13](), [README.md:84-84]().
*   **Auto-Launch:** Upon successful local export, the skill can automatically open the `.drawio` file in the desktop application for final manual polish [README.md:15-15]().
*   **Custom Output:** Version 1.4 introduced the ability to specify any output directory (e.g., `./artifacts/`), with the skill handling `mkdir -p` automatically [README.md:18-18]().

Sources: [README.md:5-18](), [README_CN.md:5-18](), [assets/demo-ml.drawio:1-90](), [assets/demo-erd.drawio:1-85]()

---

# Page: Core Workflow

# Core Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The `drawio-skill` follows a structured, end-to-end pipeline to transform natural language descriptions into professional diagrams. This process is designed to be self-correcting and iterative, ensuring high-quality visual output without requiring manual XML editing from the user.

The pipeline is defined primarily in the `Workflow` section of `SKILL.md` [SKILL.md:56-91]().

### High-Level Execution Pipeline

The workflow moves through seven distinct phases, transitioning from the "Natural Language Space" (user intent) to the "Code Entity Space" (XML and CLI operations), and finally to "Visual Space" (vision-based validation).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Trigger Detection"] --> Clarify["Clarification (Optional)"]
        Clarify --> Preset["Preset Resolution"]
    end

    subgraph "Code Entity Space"
        Preset --> XML["XML Generation (mxGraph)"]
        XML --> Export["CLI Export (draw.io)"]
    end

    subgraph "Visual Space"
        Export --> SelfCheck["Vision Self-Check"]
        SelfCheck -- "Defects Found" --> XML
        SelfCheck -- "Clean" --> UserReview["User Review Loop"]
        UserReview -- "Feedback" --> XML
        UserReview -- "Approved" --> Final["Final Delivery"]
    end

    style Start stroke-dasharray: 5 5
    style Final stroke-width:4px
```
**Sources:** [SKILL.md:56-91](), [README.md:95-99]()

---

### 1. Trigger & Style Resolution
The skill activates based on explicit keywords (e.g., "flowchart", "UML") or proactive triggers when the agent detects a system with 3+ components [SKILL.md:21-31](). Before generation begins, the skill performs an auto-update check [SKILL.md:66-72]() and resolves the active style preset.

*   **Preset Selection:** The skill scans for specific phrases like "in the style of <name>" or defaults to `~/.drawio-skill/styles/default.json` [SKILL.md:74-82]().
*   **Platform Check:** Verifies `draw.io --version` to ensure the environment is ready [SKILL.md:84-84]().

For details, see [Trigger Detection & Preset Resolution](#2.1).

**Sources:** [SKILL.md:21-31](), [SKILL.md:66-82]()

---

### 2. XML Generation & Layout
The skill generates a `.drawio` file using the `mxGraph` XML schema. This phase maps the logical components identified in the user's request to specific XML entities.

| Entity Type | Code Representation | Layout Rule |
| :--- | :--- | :--- |
| **Root** | `mxCell id="0"`, `id="1"` | Mandatory base for all files [SKILL.md:144-145]() |
| **Vertex** | `mxCell vertex="1"` | Snaps to 10px grid multiples [SKILL.md:149-149]() |
| **Edge** | `mxCell edge="1"` | Must contain `mxGeometry` child [SKILL.md:154-155]() |
| **Container** | `swimlane` or `group` | Used for tiers and logical grouping [SKILL.md:162-163]() |

For details, see [XML Generation & Layout Rules](#2.2).

**Sources:** [SKILL.md:141-175](), [README.md:12-12]()

---

### 3. Export & Post-Processing
The skill utilizes the `draw.io` desktop CLI to convert XML into viewable formats. This phase includes a critical technical fix for a known bug in the draw.io CLI regarding PNG metadata.

```mermaid
sequenceDiagram
    participant S as SKILL.md Logic
    participant CLI as draw.io Desktop CLI
    participant P as Python Repair Script
    
    S->>CLI: Run export (draft) without -e
    CLI-->>S: Clean PNG for Vision API
    Note over S, CLI: After User Approval
    S->>CLI: Run export (final) with -e
    CLI-->>S: Truncated PNG (Missing IEND)
    S->>P: Execute IEND Repair Snippet
    P-->>S: Valid Embedded PNG
```
**Sources:** [SKILL.md:87-90](), [SKILL.md:120-139]()

*   **Draft Export:** Exported without the `--embed-diagram` (`-e`) flag to avoid Vision API errors [SKILL.md:87-87]().
*   **Final Export:** Exported with `-e` and post-processed with a Python snippet to fix the truncated IEND chunk [SKILL.md:120-139]().

For details, see [Export Pipeline & Post-Processing](#2.3).

---

### 4. Self-Check & Iteration
Before the user ever sees the diagram, the skill performs a vision-based "Self-Check" using the agent's internal vision capabilities [SKILL.md:92-94]().

*   **Vision Check:** Scans for 6 defect categories including overlapping shapes, clipped labels, and missing connections [SKILL.md:97-104]().
*   **Auto-Fix:** If issues are found, the skill performs up to 2 rounds of autonomous XML adjustments [SKILL.md:106-106]().
*   **Review Loop:** Once self-corrected, the user enters a 5-round review loop for manual refinements [SKILL.md:112-114]().

For details, see [Self-Check Loop & Review Iteration](#2.4).

**Sources:** [SKILL.md:92-118](), [README.md:79-79]()

---

# Page: Trigger Detection & Preset Resolution

# Trigger Detection & Preset Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [styles/built-in/corporate.json](styles/built-in/corporate.json)
- [styles/built-in/default.json](styles/built-in/default.json)
- [styles/built-in/handdrawn.json](styles/built-in/handdrawn.json)

</details>



This section details the initialization phase of the `drawio-skill` workflow. It covers how the agent identifies a need for visualization, ensures the skill is up-to-date, and resolves the visual styling rules (presets) before generating any XML content.

## Auto-Update Mechanism (Step 0)

To ensure the skill remains current with the latest layout rules and bug fixes, the system implements a silent auto-update check during the first use within any given conversation [SKILL.md:66-70]().

1.  **Timestamp Verification**: The agent checks for the existence and age of `<this-skill-dir>/.last_update` [SKILL.md:66-66]().
2.  **Conditional Pull**: If the file is missing or older than 24 hours, the agent executes `git -C <this-skill-dir> pull --ff-only` [SKILL.md:69-69]().
3.  **Resilience**: If the update fails (e.g., due to network issues or local conflicts), the error is ignored to prevent disrupting the user experience [SKILL.md:72-72]().

**Sources:** [SKILL.md:66-73]()

## Trigger Detection

The skill utilizes a dual-triggering strategy to provide visual support both when requested and when the complexity of the explanation warrants it.

### Explicit Triggers
The skill activates when the user message contains specific keywords related to diagrams and modeling [SKILL.md:23-23]():
*   **General**: "diagram", "visualize", "draw"
*   **Flow/Process**: "flowchart", "process flow"
*   **Structural**: "architecture diagram", "ER diagram", "UML", "class diagram"
*   **Technical**: "sequence diagram", "neural network", "model architecture"

### Proactive Triggers
The agent is instructed to suggest or generate diagrams autonomously in the following scenarios [SKILL.md:25-29]():
*   **System Complexity**: Explaining systems with 3 or more interacting components.
*   **Procedural Complexity**: Describing multi-step processes or decision trees.
*   **Comparison**: Comparing different architectures or technical approaches side-by-side.

**Sources:** [SKILL.md:21-31]()

## Preset Resolution (Step 0.5)

Before XML generation begins, the agent must resolve the "Active Preset." This preset dictates the colors, shapes, fonts, and edge styles used in the final diagram.

### Resolution Logic Flow

The agent follows a strict hierarchy to determine the active style [SKILL.md:74-80]():

1.  **User-Explicit Match**: Scans the user's message for phrases like "use my `<name>` style" or "in `<name>` mode" [SKILL.md:76-76]().
    *   *Note*: A phrase like "with redis" is ignored as it refers to a component, not a style [SKILL.md:76-76]().
2.  **User-Defined Default**: Checks the `~/.drawio-skill/styles/` directory for any JSON file where `"default": true` [SKILL.md:77-77]().
3.  **Built-in Fallback**: If no explicit or user-default style is found, the agent falls through to internal layout conventions [SKILL.md:78-78]().

### Preset Loading & Validation
When a name is resolved, the agent attempts to load the JSON file from the following locations in order [SKILL.md:80-80]():
1.  `~/.drawio-skill/styles/<name>.json`
2.  `<this-skill-dir>/styles/built-in/<name>.json`

If a named preset is requested but cannot be found in either location, the agent stops and lists available presets instead of falling back to defaults [SKILL.md:80-80]().

### Trigger and Preset Data Flow
The following diagram illustrates the transition from Natural Language triggers to the resolution of code-defined style entities.

**Preset Resolution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Message"]
        TriggerMatch{"Trigger Detected?"}
    end

    subgraph "Code Entity Space (SKILL.md)"
        AutoUpdate["Step 0: git pull"]
        ScanStyle["Step 0.5: Resolve Active Preset"]
        UserDir["~/.drawio-skill/styles/"]
        BuiltInDir["styles/built-in/"]
    end

    UserRequest --> TriggerMatch
    TriggerMatch -- "Explicit/Proactive" --> AutoUpdate
    AutoUpdate --> ScanStyle
    
    ScanStyle -- "Look for name" --> UserDir
    ScanStyle -- "Fallback search" --> BuiltInDir
    
    UserDir -- "Match found" --> LoadJSON["Load Preset JSON"]
    BuiltInDir -- "Match found" --> LoadJSON
    
    LoadJSON --> Generation["Step 2: Plan & Generate"]
```
**Sources:** [SKILL.md:21-29](), [SKILL.md:66-82]()

## Built-in Presets

The skill ships with three primary built-in presets that define the visual language of the diagrams.

| Preset Name | Target Use Case | Key Characteristics |
| :--- | :--- | :--- |
| `default` | Standard technical charts | Rounded shapes, orthogonal edges, blue/green palette [styles/built-in/default.json]() |
| `corporate` | Professional documentation | Sharp corners (`rounded=0`), Arial font, conservative colors [styles/built-in/corporate.json]() |
| `handdrawn` | Whiteboard-style brainstorming | Sketch mode enabled, curved edges, warm palette [styles/built-in/handdrawn.json]() |

### Implementation of Visual Rules
Each preset JSON maps semantic "roles" (like `service`, `database`, `gateway`) to specific palette slots and shape definitions.

**Style Entity Mapping**
```mermaid
graph LR
    subgraph "Preset JSON (e.g., corporate.json)"
        Role["roles: { 'database': 'success' }"]
        Palette["palette: { 'success': { 'fillColor': '#e8f5e9' } }"]
        Shape["shapes: { 'database': 'shape=cylinder3' }"]
        Extras["extras: { 'sketch': false }"]
    end

    subgraph "XML Generation (mxGraph)"
        Cell["mxCell"]
        StyleString["style='shape=cylinder3;fillColor=#e8f5e9;...'"]
    end

    Role --> Palette
    Palette --> StyleString
    Shape --> StyleString
    Extras --> StyleString
    StyleString --> Cell
```
**Sources:** [styles/built-in/default.json:8-33](), [styles/built-in/corporate.json:8-33](), [styles/built-in/handdrawn.json:8-48]()

---

# Page: XML Generation & Layout Rules

# XML Generation & Layout Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [assets/demo-layered.drawio](assets/demo-layered.drawio)
- [assets/demo-ring.drawio](assets/demo-ring.drawio)
- [assets/demo-star.drawio](assets/demo-star.drawio)
- [assets/microservices-example.drawio](assets/microservices-example.drawio)
- [docs/issue-8/microservices.drawio](docs/issue-8/microservices.drawio)
- [docs/issue-8/microservices.drawio.png](docs/issue-8/microservices.drawio.png)

</details>



This page provides a detailed technical reference for the `mxGraph` XML schema used by `drawio-skill`. It covers the file skeleton, coordinate system, and the specific rules governing vertex and edge generation to ensure compatibility with the draw.io desktop CLI and web editor.

## XML File Skeleton & Root Cells

Every `.drawio` file generated by the skill follows a standard `mxGraph` XML structure. The file must contain a root `<mxfile>` element, a `<diagram>` container, and a `<mxGraphModel>` which holds the actual graph data [docs/issue-8/microservices.drawio:1-5]().

### Required Root Cells
Within the `<root>` element, two mandatory cells must exist to initialize the graph hierarchy:
1.  **Cell ID 0**: The absolute root of the model. It has no attributes other than its ID [docs/issue-8/microservices.drawio:6]().
2.  **Cell ID 1**: The default parent layer for all subsequent vertices and edges. Its `parent` attribute must be "0" [docs/issue-8/microservices.drawio:7]().

### Diagram Architecture
The following diagram illustrates the structural relationship between the XML entities and the code-level concepts used during generation.

**XML Structure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Draw a diagram'"] -- "Trigger" --> B["Generator Logic"]
    end

    subgraph "Code Entity Space (XML Schema)"
        B --> C["mxfile (Root Container)"]
        C --> D["diagram (Page Name)"]
        D --> E["mxGraphModel (Layout Config)"]
        E --> F["root (Cell Container)"]
        F --> G["mxCell id='0' (System Root)"]
        F --> H["mxCell id='1' (Layer 0)"]
        H --> I["mxCell vertex='1' (Shapes)"]
        H --> J["mxCell edge='1' (Connectors)"]
    end
    
    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```
Sources: [docs/issue-8/microservices.drawio:1-8](), [SKILL.md:82-86]()

## Vertex Shape Types

Vertices represent entities (nodes) in the diagram. Each vertex is defined by an `<mxCell>` with the attribute `vertex="1"` [docs/issue-8/microservices.drawio:8]().

### Common Shape Definitions
| Entity Type | Shape Style | Attributes |
| :--- | :--- | :--- |
| **Standard Component** | `rounded=1;whiteSpace=wrap;html=1;` | Default for services and apps [assets/microservices-example.drawio:13-14](). |
| **Data Store** | `shape=cylinder3;boundedLbl=1;` | Used for databases and persistent storage [docs/issue-8/microservices.drawio:20-21](). |
| **Container / Group** | `swimlane;startSize=30;` | Used to group related components into tiers [assets/microservices-example.drawio:10-11](). |

### Coordinate System & Grid
*   **Grid Snapping**: The skill uses a default `gridSize="10"`. All `x`, `y`, `width`, and `height` values in `<mxGeometry>` should ideally be multiples of 10 to ensure alignment [docs/issue-8/microservices.drawio:4]().
*   **Origin**: The (0,0) coordinate is the top-left corner of the canvas.
*   **Geometry**: Every vertex must have an `<mxGeometry>` child element defining its position and dimensions [docs/issue-8/microservices.drawio:9]().

Sources: [docs/issue-8/microservices.drawio:4-21](), [assets/microservices-example.drawio:10-14]()

## Edge & Connector Rules

Edges connect vertices and are defined by `<mxCell>` with `edge="1"`.

### Mandatory Geometry Child
Unlike vertices, edge `<mxGeometry>` elements must include the `relative="1"` attribute [docs/issue-8/microservices.drawio:30](). This ensures the edge anchors correctly to its `source` and `target` cells.

### Routing & Corridors
The skill primarily utilizes `edgeStyle=orthogonalEdgeStyle` to create clean, right-angled connections [docs/issue-8/microservices.drawio:29]().
*   **Exit/Entry Points**: Precision routing is achieved using `exitX`, `exitY`, `entryX`, and `entryY` attributes (values from 0 to 1). For example, `exitX=1;exitY=0.5` anchors the edge to the middle of the right side of the source shape [docs/issue-8/microservices.drawio:32]().
*   **Routing Corridors**: When edges must bypass other shapes, `<Array as="points">` is used within `<mxGeometry>` to define manual waypoints, creating "corridors" that prevent overlapping [assets/demo-layered.drawio:102-105]().

**Edge Generation Logic**
```mermaid
graph LR
    subgraph "Input Requirements"
        S["Source Cell ID"]
        T["Target Cell ID"]
        L["Label (Optional)"]
    end

    subgraph "Generation Logic (SKILL.md Workflow)"
        P["Calculate exitX/Y & entryX/Y"]
        W["Determine if Waypoints Needed"]
    end

    subgraph "XML Output"
        E["mxCell edge='1'"]
        G["mxGeometry relative='1'"]
        A["Array as='points'"]
    end

    S --> P
    T --> P
    P --> E
    W --> A
    A --> G
    G --> E
```
Sources: [docs/issue-8/microservices.drawio:29-37](), [assets/demo-layered.drawio:100-107]()

## Containers, Swimlanes & Groups

For complex diagrams, the skill uses `swimlane` shapes to create logical boundaries (e.g., "Client Tier", "Data Tier") [assets/microservices-example.drawio:9-11]().

1.  **Parenting**: Cells inside a container must set their `parent` attribute to the ID of the container cell, rather than the default "1" [assets/microservices-example.drawio:13]().
2.  **Relative Positioning**: Coordinates (`x`, `y`) for child cells are relative to the top-left corner of the parent container, not the global canvas [assets/microservices-example.drawio:14]().

Sources: [assets/microservices-example.drawio:9-21]()

## Layout Strategy & Spacing

The skill implements complexity-scaled spacing to maintain readability as the number of components increases.

*   **Layered (TB/LR)**: Standard Top-to-Bottom or Left-to-Right flows. Tiers are typically separated by 150-200 pixels [assets/demo-layered.drawio:9-33]().
*   **Hub-and-Spoke**: A central "Hub" (e.g., Kafka) with "Satellite" services arranged around it. Satellite positions are calculated to minimize edge crossings [assets/demo-star.drawio:9-42]().
*   **Sequence/Ring**: Circular or linear process flows where each node connects to the next in a specific order [assets/demo-ring.drawio:9-29]().

Sources: [assets/demo-layered.drawio:1-46](), [assets/demo-star.drawio:1-42](), [assets/demo-ring.drawio:1-30]()

---

# Page: Export Pipeline & Post-Processing

# Export Pipeline & Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The export pipeline is the final stage of the diagram generation workflow where the raw `mxGraph` XML is transformed into visual assets. This process involves multi-format rendering via the draw.io Desktop CLI, specialized post-export binary repair for PNGs, and a fallback mechanism for environments where a local headless display is unavailable.

## Export Workflow Overview

The pipeline distinguishes between **Draft Previews** and **Final Exports**. This distinction is critical for compatibility with vision-enabled LLMs (like Claude 3.5 Sonnet), which are used in the self-check loop to validate diagram quality.

| Stage | CLI Flag | Purpose | File Extension |
| :--- | :--- | :--- | :--- |
| **Draft Preview** | (none) | Generates a clean image for LLM vision analysis. Avoids `-e` to prevent vision API 400 errors. | `.png` |
| **Final Export** | `-e` / `--embed-diagram` | Produces a production-ready file containing the full XML model for future editing. | `.drawio.png` / `.drawio.svg` |

### Pipeline Data Flow
The following diagram illustrates the transition from the XML generation space to the physical file system and external vision APIs.

"Export Pipeline Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request"]
        Agent["AI Agent (SKILL.md)"]
    end

    subgraph "Code Entity Space"
        XML["mxGraph XML"]
        CLI["draw.io CLI"]
        Repair["IEND Repair Snippet"]
        Vision["LLM Vision API"]
    end

    User --> Agent
    Agent -- "Generates" --> XML
    XML -- "Draft (No -e)" --> CLI
    CLI -- "Clean PNG" --> Vision
    Vision -- "Feedback/Fixes" --> XML
    
    XML -- "Final (With -e)" --> CLI
    CLI -- "Truncated PNG" --> Repair
    Repair -- "Valid .drawio.png" --> User
```
Sources: [SKILL.md:85-91](), [SKILL.md:94-101]()

## CLI Invocation & Environment

The skill invokes the draw.io desktop application in command-line mode. The invocation varies by platform and environment (Headless vs. GUI).

### Platform Command Resolution
The skill identifies the binary location based on the host OS:
- **macOS**: `draw.io` (via Homebrew) or `/Applications/draw.io.app/Contents/MacOS/draw.io` [SKILL.md:37-42]()
- **Windows**: `"C:\Program Files\draw.io\draw.io.exe"` [SKILL.md:44-45]()
- **Linux**: `draw.io` [SKILL.md:47-48]()

### Headless Linux Export (xvfb-run)
On Linux servers without a physical monitor (e.g., CI/CD runners or remote dev boxes), the draw.io CLI requires a virtual frame buffer to initialize its Chromium-based rendering engine. The skill utilizes `xvfb-run` to wrap the export command:

```bash
xvfb-run -a draw.io -x -f png -o output.png input.drawio
```
Sources: [SKILL.md:129-132]()

## PNG Post-Processing: IEND Chunk Repair

A known issue in the draw.io CLI (Issue #8) causes the `--embed-diagram` (`-e`) flag to truncate the last 8 bytes of the PNG file (the `IEND` chunk's type and CRC). This results in a corrupt file that strict decoders and vision APIs reject.

The skill executes a Python-based repair snippet immediately after any export using the `-e` flag.

### Repair Logic
The repair appends the missing 8-byte sequence `\xaeB` (part of the IEND chunk identifier and CRC) to the end of the file if it is missing.

"PNG Repair Logic (IEND Chunk)"
```mermaid
flowchart LR
    A["Exported .drawio.png"] --> B{"Ends with \xaeB?"}
    B -- "No" --> C["Append \xaeB to file"]
    B -- "Yes" --> D["File Valid"]
    C --> D
```

**Implementation Snippet:**
```python
python3 -c "import sys; f=open(sys.argv[1], 'rb+'); d=f.read(); 
if not d.endswith(b'\xaeB'): f.write(b'\xaeB'); f.close()" <path-to-png>
```
Sources: [SKILL.md:113-121](), [SKILL.md:90-91]()

## Supported Output Formats

The pipeline supports four primary formats, each handled with specific CLI flags:

1.  **PNG**: Default format. Supports `--embed-diagram`. Requires IEND repair.
2.  **SVG**: Vector format. Supports `--embed-diagram`. Supports `flowAnimation=1` for animated connectors. [README.md:10-11]()
3.  **PDF**: Document format. Supports `--embed-diagram`. [SKILL.md:17-19]()
4.  **JPG**: Raster format. Does **not** support embedding XML. [SKILL.md:17-19]()

## Browser Fallback (Raw Deflate + Base64)

If the draw.io CLI is unavailable or fails, the skill generates a "Browser Fallback URL". This allows users to view and edit the diagram in the web-based `diagrams.net` interface.

### URL Generation Pipeline
The XML model is transformed into a URL parameter using the following sequence:
1.  **XML**: The raw `mxGraph` XML string.
2.  **Raw Deflate**: The XML is compressed using the Deflate algorithm (no zlib headers).
3.  **Base64**: The compressed binary is encoded to a URL-safe Base64 string.
4.  **URL Construction**: The string is appended to `https://viewer.diagrams.net/?#R...`

"Browser Fallback Generation"
```mermaid
graph LR
    subgraph "Transformation"
        XML["mxGraph XML"]
        Deflate["Raw Deflate"]
        B64["Base64 Encode"]
    end
    
    URL["diagrams.net URL"]

    XML --> Deflate
    Deflate --> B64
    B64 --> URL
```
Sources: [README.md:13-13](), [README.md:52-52](), [README.md:84-84]()

---

# Page: Self-Check Loop & Review Iteration

# Self-Check Loop & Review Iteration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [docs/zh.html](docs/zh.html)

</details>



This page describes the vision-based quality assurance cycle and the iterative refinement process used by `drawio-skill`. The system employs a two-stage feedback mechanism: an automated **Self-Check** using vision-enabled models to catch common layout defects, followed by a **Review Loop** for user-driven refinements.

## Vision-Based Self-Check

After the initial XML generation and export to a draft PNG, the skill invokes the agent's vision capabilities to perform a quality audit [SKILL.md:87-95](). This step is critical for identifying visual regressions that are difficult to detect via XML analysis alone.

### Defect Categories
The self-check process specifically looks for six categories of visual defects [SKILL.md:98-103]():

| Category | Description | Auto-Fix Action |
| :--- | :--- | :--- |
| **Overlapping Shapes** | Two or more vertex shapes occupy the same coordinates. | Increase `dx`/`dy` spacing in the affected region. |
| **Clipped Labels** | Text exceeds the bounds of its parent shape. | Expand shape `width`/`height` or enable `whiteSpace=wrap`. |
| **Missing Connections** | Edges that appear to terminate in empty space or fail to touch targets. | Re-calculate edge waypoints or snap to shape perimeter. |
| **Off-Canvas Shapes** | Shapes with negative coordinates or positions exceeding canvas bounds. | Apply a global translation offset to all elements. |
| **Edge-Shape Overlap** | Connectors passing directly through unrelated shapes (not targets). | Add `mxPoint` waypoints to route around the shape. |
| **Stacked Edges** | Multiple parallel edges rendered on top of each other. | Apply a `distribute` offset to entry/exit points. |

### Implementation Constraints
- **Vision Requirement**: Requires a vision-enabled model (e.g., Claude 3.5 Sonnet). If unavailable, this step is skipped [SKILL.md:94-95]().
- **2-Round Limit**: To prevent infinite loops and token exhaustion, the automated self-check is limited to **2 rounds** [SKILL.md:105-106]().
- **Export Mode**: The draft PNG must be exported **without** the `-e` (embed) flag. The truncated IEND chunk produced by draw.io's CLI when embedding XML causes 400 errors in vision APIs [SKILL.md:87-88]().

**Sources:** [SKILL.md:87-106]()

## Review Iteration Loop

Once the self-check is complete, the diagram enters the user review phase. This is a multi-round refinement process where the agent applies targeted edits based on natural language feedback.

### Targeted XML Edits
Unlike the initial generation which creates the entire XML structure, the review loop focuses on **targeted edits** to preserve the user's existing layout while addressing specific feedback [SKILL.md:89-90]().
1. **Identify**: Locate the specific `mxCell` IDs corresponding to the feedback.
2. **Modify**: Update attributes (e.g., `value`, `style`, `geometry`) or add new nodes.
3. **Export**: Re-run the CLI to produce a new preview PNG.

### Safety Valve: 5-Round Limit
The review loop is capped at **5 rounds** per diagram [README.md:41-41](). If the diagram is not approved within 5 iterations, the agent triggers the "Safety Valve":
- It performs a final export of the `.drawio` file.
- It automatically launches the **draw.io Desktop App** [README.md:53-53]().
- It instructs the user to perform final fine-tuning manually in the GUI [SKILL.md:108-110]().

**Sources:** [SKILL.md:89-90](), [SKILL.md:108-110](), [README.md:41-41](), [README.md:53-53]()

## Data Flow: From Pixels to Code

The following diagram illustrates how visual information from the exported PNG is translated back into XML modifications within the codebase.

### Vision-to-XML Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'Make the DB icon green'"]
        VisionFeedback["Vision: 'Label clipped in cell 4'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        ExportDraft["Step 4: Export draft (no -e)"]
        SelfCheck["Step 5: Self-check (Vision)"]
        ReviewLoop["Step 6: Review Loop"]
        TargetedEdit["Apply Targeted XML Edits"]
        FinalExport["Step 7: Final Export (-e)"]
    end

    ExportDraft -->|"PNG Image"| SelfCheck
    SelfCheck -->|"Visual Defect"| TargetedEdit
    TargetedEdit --> ExportDraft
    
    SelfCheck -->|"Approved"| ReviewLoop
    UserMsg --> ReviewLoop
    ReviewLoop -->|"Feedback"| TargetedEdit
    
    ReviewLoop -->|"Approval / Round 5"| FinalExport
```
**Sources:** [SKILL.md:87-90](), [SKILL.md:98-106]()

## Logic Flow: The Self-Check State Machine

The state machine below details the logic used to handle the 2-round limit and the vision API's sensitivity to corrupted PNG chunks.

### Self-Check & Repair Logic
```mermaid
stateDiagram-v2
    [*] --> ExportNoEmbed: "Step 4: drawio -x"
    ExportNoEmbed --> VisionAPI: "Step 5: Send PNG"
    
    VisionAPI --> DefectFound: "Issues Detected"
    VisionAPI --> NoDefects: "Clear"
    VisionAPI --> VisionError: "400 / Corrupt"

    VisionError --> ExportNoEmbed: "Retry once"
    VisionError --> ReviewLoop: "Skip (Fail-safe)"

    DefectFound --> ApplyFix: "Round < 2"
    ApplyFix --> ExportNoEmbed
    
    DefectFound --> ReviewLoop: "Round == 2"
    NoDefects --> ReviewLoop: "Step 6"

    state ReviewLoop {
        [*] --> UserFeedback
        UserFeedback --> EditXML: "Round < 5"
        EditXML --> ReExport
        ReExport --> UserFeedback
        UserFeedback --> FinalExport: "Approved"
        UserFeedback --> OpenDesktop: "Round == 5"
    }
```
**Sources:** [SKILL.md:87-110](), [README.md:41-41]()

## Final Export and IEND Repair

When a diagram is approved or the safety valve is triggered, the skill performs a **Final Export** using the `--embed-diagram` (`-e`) flag [SKILL.md:90-90](). 

Because the draw.io CLI (v24.7.5 and below) often truncates the last 8 bytes of the IEND chunk in embedded PNGs, the skill executes a post-export repair [SKILL.md:90-90](). This ensures the final file is compatible with vision APIs and standard image viewers.

**Key File Interaction:**
- The skill saves the final output as `<name>.drawio.png` [SKILL.md:90-90]().
- The IEND repair snippet is applied immediately after the CLI returns [SKILL.md:90-90]().

**Sources:** [SKILL.md:90-90]()

---

# Page: Diagram Type Presets

# Diagram Type Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [assets/microservices-example.png](assets/microservices-example.png)

</details>



This page provides an overview of the six built-in diagram type presets available in `drawio-skill`. Each preset defines a specific set of layout conventions, shape vocabularies, and semantic rules to ensure that generated diagrams are professional, consistent, and logically organized.

The skill resolves which preset to use based on explicit triggers in the user's request (e.g., "draw a flowchart") or by analyzing the complexity of the system being described [SKILL.md:21-29]().

## Overview of Built-in Presets

The skill categorizes visualizations into six primary types to optimize the layout engine for specific data structures (e.g., hierarchical, relational, or sequential).

| Preset | Primary Use Case | Key Layout Strategy |
| :--- | :--- | :--- |
| **Architecture** | Cloud infrastructure, microservices, network topologies. | Tier-based swimlanes & hub-center strategy. |
| **ERD** | Database schemas and entity relationships. | Table containers with PK/FK notation. |
| **UML Class** | Software class hierarchies and object relations. | Class boxes with inheritance/composition arrows. |
| **Sequence** | Logic flows between actors and systems. | Lifelines with activation boxes and timed flows. |
| **Flowchart** | Business processes and decision logic. | Semantic shapes (diamonds for decisions, etc.). |
| **ML/DL** | Neural network architectures and tensor flows. | Layer-type color coding and shape annotations. |

Sources: [SKILL.md:59-62](), [README.md:8-12](), [README.md:86-93]()

---

## 1. Architecture & Topology Diagrams
The Architecture preset is designed for high-level system overviews. It utilizes a **7-color semantic system** where specific colors represent specific roles (e.g., Blue for services, Green for databases, Purple for authentication) [README.md:48-49]().

*   **Layout Patterns:** Supports Top-to-Bottom (TB) and Left-to-Right (LR) flows, as well as star and ring topologies.
*   **Grouping:** Uses swimlanes and containers to represent tiers (e.g., Frontend, Backend, Data Layer) [README.md:88-89]().

For detailed layout rules and color mappings, see [Architecture & Topology Diagrams (#3.1)]().

Sources: [SKILL.md:85-86](), [README.md:48-50]()

---

## 2. ERD, UML, Sequence & Flowchart Presets
These presets follow industry-standard notation for software engineering and business process modeling.

*   **ERD:** Focuses on relational integrity using "Crow's Foot" notation and specialized table vertices [README.md:92]().
*   **Sequence Diagrams:** Organizes components horizontally as lifelines, with vertical time-progression for messages [README.md:91]().
*   **Flowcharts:** Implements specific geometry for logic, such as parallelograms for Input/Output and diamonds for decision points [README.md:90]().

For shape-specific conventions and relationship notation, see [ERD, UML, Sequence & Flowchart Presets (#3.2)]().

Sources: [README.md:8-9](), [README.md:90-92]()

---

## 3. ML/Deep Learning Diagram Preset
A specialized preset for academic and technical documentation of neural networks. It goes beyond simple boxes to include tensor shape annotations (e.g., `(B, C, H, W)`) and layer-specific styling for CNNs, Transformers, and LSTMs [README.md:11-12]().

*   **Color Coding:** Distinct palettes for different layer types (e.g., Convolution vs. Pooling).
*   **Annotations:** Automated labeling of data dimensions between layers.

For NeurIPS/ICML style conventions, see [ML/Deep Learning Diagram Preset (#3.3)]().

Sources: [README.md:11-12](), [README.md:81-82](), [README.md:89]()

---

## Mapping Natural Language to Code Entities

The following diagrams illustrate how the `drawio-skill` logic maps user intent and system components to internal code structures and assets.

### Diagram Resolution Logic
This diagram shows how the skill processes a request to select the correct preset and asset.

```mermaid
graph TD
    User["User Request"] -- "contains 'microservices'" --> Trigger["SKILL.md:23 (Trigger Detection)"]
    Trigger --> Resolver["SKILL.md:74 (Resolve active preset)"]
    Resolver -- "Match Found" --> Preset["Architecture Preset"]
    Preset --> Asset["assets/microservices-example.png"]
    Asset -- "Reference for" --> XMLGen["SKILL.md:86 (XML Generation)"]
```
Sources: [SKILL.md:23-74](), [SKILL.md:86](), [assets/microservices-example.png:1-5]()

### Codebase Entity Mapping
This diagram bridges the conceptual "Diagram Type" to the files and logic that govern their appearance.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["'Draw a database schema'"]
        B["'Show the CNN layers'"]
    end

    subgraph "Code Entity Space"
        A --> ERD["ERD Preset (README.md:92)"]
        B --> ML["ML/DL Preset (README.md:11)"]
        
        ERD --> Style["styles/built-in/ (v1.3 Style System)"]
        ML --> Style
        
        Style --> CLI["draw.io CLI (SKILL.md:34)"]
        CLI --> Export["Final PNG/SVG (SKILL.md:90)"]
    end
```
Sources: [SKILL.md:34-90](), [README.md:11-17](), [README.md:92]()

---

# Page: Architecture & Topology Diagrams

# Architecture & Topology Diagrams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [assets/demo-layered-cn.drawio](assets/demo-layered-cn.drawio)
- [assets/demo-layered.drawio](assets/demo-layered.drawio)
- [assets/demo-layered.png](assets/demo-layered.png)
- [assets/demo-ring.drawio](assets/demo-ring.drawio)
- [assets/demo-ring.png](assets/demo-ring.png)
- [assets/demo-star.drawio](assets/demo-star.drawio)
- [assets/demo-star.png](assets/demo-star.png)
- [assets/microservices-example.drawio](assets/microservices-example.drawio)
- [assets/microservices-example.png](assets/microservices-example.png)
- [docs/issue-8/microservices.drawio](docs/issue-8/microservices.drawio)
- [docs/issue-8/microservices.drawio.png](docs/issue-8/microservices.drawio.png)

</details>



Architecture and topology diagrams provide a structural view of systems, ranging from high-level microservices tiers to low-level network topologies. The `drawio-skill` implements specific layout conventions to ensure these diagrams are readable, organized, and semantically consistent.

## Purpose and Scope

This page defines the layout strategies and visual standards for architecture diagrams generated by the skill. It covers:
*   **Tier-based swimlanes** for layered systems.
*   **Hub-and-spoke** patterns for star topologies.
*   **Ring/Cycle flows** for pipelines (e.g., CI/CD).
*   **Semantic color coding** using the skill's 7-color palette system.

## Layout Strategies

The skill selects a layout strategy based on the system complexity and the relationships described in the user prompt.

### 1. Layered (Tier-based) Layout
Layered layouts are the default for web applications and microservices. Components are grouped into horizontal or vertical "tiers" represented by swimlanes [assets/microservices-example.drawio:9-12]().

*   **Flow Direction:** Typically Top-to-Bottom (TB) or Left-to-Right (LR).
*   **Tiering:** Components are grouped by function (e.g., Client Tier, API Gateway Tier, Services Tier, Data Tier) [assets/microservices-example.drawio:9-63]().
*   **Implementation:** Uses `swimlane` styles with `startSize=30` and specific `fillColor` per tier [assets/microservices-example.drawio:10-10]().

### 2. Star Topology (Hub-Center)
Used for message brokers (Kafka, RabbitMQ) or central orchestrators. A central "Hub" node is placed at the center, with "Satellite" nodes surrounding it [assets/demo-star.drawio:9-42]().

*   **Strategy:** Hub-center strategy.
*   **Edges:** Satellites connect to the hub using `orthogonalEdgeStyle` to maintain a clean "grid" appearance even in radial patterns [assets/demo-star.drawio:47-74]().

### 3. Ring and Cycle Flows
Ideal for DevOps pipelines or circular data flows. Nodes are arranged in a loop with clockwise or counter-clockwise connectors [assets/demo-ring.drawio:9-29]().

*   **Spurs:** Secondary components (e.g., "Artifacts" or "Alerts") are placed outside the main ring as "spurs" to avoid cluttering the primary cycle [assets/demo-ring.drawio:32-37]().

## Semantic Color Coding

The skill employs a 7-color system to distinguish component roles visually. These mappings are defined in the style presets but follow these general conventions in architecture diagrams:

| Role | Color Slot | Usage Example |
| :--- | :--- | :--- |
| **Gateway** | `warning` | API Gateway, Load Balancer |
| **Service** | `primary` | Microservices, Logic units |
| **Data Store** | `success` | Databases (PostgreSQL, MongoDB) |
| **Messaging** | `accent` | Kafka, RabbitMQ, Redis |
| **External** | `secondary` | Stripe API, Third-party Auth |
| **Monitoring** | `danger` | Alerts, Sentry, Prometheus |
| **Client** | `neutral` | Browser, Mobile App |

Sources: [assets/microservices-example.drawio:8-78](), [assets/demo-layered.drawio:10-44]()

## Data Flow & Implementation

The XML generation follows a strict coordinate system to prevent overlapping. The `mxGeometry` element defines the position (`x`, `y`) and size (`width`, `height`) of every vertex [assets/microservices-example.drawio:11-11]().

### Code-to-Diagram Mapping: Microservices Example
The following diagram illustrates how the codebase maps system components to XML entities within a `.drawio` file.

Title: Microservices Code-to-XML Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Draw a microservices architecture'"]
    end

    subgraph "Code Entity Space (SKILL.md & XML)"
        Plan["Step 2: Plan Layout (LR/TB)"]
        Gen["Step 3: Generate XML"]
        
        subgraph "mxGraphModel Entities"
            Gateway["mxCell id='2' (API Gateway)"]
            AuthSvc["mxCell id='3' (Auth Service)"]
            DB["mxCell id='6' (PostgreSQL)"]
        end
    end

    UserReq --> Plan
    Plan --> Gen
    Gen --> Gateway
    Gen --> AuthSvc
    Gen --> DB
```
Sources: [SKILL.md:85-86](), [docs/issue-8/microservices.drawio:8-21]()

### Data Flow: Generation to Export
The process moves from XML definition to a physical file via the `draw.io` CLI.

Title: Architecture Export Pipeline
```mermaid
graph LR
    subgraph "SKILL.md Workflow"
        XML["Write .drawio XML"]
        Draft["Export Draft (No -e)"]
        Vision["Self-Check (Vision)"]
        Final["Final Export (-e)"]
        Repair["IEND Repair Snippet"]
    end

    subgraph "System Entities"
        CLI["draw.io CLI"]
        PNG["output.drawio.png"]
    end

    XML --> Draft
    Draft --> CLI
    CLI --> Vision
    Vision --> Final
    Final --> Repair
    Repair --> PNG
```
Sources: [SKILL.md:86-90](), [SKILL.md:104-115]()

## Reference Assets

The repository includes several reference diagrams that demonstrate these architectural patterns:

*   **Layered Architecture:** `assets/demo-layered.drawio` showcases a standard 4-tier web stack [assets/demo-layered.drawio:1-113]().
*   **Microservices:** `assets/microservices-example.drawio` demonstrates swimlanes and complex service-to-service communication [assets/microservices-example.drawio:1-118]().
*   **Star Topology:** `assets/demo-star.drawio` centers on a Kafka hub [assets/demo-star.drawio:1-80]().
*   **Ring Topology:** `assets/demo-ring.drawio` illustrates a CI/CD lifecycle [assets/demo-ring.drawio:1-87]().

Sources: [assets/demo-layered.drawio:1-113](), [assets/microservices-example.drawio:1-118](), [assets/demo-star.drawio:1-80](), [assets/demo-ring.drawio:1-87]()

---

# Page: ERD, UML, Sequence & Flowchart Presets

# ERD, UML, Sequence & Flowchart Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [assets/demo-erd.drawio](assets/demo-erd.drawio)
- [assets/demo-sequence.drawio](assets/demo-sequence.drawio)
- [assets/demo-uml-class.drawio](assets/demo-uml-class.drawio)

</details>



This section details the specific layout rules, semantic shape conventions, and relationship notations for four fundamental diagram types: Entity Relationship Diagrams (ERD), UML Class diagrams, Sequence diagrams, and Flowcharts. These presets ensure that the generated XML adheres to industry-standard visual languages while maintaining compatibility with the `drawio-skill` export pipeline.

## Implementation Overview

The `drawio-skill` triggers these presets based on keywords in the user's request (e.g., "ER diagram", "sequence diagram", "class diagram") [SKILL.md:23-23](). Each preset dictates the `mxGraph` XML structure, specifically the `style` attributes for vertices and edges, and the coordinate mapping for specialized components like lifelines or table rows.

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language requests are mapped to specific XML structures and styles within the codebase.

**Preset Resolution Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Request: 'Draw a sequence diagram'"]
        Trigger["Trigger Detection (SKILL.md:23)"]
    end

    subgraph "Code Entity Space"
        XMLGen["XML Generation (SKILL.md:86)"]
        SeqStyle["shape=umlLifeline (assets/demo-sequence.drawio:10)"]
        ERDStyle["shape=table (assets/demo-erd.drawio:10)"]
        UMLStyle["swimlane;fontStyle=1 (assets/demo-uml-class.drawio:10)"]
    end

    UserReq --> Trigger
    Trigger --> XMLGen
    XMLGen -- "Sequence Keyword" --> SeqStyle
    XMLGen -- "ERD Keyword" --> ERDStyle
    XMLGen -- "UML Keyword" --> UMLStyle
```
**Sources:** [SKILL.md:23-23](), [SKILL.md:86-86](), [assets/demo-sequence.drawio:10-10](), [assets/demo-erd.drawio:10-10](), [assets/demo-uml-class.drawio:10-10]()

---

## Entity Relationship Diagrams (ERD)

ERDs use a table-based layout to represent database schemas. The implementation relies on the `shape=table` container and `shape=tableRow` for attributes.

### Shape Conventions
- **Table Container**: Uses `shape=table;container=1;childLayout=tableLayout` [assets/demo-erd.drawio:10-10]().
- **Primary Key (PK)**: Bolded text with `fontStyle=1` [assets/demo-erd.drawio:13-13]().
- **Foreign Key (FK)**: Denoted in the label, often connecting to a PK in another table [assets/demo-erd.drawio:39-39]().

### Relationship Notation
Relationships use Crow's Foot notation or standard arrows with specific `startArrow` and `endArrow` markers:
- **Mandatory One-to-Many**: `startArrow=ERmandOne;endArrow=ERmandOne` with `dashed=1` [assets/demo-erd.drawio:67-67]().
- **Edge Style**: `edgeStyle=orthogonalEdgeStyle;rounded=1` to ensure clean routing around table containers [assets/demo-erd.drawio:67-67]().

**Sources:** [assets/demo-erd.drawio:10-24](), [assets/demo-erd.drawio:67-79]()

---

## UML Class Diagrams

UML Class diagrams represent system structure via classes, attributes, and methods.

### Layout Rules
- **Class Box**: Implemented as a `swimlane` with a fixed `startSize` for the class name [assets/demo-uml-class.drawio:10-10]().
- **Compartments**: Separated by a `line` shape [assets/demo-uml-class.drawio:16-17]().
- **Visibility**: Uses standard prefixes (`+` for public, `-` for private) [assets/demo-uml-class.drawio:13-19]().

### Relationship Notation
- **Inheritance**: Uses an empty block arrow: `endArrow=block;endFill=0` [assets/demo-uml-class.drawio:52-52]().
- **Routing**: Employs `orthogonalEdgeStyle` to connect `exitX/Y` and `entryX/Y` points precisely [assets/demo-uml-class.drawio:52-54]().

**Sources:** [assets/demo-uml-class.drawio:10-21](), [assets/demo-uml-class.drawio:52-59]()

---

## Sequence Diagrams

Sequence diagrams model object interactions over time.

### Lifeline & Message Logic
- **Lifelines**: Vertices with `shape=umlLifeline` and a tall `height` (e.g., 400) to represent the timeline [assets/demo-sequence.drawio:10-11]().
- **Synchronous Messages**: Solid lines with `endArrow=block` [assets/demo-sequence.drawio:30-30]().
- **Return Messages**: Dashed lines with `endArrow=open` and `dashed=1` [assets/demo-sequence.drawio:66-66]().
- **Self-Calls**: Messages where `source` and `target` IDs are identical, using specific `points` arrays to create the loop [assets/demo-sequence.drawio:78-86]().

**Sequence Data Flow**
```mermaid
sequenceDiagram
    participant C as "Client (id=10)"
    participant G as "API Gateway (id=20)"
    participant A as "Auth Service (id=30)"

    C->>G: "login() [endArrow=block]"
    G->>A: "authenticate() [endArrow=block]"
    A-->>G: "JWT [dashed=1;endArrow=open]"
    G-->>C: "Response [dashed=1;endArrow=open]"
```
**Sources:** [assets/demo-sequence.drawio:10-11](), [assets/demo-sequence.drawio:30-38](), [assets/demo-sequence.drawio:66-74](), [assets/demo-sequence.drawio:90-98]()

---

## Flowcharts

Flowcharts utilize semantic shapes to describe logic and process flows.

### Semantic Shape Types
| Element | Shape Style | Usage |
| :--- | :--- | :--- |
| **Start/End** | `rounded=1` (Rectangle) | Entry and exit points. |
| **Process** | `rectangle` | Standard operations. |
| **Decision** | `rhombus` | Branching logic (If/Else). |
| **Input/Output** | `parallelogram` | Data read/write operations. |

### Layout Conventions
- **Direction**: Typically Top-to-Bottom (TB) or Left-to-Right (LR) [SKILL.md:85-85]().
- **Connectors**: Use `rounded=1` edges with `endArrow=classic` for standard flow direction.

**Sources:** [SKILL.md:23-23](), [SKILL.md:85-85]()

---

## Asset References

The `assets/` directory contains reference implementations for each type:
- **ERD**: `assets/demo-erd.drawio` [assets/demo-erd.drawio:1-84]()
- **UML**: `assets/demo-uml-class.drawio` [assets/demo-uml-class.drawio:1-65]()
- **Sequence**: `assets/demo-sequence.drawio` [assets/demo-sequence.drawio:1-117]()

These files serve as the ground truth for the `drawio-skill` during the generation phase, ensuring consistent styling across different AI models.

**Sources:** [assets/demo-erd.drawio:1-84](), [assets/demo-uml-class.drawio:1-65](), [assets/demo-sequence.drawio:1-117]()

---

# Page: ML/Deep Learning Diagram Preset

# ML/Deep Learning Diagram Preset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [assets/demo-ml.drawio](assets/demo-ml.drawio)

</details>



The ML/Deep Learning (ML/DL) preset is a specialized configuration designed to generate academic-grade neural network architecture diagrams suitable for research papers (e.g., NeurIPS, ICML, ICLR) and technical documentation [README.md:11-11](). It enforces specific conventions for tensor shape annotations, layer-type color coding, and structural layout patterns like encoder-decoder stacks [README.md:81-81]().

## System Overview and Data Flow

The ML/DL preset transforms natural language descriptions of model architectures into structured `mxGraph` XML. It prioritizes the visualization of data dimensionality and functional layer groupings.

### Architecture Generation Logic

The following diagram illustrates the flow from a user's architectural description to the finalized ML diagram.

**ML Diagram Generation Flow**
```mermaid
graph TD
    "UserPrompt"["User Prompt (e.g., 'Draw a CNN')"] --> "TriggerDetection"["SKILL.md: Trigger Detection"]
    "TriggerDetection" --> "PresetResolution"["SKILL.md: Resolve ML/DL Preset"]
    "PresetResolution" --> "XMLGen"["XML Generation (mxGraph)"]
    
    subgraph "ML Logic"
        "XMLGen" --> "TensorAnnotation"["Apply (B, C, H, W) Labels"]
        "XMLGen" --> "ColorCoding"["Apply Layer-Type Colors"]
    end
    
    "TensorAnnotation" --> "Export"["draw.io CLI Export"]
    "ColorCoding" --> "Export"
    "Export" --> "SelfCheck"["SKILL.md: Vision Self-Check"]
    "SelfCheck" --> "FinalPNG"["Final .drawio.png"]
```
**Sources:** [SKILL.md:23-23](), [SKILL.md:59-59](), [README.md:81-81]()

## Key Features

### 1. Tensor Shape Annotations
The preset automatically formats and includes tensor dimensionality using standard academic notation `(Batch, Channels, Height, Width)` or `(B, C, H, W)` [README.md:11-11](). These annotations are typically placed inside or immediately below the layer vertex to clarify data transformations [assets/demo-ml.drawio:10-12]().

### 2. Semantic Color Coding
To improve readability, the preset applies a consistent color system based on the functional role of the layer:
*   **Input/Output:** Green (`#d5e8d4`) [assets/demo-ml.drawio:10-10]().
*   **Convolutional/Pooling:** Blue (`#dae8fc`) [assets/demo-ml.drawio:15-15]().
*   **Normalization/Flatten:** Red/Pink (`#f8cecc`) [assets/demo-ml.drawio:35-35]().
*   **Fully Connected (FC/Linear):** Orange (`#ffe6cc`) [assets/demo-ml.drawio:40-40]().

### 3. Structural Conventions
*   **Sequential Flows:** Standard Top-to-Bottom (TB) or Left-to-Right (LR) layouts for feed-forward networks [assets/demo-ml.drawio:55-85]().
*   **Complex Blocks:** Support for Transformer blocks, Residual connections, and Encoder-Decoder swimlanes [README.md:89-91]().
*   **Grid Alignment:** All layer vertices snap to a 10px grid to ensure professional alignment [README.md:44-44]().

## Implementation Detail: CNN Architecture

The implementation of a standard Convolutional Neural Network (CNN) involves defining vertices for each operation and linking them with directed edges that represent the forward pass.

**Code Entity Mapping: CNN Implementation**
```mermaid
graph LR
    subgraph "Natural Language"
        "ConvLayer"["'Convolution Layer'"]
        "PoolLayer"["'Max Pooling'"]
        "DenseLayer"["'Linear/FC Layer'"]
    end

    subgraph "Code Entity Space (assets/demo-ml.drawio)"
        "mxC"["mxCell (id=20): Conv2D + ReLU"]
        "mxP"["mxCell (id=30): MaxPool 2x2"]
        "mxF"["mxCell (id=70): FC + ReLU"]
    end

    "ConvLayer" -.-> "mxC"
    "PoolLayer" -.-> "mxP"
    "DenseLayer" -.-> "mxF"

    "mxC" -- "style='fillColor=#dae8fc'" --> "BlueTheme"
    "mxF" -- "style='fillColor=#ffe6cc'" --> "OrangeTheme"
```
**Sources:** [assets/demo-ml.drawio:15-17](), [assets/demo-ml.drawio:20-22](), [assets/demo-ml.drawio:40-42]()

### Example XML Structure
The following snippet demonstrates how a Convolutional layer is defined with its associated tensor shape and style attributes:

| Element | Attribute | Value | Description |
| :--- | :--- | :--- | :--- |
| **Vertex** | `id` | `20` | Unique identifier for the layer [assets/demo-ml.drawio:15-15](). |
| **Label** | `value` | `Conv2D + ReLU (B, 64, 112, 112)` | Includes operation and tensor shape [assets/demo-ml.drawio:15-15](). |
| **Style** | `fillColor` | `#dae8fc` | Blue color for CV operations [assets/demo-ml.drawio:15-15](). |
| **Geometry** | `height` | `60` | Standardized layer height [assets/demo-ml.drawio:16-16](). |

## Workflow Integration

When the skill detects keywords such as "neural network", "model architecture", or "transformer", it triggers the ML/DL preset [SKILL.md:23-23]().

1.  **Resolution:** The skill identifies the architecture components (e.g., Backbones, Necks, Heads) [SKILL.md:85-85]().
2.  **XML Generation:** It creates the `mxGraphModel` with appropriate geometry and styling [assets/demo-ml.drawio:4-7]().
3.  **Refinement:** During the `Self-Check` phase, the vision-enabled agent verifies that labels (tensor shapes) are not clipped and that layers are properly connected [SKILL.md:92-96]().
4.  **Final Export:** The diagram is exported via the draw.io CLI, often using the `-e` flag to ensure the XML is embedded in the PNG for future editing [SKILL.md:90-90]().

**Sources:** [SKILL.md:23-23](), [SKILL.md:85-90](), [README.md:81-83](), [assets/demo-ml.drawio:1-90]()

---

# Page: Style Preset System

# Style Preset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [styles/built-in/corporate.json](styles/built-in/corporate.json)
- [styles/built-in/default.json](styles/built-in/default.json)
- [styles/built-in/handdrawn.json](styles/built-in/handdrawn.json)
- [styles/schema.json](styles/schema.json)

</details>



The Style Preset System provides a decoupled architecture for managing the visual aesthetics of generated diagrams. By separating structural layout logic from visual styling, the system allows users to switch between different "looks" (e.g., corporate vs. hand-drawn) without altering the underlying diagram logic. Presets govern colors, shape vocabularies, typography, and edge behaviors.

## System Architecture

The system resolves presets from three distinct locations: built-in defaults, user-defined overrides in `~/.drawio-skill/styles/`, and styles learned dynamically from existing assets [SKILL.md:74-80](). 

### Preset Resolution Flow
The following diagram illustrates how the system bridges a user's natural language request to the specific JSON configuration file and subsequent XML attributes.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Draw a diagram in corporate style'"]
        TriggerMatch["Trigger: 'in the style of <name>'"]
    end

    subgraph "Code Entity Space (Resolution)"
        SKILL_MD["SKILL.md (Step 0.5)"]
        UserDir["~/.drawio-skill/styles/*.json"]
        BuiltInDir["styles/built-in/*.json"]
        
        SKILL_MD -- "Resolves Name" --> UserDir
        SKILL_MD -- "Fallback" --> BuiltInDir
    end

    subgraph "XML Style Application"
        PresetJSON["Preset Object (schema.json)"]
        Palette["palette: { primary: { fillColor, strokeColor } }"]
        Shapes["shapes: { service: 'rounded=0' }"]
        
        PresetJSON --> Palette
        PresetJSON --> Shapes
        Palette -- "Maps to" --> mxCell["mxCell [style='fillColor=#...;strokeColor=#...']"]
    end

    UserRequest --> TriggerMatch
    TriggerMatch --> SKILL_MD
    UserDir --> PresetJSON
    BuiltInDir --> PresetJSON
```
**Sources:** [SKILL.md:74-83](), [styles/schema.json:6-22]()

## Preset Structure

Every style preset must conform to a strict JSON schema that defines five core pillars of visual identity.

| Pillar | Description | Code Reference |
| :--- | :--- | :--- |
| **Palette** | Defines 7 semantic slots (primary, success, warning, accent, danger, neutral, secondary). | [styles/schema.json:23-36]() |
| **Roles** | Maps functional components (service, database, etc.) to palette slots. | [styles/schema.json:37-49]() |
| **Shapes** | Defines the `mxGraph` shape string for specific roles (e.g., `shape=cylinder3`). | [styles/schema.json:50-61]() |
| **Font** | Sets family, size, and title weighting. | [styles/schema.json:62-72]() |
| **Edges** | Configures global routing styles, arrows, and dashing logic. | [styles/schema.json:73-82]() |

**Sources:** [styles/schema.json:1-112]()

## Learning and Extraction

The system includes a "Learn My Style" pipeline that can ingest existing `.drawio` XML files or images to generate new presets. This allows the skill to adapt to a team's existing visual standards by analyzing color frequencies and shape-to-label associations.

**Style Extraction Pipeline**
```mermaid
graph LR
    subgraph "Input Space"
        XML["Existing .drawio XML"]
        IMG["Reference PNG/JPG"]
    end

    subgraph "Extraction Logic (Code Entities)"
        Extractor["Extraction Engine"]
        XMLParser["XML Attribute Tokenizer"]
        VisionAnalysis["HSL Hue Banding & Quantization"]
    end

    subgraph "Output"
        SchemaVal["styles/schema.json Validation"]
        NewPreset["New .json Preset"]
    end

    XML --> XMLParser
    IMG --> VisionAnalysis
    XMLParser --> Extractor
    VisionAnalysis --> Extractor
    Extractor --> SchemaVal
    SchemaVal --> NewPreset
```
**Sources:** [styles/schema.json:14-22](), [SKILL.md:126-135]()

---

## Sub-pages

### [4.1 Built-in Style Presets](#)
Detailed reference for the three shipped presets (`default`, `corporate`, `handdrawn`). Includes palette slot definitions, role-to-palette mappings, and extras like `sketch` mode.
*See: [styles/built-in/default.json](), [styles/built-in/corporate.json](), [styles/built-in/handdrawn.json]()*

### [4.2 Preset Schema & Validation](#)
Technical documentation for `styles/schema.json`. Covers `colorPair` formats, version constraints, and the validation rules applied during generation.
*See: [styles/schema.json]()*

### [4.3 Style Learning & Extraction Pipeline](#)
Deep dive into the extraction path: how the system tokenizes `style=` attributes, performs frequency analysis on palettes, and uses silhouette classification for images.
*See: [SKILL.md:126-145]()*

---

# Page: Built-in Style Presets

# Built-in Style Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [styles/built-in/corporate.json](styles/built-in/corporate.json)
- [styles/built-in/default.json](styles/built-in/default.json)
- [styles/built-in/handdrawn.json](styles/built-in/handdrawn.json)
- [styles/schema.json](styles/schema.json)

</details>



The `drawio-skill` system utilizes a structured preset architecture to ensure visual consistency and semantic clarity across generated diagrams. This page details the three built-in style presets—`default`, `corporate`, and `handdrawn`—and the technical schema that governs their application.

## Preset Architecture & Schema

Every preset is defined as a JSON object adhering to the schema located at `styles/schema.json` [styles/schema.json:1-113](). This schema enforces a strict structure for color palettes, semantic roles, shape vocabularies, and edge behaviors.

### Semantic Role Mapping
The system separates **visual slots** (the palette) from **semantic roles** (the diagram components). This abstraction allows the AI to reason about "databases" or "gateways" while the preset determines the actual hex codes and shape properties.

| Role | Default Slot | Description |
| :--- | :--- | :--- |
| `service` | `primary` | Core logic units or microservices. |
| `database` | `success` | Persistent storage and data layers. |
| `queue` | `warning` | Message brokers and async buffers. |
| `gateway` | `accent` | API Gateways, Load Balancers, or Ingress. |
| `error` | `danger` | Failure states, dead-letter queues, or alerts. |
| `external` | `neutral` | Third-party APIs or external users. |
| `security` | `secondary` | Auth providers, Firewalls, or KMS. |

**Sources:** [styles/schema.json:23-49](), [styles/built-in/default.json:17-25]()

### The Color Slot System
The `palette` object defines `colorPair` entities, each consisting of a `fillColor` and a `strokeColor` [styles/schema.json:93-106]().

### Data Flow: From Role to mxGraph Attribute
The following diagram illustrates how the XML generator resolves a semantic entity (e.g., a "Database") into final XML attributes using the preset definitions.

**Diagram: Style Resolution Pipeline**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Prompt: 'Draw a database'"]
  end

  subgraph "Code Entity Space (SKILL.md / styles/*.json)"
    B["Entity Role: 'database'"]
    C["Role-to-Slot Map (roles.database)"]
    D["Palette Lookup (palette.success)"]
    E["Shape Lookup (shapes.database)"]
  end

  subgraph "mxGraph XML Space"
    F["fillColor=#d5e8d4"]
    G["strokeColor=#82b366"]
    H["shape=cylinder3"]
    I["final_style_string"]
  end

  A --> B
  B --> C
  C --> D
  B --> E
  D --> F
  D --> G
  E --> H
  F & G & H --> I
```
**Sources:** [styles/schema.json:23-61](), [styles/built-in/default.json:8-33]()

---

## Preset Reference: Default

The `default` preset provides a balanced, modern aesthetic using the standard draw.io "Professional" color palette. It uses rounded rectangles for services and standard cylinders for databases.

*   **Font:** Helvetica, 12pt [styles/built-in/default.json:34-39]().
*   **Edges:** Orthogonal with rounded corners (`rounded=1`) [styles/built-in/default.json:41]().
*   **Key Palette:**
    *   Primary: Fill `#dae8fc`, Stroke `#6c8ebf` [styles/built-in/default.json:9]().
    *   Success: Fill `#d5e8d4`, Stroke `#82b366` [styles/built-in/default.json:10]().

**Sources:** [styles/built-in/default.json:1-50]()

---

## Preset Reference: Corporate

The `corporate` preset is designed for formal documentation and presentations. It favors sharp corners (`rounded=0`) and a more subdued, professional color palette based on Material Design tints.

*   **Font:** Arial, 11pt [styles/built-in/corporate.json:34-39]().
*   **Edges:** Sharp orthogonal edges [styles/built-in/corporate.json:41]().
*   **Dashed Edges:** Automatically applied for `optional` and `async` relationship types [styles/built-in/corporate.json:43]().
*   **Key Palette:**
    *   Primary: Fill `#e3f2fd`, Stroke `#1565c0` [styles/built-in/corporate.json:9]().
    *   Danger: Fill `#ffebee`, Stroke `#c62828` [styles/built-in/corporate.json:13]().

**Sources:** [styles/built-in/corporate.json:1-50]()

---

## Preset Reference: Handdrawn

The `handdrawn` preset leverages the "Sketch" mode in draw.io to create diagrams that look like whiteboard drawings. This is ideal for early-stage brainstorming or casual documentation.

*   **Extras:** `sketch: true` and `globalStrokeWidth: 2` [styles/built-in/handdrawn.json:45-48]().
*   **Edges:** Curved orthogonal lines (`curved=1`) to simulate manual drawing [styles/built-in/handdrawn.json:41]().
*   **Palette:** Uses warmer, "parchment" and "ink" inspired colors.
    *   Primary: Fill `#ffe4b5`, Stroke `#b8651e` [styles/built-in/handdrawn.json:9]().
    *   Neutral: Fill `#f5e6d3`, Stroke `#8b7355` [styles/built-in/handdrawn.json:14]().

**Sources:** [styles/built-in/handdrawn.json:1-50]()

---

## Implementation Detail: Style Application

When the generator creates a vertex, it performs a lookup against the `shapes` dictionary. If a role matches, the corresponding string is prepended to the style attribute.

**Diagram: Preset Object Structure**
```mermaid
classDiagram
    class Preset {
        +String name
        +Integer version
        +Object palette
        +Object roles
        +Object shapes
        +Object font
        +Object edges
        +Object extras
    }
    class Palette {
        +ColorPair primary
        +ColorPair success
        +ColorPair warning
        +ColorPair accent
        +ColorPair danger
        +ColorPair neutral
        +ColorPair secondary
    }
    class ColorPair {
        +String fillColor
        +String strokeColor
    }
    class Extras {
        +Boolean sketch
        +Number globalStrokeWidth
    }
    Preset "1" *-- "1" Palette
    Palette "1" *-- "7" ColorPair
    Preset "1" *-- "1" Extras
```
**Sources:** [styles/schema.json:8-91](), [styles/built-in/default.json:1-49]()

### Edge Logic
The `edges` object in the preset defines the global connector style.
*   `style`: The base mxGraph style string (e.g., `edgeStyle=orthogonalEdgeStyle`) [styles/schema.json:78]().
*   `arrow`: Defines the marker at the end of the line (e.g., `endArrow=classic`) [styles/schema.json:79]().
*   `dashedFor`: An array of semantic tags that, when present on an edge, trigger a `dashed=1` attribute in the XML [styles/schema.json:80]().

**Sources:** [styles/built-in/corporate.json:40-44](), [styles/built-in/handdrawn.json:40-44]()

---

# Page: Preset Schema & Validation

# Preset Schema & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [styles/built-in/corporate.json](styles/built-in/corporate.json)
- [styles/built-in/default.json](styles/built-in/default.json)
- [styles/built-in/handdrawn.json](styles/built-in/handdrawn.json)
- [styles/schema.json](styles/schema.json)

</details>



The style preset system in `drawio-skill` ensures visual consistency across generated diagrams by centralizing color palettes, shape definitions, and edge styles into validated JSON files. All presets, whether built-in or learned from user examples, must adhere to a strict JSON Schema to ensure the generation engine can correctly map logical roles (e.g., "database") to visual attributes.

## The Preset Schema (`styles/schema.json`)

The schema defines the structural requirements for a preset. It enforces versioning, mandatory field presence, and data formats for colors and enums.

### Core Structure
A valid preset requires the following top-level keys: `name`, `version`, `palette`, `roles`, `shapes`, `font`, and `edges` [styles/schema.json:6-6]().

*   **Version Constraint**: Currently locked to `1` [styles/schema.json:11-11]().
*   **Confidence Levels**: Presets include a `confidence` field (`low`, `medium`, `high`) which indicates the reliability of the style extraction if generated via the "learn" flow [styles/schema.json:13-13]().
*   **Source Provenance**: The `source` object tracks how the preset was created, supporting types like `xml`, `image`, `built-in`, or `hand-authored` [styles/schema.json:18-18]().

### Data Formats
*   **ColorPair**: Colors must be hex strings in the format `#RRGGBB` [styles/schema.json:101-102](). Each pair includes a `fillColor` and a `strokeColor`.
*   **SlotName Enum**: Logical palette slots are restricted to: `primary`, `success`, `warning`, `accent`, `danger`, `neutral`, and `secondary` [styles/schema.json:109-109]().

### Visual Mappings
The schema bridges logical diagram entities to visual styles through two primary mapping objects:
1.  **`roles`**: Maps a functional role (e.g., `service`) to a palette `slotName` [styles/schema.json:37-49]().
2.  **`shapes`**: Maps a functional role to a draw.io style string (e.g., `service` -> `rounded=1`) [styles/schema.json:50-61]().

**Sources:** [styles/schema.json:1-112]()

---

## Data Flow: From Natural Language to Schema Entities

The following diagram illustrates how user requests and system presets interact with the schema definitions during the generation process.

**Style Resolution & Entity Mapping**
```mermaid
graph TD
    UserRequest["User Message"] -- "names style" --> Resolver["Preset Resolver"]
    Resolver -- "loads" --> PresetFile["Preset JSON (e.g., corporate.json)"]
    
    subgraph "Schema Validation (schema.json)"
        PresetFile -- "validates against" --> JSONSchema["JSON Schema"]
        JSONSchema -- "defines" --> SlotName["slotName Enum"]
        JSONSchema -- "defines" --> ColorPair["colorPair Format"]
    end

    subgraph "Mapping Logic"
        PresetFile -- "lookup" --> RolesMap["roles Object"]
        PresetFile -- "lookup" --> PaletteMap["palette Object"]
        RolesMap -- "service -> primary" --> ResolvedSlot["Resolved Slot"]
        PaletteMap -- "primary -> #RRGGBB" --> FinalStyle["Final XML Attributes"]
    end

    FinalStyle --> XMLGen["XML Generation Engine"]
```
**Sources:** [SKILL.md:74-82](), [styles/schema.json:23-49]()

---

## Validation Rules in Generation & Learning

Validation occurs at two critical points in the `drawio-skill` lifecycle: during **Resolution** (Step 0.5) and during the **Learn Flow**.

### 1. Resolution Validation
When a user specifies a style (e.g., "in the style of corporate"), the skill performs the following:
*   **Path Resolution**: Checks `~/.drawio-skill/styles/` followed by `<skill-dir>/styles/built-in/` [SKILL.md:80-80]().
*   **Strict Failure**: If a named preset is requested but fails validation or is missing, the skill stops and lists available presets rather than falling back silently [SKILL.md:80-80]().

### 2. Style Learning Validation
When extracting styles from an existing XML or image, the `confidence` level is calculated based on how many schema-required fields were successfully inferred [styles/schema.json:13-13](). For instance, if a palette is extracted but shape roles are ambiguous, the confidence may be set to `medium`.

### 3. Edge & Font Constraints
The schema enforces strict bounds on typography and connectors to ensure readability:
*   **Font Size**: Restricted between 8pt and 36pt [styles/schema.json:68-68]().
*   **Stroke Width**: Global stroke width must be between 0.5 and 6 [styles/schema.json:88-88]().
*   **Dashed Lines**: The `dashedFor` array identifies specific relationship types (e.g., "optional", "async") that should receive dashed styling [styles/built-in/corporate.json:43-43]().

**Sources:** [SKILL.md:74-83](), [styles/schema.json:62-90](), [styles/built-in/corporate.json:40-44]()

---

## Implementation Reference: Built-in Presets

The repository ships with three reference implementations that satisfy the `schema.json` requirements. These serve as the baseline for the generation engine.

| Preset | Key Characteristics | Source |
| :--- | :--- | :--- |
| `default` | Rounded corners, Helvetica, standard draw.io blue/gray palette. | [styles/built-in/default.json]() |
| `corporate` | Sharp corners (`rounded=0`), Arial, high-contrast professional palette. | [styles/built-in/corporate.json]() |
| `handdrawn` | Sketch mode enabled, `curved=1` edges, warm parchment palette. | [styles/built-in/handdrawn.json]() |

### Code Entity Space: Schema to XML Attribute Mapping

This diagram shows how specific JSON fields in a preset file are translated into the final `mxGraph` XML style attributes used by the agent.

**Preset to XML Mapping**
```mermaid
graph LR
    subgraph "Preset JSON (Code Entity)"
        P_Palette["palette.primary.fillColor"]
        P_Shape["shapes.service"]
        P_Sketch["extras.sketch"]
        P_Font["font.fontFamily"]
    end

    subgraph "mxGraph XML Attribute (Output)"
        XML_Fill["fillColor=#RRGGBB"]
        XML_Shape["rounded=1;whiteSpace=wrap;..."]
        XML_Sketch["sketch=1"]
        XML_Font["fontFamily=Helvetica"]
    end

    P_Palette --> XML_Fill
    P_Shape --> XML_Shape
    P_Sketch --> XML_Sketch
    P_Font --> XML_Font
```
**Sources:** [styles/built-in/handdrawn.json:26-48](), [styles/schema.json:50-90]()

**Sources:**
- [styles/schema.json:1-112]()
- [SKILL.md:74-90]()
- [styles/built-in/default.json:1-50]()
- [styles/built-in/corporate.json:1-50]()
- [styles/built-in/handdrawn.json:1-50]()

---

# Page: Style Learning & Extraction Pipeline

# Style Learning & Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/style-extraction.md](references/style-extraction.md)

</details>



The "Learn My Style" workflow allows the `drawio-skill` to ingest existing diagrams and extract a reusable **Style Preset**. This pipeline bridges the gap between manual design and AI generation by reverse-engineering visual conventions—such as color palettes, shape vocabularies, and edge routing—into a structured JSON schema.

## Pipeline Architecture

The pipeline follows a dual-path architecture depending on the input format. If a `.drawio` XML file is provided, the system uses a deterministic extraction logic. If a flat image is provided, it utilizes vision-based heuristics.

### High-Level Data Flow

The following diagram illustrates how the `SKILL.md` workflow triggers the extraction logic defined in `references/style-extraction.md`.

**Figure 1: Style Extraction Logic Flow**
```mermaid
graph TD
    User["User Request: 'learn my style'"] --> Trigger["SKILL.md Trigger Detection"]
    Trigger --> InputType{Input Format?}
    
    InputType -- ".drawio / XML" --> XMLExtractor["XML Extraction Path"]
    InputType -- "PNG / JPG" --> VisionExtractor["Image Extraction Path"]
    
    XMLExtractor --> Tokenizer["Style Attribute Tokenizer"]
    Tokenizer --> PaletteAnalysis["Palette Frequency Analysis"]
    PaletteAnalysis --> RoleInference["Shape Precedence Ladder"]
    
    VisionExtractor --> HSLBanding["HSL Hue Banding"]
    HSLBanding --> Quantization["Color Quantization"]
    Quantization --> Silhouette["Silhouette Classification"]
    
    RoleInference --> Candidate["Candidate Preset (JSON)"]
    Silhouette --> Candidate
    
    Candidate --> SampleRender["Sample Rendering (7-node template)"]
    SampleRender --> ApprovalLoop["Approval Loop State Machine"]
    
    ApprovalLoop -- "Approved" --> Save["Save to ~/.drawio-skill/styles/"]
    ApprovalLoop -- "Edit" --> Candidate
    ApprovalLoop -- "Cancel" --> Cleanup["Cleanup Temp Files"]
```
**Sources:** [SKILL.md:74-83](), [references/style-extraction.md:1-4]()

---

## XML Extraction Path

When a `.drawio` file is provided, the pipeline executes a deterministic multi-step extraction process that avoids LLM hallucinations by parsing the underlying mxGraph XML.

### 1. Tokenization & Palette Analysis
The extractor reads every `<mxCell>` where `vertex="1"` and splits the `style` attribute string into a key-value map [references/style-extraction.md:118-119]().
*   **Palette Frequency:** The system identifies `(fillColor, strokeColor)` pairs. It counts occurrences across all vertices and retains the top ≤7 unique pairs to populate the preset palette [references/style-extraction.md:120-121]().
*   **Font Extraction:** It samples `fontFamily` and `fontSize` from the most frequent vertex styles [references/style-extraction.md:17-18]().

### 2. Role Inference via Shape Precedence Ladder
The system maps physical XML shapes to semantic roles (e.g., `database`, `gateway`) using a "Precedence Ladder." The first match in the ladder determines the role [references/style-extraction.md:121-123]().

| Precedence | XML Attribute/Shape | Inferred Semantic Role |
| :--- | :--- | :--- |
| 1 | `cylinder3` | `database` |
| 2 | `rhombus` | `decision` |
| 3 | `swimlane` | `container` |
| 4 | `ellipse` | `gateway` / `actor` |
| 5 | `rounded=1` | `service` |
| 6 | `rounded=0` | `component` |

**Sources:** [references/style-extraction.md:112-127]()

---

## Image Extraction Path (Vision-Based)

If the input is an image (PNG/JPG), the pipeline uses vision-enabled models to classify the style based on visual cues.

*   **HSL Hue Banding:** The system groups colors by HSL ranges to identify the primary and secondary accent colors even if anti-aliasing creates color noise.
*   **Color Quantization:** The palette is reduced to the most prominent hex codes, mapped to the standard 7-slot palette (Primary, Success, Warning, etc.) [references/style-extraction.md:120-121]().
*   **Silhouette Classification:** The agent identifies shape silhouettes to determine if the style is "handdrawn" (sketch mode) or "corporate" (sharp edges) [references/style-extraction.md:18-19]().

**Sources:** [references/style-extraction.md:112-130]()

---

## Sample Rendering & Approval Loop

To ensure the extracted style meets user expectations, the pipeline generates a standardized "Sample Diagram" before finalization.

### The Seven-Node Template
The system renders a 3-row, 7-node diagram that exercises every semantic role defined in the preset [references/style-extraction.md:9-12]().
1.  **Row 1:** `gateway` (Entry point).
2.  **Row 2:** `security`, `service`, `queue`.
3.  **Row 3:** `database`, `external`, `error`.

The template specifically tests `edges.dashedFor` logic: if the preset defines a dashed convention for a specific role (e.g., cross-calls), Edge 15 in the sample will reflect this [references/style-extraction.md:24-27]().

### Approval State Machine
The workflow enters a loop governed by the following states:

| Command | Action |
| :--- | :--- |
| **"save" / "looks good"** | Candidate JSON is written to `~/.drawio-skill/styles/<name>.json`. |
| **"change <field> to <val>"** | The in-memory JSON is updated, and a new sample is rendered. |
| **"cancel"** | Temporary XML and PNG files are deleted; no files are saved. |

**Sources:** [references/style-extraction.md:102-107](), [references/style-extraction.md:112-115]()

---

## Error Handling & Fallbacks

The pipeline is designed to be resilient to environment limitations:

1.  **CLI Missing:** If the `draw.io` CLI is unavailable during the "learn" flow, the system displays the extracted JSON summary and a text-based palette table, allowing the user to "Save anyway" [references/style-extraction.md:108-111]().
2.  **IEND Corruption:** If the sample PNG is exported with the `-e` flag (embedding XML), the system automatically runs the Python repair snippet to fix the truncated IEND chunk, ensuring the image is viewable in the agent's chat interface [SKILL.md:90-91]().
3.  **Ambiguous Roles:** If the XML extraction cannot determine a role for a specific shape, it defaults to the `neutral` palette slot to avoid generation errors [references/style-extraction.md:17-19]().

**Sources:** [SKILL.md:90-91](), [references/style-extraction.md:108-111]()

---

# Page: Agent Platform Integration

# Agent Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [agents/openai.yaml](agents/openai.yaml)

</details>



The `drawio-skill` is designed as a multi-platform utility that adheres to the [Agent Skills](https://agentskills.io) specification. It enables AI coding agents to generate, export, and refine professional diagrams using the `draw.io` ecosystem. By leveraging a single `SKILL.md` definition alongside platform-specific metadata, it maintains feature parity across six major agent environments [README.md:20-31]().

### Platform Interoperability Overview

The integration strategy distinguishes between "Native Skill" platforms (which parse `SKILL.md` directly) and "Codex-style" platforms (which require sidecar configuration). The skill supports proactive triggers and iterative feedback loops regardless of the host platform [README.md:37-53]().

#### System-to-Code Mapping: Integration Architecture

The following diagram illustrates how the `drawio-skill` codebase bridges the gap between different agent platform expectations and the underlying diagram generation logic.

**Agent Platform Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        Agent["AI Agent (Claude/Hermes/Claw)"]
    end

    subgraph "Integration Layer (Code Entity Space)"
        SKILL_MD["SKILL.md (Frontmatter)"]
        OPENAI_YAML["agents/openai.yaml"]
        
        subgraph "Platform Targets"
            CLAUDE["~/.claude/skills/"]
            OPENCODE["~/.config/opencode/skills/"]
            HERMES["~/.hermes/skills/"]
            CLAW["~/.openclaw/skills/"]
        end
    end

    subgraph "Core Logic"
        GEN_LOGIC["Diagram Generation Pipeline"]
    end

    User --> Agent
    Agent --> SKILL_MD
    Agent --> OPENAI_YAML
    
    SKILL_MD --> CLAUDE
    SKILL_MD --> OPENCODE
    SKILL_MD --> HERMES
    SKILL_MD --> CLAW
    
    OPENAI_YAML --> CODEX["OpenAI Codex"]
    
    CLAUDE --> GEN_LOGIC
    OPENCODE --> GEN_LOGIC
    HERMES --> GEN_LOGIC
    CLAW --> GEN_LOGIC
    CODEX --> GEN_LOGIC
```
Sources: [README.md:20-31](), [agents/openai.yaml:1-20]()

---

### Supported Platforms

The skill is compatible with the following environments, each utilizing specific installation paths and metadata namespaces defined within the repository.

| Platform | Integration Method | Configuration File |
| :--- | :--- | :--- |
| **Claude Code** | Native SKILL.md | `SKILL.md` [README.md:26]() |
| **Opencode** | Native SKILL.md | `SKILL.md` [README.md:27]() |
| **OpenClaw / ClawHub** | Metadata Namespace | `SKILL.md` (frontmatter) [README.md:28]() |
| **Hermes Agent** | Metadata Namespace | `SKILL.md` (frontmatter) [README.md:29]() |
| **OpenAI Codex** | Sidecar Configuration | `agents/openai.yaml` [README.md:30]() |

#### 1. Claude Code, Opencode & OpenClaw
These platforms primarily rely on the `SKILL.md` file. The integration includes specialized frontmatter for dependency gating (using `anyBins` to check for `drawio`) and installation hooks. Opencode specifically provides cross-compatibility by reading from Claude Code's default skill directories [README_CN.md:162]().

For detailed installation paths and metadata field definitions (such as `metadata.openclaw` and `metadata.hermes`), see **[Claude Code, Opencode & OpenClaw Integration](#5.1)**.

#### 2. OpenAI Codex & Sidecar Config
OpenAI Codex uses a dedicated sidecar file, `agents/openai.yaml`, to define the tool's interface. This file specifies the `display_name`, `brand_color` (#F08705), and `policy` for implicit invocation [agents/openai.yaml:1-7](). Unlike the markdown-based platforms, this configuration explicitly lists capabilities like "Self-check exported images" and "Browser fallback" to inform the model's tool-use behavior [agents/openai.yaml:13-15]().

For details on the sidecar schema and capability mapping, see **[OpenAI Codex & agents/openai.yaml](#5.2)**.

---

### Cross-Platform Capability Mapping

The following diagram maps high-level platform features to the specific files and configuration blocks that enable them within the `drawio-skill` repository.

**Capability-to-Entity Mapping**
```mermaid
graph LR
    subgraph "Capabilities"
        AUTO_FIX["Self-Check & Auto-Fix"]
        PROACTIVE["Proactive Triggers"]
        EXPORT["CLI Export (PNG/SVG)"]
        FALLBACK["Browser Fallback"]
    end

    subgraph "Code Entities"
        SMD_FM["SKILL.md Frontmatter"]
        SMD_INST["SKILL.md Instructions"]
        OY_CAP["agents/openai.yaml:capabilities"]
        OY_POL["agents/openai.yaml:policy"]
    end

    AUTO_FIX --- SMD_INST
    AUTO_FIX --- OY_CAP
    
    PROACTIVE --- OY_POL
    PROACTIVE --- SMD_FM
    
    EXPORT --- SMD_INST
    EXPORT --- OY_CAP
    
    FALLBACK --- SMD_INST
    FALLBACK --- OY_CAP
```
Sources: [README.md:40-52](), [agents/openai.yaml:6-16]()

### Installation Summary
Installation typically involves cloning the repository into a platform-specific hidden directory (e.g., `~/.claude/skills/` or `~/.hermes/skills/design/`) [README_CN.md:220-226](). The skill then becomes available to the agent, providing it with the `drawio` toolset.

Sources: [README.md:20-31](), [README_CN.md:140-228](), [agents/openai.yaml:1-20]()

---

# Page: Claude Code, Opencode & OpenClaw Integration

# Claude Code, Opencode & OpenClaw Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [SKILL.md](SKILL.md)

</details>



The `drawio-skill` is designed to be a platform-agnostic tool that adheres to the [Agent Skills](https://agentskills.io) specification. This design allows it to integrate seamlessly with multiple AI coding agents by providing a standardized `SKILL.md` file and platform-specific metadata. This page details the installation paths, configuration requirements, and dependency management for supported agent platforms.

## Multi-Platform Support Overview

The skill supports six major platforms, primarily through the native `SKILL.md` format [README.md:20-31](). While the core logic remains consistent across platforms, specific metadata fields in the frontmatter of `SKILL.md` enable advanced features like automated dependency installation and tool gating [SKILL.md:1-9]().

### Integration Metadata
The `SKILL.md` frontmatter contains specialized objects for different agent ecosystems:
*   **`metadata.openclaw`**: Defines OS compatibility (`darwin`, `linux`, `win32`), required binaries (`anyBins`), and a Homebrew install hook for automated setup [SKILL.md:8]().
*   **`metadata.hermes`**: Provides categorization, tags for discovery, and explicit tool requirements for the Hermes Agent ecosystem [SKILL.md:8]().

## Installation Paths and Configuration

Each agent platform looks for skills in specific directory structures. Users can install the skill globally (user-level) or locally (project-level) [README_CN.md:220-228]().

### Path Summary Table

| Platform | Global/User Path | Project/Local Path |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude/skills/drawio-skill/` | `.claude/skills/drawio-skill/` |
| **Opencode** | `~/.config/opencode/skills/drawio-skill/` | `.opencode/skills/drawio-skill/` |
| **OpenClaw** | `~/.openclaw/skills/drawio-skill/` | `skills/drawio-skill/` |
| **Hermes Agent** | `~/.hermes/skills/design/drawio-skill/` | Via `external_dirs` in `config.yaml` |
| **OpenAI Codex** | `~/.agents/skills/drawio-skill/` | `.agents/skills/drawio-skill/` |

**Note on Opencode:** Opencode is designed to be cross-compatible; it automatically reads skills located in Claude Code's directories (`~/.claude/skills/`) to avoid redundant installations [README_CN.md:162-163]().

**Sources:** [README_CN.md:220-228](), [README_CN.md:142-200](), [SKILL.md:8]().

## Dependency Detection & Automated Setup

The skill relies on the `draw.io` desktop CLI for exporting diagrams. Integration platforms use the metadata to verify this dependency before execution.

### `anyBins` Detection
For OpenClaw and ClawHub, the `metadata.openclaw.requires.anyBins` field specifies that the environment must have either `draw.io` or `drawio` available in the system `PATH` [SKILL.md:8](). The skill's runtime logic also performs a manual check by running `draw.io --version` as the first step of the workflow [SKILL.md:84]().

### Homebrew Install Hook
On macOS (`darwin`), the skill provides an automated installation path via Homebrew. This is defined in the `install` array within the `openclaw` metadata:
*   **Kind**: `brew`
*   **Formula**: `drawio`
*   **Label**: "Install draw.io via Homebrew" [SKILL.md:8]().

### Data Flow: Skill Registration and Dependency Check

The following diagram illustrates how an Agent Platform (like OpenClaw) processes the `SKILL.md` to prepare the environment.

**Skill Initialization and Gating**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request: 'Draw a diagram'"]
    end

    subgraph "Code Entity Space"
        SKILL_MD["SKILL.md Frontmatter"]
        OpenClaw_Meta["metadata.openclaw"]
        AnyBins["anyBins: ['draw.io', 'drawio']"]
        BrewHook["brew install --cask drawio"]
        RuntimeCheck["Step 1: Check deps (draw.io --version)"]
    end

    User --> SKILL_MD
    SKILL_MD --> OpenClaw_Meta
    OpenClaw_Meta --> AnyBins
    AnyBins -- "Missing?" --> BrewHook
    BrewHook --> RuntimeCheck
    AnyBins -- "Found" --> RuntimeCheck
    RuntimeCheck -- "Success" --> Workflow["Step 2: Plan & Generate"]
```
**Sources:** [SKILL.md:1-9](), [SKILL.md:84](), [README.md:108-113]().

## Platform-Specific Integration Details

### Claude Code & Opencode
These platforms use the "Pure SKILL.md" approach. They parse the `SKILL.md` file directly to understand the tool's capabilities, triggers, and usage instructions [README.md:59-60](). The skill includes an auto-update mechanism (Step 0) that runs `git pull` in the skill directory every 24 hours to ensure the agent is using the latest version of the logic [SKILL.md:66-72]().

### OpenClaw & ClawHub
Integration is managed via the `clawhub` CLI. The skill is indexed as `drawio-pro-skill`. When installed via `clawhub install`, the platform uses the `metadata.openclaw` fields to ensure the host OS is supported and the required binaries are present [README_CN.md:167-169](), [SKILL.md:8]().

### Hermes Agent
Hermes utilizes the `metadata.hermes` field for categorization. By placing the skill in the `design` category, it allows the agent to gate the tool's usage based on the task context [SKILL.md:8](), [README_CN.md:180-182]().

### Integration Logic Flow

This diagram maps the platform-specific metadata to the internal execution flow of the skill.

**Metadata to Execution Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Discovery["Agent Discovery & Tool Gating"]
    end

    subgraph "Code Entity Space"
        SKILL_FILE["SKILL.md"]
        HERMES_TAGS["metadata.hermes.tags"]
        OPENCLAW_OS["metadata.openclaw.os"]
        ANYBINS["metadata.openclaw.requires.anyBins"]
        VER_CHECK["draw.io --version"]
    end

    Discovery --> HERMES_TAGS
    Discovery --> OPENCLAW_OS
    OPENCLAW_OS --> SKILL_FILE
    SKILL_FILE --> ANYBINS
    ANYBINS --> VER_CHECK
```
**Sources:** [SKILL.md:1-9](), [SKILL.md:84](), [README_CN.md:22-31]().

## Comparison of Integration Methods

| Feature | SKILL.md (Claude/Opencode) | metadata.openclaw | metadata.hermes | agents/openai.yaml |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Use** | Core Logic & Workflow | Dependency & OS Gating | Categorization & Tags | Codex Support |
| **Update Mechanism** | `git pull` (Step 0) | Platform Managed | Platform Managed | Manual |
| **Dependency Gating** | Runtime check (Step 1) | Pre-execution check | Tool Gating | Pre-execution |

**Sources:** [SKILL.md:1-9](), [SKILL.md:66-72](), [README.md:24-31]().

---

# Page: OpenAI Codex & agents/openai.yaml

# OpenAI Codex & agents/openai.yaml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_CN.md](README_CN.md)
- [agents/openai.yaml](agents/openai.yaml)

</details>



This page details the integration of `drawio-skill` with the OpenAI Codex platform. Unlike other agent platforms that rely exclusively on the `SKILL.md` file for tool definition, OpenAI Codex utilizes a sidecar configuration file located at `agents/openai.yaml` to define the agent's interface, behavior policies, and specific capabilities.

## Sidecar Configuration Overview

The `agents/openai.yaml` file serves as a manifest that informs the OpenAI Codex environment how to present the skill to the user and under what conditions it should be activated. This file is critical for ensuring the skill appears with the correct branding and adheres to the expected invocation logic.

### Interface and Branding
The `interface` section defines the visual identity of the skill within the Codex UI.

| Field | Value | Description |
| :--- | :--- | :--- |
| `display_name` | `"Draw.io Diagrams"` | The name shown in the agent's tool palette [agents/openai.yaml:2-2](). |
| `brand_color` | `"#F08705"` | The signature orange color associated with draw.io, used for UI highlights [agents/openai.yaml:4-4](). |
| `short_description` | `"...export to PNG/SVG/PDF/JPG..."` | A concise summary of the skill's primary utility [agents/openai.yaml:3-3](). |

### Execution Policy
The `policy` section governs how the agent decides to use the tool.
*   **`allow_implicit_invocation: true`**: This enables the agent to proactively suggest or generate a diagram when it detects a complex system description, even if the user hasn't explicitly asked for a drawing [agents/openai.yaml:7-7](). This aligns with the "Proactive Trigger" logic defined in the core workflow [README_CN.md:16-16]().

**Sources:** [agents/openai.yaml:1-8](), [README_CN.md:16-16]()

---

## Capabilities and Prerequisites

The `capabilities` list in `openai.yaml` acts as a high-level feature set that the Codex agent uses to understand its own "knowledge" regarding diagramming.

### Capability Mapping
The following capabilities are explicitly declared to the OpenAI model:
1.  **XML Generation**: Converting natural language to `.drawio` XML [agents/openai.yaml:10-10]().
2.  **CLI Export**: Utilizing the local `drawio` binary for high-fidelity exports [agents/openai.yaml:11-11]().
3.  **Preset Application**: Access to the 6 specialized layout engines (ERD, UML, Sequence, etc.) [agents/openai.yaml:12-12]().
4.  **Self-Check Loop**: The ability to inspect exported images and perform auto-fixes [agents/openai.yaml:13-13]().
5.  **Browser Fallback**: Generating `diagrams.net` URLs when local dependencies are missing [agents/openai.yaml:15-15]().

### Technical Prerequisites
Codex requires the `draw.io` desktop application to be installed on the host machine (macOS, Linux, or Windows) to perform the export and self-check functions [agents/openai.yaml:19-19]().

**Sources:** [agents/openai.yaml:9-20]()

---

## Integration Architecture

The following diagram illustrates how the `agents/openai.yaml` configuration bridges the gap between the OpenAI Codex Natural Language Space and the local Code Entity Space.

### Logic Flow: Configuration to Execution
This diagram shows how the `interface` and `policy` definitions lead to the execution of specific logic within the `SKILL.md` framework.

```mermaid
graph TD
    subgraph "Natural Language Space (Codex UI)"
        A["UI Display Name: 'Draw.io Diagrams'"]
        B["Policy: allow_implicit_invocation"]
    end

    subgraph "Code Entity Space (SKILL.md / agents/)"
        C["agents/openai.yaml"]
        D["SKILL.md: ## Trigger Detection"]
        E["SKILL.md: ## Export Pipeline"]
    end

    A --> C
    B --> C
    C -- "Informs" --> D
    D -- "Executes" --> E
```
**Sources:** [agents/openai.yaml:1-8](), [README_CN.md:220-226]()

---

## Comparison with SKILL.md-based Integration

For platforms like Claude Code or Opencode, the agent parses `SKILL.md` directly to identify tools. For OpenAI Codex, the `agents/openai.yaml` provides a structured metadata layer that wraps the `SKILL.md` logic.

| Feature | Claude/Opencode (SKILL.md) | OpenAI Codex (openai.yaml) |
| :--- | :--- | :--- |
| **Tool Definition** | Parsed from Markdown headers/code blocks | Explicitly listed in `capabilities` [agents/openai.yaml:9-16]() |
| **Metadata** | `metadata.openclaw` / `metadata.hermes` | `interface` / `policy` blocks [agents/openai.yaml:1-7]() |
| **Triggering** | Defined in "Rules" section of SKILL.md | `allow_implicit_invocation` flag [agents/openai.yaml:7-7]() |
| **Dependencies** | `anyBins` in frontmatter | `prerequisites` list [agents/openai.yaml:18-20]() |

### Data Flow: Codex Platform Integration
This diagram traces the data flow from the Codex configuration file to the underlying system tools.

```mermaid
graph LR
    subgraph "Codex Manifest"
        YAML["agents/openai.yaml"]
    end

    subgraph "Local Execution Environment"
        CLI["draw.io Desktop CLI"]
        BROWSER["diagrams.net (Fallback)"]
    end

    subgraph "Skill Logic"
        XML["XML Generation"]
        CHECK["Self-Check Loop"]
    end

    YAML -- "Defines Capabilities" --> XML
    XML -- "Calls" --> CLI
    CLI -- "Feeds" --> CHECK
    YAML -- "Enables Fallback" --> BROWSER
```
**Sources:** [agents/openai.yaml:9-16](), [README_CN.md:37-53]()

---

## Installation for OpenAI Codex

To install the skill for OpenAI Codex, the repository must be cloned into specific agent-accessible directories.

### Path Configuration
*   **User-level**: `~/.agents/skills/drawio-skill` [README_CN.md:196-196]()
*   **Project-level**: `.agents/skills/drawio-skill` [README_CN.md:199-199]()

Once cloned, the Codex agent automatically detects the `agents/openai.yaml` file and registers the "Draw.io Diagrams" tool based on the manifest instructions.

**Sources:** [README_CN.md:193-201](), [README_CN.md:226-226]()

---

# Page: Reference Assets & Examples

# Reference Assets & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/microservices-example.png](assets/microservices-example.png)
- [assets/workflow-cn.drawio](assets/workflow-cn.drawio)
- [assets/workflow-cn.png](assets/workflow-cn.png)
- [assets/workflow.drawio](assets/workflow.drawio)
- [assets/workflow.png](assets/workflow.png)
- [docs/issue-8/microservices.drawio](docs/issue-8/microservices.drawio)
- [docs/issue-8/microservices.drawio.png](docs/issue-8/microservices.drawio.png)

</details>



This page provides an overview of the visual assets and reference diagrams shipped with the `drawio-skill` repository. These assets serve as the gold standard for the skill's generation capabilities, providing a benchmark for layout logic, style application, and multi-language support.

The repository includes both technical workflow diagrams explaining the skill's internal logic and a gallery of demo diagrams covering various domains like architecture, databases, and machine learning.

## Skill Pipeline Workflow

The core logic of the `drawio-skill` generation and refinement process is documented through a set of workflow diagrams located in the `assets/` directory. These diagrams illustrate the iterative nature of the skill, including dependency checks, XML generation, and the vision-based self-check loop.

*   **English Workflow**: `assets/workflow.drawio` and its rendered counterpart `assets/workflow.png` [assets/workflow.drawio:1-121]().
*   **Chinese Workflow**: `assets/workflow-cn.drawio` and `assets/workflow-cn.png` [assets/workflow-cn.drawio:1-121]().

### Workflow Logic Overview
The following diagram maps the high-level Natural Language steps to the technical pipeline execution.

**System Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Start["User Request"]
        NL_Plan["Plan Diagram"]
        NL_Check["Quality Review"]
    end

    subgraph "Code Entity Space"
        Step1["1. Check deps"]
        Step3["3. Generate .drawio XML"]
        Step5["5. Self-check & auto-fix"]
        Step7["7. Final export"]
    end

    NL_Start --> Step1
    Step1 --> Step3
    Step3 --> Step5
    Step5 -- "Visual Defects Found" --> Step3
    Step5 -- "Passed" --> Step7
    Step7 --> NL_Check
```
Sources: [assets/workflow.drawio:9-67](), [SKILL.md:65-105]()

For a detailed breakdown of each step in the pipeline, see [Workflow Diagrams](#6.1).

## Demo Diagram Gallery

The `assets/` directory contains a comprehensive collection of example diagrams. These serve as test cases for the `mxGraph` XML generation engine and as reference outputs for users. These examples demonstrate the skill's ability to handle different topologies and semantic shape requirements.

### Featured Example: Microservices Architecture
The microservices example demonstrates the use of tiered layouts, specialized shapes (cylinders for databases), and labeled orthogonal connectors.

*   **Source**: `docs/issue-8/microservices.drawio` [docs/issue-8/microservices.drawio:1-57]()
*   **Output**: `docs/issue-8/microservices.drawio.png` [docs/issue-8/microservices.drawio.png:1-26]()

**Microservices Entity Mapping**
```mermaid
graph LR
    subgraph "Diagram Elements"
        ID2["mxCell id='2' (API Gateway)"]
        ID6["mxCell id='6' (PostgreSQL)"]
        ID7["mxCell id='7' (RabbitMQ)"]
    end

    subgraph "Visual Attributes"
        StyleGW["fillColor=#ffe6cc"]
        StyleDB["shape=cylinder3"]
        StyleMQ["fillColor=#fff2cc"]
    end

    ID2 --> StyleGW
    ID6 --> StyleDB
    ID7 --> StyleMQ
```
Sources: [docs/issue-8/microservices.drawio:8-25](), [assets/microservices-example.png:1-23]()

### Available Demo Types
The gallery includes several preset-specific examples:
*   **Architecture**: Layered, Star, Ring, and Microservices patterns.
*   **Software Design**: UML Class and Sequence diagrams.
*   **Data & ML**: Entity Relationship Diagrams (ERD) and Deep Learning/Neural Network architectures.

For the full visual gallery and technical details on each example, see [Demo Diagram Gallery](#6.2).

## Related Pages
* [Core Workflow](#2) — Detailed explanation of the pipeline shown in the workflow assets.
* [Diagram Type Presets](#3) — How the skill selects styles for the various demo types.
* [Style Preset System](#4) — Technical details on the color palettes and shape vocabularies used in these examples.

Sources: [assets/workflow.drawio:1-121](), [docs/issue-8/microservices.drawio:1-57](), [assets/microservices-example.png:1-23]()

---

# Page: Workflow Diagrams

# Workflow Diagrams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/workflow-cn.drawio](assets/workflow-cn.drawio)
- [assets/workflow-cn.png](assets/workflow-cn.png)
- [assets/workflow.drawio](assets/workflow.drawio)
- [assets/workflow.png](assets/workflow.png)

</details>



This page details the technical implementation and visual logic of the workflow diagrams located in the `assets/` directory. These diagrams serve as the primary technical reference for the skill's generation pipeline, illustrating the transition from natural language input to a finalized, verified diagram.

## Purpose and Scope

The `workflow.drawio` (and its exported `workflow.png`) illustrates the end-to-end execution flow of the `drawio-skill`. It covers the sequential stages from dependency validation to the vision-based self-check loop. The repository includes Chinese-language counterparts (`workflow-cn.drawio` / `workflow-cn.png`) to support localized documentation for global users [README.md:3-3]().

These diagrams are used within the documentation to provide a mental model for how the skill handles iterative refinement and the safety valves integrated into the agent workflow [README.md:95-99]().

## Pipeline Architecture

The generation pipeline is a state-machine-like sequence that bridges the gap between the LLM's "Natural Language Space" and the "Code Entity Space" of the `mxGraph` XML schema.

### End-to-End Execution Flow

The following diagram maps the logical steps described in the workflow assets to the internal processes defined in the skill's core logic.

**Diagram: End-to-End Generation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Description"]
        Feedback["User Feedback Loop"]
    end

    subgraph "Code Entity Space"
        CheckDeps["1. Check Dependencies"]
        Plan["2. Plan Diagram Layout"]
        GenXML["3. Generate mxGraph XML"]
        ExportDraft["4. Export Draft PNG"]
        SelfCheck["5. Self-Check & Auto-Fix"]
        ShowUser["6. Show Image to User"]
        FinalExport["7. Final Export & Embed"]
    end

    Input --> CheckDeps
    CheckDeps --> Plan
    Plan --> GenXML
    GenXML --> ExportDraft
    ExportDraft --> SelfCheck
    SelfCheck -- "Vision Feedback (Max 2 Rounds)" --> GenXML
    SelfCheck --> ShowUser
    ShowUser --> Feedback
    Feedback -- "Edit XML (Max 5 Rounds)" --> GenXML
    Feedback -- "Approved" --> FinalExport
```
Sources: [assets/workflow.drawio:9-67](), [README.md:79-81]()

### Key Pipeline Stages

| Stage | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Check Deps** | Validates the presence of the `draw.io` desktop CLI. | Uses `anyBins` to check for `drawio` or path-specific binaries [README.md:103-125](). |
| **Plan Diagram** | Resolves the active style preset and layout strategy. | Applies rules from one of 6 presets (ERD, UML, etc.) [README.md:88-93](). |
| **Generate XML** | Constructs the `.drawio` XML using `mxGraph` schema. | Requires root cells `id=0` and `id=1` [assets/workflow.drawio:5-7](). |
| **Self-Check** | Vision-based QA of the exported draft. | Detects 6 issue types like overlapping shapes or clipped labels [README.md:40-41](). |
| **User Review** | 5-round loop for manual refinement. | Supports targeted XML edits based on user prompts [assets/workflow.drawio:49-57](). |

## Visual Representation in Assets

The `assets/` directory contains both the source XML and the rendered artifacts for these workflows.

### English Workflow (`workflow.drawio`)
This file defines the standard sequence of operations. It uses semantic coloring to distinguish between different types of operations:
*   **Blue (`#dae8fc`)**: Standard generation steps (Plan, Generate, Export) [assets/workflow.drawio:15-31]().
*   **Purple (`#e1d5e7`)**: Automated quality assurance (Self-check) [assets/workflow.drawio:35-37]().
*   **Orange (`#ffe6cc`)**: Iterative feedback loop steps [assets/workflow.drawio:50-57]().
*   **Green (`#d5e8d4`)**: Terminal states (Start, Final Export, Done) [assets/workflow.drawio:10-12](), [assets/workflow.drawio:60-66]().

### Chinese Workflow (`workflow-cn.drawio`)
A localized version of the workflow that mirrors the structure and logic of the English version, ensuring that users in different locales can understand the internal pipeline [assets/workflow-cn.drawio:1-120]().

## Implementation of the Review Loop

The workflow diagrams highlight the "Self-Check" and "User Feedback" loops, which are critical for achieving professional-grade output.

**Diagram: Feedback and Iteration Logic**
```mermaid
sequenceDiagram
    participant Agent as AI Agent (SKILL.md)
    participant CLI as draw.io Desktop CLI
    participant Vision as Vision Self-Check

    Agent->>Agent: Plan & Generate XML
    Agent->>CLI: Export Draft PNG
    CLI-->>Agent: PNG Data
    Agent->>Vision: Analyze PNG
    Note over Vision: Check for overlaps,<br/>clipped labels, etc.
    Vision-->>Agent: Defect List
    Agent->>Agent: Auto-fix XML (Round 1-2)
    Agent->>User: Display Final Draft
    User-->>Agent: "Change colors to Corporate"
    Agent->>Agent: Update XML (Round 1-5)
```
Sources: [README.md:79-81](), [assets/workflow.drawio:35-57]()

## Usage in Documentation

These diagrams are utilized in the following ways:
1.  **README Integration**: The `workflow.png` is embedded in the main `README.md` to provide immediate context to new users [README.md:97-99]().
2.  **Self-Documentation**: The `.drawio` files themselves serve as examples of the skill's ability to generate complex, styled flowcharts with specific color palettes and orthogonal edge routing [assets/workflow.drawio:70-115]().
3.  **Verification**: Developers use these diagrams to verify that the export pipeline (including CLI flags and PNG embedding) is functioning correctly across different operating systems.

Sources: [README.md:1-18](), [assets/workflow.drawio:1-121]()

---

# Page: Demo Diagram Gallery

# Demo Diagram Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/demo-erd.drawio](assets/demo-erd.drawio)
- [assets/demo-layered-cn.drawio](assets/demo-layered-cn.drawio)
- [assets/demo-layered-cn.png](assets/demo-layered-cn.png)
- [assets/demo-layered.drawio](assets/demo-layered.drawio)
- [assets/demo-layered.png](assets/demo-layered.png)
- [assets/demo-ml.drawio](assets/demo-ml.drawio)
- [assets/demo-ring-cn.drawio](assets/demo-ring-cn.drawio)
- [assets/demo-ring-cn.png](assets/demo-ring-cn.png)
- [assets/demo-ring.drawio](assets/demo-ring.drawio)
- [assets/demo-ring.png](assets/demo-ring.png)
- [assets/demo-sequence.drawio](assets/demo-sequence.drawio)
- [assets/demo-star-cn.drawio](assets/demo-star-cn.drawio)
- [assets/demo-star-cn.png](assets/demo-star-cn.png)
- [assets/demo-star.drawio](assets/demo-star.drawio)
- [assets/demo-star.png](assets/demo-star.png)
- [assets/demo-uml-class.drawio](assets/demo-uml-class.drawio)
- [assets/microservices-example.drawio](assets/microservices-example.drawio)
- [assets/microservices-example.png](assets/microservices-example.png)
- [docs/issue-8/microservices.drawio](docs/issue-8/microservices.drawio)
- [docs/issue-8/microservices.drawio.png](docs/issue-8/microservices.drawio.png)

</details>



This page showcases the reference diagram assets shipped with `drawio-skill`. These files serve as the "Gold Standard" for the skill's output, providing both a benchmark for visual quality and a suite of test cases for the export pipeline.

The gallery includes a variety of architectural patterns, database schemas, and specialized technical diagrams, along with Chinese-locale (`-cn`) variants to demonstrate multi-language support.

## Architecture & Topology Patterns

The skill is optimized for common infrastructure patterns. These demos illustrate the use of tier-based swimlanes, orthogonal routing, and semantic color coding.

### Layered Architecture
Demonstrates a 4-tier stack (Client, Gateway, Service, Data) with structured corridors for cross-service communication.
*   **Files**: `assets/demo-layered.drawio` [assets/demo-layered.drawio:1-113](), `assets/demo-layered.png` [assets/demo-layered.png:1-25]()
*   **Key Feature**: Uses the `orthogonalEdgeStyle` [assets/demo-layered.drawio:50-50]() to maintain clean, non-overlapping paths between tiers.

### Microservices Ecosystem
A complex web of services interacting via REST and Message Brokers (Kafka/RabbitMQ).
*   **Files**: `assets/microservices-example.drawio` [assets/microservices-example.drawio:1-105](), `docs/issue-8/microservices.drawio` [docs/issue-8/microservices.drawio:1-57]()
*   **Implementation**: Utilizes `shape=cylinder3` [assets/microservices-example.drawio:65-65]() for databases and distinct fill colors for different service roles.

### Star & Ring Topologies
*   **Star**: Central hub (e.g., an Enterprise Service Bus or Load Balancer) connecting to peripheral nodes.
*   **Ring**: Sequential data flow or token-passing networks.
*   **Locale Support**: Includes variants like `assets/demo-star-cn.drawio` and `assets/demo-ring-cn.drawio` to verify font rendering for non-ASCII characters.

## Specialized Technical Diagrams

Beyond general architecture, the skill provides presets for specific engineering disciplines.

### Entity Relationship Diagram (ERD)
Designed for database schema modeling using table-based shapes and crow's foot notation (simulated via `ERmandOne` arrows).
*   **Files**: `assets/demo-erd.drawio` [assets/demo-erd.drawio:1-85]()
*   **Data Flow**:
    *   `Users` table [assets/demo-erd.drawio:10-10]() acts as the primary entity.
    *   `Posts` and `Comments` link back via `user_id FK` [assets/demo-erd.drawio:39-39]().
*   **Code Entity Association**:
    *   `shape=table`: Root container for the entity.
    *   `shape=tableRow`: Individual columns/attributes [assets/demo-erd.drawio:13-13]().

### UML Class Diagram
Standardized representation of Object-Oriented structures.
*   **Files**: `assets/demo-uml-class.drawio` [assets/demo-uml-class.drawio:1-65]()
*   **Structure**: Uses `swimlane` shapes with internal dividers (`shape=line`) to separate attributes from methods [assets/demo-uml-class.drawio:10-21]().

### Sequence Diagram
Captures temporal logic and message passing between lifelines.
*   **Files**: `assets/demo-sequence.drawio` [assets/demo-sequence.drawio:1-117]()
*   **Logic**: Illustrates a login flow from `Client` [assets/demo-sequence.drawio:10-10]() through `API Gateway` [assets/demo-sequence.drawio:15-15]() to `Auth Service` [assets/demo-sequence.drawio:20-20]().

### Machine Learning (ML) Architecture
Academic-grade neural network visualizations.
*   **Files**: `assets/demo-ml.drawio` [assets/demo-ml.drawio:1-91]()
*   **Details**: Includes tensor shape annotations like `(B, 3, 224, 224)` [assets/demo-ml.drawio:10-10]() and layer-specific color coding (e.g., blue for Conv2D, orange for Fully Connected).

## Technical Implementation & Data Flow

The following diagram bridges the gap between the natural language request for these diagrams and the underlying `mxGraph` XML generation logic.

### System Entity Mapping: Request to XML

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User: 'Draw a microservices architecture'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        Trigger["Trigger Detection"]
        Preset["Preset Resolution"]
        XMLGen["XML Generation (mxGraph)"]
    end

    subgraph "Asset Space (assets/)"
        DemoFile["microservices-example.drawio"]
        Rendered["microservices-example.png"]
    end

    UserReq --> Trigger
    Trigger --> Preset
    Preset -- "Uses rules from" --> XMLGen
    XMLGen -- "Matches structure of" --> DemoFile
    DemoFile -- "Exported to" --> Rendered
```

**Sources**: [assets/microservices-example.drawio:1-105](), [docs/issue-8/microservices.drawio:1-57]()

### Asset Processing Pipeline

This diagram shows how the demo assets are used to verify the `drawio` CLI export pipeline.

```mermaid
graph LR
    subgraph "Input"
        RAW_XML["demo-layered.drawio"]
    end

    subgraph "Processing (Export Pipeline)"
        CLI["draw.io CLI"]
        XVFB["xvfb-run (Headless Linux)"]
        PNG_FIX["IEND Chunk Repair (Python)"]
    end

    subgraph "Output"
        FINAL_PNG["demo-layered.png"]
    end

    RAW_XML --> CLI
    CLI --> XVFB
    XVFB --> PNG_FIX
    PNG_FIX --> FINAL_PNG
```

**Sources**: [assets/demo-layered.drawio:1-113](), [assets/demo-layered.png:1-25]()

## Reference Tables

### Demo Asset Metadata

| Diagram Type | File Path | Key XML Elements | Purpose |
| :--- | :--- | :--- | :--- |
| **Microservices** | `assets/microservices-example.drawio` | `swimlane`, `cylinder3` | Multi-tier service orchestration. |
| **ERD** | `assets/demo-erd.drawio` | `shape=table`, `ERmandOne` | Database schema modeling. |
| **Sequence** | `assets/demo-sequence.drawio` | `shape=umlLifeline`, `dashed=1` | Temporal logic & API flows. |
| **ML** | `assets/demo-ml.drawio` | `rounded=1`, tensor labels | Neural network visualization. |
| **UML** | `assets/demo-uml-class.drawio` | `swimlane`, `startSize` | Class hierarchies & inheritance. |

**Sources**: [assets/microservices-example.drawio:1-105](), [assets/demo-erd.drawio:1-85](), [assets/demo-sequence.drawio:1-117](), [assets/demo-ml.drawio:1-91](), [assets/demo-uml-class.drawio:1-65]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [docs/index.html](docs/index.html)
- [references/style-extraction.md](references/style-extraction.md)
- [styles/built-in/corporate.json](styles/built-in/corporate.json)
- [styles/built-in/default.json](styles/built-in/default.json)
- [styles/built-in/handdrawn.json](styles/built-in/handdrawn.json)
- [styles/schema.json](styles/schema.json)

</details>



This page provides definitions for the technical terms, internal concepts, and domain-specific jargon used within the `drawio-skill` codebase. It serves as a reference for engineers to understand the mapping between natural language requirements and the underlying implementation.

## Core Concepts

### mxGraph XML
The underlying XML schema used by draw.io (and diagrams.net). The skill generates these files directly to represent diagrams as collections of cells (vertices and edges) [SKILL.md:15-16]().
*   **Vertex:** A shape or container in the diagram (e.g., a rectangle, cylinder, or swimlane) [references/style-extraction.md:118-120]().
*   **Edge:** A connector between two vertices [references/style-extraction.md:118-120]().
*   **Cell ID:** Unique identifiers within the XML; `id="0"` is the document root and `id="1"` is the default parent layer [references/style-extraction.md:39-40]().

### Style Preset
A JSON-based configuration that defines the visual "brand" of a diagram. It includes color palettes, shape mappings for semantic roles, font settings, and edge styles [styles/schema.json:6-8]().
*   **Active Preset:** The specific style (e.g., `corporate`, `handdrawn`) resolved at the start of the workflow based on user intent or defaults [SKILL.md:74-80]().
*   **Semantic Role:** A functional label (e.g., `database`, `gateway`, `service`) mapped to specific colors and shapes in a preset [styles/schema.json:37-49]().

### Self-Check Loop
An automated quality assurance cycle where the agent uses vision capabilities to inspect a rendered PNG for visual defects (like overlapping shapes or clipped text) and applies XML fixes before showing the result to the user [SKILL.md:92-95]().

---

## Technical Terms & Jargon

| Term | Definition | Implementation Detail |
| :--- | :--- | :--- |
| **IEND Repair** | A post-processing step to fix corrupt PNGs. | draw.io CLI truncates 8 bytes from the IEND chunk when using `-e`; the skill manually appends them [SKILL.md:90-91](). |
| **Embedded XML** | Storing the editable diagram source inside an export. | Enabled via the `-e` (or `--embed-diagram`) flag in the draw.io CLI [SKILL.md:19-20](). |
| **Flow Animation** | Moving "marching ants" on connectors. | Implemented by adding `flowAnimation=1` to the edge style string [README.md:10-11](). |
| **Browser Fallback** | A URL-based alternative to local export. | Generates a `viewer.diagrams.net` URL with Raw Deflate + Base64 encoded XML [README.md:13-14](). |
| **Hub-Center Strategy** | A layout pattern for star topologies. | Places a central component (hub) in the middle with spoke components distributed around it [SKILL.md:88-89](). |
| **Tensor Annotation** | Specialized ML labeling. | Format `(B, C, H, W)` used in the ML/Deep Learning preset for neural network layers [README.md:11-12](). |

**Sources:** [SKILL.md:15-20](), [SKILL.md:88-91](), [README.md:10-14]().

---

## Code Entity Space Mapping

The following diagrams bridge the gap between high-level concepts and specific code entities found in the repository.

### Diagram 1: Style Resolution & Extraction Flow
This diagram shows how the system moves from a user request to a concrete `style` object.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User: 'Draw in corporate style'"]
        LearnReq["User: 'Learn style from file.drawio'"]
    end

    subgraph "Code Entity Space (Logic)"
        SKILL["SKILL.md (Workflow Step 0.5)"]
        Extractor["references/style-extraction.md"]
        Schema["styles/schema.json"]
    end

    subgraph "Data Entities (Storage)"
        BuiltIn["styles/built-in/*.json"]
        UserStyles["~/.drawio-skill/styles/*.json"]
    end

    UserReq -->|"Match Name"| SKILL
    LearnReq -->|"Trigger"| Extractor
    SKILL -->|"Lookup"| BuiltIn
    SKILL -->|"Lookup"| UserStyles
    Extractor -->|"Validate"| Schema
    Extractor -->|"Save"| UserStyles
    BuiltIn -.->|"Implements"| Schema
```
**Sources:** [SKILL.md:74-83](), [references/style-extraction.md:1-3](), [styles/schema.json:1-10]().

### Diagram 2: XML Generation & Export Pipeline
This diagram tracks the transformation of data from abstract plan to final file.

```mermaid
graph LR
    subgraph "Logical Steps"
        Plan["Step 2: Plan"]
        Gen["Step 3: Generate XML"]
        Draft["Step 4: Export Draft"]
        Fix["Step 5: Self-Check"]
        Final["Step 7: Final Export"]
    end

    subgraph "Code Entities & Files"
        MXFILE["mxfile (XML Structure)"]
        CLI["draw.io CLI executable"]
        Repair["IEND Repair Snippet"]
        PNG["output.png"]
        EMBED_PNG["output.drawio.png"]
    end

    Plan --> Gen
    Gen -->|"Writes"| MXFILE
    MXFILE -->|"CLI -x (no -e)"| Draft
    Draft -->|"Produces"| PNG
    PNG -->|"Vision API"| Fix
    Fix -->|"Edits"| MXFILE
    MXFILE -->|"CLI -x -e"| Final
    Final -->|"Produces"| EMBED_PNG
    EMBED_PNG --> Repair
```
**Sources:** [SKILL.md:84-91](), [references/style-extraction.md:33-40]().

---

## Abbreviations

*   **CLI**: Command Line Interface (specifically the `draw.io` or `drawio` binary) [SKILL.md:34-35]().
*   **ERD**: Entity Relationship Diagram [SKILL.md:59-60]().
*   **ML/DL**: Machine Learning / Deep Learning [SKILL.md:59-60]().
*   **LR / TB**: Left-to-Right / Top-to-Bottom (Layout orientations) [SKILL.md:85-86]().
*   **UML**: Unified Modeling Language [SKILL.md:59-60]().

**Sources:** [SKILL.md:34-60]().