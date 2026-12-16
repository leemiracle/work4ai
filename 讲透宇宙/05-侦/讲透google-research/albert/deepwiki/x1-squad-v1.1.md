<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/albert · extra page SQuAD v1.1 · fetched 2026-11-24 -->

# SQuAD v1.1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_squad_v1.py](run_squad_v1.py)
- [squad_utils.py](squad_utils.py)

</details>



This document describes how to fine-tune the ALBERT model on the Stanford Question Answering Dataset (SQuAD) v1.1 using the ALBERT codebase. For information about fine-tuning on SQuAD v2.0, which includes unanswerable questions, see [SQuAD v2.0](#4.2.2).

## Overview

SQuAD v1.1 is a reading comprehension dataset consisting of questions posed on a set of Wikipedia articles, where the answer to each question is a segment of text (span) from the corresponding passage. The task is to predict the answer span given a question and context paragraph.

The ALBERT implementation for SQuAD v1.1 fine-tuning provides:

1. Data processing utilities for SQuAD format
2. Model architecture adaptations for span prediction
3. Training and evaluation pipeline
4. Performance measurement using Exact Match (EM) and F1 score

Sources: [squad_utils.py:15-15](), [run_squad_v1.py:15-15]()

## SQuAD v1.1 Fine-tuning Pipeline

### Diagram: SQuAD v1.1 Fine-tuning Workflow

```mermaid
flowchart TD
    subgraph "Data Processing"
        Squad["SQuAD v1.1 JSON"] --> ReadExamples["read_squad_examples()"]
        ReadExamples --> Examples["SquadExample objects"]
        Examples --> ConvertFeatures["convert_examples_to_features()"]
        ConvertFeatures --> Features["InputFeatures"]
        Features --> TFWriter["FeatureWriter"]
        TFWriter --> TFRecords["TFRecord Files"]
    end

    subgraph "Model Training"
        TFRecords --> InputFn["input_fn_builder()"]
        InputFn --> TPUEstimator["TPUEstimator"]
        PreTrainedALBERT["Pre-trained ALBERT Checkpoint"] --> TPUEstimator
        TPUEstimator --> TrainedModel["Fine-tuned Model"]
    end

    subgraph "Prediction & Evaluation"
        TrainedModel --> Predict["estimator.predict()"]
        EvalExamples["Evaluation Examples"] --> Predict
        Predict --> RawResults["RawResult objects"]
        RawResults --> Accumulate["accumulate_predictions_v1()"]
        Accumulate --> Write["write_predictions_v1()"]
        Write --> Predictions["predictions.json"]
        Predictions --> Evaluate["evaluate_v1()"]
        Evaluate --> Metrics["EM & F1 Scores"]
    end
```

Sources: [run_squad_v1.py:245-522](), [squad_utils.py:134-173](), [squad_utils.py:214-535](), [squad_utils.py:707-852]()

## Data Preparation

### Example and Feature Creation

The SQuAD v1.1 processing pipeline starts with reading JSON data and creating structured representations:

1. **SquadExample**: Represents a single question-answer pair with its context paragraph
2. **InputFeatures**: Tokenized and encoded representations ready for model input

### Diagram: SQuAD Example to Model Input Conversion

```mermaid
flowchart LR
    subgraph "JSON Data"
        SQuADJSON["SQuAD JSON"] --> |"read_squad_examples()"| Examples["SquadExample"]
    end

    subgraph "Example Structure"
        Examples --> QasId["qas_id"]
        Examples --> Question["question_text"]
        Examples --> Paragraph["paragraph_text"]
        Examples --> Answer["orig_answer_text"]
        Examples --> StartPos["start_position"]
    end

    subgraph "Feature Generation"
        Examples --> |"convert_examples_to_features()"| Features["InputFeatures"]
        Tokenizer["ALBERT Tokenizer"] --> Features
    end

    subgraph "Feature Structure"
        Features --> UniqueId["unique_id"]
        Features --> InputIds["input_ids"]
        Features --> InputMask["input_mask"]
        Features --> SegmentIds["segment_ids"]
        Features --> TokenMap["token_to_orig_map"]
        Features --> StartTarget["start_position"]
        Features --> EndTarget["end_position"]
    end

    Features --> |"FeatureWriter"| TFRecords["TFRecord Files"]
```

The data preparation process handles several challenges:

1. **Long contexts**: Uses sliding window approach with `doc_stride` to handle paragraphs longer than the maximum sequence length
2. **Token alignment**: Maps tokenized pieces back to original text for answer extraction
3. **Maximum context**: Tracks which span has the most context for overlapping tokens

Sources: [squad_utils.py:58-95](), [squad_utils.py:98-131](), [squad_utils.py:134-173](), [squad_utils.py:214-535](), [run_squad_v1.py:285-333]()

## Model Architecture

ALBERT is adapted for SQuAD v1.1 by adding a span prediction head on top of the base model.

### Diagram: ALBERT SQuAD v1.1 Model Architecture

```mermaid
flowchart TD
    subgraph "Input Layer"
        InputIds["input_ids"] --> Embedding["ALBERT Embedding Layer"]
        InputMask["input_mask"] --> Embedding
        SegmentIds["segment_ids"] --> Embedding
    end

    Embedding --> Encoder["ALBERT Transformer Encoder"]
    Encoder --> SequenceOutput["Sequence Output [batch_size, seq_length, hidden_size]"]

    subgraph "SQuAD Head"
        SequenceOutput --> OutputWeights["Output Weights (2, hidden_size)"]
        OutputWeights --> Logits["Logits [batch_size, seq_length, 2]"]
        Logits --> |"Transpose"| TransposedLogits["Logits [2, batch_size, seq_length]"]
        TransposedLogits --> |"Unstack"| StartLogits["start_logits"]
        TransposedLogits --> |"Unstack"| EndLogits["end_logits"]
    end

    subgraph "Loss Computation (Training)"
        StartLogits --> StartLoss["Start Position Loss"]
        EndLogits --> EndLoss["End Position Loss"]
        StartLoss --> TotalLoss["Total Loss"]
        EndLoss --> TotalLoss
    end

    subgraph "Prediction (Inference)"
        StartLogits --> |"argmax + post-processing"| AnswerStart["Answer Start Index"]
        EndLogits --> |"argmax + post-processing"| AnswerEnd["Answer End Index"]
        AnswerStart --> AnswerText["Answer Text"]
        AnswerEnd --> AnswerText
    end
```

The model applies a simple linear layer on top of the ALBERT outputs to predict two sets of logits:
1. Start position logits: Likelihood of each token being the start of the answer
2. End position logits: Likelihood of each token being the end of the answer

Sources: [squad_utils.py:708-746](), [squad_utils.py:749-852]()

## Training Process

### Configuration Parameters

Key parameters for SQuAD v1.1 fine-tuning:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_seq_length` | Maximum input sequence length | 384 |
| `doc_stride` | Stride for sliding window through long documents | 128 |
| `max_query_length` | Maximum question length | 64 |
| `n_best_size` | Number of predictions to generate per question | 20 |
| `max_answer_length` | Maximum length of predicted answer spans | 30 |
| `learning_rate` | Initial learning rate | 5e-5 |
| `num_train_epochs` | Number of training epochs | 3.0 |
| `train_batch_size` | Batch size for training | 32 |
| `predict_batch_size` | Batch size for prediction | 8 |

Sources: [run_squad_v1.py:48-179]()

### Loss Function

The loss function combines the start and end position losses:

1. Each position is converted to one-hot vectors
2. Log softmax is applied to the logits
3. Cross-entropy loss is computed for start and end positions
4. The total loss is the average of start and end losses

```
def compute_loss(logits, positions):
    one_hot_positions = tf.one_hot(
        positions, depth=seq_length, dtype=tf.float32)
    log_probs = tf.nn.log_softmax(logits, axis=-1)
    loss = -tf.reduce_mean(
        tf.reduce_sum(one_hot_positions * log_probs, axis=-1))
    return loss

total_loss = (start_loss + end_loss) / 2.0
```

Sources: [squad_utils.py:814-828]()

## Prediction and Evaluation

### Prediction Process

The prediction process involves:

1. **Generate logits**: Run the model to get start and end logits for each position
2. **Find best spans**: Find the top n_best_size start and end indices
3. **Filter valid spans**: Apply constraints (start ≤ end, max length, etc.)
4. **Score and rank**: Rank spans by the sum of start and end logit scores
5. **Extract text**: Map token indices back to original text to get answer strings

### Diagram: Prediction and Evaluation Pipeline

```mermaid
flowchart TD
    subgraph "Prediction Generation"
        Model["Fine-tuned Model"] --> Predict["estimator.predict()"]
        Predict --> RawResults["RawResult objects"]
        RawResults --> BestSpans["_get_best_indexes()"]
        BestSpans --> PrelimPredictions["_PrelimPrediction objects"]
        PrelimPredictions --> |"Filter & Rank"| NBestPredictions["_NbestPrediction objects"]
        NBestPredictions --> FinalPredictions["predictions.json"]
    end

    subgraph "Evaluation"
        FinalPredictions --> ExactMatch["exact_match_score()"]
        FinalPredictions --> F1Score["f1_score()"]
        ExactMatch --> FinalMetrics["Evaluation Results"]
        F1Score --> FinalMetrics
    end
```

### Evaluation Metrics

SQuAD v1.1 uses two evaluation metrics:

1. **Exact Match (EM)**: Percentage of predictions that exactly match any of the ground truth answers
2. **F1 Score**: Average word-level F1 score between prediction and ground truth

Preprocessing for evaluation:
- Lowercase all text
- Remove articles, punctuation, and extra whitespace

Sources: [squad_utils.py:855-987](), [squad_utils.py:1029-1096](), [run_squad_v1.py:402-440]()

## Using the SQuAD v1.1 Fine-tuning

### Required Files

- Pre-trained ALBERT model checkpoint
- ALBERT configuration file
- SentencePiece model file
- SQuAD v1.1 dataset (train and dev files)

### Running Fine-tuning

The main script for fine-tuning is `run_squad_v1.py`. An example command:

```bash
python run_squad_v1.py \
  --albert_config_file=albert_config.json \
  --vocab_file=vocab.txt \
  --spm_model_file=spm.model \
  --output_dir=squad_output \
  --train_file=train-v1.1.json \
  --predict_file=dev-v1.1.json \
  --predict_feature_file=dev.tf_record \
  --predict_feature_left_file=dev_examples.pkl \
  --init_checkpoint=albert_checkpoint \
  --do_train=true \
  --do_predict=true \
  --train_batch_size=32 \
  --predict_batch_size=8 \
  --learning_rate=3e-5 \
  --num_train_epochs=2.0 \
  --max_seq_length=384 \
  --doc_stride=128 \
  --save_checkpoints_steps=5000
```

### Model Export

The fine-tuned model can be exported for serving in two formats:
1. SavedModel format for TensorFlow Serving
2. TFLite model for mobile/edge deployment

Sources: [run_squad_v1.py:523-540]()

## Implementation Notes

### Sliding Window for Long Documents

For documents longer than the maximum sequence length:
- The document is split into chunks with a sliding window
- Each chunk has overlap controlled by the `doc_stride` parameter
- This ensures all parts of the document are processed
- A "max context" mechanism ensures that each token gets its most informative representation

### Performance Optimization

The implementation includes several optimizations for TPU training:
- Input data is pre-processed and stored as TFRecord files
- The TPUEstimator API is used for efficient TPU usage
- Features are cached to avoid repeated processing

Sources: [squad_utils.py:538-571](), [run_squad_v1.py:260-280]()

## Debugging and Monitoring

During training and evaluation:
- Checkpoints are saved according to `save_checkpoints_steps`
- Evaluation runs continuously on newly saved checkpoints
- The best model is tracked and saved as a special checkpoint (`model.ckpt-best`)
- Detailed metrics are logged to `eval_results.txt`

Sources: [run_squad_v1.py:440-516]()

---

