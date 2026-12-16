<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Satellite and Wildfire VLM Fine-Tuning · fetched 2026-11-26 -->

# Satellite and Wildfire VLM Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/satellite-vlm/README.md](examples/satellite-vlm/README.md)
- [examples/satellite-vlm/assets/demo.png](examples/satellite-vlm/assets/demo.png)
- [examples/satellite-vlm/assets/hackathon_banner.jpeg](examples/satellite-vlm/assets/hackathon_banner.jpeg)
- [examples/satellite-vlm/configs/vrsbench_full_eval.yaml](examples/satellite-vlm/configs/vrsbench_full_eval.yaml)
- [examples/satellite-vlm/configs/vrsbench_multitask.yaml](examples/satellite-vlm/configs/vrsbench_multitask.yaml)
- [examples/satellite-vlm/configs/vrsbench_multitask_modal.yaml](examples/satellite-vlm/configs/vrsbench_multitask_modal.yaml)
- [examples/satellite-vlm/configs/vrsbench_vqa_modal.yaml](examples/satellite-vlm/configs/vrsbench_vqa_modal.yaml)
- [examples/satellite-vlm/prepare_vrsbench.py](examples/satellite-vlm/prepare_vrsbench.py)
- [examples/satellite-vlm/pyproject.toml](examples/satellite-vlm/pyproject.toml)
- [examples/wildfire-prevention/.gitignore](examples/wildfire-prevention/.gitignore)
- [examples/wildfire-prevention/README.md](examples/wildfire-prevention/README.md)
- [examples/wildfire-prevention/app/app.py](examples/wildfire-prevention/app/app.py)
- [examples/wildfire-prevention/app/eval_compare.py](examples/wildfire-prevention/app/eval_compare.py)
- [examples/wildfire-prevention/assets/attica_greece_rgb.png](examples/wildfire-prevention/assets/attica_greece_rgb.png)
- [examples/wildfire-prevention/assets/attica_greece_swir.png](examples/wildfire-prevention/assets/attica_greece_swir.png)
- [examples/wildfire-prevention/assets/attica_greece_t00.png](examples/wildfire-prevention/assets/attica_greece_t00.png)
- [examples/wildfire-prevention/assets/attica_greece_t00_swir.png](examples/wildfire-prevention/assets/attica_greece_t00_swir.png)
- [examples/wildfire-prevention/assets/attica_greece_t01.png](examples/wildfire-prevention/assets/attica_greece_t01.png)
- [examples/wildfire-prevention/assets/attica_greece_t01_swir.png](examples/wildfire-prevention/assets/attica_greece_t01_swir.png)

</details>



This page documents end-to-end Vision-Language Model (VLM) fine-tuning workflows specifically optimized for satellite imagery. It covers two primary implementations: the general-purpose **VRSBench** satellite-vlm example using `leap-finetune`, and a specialized **Wildfire Prevention** system using `LFM2.5-VL-450M` with Sentinel-2 multispectral imagery, SimSat simulation, Claude-labeled datasets, and Modal H100 serverless training.

Sources: [examples/satellite-vlm/README.md:1-11](), [examples/wildfire-prevention/README.md:1-6]()

---

## 1. VRSBench Satellite VLM Fine-Tuning

The VRSBench workflow provides a complete training and evaluation pipeline for three core satellite imagery tasks using Liquid AI's `leap-finetune` framework [examples/satellite-vlm/README.md:1-10]():
- **VQA (Visual Question Answering):** Answering questions about satellite imagery (123K QA pairs).
- **Visual Grounding:** Detecting and localizing objects with bounding boxes (52K references).
- **Captioning:** Generating detailed descriptions of satellite scenes (29K captions).

### Data Flow and Serverless Infrastructure
To avoid local GPU requirements, the system executes heavy data preparation and model training inside **Modal** containers and Modal volumes (`satellite-vlm`), while local commands simply submit jobs and stream logs [examples/satellite-vlm/README.md:16-47]().

**VRSBench Training Pipeline (Natural Language to Code Entity Space)**
```mermaid
sequenceDiagram
    participant Local as "Local: CLI / leap-finetune"
    participant DataPrep as "Modal CPU: prepare_vrsbench.py"
    participant HF as "HuggingFace Hub (VRSBench)"
    participant Vol as "Modal Volume: satellite-vlm"
    participant Train as "Modal H100: leap-finetune"

    Local->>DataPrep: uv run python prepare_vrsbench.py --task all --modal
    DataPrep->>HF: Download ~12GB dataset
    HF-->>DataPrep: Raw images & annotations
    DataPrep->>Vol: Write JSONL + images to /satellite-vlm/
    
    Local->>Train: uv run leap-finetune ../configs/vrsbench_multitask_modal.yaml
    Train->>Vol: Read training samples from volume
    Vol-->>Train: Images + JSONL
    Train->>Vol: Save checkpoints to /outputs/
    
    Local->>Vol: modal volume get satellite-vlm
    Vol-->>Local: Download model checkpoints
```
Sources: [examples/satellite-vlm/README.md:27-68]()

