<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/OmniParser · page 9 Glossary · fetched 2026-11-19 -->

# 9. Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [omnitool/gradio/agent/vlm_agent_with_orchestrator.py](omnitool/gradio/agent/vlm_agent_with_orchestrator.py)
- [omnitool/gradio/app_new.py](omnitool/gradio/app_new.py)
- [omnitool/gradio/loop.py](omnitool/gradio/loop.py)
- [omnitool/readme.md](omnitool/readme.md)
- [util/utils.py](util/utils.py)
- [util/yolov9.py](util/yolov9.py)

</details>



This page defines the key terms, classes, models, constants, and concepts specific to the OmniParser codebase. The aim is to clarify the meaning and technical roles of frequently encountered code entities such as SoM, OmniBox, icon_detect_v3, Florence2, ledger, BOX_TRESHOLD, APIProvider, Sender, and trajectory.json among others. Each term is explained in detail from both the conceptual and implementation perspective, including how these entities interact within the system. Code pointers are provided for easy reference.

---

## 9.1 SoM (Structure of Matter)

**Definition:**  
SoM in OmniParser refers to a structured, parsed representation of the GUI screen content after applying the vision-based parsing pipeline.

**Details:**  
- SoM holds the interpreted layout with bounding boxes and recognized contents (icons, texts) derived from the processed screenshot.
- It is usually represented as a rich JSON or Python dictionary containing details about screen elements.
- The parsed SoM can be rendered back into images for visualization (e.g., SOM images).
- Used as input context for the agents to reason about the current UI state.

**Data Flow:**  
- Extracted by the OmniParser server on raw screenshots.
- Passed downstream to VLM agents to incorporate vision-language understanding.
- Stored in logs such as `trajectory.json` for replay and training.

**Code References:**  
- `vlm_agent_with_orchestrator.py` receives `parsed_screen` objects containing SoM image base64 strings and screen info dictionaries, e.g. `parsed_screen['som_image_base64']`, `parsed_screen['screen_info']` [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:108-154]()  
- The SoM image and data are saved per step during agent runs [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:129-134]().  

---

## 9.2 OmniBox

**Definition:**  
OmniBox is a Windows 11 virtual machine environment running inside a Docker container, exposed via a Flask API that can be controlled programmatically by the OmniTool system.

**Details:**  
- Provides a sandbox Windows 11 OS with installed apps.
- Offers an API to perform UI interactions like mouse/keyboard control, screen capturing, and executing commands.
- Manages VM lifecycle: creation, startup, shutdown, and deletion scripts exist.
- Optimized to use less disk space and provide consistent interface to agent components.

**Components:**  
- Docker container with Windows 11 Enterprise Evaluation ISO.
- Server inside the VM exposing endpoints `/execute`, `/screenshot`, `/probe`.
- Managed via scripts like `manage_vm.sh` and PowerShell setup scripts.

**Data Flow:**  
- OmniTool's Gradio frontend sends user commands.
- Commands are translated into API requests targeted at OmniBox’s Flask server.
- OmniBox performs the requested actions and returns visual/state feedback.

**Code References:**  
- Setup and lifecycle management instructions in omnitool/readme.md [omnitool/readme.md:69-116]()  
- OmniBox API interactions are described in the system overview but server code is inside the omnibox folder (not shown here).

---

## 9.3 icon_detect_v3

**Definition:**  
`icon_detect_v3` is the YOLOv9-E model checkpoint used for icon detection in OmniParser V2.

**Details:**  
- Based on Ultralytics YOLO implementation, but customized and TorchScript optimized.
- Detects a wide variety of icons from OS, apps, and internal app UI elements.
- Provides bounding boxes and confidence scores on detected elements.
- Model weights are stored under the folder `weights/icon_detect_v3/`.

**Implementation:**  
- Custom YOLOv9 detector class: `YOLOv9Detector` in `util/yolov9.py`.
- Uses torch.jit for optimized inference on GPU or CPU.
- Normalizes image input sizes to multiples of 32 pixels.
- Outputs confidence scores and bounding boxes which are filtered and post-processed.

**Typical Function Calls:**  
- `YOLOv9Detector.predict(source, conf, imgsz, iou, max_det)` performs detection on images.
- Detected boxes feed captioning and OCR modules downstream.

**Code References:**  
- Implementation of YOLOv9Detector: [util/yolov9.py:27-136]()  
- Model loading and selection in `util/utils.py`: `get_yolo_model(model_path)` returns `YOLOv9Detector` instance when `icon_detect_v3` weights are detected [util/utils.py:70-86]()  
- Model download instructions in README [README.md:36-41]()

---

## 9.4 Florence2 Model

**Definition:**  
Florence2 is a vision-language foundation model from Microsoft used for icon captioning — generating textual descriptions of icons detected on screen.

**Details:**  
- Supports multi-modal input (image + text prompt).
- Used to generate concise and contextual captions for detected screen elements.
- Enables better semantic understanding for agents controlling GUIs.
- Weights stored under `weights/icon_caption_florence`.

