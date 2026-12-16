<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL · page 5 Applications and Examples · fetched 2026-11-18 -->

# Applications and Examples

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



## Purpose and Scope

This section demonstrates Qwen3-VL's multimodal capabilities through practical, executable examples organized as Jupyter notebooks in the `cookbooks/` directory. Each cookbook showcases specific use cases including OCR, document parsing, spatial understanding, mobile agent interactions, and video processing. These examples serve both as capability documentation and as reusable templates for application integration.

For model architecture and loading mechanisms, see [Core Components](#4). For production deployment options, see [Deployment](#6). For adapting models to custom tasks, see [Fine-tuning](#7).

## Cookbook Architecture

The repository provides domain-specific notebooks in `cookbooks/` that share common infrastructure for inference and visualization. Each notebook implements both API-based and local inference paths with specialized visualization utilities.

**Diagram: Cookbook Components and Functions**

```mermaid
graph TB
    subgraph Notebooks["Cookbook Notebooks"]
        OCR["ocr.ipynb<br/>Full-page OCR"]
        DOC["document_parsing.ipynb<br/>HTML/Markdown/JSON"]
        SPATIAL["spatial_understanding.ipynb<br/>Point/BBox detection"]
        AGENT["mobile_agent.ipynb<br/>GUI automation"]
        COMP["computer_use.ipynb<br/>Desktop Agent"]
    end
    
    subgraph InferenceFunctions["Inference Functions"]
        API["inference_with_api()<br/>OpenAI client<br/>DashScope endpoint"]
        LOCAL["inference()<br/>apply_chat_template()<br/>model.generate()"]
    end
    
    subgraph VizFunctions["Visualization Functions"]
        BBOX_TEXT["plot_text_bounding_boxes()<br/>ocr.ipynb:106-155"]
        BBOX_HTML["draw_bbox_html()<br/>document_parsing.ipynb:216-273"]
        BBOX_MD["draw_bbox_markdown()<br/>document_parsing.ipynb:276-307"]
        POINTS["plot_points()<br/>spatial_understanding.ipynb:119-146"]
        DRAW_PT["draw_point()<br/>mobile_agent.ipynb:112-132"]
    end
    
    subgraph Backends["Backend Services"]
        DASHSCOPE["dashscope-intl.aliyuncs.com<br/>qwen3-vl-235b-a22b-instruct"]
        HF["Qwen2_5_VLForConditionalGeneration<br/>AutoProcessor"]
    end
    
    OCR --> API
    OCR --> LOCAL
    DOC --> API
    SPATIAL --> API
    AGENT --> API
    COMP --> API
    
    API --> DASHSCOPE
    LOCAL --> HF
    
    OCR --> BBOX_TEXT
    DOC --> BBOX_HTML
    DOC --> BBOX_MD
    SPATIAL --> POINTS
    AGENT --> DRAW_PT
    COMP --> DRAW_PT
```

**Sources:** [cookbooks/ocr.ipynb:168-240](), [cookbooks/document_parsing.ipynb:29-173](), [cookbooks/spatial_understanding.ipynb:159-218](), [cookbooks/mobile_agent.ipynb:44-60](), [cookbooks/computer_use.ipynb:125-195]()

## Common Inference Patterns

All cookbooks implement two inference paths with consistent interfaces:

### API-Based Inference

The `inference_with_api()` function uses the `OpenAI` client with the DashScope backend:

**Implementation:** [cookbooks/ocr.ipynb:203-240](), [cookbooks/spatial_understanding.ipynb:176-218](), [cookbooks/computer_use.ipynb:125-195]()

Key parameters:
- `api_key`: Retrieved from `DASHSCOPE_API_KEY` environment variable [cookbooks/computer_use.ipynb:96-97]().
- `base_url`: `"https://dashscope-intl.aliyuncs.com/compatible-mode/v1"` [cookbooks/computer_use.ipynb:146-146]().
- `model`: `"qwen3-vl-235b-a22b-instruct"` (default).
- Images encoded as base64 in `data:image/{format};base64,{base64_image}` format [cookbooks/computer_use.ipynb:188-188]().

### Local Inference

The `inference()` function uses `AutoModelForVision2Seq` (or specific variant) with `AutoProcessor`:

**Implementation:** [cookbooks/ocr.ipynb:168-193](), [cookbooks/video_understanding.ipynb:170-205]()

**Diagram: Local Inference Pipeline**

```mermaid
graph LR
    INPUT["Image/Video + Prompt"] --> MESSAGES["messages list<br/>user role"]
    MESSAGES --> TEMPLATE["processor.apply_chat_template()<br/>tokenize=False"]
    TEMPLATE --> PROCESS["processor()<br/>text + vision inputs<br/>return_tensors='pt'"]
    PROCESS --> GPU["inputs.to('cuda')"]
    GPU --> GENERATE["model.generate()<br/>max_new_tokens"]
    GENERATE --> DECODE["processor.batch_decode()<br/>skip_special_tokens=True"]
    DECODE --> OUTPUT["Generated text"]
```

**Model loading:** [cookbooks/video_understanding.ipynb:53-67]()

```python
from transformers import AutoProcessor, AutoModelForVision2Seq
processor = AutoProcessor.from_pretrained(model_path)
model = AutoModelForVision2Seq.from_pretrained(
    model_path, 
    torch_dtype="auto", 
    device_map="auto"
)
```

**Sources:** [cookbooks/ocr.ipynb:168-193](), [cookbooks/ocr.ipynb:203-240](), [cookbooks/video_understanding.ipynb:53-67](), [cookbooks/spatial_understanding.ipynb:176-218]()

## OCR and Document Processing

### Text Recognition Capabilities

**Notebook:** [cookbooks/ocr.ipynb:10-13]()

Basic OCR extracts text with multilingual support. The model can provide structured text extraction with bounding box coordinates in normalized 0-999 format [cookbooks/ocr.ipynb:133-136]().

**Visualization:** [cookbooks/ocr.ipynb:106-155]()

The `plot_text_bounding_boxes()` function parses JSON responses and renders them using `ImageDraw`. It handles coordinate conversion by dividing by 999 [cookbooks/ocr.ipynb:133-136]().

**Sources:** [cookbooks/ocr.ipynb:10-155]()

### Document Parsing Output Formats

The model generates structured document representations in multiple formats, including standard HTML, JSON, Markdown, and LaTeX [cookbooks/document_parsing.ipynb:8-15]().

| Format | Description | Use Case |
|--------|-------------|----------|
| **Qwenvl HTML** | Adds positional info for each component via `data-bbox` | Precise document reconstruction |
| **Qwenvl Markdown** | Tables in LaTeX with coordinates; images as placeholders | Detailed parsing and flexibility |

**Sources:** [cookbooks/document_parsing.ipynb:8-15]()

## Spatial Understanding and 2D Grounding

### Coordinate System

All spatial outputs use a **normalized 0-999 coordinate system**:

- Bounding boxes: `[x1, y1, x2, y2]` format.
- Points: `[x, y]` format.
- Conversion: `pixel_coord = (normalized_coord / 999) * image_dimension` [cookbooks/mobile_agent.ipynb:134-135]().

**Sources:** [cookbooks/spatial_understanding.ipynb:91-146](), [cookbooks/mobile_agent.ipynb:134-135]()

### Point Localization

**Parsing utilities:** [cookbooks/spatial_understanding.ipynb:91-117]()

`decode_json_points()` extracts coordinates from JSON responses, handling markdown code fences and `point_2d` arrays.

**Visualization:** [cookbooks/spatial_understanding.ipynb:119-146]()

`plot_points()` renders point annotations with markers and labels.

**Sources:** [cookbooks/spatial_understanding.ipynb:91-146]()

## Mobile Agent and Function Calling

### Agent Interaction Flow

The model generates structured responses for GUI automation, typically including a `Thought`, an `Action`, and a `<tool_call>` [cookbooks/mobile_agent.ipynb:58-85]().

**Function Call Example:**
```json
{
  "name": "mobile_use", 
  "arguments": {"action": "click", "coordinate": [447, 81]}
}
```

**Visualization:** [cookbooks/mobile_agent.ipynb:112-132]()

The `draw_point()` function creates an RGBA overlay to visualize agent actions on screenshots.

**Sources:** [cookbooks/mobile_agent.ipynb:1-135]()

## Video Understanding

### Video Processing Pipeline

**Notebook:** [cookbooks/video_understanding.ipynb:8-10]()

The model supports video analysis through frame sampling and temporal reasoning. The `get_video_frames` utility [cookbooks/video_understanding.ipynb:105-134]() uses `decord.VideoReader` to extract frames at specific indices.

**Inference Parameters:** [cookbooks/video_understanding.ipynb:170-182]()
- `max_frames`: Limit on processed frames (default 2048).
- `sample_fps`: Sampling rate for temporal context.
- `total_pixels`: Resolution control for video resizing.

**Sources:** [cookbooks/video_understanding.ipynb:8-205]()

## System Interaction and Computer Use

### Desktop Automation

**Notebook:** [cookbooks/computer_use.ipynb:8-10]()

Qwen3-VL can act as a desktop agent by interpreting screenshots of a user's desktop. It uses the `ComputerUse` class from `utils.agent_function_call` [cookbooks/computer_use.ipynb:119-119]() to define available system tools.

**Function Integration:** [cookbooks/computer_use.ipynb:162-169]()
It uses `NousFnCallPrompt` from `qwen_agent` to preprocess function-calling messages, allowing the model to interact with the OS through standardized tool calls.

**Sources:** [cookbooks/computer_use.ipynb:8-195]()

---

**Child Pages:**
- [OCR and Document Processing](#5.1)
- [Spatial Understanding and 2D Grounding](#5.2)
- [Mobile Agent and Function Calling](#5.3)
- [Video Understanding](#5.4)
- [Universal Recognition](#5.5)
- [System Interaction and Computer Use](#5.6)

---

