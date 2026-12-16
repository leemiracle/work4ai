<!-- source: DeepWiki mcp.deepwiki.com · repo Vision-CAIR/MiniGPT-4 · page 5 Evaluation System · fetched 2026-11-19 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_configs/minigptv2_benchmark_evaluation.yaml](eval_configs/minigptv2_benchmark_evaluation.yaml)
- [eval_scripts/EVAL_README.md](eval_scripts/EVAL_README.md)
- [eval_scripts/eval_ref.py](eval_scripts/eval_ref.py)
- [eval_scripts/eval_vqa.py](eval_scripts/eval_vqa.py)
- [minigpt4/common/eval_utils.py](minigpt4/common/eval_utils.py)
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvalDemo.py](minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvalDemo.py)
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/__init__.py](minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/__init__.py)
- [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/vqaEval.py](minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/vqaEval.py)
- [minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaDemo.py](minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaDemo.py)
- [minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/__init__.py](minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/__init__.py)
- [minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/vqa.py](minigpt4/common/vqa_tools/VQA/PythonHelperTools/vqaTools/vqa.py)
- [minigpt4/common/vqa_tools/VQA/QuestionTypes/abstract_v002_question_types.txt](minigpt4/common/vqa_tools/VQA/QuestionTypes/abstract_v002_question_types.txt)

</details>



The Evaluation System in MiniGPT-4/MiniGPT-v2 provides a standardized framework for assessing model performance on various vision-language tasks. This page documents the structure, components, and usage of the evaluation pipeline for benchmarking model capabilities on visual question answering and referring expression comprehension tasks.

