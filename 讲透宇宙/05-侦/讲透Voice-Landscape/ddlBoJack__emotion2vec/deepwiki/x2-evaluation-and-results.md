<!-- source: DeepWiki mcp.deepwiki.com · repo ddlBoJack/emotion2vec · extra page Evaluation and Results · fetched 2026-12-09 -->

# Evaluation and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [iemocap_downstream/inference.ipynb](iemocap_downstream/inference.ipynb)
- [iemocap_downstream/utils.py](iemocap_downstream/utils.py)
- [scripts/extract_features.py](scripts/extract_features.py)

</details>



This document explains the evaluation methodology and result interpretation for the emotion2vec model on downstream speech emotion recognition (SER) tasks, with a specific focus on the IEMOCAP dataset. For information about data preparation and feature extraction, see [Data Preparation](#3.1.1) and [Feature Extraction for IEMOCAP](#3.1.2). For details on model training, see [Model Training](#3.1.3).

## Evaluation Methodology

The emotion2vec model is evaluated using a leave-one-session-out 5-fold cross-validation approach on the IEMOCAP dataset. This rigorous methodology ensures that the model's performance is evaluated across different speakers and recording conditions.

```mermaid
flowchart LR
    subgraph "5-Fold Cross-Validation"
        direction TB
        F1["Fold 1
        Train: Sessions 2-5
        Test: Session 1"]
        F2["Fold 2
        Train: Sessions 1,3-5
        Test: Session 2"]
        F3["Fold 3
        Train: Sessions 1-2,4-5
        Test: Session 3"]
        F4["Fold 4
        Train: Sessions 1-3,5
        Test: Session 4"]
        F5["Fold 5
        Train: Sessions 1-4
        Test: Session 5"]
    end
    
    D["IEMOCAP Dataset
    5531 utterances
    4 emotions"] --> F1 & F2 & F3 & F4 & F5
    
    F1 & F2 & F3 & F4 & F5 --> R["Aggregated Results
    - Weighted Accuracy
    - Unweighted Accuracy
    - Weighted F1 Score"]
```

Sources: [iemocap_downstream/README.md:38-43]()

### Evaluation Metrics

Three key metrics are used to evaluate the performance of the model:

1. **Weighted Accuracy (WA)**: The ratio of correctly predicted samples to the total number of samples, multiplied by 100.
   ```
   WA = (Number of correct predictions / Total number of samples) × 100
   ```

2. **Unweighted Accuracy (UA)**: The average of per-class accuracies, multiplied by 100. This metric gives equal importance to each emotion class regardless of its frequency in the dataset.
   ```
   UA = (Sum of per-class accuracies / Number of classes) × 100
   ```

3. **Weighted F1 Score (WF1)**: A weighted average of F1 scores for each class, calculated as:
   ```
   WF1 = (Sum of (F1 score for class i × Number of samples in class i)) / Total number of samples × 100
   ```

Sources: [iemocap_downstream/utils.py:28-72](), [iemocap_downstream/utils.py:77-102]()

## Evaluation Process

The evaluation process follows a systematic flow from model inference to metric computation:

```mermaid
flowchart TD
    subgraph "Model Inference"
        MI["BaseModel Forward Pass"] --> PD["Predictions"]
    end
    
    subgraph "Metric Calculation"
        PD --> WA["Weighted Accuracy"]
        PD --> UA["Unweighted Accuracy"]
        PD --> TP["True Positives"] & FP["False Positives"] & FN["False Negatives"]
        TP & FP & FN --> PR["Precision & Recall"]
        PR --> F1["F1 Scores"]
        F1 --> WF1["Weighted F1"]
    end
    
    MI --> GT["Ground Truth Labels"]
    GT --> WA & UA
    GT --> TP & FN
```

Sources: [iemocap_downstream/utils.py:28-72]()

### Implementation Details

The validation and testing process is implemented in the `validate_and_test` function, which:

1. Sets the model to evaluation mode
2. Processes each batch from the data loader
3. Computes model predictions
4. Accumulates statistics for true positives, false positives, and false negatives
5. Calculates weighted accuracy, unweighted accuracy, and weighted F1 score

The implementation carefully handles edge cases such as divisions by zero when calculating precision, recall, and F1 scores.

Sources: [iemocap_downstream/utils.py:28-72](), [iemocap_downstream/utils.py:77-102]()

## Interpreting Results

The results from the evaluation metrics provide different insights into the model's performance:

| Metric | What It Tells You | When It's Important |
|--------|-------------------|---------------------|
| Weighted Accuracy | Overall performance across all samples | When class distribution is balanced |
| Unweighted Accuracy | Performance across all emotion classes, regardless of frequency | When some emotion classes are underrepresented |
| Weighted F1 Score | Balance between precision and recall, weighted by class frequency | When false positives and false negatives have different impacts |

### Result Analysis Process

```mermaid
flowchart LR
    subgraph "Evaluation Cycle"
        direction TB
        TR["Train Model"] --> EV["Evaluate Performance"]
        EV --> AN["Analyze Results"]
        AN --> AD["Adjust Model/Parameters"]
        AD --> TR
    end
    
    subgraph "Analysis Tools"
        CM["Confusion Matrix"]
        PC["Per-Class Metrics"]
        CV["Cross-Validation Stability"]
    end
    
    AN --> CM & PC & CV
```

Sources: [iemocap_downstream/utils.py:28-72]()

## Making Inferences

After training and evaluation, the model can be used for inference on new audio samples. The basic inference process consists of:

1. Loading the trained model from a checkpoint
2. Extracting emotion2vec features from the audio
3. Passing the features through the model
4. Interpreting the output as one of the four emotion categories (angry, happy, neutral, sad)

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        LP["Load Pretrained Model"] --> EF["Extract emotion2vec Features"]
        EF --> PM["Pass Through Model"]
        PM --> PR["Get Predictions"]
        PR --> MP["Map to Emotion Labels"]
    end
    
    CP["Checkpoint (.pth)"] --> LP
    AF["Audio File"] --> EF
    
    subgraph "Label Mapping"
        LM["0: 'ang' (angry)
        1: 'hap' (happy)
        2: 'neu' (neutral)
        3: 'sad' (sad)"]
    end
    
    MP --> LM
```

Sources: [iemocap_downstream/inference.ipynb:16-32]()

## Expected Performance

When using emotion2vec features with a simple linear classifier on the IEMOCAP dataset, users can typically expect:

- **Weighted Accuracy**: Competitive performance compared to state-of-the-art models
- **Unweighted Accuracy**: Good balance across different emotion classes
- **Cross-validation Stability**: Consistent performance across different sessions/folds

The README suggests that using more complex downstream models with the provided frame-level features may lead to further performance improvements.

Sources: [iemocap_downstream/README.md:43-44]()

## Troubleshooting Evaluation

If evaluation results are unexpected, consider the following:

1. **Check Data Balance**: Imbalanced emotion classes can significantly affect metrics
2. **Verify Feature Extraction**: Ensure features were correctly extracted at the appropriate granularity
3. **Examine Fold Performance**: Large variations across folds may indicate issues with the model's generalization
4. **Inspect Confusion Matrix**: Identify which emotions are most frequently confused

## Next Steps

After evaluating the model's performance, potential next steps include:

1. **Feature Analysis**: Analyzing which emotion2vec features contribute most to classification
2. **Model Complexity**: Implementing more sophisticated downstream models as suggested in the documentation
3. **Hyperparameter Tuning**: Further optimizing model parameters based on evaluation results
4. **Cross-Dataset Validation**: Testing the model's performance on other SER datasets

For users who want to implement more complex models for better performance, the frame-level features (`train.npy`) provide a richer representation than the utterance-level features.

Sources: [iemocap_downstream/README.md:43-44]()

---

