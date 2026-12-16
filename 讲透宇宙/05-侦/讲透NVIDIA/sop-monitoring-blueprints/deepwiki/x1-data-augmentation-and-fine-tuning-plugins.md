<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/sop-monitoring-blueprints · extra page Data Augmentation and Fine-Tuning Plugins · fetched 2026-11-24 -->

# Data Augmentation and Fine-Tuning Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md](agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md](agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/launch-vllm-usage.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/launch-vllm-usage.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh)
- [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md](agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md](agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md)

</details>



This page details the implementation, data flow, configuration templates, and operational procedures for the three core agentic skill packages provided under `sop-agentic-ft`: the **Data Augmentation Plugin** (`sop-data-augmentation`), the **Cosmos-Reason VLM Fine-Tuning Skill** (`sop-cr-finetuning`), and the **DDM-Net Fine-Tuning Skill** (`sop-ddm-finetuning`). These plugins automate dataset preparation, training execution, anomaly monitoring, and weight artifact post-processing.

---

## 1. Data Augmentation Plugin (`sop-data-augmentation`)

The `sop-data-augmentation` skill transforms raw video action chunks into structured question-answer (QA) training sets consumed by Vision-Language Models (VLMs) [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:9-11](). It handles up to 8 distinct augmentation types and supports both NVIDIA NIM APIs and local vLLM instances.

### 1.1 Augmentation Types and Execution Flow

The pipeline executes sequentially through enabled augmentation types [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:3-5]():
1. **BCQ (Binary Choice QA)**: Generates yes/no questions confirming or denying action presence [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:7-9](). Controlled by `negative_ratio` and `exclude_action` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:17-25]().
2. **Sequential MCQ (Multiple Choice QA)**: Merges adjacent video chunks into multi-step sequences to train sequence ordering comprehension [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:31-35](). Controlled by `max_chunk_len` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:41-47]().
3. **Golden GQA**: Consumes pre-written canonical Q&A pairs per action [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:53-56]().
4. **GQAs (LLM-Expanded GQA)**: Uses an external LLM (via NVIDIA NIM or local vLLM) to expand golden pairs into diverse variations [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:70-76]().
5. **Dynamic MCQ (Hard Negative Mining)**: Generates positive, negative, hard-positive, and hard-negative options using `confusion_map` or `"adjacent"` modes [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:102-118]().
6. **Dynamic Shuffling**: Randomly permutes frame sequences to test spatial-temporal consistency.
7. **Extra Negative**: Uses cross-dataset negative sampling via `extra_negative_data_id` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:69-77]().
8. **Window-Matched MCQ (WMCQ)**: Cuts fixed-length windows directly from source videos matching the geometry of sliding-window evaluation [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:79-96]().

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub6 ["Code Entity Space"]

    sub5 --- sub6

    A["AugmentationRequest"] --> B["scripts/launch_vllm.sh"]
    B --> C["augment_config.yaml"]
    C --> D["POST /api/v1/augment"]
    D --> E["sop-data-gen container"]
    E --> F["GET /api/v1/augmentation_status"]

    sub6 -.->|"CLI script"| B
    sub6 -.->|"YAML Template"| C
    sub6 -.->|"HTTP Route"| D
    sub6 -.->|"Docker Service"| E
    sub6 -.->|"Status Poll"| F