For information about the model architecture, see [Model Architecture](#2), and for training details, see [Training Pipeline](#3).

## System Overview

The Evaluation System consists of two primary evaluation pathways:

1. **Visual Question Answering (VQA) Evaluation**: Assesses the model's ability to answer questions about images
2. **Referring Expression Evaluation**: Measures the model's ability to locate objects in images based on textual descriptions

```mermaid
flowchart TD
    subgraph "Evaluation System"
        Config["Configuration System"]
        
        subgraph "Evaluation Scripts"
            VQAEval["eval_vqa.py"]
            RefEval["eval_ref.py"]
            EvalUtils["eval_utils.py"]
        end
        
        subgraph "VQA Datasets"
            OKVQA["OKVQA"]
            VizWiz["VizWiz"]
            IconQA["IconQA"]
            GQA["GQA"]
            VSR["VSR"]
            HM["Hateful Memes"]
        end
        
        subgraph "Referring Expression Datasets"
            RefCOCO["RefCOCO"]
            RefCOCOPlus["RefCOCO+"]
            RefCOCOg["RefCOCOg"]
        end
        
        Model["MiniGPT-4/v2 Model"]
        Results["Results JSON Files"]
    end
    
    Config --> VQAEval
    Config --> RefEval
    EvalUtils --> VQAEval
    EvalUtils --> RefEval
    
    VQADatasets["VQA Datasets"] --> VQAEval
    RefDatasets["Ref Datasets"] --> RefEval
    
    VQAEval --> Results
    RefEval --> Results
    
    Model --> VQAEval
    Model --> RefEval
    
    VQADatasets --> OKVQA
    VQADatasets --> VizWiz
    VQADatasets --> IconQA
    VQADatasets --> GQA
    VQADatasets --> VSR
    VQADatasets --> HM
    
    RefDatasets --> RefCOCO
    RefDatasets --> RefCOCOPlus
    RefDatasets --> RefCOCOg
```

Sources: [eval_scripts/EVAL_README.md](), [eval_scripts/eval_vqa.py](), [eval_scripts/eval_ref.py](), [eval_configs/minigptv2_benchmark_evaluation.yaml]()

## Evaluation Datasets

The evaluation framework supports multiple datasets for comprehensive assessment across different vision-language tasks.

### Visual Question Answering Datasets

| Dataset | Description | Task Type |
|---------|-------------|-----------|
| OKVQA | Questions requiring outside knowledge beyond the image | Knowledge-based VQA |
| VizWiz | Images taken by visually impaired users | Real-world accessibility |
| IconQA | Questions about diagrams, charts, and icons | Abstract reasoning |
| GQA | Compositional questions requiring multi-step reasoning | Reasoning |
| VSR | Visual spatial reasoning | Spatial reasoning |
| HM (Hateful Memes) | Detecting hate speech in memes | Classification |

### Referring Expression Datasets

| Dataset | Description | Evaluation Splits |
|---------|-------------|-------------------|
| RefCOCO | Standard referring expressions | val, testA, testB |
| RefCOCO+ | Expressions avoiding location words | val, testA, testB |
| RefCOCOg | More complex, longer expressions | val, test |

Sources: [eval_scripts/EVAL_README.md:6-14](), [eval_scripts/eval_ref.py:29-31]()

## Dataset Organization

The evaluation datasets should be organized in a specific directory structure, referenced by the environment variable `${MINIGPTv2_EVALUATION_DATASET}`:

```
${MINIGPTv2_EVALUATION_DATASET}
├── gqa
│   └── test_balanced_questions.json
│   ├── testdev_balanced_questions.json
│   ├── gqa_images
├── hateful_meme
│   └── hm_images
│   ├── dev.jsonl
├── iconvqa
│   └── iconvqa_images
│   ├── choose_text_val.json
├── vizwiz
│   └── vizwiz_images
│   ├── val.json
├── vsr
│   └── vsr_images
├── okvqa
│   ├── okvqa_test_split.json
│   ├── mscoco_val2014_annotations_clean.json
│   ├── OpenEnded_mscoco_val2014_questions_clean.json
├── refcoco
│   └── instances.json
│   ├── refs(google).p
│   ├── refs(unc).p
├── refcoco+
│   └── instances.json
│   ├── refs(unc).p
├── refercocog
│   └── instances.json
│   ├── refs(google).p
│   ├── refs(und).p
```

Sources: [eval_scripts/EVAL_README.md:16-51]()

## Evaluation Workflow

The evaluation process follows a standardized workflow across both VQA and referring expression tasks.

```mermaid
sequenceDiagram
    participant Config as "Configuration System"
    participant Eval as "Evaluation Script"
    participant Model as "MiniGPT-4/v2 Model"
    participant Dataset as "Dataset Loader"
    participant Results as "Results Storage"
    
    Config->>Eval: Load configuration (paths, parameters)
    Eval->>Model: Initialize model with checkpoint
    Eval->>Dataset: Load evaluation dataset
    
    loop For each batch of samples
        Dataset->>Eval: Provide images and questions/expressions
        Eval->>Model: Prepare conversation template
        Eval->>Model: Generate responses
        Model->>Eval: Return answers/bounding boxes
        Eval->>Eval: Process and evaluate responses
    end
    
    Eval->>Results: Save predictions and metrics to JSON
    Eval->>Eval: Print evaluation metrics
```

Sources: [eval_scripts/eval_vqa.py:34-251](), [eval_scripts/eval_ref.py:34-128]()

## Configuration System

The evaluation system uses YAML configuration files to specify model parameters, dataset paths, and evaluation settings.

### Configuration Example

```yaml
model:
  arch: minigpt_v2
  model_type: pretrain
  max_txt_len: 500
  end_sym: "</s>"
  low_resource: False
  prompt_template: '[INST] {} [/INST]'
  llama_model: ""  # Path to LLaMA model
  ckpt: ""         # Path to checkpoint
  lora_r: 64
  lora_alpha: 16

evaluation_datasets:
  refcoco:
    eval_file_path: /path/to/eval/annotation/path  
    img_path: /path/to/eval/image/path      
    max_new_tokens: 20
    batch_size: 10
  # Other datasets follow similar structure...

run:
  task: image_text_pretrain
  name: minigptv2_evaluation
  save_path: /path/to/save/folder_path
```

Sources: [eval_configs/minigptv2_benchmark_evaluation.yaml]()

## Running Evaluations

### Environment Setup

Before running evaluations, set the Python path to include the MiniGPT-4 repository:

```bash
export PYTHONPATH=$PYTHONPATH:/path/to/directory/of/MiniGPT-4
```

### VQA Evaluation

To evaluate on VQA tasks:

```bash
torchrun --master-port ${port} --nproc_per_node 1 eval_vqa.py \
 --cfg-path ${cfg_path} --dataset okvqa,vizwiz,iconvqa,gqa,vsr,hm
```

The script processes each specified dataset, generating answers for questions and computing accuracy metrics:

```mermaid
flowchart TD
    subgraph "VQA Evaluation Pipeline"
        init["Initialize model and processors"]
        load["Load dataset and create dataloader"]
        process["Process batches of images and questions"]
        generate["Generate answers using model"]
        evaluate["Calculate accuracy metrics"]
        save["Save results to JSON"]
    end
    
    config["Configuration YAML"] --> init
    init --> load
    load --> process
    process --> generate
    generate --> evaluate
    evaluate --> save
    
    datasets{{"Dataset selection"}} --> load
    
    subgraph "Dataset Processing Code Paths"
        okvqa["OKVQAEvalData"]
        vizwiz["VizWizEvalData"]
        iconqa["IconQAEvalData"]
        gqa["GQAEvalData"]
        vsr["VSREvalData"]
        hm["HMEvalData"]
    end
    
    datasets --> okvqa
    datasets --> vizwiz
    datasets --> iconqa
    datasets --> gqa
    datasets --> vsr
    datasets --> hm
```

Sources: [eval_scripts/eval_vqa.py:33-252](), [eval_scripts/EVAL_README.md:87-100]()

### Referring Expression Evaluation

To evaluate on referring expression tasks:

```bash
torchrun --master-port ${port} --nproc_per_node 1 eval_ref.py \
 --cfg-path ${cfg_path} --dataset refcoco,refcoco+,refcocog --resample
```

The referring expression evaluation includes:
- Generating bounding box coordinates in format `{<x1><y1><x2><y2>}`
- Computing IoU (Intersection over Union) between predictions and ground truth
- Optional resampling for cases where valid bounding boxes aren't generated

```mermaid
flowchart TD
    subgraph "Referring Expression Evaluation"
        init["Initialize model and processors"]
        load["Load dataset for each split"]
        process["Process images and ref expressions"]
        generate["Generate bounding box coordinates"]
        validate["Validate coordinate format"]
        resample["Resample failures (optional)"]
        iou["Compute IoU metrics"]
        save["Save results to JSON"]
    end
    
    config["Configuration YAML"] --> init
    init --> load
    load --> process
    process --> generate
    generate --> validate
    
    validate -->|Valid format| iou
    validate -->|Invalid format| resample
    resample --> generate
    
    iou --> save
    
    subgraph "Code Components"
        refdata["RefCOCOEvalData"]
        computeIoU["computeIoU function"]
        regex["Regex pattern validation"]
    end
    
    load --> refdata
    iou --> computeIoU
    validate --> regex
```

Sources: [eval_scripts/eval_ref.py:33-128](), [eval_scripts/EVAL_README.md:73-84](), [minigpt4/common/eval_utils.py:64-76]()

## Evaluation Metrics

### VQA Metrics

The VQA evaluation uses standard metrics from the VQA evaluation tools:

- **Accuracy**: The primary metric for VQA tasks
- Special handling for different answer types in datasets like OKVQA, VizWiz
- Binary classification accuracy for tasks like Hateful Memes

### Referring Expression Metrics

For referring expression tasks, the primary metrics include:

- **IoU (Intersection over Union)**: Measures overlap between predicted and ground truth bounding boxes
- **Success Rate**: Percentage of predictions with IoU > 0.5
- Results reported per dataset split (val, testA, testB)

Sources: [minigpt4/common/eval_utils.py:64-76](), [eval_scripts/eval_ref.py:122-128](), [minigpt4/common/vqa_tools/VQA/PythonEvaluationTools/vqaEvaluation/vqaEval.py:69-128]()

## Evaluation Components and Implementation

### Core Evaluation Utilities

The `eval_utils.py` module provides essential utilities for evaluation:

- `eval_parser()`: Parses command-line arguments
- `prepare_texts()`: Prepares texts with conversation templates
- `init_model()`: Initializes the model from configuration
- `computeIoU()`: Calculates IoU between two bounding boxes

Sources: [minigpt4/common/eval_utils.py:17-76]()

### VQA Evaluation Implementation

The VQA evaluation in `eval_vqa.py` follows a consistent pattern for each dataset:
1. Load dataset configuration from YAML
2. Initialize dataset-specific evaluation class
3. Create dataloader for batch processing
4. Generate responses using the model
5. Process predictions and calculate metrics
6. Save results to JSON file

Different VQA datasets have specialized handling:
- OKVQA: Uses VQA evaluation tools
- VizWiz: Handles multiple ground truth answers
- IconQA: Uses multiple-choice format
- GQA: Handles short-answer format
- VSR: Simple match-based accuracy
- Hateful Memes: Binary classification

Sources: [eval_scripts/eval_vqa.py:41-252]()

### Referring Expression Evaluation Implementation

The referring expression evaluation in `eval_ref.py`:
1. Processes each dataset and split (RefCOCO, RefCOCO+, RefCOCOg)
2. Generates bounding box coordinates in standard format
3. Validates outputs with regex pattern matching
4. Optionally resamples failed generations
5. Normalizes predictions to image dimensions
6. Computes IoU and success rate metrics

Sources: [eval_scripts/eval_ref.py:46-128]()

## Result Interpretation

The evaluation scripts generate JSON results that include:
- Predictions from the model
- Ground truth answers/coordinates
- Evaluation metrics

Example output format for VQA evaluation:
```json
[
  {
    "answer": "model generated answer",
    "question_id": 123456
  },
  ...
]
```

Example output format for referring expression evaluation:
```json
{
  "image_id1": ["{<x1><y1><x2><y2>}", ...],
  "image_id2": ["{<x1><y1><x2><y2>}", ...],
  ...
}
```

For more detailed information about specific evaluation tasks:
- For VQA evaluation details, see [VQA Evaluation](#5.1)
- For referring expression evaluation details, see [Referring Expression Evaluation](#5.2)

Sources: [eval_scripts/eval_vqa.py:68-70, 112-114, 173-175, 204-206, 250-252](), [eval_scripts/eval_ref.py:91-93]()

---

