<!-- source: DeepWiki mcp.deepwiki.com · repo RasaHQ/rasa · page 5 Training and Evaluation · fetched 2026-11-13 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rasa/cli/arguments/data.py](rasa/cli/arguments/data.py)
- [rasa/cli/arguments/default_arguments.py](rasa/cli/arguments/default_arguments.py)
- [rasa/cli/arguments/interactive.py](rasa/cli/arguments/interactive.py)
- [rasa/cli/arguments/run.py](rasa/cli/arguments/run.py)
- [rasa/cli/arguments/shell.py](rasa/cli/arguments/shell.py)
- [rasa/cli/arguments/test.py](rasa/cli/arguments/test.py)
- [rasa/cli/arguments/train.py](rasa/cli/arguments/train.py)
- [rasa/cli/arguments/x.py](rasa/cli/arguments/x.py)
- [rasa/cli/data.py](rasa/cli/data.py)
- [rasa/cli/interactive.py](rasa/cli/interactive.py)
- [rasa/cli/run.py](rasa/cli/run.py)
- [rasa/cli/scaffold.py](rasa/cli/scaffold.py)
- [rasa/cli/shell.py](rasa/cli/shell.py)
- [rasa/cli/test.py](rasa/cli/test.py)
- [rasa/cli/train.py](rasa/cli/train.py)
- [rasa/cli/utils.py](rasa/cli/utils.py)
- [rasa/core/migrate.py](rasa/core/migrate.py)
- [rasa/core/train.py](rasa/core/train.py)
- [rasa/model.py](rasa/model.py)
- [rasa/nlu/test.py](rasa/nlu/test.py)
- [rasa/nlu/utils/__init__.py](rasa/nlu/utils/__init__.py)
- [rasa/utils/plotting.py](rasa/utils/plotting.py)
- [tests/cli/test_utils.py](tests/cli/test_utils.py)
- [tests/core/test_migrate.py](tests/core/test_migrate.py)
- [tests/core/test_training.py](tests/core/test_training.py)
- [tests/nlu/test_evaluation.py](tests/nlu/test_evaluation.py)
- [tests/nlu/test_utils.py](tests/nlu/test_utils.py)
- [tests/shared/core/test_constants.py](tests/shared/core/test_constants.py)
- [tests/test_model.py](tests/test_model.py)

</details>



## Purpose and Scope

This document describes Rasa's training and evaluation systems, which enable users to train conversational AI models and assess their performance. It covers the high-level workflows for model training, evaluation, and cross-validation, as well as the key components that implement these capabilities.

