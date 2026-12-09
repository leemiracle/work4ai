<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/CLAP · page 4 Evaluation System · fetched 2026-12-09 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [class_labels/VGGSound_class_labels_indices.json](class_labels/VGGSound_class_labels_indices.json)
- [src/laion_clap/evaluate/eval_retrieval_main.py](src/laion_clap/evaluate/eval_retrieval_main.py)
- [src/laion_clap/evaluate/eval_zeroshot_classification.py](src/laion_clap/evaluate/eval_zeroshot_classification.py)

</details>



The Evaluation System in the LAION-AI/CLAP repository provides a standardized framework for assessing the performance of trained CLAP (Contrastive Language-Audio Pretraining) models. This document describes the system's architecture, implementation details, and usage patterns for evaluating CLAP models using various metrics and methodologies.

For information about training CLAP models, see [Training System](#3). For details about the core CLAP module implementation, see [CLAP Core Module](#2).

## System Overview

The Evaluation System offers multiple approaches to assess how well a CLAP model has learned to align audio and text representations:

1. **Zero-Shot Classification**: Evaluates the model's ability to classify audio samples into categories without explicit training on those categories.
2. **Retrieval Evaluation**: Measures the model's performance in retrieving the correct text description for an audio sample (or vice versa).
3. **Linear Probe Evaluation**: Assesses representation quality by training a simple linear classifier on top of frozen audio embeddings.

**Evaluation System Architecture**
```mermaid
graph TD
    subgraph "Evaluation System"
        ModuleFactory["create_model()"] --> ZeroShot["eval_zeroshot_classification()"]
        ModuleFactory --> Retrieval["eval_retrieval_main()"]
        ModuleFactory --> LinearProbe["eval_linear_probe()"]
        
        ClassLabels["Class Label Mappings<br>(JSON files)"] --> ZeroShot
        ClassLabels --> LinearProbe
        
        DataLoader["get_data()"] --> ZeroShot
        DataLoader --> Retrieval
        DataLoader --> LinearProbe
        
        ZeroShot --> ZSMetrics["Zero-shot metrics:<br>R@k, mAP@10, mean/median rank"]
        Retrieval --> RetMetrics["Retrieval metrics:<br>R@k, mAP@10, mean/median rank"]
        LinearProbe --> LPMetrics["Linear probe metrics:<br>Accuracy"]
    end
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py](), [src/laion_clap/evaluate/eval_retrieval_main.py]()

## Zero-Shot Classification Evaluation

Zero-shot classification evaluates how well the model can classify audio into categories it wasn't explicitly trained on, using text descriptions of these categories.

**Zero-Shot Classification Process**
```mermaid
sequenceDiagram
    participant AD as "Audio Data"
    participant EM as "CLAP Model"
    participant CL as "Class Labels"
    
    Note over AD,CL: Initialization
    AD->>EM: Load audio samples
    CL->>EM: Generate text prompts (e.g. "This is a sound of [class]")
    
    Note over EM: Embedding Extraction
    EM->>EM: Extract audio embeddings
    EM->>EM: Extract text embeddings
    
    Note over EM: Similarity Computation
    EM->>EM: Compute similarities (logit_scale * audio_emb @ text_emb.T)
    
    Note over EM: Evaluation
    EM->>EM: Rank similarities
    EM->>EM: Calculate metrics (R@k, mAP@10, etc.)
```

The implementation in [`eval_zeroshot_classification.py`](src/laion_clap/evaluate/eval_zeroshot_classification.py) performs the following steps:

1. Loads a pre-trained CLAP model using `create_model()`
2. Prepares the evaluation dataset with `get_data()`
3. Extracts audio embeddings from test samples
4. Creates text prompts for each class (e.g., "This is a sound of [class_name]")
5. Extracts text embeddings for these prompts
6. Computes similarity scores between audio and text embeddings
7. Calculates evaluation metrics

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:28-92]()

## Retrieval Evaluation

Retrieval evaluation assesses the model's ability to match audio samples with their correct text descriptions in a bidirectional manner.

**Retrieval Evaluation Process**
```mermaid
sequenceDiagram
    participant AD as "Audio Data"
    participant EM as "CLAP Model"
    participant TD as "Text Descriptions"
    
    Note over AD,TD: Feature Extraction
    AD->>EM: Extract audio features
    TD->>EM: Extract text features
    
    Note over EM: Similarity Computation
    EM->>EM: Normalize features
    EM->>EM: Get logit scale factors
    EM->>EM: Compute audio-to-text similarities
    EM->>EM: Compute text-to-audio similarities
    
    Note over EM: Metric Calculation
    EM->>EM: Calculate Recall@k (k=1,5,10)
    EM->>EM: Calculate mAP@10
    EM->>EM: Calculate mean/median ranks
```

The implementation in [`eval_retrieval_main.py`](src/laion_clap/evaluate/eval_retrieval_main.py) follows a similar approach to zero-shot classification, but focuses on the retrieval capability of the model.

Sources: [src/laion_clap/evaluate/eval_retrieval_main.py]()

## Evaluation Metrics

The Evaluation System calculates several metrics to assess model performance:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Recall@k | Percentage of queries where the correct match is in the top k results | `metrics[f"{args.datasetnames[0]}_R@{k}"] = np.mean(preds < k)` |
| mAP@10 | Mean Average Precision at 10, considering only the top 10 retrievals | `metrics[f"{args.datasetnames[0]}_mAP@10"] = np.mean(np.where(preds < 10, 1 / (preds + 1), 0.0))` |
| Mean Rank | Average position of the correct match in the ranked list | `metrics[f"{args.datasetnames[0]}_mean_rank"] = preds.mean() + 1` |
| Median Rank | Median position of the correct match in the ranked list | `metrics[f"{args.datasetnames[0]}_median_rank"] = np.floor(np.median(preds)) + 1` |

These metrics provide different perspectives on the model's performance:
- Lower mean/median ranks indicate better performance
- Higher Recall@k and mAP@10 values indicate better performance

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:77-82]()

## Technical Implementation Details

### Class Label Mappings

The Evaluation System relies on class label mappings stored in JSON files, which define the categories for zero-shot classification:

```json
{"people crowd": 0, "playing mandolin": 1, "pumping water": 2, ...}
```

Each mapping associates a text description with a numerical index. These mappings are used to generate text prompts for evaluation.

Sources: [class_labels/VGGSound_class_labels_indices.json]()

### Audio-Text Similarity Computation

The similarity between audio and text embeddings is computed using:

```
logits_per_audio = (logit_scale_a * all_audio_features @ all_text_features.t())
```

Where:
- `logit_scale_a` is a learned scaling factor
- `all_audio_features` are normalized audio embeddings
- `all_text_features` are normalized text embeddings
- `@` represents matrix multiplication

This computation occurs in both zero-shot classification and retrieval evaluation.

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:68]()

### Text Prompt Generation

For zero-shot classification, text prompts are generated using templates:

```python
# For GTZAN dataset
all_texts = [f"This is a {t} song." for t in args.class_index_dict.keys()]

# For other datasets
all_texts = [f"This is a sound of {t}." for t in args.class_index_dict.keys()]
```

These prompts are used to extract text embeddings that represent each class.

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:49-52]()

## Running Evaluations

### Zero-Shot Classification Evaluation

To run zero-shot classification evaluation:

1. Ensure you have a trained CLAP model checkpoint
2. Run the evaluation script:

```bash
python src/laion_clap/evaluate/eval_zeroshot_classification.py \
    --pretrained /path/to/checkpoint.pt \
    --datasetnames ESC50 \
    --dataset_type webdataset \
    --datasetpath /path/to/datasets
```

### Retrieval Evaluation

To run retrieval evaluation:

```bash
python src/laion_clap/evaluate/eval_retrieval_main.py \
    --pretrained /path/to/checkpoint.pt \
    --datasetnames AudioCaps \
    --dataset_type webdataset \
    --datasetpath /path/to/datasets
```

### Integration with Training Pipeline

The evaluation system is designed to be used both:
1. As standalone evaluation scripts for pre-trained models
2. Integrated within the training loop to monitor model performance during training

**Evaluation Integration with Training**
```mermaid
graph LR
    subgraph "Training Loop"
        Train["train_one_epoch()"] --> Checkpoint["Save checkpoint"]
        Checkpoint --> Evaluate["evaluate()"]
        Evaluate --> Metrics["Log metrics"]
        Metrics --> Train
    end
    
    subgraph "Post-Training Evaluation"
        Checkpoint --> StandaloneEval["eval_zeroshot_classification.py<br>eval_retrieval_main.py"]
        StandaloneEval --> DetailedMetrics["Detailed performance analysis"]
    end
```

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:95-261](), [src/laion_clap/evaluate/eval_retrieval_main.py:91-257]()

## Extending the Evaluation System

To add new evaluation datasets:
1. Create appropriate class label mappings in JSON format
2. Ensure the dataset is available in the expected format
3. Pass the dataset name to the evaluation scripts

To add new evaluation metrics:
1. Calculate the new metric in the `evaluate_zeroshot` function
2. Add the metric to the metrics dictionary
3. Update logging to include the new metric

Sources: [src/laion_clap/evaluate/eval_zeroshot_classification.py:28-92]()

---

