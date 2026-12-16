<!-- source: DeepWiki mcp.deepwiki.com · repo autogluon/autogluon · page 5 MultiModalPredictor · fetched 2026-11-19 -->

# MultiModalPredictor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multimodal/src/autogluon/multimodal/constants.py](multimodal/src/autogluon/multimodal/constants.py)
- [multimodal/src/autogluon/multimodal/data/__init__.py](multimodal/src/autogluon/multimodal/data/__init__.py)
- [multimodal/src/autogluon/multimodal/data/infer_types.py](multimodal/src/autogluon/multimodal/data/infer_types.py)
- [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py](multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py)
- [multimodal/src/autogluon/multimodal/data/process_image.py](multimodal/src/autogluon/multimodal/data/process_image.py)
- [multimodal/src/autogluon/multimodal/models/mmdet_image.py](multimodal/src/autogluon/multimodal/models/mmdet_image.py)
- [multimodal/src/autogluon/multimodal/models/utils.py](multimodal/src/autogluon/multimodal/models/utils.py)
- [multimodal/src/autogluon/multimodal/predictor.py](multimodal/src/autogluon/multimodal/predictor.py)
- [multimodal/src/autogluon/multimodal/utils/__init__.py](multimodal/src/autogluon/multimodal/utils/__init__.py)
- [multimodal/src/autogluon/multimodal/utils/config.py](multimodal/src/autogluon/multimodal/utils/config.py)
- [multimodal/src/autogluon/multimodal/utils/mmcv.py](multimodal/src/autogluon/multimodal/utils/mmcv.py)
- [multimodal/src/autogluon/multimodal/utils/object_detection.py](multimodal/src/autogluon/multimodal/utils/object_detection.py)
- [multimodal/tests/unittests/others/test_matcher.py](multimodal/tests/unittests/others/test_matcher.py)
- [multimodal/tests/unittests/others/test_object_detection.py](multimodal/tests/unittests/others/test_object_detection.py)
- [multimodal/tests/unittests/predictor/test_predictor.py](multimodal/tests/unittests/predictor/test_predictor.py)

</details>



## Purpose and Scope

`MultiModalPredictor` is AutoGluon's high-level API for automated machine learning on multimodal data combining image, text, tabular (categorical and numerical), and document modalities. This document covers the predictor's architecture, supported problem types, data processing pipeline, and model integration.

For information about the underlying training infrastructure, see [Core Infrastructure](#2). For specific model implementations, see [Model Integration and PEFT](#5.2). For data preprocessing details, see [MultiModal Data Processing](#5.1).

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:1-1666]()

---

## Architecture Overview

### Predictor-Learner Hierarchy

```mermaid
graph TB
    User["User Code"]
    
    Predictor["MultiModalPredictor<br/>(predictor.py)"]
    
    subgraph "Learner Layer"
        BaseLearner["BaseLearner<br/>(default)"]
        MatchingLearner["MatchingLearner<br/>(semantic matching)"]
        ObjectDetectionLearner["ObjectDetectionLearner<br/>(object detection)"]
        NERLearner["NERLearner<br/>(named entity recognition)"]
        FewShotSVMLearner["FewShotSVMLearner<br/>(few-shot classification)"]
        SemanticSegmentationLearner["SemanticSegmentationLearner<br/>(segmentation)"]
        EnsembleLearner["EnsembleLearner<br/>(ensembling wrapper)"]
    end
    
    subgraph "Core Components"
        Preprocessor["MultiModalFeaturePreprocessor<br/>(preprocess_dataframe.py)"]
        DataModule["BaseDataModule<br/>(datamodule.py)"]
        Model["Model Zoo<br/>(TIMM, HF, MMDet)"]
    end
    
    User -->|"fit/predict/evaluate"| Predictor
    Predictor -->|"delegates to"| BaseLearner
    Predictor -->|"delegates to"| MatchingLearner
    Predictor -->|"delegates to"| ObjectDetectionLearner
    Predictor -->|"delegates to"| NERLearner
    Predictor -->|"delegates to"| FewShotSVMLearner
    Predictor -->|"delegates to"| SemanticSegmentationLearner
    Predictor -->|"wraps any learner"| EnsembleLearner
    
    BaseLearner --> Preprocessor
    MatchingLearner --> Preprocessor
    ObjectDetectionLearner --> Preprocessor
    NERLearner --> Preprocessor
    
    Preprocessor --> DataModule
    DataModule --> Model
```