### Task Formats and Evaluation Metrics
The grounding task utilizes a JSON bounding box format with 0-1 normalized coordinates, matching the pretraining format of `LFM2.5-VL-450M` [examples/satellite-vlm/README.md:106-115]().

| Task | Input/Output Structure | Evaluation Metric | Code / Config Reference |
| :--- | :--- | :--- | :--- |
| **VQA** | Standard question-answer text | `short_answer` (case-insensitive substring match) | `configs/vrsbench_vqa_modal.yaml` [examples/satellite-vlm/README.md:120-124]() |
| **Grounding** | `[{"label": str, "bbox": [x1,y1,x2,y2]}]` | `grounding_iou` (IoU@0.5 threshold) | `configs/vrsbench_multitask_modal.yaml` [examples/satellite-vlm/README.md:108-125]() |
| **Captioning** | Natural language descriptions | `CIDEr` or `BLEU` | `configs/vrsbench_multitask.yaml` [examples/satellite-vlm/README.md:126-126]() |

Sources: [examples/satellite-vlm/README.md:106-128]()

---

## 2. Wildfire Prevention System

The wildfire prevention example demonstrates a domain-specific application of `LFM2.5-VL-450M` designed to run directly on-board a satellite (in orbit), solving the bandwidth bottleneck of downlinking hundreds of megabytes of raw multispectral imagery to Earth [examples/wildfire-prevention/README.md:1-149]().

### System Architecture & Proof of Concept
The local development and simulation stack integrates **SimSat** (Docker container modeling satellite orbital position and fetching Sentinel-2 STAC imagery), a Python watch loop (`predict.py`), and a local inference server running `LFM2.5-VL-450M` [examples/wildfire-prevention/README.md:153-157]().

**Wildfire System Logic Space to Code Entity Space**
```mermaid
flowchart LR
    subgraph Satellite["🛰️ On-Board Satellite Environment"]
        SimSat["SimSat (Docker)<br/>examples/wildfire-prevention/"]
        Predict["predict.py<br/>(Watch Loop)"]
        LFM["LFM2.5-VL-450M<br/>(llama-server)"]
        
        SimSat -->|"Position + Images"| Predict
        Predict -->|"RGB + SWIR Bytes"| LFM
        LFM -->|"Risk JSON Payload"| Predict
    end

    subgraph Earth["🌍 Ground Control & Analysis"]
        DB[("wildfire.db<br/>(SQLite DB via db.py)")]
        UI["app.py<br/>(Streamlit Dashboard)"]
        Eval["eval_compare.py<br/>(Comparison UI)"]
    end

    Predict -->|"INSERT prediction row"| DB
    DB <--> UI
    DB <--> Eval
```
Sources: [examples/wildfire-prevention/README.md:159-177](), [examples/wildfire-prevention/app/app.py:15-19](), [examples/wildfire-prevention/app/eval_compare.py:16-17]()

### Multispectral Data Processing
The pipeline processes two distinct Sentinel-2 band combinations per geographical tile to detect fuel indicators:
1. **RGB (B4-B3-B2):** Natural color for urban structure, water bodies, and terrain morphology [examples/wildfire-prevention/README.md:55-55]().
2. **SWIR (B12-B8-B4):** Shortwave Infrared for vegetation moisture stress and dryness assessment [examples/wildfire-prevention/README.md:56-56]().

Sources: [examples/wildfire-prevention/README.md:53-57]()

### Application Components and Database
* **Database & Initialization:** Managed via `wildfire_prevention.db` (`init_db`, `fetch_all`), storing risk levels (`low`, `medium`, `high`), binary fuel flags (`dry_vegetation_present`, `urban_interface`, `steep_terrain`, `water_body_present`), and metadata [examples/wildfire-prevention/app/app.py:15-18]().
* **Streamlit Risk Map (`app/app.py`):** Provides PyDeck-based geographic visualization and Plotly time-series charts displaying per-tile and region-average risk scores over time [examples/wildfire-prevention/app/app.py:11-182]().
* **Evaluation Framework (`app/eval_compare.py`):** Enables side-by-side evaluation runs, calculating JSON validity rates, 3x3 confusion matrices for `risk_level`, field accuracy metrics, and latency statistics [examples/wildfire-prevention/app/eval_compare.py:1-136]().

Sources: [examples/wildfire-prevention/app/app.py:1-190](), [examples/wildfire-prevention/app/eval_compare.py:1-136]()

---

