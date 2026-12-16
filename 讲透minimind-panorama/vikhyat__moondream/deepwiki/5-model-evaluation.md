<!-- source: DeepWiki mcp.deepwiki.com · repo vikhyat/moondream · page 5 Model Evaluation · fetched 2026-11-26 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/eval/coco_map.py](moondream/eval/coco_map.py)
- [moondream/eval/docvqa.py](moondream/eval/docvqa.py)
- [moondream/eval/eval_all.py](moondream/eval/eval_all.py)
- [moondream/eval/naturalbench.py](moondream/eval/naturalbench.py)
- [moondream/eval/pope.py](moondream/eval/pope.py)
- [moondream/eval/tallyqa.py](moondream/eval/tallyqa.py)
- [moondream/eval/utils.py](moondream/eval/utils.py)

</details>



This document covers the comprehensive evaluation framework for testing Moondream model performance across multiple vision-language benchmarks. The evaluation system measures capabilities including document understanding, visual question answering, object detection, counting, and hallucination detection.

For information about model training and finetuning, see [Finetuning](#6). For core model architecture details, see [Core Architecture](#2).

## Overview

The Moondream evaluation framework consists of modular benchmark implementations that test different aspects of vision-language understanding. The system is orchestrated through the `eval_all` function and supports both individual benchmark execution and comprehensive evaluation suites.

### Evaluation Architecture

```mermaid
graph TB
    subgraph "Orchestration Layer"
        EVALALL["eval_all()"]
        CREATE["create_model()"]
    end
    
    subgraph "VQA Benchmarks"
        DOCVQA["eval_docvqa()"]
        TEXTVQA["eval_textvqa()"] 
        CHARTQA["eval_chartqa()"]
        REALWORLD["eval_realworldqa()"]
        MMSTAR["eval_mmstar()"]
        NATURAL["eval_naturalbench()"]
        TALLY["eval_tallyqa()"]
    end
    
    subgraph "Object Detection"
        COCO["eval_coco_map()"]
    end
    
    subgraph "Hallucination Detection"  
        POPE["evaluate_pope()"]
    end
    
    subgraph "Specialized Tasks"
        COUNT["eval_countbenchqa()"]
    end
    
    subgraph "Core Model"
        MODEL["MoondreamModel"]
        ENCODE["encode_image()"]
        QUERY["query()"]
        DETECT["detect()"]
    end
    
    EVALALL --> CREATE
    CREATE --> MODEL
    EVALALL --> DOCVQA
    EVALALL --> TEXTVQA
    EVALALL --> CHARTQA
    EVALALL --> REALWORLD
    EVALALL --> MMSTAR
    EVALALL --> NATURAL
    EVALALL --> TALLY
    EVALALL --> COCO
    EVALALL --> POPE
    EVALALL --> COUNT
    
    DOCVQA --> MODEL
    TEXTVQA --> MODEL
    CHARTQA --> MODEL
    REALWORLD --> MODEL
    MMSTAR --> MODEL
    NATURAL --> MODEL
    TALLY --> MODEL
    COCO --> MODEL
    POPE --> MODEL
    COUNT --> MODEL
    
    MODEL --> ENCODE
    MODEL --> QUERY
    MODEL --> DETECT
```

**Sources:** [moondream/eval/eval_all.py:1-67]()

### Evaluation Data Flow

```mermaid
graph LR
    subgraph "Input Processing"
        IMG["Image"]
        QUESTION["Question/Prompt"]
        DATASET["Dataset Loader"]
    end
    
    subgraph "Model Inference"
        ENCODEIMG["model.encode_image()"]
        QUERYMODEL["model.query()"]
        DETECTMODEL["model.detect()"]
    end
    
    subgraph "Scoring"
        VQASCORER["VQAScorer"]
        ANLS["get_anls()"]
        IOU["calculate_iou()"]
        MAP["calculate_map()"]
    end
    
    subgraph "Results"
        METRICS["Accuracy/ANLS/mAP"]
        DETAILS["Detailed Results"]
    end
    
    DATASET --> IMG
    DATASET --> QUESTION
    IMG --> ENCODEIMG
    ENCODEIMG --> QUERYMODEL
    ENCODEIMG --> DETECTMODEL
    QUESTION --> QUERYMODEL
    
    QUERYMODEL --> VQASCORER
    QUERYMODEL --> ANLS
    DETECTMODEL --> IOU
    IOU --> MAP
    
    VQASCORER --> METRICS
    ANLS --> METRICS
    MAP --> METRICS
    METRICS --> DETAILS
```

**Sources:** [moondream/eval/utils.py:1-257](), [moondream/eval/docvqa.py:14-19](), [moondream/eval/coco_map.py:116-129]()

## Document Understanding Evaluation

### DocVQA Benchmark

The `eval_docvqa` function evaluates document understanding capabilities using the DocVQA dataset. It measures the model's ability to answer questions about document images using the ANLS (Average Normalized Levenshtein Similarity) metric.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Dataset | DocVQA validation split | `load_dataset("vikhyatk/docvqa-val", split="validation")` |
| Metric | ANLS scoring | `get_anls()` function with edit distance |
| Prompt Suffix | Constrain answer format | `" The answer should be a short text span taken verbatim from the document."` |

The evaluation process:

1. Load document images and question-answer pairs
2. Encode each image using `model.encode_image()`
3. Query the model with question + suffix prompt
4. Calculate ANLS score against ground truth answers
5. Return average ANLS and detailed results

```mermaid
graph TD
    subgraph "DocVQA Pipeline"
        DOCDATA["DocVQA Dataset"]
        IMGENC["Image Encoding"]
        PROMPT["Question + SUFFIX"]
        QUERY["model.query()"]
        ANLS["get_anls()"]
        RESULT["ANLS Score"]
    end
    
    DOCDATA --> IMGENC
    DOCDATA --> PROMPT
    IMGENC --> QUERY
    PROMPT --> QUERY
    QUERY --> ANLS
    ANLS --> RESULT
```

**Sources:** [moondream/eval/docvqa.py:22-63]()

### ANLS Metric Implementation

The ANLS metric normalizes edit distance between predicted and ground truth answers:

```python
def get_anls(s1, s2):
    s1 = s1.lower().strip()
    s2 = s2.lower().strip()
    iou = 1 - editdistance.eval(s1, s2) / max(len(s1), len(s2))
    anls = iou if iou >= 0.5 else 0.0
    return anls
```

**Sources:** [moondream/eval/docvqa.py:14-19]()

## Object Detection Evaluation

### COCO mAP Evaluation

The `eval_coco_map` function evaluates object detection performance using the COCO validation dataset. It calculates mean Average Precision (mAP) at IoU threshold 0.5.

| Component | Value | Description |
|-----------|-------|-------------|
| Dataset | `moondream/coco-val-2017-bbox-cleaned` | Cleaned COCO validation set |
| Classes | 108 COCO classes | Defined in `coco_classes` list |
| IoU Threshold | 0.5 | Intersection over Union threshold |
| Confidence | 1.0 | Default confidence for all detections |

```mermaid
graph TB
    subgraph "COCO mAP Pipeline"
        COCODATA["COCO Dataset"]
        GTBOXES["Ground Truth Boxes"]
        MODELDET["model.detect()"]
        PREDBOXES["Predicted Boxes"]
        IOUMATCH["IoU Matching"]
        MAP["calculate_map()"]
        TOTALMAP["Total mAP"]
    end
    
    COCODATA --> GTBOXES
    COCODATA --> MODELDET
    MODELDET --> PREDBOXES
    GTBOXES --> IOUMATCH
    PREDBOXES --> IOUMATCH
    IOUMATCH --> MAP
    MAP --> TOTALMAP
```

**Sources:** [moondream/eval/coco_map.py:222-291]()

### IoU and mAP Calculation

The evaluation implements standard object detection metrics:

- **IoU Calculation**: Intersection over Union between predicted and ground truth boxes
- **mAP Calculation**: Average Precision across confidence thresholds and recall levels
- **Box Matching**: Greedy matching of predictions to ground truth based on IoU threshold

**Sources:** [moondream/eval/coco_map.py:116-208]()

## Hallucination Detection

### POPE Evaluation

The POPE (Polling-based Object Probing Evaluation) benchmark tests the model's tendency to hallucinate objects that are not present in images. It uses yes/no questions across three difficulty levels.

| Split | Description | Evaluation Focus |
|-------|-------------|------------------|
| Random | Randomly selected objects | Basic hallucination detection |
| Popular | Frequently occurring objects | Common object hallucination |
| Adversarial | Objects likely to be hallucinated | Challenging hallucination cases |

The evaluation measures binary accuracy for each split:

```python
prompt = f"{question}\nAnswer yes or no."
model_answer = model.query(encoded_image, prompt)["answer"].strip()
correct = model_answer.lower() == answer.lower()
```

**Sources:** [moondream/eval/pope.py:11-55]()

## Counting and Numerical Reasoning

### TallyQA Evaluation

The `eval_tallyqa` function evaluates counting capabilities using questions that require precise numerical answers. It distinguishes between simple and complex counting scenarios.

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Simple Accuracy | Performance on straightforward counting | Exact match on simple questions |
| Full Accuracy | Overall counting performance | Exact match on all questions |

The evaluation uses a specific prompt prefix to constrain the answer format:

```python
PREFIX = "Look at the image carefully and count the objects. Answer with just a number, without any additional text. "
```

**Sources:** [moondream/eval/tallyqa.py:14-61]()

## Natural Language Understanding

### NaturalBench Evaluation

The `eval_naturalbench` function evaluates natural language understanding across different image-question combinations. It measures accuracy at multiple granularities:

| Accuracy Type | Description | Evaluation Method |
|---------------|-------------|-------------------|
| Overall | All individual answers | Per-answer accuracy |
| Image | Consistency across images | Both questions correct per image |
| Question | Consistency across questions | Both images correct per question |
| Group | Complete consistency | All four combinations correct |

**Sources:** [moondream/eval/naturalbench.py:10-83]()

## VQA Scoring Infrastructure

### VQAScorer Class

The `VQAScorer` class implements standardized VQA evaluation logic with text preprocessing and scoring:

```mermaid
graph LR
    subgraph "VQAScorer Processing"
        INPUT["Input Answer"]
        PUNCT["process_punctuation()"]
        DIGIT["process_digit_article()"]
        CONTRACTS["Contractions Handling"]
        SCORE["compute_score()"]
        OUTPUT["VQA Score"]
    end
    
    INPUT --> PUNCT
    PUNCT --> DIGIT
    DIGIT --> CONTRACTS
    CONTRACTS --> SCORE
    SCORE --> OUTPUT
```

Key preprocessing steps:
- Punctuation normalization
- Article removal (`a`, `an`, `the`)
- Number word conversion (`one` → `1`)
- Contraction expansion

**Sources:** [moondream/eval/utils.py:5-257]()

## Running Evaluations

### Individual Benchmark Execution

Each evaluation module can be run independently:

```bash
python -m moondream.eval.docvqa --model /path/to/model --debug
python -m moondream.eval.pope --model /path/to/model
python -m moondream.eval.coco_map --model /path/to/model --debug
```

### Comprehensive Evaluation Suite

The `eval_all` function orchestrates all benchmarks:

```python
def eval_all(model, skip=[]):
    evals = {
        "countbenchqa": eval_countbenchqa,
        "pope": evaluate_pope,
        "realworldqa": eval_realworldqa,
        "chartqa": eval_chartqa,
        "mmstar": eval_mmstar,
        "docvqa": eval_docvqa,
        "coco_map": eval_coco_map,
        "textvqa": eval_textvqa,
        "naturalbench": eval_naturalbench,
        "tallyqa": eval_tallyqa,
    }
```

**Sources:** [moondream/eval/eval_all.py:30-52]()

### Device Configuration

All evaluation scripts include automatic device selection:

```python
if torch.cuda.is_available():
    torch.set_default_device("cuda")
elif torch.backends.mps.is_available():
    torch.set_default_device("mps")
```

**Sources:** [moondream/eval/docvqa.py:71-74](), [moondream/eval/pope.py:64-67]()

---