The `MultiModalPredictor` follows a two-tier delegation pattern where the predictor acts as a thin wrapper that delegates all functionality to specialized learner classes. The predictor stores a `_learner` instance selected during initialization based on the `problem_type` parameter.

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:36-245]()

---

## Problem Types and Learner Selection

### Problem Type to Learner Mapping

| Problem Type | Learner Class | Use Case | Zero-Shot Support |
|-------------|---------------|----------|-------------------|
| `binary`, `multiclass`, `regression`, `classification` | `BaseLearner` | Standard classification/regression | No |
| `text_similarity`, `image_similarity`, `image_text_similarity` | `MatchingLearner` | Semantic matching tasks | Yes |
| `object_detection` | `ObjectDetectionLearner` | Bounding box detection | Yes |
| `ner`, `named_entity_recognition` | `NERLearner` | Named entity extraction | No |
| `few_shot_classification` | `FewShotSVMLearner` | Few-shot learning | No |
| `semantic_segmentation` | `SemanticSegmentationLearner` | Pixel-level segmentation | No |
| `feature_extraction` | `BaseLearner` | Embedding extraction | Yes |
| `zero_shot_image_classification` | `BaseLearner` | Zero-shot classification | Yes |

**Learner Selection Logic**:

```mermaid
graph TD
    Init["MultiModalPredictor.__init__<br/>(problem_type)"]
    
    CheckMatching{"is_matching<br/>property?"}
    CheckOD{"problem_type ==<br/>OBJECT_DETECTION?"}
    CheckNER{"problem_type ==<br/>NER?"}
    CheckFewShot{"problem_type ==<br/>FEW_SHOT_CLASSIFICATION?"}
    CheckSegmentation{"problem_type ==<br/>SEMANTIC_SEGMENTATION?"}
    CheckEnsemble{"use_ensemble<br/>== True?"}
    
    BaseLearner["BaseLearner"]
    MatchingLearner["MatchingLearner"]
    ObjectDetectionLearner["ObjectDetectionLearner"]
    NERLearner["NERLearner"]
    FewShotSVMLearner["FewShotSVMLearner"]
    SemanticSegmentationLearner["SemanticSegmentationLearner"]
    EnsembleLearner["EnsembleLearner<br/>(wraps selected learner)"]
    
    Init --> CheckMatching
    CheckMatching -->|Yes| MatchingLearner
    CheckMatching -->|No| CheckOD
    CheckOD -->|Yes| ObjectDetectionLearner
    CheckOD -->|No| CheckNER
    CheckNER -->|Yes| NERLearner
    CheckNER -->|No| CheckFewShot
    CheckFewShot -->|Yes| FewShotSVMLearner
    CheckFewShot -->|No| CheckSegmentation
    CheckSegmentation -->|Yes| SemanticSegmentationLearner
    CheckSegmentation -->|No| BaseLearner
    
    BaseLearner --> CheckEnsemble
    MatchingLearner --> CheckEnsemble
    ObjectDetectionLearner --> CheckEnsemble
    NERLearner --> CheckEnsemble
    FewShotSVMLearner --> CheckEnsemble
    SemanticSegmentationLearner --> CheckEnsemble
    
    CheckEnsemble -->|Yes| EnsembleLearner
    CheckEnsemble -->|No| Final["self._learner = learner"]
    EnsembleLearner --> Final
```

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:208-223](), [multimodal/src/autogluon/multimodal/constants.py:24-41]()

---

## Supported Modalities and Column Types

### Column Type Detection

The predictor automatically infers column types from input DataFrames through the `infer_column_types` function:

| Column Type | Description | Detection Method |
|------------|-------------|------------------|
| `image_path` | File paths to images | Attempts to open files with PIL |
| `image_bytearray` | Raw image bytes | Validates bytearray format |
| `image_base64_str` | Base64 encoded images | Decodes and validates |
| `text` | Natural language text | Checks for sufficient word count and uniqueness |
| `text_ner` | Text for NER tasks | Specified explicitly |
| `categorical` | Categorical features | Low cardinality check |
| `numerical` | Numeric features | Type conversion validation |
| `document_pdf`, `document_image` | Document files | File extension and OCR checks |
| `rois` | Bounding boxes | JSON array validation |
| `semantic_segmentation_img` | Segmentation masks | Specific column naming |

**Type Inference Pipeline**:

```mermaid
graph LR
    DataFrame["pd.DataFrame"]
    
    InferTypes["infer_column_types()<br/>(infer_types.py:553-803)"]
    
    subgraph "Detection Functions"
        IsImage["is_image_column()"]
        IsText["is_text_column()"]
        IsCategorical["is_categorical_column()"]
        IsNumerical["is_numerical_column()"]
        IsDocument["is_document_*_column()"]
        IsROIS["is_rois_column()"]
    end
    
    ColumnTypes["Dict[str, str]<br/>column_types"]
    
    Preprocessor["MultiModalFeaturePreprocessor<br/>(preprocess_dataframe.py:40-663)"]
    
    DataFrame --> InferTypes
    InferTypes --> IsImage
    InferTypes --> IsText
    InferTypes --> IsCategorical
    InferTypes --> IsNumerical
    InferTypes --> IsDocument
    InferTypes --> IsROIS
    
    IsImage --> ColumnTypes
    IsText --> ColumnTypes
    IsCategorical --> ColumnTypes
    IsNumerical --> ColumnTypes
    IsDocument --> ColumnTypes
    IsROIS --> ColumnTypes
    
    ColumnTypes --> Preprocessor
```

**Sources**: [multimodal/src/autogluon/multimodal/data/infer_types.py:553-803](), [multimodal/src/autogluon/multimodal/constants.py:5-18]()

---

## Initialization and Configuration

### Constructor Parameters

The `MultiModalPredictor.__init__()` method accepts the following key parameters:

**Core Parameters**:
- `label`: Target column name for supervised tasks
- `problem_type`: One of the problem types listed above
- `eval_metric`: Metric for evaluation (auto-selected if None)
- `path`: Save directory for model artifacts

**Matching-Specific Parameters**:
- `query`: Query column name for semantic matching
- `response`: Response column name for semantic matching
- `match_label`: Label value indicating a positive match

**Configuration Parameters**:
- `presets`: Quality preset (`best_quality`, `high_quality`, `medium_quality`)
- `hyperparameters`: Override default configurations
- `num_classes`: Number of classes (for object detection)
- `classes`: Class names list
- `pretrained`: Whether to use pretrained weights (default True)

**Ensemble Parameters**:
- `use_ensemble`: Enable ensemble learning (default False)
- `ensemble_size`: Multiplier for ensemble size (default 2)
- `ensemble_mode`: `one_shot` or `sequential`

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:50-181]()

---

## Data Processing Pipeline

### Complete Data Flow

```mermaid
graph TB
    RawData["Raw Data<br/>(pd.DataFrame)"]
    
    subgraph "Type Inference"
        InferColumns["infer_column_types()"]
        InferProblem["infer_problem_type()"]
    end
    
    subgraph "MultiModalFeaturePreprocessor"
        FitX["_fit_x()<br/>(features)"]
        FitY["_fit_y()<br/>(labels)"]
        
        subgraph "Feature Generators"
            CatGen["CategoryFeatureGenerator"]
            NumGen["Pipeline(SimpleImputer, StandardScaler)"]
        end
        
        Transform["transform()"]
    end
    
    subgraph "Modality Processors"
        TextProc["TextProcessor<br/>(tokenization)"]
        ImageProc["ImageProcessor<br/>(transforms)"]
        CatProc["CategoricalProcessor<br/>(embedding)"]
        NumProc["NumericalProcessor<br/>(scaling)"]
        DocProc["DocumentProcessor<br/>(OCR)"]
        ROISProc["MMDetProcessor<br/>(bbox processing)"]
    end
    
    subgraph "Data Module"
        Dataset["BaseDataset"]
        DataLoader["PyTorch DataLoader"]
    end
    
    Model["Model<br/>(TIMM/HF/MMDet)"]
    
    RawData --> InferColumns
    RawData --> InferProblem
    InferColumns --> FitX
    RawData --> FitY
    
    FitX --> CatGen
    FitX --> NumGen
    FitY --> Transform
    
    Transform --> TextProc
    Transform --> ImageProc
    Transform --> CatProc
    Transform --> NumProc
    Transform --> DocProc
    Transform --> ROISProc
    
    TextProc --> Dataset
    ImageProc --> Dataset
    CatProc --> Dataset
    NumProc --> Dataset
    DocProc --> Dataset
    ROISProc --> Dataset
    
    Dataset --> DataLoader
    DataLoader --> Model
```