**Implementation:**  
- Wrapped via HuggingFace transformers interface `AutoProcessor` and `AutoModelForCausalLM`.
- Supports CPU and GPU modes with float32/float16 precision.
- Caption generation API includes batching and prompt injection (`<CAPTION>`).

**Typical Function Calls:**  
- `get_caption_model_processor("florence2")` returns processor and model objects for inference.  
- Captioning call in `get_parsed_content_icon()` function uses the Florence2 processor to generate descriptions on image crops [util/utils.py:62-132]()

---

## 9.5 ledger

**Definition:**  
The ledger is a structured running record or summary of task progress maintained by the orchestrated VLM agent during multi-step interactions.

**Details:**  
- Captures information about whether the task is satisfied, loops detected, progress made, and instructions/questions to complete the task.
- Serialized as JSON string added to conversation history as a system message.
- Used to prevent repeated actions and provide rationales.
- Updated at each agent step by parsing prior conversational messages.

**Implementation:**  
- Ledger prompt is a multi-part JSON schema describing task status and reasoning (see `ORCHESTRATOR_LEDGER_PROMPT`).
- Managed by `VLMOrchestratedAgent` class which initializes and updates the ledger through `_initialize_task` and `_update_ledger` methods.
- Displayed in the UI as expandable status info.

**Code References:**  
- Ledger prompt and usage in `vlm_agent_with_orchestrator.py` class `VLMOrchestratedAgent` [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:22-54, 65-127]()  

---

## 9.6 BOX_TRESHOLD (Threshold for Box Filtering)

**Definition:**  
A numeric constant used for filtering detected bounding boxes based on confidence scores or overlap thresholds.

**Details:**  
- Ensures only sufficiently confident detections are used for downstream processing.
- Can refer to either confidence threshold or IoU (Intersection over Union) thresholds for box merging/non-maximum suppression.
- Helps reduce false positives and clutter.

**Implementation:**  
- Typically used as a tuning parameter in the YOLO detection pipeline.
- May appear as function arguments like `conf=BOX_TRESHOLD` or `iou=BOX_TRESHOLD`.
- Defining precise thresholding values improves parsing quality.

**Code References:**  
- Exact constant definition is not explicitly found but `predict()` method in `YOLOv9Detector` accepts parameters like `conf` and `iou` around line [util/yolov9.py:116-136]()  
- `get_yolo_model()` caller would specify such thresholds in detection calls [util/utils.py:72-86]()

---

## 9.7 APIProvider

**Definition:**  
An `Enum` class defining different API LLM providers supported by OmniTool agents.

**Details:**  
- Supports providers: Anthropic, Bedrock, Vertex, OpenAI.
- Allows dynamic selection of provider and associated models.
- Used to handle API key validation and setup.

**Implementation:**  
- Defined as a subclass of `StrEnum`.
- Used in `sampling_loop_sync` to instantiate agents and choose models accordingly.
- Governs credential validation logic and provider-dependent configurations.

**Code References:**  
- Defined in `omnitool/gradio/loop.py` as:
```python
class APIProvider(StrEnum):
    ANTHROPIC = "anthropic"
    BEDROCK = "bedrock"
    VERTEX = "vertex"
    OPENAI = "openai"
```
[omnitool/gradio/loop.py:5-31]()

- Used in `sampling_loop_sync` for agent initialization [omnitool/gradio/loop.py:40-127]()

---

## 9.8 Sender Enum

**Definition:**  
An enum defining who the sender of a message is within the Gradio UI conversation.

**Details:**  
- Possible values: USER, BOT, TOOL
- Differentiates messages originated from the human user, the AI assistant, or an external tool.
- Used for UI rendering, history management, and message flow control.

**Implementation:**  
- Subclasses `StrEnum` for string representation.
- Defined in `app_new.py`.

**Code References:**  
- Definition snippet in `app_new.py`:
```python
class Sender(StrEnum):
    USER = "user"
    BOT = "assistant"
    TOOL = "tool"
```
[omnitool/gradio/app_new.py:56-60]()

---

## 9.9 trajectory.json

**Definition:**  
A JSON log file format that records the interaction trajectory in OmniTool agent runs.

**Details:**  
- Logs stepwise data like screenshots, parsed SoM output, agent messages, and actions.
- Enables offline replay, analysis, and training data generation.
- Stores timestamps, unique IDs, and parsed UI states.
- Helps visualize agent decision progression and failures.

**Implementation:**  
- Generated locally by the agent orchestration loop.
- Saves base64-encoded images and structured screen descriptions per step.
- Integrated with the `VLMOrchestratedAgent` saving logic (e.g. saving screenshots in a designated folder).

**Code References:**  
- Mentioned in README and OmniTool documentation as incremental logging approach [README.md:17-19]()  
- Agent saving: `vlm_agent_with_orchestrator.py` calls to save screenshots and state [omnitool/gradio/agent/vlm_agent_with_orchestrator.py:129-134]()

