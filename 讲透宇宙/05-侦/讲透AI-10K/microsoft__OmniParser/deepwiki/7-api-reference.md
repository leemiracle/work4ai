<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/OmniParser · page 7 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnitool/omniparserserver/omniparserserver.py](omnitool/omniparserserver/omniparserserver.py)

</details>



This document provides a comprehensive reference for the OmniParser API, detailing the interfaces available for developers to integrate with and utilize OmniParser's vision-based GUI parsing capabilities. For information about OmniParser's architecture and components, see [OmniParser Core System](#2).

## Table of Contents
- [Overview](#overview)
- [Python API](#python-api)
- [FastAPI Server](#fastapi-server)
- [Integration with OmniTool](#integration-with-omnitool)
- [Parameter Reference](#parameter-reference)

## Overview

OmniParser provides multiple interfaces to access its GUI parsing capabilities:

1. **Python API** - Direct integration within Python applications
2. **FastAPI Server** - HTTP REST interface for language-agnostic integration
3. **Gradio Demo** - Interactive UI for visualization and testing

### API Architecture

The diagram below illustrates the overall architecture of OmniParser's API interfaces:

```mermaid
flowchart TB
    subgraph "Client Applications"
        PythonApp["Python Application"]
        WebApp["Web Application"]
        CLIApp["Command Line Tool"]
    end
    
    subgraph "API Interfaces"
        PythonAPI["Python API\n(Omniparser class)"]
        RESTAPI["REST API\n(/parse endpoint)"]
        GradioUI["Gradio Demo UI"]
    end
    
    subgraph "Core Components"
        Parser["Omniparser Core"]
        IconDetect["Icon Detection\n(YOLO model)"]
        IconCaption["Icon Caption\n(Florence/BLIP2)"]
        OCR["OCR Processing\n(PaddleOCR)"]
    end
    
    PythonApp --> PythonAPI
    WebApp --> RESTAPI
    CLIApp --> PythonAPI
    
    PythonAPI --> Parser
    RESTAPI --> Parser
    GradioUI --> Parser
    
    Parser --> IconDetect
    Parser --> IconCaption
    Parser --> OCR

    class Parser,IconDetect,IconCaption,OCR emphasis
```

Sources: [README.md:11-14](), [omnitool/omniparserserver/omniparserserver.py:1-48](), [demo.ipynb:17-127]()

## Python API

The Python API provides direct access to OmniParser's functionality through the `Omniparser` class. This is the most efficient way to integrate OmniParser into Python applications.

### Basic Usage

```python
from util.omniparser import Omniparser

# Initialize OmniParser with configuration
config = {
    'som_model_path': 'weights/icon_detect/model.pt',
    'caption_model_name': 'florence2',
    'caption_model_path': 'weights/icon_caption_florence',
    'device': 'cuda',
    'BOX_TRESHOLD': 0.05
}

# Create OmniParser instance
parser = Omniparser(config)

# Parse an image (base64 encoded)
labeled_image, parsed_content = parser.parse(base64_image)
```

### Data Flow

The following diagram illustrates the data flow when using the Python API:

```mermaid
sequenceDiagram
    participant App as Application
    participant OP as Omniparser
    participant ID as Icon Detection (YOLO)
    participant IC as Icon Caption (Florence)
    participant OCR as OCR Processing

    App->>OP: parse(base64_image)
    OP->>OCR: check_ocr_box(image_path)
    OCR-->>OP: text, ocr_bbox
    OP->>ID: get_som_labeled_img(image_path, som_model)
    ID-->>OP: detection results
    OP->>IC: get caption for icons
    IC-->>OP: icon captions
    OP-->>App: labeled_image, parsed_content_list
```

Sources: [demo.ipynb:17-27](), [demo.ipynb:49-55](), [demo.ipynb:97-131]()

## FastAPI Server

OmniParser provides a FastAPI server that exposes its functionality through HTTP endpoints, allowing integration with applications written in any programming language. For details, see [OmniParser Server API](#7.1).

### Server Setup

The OmniParser FastAPI server can be started using the command line, specifying configuration parameters such as model paths, device, and host/port.
```bash
python -m omniparserserver --som_model_path weights/icon_detect/model.pt --caption_model_name florence2 --caption_model_path weights/icon_caption_florence --device cuda --BOX_TRESHOLD 0.05
```
Sources: [omnitool/omniparserserver/omniparserserver.py:2-24]()

### API Endpoints

The server exposes two primary endpoints: `/parse/` for image processing and `/probe/` for health checks.

#### Parse Endpoint

**Endpoint:** `/parse/`
**Method:** POST
**Request Body:**
The request body expects a JSON object with a `base64_image` field containing the base64-encoded string of the image to be parsed.
```json
{
  "base64_image": "base64_encoded_string_of_image"
}
```
Sources: [omnitool/omniparserserver/omniparserserver.py:34-35]()

**Response:**
The response includes the base64-encoded image with detected elements labeled, a list of parsed content (UI elements), and the processing latency.
```json
{
  "som_image_base64": "base64_encoded_string_of_labeled_image",
  "parsed_content_list": [
    {
      "text": "string",
      "box": [x1, y1, x2, y2],
      "score": float,
      "class": "string",
      "interactable": boolean,
      "caption": "string",
      "confidence": float
    },
    ...
  ],
  "latency": float
}
```
Sources: [omnitool/omniparserserver/omniparserserver.py:38-44]()

#### Health Check Endpoint

**Endpoint:** `/probe/`
**Method:** GET
**Response:**
A simple message indicating the API is ready.
```json
{
  "message": "Omniparser API ready"
}
```
Sources: [omnitool/omniparserserver/omniparserserver.py:46-48]()

### REST API Usage Example

```python
import requests
import base64
from PIL import Image
import io

# Prepare the image
image = Image.open("screenshot.png")
buffered = io.BytesIO()
image.save(buffered, format="PNG")
base64_image = base64.b64encode(buffered.getvalue()).decode("utf-8")

# Send request to OmniParser server
response = requests.post(
    "http://localhost:8000/parse/",
    json={"base64_image": base64_image}
)

# Process response
result = response.json()
labeled_image = result["som_image_base64"]  # Base64 encoded image with annotations
parsed_content = result["parsed_content_list"]  # List of UI elements
```

Sources: [omnitool/omniparserserver/omniparserserver.py:1-48]()

## Integration with OmniTool

OmniParser's API is integrated into the OmniTool system, which combines OmniParser with a Windows VM and vision-language models to enable AI agents to control a Windows environment. For details on the Windows Host Server API, see [Windows Host Server API](#7.2).

### OmniTool Integration Architecture

```mermaid
flowchart TB
    subgraph "User Interface"
        GradioUI["Gradio UI"]
    end
    
    subgraph "OmniTool Components"
        VisionAgent["VLM Orchestrated Agent"]
        OmniParserServer["OmniParser Server"]
        ActionExecutor["Action Executor"]
    end
    
    subgraph "Execution Environment"
        WindowsVM["OmniBox Windows VM"]
    end
    
    subgraph "External APIs"
        VLMs["Vision Language Models\n(OpenAI/DeepSeek/Qwen/Anthropic)"]
    end
    
    GradioUI -->|"Submit user request"| VisionAgent
    GradioUI -->|"Capture screenshot"| WindowsVM
    WindowsVM -->|"Return screenshot"| GradioUI
    GradioUI -->|"Send screenshot\nfor parsing"| OmniParserServer
    OmniParserServer -->|"Return parsed UI"| GradioUI
    GradioUI -->|"Send parsed UI +\nuser request"| VisionAgent
    VisionAgent -->|"Get reasoning\nand actions"| VLMs
    VisionAgent -->|"Execute actions"| ActionExecutor
    ActionExecutor -->|"Control Windows VM"| WindowsVM
    WindowsVM -->|"Return results"| GradioUI
    
    class OmniParserServer emphasis
```

### API Call Sequence in OmniTool

```mermaid
sequenceDiagram
    participant User
    participant Gradio as Gradio UI
    participant VM as Windows VM
    participant OmniParser as OmniParser Server
    participant VLM as Vision LM Agent
    
    User->>Gradio: Enter command
    Gradio->>VM: Capture screenshot
    VM-->>Gradio: Return screenshot
    Gradio->>OmniParser: POST /parse/ (base64_image)
    OmniParser->>OmniParser: Process screenshot
    OmniParser-->>Gradio: Return parsed UI elements
    Gradio->>VLM: Send parsed UI + user command
    VLM-->>Gradio: Return reasoning and actions
    Gradio->>VM: Execute actions
    VM-->>Gradio: Return results
    Gradio-->>User: Display results
```

Sources: [omnitool/readme.md:1-126](), [omnitool/gradio/app.py:1-126](), [omnitool/gradio/app.py:225-253]()

## Parameter Reference

### Omniparser Class Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `som_model_path` | string | `None` | Optional local detector path; V3 downloads from Hugging Face by default |
| `caption_model_name` | string | `florence2` | Name of the caption model |
| `caption_model_path` | string | `../../weights/icon_caption_florence` | Path to the caption model |
| `device` | string | `cpu` | Device to run the models |
| `BOX_TRESHOLD` | float | `0.05` | Threshold for box detection |

Sources: [omnitool/omniparserserver/omniparserserver.py:17-22]()

### Server Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `host` | string | `127.0.0.1` | Host for the API |
| `port` | integer | `8000` | Port for the API |

Sources: [omnitool/omniparserserver/omniparserserver.py:23-24]()

### Response Structure

The parsed content list contains objects with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `text` | string | Text content of the UI element (from OCR) |
| `box` | array[4] | Bounding box coordinates [x1, y1, x2, y2] |
| `score` | float | Confidence score for the detection |
| `class` | string | Class of the UI element (e.g., button, icon) |
| `interactable` | boolean | Whether the element is interactable |
| `caption` | string | Generated caption describing the element |
| `confidence` | float | Confidence score for the caption |

### Box Annotator Parameters

For details on utility functions, including `box_annotator`, see [Python Utilities API](#7.3).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `thickness` | integer | `3` | Thickness of the bounding box lines |
| `text_scale` | float | `0.5` | Scale of the text on the bounding box |
| `text_thickness` | integer | `2` | Thickness of the text on the bounding box |
| `text_padding` | integer | `10` | Padding around the text on the bounding box |
| `avoid_overlap` | boolean | `true` | Whether to avoid overlapping text labels |

Sources: [omnitool/omniparserserver/omniparserserver.py:15-32](), [util/box_annotator.py:27-44](), [demo.ipynb:112-118]()

## Usage Examples

### Basic Screenshot Parsing

```python
import base64
from util.omniparser import Omniparser
from PIL import Image
import io

# Load configuration
config = {
    'som_model_path': 'weights/icon_detect/model.pt',
    'caption_model_name': 'florence2',
    'caption_model_path': 'weights/icon_caption_florence',
    'device': 'cuda',
    'BOX_TRESHOLD': 0.05
}

# Initialize parser
parser = Omniparser(config)

# Load and encode image
image = Image.open("screenshot.png")
buffered = io.BytesIO()
image.save(buffered, format="PNG")
base64_image = base64.b64encode(buffered.getvalue()).decode("utf-8")

# Parse the image
labeled_image, parsed_content = parser.parse(base64_image)

# Process the results
for element in parsed_content:
    print(f"Element: {element['class']} - {element['caption']}")
    print(f"Location: {element['box']}")
    print(f"Interactable: {element['interactable']}")
    print("---")
```

### Integrating with OmniTool Loop

```python
from omnitool.omniparserserver.omniparserserver import app as parser_app
import requests
import base64
import json

# Capture screenshot from Windows VM
def capture_screenshot(vm_url):
    response = requests.get(f"http://{vm_url}/screenshot")
    return response.json()["screenshot"]

# Parse screenshot using OmniParser
def parse_screenshot(parser_url, base64_image):
    response = requests.post(
        f"http://{parser_url}/parse/",
        json={"base64_image": base64_image}
    )
    return response.json()

# Process with vision model
def process_with_vision_model(model_api, parsed_content, user_request):
    # Format the parsed content for the vision model
    formatted_content = json.dumps(parsed_content, indent=2)
    
    # Send to vision model API
    response = requests.post(
        model_api,
        json={
            "input": user_request,
            "context": formatted_content
        }
    )
    return response.json()

# Execute action on Windows VM
def execute_action(vm_url, action):
    response = requests.post(
        f"http://{vm_url}/action",
        json={"action": action}
    )
    return response.json()

# Main loop
def main_loop(vm_url, parser_url, model_api, user_request):
    # 1. Capture screenshot
    screenshot = capture_screenshot(vm_url)
    
    # 2. Parse screenshot
    parsed_data = parse_screenshot(parser_url, screenshot)
    
    # 3. Process with vision model
    model_response = process_with_vision_model(
        model_api,
        parsed_data["parsed_content_list"],
        user_request
    )
    
    # 4. Execute action
    result = execute_action(vm_url, model_response["action"])
    
    return result
```

Sources: [omnitool/gradio/app.py:225-253](), [omnitool/readme.md:41-68]()

---

