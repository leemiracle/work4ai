<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/OmniParser · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imgs/gradioicon.png](imgs/gradioicon.png)
- [imgs/omniboxicon.png](imgs/omniboxicon.png)
- [imgs/omniparsericon.png](imgs/omniparsericon.png)
- [omnitool/readme.md](omnitool/readme.md)

</details>



OmniParser is a pure vision-based GUI parsing system that transforms user interface screenshots into structured, easily interpretable elements (`[README.md:1-1]()`). This document provides a comprehensive technical introduction to the OmniParser repository, explaining its purpose, core architecture, and the OmniTool autonomous agent system (`[README.md:13-13]()`, `[omnitool/readme.md:3-6]()`).

The repository is divided into two primary subsystems:
1. **OmniParser Core** (`[README.md:13-13]()`) - A vision-based system that processes UI screenshots to locate, bound, and caption interactive elements.
2. **OmniTool Agent System** (`[omnitool/readme.md:3-11]()`) - An end-to-end framework that couples OmniParser with a Docker-based Windows 11 VM (`OmniBox`) and Vision-Language Models (VLMs) to execute complex, multi-step computer tasks.

Sources: `[README.md:1-1]()`, `[README.md:13-13]`, `[omnitool/readme.md:3-11]()`

## Purpose and Scope

OmniParser addresses the limitation of pure vision models in accurately grounding actions onto precise UI coordinates (`[README.md:13-13]()`). By parsing screenshots into bounding boxes with functional descriptions and OCR text, OmniParser enables models like GPT-4o, Claude 3.5 Sonnet, DeepSeek-R1, and Qwen-2.5VL to reliably interact with user interfaces (`[omnitool/readme.md:9-11]()`). 

The scope of the OmniTool system encompasses the `omniparserserver` FastAPI application (`[omnitool/readme.md:20-22]()`), the `omnibox` Windows VM container (`[omnitool/readme.md:24-26]()`), and the `gradio` orchestration interface (`[omnitool/readme.md:28-31]()`).

Sources: `[README.md:13-13]()`, `[omnitool/readme.md:9-33]()`

## High-Level Architecture

The following diagram bridges the conceptual user interfaces and system roles directly to their implementing code entities across the repository:

```mermaid
graph TD
    subgraph "Interface Space"
        GradioUI["GradioApp (app.py)"]
        CLI["CLIClient (gradio_demo.py)"]
    end

    subgraph "Parser Core Space"
        Server["OmniParserServer (omniparserserver.py)"]
        Parser["Omniparser (util/omniparser.py)"]
        YOLO["YOLOv9-E Detector (icon_detect_v3)"]
        Florence["Florence2 Captioner (icon_caption_florence)"]
    end

    subgraph "Execution Space"
        VMAPI["WindowsHostServer (Flask /execute)"]
        VM["OmniBox Container (Dockerfile)"]
    end

    GradioUI -->|"HTTP /parse/"| Server
    GradioUI -->|"HTTP /execute"| VMAPI
    Server --> Parser
    Parser --> YOLO
    Parser --> Florence
    VMAPI --> VM
```
*Figure 1: High-level architectural mapping between natural language functional roles and underlying code entities.*

Sources: `[README.md:16-17]()`, `[omnitool/readme.md:20-31]()`, `[omnitool/omniparserserver/omniparserserver.py:1-48]()`

## System Components

### OmniParser Core Components
The core parsing pipeline relies on three modular elements:
1. **Icon Detection**: Identifies bounding boxes for UI elements using YOLO (`icon_detect_v3`) (`[README.md:16-17]()`).
2. **Icon Captioning**: Generates functional text descriptions for detected bounding boxes via Florence-2 (`[README.md:46-46]()`).
3. **OCR Integration**: Extracts raw text blocks from the screen using OCR libraries.

Sources: `[README.md:16-17]`, `[README.md:46-46]()`