### Preprocessor Operation

The `MultiModalFeaturePreprocessor` operates in two phases:

**Fit Phase**:
1. `_fit_x()`: Groups columns by modality, initializes generators for categorical/numerical features
2. `_fit_y()`: Initializes label encoder (CustomLabelEncoder) or scaler

**Transform Phase**:
1. `transform_text()`: Collects text data, converts categorical/numerical to text if configured
2. `transform_image()`: Collects image paths/bytearrays
3. `transform_categorical()`: Applies CategoryFeatureGenerator encoding
4. `transform_numerical()`: Applies imputation and scaling
5. `transform_label()`: Encodes or scales labels

**Sources**: [multimodal/src/autogluon/multimodal/data/preprocess_dataframe.py:40-663](), [multimodal/src/autogluon/multimodal/data/infer_types.py:1-803]()

---

## Core API Methods

### Training: `fit()`

```python
predictor.fit(
    train_data: Union[pd.DataFrame, str],
    tuning_data: Optional[Union[pd.DataFrame, str]] = None,
    hyperparameters: Optional[Union[str, Dict, List[str]]] = None,
    time_limit: Optional[int] = None,
    column_types: Optional[dict] = None,
    holdout_frac: Optional[float] = None,
    seed: Optional[int] = 0,
    standalone: Optional[bool] = True,
)
```

**Workflow**:
1. Converts teacher predictor to learner if provided for distillation
2. Converts predictor list to learner list for ensembling
3. Delegates to `self._learner.fit()` with all parameters
4. Returns self for method chaining

**Key Parameters**:
- `train_data`: Training DataFrame or path to COCO/VOC annotation file
- `tuning_data`: Validation data (auto-split if None)
- `time_limit`: Maximum training time in seconds
- `hyperparameters`: Configuration overrides (string/dict/list format)
- `column_types`: Manual column type specification
- `teacher_predictor`: Teacher model for knowledge distillation
- `standalone`: Save models for offline deployment

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:418-561]()

---

### Prediction: `predict()` and `predict_proba()`

```python
# Class/regression prediction
predictions = predictor.predict(
    data: Union[pd.DataFrame, dict, list, str],
    as_pandas: Optional[bool] = None,
    realtime: Optional[bool] = False,
)

# Probability prediction (classification only)
probabilities = predictor.predict_proba(
    data: Union[pd.DataFrame, dict, list, str],
    as_pandas: Optional[bool] = None,
    as_multiclass: Optional[bool] = True,
    realtime: Optional[bool] = False,
)
```

**Realtime vs. Batch Inference**:
- `realtime=False`: Default batched inference with DataLoader
- `realtime=True`: Processes samples one-by-one, efficient for small data or streaming

**Return Formats**:
- `as_pandas=True`: Returns pd.Series or pd.DataFrame
- `as_pandas=False`: Returns numpy array
- `as_multiclass=False` (binary only): Returns single probability per sample

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:638-735]()

---

### Evaluation: `evaluate()`

```python
scores = predictor.evaluate(
    data: Union[pd.DataFrame, dict, list, str],
    metrics: Optional[Union[str, List[str]]] = None,
    return_pred: Optional[bool] = False,
    realtime: Optional[bool] = False,
)
```