---

## 9.10 OmniParserClient

**Definition:**  
Client class that sends screenshot parse requests to the OmniParser FastAPI server and retrieves parsed GUI descriptions.

**Details:**  
- Handles REST API calls to `http://{host}/parse/`.
- Returns JSON response with full parsed screen content including SoM data.
- Used inside agent sampling loops to get screen state dynamically.

**Implementation:**  
- Located in `agent/llm_utils/omniparserclient.py` (not shown here but referenced).
- Created and used in `sampling_loop_sync` to get parsed screen info synchronously.

**Code References:**  
- Instantiated in `sampling_loop_sync` ([omnitool/gradio/loop.py:57-58]())
- Used inside the agent loop to fetch screen parse results [omnitool/gradio/loop.py:103-127]()

---

# Diagrams

### Diagram 1: Linking Key System Names to Code Entities

```mermaid
graph TD
    NL_Space["Natural Language Space"] -->|CorrespondsTo| OmniParser["OmniParser Core"]
    NL_Space -->|Controls| OmniTool["OmniTool Agent System"]
    OmniTool -->|Uses API| OmniBox["OmniBox Windows 11 VM"]
    OmniParser -->|Detects Icons| icon_detect_v3["icon_detect_v3 (YOLOv9-E Model)"]
    OmniParser -->|Captions Icons| Florence2["Florence2 Model"]
    OmniTool -->|Agent Class| VLMAgent["VLMAgent Class"]
    OmniTool -->|Agent Class| VLMOrchAgent["VLMOrchestratedAgent Class"]
    OmniTool -->|API Enum| APIProvider["APIProvider Enum"]
    OmniTool -->|Sender Enum| Sender["Sender Enum"]
    OmniTool -->|Logging| trajectory_json["trajectory.json"]
```

Sources:  
- README.md:13-26  
- util/yolov9.py:27-136  
- util/utils.py:62-132  
- omnitool/gradio/agent/vlm_agent_with_orchestrator.py:22-54, 65-154  
- omnitool/gradio/loop.py:5-127  
- omnitool/gradio/app_new.py:56-60

---

### Diagram 2: Data Flow from Screenshot to Agent Decision

```mermaid
sequenceDiagram
    participant GradioUI
    participant OmniParserClient
    participant OmniParserServer
    participant OmniBoxVM
    participant VLMOrchestratedAgent

    GradioUI->>OmniBoxVM: Request Screenshot
    OmniBoxVM-->>GradioUI: Return Screenshot Image
    GradioUI->>OmniParserClient: Send Screenshot for Parsing
    OmniParserClient->>OmniParserServer: POST /parse/ with Image
    OmniParserServer-->>OmniParserClient: Return Parsed Screen (SoM + Icon Boxes)
    OmniParserClient-->>GradioUI: Parsed Screen Info
    GradioUI->>VLMOrchestratedAgent: Pass Parsed Screen + Messages
    VLMOrchestratedAgent-->>GradioUI: Generate Next Actions + Update Ledger
    GradioUI->>OmniBoxVM: Execute Agent Actions
    OmniBoxVM-->>GradioUI: Execution Results
```

Sources:  
- omnitool/gradio/loop.py:40-130  
- omnitool/gradio/agent/vlm_agent_with_orchestrator.py:108-154  
- omnitool/readme.md:13-116  
- README.md:13-41

---

# Summary Table of Terms and Code Locations

| Term                  | Definition Summary                              | Key Code Locations                      |
|-----------------------|------------------------------------------------|---------------------------------------|
| SoM                   | Parsed Screen Structure capturing UI elements  | vlm_agent_with_orchestrator.py:108-154|
| OmniBox               | Windows 11 VM in Docker with API                | omnitool/readme.md:69-116              |
| icon_detect_v3        | YOLOv9-E icon detection model checkpoint        | util/yolov9.py:27-136, util/utils.py:70-86|
| Florence2             | Microsoft Florence2 vision-language captioning | util/utils.py:62-132                    |
| ledger                | Task progress JSON ledger used by orchestrated agents | vlm_agent_with_orchestrator.py:22-54, 65-127|
| BOX_TRESHOLD          | Confidence/IoU threshold for filtering boxes   | util/yolov9.py:116-136                 |
| APIProvider           | Enum of supported API LLM providers             | omnitool/gradio/loop.py:5-38           |
| Sender                | Enum defining message sender roles in UI        | omnitool/gradio/app_new.py:56-60       |
| trajectory.json       | Local interaction logging format                  | README.md:17-19, vlm_agent_with_orchestrator.py:129-134|
| OmniParserClient      | HTTP client for OmniParser server                 | omnitool/gradio/loop.py:57-58          |

---

This glossary should serve as a technical reference for navigating and understanding the core concepts and code entities in the OmniParser and OmniTool ecosystem.

# End of Glossary