### OmniTool Components
OmniTool integrates these parsers into an execution loop:
1. **`OmniParserServer`**: FastAPI server exposing endpoints for parsing screenshots (`[omnitool/readme.md:20-22]()`).
2. **`OmniBox`**: Encapsulated Windows 11 environment running inside a KVM-backed Docker container (`[omnitool/readme.md:24-26]()`, `[omnitool/readme.md:44-44]()`).
3. **`GradioUI`**: Interactive web interface managing user instructions, prompt history, and agent state (`[omnitool/readme.md:28-31]()`).

Sources: `[omnitool/readme.md:20-31]`, `[omnitool/readme.md:44-44]()`

## Workflow and Data Flow

The runtime execution flow from a user prompt down to VM action execution is illustrated below:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Gradio as "GradioApp (app.py)"
    participant Parser as "OmniParserServer (omniparserserver.py)"
    participant VM as "WindowsHostServer (/execute)"
    participant VLM as "LLMClient (OpenAI/Anthropic)"

    User->>Gradio: Submit natural language task
    Gradio->>VM: Capture screenshot (/screenshot)
    VM-->>Gradio: Return raw image bytes
    Gradio->>Parser: POST /parse/ with screenshot
    Parser->>Parser: Run YOLO + Florence + OCR
    Parser-->>Gradio: Return parsed parsed_content_list
    Gradio->>VLM: Send prompt + structured UI elements
    VLM-->>Gradio: Return computer action (click/type/drag)
    Gradio->>VM: POST /execute with action payload
    VM-->>Gradio: Return execution status
    Gradio-->>User: Display updated state & trajectory
```
*Figure 2: Sequence of interactions bridging UI events to server API endpoints.*

Sources: `[omnitool/readme.md:15-33]()`

## Code Architecture Mapping

```mermaid
graph LR
    subgraph "API Server Layer"
        FastAPI["omniparserserver.py"]
        Flask["WindowsHostServer"]
    end

    subgraph "Core Utility Layer"
        OmniClass["Omniparser (util/omniparser.py)"]
        YOLOWrap["YOLOv9 (util/yolov9.py)"]
        Annotator["BoxAnnotator (util/box_annotator.py)"]
    end

    subgraph "Agent & App Layer"
        AppGradio["app.py"]
        LoopModule["sampling_loop_sync"]
    end

    FastAPI --> OmniClass
    OmniClass --> YOLOWrap
    OmniClass --> Annotator
    AppGradio --> FastAPI
    AppGradio --> LoopModule
    LoopModule --> Flask
```
*Figure 3: Code entity relationship mapping core utilities and servers.*

Sources: `[omnitool/omniparserserver/omniparserserver.py:1-48]()`, `[omnitool/gradio/app.py:1-425]()`

## Supported Vision Models

OmniTool natively supports a variety of modern VLM backends for planning and reasoning (`[omnitool/readme.md:10-11]()`):

| Provider | Model Identifier | Role |
| :--- | :--- | :--- |
| **OpenAI** | GPT-4o, o1, o3-mini | UI reasoning and grounded action generation (`[omnitool/readme.md:10-11]()`) |
| **DeepSeek** | R1 | Reasoning backbone (`[omnitool/readme.md:10-11]()`) |
| **Qwen** | Qwen-2.5-VL | Vision-language processing (`[omnitool/readme.md:10-11]()`) |
| **Anthropic** | Claude 3.5 Sonnet | Computer use tool-calling (`[omnitool/readme.md:10-11]()`) |

Sources: `[omnitool/readme.md:10-11]()`

## System Requirements

Hardware and environment prerequisites vary by component:
1. **`omniparserserver`**: High-performance GPU recommended for real-time bounding box detection and captioning (`[omnitool/readme.md:43-43]()`).
2. **`omnibox`**: Requires KVM support on Linux or Docker Desktop on Windows/macOS with roughly 30GB total storage (`[omnitool/readme.md:44-44]()`, `[omnitool/readme.md:79-84]()`).
3. **`gradio` UI**: Lightweight Python execution environment suitable for CPU-only nodes (`[omnitool/readme.md:45-45]()`).

Sources: `[omnitool/readme.md:43-45]()`, `[omnitool/readme.md:79-84]()`

---