For detailed information about:
- The internal training pipeline architecture, see [Training Pipeline](#5.1)
- Training data file formats, see [Training Data Formats](#5.2)
- Specific evaluation metrics and testing workflows, see [Evaluation and Testing](#5.3)

---

## Training and Evaluation Overview

Rasa provides a complete lifecycle for developing conversational AI models:

1. **Training**: Build NLU and dialogue models from training data
2. **Evaluation**: Measure model performance on test data
3. **Cross-Validation**: Perform k-fold validation for robust performance estimates
4. **Model Comparison**: Compare multiple configurations to select the best approach

The training and evaluation workflows are closely integrated. Both can be invoked via CLI commands (`rasa train`, `rasa test`) or programmatically through the training and testing APIs.

**Sources**: [rasa/cli/train.py:1-241](), [rasa/cli/test.py:1-281](), [rasa/nlu/test.py:1-89]()

---

## Training Workflow Architecture

```mermaid
graph TD
    CLI["rasa train<br/>(cli/train.py)"]
    Validate["Data Validation<br/>validate_files()"]
    Importer["TrainingDataImporter<br/>Load data/domain/config"]
    
    CLI --> Validate
    Validate --> Importer
    
    Importer --> TrainDecision{"Training Type"}
    
    TrainDecision -->|"NLU + Core"| TrainAll["train()<br/>model_training.py"]
    TrainDecision -->|"NLU only"| TrainNLU["train_nlu()<br/>model_training.py"]
    TrainDecision -->|"Core only"| TrainCore["train_core()<br/>model_training.py"]
    
    TrainAll --> NLUPipeline["NLU Training<br/>DIET/Extractors/ResponseSelector"]
    TrainAll --> CorePolicies["Policy Training<br/>TEDPolicy/RulePolicy"]
    
    TrainNLU --> NLUPipeline
    TrainCore --> CorePolicies
    
    NLUPipeline --> Package["Package Model<br/>model.tar.gz"]
    CorePolicies --> Package
    
    Package --> Metadata["Add Metadata<br/>assistant_id<br/>model_id<br/>fingerprint"]
    
    Metadata --> Output["Output Directory<br/>models/"]
    
    style CLI fill:#e3f2fd
    style Package fill:#c8e6c9
    style Output fill:#fff9c4
```

**Diagram: Training Workflow from CLI to Packaged Model**

The training workflow begins with the CLI and proceeds through several stages:

1. **Data Validation**: The `validate_files()` function checks domain, NLU, and story files for consistency
2. **Data Import**: `TrainingDataImporter` aggregates all training data from multiple sources
3. **Training Execution**: Depending on the command, trains NLU, Core, or both
4. **Model Packaging**: Creates a compressed `.tar.gz` archive with all trained components
5. **Metadata Generation**: Embeds tracking information including assistant ID and fingerprint

**Sources**: [rasa/cli/train.py:67-122](), [rasa/cli/utils.py:215-256](), [rasa/model.py:1-119]()

---

## Evaluation Workflow Architecture

```mermaid
graph TD
    TestCLI["rasa test<br/>(cli/test.py)"]
    
    TestCLI --> TestType{"Test Type"}
    
    TestType -->|"NLU"| NLUTest["run_nlu_test_async()<br/>cli/test.py:149-243"]
    TestType -->|"Core"| CoreTest["run_core_test_async()<br/>cli/test.py:95-147"]
    TestType -->|"Both"| BothTest["test()<br/>cli/test.py:276-280"]
    
    NLUTest --> CrossValDecision{"Cross-Validation?"}
    CrossValDecision -->|"Yes"| CrossVal["cross_validate()<br/>nlu/test.py"]
    CrossValDecision -->|"No"| RunEval["run_evaluation()<br/>nlu/test.py"]
    
    CrossVal --> KFolds["K-Fold Splits<br/>Train/Test Data"]
    KFolds --> TrainFold["Train on K-1 Folds"]
    TrainFold --> EvalFold["Evaluate on 1 Fold"]
    EvalFold --> Loop{"More Folds?"}
    Loop -->|"Yes"| TrainFold
    Loop -->|"No"| CVResults["CVEvaluationResult<br/>train/test/evaluation metrics"]
    
    RunEval --> LoadModel["Load Model<br/>Agent.load()"]
    LoadModel --> GetEvalData["get_eval_data()<br/>Parse test data"]
    GetEvalData --> EvalComponents["Evaluate Components"]
    
    EvalComponents --> EvalIntents["evaluate_intents()<br/>Precision/Recall/F1"]
    EvalComponents --> EvalEntities["evaluate_entities()<br/>Per-extractor metrics"]
    EvalComponents --> EvalResponse["evaluate_response_selections()<br/>Response accuracy"]
    
    EvalIntents --> Reports["Generate Reports<br/>JSON/Confusion Matrix<br/>Histograms"]
    EvalEntities --> Reports
    EvalResponse --> Reports
    
    CVResults --> Reports
    
    Reports --> Output["Output Directory<br/>results/"]
    
    style TestCLI fill:#e3f2fd
    style Reports fill:#c8e6c9
    style Output fill:#fff9c4
```

**Diagram: Evaluation Workflow from CLI to Results**

The evaluation workflow supports multiple modes:

1. **Standard Evaluation**: Test a trained model on held-out test data
2. **Cross-Validation**: Perform k-fold validation to get robust performance estimates
3. **Model Comparison**: Compare multiple model configurations

Each mode produces detailed reports including precision, recall, F1 scores, confusion matrices, and confidence histograms.

**Sources**: [rasa/cli/test.py:149-243](), [rasa/nlu/test.py:1900-2024](), [rasa/nlu/test.py:556-652]()

---

## Evaluation Result Structures

Rasa evaluation produces structured results for different model components:

| Result Type | Named Tuple | Fields | Purpose |
|------------|-------------|--------|---------|
| Intent | `IntentEvaluationResult` | `intent_target`, `intent_prediction`, `message`, `confidence` | Compare predicted vs actual intents |
| Entity | `EntityEvaluationResult` | `entity_targets`, `entity_predictions`, `tokens`, `message` | Compare predicted vs actual entities |
| Response Selection | `ResponseSelectionEvaluationResult` | `intent_response_key_target`, `intent_response_key_prediction`, `message`, `confidence` | Compare response selections |
| Cross-Validation | `CVEvaluationResult` | `train`, `test`, `evaluation` | Aggregate metrics across folds |

These structures are defined in [rasa/nlu/test.py:89-114]() and used throughout the evaluation pipeline.

**Sources**: [rasa/nlu/test.py:89-114](), [rasa/nlu/test.py:556-652](), [rasa/nlu/test.py:839-952]()

---

## Cross-Validation Process

```mermaid
graph TD
    Start["cross_validate()<br/>nlu/test.py:1900"]
    
    Start --> SplitData["Split Data into K Folds<br/>StratifiedKFold"]
    
    SplitData --> Fold1["Fold 1"]
    SplitData --> Fold2["Fold 2"]
    SplitData --> FoldK["Fold K"]
    
    Fold1 --> Train1["Train on Folds 2-K<br/>train_nlu()"]
    Fold2 --> Train2["Train on Folds 1,3-K<br/>train_nlu()"]
    FoldK --> TrainK["Train on Folds 1-(K-1)<br/>train_nlu()"]
    
    Train1 --> Eval1["Evaluate on Fold 1<br/>combine_result()"]
    Train2 --> Eval2["Evaluate on Fold 2<br/>combine_result()"]
    TrainK --> EvalK["Evaluate on Fold K<br/>combine_result()"]
    
    Eval1 --> Metrics1["Intent/Entity/Response Metrics"]
    Eval2 --> Metrics2["Intent/Entity/Response Metrics"]
    EvalK --> MetricsK["Intent/Entity/Response Metrics"]
    
    Metrics1 --> Aggregate["Aggregate Results<br/>CVEvaluationResult"]
    Metrics2 --> Aggregate
    MetricsK --> Aggregate
    
    Aggregate --> TrainMetrics["train: Dict[str, List[float]]<br/>Accuracy/Precision/F1 per fold"]
    Aggregate --> TestMetrics["test: Dict[str, List[float]]<br/>Accuracy/Precision/F1 per fold"]
    Aggregate --> FinalEval["evaluation: Dict<br/>Final report + errors"]
    
    style Start fill:#e3f2fd
    style Aggregate fill:#c8e6c9
```

**Diagram: K-Fold Cross-Validation Process**

Cross-validation provides more reliable performance estimates by training and evaluating multiple times with different data splits. The `cross_validate()` function:

1. Splits training data into K stratified folds
2. For each fold, trains a model on K-1 folds and evaluates on the remaining fold
3. Aggregates metrics across all folds
4. Returns train and test performance for each fold, plus a final evaluation

The `CVEvaluationResult` contains three dictionaries:
- `train`: Training set metrics per fold (e.g., `{"Accuracy": [0.95, 0.96, 0.94], ...}`)
- `test`: Test set metrics per fold
- `evaluation`: Final aggregate report with errors and confused labels

**Sources**: [rasa/nlu/test.py:1900-2024](), [rasa/nlu/test.py:89-95](), [tests/nlu/test_evaluation.py:514-554]()

---

## Model Comparison and Benchmarking

Rasa supports comparing multiple model configurations to select the best approach:

```mermaid
graph LR
    Configs["Multiple Configs<br/>config1.yml<br/>config2.yml<br/>config3.yml"]
    
    Configs --> Compare["compare_nlu_models()<br/>model_testing.py"]
    
    Compare --> Runs["Multiple Runs<br/>runs=3"]
    
    Runs --> Run1["Run 1"]
    Runs --> Run2["Run 2"]
    Runs --> Run3["Run 3"]
    
    Run1 --> Exclusion["Exclusion Percentages<br/>0%, 25%, 50%, 75%"]
    Run2 --> Exclusion
    Run3 --> Exclusion
    
    Exclusion --> TrainMultiple["Train Each Config<br/>on Each Data Split"]
    
    TrainMultiple --> Results["Collect Results<br/>F1 scores per config"]
    
    Results --> Plot["Plot Comparison Curve<br/>plot_curve()"]
    
    Plot --> Output["results/<br/>comparison.pdf"]
    
    style Configs fill:#e3f2fd
    style Output fill:#c8e6c9
```

**Diagram: Model Comparison Workflow**

Model comparison trains multiple configurations with varying amounts of training data to assess:
- How each configuration performs with different data sizes
- Which configuration is most data-efficient
- Statistical variability across multiple runs

The comparison is invoked via `rasa test nlu --config config1.yml config2.yml config3.yml --runs 3 --percentages 0 25 50 75`.

**Sources**: [rasa/cli/test.py:219-225](), [rasa/utils/plotting.py:312-363]()

---

## CLI Commands Reference

### Training Commands

| Command | Function | Purpose |
|---------|----------|---------|
| `rasa train` | `run_training()` | Train both NLU and Core |
| `rasa train nlu` | `run_nlu_training()` | Train NLU only |
| `rasa train core` | `run_core_training()` | Train Core only |

**Key Arguments**:
- `--data`: Training data paths
- `--config`: Model configuration file
- `--domain`: Domain specification
- `--out`: Output directory for trained models
- `--finetune`: Path to model to finetune (or use latest if no path given)
- `--epoch-fraction`: Fraction of epochs for finetuning

**Sources**: [rasa/cli/train.py:67-122](), [rasa/cli/train.py:134-179](), [rasa/cli/train.py:181-216]()

### Testing Commands

| Command | Function | Purpose |
|---------|----------|---------|
| `rasa test` | `test()` | End-to-end testing |
| `rasa test nlu` | `run_nlu_test()` | Test NLU only |
| `rasa test core` | `run_core_test()` | Test Core only |

**Key Arguments**:
- `--model`: Trained model path
- `--nlu` / `--stories`: Test data paths
- `--out`: Output directory for results
- `--cross-validation`: Enable k-fold cross-validation
- `--folds`: Number of folds (default: 5)
- `--runs`: Number of comparison runs (default: 3)
- `--percentages`: Data exclusion percentages for comparison

**Sources**: [rasa/cli/test.py:245-264](), [rasa/cli/test.py:267-273](), [rasa/cli/test.py:276-280]()

---

## Key Evaluation Functions

### Intent Evaluation

The `evaluate_intents()` function [rasa/nlu/test.py:556-652]() evaluates intent classification:

```python
def evaluate_intents(
    intent_results: List[IntentEvaluationResult],
    output_directory: Optional[Text],
    successes: bool,
    errors: bool,
    disable_plotting: bool,
    report_as_dict: Optional[bool] = None,
) -> Dict
```

**Outputs**:
- Classification report with precision, recall, F1 per intent
- Confusion matrix (PNG)
- Confidence histogram (PNG)
- Success/error JSON files (optional)
- Confused labels for each intent

### Entity Evaluation

The `evaluate_entities()` function [rasa/nlu/test.py:839-952]() evaluates entity extraction per extractor:

```python
def evaluate_entities(
    entity_results: List[EntityEvaluationResult],
    extractors: Set[Text],
    output_directory: Optional[Text],
    successes: bool,
    errors: bool,
    disable_plotting: bool,
    report_as_dict: Optional[bool] = None,
) -> Dict
```

**Key Features**:
- Evaluates each entity extractor separately (DIETClassifier, CRFEntityExtractor, etc.)
- Token-level alignment of predictions with ground truth
- Handles overlapping entities
- Produces per-extractor confusion matrices and histograms

### Response Selection Evaluation

The `evaluate_response_selections()` function [rasa/nlu/test.py:387-501]() evaluates response selector performance:

```python
def evaluate_response_selections(
    response_selection_results: List[ResponseSelectionEvaluationResult],
    output_directory: Optional[Text],
    successes: bool,
    errors: bool,
    disable_plotting: bool,
    report_as_dict: Optional[bool] = None,
) -> Dict
```

**Sources**: [rasa/nlu/test.py:556-652](), [rasa/nlu/test.py:839-952](), [rasa/nlu/test.py:387-501]()

---

## Model Management

### Model Discovery and Selection

The `model.py` module [rasa/model.py:1-119]() provides utilities for finding and selecting models:

| Function | Purpose |
|----------|---------|
| `get_latest_model(path)` | Returns the most recently modified `.tar.gz` in a directory |
| `get_local_model(path)` | Validates and returns a local model path |
| `get_model_for_finetuning(path)` | Gets a validated model for finetuning |
| `project_fingerprint()` | Creates a hash from the Git repository |

These functions are used by the CLI to automatically select models when a directory is provided instead of a specific model file.

**Sources**: [rasa/model.py:19-73](), [rasa/model.py:76-104](), [rasa/model.py:106-118]()

---

## Data Validation Before Training

Before training, Rasa validates the training data to catch common errors:

```mermaid
graph TD
    Validate["validate_files()<br/>cli/utils.py:215"]
    
    Validate --> Importer["TrainingDataImporter<br/>Load all data"]
    
    Importer --> Validator["Validator.from_importer()<br/>validator.py"]
    
    Validator --> Checks{"Validation Checks"}
    
    Checks --> Domain["verify_domain_validity()<br/>Domain structure"]
    Checks --> NLU["verify_nlu()<br/>Intent examples"]
    Checks --> Stories["verify_story_structure()<br/>Story consistency"]
    Checks --> Actions["verify_actions_in_stories_rules()<br/>Action existence"]
    Checks --> Forms["verify_forms_in_stories_rules()<br/>Form usage"]
    Checks --> Slots["verify_form_slots()<br/>Slot mappings"]
    
    Domain --> Result{"All Valid?"}
    NLU --> Result
    Stories --> Result
    Actions --> Result
    Forms --> Result
    Slots --> Result
    
    Result -->|"Yes"| Success["Proceed to Training"]
    Result -->|"No"| Fail["Exit with Error<br/>sys.exit(1)"]
    
    style Validate fill:#e3f2fd
    style Success fill:#c8e6c9
    style Fail fill:#ffcdd2
```

**Diagram: Data Validation Process**

The validation process checks:
- **Domain validity**: Proper structure and unique entity/intent/slot names
- **NLU data**: Sufficient examples per intent, no duplicates
- **Story structure**: Valid action sequences, no contradictions
- **Action references**: All actions used in stories/rules are defined
- **Form configuration**: Required slots are properly mapped

If `--fail-on-validation-warnings` is set, warnings also cause training to abort.

**Sources**: [rasa/cli/utils.py:215-256](), [rasa/cli/utils.py:258-289](), [rasa/cli/train.py:92-99]()

---

## Evaluation Output Artifacts

Evaluation produces multiple output files in the results directory:

### NLU Evaluation Outputs

| File | Content | Generator |
|------|---------|-----------|
| `intent_report.json` | Per-intent precision/recall/F1 | `evaluate_intents()` |
| `intent_confusion_matrix.png` | Intent confusion visualization | `plot_confusion_matrix()` |
| `intent_histogram.png` | Confidence distribution | `plot_paired_histogram()` |
| `intent_errors.json` | Misclassified examples | `_get_intent_errors()` |
| `intent_successes.json` | Correctly classified examples | `write_intent_successes()` |
| `{extractor}_report.json` | Per-entity metrics for each extractor | `evaluate_entities()` |
| `{extractor}_confusion_matrix.png` | Entity confusion matrix | `plot_confusion_matrix()` |
| `{extractor}_histogram.png` | Entity confidence distribution | `plot_paired_histogram()` |
| `response_selection_report.json` | Response selector metrics | `evaluate_response_selections()` |

### Core Evaluation Outputs

| File | Content | Source Module |
|------|---------|---------------|
| `failed_test_stories.yml` | Stories with prediction errors | `rasa.core.test` |
| `successful_test_stories.yml` | Correctly predicted stories | `rasa.core.test` |
| `stories_with_warnings.yml` | Stories with warnings | `rasa.core.test` |

**Sources**: [rasa/nlu/test.py:689-693](), [rasa/utils/plotting.py:74-145](), [rasa/utils/plotting.py:220-310]()

---

## Plotting and Visualization

Rasa generates visual reports using matplotlib:

### Confusion Matrix

The `plot_confusion_matrix()` function [rasa/utils/plotting.py:74-145]() creates confusion matrices showing which classes are confused:

- **Diagonal**: Correct predictions
- **Off-diagonal**: Misclassifications
- **Color intensity**: Logarithmic scale (LogNorm) for better visibility

### Confidence Histograms

The `plot_paired_histogram()` function [rasa/utils/plotting.py:220-310]() creates side-by-side histograms showing:

- **Left (cyan)**: Confidence distribution for correct predictions
- **Right (red)**: Confidence distribution for incorrect predictions

This visualization helps identify if the model is well-calibrated (high confidence = correct, low confidence = incorrect).

**Sources**: [rasa/utils/plotting.py:74-145](), [rasa/utils/plotting.py:220-310](), [rasa/utils/plotting.py:17-51]()

---

## Integration with Training Data Formats

The evaluation system works with the same training data formats used for training. Test data can be provided in:

- **YAML format**: Stories, rules, and NLU examples in `.yml` files
- **JSON format**: Legacy NLU format (deprecated but supported)

The `TrainingDataImporter` loads test data using the same loaders as training data, ensuring consistency. For details on data formats, see [Training Data Formats](#5.2).

**Sources**: [rasa/cli/test.py:188-191](), [rasa/shared/importers/importer.py]()

---

## Finetuning Support

Both training and evaluation support model finetuning, where an existing model is loaded and retrained:

```python
# CLI usage
rasa train --finetune models/my-model.tar.gz --epoch-fraction 0.5
```

The `--finetune` argument accepts:
- **Model path**: Path to a specific model to finetune
- **No argument**: Uses latest model from output directory
- **`--epoch-fraction`**: Reduces training epochs (e.g., 0.5 = half the configured epochs)

The `get_model_for_finetuning()` function [rasa/model.py:76-104]() validates the provided model and returns its path.

**Sources**: [rasa/cli/train.py:124-132](), [rasa/model.py:76-104](), [rasa/cli/arguments/train.py:242-263]()

---

## Performance Metrics Summary

Rasa evaluation computes standard classification and extraction metrics:

### Classification Metrics (Intent, Response Selection)

- **Precision**: TP / (TP + FP) - How many predictions were correct
- **Recall**: TP / (TP + FN) - How many actual instances were found
- **F1 Score**: 2 × (Precision × Recall) / (Precision + Recall) - Harmonic mean
- **Accuracy**: (TP + TN) / Total - Overall correctness

### Entity Extraction Metrics

- **Token-level F1**: F1 score at the individual token level
- **Entity-level F1**: F1 score for complete entity spans
- **Per-extractor metrics**: Separate metrics for each entity extractor component

These metrics are computed using scikit-learn's classification report functionality and customized for Rasa's needs.

**Sources**: [rasa/nlu/test.py:655-687](), [rasa/model_testing.py]()

---