**Behavior**:
- Computes specified metrics or the predictor's `eval_metric`
- For matching tasks: supports ranking metrics (NDCG, Recall, MRR, Precision)
- For detection tasks: supports COCO metrics (mAP, mAP@50, mAP@75, etc.)
- Returns dict of metric scores, optionally with predictions

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:563-636]()

---

### Feature Extraction: `extract_embedding()`

```python
embeddings = predictor.extract_embedding(
    data: Union[pd.DataFrame, dict, list],
    return_masks: Optional[bool] = False,
    as_tensor: Optional[bool] = False,
    as_pandas: Optional[bool] = False,
    realtime: Optional[bool] = False,
    signature: Optional[str] = None,
)
```

**Use Cases**:
- Extract learned representations from models
- Semantic search applications
- Transfer learning to downstream tasks
- Visualizations (t-SNE, UMAP)

**Parameters**:
- `signature`: For matchers, specify "query" or "response" tower
- `return_masks`: Include validity masks for samples with missing features
- `as_tensor`: Return PyTorch tensors instead of numpy arrays

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:737-786]()

---

## Model Integration

### Supported Model Families

```mermaid
graph TB
    Predictor["MultiModalPredictor"]
    
    subgraph "Image Models"
        TIMM["TIMM Models<br/>(timm_image.py)<br/>Swin, ResNet, ViT, etc."]
        CLIPImage["CLIP Image Tower<br/>(clip.py)"]
        MMDet["MMDetection<br/>(mmdet_image.py)<br/>YOLO, Faster R-CNN"]
    end
    
    subgraph "Text Models"
        HFText["HuggingFace Transformers<br/>(hf_text.py)<br/>BERT, RoBERTa, ELECTRA"]
        CLIPText["CLIP Text Tower<br/>(clip.py)"]
        TFew["T-Few/T5<br/>(t_few.py)<br/>Few-shot prompting"]
        NERText["NER Models<br/>(ner_text.py)<br/>Token classification"]
    end
    
    subgraph "Tabular Models"
        NumMLP["Numerical MLP<br/>(numerical_mlp.py)"]
        CatMLP["Categorical MLP<br/>(categorical_mlp.py)"]
        FTTransformer["FT-Transformer<br/>(ft_transformer.py)"]
    end
    
    subgraph "Fusion Models"
        FusionMLP["Fusion MLP<br/>(fusion_mlp.py)"]
        FusionTransformer["Fusion Transformer<br/>(fusion_transformer.py)"]
        FusionNER["Fusion NER<br/>(fusion_ner.py)"]
    end
    
    subgraph "Document Models"
        DocTransformer["Document Transformer<br/>(document_transformer.py)<br/>LayoutLM variants"]
    end
    
    subgraph "Segmentation Models"
        SAM["Segment Anything Model<br/>(sam.py)"]
        MetaTransformer["Meta-Transformer<br/>(meta_transformer.py)"]
    end
    
    Predictor --> TIMM
    Predictor --> CLIPImage
    Predictor --> MMDet
    Predictor --> HFText
    Predictor --> CLIPText
    Predictor --> TFew
    Predictor --> NERText
    Predictor --> NumMLP
    Predictor --> CatMLP
    Predictor --> FTTransformer
    Predictor --> FusionMLP
    Predictor --> FusionTransformer
    Predictor --> FusionNER
    Predictor --> DocTransformer
    Predictor --> SAM
    Predictor --> MetaTransformer
```

### Model Configuration via Hyperparameters

Models are configured through the `hyperparameters` parameter using dot notation:

```python
hyperparameters = {
    # Model selection
    "model.names": ["timm_image", "hf_text", "fusion_mlp"],
    
    # TIMM image model
    "model.timm_image.checkpoint_name": "swin_tiny_patch4_window7_224",
    
    # HuggingFace text model
    "model.hf_text.checkpoint_name": "google/electra-small-discriminator",
    
    # Training configuration
    "optim.max_epochs": 10,
    "optim.learning_rate": 1e-4,
    "optim.lr_decay": 0.9,
    
    # PEFT (Parameter-Efficient Fine-Tuning)
    "optim.peft": "lora",  # or "ia3", "bit_fit", "norm_fit"
    
    # Data processing
    "data.categorical.convert_to_text": False,
    "data.numerical.convert_to_text": False,
}
```

