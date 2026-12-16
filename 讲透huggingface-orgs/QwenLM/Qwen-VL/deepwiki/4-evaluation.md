<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VL · page 4 Evaluation · fetched 2026-11-18 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_mm/EVALUATION.md](eval_mm/EVALUATION.md)
- [eval_mm/evaluate_vqa.py](eval_mm/evaluate_vqa.py)

</details>



This page documents the evaluation framework and benchmarks used to assess the performance of Qwen-VL models. It covers the evaluation pipeline, supported benchmarks, metrics, and instructions for running evaluations. For fine-tuning information, see [Fine-tuning](#5).

## Evaluation Framework Overview

Qwen-VL models are evaluated across three main dimensions to comprehensively assess their multimodal capabilities:

1. **Standard Benchmarks** - Evaluates core vision-language tasks like captioning, question answering, and object localization
2. **TouchStone** - Assesses overall text-image dialogue capabilities and human alignment
3. **Additional Multimodal Benchmarks** - Tests broader capabilities through MME and SEED-Bench

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        direction TB
        QwenVLModels["Qwen-VL Models"] --> EvalPipeline["Evaluation Pipeline"]
        EvalPipeline --> StandardBenchmarks["Standard Benchmarks"]
        EvalPipeline --> TouchStone["TouchStone Benchmark"]
        EvalPipeline --> OtherBenchmarks["Additional Benchmarks"]
        
        StandardBenchmarks --> Captioning["Image Captioning"]
        StandardBenchmarks --> GeneralVQA["General VQA"]
        StandardBenchmarks --> TextVQA["Text-oriented VQA"]
        StandardBenchmarks --> RefExp["Referring Expression"]
        
        TouchStone --> ENEval["English Evaluation"]
        TouchStone --> CNEval["Chinese Evaluation"]
        
        OtherBenchmarks --> MME["MME Benchmark"]
        OtherBenchmarks --> SEED["SEED-Bench"]
    end
```

Sources: [README.md:174-193](), [eval_mm/EVALUATION.md:1-9]()

## Evaluation Scripts

Qwen-VL provides dedicated evaluation scripts for different types of tasks:

```mermaid
flowchart LR
    subgraph "Evaluation Scripts"
        direction LR
        evalVQA["evaluate_vqa.py"] --> VQATasks["VQA Tasks\n(VQAv2, OK-VQA, etc.)"]
        evalCaption["evaluate_caption.py"] --> CaptionTasks["Captioning Tasks\n(Flickr30K, NoCaps)"]
        evalGrounding["evaluate_grounding.py"] --> GroundingTasks["Grounding Tasks\n(RefCOCO, RefCOCO+, etc.)"]
        evalMC["evaluate_multiple_choice.py"] --> MCTasks["Multiple Choice Tasks\n(ScienceQA)"]
    end
```

Sources: [eval_mm/EVALUATION.md:1-9](), [eval_mm/evaluate_vqa.py:1-20]()

## Standard Benchmarks

### Image Captioning

Qwen-VL is evaluated on zero-shot image captioning performance using the following datasets:

| Dataset | Description | Metric |
|---------|-------------|--------|
| NoCaps | Novel object captioning | CIDEr |
| Flickr30K | Image description with Karpathy splits | CIDEr, BLEU, etc. |

To evaluate on these datasets, the `evaluate_caption.py` script is used:

```
python -m torch.distributed.launch --use-env \
    --nproc_per_node 8 \
    evaluate_caption.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset flickr \
    --batch-size 8 \
    --num-workers 2
```

Sources: [README.md:196-210](), [eval_mm/EVALUATION.md:10-92]()

### General Visual Question Answering

General VQA benchmarks test the model's ability to answer questions about images:

| Dataset | Description | Metric |
|---------|-------------|--------|
| VQAv2 | General question answering | VQA Score |
| OK-VQA | Knowledge-based VQA | VQA Score |
| GQA | Compositional visual reasoning | Accuracy |
| SciQA-Img | Science domain questions | Accuracy |
| VizWiz | Questions from visually impaired users | VQA Score |

The evaluation is performed using the `evaluate_vqa.py` script:

```
python -m torch.distributed.launch --use-env \
    --nproc_per_node 8 \
    evaluate_vqa.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset vqav2_val \
    --batch-size 8 \
    --num-workers 2
```

Sources: [README.md:202-216](), [eval_mm/EVALUATION.md:94-156](), [eval_mm/evaluate_vqa.py:16-52]()

### Text-oriented Visual Question Answering

Text-oriented VQA benchmarks specifically test the model's ability to recognize and reason about text in images:

| Dataset | Description | Metric |
|---------|-------------|--------|
| TextVQA | Questions about text in images | VQA Score |
| DocVQA | Document understanding | ANLS |
| ChartQA | Chart understanding | Relaxed Accuracy |
| AI2D | Diagram understanding | Accuracy |
| OCR-VQA | OCR-based questions | Accuracy |

These evaluations also use the `evaluate_vqa.py` script with different dataset parameters:

```
python -m torch.distributed.launch --use-env \
    --nproc_per_node 8 \
    evaluate_vqa.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset textvqa_val \
    --batch-size 8 \
    --num-workers 2
```

Sources: [README.md:361-431](), [eval_mm/EVALUATION.md:206-512](), [eval_mm/evaluate_vqa.py:39-109]()

### Referring Expression Comprehension

These benchmarks evaluate the model's ability to localize objects in images based on natural language descriptions:

| Dataset | Description | Splits |
|---------|-------------|--------|
| RefCOCO | Object localization | val, testA, testB |
| RefCOCO+ | No location words | val, testA, testB |
| RefCOCOg | Longer descriptions | val-u, test-u |
| GRIT | General referring expressions | refexp |

Evaluation uses the `evaluate_grounding.py` script:

```
python -m torch.distributed.launch --use-env \
    --nproc_per_node 8 \
    evaluate_grounding.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset refcoco_val \
    --batch-size 8 \
    --num-workers 2
```

Sources: [README.md:432-588](), [eval_mm/EVALUATION.md:560-672]()

## Evaluation Pipeline Architecture

The evaluation pipeline follows a consistent pattern across different benchmarks:

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        direction TB
        DataPrep["Data Preparation"] --> DataLoader["Dataset & DataLoader"]
        DataLoader --> ModelInference["Model Inference"]
        ModelInference --> MetricCalc["Metric Calculation"]
        MetricCalc --> Results["Results Aggregation"]
    end
    
    subgraph "VQA Evaluation Components"
        direction TB
        VQADataset["VQADataset Class"] --> CollateFunc["collate_fn"]
        CollateFunc --> ModelGen["model.generate()"]
        ModelGen --> Answer["Answer Extraction"]
        Answer --> MetricEval["Metric Evaluation\n(VQA Score, ANLS, etc.)"]
    end
```

Sources: [eval_mm/evaluate_vqa.py:182-422]()

## TouchStone Evaluation

TouchStone is a custom benchmark developed to evaluate the overall text-image dialogue capabilities and human alignment of multimodal models. This benchmark works by using GPT-4 as a judge to rate model responses.

Key features of the TouchStone benchmark:

- Covers 300+ images and 800+ questions across 27 categories
- Includes tasks like attribute Q&A, celebrity recognition, poetry writing, multi-image analysis
- Provides detailed human annotations for images that GPT-4 cannot directly view
- Supports both English and Chinese evaluation

Recent results show Qwen-VL-Chat's performance:

| Model | English Score | Chinese Score |
|-------|---------------|---------------|
| PandaGPT | 488.5 | - |
| MiniGPT4 | 531.7 | - |
| InstructBLIP | 552.4 | - |
| LLaMA-AdapterV2 | 590.1 | - |
| LLaVA | 602.7 | - |
| mPLUG-Owl | 605.4 | - |
| VisualGLM | - | 247.1 |
| Qwen-VL-Chat | 645.2 | 401.2 |
| Qwen-VL-Chat-1.1 | 711.6 | 481.7 |

For detailed information about running TouchStone evaluations, see the `touchstone/README.md` file in the repository.

Sources: [README.md:596-623]()

## Additional Multimodal Benchmarks

### MME Benchmark

MME (Multimodal E-valuation) is a comprehensive benchmark for evaluating multimodal large language models across:

- **Perception Tasks**: Existence, count, position, color, poster, celebrity, scene, landmark, artwork, OCR
- **Cognition Tasks**: Commonsense reasoning, numerical calculation, text translation, code reasoning

Qwen-VL-Chat achieves state-of-the-art results on both perception and cognition tracks. Full details and instructions are available in the `eval_mm/mme/EVAL_MME.md` file.

Sources: [README.md:627-638]()

### SEED-Bench

SEED-Bench is a multimodal benchmark containing 19K multiple-choice questions with human annotations. It covers 12 evaluation dimensions for both image and video understanding.

Key features:
- Comprehensive evaluation of visual understanding capabilities
- Support for both image and video inputs
- Multiple-choice format for standardized evaluation

Qwen-VL and Qwen-VL-Chat achieve state-of-the-art results on SEED-Bench. Full evaluation details are in the `eval_mm/seed_bench/EVAL_SEED.md` file.

Sources: [README.md:640-648]()

## Evaluation Metrics

Qwen-VL uses various metrics depending on the task being evaluated:

```mermaid
flowchart TD
    subgraph "Evaluation Metrics"
        direction TB
        Metrics["Metrics"] --> CaptionMetrics["Captioning Metrics"]
        Metrics --> VQAMetrics["VQA Metrics"]
        Metrics --> GroundingMetrics["Grounding Metrics"]
        Metrics --> AlignmentMetrics["Alignment Metrics"]
        
        CaptionMetrics --> CIDEr["CIDEr"]
        CaptionMetrics --> BLEU["BLEU"]
        
        VQAMetrics --> VQAScore["VQA Score"]
        VQAMetrics --> ANLS["ANLS (Doc VQA)"]
        VQAMetrics --> RelaxedAccuracy["Relaxed Accuracy (ChartQA)"]
        VQAMetrics --> ExactAccuracy["Exact Match Accuracy"]
        
        GroundingMetrics --> IoU["IoU-based Accuracy"]
        
        AlignmentMetrics --> TouchStoneScore["TouchStone Score"]
    end
```

Key metrics implementation details:

1. **VQA Score**: Standard metric for VQA that considers answer synonyms and multiple ground truths
2. **ANLS (Average Normalized Levenshtein Similarity)**: Used for document VQA tasks
3. **Relaxed Accuracy**: Used for numerical answers, allowing a 5% error margin
4. **IoU-based Accuracy**: Used for grounding tasks (bounding box prediction)

Sources: [eval_mm/evaluate_vqa.py:113-180]()

## Running Evaluations

### Data Preparation

Before running evaluations, you need to prepare the benchmark datasets. The repository provides detailed data preparation instructions for each benchmark in the `eval_mm/EVALUATION.md` file.

For example, to prepare the Flickr30K dataset:

```bash
mkdir -p data/flickr && cd data/flickr

# download images from https://bryanplummer.com/Flickr30kEntities/

# download converted files
wget https://ofasys-wlcb.oss-cn-wulanchabu.aliyuncs.com/Qwen-VL/evaluation/flickr30k/flickr30k_karpathy_test.json
wget https://ofasys-wlcb.oss-cn-wulanchabu.aliyuncs.com/Qwen-VL/evaluation/flickr30k/flickr30k_karpathy_train.json
```

Sources: [eval_mm/EVALUATION.md:14-28]()

### Execution Commands

Each benchmark has specific execution commands using the appropriate evaluation script. Generally, the evaluation scripts support distributed evaluation using PyTorch's distributed data parallel.

Basic command structure:

```bash
python -m torch.distributed.launch --use-env \
    --nproc_per_node ${NPROC_PER_NODE:-8} \
    --nnodes ${WORLD_SIZE:-1} \
    --node_rank ${RANK:-0} \
    --master_addr ${MASTER_ADDR:-127.0.0.1} \
    --master_port ${MASTER_PORT:-12345} \
    evaluate_TASK.py \
    --checkpoint /PATH/TO/CHECKPOINT \
    --dataset DATASET_NAME \
    --batch-size BATCH_SIZE \
    --num-workers NUM_WORKERS
```

where:
- `evaluate_TASK.py` is one of: `evaluate_caption.py`, `evaluate_vqa.py`, `evaluate_grounding.py`, `evaluate_multiple_choice.py`
- `DATASET_NAME` is the specific dataset identifier (e.g., "flickr", "vqav2_val", "refcoco_val")
- `/PATH/TO/CHECKPOINT` is the path to the Qwen-VL model checkpoint

Sources: [eval_mm/EVALUATION.md:32-48](), [eval_mm/evaluate_vqa.py:254-422]()

## Evaluation System Architecture

The evaluation system is designed to work with distributed computing environments to efficiently process large benchmark datasets:

```mermaid
flowchart TD
    subgraph "Evaluation System Architecture"
        direction TB
        ModelLoad["Load Model & Tokenizer"] --> DatasetInit["Initialize Dataset"]
        DatasetInit --> DistributedSampler["InferenceSampler (Distributed)"]
        DistributedSampler --> DataLoaderSetup["DataLoader Setup"]
        DataLoaderSetup --> ModelInference["Model Inference Loop"]
        ModelInference --> GatherResults["Gather Distributed Results"]
        GatherResults --> MetricCalculation["Calculate Metrics"]
    end
```

Key components:
1. **Dataset Classes**: Custom implementations for each benchmark type
2. **InferenceSampler**: Handles distributed dataset partitioning
3. **Distributed Evaluation**: Uses PyTorch's distributed module for parallel processing
4. **Results Aggregation**: Collects results from all distributed processes
5. **Metric Calculation**: Task-specific metrics implementation

Sources: [eval_mm/evaluate_vqa.py:193-252](), [eval_mm/evaluate_vqa.py:361-422]()

## Integration With Development Workflow

The evaluation framework is designed to facilitate model improvement through iterative development:

```mermaid
flowchart LR
    subgraph "Model Development Cycle"
        direction LR
        ModelTraining["Model Training"] --> Evaluation["Comprehensive Evaluation"]
        Evaluation --> Analysis["Performance Analysis"]
        Analysis --> ModelRefinement["Model Refinement"]
        ModelRefinement --> ModelTraining
    end
```

The evaluation results from this framework have been critical to showcasing Qwen-VL's capabilities, showing its competitive performance against other state-of-the-art models across diverse benchmarks. The model's performance on these benchmarks validates its effectiveness as a versatile vision-language model.

Sources: [README.md:195-649]()

---

