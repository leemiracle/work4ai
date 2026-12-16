<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tensor2robot · page 5 Model Serving & Inference · fetched 2026-11-24 -->

# Model Serving & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [predictors/exported_savedmodel_predictor.py](predictors/exported_savedmodel_predictor.py)
- [predictors/exported_savedmodel_predictor_test.py](predictors/exported_savedmodel_predictor_test.py)
- [predictors/saved_model_v2_predictor.py](predictors/saved_model_v2_predictor.py)
- [predictors/saved_model_v2_predictor_test.py](predictors/saved_model_v2_predictor_test.py)
- [requirements.txt](requirements.txt)
- [research/qtopt/optimizer_builder.py](research/qtopt/optimizer_builder.py)

</details>



This document covers the T2R model serving and inference system, which provides the infrastructure for loading trained models and running predictions on them. The system supports both TensorFlow 1.x and 2.x SavedModels, with automatic model restoration, feature specification management, and robust error handling.

For information about model export and preparation for serving, see [Export Generators](#5.2). For details on the training infrastructure that produces these models, see [Training & Evaluation](#4).

## Predictor Architecture

The T2R serving system is built around a hierarchy of predictor classes that abstract model loading and inference execution:

### Class Hierarchy

```mermaid
classDiagram
    class AbstractPredictor {
        <<abstract>>
        +predict(features)
        +get_feature_specification()
        +get_label_specification()
        +restore()
        +init_randomly()
        +close()
        +assert_is_loaded()
    }
    
    class ExportedSavedModelPredictor {
        -_export_dir: str
        -_predict_fn: Callable
        -_feature_spec: TensorSpecStruct
        -_label_spec: TensorSpecStruct
        -_global_step: int
        +predict(features)
        +restore(is_async=False)
        +model_version: int
        +global_step: int
        +model_path: str
    }
    
    class SavedModelPredictorBase {
        <<abstract>>
        -_saved_model_path: str
        -_model: SavedModel
        -_feature_spec: TensorSpecStruct
        -_label_spec: TensorSpecStruct
        +predict(features)
        +wait_and_restore()
        +restore(checkpoint_dir=None)
    }
    
    class SavedModelTF2Predictor {
        +predict(features)
        +global_step: int
    }
    
    class SavedModelTF1Predictor {
        -_graph: tf.Graph
        -_session: tf.Session
        -_predictions: Tensor
        -_features: Dict
        +predict(features)
        +restore()
        +global_step: int
    }
    
    AbstractPredictor <|-- ExportedSavedModelPredictor
    AbstractPredictor <|-- SavedModelPredictorBase
    SavedModelPredictorBase <|-- SavedModelTF2Predictor
    SavedModelPredictorBase <|-- SavedModelTF1Predictor
```

Sources: [predictors/exported_savedmodel_predictor.py:53-360](), [predictors/saved_model_v2_predictor.py:33-290]()

### Core Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `ExportedSavedModelPredictor` | Primary predictor for T2R exported models | Model versioning, async restoration, T2R assets integration |
| `SavedModelTF2Predictor` | TF2.x compatible predictor | Eager execution support, numpy output conversion |
| `SavedModelTF1Predictor` | TF1.x compatible predictor | Graph mode execution, session management |
| `SavedModelPredictorBase` | Base class for SavedModel predictors | Common model loading logic, feature expansion |

## Model Loading and Restoration

The model loading process involves discovering saved models, loading T2R assets, and initializing the prediction function:

### Model Discovery Flow

```mermaid
flowchart TD
    A["export_dir"] --> B{"_is_final_export_dir()"}
    B -->|True| C["Direct model path"]
    B -->|False| D["_latest_valid_model_dirs()"]
    D --> E["Scan subdirectories"]
    E --> F["Filter numeric timestamps"]
    F --> G["Check for saved_model.pb"]
    G --> H["Check for assets.extra/t2r_assets.pbtxt"]
    H --> I["Select latest valid model"]
    
    C --> J["Load T2R Assets"]
    I --> J
    J --> K["tensorspec_utils.load_t2r_assets_to_file()"]
    K --> L["TensorSpecStruct.from_proto()"]
    L --> M["Load SavedModel"]
    M --> N["contrib_predictor.from_saved_model()"]
    N --> O["Ready for inference"]
```

Sources: [predictors/exported_savedmodel_predictor.py:164-272](), [predictors/saved_model_v2_predictor.py:129-173]()

### Restoration Options

The `ExportedSavedModelPredictor` supports multiple restoration modes:

```python
@gin.constants_from_enum
class RestoreOptions(enum.Enum):
  DO_NOT_RESTORE = 0
  RESTORE_SYNCHRONOUSLY = 1
  RESTORE_ASYNCHRONOUSLY = 2
```

- **DO_NOT_RESTORE**: Manual restoration required via `restore()` call
- **RESTORE_SYNCHRONOUSLY**: Blocks constructor until model is loaded
- **RESTORE_ASYNCHRONOUSLY**: Loads model in background thread

Sources: [predictors/exported_savedmodel_predictor.py:45-50](), [predictors/exported_savedmodel_predictor.py:90-92]()

## T2R Assets Integration

T2R models store metadata in `assets.extra/t2r_assets.pbtxt` files that contain feature and label specifications:

### Assets Loading Process

```mermaid
sequenceDiagram
    participant P as "Predictor"
    participant F as "File System"
    participant TU as "tensorspec_utils"
    participant TS as "TensorSpecStruct"
    
    P->>F: Check for t2r_assets.pbtxt
    F-->>P: File exists
    P->>TU: load_t2r_assets_to_file()
    TU-->>P: t2r_assets proto
    P->>TS: TensorSpecStruct.from_proto(feature_spec)
    TS-->>P: _feature_spec
    P->>TS: TensorSpecStruct.from_proto(label_spec)
    TS-->>P: _label_spec
    P->>P: Store global_step if available
```

Sources: [predictors/exported_savedmodel_predictor.py:230-245](), [predictors/saved_model_v2_predictor.py:160-168]()

## Inference Execution

### Feature Processing and Prediction

The inference process handles feature preprocessing, dimension expansion, and prediction execution:

```mermaid
flowchart LR
    A["Input features"] --> B["assert_is_loaded()"]
    B --> C["Feature specification lookup"]
    C --> D["_maybe_expand_dim()"]
    D --> E["Dimension expansion if needed"]
    E --> F["self._predict_fn(features)"]
    F --> G["Prediction results"]
    
    subgraph "Feature Expansion Logic"
        H["Check model_spec.shape"]
        I["Compare with input shape"]
        J["np.expand_dims(val, 0) if match"]
    end
    
    D --> H
    H --> I
    I --> J
    J --> E
```

Sources: [predictors/exported_savedmodel_predictor.py:94-118](), [predictors/saved_model_v2_predictor.py:61-91]()

### TF1 vs TF2 Prediction Differences

| Aspect | TF1 Predictor | TF2 Predictor |
|--------|---------------|---------------|
| Execution | Session-based graph execution | Eager execution with concrete functions |
| Output format | TensorFlow tensors | Numpy arrays (via `.numpy()`) |
| Session management | Manual session and graph management | Automatic session handling |
| Initialization | Variable initialization required | No explicit initialization |

Sources: [predictors/saved_model_v2_predictor.py:256-289](), [predictors/saved_model_v2_predictor.py:219-227]()

## Model Versioning and Monitoring

### Version Management

The predictors provide access to model metadata for monitoring and debugging:

```python
@property
def model_version(self):
    """The timestamp since Unix Epoch identifying the exported model."""
    return int(os.path.basename(self._latest_export_dir))

@property  
def global_step(self):
    """The global step the model was exported at."""
    return self._global_step

@property
def model_path(self):
    """The path of the model currently in use."""
    return self._latest_export_dir
```

Sources: [predictors/exported_savedmodel_predictor.py:288-312](), [predictors/saved_model_v2_predictor.py:191-207]()

### Continuous Model Updates

The `wait_and_restore()` method enables continuous monitoring for new model versions:

```mermaid
flowchart TD
    A["wait_and_restore()"] --> B["Scan for new model directories"]
    B --> C["Filter numeric timestamps"]
    C --> D{"New model available?"}
    D -->|No| E["Sleep 10 seconds"]
    E --> B
    D -->|Yes| F["restore(checkpoint_dir)"]
    F --> G{"Restore successful?"}
    G -->|Yes| H["Update _last_checkpoint_path"]
    G -->|No| I["Try next model"]
    I --> D
    H --> J["Return True"]
```

Sources: [predictors/saved_model_v2_predictor.py:104-128]()

## Configuration and Deployment

### Gin Configuration

The predictors support Gin configuration for deployment customization:

```python
@gin.configurable
def create_tf_config(per_process_gpu_memory_fraction):
    """Creates TensorFlow configuration for GPU memory management."""
    tf_config = tf.ConfigProto()
    if per_process_gpu_memory_fraction is not None:
        tf_config.gpu_options.CopyFrom(
            tf.GPUOptions(per_process_gpu_memory_fraction=per_process_gpu_memory_fraction))
    return tf_config
```

Sources: [predictors/exported_savedmodel_predictor.py:35-42]()

### Error Handling and Timeouts

The system includes robust error handling with configurable timeouts:

- **Model discovery timeout**: Configurable wait time for model availability
- **Loading retry logic**: Automatic retry with exponential backoff
- **Busy waiting**: Throttled polling to avoid resource exhaustion
- **Graceful degradation**: Clear error messages for debugging

Sources: [predictors/exported_savedmodel_predictor.py:207-272](), [predictors/saved_model_v2_predictor.py:143-157]()

---