**Configuration Keys**:
- `model.*`: Model architecture and checkpoints
- `data.*`: Data preprocessing settings
- `optim.*`: Optimization and training parameters
- `env.*`: Environment settings (GPUs, workers, batch size)

**Sources**: [multimodal/src/autogluon/multimodal/utils/config.py:1-680](), [multimodal/src/autogluon/multimodal/constants.py:228-234]()

---

## Parameter-Efficient Fine-Tuning (PEFT)

### Supported PEFT Strategies

| Strategy | Description | Trainable Parameters | Use Case |
|----------|-------------|---------------------|----------|
| `lora` | Low-Rank Adaptation | Low-rank matrices | General fine-tuning |
| `lora_bias` | LoRA + bias terms | LoRA + biases | Better expressiveness |
| `lora_norm` | LoRA + normalization | LoRA + LayerNorm | Stable training |
| `ia3` | Infused Adapter by Inhibiting and Amplifying Inner Activations | Learned vectors | Very parameter-efficient |
| `ia3_lora` | Combined IA3 + LoRA | Both mechanisms | Maximum flexibility |
| `bit_fit` | Only bias terms | Bias parameters only | Extremely lightweight |
| `norm_fit` | Only normalization | LayerNorm parameters | Specific to transformers |
| `conv_lora` | LoRA for convolutions | Low-rank conv filters | Vision models |

### PEFT Application

```mermaid
graph LR
    Model["Pretrained Model<br/>(frozen)"]
    
    InjectAdaptation["inject_adaptation_to_linear_layer()<br/>(models/utils.py:536-594)"]
    
    subgraph "Adaptation Layers"
        LoRALinear["LoRALinear<br/>(adaptation_layers.py)"]
        IA3Linear["IA3Linear"]
        IA3LoRALinear["IA3LoRALinear"]
    end
    
    AdaptedModel["Model with<br/>Adaptation Layers"]
    
    Training["Training<br/>(only adapters updated)"]
    
    Model --> InjectAdaptation
    InjectAdaptation --> LoRALinear
    InjectAdaptation --> IA3Linear
    InjectAdaptation --> IA3LoRALinear
    
    LoRALinear --> AdaptedModel
    IA3Linear --> AdaptedModel
    IA3LoRALinear --> AdaptedModel
    
    AdaptedModel --> Training
```

**Configuration**:
```python
hyperparameters = {
    "optim.peft": "lora",
    "optim.lora_r": 8,        # Rank of LoRA matrices
    "optim.lora_alpha": 16,   # Scaling factor
}
```

**Sources**: [multimodal/src/autogluon/multimodal/constants.py:254-283](), [multimodal/src/autogluon/multimodal/models/utils.py:485-594]()

---

## Save and Load

### Saving Models

```python
predictor.save(
    path: str,
    standalone: Optional[bool] = True
)
```

**Standalone Mode**:
- `standalone=True`: Downloads and saves all model weights locally, enabling offline deployment
- `standalone=False`: Saves only trained parameters, requires internet connection on load

**Saved Artifacts**:
- `model.ckpt` or `last.ckpt`: Model checkpoint
- `config.yaml`: Configuration
- `assets.json`: Metadata including learner class
- `df_preprocessor.pkl`: Fitted preprocessor
- Tokenizers and model configs (if standalone)

### Loading Models

```python
predictor = MultiModalPredictor.load(
    path: str,
    resume: Optional[bool] = False,
    verbosity: Optional[int] = 3,
)
```

**Load Behavior**:
- Automatically detects learner class from `assets.json`
- Loads preprocessor state
- Restores model weights from checkpoint
- `resume=True`: Loads `last.ckpt` for continuing interrupted training
- `resume=False`: Loads `model.ckpt` for inference

**Security Warning**: Uses pickle for deserialization. Only load from trusted sources.

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:788-887]()

---

## Object Detection Specifics

### MMDetection Integration

