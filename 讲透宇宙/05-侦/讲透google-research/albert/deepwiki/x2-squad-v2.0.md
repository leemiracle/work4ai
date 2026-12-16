<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/albert · extra page SQuAD v2.0 · fetched 2026-11-24 -->

# SQuAD v2.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_squad_v2.py](run_squad_v2.py)
- [squad_utils.py](squad_utils.py)

</details>



## Overview

This document details the implementation of the SQuAD v2.0 question answering fine-tuning system in the ALBERT codebase. It covers the data processing pipeline, model architecture, training process, and evaluation procedure specifically adapted for SQuAD v2.0. For information about SQuAD v1.1 implementation, see [SQuAD v1.1](#4.2.1).

SQuAD v2.0 extends SQuAD v1.1 by including unanswerable questions, requiring models to not only find answer spans but also determine when no answer is possible given the context.

## Data Format and Processing

SQuAD v2.0 data is provided in JSON format, with each example containing passages, questions, and, for training data, answer annotations including an `is_impossible` flag to indicate unanswerable questions.

### Reading SQuAD Examples

The system first reads examples from the SQuAD v2.0 JSON file using the `read_squad_examples` function:

```mermaid
flowchart LR
    SQuADJSON["SQuAD v2.0 JSON File"] --> ReadFunction["read_squad_examples()"]
    ReadFunction --> Examples["SquadExample Objects"]
    Examples --> |"Training"| ConvertFunction["convert_examples_to_features()"]
    Examples --> |"Prediction"| ConvertFunction
    ConvertFunction --> Features["InputFeatures"]
    Features --> |"Training"| TFRecords["TFRecord Files"]
    Features --> |"Prediction"| FeatureDict["Feature Dictionary"]
```

Sources: [squad_utils.py:134-173](), [run_squad_v2.py:258-259](), [run_squad_v2.py:331-332]()

For each SQuAD example, the following information is extracted:
- Question text
- Paragraph (context) text
- Unique question ID
- For training data:
  - Whether the question is answerable (`is_impossible` flag)
  - Original answer text and start position (if answerable)

### Feature Conversion

Examples are then converted to model-compatible features:

```mermaid
flowchart TD
    subgraph FeatureConversion["Feature Conversion Process"]
        direction LR
        Example["SquadExample"] --> Tokenize["Tokenize Question and Context"]
        Tokenize --> SlidingWindow["Apply Sliding Window for Long Contexts"]
        SlidingWindow --> CreateFeatures["Create InputFeatures"]
        CreateFeatures --> HandleUnanswerable["Special Handling for Unanswerable Questions"]
    end
    
    subgraph InputFeature["InputFeature Contents"]
        direction TB
        UniqueID["unique_id"]
        InputIDs["input_ids (tokens)"]
        InputMask["input_mask"]
        SegmentIDs["segment_ids"]
        PMask["p_mask (for v2.0)"]
        StartPos["start_position"]
        EndPos["end_position"]
        IsImpossible["is_impossible"]
    end
    
    FeatureConversion --> InputFeature
```

Sources: [squad_utils.py:214-535](), [run_squad_v2.py:297-310](), [run_squad_v2.py:342-362]()

Key details in feature conversion for SQuAD v2.0:

1. Questions and contexts are tokenized using SentencePiece tokenization
2. For unanswerable questions, `start_position` and `end_position` are set to `0` (the `[CLS]` token position)
3. `is_impossible` flag is included in the features
4. A new `p_mask` tensor is added specifically for v2.0 to mask invalid positions for answer prediction

## Model Architecture

ALBERT is extended for SQuAD v2.0 with specific components to handle the unanswerable questions:

```mermaid
flowchart TD
    subgraph ALBERTModel["ALBERT Base"]
        ALBERTInput["Input Embeddings"] --> ALBERTEncoder["ALBERT Encoder"]
        ALBERTEncoder --> EncoderOutput["Encoder Output Sequence"]
    end
    
    subgraph SQuADv2Components["SQuAD v2.0 Extensions"]
        EncoderOutput --> StartLogits["Start Position Logits"]
        EncoderOutput --> EndLogits["End Position Logits"]
        EncoderOutput --> CLSFeature["[CLS] Representation"]
        StartLogits --> StartProbs["Start Position Probabilities"]
        StartProbs --> AnsFeature["Answer Span Representation"]
        CLSFeature --> AnswerClassifier["Answerability Classifier"]
        AnsFeature --> AnswerClassifier
        AnswerClassifier --> CLSLogits["CLS Logits (answerable probability)"]
    end
    
    ALBERTModel --> SQuADv2Components
```

Sources: [squad_utils.py:1428-1574](), [run_squad_v2.py:270-282]()

Key components of the SQuAD v2.0 model:

1. **Start and End Position Prediction**:
   - Dense layers predict start and end logits for answer spans
   - During inference, beam search is used with beam sizes `start_n_top` and `end_n_top`

2. **Answerability Classification**:
   - A classifier using the `[CLS]` token representation and the predicted answer span representation
   - Outputs a single logit indicating whether the question is answerable
   - During training, this classifier is trained on the `is_impossible` label

## Training Process

The training process incorporates both answer span prediction and answerability classification:

```mermaid
flowchart LR
    subgraph TrainingData["Training Data"]
        TFRecord["TF Records"] --> InputFn["input_fn_builder()"]
        InputFn --> BatchedFeatures["Batched Features"]
    end
    
    subgraph ModelTraining["Model Training"]
        BatchedFeatures --> ModelFn["v2_model_fn_builder()"]
        ModelFn --> ForwardPass["Forward Pass"]
        ForwardPass --> SpanLoss["Span Prediction Loss"]
        ForwardPass --> ClassLoss["Answerability Classification Loss"]
        SpanLoss --> CombinedLoss["Combined Loss"]
        ClassLoss --> CombinedLoss
        CombinedLoss --> OptimizeStep["Optimization Step"]
    end
    
    TrainingData --> ModelTraining
```

Sources: [squad_utils.py:1580-1690](), [run_squad_v2.py:318-326]()

The loss function combines:
1. The span prediction loss (start and end position cross-entropy loss)
2. The answerability classification loss (binary cross-entropy)

```
total_loss = (start_loss + end_loss) * 0.5 + regression_loss * 0.5
```

The model is optimized using the ADAM optimizer with weight decay and linear warmup.

## Inference and Evaluation

During inference, the model first predicts answer spans and answerability scores, then determines the final predictions:

```mermaid
flowchart TD
    subgraph InferenceProcess["Inference Process"]
        direction TB
        ModelPredictions["Model Predictions"] --> AccumulateV2["accumulate_predictions_v2()"]
        AccumulateV2 --> WritePredictions["write_predictions_v2()"]
        WritePredictions --> FindThreshold["find_best_thresh()"]
        FindThreshold --> FinalPredictions["Final Predictions"]
    end
    
    subgraph Outputs["Output Files"]
        direction LR
        PredictionFile["predictions.json"]
        NBestFile["nbest_predictions.json"]
        NullLogOddsFile["null_odds.json"]
    end
    
    InferenceProcess --> Outputs
    FinalPredictions --> EvaluateV2["evaluate_v2()"]
    EvaluateV2 --> Metrics["Evaluation Metrics"]
```

Sources: [squad_utils.py:1230-1425](), [squad_utils.py:1693-1733](), [run_squad_v2.py:377-425]()

The key components in inference are:

1. **Prediction Accumulation**: Collects and processes model outputs across all feature splits
2. **Answer Selection**:
   - For each question, selects the highest scoring answer span
   - Applies a threshold to the answerability score to determine if the question should be answered
3. **Threshold Finding**: Determines the optimal threshold for predicting "no answer"
4. **Evaluation**:
   - Computes exact match and F1 scores for answerable questions
   - Calculates accuracy for identifying unanswerable questions
   - Combines metrics for an overall score

### Handling Unanswerable Questions

A critical part of SQuAD v2.0 is determining when to predict "no answer". This is done using the model's `cls_logits`:

```mermaid
flowchart TD
    subgraph ThresholdProcess["No-Answer Threshold Process"]
        Predictions["Predictions"] --> ScoreNull["Score for No Answer (cls_logits)"]
        ScoreNull --> ApplyThreshold{"score > threshold?"}
        ApplyThreshold -->|"Yes"| PredictNoAnswer["Predict No Answer"]
        ApplyThreshold -->|"No"| PredictBestSpan["Predict Best Answer Span"]
    end
    
    subgraph ThresholdOptimization["Optimal Threshold Finding"]
        EvalData["Evaluation Data"]
        PredictionScores["Prediction Scores"]
        NoAnswerScores["No-Answer Scores"]
        
        EvalData --> FindBestThresh["find_all_best_thresh()"]
        PredictionScores --> FindBestThresh
        NoAnswerScores --> FindBestThresh
        FindBestThresh --> OptimalThreshold["Optimal Threshold"]
    end
    
    ThresholdProcess --> Metrics["Final Metrics"]
    ThresholdOptimization --> ThresholdProcess
```

Sources: [squad_utils.py:1193-1222](), [squad_utils.py:1301-1424]()

The threshold optimization process:
1. Tries different thresholds for predicting "no answer"
2. Evaluates performance on development set for each threshold
3. Selects the threshold that maximizes F1 score
4. Re-applies the optimal threshold to generate final predictions

## Usage and Configuration

To run SQuAD v2.0 fine-tuning, use the `run_squad_v2.py` script with the following key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `albert_config_file` | Path to ALBERT config file | Required |
| `spm_model_file` | Path to SentencePiece model file | Required |
| `vocab_file` | Path to vocabulary file | Required |
| `output_dir` | Directory for outputs | Required |
| `train_file` | Path to SQuAD v2.0 training data | Required for training |
| `predict_file` | Path to SQuAD v2.0 evaluation data | Required for prediction |
| `max_seq_length` | Maximum sequence length | 384 |
| `doc_stride` | Stride for sliding window | 128 |
| `max_query_length` | Maximum query length | 64 |
| `start_n_top` | Beam size for start positions | 5 |
| `end_n_top` | Beam size for end positions | 5 |
| `n_best_size` | Number of predictions to generate | 20 |
| `max_answer_length` | Maximum answer length | 30 |
| `dropout_prob` | Dropout probability | 0.1 |

Sources: [run_squad_v2.py:46-180]()

### Example Command

```
python run_squad_v2.py \
  --albert_config_file=albert_config.json \
  --vocab_file=30k-clean.vocab \
  --spm_model_file=30k-clean.model \
  --output_dir=squad_output \
  --train_file=train-v2.0.json \
  --predict_file=dev-v2.0.json \
  --train_feature_file=train_features.tf_record \
  --predict_feature_file=predict_features.tf_record \
  --predict_feature_left_file=predict_features.pkl \
  --init_checkpoint=pretrained_model/model.ckpt \
  --do_train=true \
  --do_predict=true \
  --train_batch_size=4 \
  --predict_batch_size=4 \
  --learning_rate=3e-5 \
  --num_train_epochs=2 \
  --max_seq_length=384 \
  --doc_stride=128 \
  --start_n_top=5 \
  --end_n_top=5
```

Sources: [run_squad_v2.py:218-509]()

## Evaluation Process

SQuAD v2.0 evaluation is more complex than v1.1 due to the presence of unanswerable questions:

```mermaid
flowchart LR
    subgraph EvaluationSteps["SQuAD v2.0 Evaluation Steps"]
        direction TB
        Predictions["Predictions"] --> RawScores["get_raw_scores()"]
        RawScores --> ApplyThreshold["apply_no_ans_threshold()"]
        ApplyThreshold --> MakeEvalDict["make_eval_dict()"]
        NoAnsProbs["No-Answer Probabilities"] --> FindBestThresh["find_all_best_thresh()"]
        FindBestThresh --> BestThresh["Best Threshold"]
        BestThresh --> ReApply["Re-apply Best Threshold"]
        ReApply --> FinalMetrics["Final Metrics"]
    end
    
    subgraph Metrics["Key Metrics"]
        direction LR
        F1["F1 Score"]
        EM["Exact Match"]
        HasAnsF1["Has-Answer F1"]
        HasAnsEM["Has-Answer EM"]
        NoAnsF1["No-Answer F1"]
        NoAnsEM["No-Answer EM"]
        BestF1["Best F1"]
        BestThreshold["Best F1 Threshold"]
    end
    
    EvaluationSteps --> Metrics
```

Sources: [squad_utils.py:1100-1227](), [squad_utils.py:1693-1733]()

The system reports detailed metrics including:
1. **Overall metrics**: F1 and Exact Match across all questions
2. **Has-answer metrics**: Scores only on answerable questions
3. **No-answer metrics**: Accuracy at identifying unanswerable questions
4. **Best threshold**: The threshold with the highest F1 score
5. **Best F1**: The F1 score at the best threshold

## Conclusion

The SQuAD v2.0 implementation in ALBERT extends the base question-answering system with specialized components to handle unanswerable questions. The key additions include answerability classification, threshold-based no-answer prediction, and specialized evaluation metrics. This implementation demonstrates state-of-the-art performance on the SQuAD v2.0 benchmark by leveraging ALBERT's efficient architecture combined with a robust approach to unanswerable question detection.

---