```
*Figure 1: Data Augmentation Natural Language to Code Entity mapping.*

Sources: 
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md`
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md`

### 1.2 Configuration and Local LLM Deployment

The augmentation pipeline is parameterized via `assets/config/augment_config.yaml` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:38](). When NVIDIA NIM API keys are unavailable, `scripts/launch_vllm.sh` deploys a local vLLM instance [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:40-42]():

```bash
# Launch default local vLLM model in Docker mode
scripts/launch_vllm.sh --model Qwen/Qwen3-8B --port 9000 --tp 1
```
[agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh:47-54]()

The script manages container lifecycle, tensor parallelism (`--tp`), and memory budgets (`--gpu-mem-util`), mounting `~/.cache/huggingface/hub` to preserve weights between executions [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh:115-128]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/launch-vllm-usage.md`
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh`

---

## 2. Cosmos-Reason VLM Fine-Tuning Skill (`sop-cr-finetuning`)

The `sop-cr-finetuning` skill manages the fine-tuning lifecycle of the Qwen3VL-based Cosmos-Reason2 (CR2) Vision-Language Model [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:9-11]().

### 2.1 Pre-Flight Checks and API Execution

The skill executes pre-flight checks against the `cosmos-reason-microservice` backend running on port `32080` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:24-42]():
1. Verifies service health via `GET /health` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:34-37]()
2. Validates GPU memory via `nvidia-smi` (warning if free memory is below 60GB per GPU) [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:44-48]()
3. Checks for running jobs via `GET /api/v1/fine-tuning/all_jobs` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:50-53]()

Training is initiated by posting to `/fine-tuning/start?dataset_id=<qa_augmented_dataset_id>`, returning a `job_id` which is polled via `/fine-tuning/status/{job_id}` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/reference.md:22-25]().

```mermaid
graph TD
    sub7 ["Natural Language Space"]
    sub8 ["Code Entity Space"]

    sub7 --- sub8

    A["Start Training Job"] --> B["POST /api/v1/fine-tuning/start"]
    B --> C["cosmos-reason-microservice"]
    C --> D["assets/results/<job_id>/log.txt"]
    D --> E["GET /api/v1/fine-tuning/status/<job_id>"]
    E --> F["adapter_config.json Merge"]

    sub8 -.->|"API Route"| B
    sub8 -.->|"Docker Container"| C
    sub8 -.->|"Persistence"| D
    sub8 -.->|"Status Endpoint"| E
    sub8 -.->|"LoRA Script"| F
```
*Figure 2: Cosmos-Reason Fine-Tuning workflow and entity mapping.*

Sources:
- `agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md`

### 2.2 Anomaly Monitoring and LoRA Adapter Merging

The skill monitors logs for CUDA OOM errors, NaN/Inf loss values, loss spikes (>3× previous value), and abnormal GPU thermal/utilization states [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md]() [agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md:7-14](). 

When LoRA fine-tuning is used, checkpoints store delta weights (`adapter_config.json`) separate from the base model [agentic/sop-agentic-ft/plugins/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md:112-116](). The skill normalizes configuration fields and executes weight merging within the container to produce an inference-ready model at `assets/results/<job_id>/<timestamp>/safetensors/step_<N>/` [agentic/sop-agentic-ft/plugins/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md:116-156]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md`

---

## 3. DDM-Net Fine-Tuning Skill (`sop-ddm-finetuning`)

The `sop-ddm-finetuning` skill manages training for DDM-Net (Dual-Domain Matching), a ResNet-50-based temporal boundary detector that segments SOP video streams into discrete action steps [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:10]().

### 3.1 Architecture and Validation Safeguards

DDM-Net performs frame-level binary classification (boundary vs. non-boundary) using PyTorch Lightning [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:6-9](). The primary tracking metric is `val/f1_score` parsed from plain-text logs [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:13-17]().

```
Epoch N, global step M: 'val/f1_score' reached X.XXXXX (best Y.YYYYY), saving model to '<path>' as top 3
```
[agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:16]()

> **Known Limitation**: The DDM microservice (`microservices/ddm_training_ms/app.py`) defaults `validation_dataset_id = dataset_id` if omitted [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:27-34](). This results in training-time F1 scores calculated against the training set itself. Operators must explicitly pass a held-out `validation_dataset_id` [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:37-38]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md`

### 3.2 Dataset Preparation and Microservice API

Pre-flight checks verify that video files use lowercase `.mp4` extensions (Linux case-sensitive globbing bypasses uppercase `.MP4` files) and that annotation file stems match their respective video directories [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:86-103]().

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | `GET` | Service health check |
| `/api/v1/fine-tuning/start` | `POST` | Start a training job |
| `/api/v1/fine-tuning/status/{job_id}` | `GET` | Retrieve job progress, loss, and metrics |
| `/api/v1/fine-tuning/cancel/{job_id}` | `POST` | Cancel a running training job |
| `/api/v1/fine-tuning/all_jobs` | `GET` | List all historical and active jobs |

[agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:26-32]()

Sources:
- `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md`

---

