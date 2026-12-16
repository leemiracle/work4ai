<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/albert · page 3 Pre-training Pipeline · fetched 2026-11-24 -->

# Pre-training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [run_pretraining.py](run_pretraining.py)
- [run_pretraining_test.py](run_pretraining_test.py)

</details>



This document describes the pre-training pipeline for ALBERT (A Lite BERT) models. The pipeline focuses on the process of training ALBERT models from scratch using masked language modeling (MLM) and sentence order prediction (SOP) objectives. For information about fine-tuning pre-trained models on downstream tasks, see [Fine-tuning Systems](#4).

## 1. Pre-training Pipeline Overview

The ALBERT pre-training pipeline takes raw text data that has been converted to TFRecord format and trains a model to learn contextual representations through self-supervised learning objectives. The pipeline handles data ingestion, model configuration, training loop execution, evaluation, and checkpoint management.

```mermaid
flowchart TD
    subgraph "Pre-training Pipeline"
        direction TB
        InputData["TFRecord Files"] --> InputFn["input_fn_builder"]
        InputFn --> TPUEstimator["TPUEstimator"]
        
        AlbertConfig["AlbertConfig"] --> ModelFn["model_fn_builder"]
        ModelFn --> TPUEstimator
        
        TPUEstimator --> Training["Training Loop"]
        TPUEstimator --> Evaluation["Evaluation Loop"]
        
        Training --> Checkpoints["Model Checkpoints"]
        Evaluation --> EvalResults["Evaluation Results"]
    end
    
    subgraph "Pre-training Objectives"
        direction TB
        MaskedLM["get_masked_lm_output()"] 
        SentenceOrder["get_sentence_order_output()"]
    end
    
    TPUEstimator --> MaskedLM
    TPUEstimator --> SentenceOrder
```

Sources: [run_pretraining.py:131-291](), [run_pretraining.py:294-361](), [README.md:128-148]()

## 2. Input Data Format and Preparation

Before running the pre-training pipeline, you need to create TFRecord files containing pre-tokenized and properly formatted examples. These records contain the following features:

| Feature Name | Type | Shape | Description |
|--------------|------|-------|-------------|
| `input_ids` | int64 | [max_seq_length] | Token IDs from the vocabulary |
| `input_mask` | int64 | [max_seq_length] | Mask with 1 for real tokens and 0 for padding |
| `segment_ids` | int64 | [max_seq_length] | Segment IDs for sentence A (0) and B (1) |
| `masked_lm_positions` | int64 | [max_predictions_per_seq] | Positions of masked tokens |
| `masked_lm_ids` | int64 | [max_predictions_per_seq] | Original token IDs of masked positions |
| `masked_lm_weights` | float32 | [max_predictions_per_seq] | Weights for masked tokens (typically 1.0) |
| `next_sentence_labels` | int64 | [1] | Labels for sentence order prediction (0/1) |

Note that despite being named `next_sentence_labels` for compatibility reasons, this feature actually represents sentence order labels for ALBERT's sentence order prediction task.

```mermaid
flowchart LR
    subgraph "TFRecord Creation Flow"
        direction LR
        RawText["Raw Text Corpus"] --> TokenizeText["Tokenize Text"]
        TokenizeText --> CreateMasks["Create MLM Masks"]
        CreateMasks --> CreateSegments["Create Segments"]
        CreateSegments --> GenerateTFRecords["Generate TFRecords"]
        GenerateTFRecords --> TFRecordFiles["TFRecord Files"]
    end
    
    subgraph "Data Loading Flow"
        direction TB
        TFRecordFiles --> input_fn["input_fn_builder()"]
        input_fn --> decode_record["_decode_record()"]
        decode_record --> ModelFeatures["Features for Model"]
    end
```

Sources: [run_pretraining.py:380-451](), [run_pretraining.py:454-466](), [run_pretraining_test.py:54-73]()

## 3. ALBERT Model Configuration

The ALBERT model is configured through an `AlbertConfig` object, which defines the architecture parameters. The configuration is typically loaded from a JSON file specified by the `--albert_config_file` flag.

Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `vocab_size` | Size of the vocabulary |
| `embedding_size` | Size of token embeddings |
| `hidden_size` | Size of encoder hidden layers |
| `num_hidden_layers` | Number of transformer layers |
| `num_hidden_groups` | Number of groups for parameter sharing |
| `num_attention_heads` | Number of attention heads |
| `intermediate_size` | Size of intermediate feed-forward layer |
| `hidden_act` | Activation function in hidden layers |
| `hidden_dropout_prob` | Dropout probability for hidden layers |
| `max_position_embeddings` | Maximum sequence length supported |

ALBERT's distinguishing features include factorized embedding parameterization (separating `embedding_size` from `hidden_size`) and cross-layer parameter sharing (controlled by `num_hidden_groups`).

Sources: [run_pretraining.py:34-39](), [run_pretraining_test.py:32-51]()

## 4. Pre-training Objectives

ALBERT uses two self-supervised pre-training objectives:

### 4.1. Masked Language Modeling (MLM)

The MLM task involves randomly masking some percentage of input tokens and predicting the original vocabulary ID of those masked tokens. This is implemented in the `get_masked_lm_output` function.

```mermaid
flowchart TB
    subgraph "Masked Language Modeling"
        direction TB
        Input["Input Tensor"] --> GatherIndexes["gather_indexes()"]
        GatherIndexes --> TransformLayer["Transform Layer"]
        TransformLayer --> LayerNorm["Layer Normalization"]
        LayerNorm --> OutputLayer["Output Layer"]
        OutputLayer --> Logits["Logits"]
        Logits --> Loss["MLM Loss"]
    end
    
    subgraph "MLM Example"
        direction TB
        OriginalText["'The dog is hairy'"] --> MaskedText["'The [MASK] is hairy'"]
        MaskedText --> Prediction["Predict: 'dog'"]
    end
```

Sources: [run_pretraining.py:294-337](), [run_pretraining.py:364-377]()

### 4.2. Sentence Order Prediction (SOP)

SOP is used instead of BERT's Next Sentence Prediction (NSP). It determines whether two segments are in the correct order, which forces the model to learn inter-sentence coherence. This task is implemented in the `get_sentence_order_output` function.

```mermaid
flowchart TB
    subgraph "Sentence Order Prediction"
        direction TB
        PooledOutput["Pooled Output"] --> OutputLayer["Output Layer"]
        OutputLayer --> Logits["Logits (2 classes)"]
        Logits --> Loss["SOP Loss"]
    end
    
    subgraph "SOP Example"
        direction TB
        CorrectOrder["'I went home. I slept.'"] --> Label0["Label: 0 (correct order)"]
        SwappedOrder["'I slept. I went home.'"] --> Label1["Label: 1 (swapped order)"]
    end
```

Sources: [run_pretraining.py:340-361]()

## 5. Training Process

The training process is orchestrated by the `model_fn_builder` and managed by a TPUEstimator. Here's how the training process works:

```mermaid
flowchart TD
    subgraph "Training Process"
        direction TB
        
        Input["Input TFRecords"] --> InputFn["input_fn_builder()"]
        AlbertConfig["AlbertConfig"] --> ModelFn["model_fn_builder()"]
        
        InputFn --> TPUEstimator["TPUEstimator"]
        ModelFn --> TPUEstimator
        
        TPUEstimator --> AlbertModel["AlbertModel"]
        AlbertModel --> SequenceOutput["get_sequence_output()"]
        AlbertModel --> PooledOutput["get_pooled_output()"]
        
        SequenceOutput --> MLM["get_masked_lm_output()"]
        PooledOutput --> SOP["get_sentence_order_output()"]
        
        MLM --> TotalLoss["total_loss = mlm_loss + sop_loss"]
        SOP --> TotalLoss
        
        TotalLoss --> Optimizer["create_optimizer()"]
        Optimizer --> TrainOp["train_op"]
    end
```

### 5.1 Training Configuration

The pre-training pipeline accepts numerous configuration flags that control the training behavior:

| Flag | Description | Default |
|------|-------------|---------|
| `train_batch_size` | Batch size for training | 4096 |
| `learning_rate` | Initial learning rate | 0.00176 |
| `num_train_steps` | Total number of training steps | 125000 |
| `num_warmup_steps` | Number of warmup steps | 3125 |
| `optimizer` | Optimizer type (adamw or lamb) | lamb |
| `max_seq_length` | Maximum sequence length | 512 |
| `max_predictions_per_seq` | Maximum masked tokens per sequence | 20 |
| `save_checkpoints_steps` | Steps between checkpoint saves | 5000 |

Sources: [run_pretraining.py:68-93](), [run_pretraining.py:504-523](), [run_pretraining.py:525-533]()

### 5.2 Optimization

The pre-training pipeline supports two optimizers:
- LAMB (Layer-wise Adaptive Moments optimizer for Batch training)
- AdamW (Adam with weight decay)

The optimization is configured and created through the `create_optimizer` function from the optimization module. The learning rate follows a polynomial decay schedule with an initial warm-up period.

Sources: [run_pretraining.py:72-75](), [run_pretraining.py:219-222]()

## 6. Evaluation Process

The pre-training pipeline includes an evaluation process that computes metrics to monitor training progress. This process is controlled by the `do_eval` flag.

```mermaid
flowchart TB
    subgraph "Evaluation Process"
        direction TB
        EvalInput["Evaluation Input"] --> TPUEstimator["TPUEstimator.evaluate()"]
        TPUEstimator --> MetricFn["metric_fn()"]
        
        MetricFn --> MLMAccuracy["masked_lm_accuracy"]
        MetricFn --> MLMLoss["masked_lm_loss"]
        MetricFn --> SOPAccuracy["sentence_order_accuracy"]
        MetricFn --> SOPLoss["sentence_order_loss"]
        
        MLMAccuracy --> EvalResults["Evaluation Results"]
        MLMLoss --> EvalResults
        SOPAccuracy --> EvalResults
        SOPLoss --> EvalResults
        
        EvalResults --> CheckpointSelection["Best Checkpoint Selection"]
    end
```

During evaluation, the pipeline computes these key metrics:
- `masked_lm_accuracy`: Accuracy of the masked token predictions
- `masked_lm_loss`: Loss for the masked language modeling task
- `sentence_order_accuracy`: Accuracy of sentence order predictions
- `sentence_order_loss`: Loss for the sentence order prediction task

The pipeline automatically saves the best checkpoint based on the `masked_lm_accuracy` metric.

Sources: [run_pretraining.py:229-285](), [run_pretraining.py:535-568]()

## 7. Running the Pre-training Pipeline

To run the pre-training pipeline, use the `run_pretraining.py` script with appropriate flags:

```
python -m albert.run_pretraining \
    --input_file=... \
    --output_dir=... \
    --albert_config_file=... \
    --do_train \
    --do_eval \
    --train_batch_size=4096 \
    --eval_batch_size=64 \
    --max_seq_length=512 \
    --max_predictions_per_seq=20 \
    --optimizer='lamb' \
    --learning_rate=.00176 \
    --num_train_steps=125000 \
    --num_warmup_steps=3125 \
    --save_checkpoints_steps=5000
```

The pipeline supports training on both CPU/GPU and TPU environments through the `use_tpu` flag and associated TPU configuration options.

Sources: [README.md:128-148](), [run_pretraining.py:487-500]()

## 8. Outputs and Artifacts

The pre-training pipeline generates several outputs and artifacts:

1. **Model Checkpoints**: Saved at intervals specified by `save_checkpoints_steps`
2. **Best Model Checkpoint**: A copy of the checkpoint with the best evaluation performance
3. **Evaluation Results**: Saved to `eval_results.txt` in the output directory

These outputs can be used for:
- Initializing models for fine-tuning on downstream tasks
- Exporting to TF-Hub for sharing
- Analyzing pre-training performance and convergence

Sources: [run_pretraining.py:547-568](), [run_pretraining_test.py:91-128]()

## 9. Tips and Best Practices

When using the ALBERT pre-training pipeline, consider these best practices:

1. **Data Preparation**: Ensure your TFRecord files are properly formatted with all required features
2. **Memory Management**: Adjust batch size based on your hardware capabilities
3. **Training Duration**: Pre-training typically requires several days to weeks on TPUs
4. **Monitoring**: Regularly check evaluation metrics to detect issues early
5. **Checkpointing**: Save checkpoints frequently to resume from interruptions
6. **TPU Usage**: For large models, TPUs significantly accelerate training

The recommended configuration for pre-training different model sizes (base, large, xlarge, xxlarge) may vary. The v2 models mentioned in the README were trained for 10M steps (ALBERT-base) and 3M steps (other models) with no dropout and additional training data.

Sources: [README.md:29-46]()

---