The `ObjectDetectionLearner` integrates with MMDetection for object detection tasks:

**Supported Formats**:
- COCO JSON annotations
- VOC XML annotations
- DataFrame with `image` and `rois` columns

**Configuration**:
```python
predictor = MultiModalPredictor(
    problem_type="object_detection",
    num_classes=10,  # or inferred from data
    classes=["cat", "dog", ...],  # class names
    hyperparameters={
        "model.mmdet_image.checkpoint_name": "yolox_s",
        "model.mmdet_image.output_bbox_format": "xyxy",  # or "xywh"
        "model.mmdet_image.frozen_layers": ["backbone"],  # optional
    }
)
```

**Bounding Box Format**:
- `rois` column: List of `[xmin, ymin, xmax, ymax, class_id]` per image
- Output format controlled by `output_bbox_format` parameter

**Zero-Shot Inference**:
Object detection models support zero-shot inference without calling `.fit()`:

```python
predictor = MultiModalPredictor(
    problem_type="object_detection",
    hyperparameters={"model.mmdet_image.checkpoint_name": "yolox_s"}
)
predictions = predictor.predict(image_paths)  # Works without fit()
```

**Sources**: [multimodal/src/autogluon/multimodal/models/mmdet_image.py:1-438](), [multimodal/src/autogluon/multimodal/utils/object_detection.py:1-1011]()

---

## Semantic Matching

### Matcher Architecture

For semantic matching tasks (`text_similarity`, `image_similarity`, `image_text_similarity`), the predictor uses `MatchingLearner`:

**Initialization**:
```python
matcher = MultiModalPredictor(
    query="query_column",      # or list of columns
    response="response_column", # or list of columns
    problem_type="text_similarity",
    match_label=1,  # label indicating positive match
)
```

**Training Modes**:
1. **Paired Training**: DataFrame with `query`, `response`, and `label` columns
2. **Triplet Training**: Automatically constructs positive/negative pairs
3. **Contrastive Learning**: Uses `contrastive_loss` or `multi_negatives_softmax_loss`

**Inference**:
```python
# Extract embeddings
query_embeddings = matcher.extract_embedding(query_data, signature="query")
response_embeddings = matcher.extract_embedding(response_data, signature="response")

# Semantic search
from autogluon.multimodal.utils import semantic_search
hits = semantic_search(
    matcher=matcher,
    query_data=queries,
    response_data=corpus,
    top_k=5,
    similarity_type="cosine"  # or "dot_prod"
)
```

**Supported Models**:
- CLIP: Joint image-text matching
- Sentence Transformers: Text-text matching
- TIMM + fusion: Image-image or custom matching

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:110-120](), [multimodal/src/autogluon/multimodal/constants.py:313-348]()

---

## Ensemble Learning

### Ensemble Configuration

```python
predictor = MultiModalPredictor(
    label="target",
    use_ensemble=True,
    ensemble_size=2,        # multiplier for model count
    ensemble_mode="one_shot"  # or "sequential"
)
```

**Ensemble Modes**:
- `one_shot`: Classic ensemble selection across all models
- `sequential`: Iteratively grows ensemble by adding best next model

**Requirements**:
- Only works with multimodal data (image+text, image+tabular, text+tabular)
- Supports classification and regression tasks
- Wraps selected learner with `EnsembleLearner`

**Workflow**:
1. Train multiple models with different random seeds
2. Select best k models based on validation performance
3. Aggregate predictions (voting for classification, averaging for regression)

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:172-181](), [multimodal/src/autogluon/multimodal/predictor.py:221-222]()

---

## Properties and Utilities

### Predictor Properties

The predictor exposes various properties for inspection:

```python
# Model information
predictor.total_parameters      # Total parameter count
predictor.trainable_parameters  # Trainable parameter count
predictor.model_size           # Model size in MB

# Configuration
predictor.problem_type         # Detected/specified problem type
predictor.label                # Label column name
predictor.column_types         # Inferred column types dict
predictor.eval_metric          # Evaluation metric
predictor.validation_metric    # Validation metric

# Classification specific
predictor.class_labels         # Original class names
predictor.positive_class       # Positive class (binary)

# Detection specific
predictor.classes              # Object classes list

# Matching specific
predictor.query                # Query column name(s)
predictor.response             # Response column name(s)
predictor.match_label          # Match indicator value
```

