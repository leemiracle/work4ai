<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-VL · page 6 Example Applications · fetched 2026-11-26 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/agent_function_call/mobile_en_example.png](cookbooks/assets/agent_function_call/mobile_en_example.png)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/computer_use.ipynb](cookbooks/computer_use.ipynb)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)
- [cookbooks/video_understanding.ipynb](cookbooks/video_understanding.ipynb)

</details>



This section provides an overview of the example applications included in the `cookbooks` directory. These notebooks demonstrate the practical capabilities of the Qwen2.5-VL and Qwen3-VL models across various multimodal domains, providing technical implementations for both local and API-based workflows.

## Overview of Example Cookbooks

The `cookbooks` directory contains a collection of Jupyter notebooks that serve as technical templates for developers. They demonstrate how to handle different media types, construct prompts for specific tasks, and parse structured model outputs.

```mermaid
flowchart TD
    subgraph "Cookbooks (Codebase Entities)"
        A["omni_recognition.ipynb"]
        B["document_parsing.ipynb"]
        C["spatial_understanding.ipynb"]
        D["ocr.ipynb"]
        E["video_understanding.ipynb"]
        F["mobile_agent.ipynb"]
        G["computer_use.ipynb"]
    end
    
    subgraph "Capability Areas"
        U["Universal Recognition"]
        V["Document Understanding"]
        W["Spatial Reasoning"]
        X["Temporal Logic"]
        Y["GUI Grounding"]
        Z["Tool Calling"]
    end
    
    A --> U
    B --> V
    B --> W
    C --> W
    D --> V
    E --> X
    F --> Y
    F --> Z
    G --> Y
    G --> Z
```

Sources: [cookbooks/universal_recognition.ipynb:8-15](), [cookbooks/document_parsing.ipynb:8-15](), [cookbooks/spatial_understanding.ipynb:8-10](), [cookbooks/ocr.ipynb:10-12](), [cookbooks/video_understanding.ipynb:8-10](), [cookbooks/mobile_agent.ipynb:1-5](), [cookbooks/computer_use.ipynb:8-10]()

## Capability Areas

### Universal Recognition
The universal recognition capability covers fine-grained identification across diverse domains such as food, bird species, celebrities, and anime characters. It demonstrates the model's extensive world knowledge and ability to perform zero-shot classification via natural language queries. For details, see [Universal Recognition](#6.1).

Sources: [cookbooks/universal_recognition.ipynb:8-15]()

### Document Parsing
This area focuses on converting document images into structured formats. It introduces specific Qwenvl formats:
- **Qwenvl HTML**: Includes `data-bbox` attributes for precise component reconstruction [cookbooks/document_parsing.ipynb:10-12]().
- **Qwenvl Markdown**: Handles tables via LaTeX and images via coordinate-based placeholders [cookbooks/document_parsing.ipynb:13-15]().
For details, see [Document Parsing](#6.2).

### Spatial Understanding
Spatial understanding enables the model to perceive object layouts and affordances. It uses a normalized coordinate system (typically 0-1000) for tasks like 2D/3D grounding and autonomous driving reasoning. For details, see [Spatial Understanding](#6.3).

Sources: [cookbooks/spatial_understanding.ipynb:8-10](), [cookbooks/spatial_understanding.ipynb:138-146]()

### OCR
The OCR cookbook showcases text extraction and recognition, particularly using the `bbox_2d` output format. It includes visualization utilities like `plot_text_bounding_boxes` [cookbooks/ocr.ipynb:106-154]() and parsing logic to strip Markdown fencing from JSON responses [cookbooks/ocr.ipynb:157-165](). For details, see [OCR](#6.4).

### Agent Capabilities
Agentic workflows demonstrate the model's ability to act as a controller for digital interfaces.
- **Mobile Agent**: Uses `mobile_use` tool schemas to interact with mobile OS [cookbooks/mobile_agent.ipynb:1-5]().
- **Computer Use**: Implements `ComputerUse` classes [cookbooks/computer_use.ipynb:157-159]() to interpret desktop screenshots and generate XML-based `<tool_call>` actions [cookbooks/computer_use.ipynb:162-168]().
For details, see [Agent Capabilities](#6.5).

### Video Understanding and Multimodal Coding
Video understanding covers temporal reasoning and timestamp-grounded queries using frame sampling and metadata extraction [cookbooks/video_understanding.ipynb:105-134](). Multimodal coding examples (e.g., `mmcode.ipynb`) demonstrate converting visual sketches or charts directly into executable code. For details, see [Video Understanding and Multimodal Coding](#6.6).

## Common Implementation Patterns

The cookbooks bridge high-level user queries to the underlying `transformers` and `qwen-vl-utils` libraries.

```mermaid
sequenceDiagram
    participant User
    participant Notebook as Cookbook Notebook
    participant Utils as qwen_vl_utils
    participant Model as Qwen-VL Model

    User->>Notebook: Provide Image/Video + Query
    Notebook->>Utils: process_vision_info()
    Utils-->>Notebook: Return TCHW Tensors
    Notebook->>Model: model.generate(**inputs)
    Model-->>Notebook: Return Tokens (e.g. bbox_2d, point_2d)
    Notebook->>Notebook: Visualization (e.g. draw_point)
    Notebook-->>User: Annotated Image + Text
```

### Key Visualization Utilities
Most cookbooks implement variations of drawing functions to map model-predicted coordinates back to image pixels:
- `draw_point`: Used in agent tasks to mark click locations [cookbooks/computer_use.ipynb:45-75]().
- `rescale_coordinates`: Maps the model's 1000x1000 grid to absolute display dimensions [cookbooks/mobile_agent.ipynb:35-37]().
- `plot_text_bounding_boxes`: Renders OCR results with labels [cookbooks/ocr.ipynb:106-154]().

Sources: [cookbooks/computer_use.ipynb:45-75](), [cookbooks/mobile_agent.ipynb:35-37](), [cookbooks/ocr.ipynb:106-154]()

---