### Utility Methods

```python
# GPU configuration
predictor.set_num_gpus(num_gpus)
predictor.get_num_gpus()

# Logging
predictor.set_verbosity(verbosity)  # 0-4 scale
```

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:246-416]()

---

## Advanced Features

### Continuous Fine-Tuning

The predictor supports continuous fine-tuning by calling `.fit()` multiple times:

```python
# Initial training
predictor.fit(train_data, time_limit=3600)

# Continue training with more epochs
predictor.fit(train_data, hyperparameters={"optim.max_epochs": 20})

# Fine-tune on new data
predictor.fit(new_train_data, time_limit=1800)
```

**Behavior**:
- Loads existing checkpoint if available
- Resumes training from saved state
- Useful for incremental learning

### Knowledge Distillation

```python
# Teacher model (larger, pre-trained)
teacher = MultiModalPredictor.load("teacher_path")

# Student model (smaller)
student = MultiModalPredictor(label="target")

# Distill knowledge
student.fit(
    train_data,
    teacher_predictor=teacher,
    hyperparameters={"model.names": ["hf_text"]}
)
```

**Mechanism**:
- Teacher generates soft labels (logits/probabilities)
- Student learns to mimic teacher's predictions
- Enables model compression

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:495-532]()

### Hyperparameter Tuning

```python
predictor.fit(
    train_data,
    hyperparameter_tune_kwargs={
        "num_trials": 10,
        "scheduler": "ASHA",  # or FIFO, hyperband
        "searcher": "random",  # or bayesopt, optuna
    }
)
```

**HPO Integration**:
- Uses Ray Tune for distributed hyperparameter optimization
- Supports multiple schedulers and search algorithms
- Search space defined through AutoGluon's `space` module
- Filtered search space for specific models via `filter_search_space()`

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:502-518](), [multimodal/src/autogluon/multimodal/utils/config.py:17-50]()

---

## Key Implementation Details

### Verbosity Control

Logging verbosity is managed at multiple levels:

```python
set_logger_verbosity(verbosity)  # AutoGluon loggers
transformers.logging.set_verbosity(level)  # HuggingFace
pl_logger.propagate = False  # PyTorch Lightning
```

**Levels**:
- 0: Errors only
- 1: Warnings
- 2: Key print statements (default)
- 3: Detailed logging
- 4: Debug information

### Progress Bar Control

Progress bars can be disabled via:
1. Environment variable: `os.environ["AUTOMM_TUTORIAL_MODE"]`
2. Initialization parameter: `enable_progress_bar=False`
3. Automatically disabled in non-interactive environments

**Sources**: [multimodal/src/autogluon/multimodal/predictor.py:198-201](), [multimodal/src/autogluon/multimodal/predictor.py:387-405]()

---

## Testing and Validation

### Test Coverage

The predictor is extensively tested through:

**Unit Tests** ([multimodal/tests/unittests/predictor/test_predictor.py]()):
- Basic fit/predict/evaluate workflows
- Different model combinations (TIMM, HF, CLIP, T-Few)
- PEFT strategies (LoRA, IA3, BitFit, NormFit)
- Save/load functionality
- Realtime inference
- Standalone mode (offline deployment)
- Continuous fine-tuning

**Object Detection Tests** ([multimodal/tests/unittests/others/test_object_detection.py]()):
- MMDetection integration
- COCO format handling
- Zero-shot inference
- Custom checkpoint loading
- Bounding box format conversion

**Matcher Tests** ([multimodal/tests/unittests/others/test_matcher.py]()):
- Text-text similarity
- Image-image similarity
- Image-text similarity
- Semantic search functionality
- Ranking metrics evaluation
- Realtime inference for matchers

**Sources**: [multimodal/tests/unittests/predictor/test_predictor.py:1-429](), [multimodal/tests/unittests/others/test_object_detection.py:1-294](), [multimodal/tests/unittests/others/test_matcher.py:1-403]()

---

