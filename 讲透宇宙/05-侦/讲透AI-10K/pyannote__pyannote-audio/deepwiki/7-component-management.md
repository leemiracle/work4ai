<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 7 Component Management · fetched 2026-11-19 -->

# Component Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



## Purpose and Scope

Component Management in pyannote.audio refers to the system for loading, storing, and managing the various components that make up the audio processing pipeline. This includes pipelines, models, calibration objects, and PLDA transformations. The system provides a unified interface for loading components from multiple sources (Hugging Face Hub, local filesystem, or Python objects) and handles version compatibility, authentication, and caching.

For information about how pipelines orchestrate these components during inference, see [Pipeline Overview and Workflow](#4.1). For details on device management after components are loaded, see [Device Management](#7.3).

## Component Types

pyannote.audio manages four primary component types, each with its own class and loading mechanism:

| Component | Class | Primary Asset File | Purpose |
|-----------|-------|-------------------|---------|
| Pipeline | `Pipeline` | `config.yaml` | Orchestrates processing stages |
| Model | `Model` | `pytorch_model.bin` | Neural network weights and architecture |
| Calibration | `Calibration` | `calibration.safetensors` | Logit/distance calibration curves |
| PLDA | `PLDA` | `xvec_transform.npz`, `plda.npz` | Probabilistic Linear Discriminant Analysis |

### Pipeline

Pipelines coordinate multiple models and processing steps. A pipeline configuration specifies the models to use, their parameters, and how to combine their outputs. The `Pipeline.from_pretrained()` method loads both the pipeline configuration and its dependent components.

### Model

Models are PyTorch Lightning modules that contain neural network architectures and trained weights. The `Model.from_pretrained()` method loads model checkpoints, validates dependencies, and instantiates the correct model class based on metadata stored in the checkpoint.

### Calibration

Calibration objects transform raw model outputs (logits or distances) into calibrated probabilities using isotonic regression. The `Calibration.from_pretrained()` method loads the fitted calibration curves stored in safetensors format.

### PLDA

PLDA (Probabilistic Linear Discriminant Analysis) objects transform speaker embeddings into a space where probabilistic scoring is more effective. Used primarily in VBx clustering, PLDA requires both transformation and model parameters stored in separate numpy archives.

**Sources:** [src/pyannote/audio/core/pipeline.py:134-301](), [src/pyannote/audio/core/model.py:69-655](), [src/pyannote/audio/core/calibration.py:37-227](), [src/pyannote/audio/core/plda.py:33-135]()

## Unified Loading Pattern

All component types follow a consistent three-step loading pattern implemented in their respective `from_pretrained()` class methods:

```mermaid
flowchart TD
    Input["from_pretrained(checkpoint, ...)"]
    
    CheckType{"Source Type?"}
    
    IsObject["Already instantiated object"]
    IsLocal["Local file/directory path"]
    IsHF["Hugging Face identifier"]
    
    ReturnObject["Return object as-is"]
    LoadLocal["Load from local filesystem"]
    DownloadHF["Download from HF Hub via<br/>download_from_hf_hub()"]
    
    ValidateDeps["check_dependencies()"]
    
    Instantiate["Instantiate component"]
    
    Output["Return component instance"]
    
    Input --> CheckType
    
    CheckType -->|"isinstance()"| IsObject
    CheckType -->|"os.path.isfile()<br/>os.path.isdir()"| IsLocal
    CheckType -->|"else"| IsHF
    
    IsObject --> ReturnObject --> Output
    IsLocal --> LoadLocal
    IsHF --> DownloadHF
    
    LoadLocal --> ValidateDeps
    DownloadHF --> ValidateDeps
    
    ValidateDeps --> Instantiate
    Instantiate --> Output
```

**Pattern Implementation**

The source type is determined by inspecting the `checkpoint` argument:

1. **Object Check**: If `isinstance(checkpoint, ComponentClass)`, return immediately
2. **Local Check**: Use `os.path.isfile()` or `os.path.isdir()` to detect filesystem paths
3. **Remote Check**: Assume Hugging Face Hub identifier if neither of above

**Sources:** [src/pyannote/audio/core/pipeline.py:136-216](), [src/pyannote/audio/core/model.py:498-593](), [src/pyannote/audio/core/calibration.py:158-227](), [src/pyannote/audio/core/plda.py:66-135]()

## Source Resolution and Loading

### Source Type Detection

```mermaid
graph TB
    Start["Checkpoint Argument"]
    
    subgraph "Type Detection"
        CheckDict{"isinstance(dict)?"}
        CheckDir{"os.path.isdir()?"}
        CheckFile{"os.path.isfile()?"}
        CheckByteIO{"isinstance(io.BytesIO)?"}
    end
    
    subgraph "Resolution"
        UseDict["Treat as config dict<br/>(Pipeline only)"]
        UseDir["Look for asset file<br/>in directory"]
        UseFile["Use file directly"]
        UseByteIO["Load from buffer<br/>(Model only)"]
        UseHF["Treat as HF identifier<br/>e.g. 'pyannote/model-name'"]
    end
    
    subgraph "Validation"
        CheckRevision{"revision param<br/>provided?"}
        RaiseError["Raise ValueError:<br/>Revisions cannot be used<br/>with local checkpoints"]
        Continue["Continue loading"]
    end
    
    Start --> CheckDict
    CheckDict -->|Yes| UseDict
    CheckDict -->|No| CheckByteIO
    CheckByteIO -->|Yes| UseByteIO
    CheckByteIO -->|No| CheckDir
    CheckDir -->|Yes| UseDir
    CheckDir -->|No| CheckFile
    CheckFile -->|Yes| UseFile
    CheckFile -->|No| UseHF
    
    UseDict --> Continue
    UseByteIO --> CheckRevision
    UseDir --> CheckRevision
    UseFile --> CheckRevision
    UseHF --> Continue
    
    CheckRevision -->|Yes| RaiseError
    CheckRevision -->|No| Continue
```

### Local Loading

For local sources, the system locates asset files within the specified path:

**Directory Structure:**
- If `checkpoint` is a directory, look for `AssetFileName.value` (e.g., `config.yaml`, `pytorch_model.bin`) inside
- If `subfolder` is specified, look in `checkpoint/subfolder/AssetFileName.value`
- If `checkpoint` is a file, use it directly

**Example:**
```python
# These are equivalent:
model = Model.from_pretrained("/path/to/checkpoint/pytorch_model.bin")
model = Model.from_pretrained("/path/to/checkpoint")
```

### Remote Loading via Hugging Face Hub

For remote sources, the system uses `download_from_hf_hub()` to retrieve files:

```mermaid
sequenceDiagram
    participant Client as Component.from_pretrained()
    participant Download as download_from_hf_hub()
    participant HF as huggingface_hub.hf_hub_download()
    participant Cache as Local Cache
    
    Client->>Download: checkpoint="org/model"<br/>asset_file=AssetFileName
    
    Download->>Download: Check if token starts with "hf_"
    Note over Download: Filter out pyannoteAI API keys
    
    Download->>HF: model_id, filename,<br/>revision, token, cache_dir
    
    alt File in cache
        HF->>Cache: Return cached path
        Cache->>Download: path
    else Not in cache
        HF->>HF: Download from hub
        HF->>Cache: Save to cache
        HF->>Download: path
    end
    
    alt Success
        Download->>Client: path to cached file
    else HTTP Error
        Download->>Download: Print helpful error message
        Download->>Client: Raise exception
    end
```

**Token Handling:**

The system intelligently handles authentication tokens:
- Tokens starting with `"hf_"` are passed to Hugging Face Hub
- Other tokens (e.g., pyannoteAI API keys) are filtered out at [src/pyannote/audio/utils/hf_hub.py:75-77]()

**Error Messages:**

When download fails, the system provides actionable guidance at [src/pyannote/audio/utils/hf_hub.py:92-104]():
```
Could not download {asset} from {model_id}.
It might be because the repository is private or gated:

* visit https://hf.co/{model_id} to accept user conditions
* visit https://hf.co/settings/tokens to create an authentication token
* load the {asset} with the `token` argument:
    >>> {asset}.from_pretrained('{model_id}', token='hf_....')
```

**Sources:** [src/pyannote/audio/utils/hf_hub.py:44-104](), [src/pyannote/audio/core/model.py:547-593](), [src/pyannote/audio/core/pipeline.py:174-216]()

## Asset File Management

### Asset File Types

The `AssetFileName` enum defines standard filenames for each component type:

```python
class AssetFileName(Enum):
    Calibration = "calibration.safetensors"
    Model = "pytorch_model.bin"
    Pipeline = "config.yaml"
```

**Sources:** [src/pyannote/audio/utils/hf_hub.py:35-41]()

### Pipeline Subfolder Expansion

Pipeline configurations support a special `$model/{subfolder}` syntax that allows pipelines to reference models stored in subfolders of the pipeline repository:

```mermaid
graph LR
    Config["Pipeline Config YAML"]
    
    subgraph "Before Expansion"
        Before["segmentation: $model/segmentation<br/>embedding: $model/embedding@v1.0"]
    end
    
    subgraph "After Expansion"
        After["segmentation:<br/>  checkpoint: pyannote/pipeline<br/>  subfolder: segmentation<br/>  revision: main<br/>  token: hf_...<br/>embedding:<br/>  checkpoint: pyannote/pipeline<br/>  subfolder: embedding<br/>  revision: v1.0<br/>  token: hf_..."]
    end
    
    Config --> Before
    Before -->|"expand_subfolders()"| After
```

The `expand_subfolders()` function at [src/pyannote/audio/core/pipeline.py:49-131]() recursively processes the configuration:

1. Finds all strings starting with `"$model/"`
2. Extracts subfolder path (and optional revision after `@`)
3. Replaces with a dictionary containing:
   - `checkpoint`: The pipeline's model_id
   - `subfolder`: The extracted subfolder path
   - `revision`: Either from `@` syntax or parent pipeline's revision
   - `token`: Inherited from parent
   - `cache_dir`: Inherited from parent

This enables **offline pipeline storage** where all models are stored alongside the pipeline configuration in the same repository.

**Sources:** [src/pyannote/audio/core/pipeline.py:49-131](), [src/pyannote/audio/core/pipeline.py:218-225]()

## Getter Functions

The `pyannote.audio.pipelines.utils.getter` module provides high-level helper functions that standardize component loading across the codebase:

### get_model()

```python
def get_model(
    model: PipelineModel,
    token: str | None = None,
    cache_dir: Path | str | None = None,
) -> Model
```

**Behavior:**
- If `model` is already a `Model` instance, returns it as-is
- If `model` is a `str`, calls `Model.from_pretrained(model, token=token, cache_dir=cache_dir, strict=False)`
- If `model` is a `dict`, calls `Model.from_pretrained(**model)` after setting default token and cache_dir
- Sets loaded model to `.eval()` mode
- Raises `TypeError` for unsupported types

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:74-136]()

### get_pipeline()

```python
def get_pipeline(
    pipeline: Pipeline | str | dict,
    token: str | None = None,
    cache_dir: Path | str | None = None,
) -> Pipeline
```

**Behavior:**
- If `pipeline` is already a `Pipeline` instance, returns it as-is
- If `pipeline` is a `str`, calls `Pipeline.from_pretrained(pipeline, token=token, cache_dir=cache_dir)`
- If `pipeline` is a `dict`:
  - If dict contains `"checkpoint"` key, calls `Pipeline.from_pretrained(**pipeline)` with defaults
  - Otherwise, treats entire dict as config and calls `Pipeline.from_pretrained(pipeline, ...)`
- Raises `ValueError` if loading fails

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:37-68]()

### get_calibration()

```python
def get_calibration(
    calibration: PipelineCalibration,
    token: str | None = None,
    cache_dir: Path | str | None = None,
) -> Calibration | None
```

**Behavior:**
- Similar pattern to `get_model()` and `get_pipeline()`
- Returns `Calibration` instance or `None` if loading fails

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:145-195]()

### get_plda()

```python
def get_plda(
    plda: PipelinePLDA,
    token: str | None = None,
    cache_dir: Path | str | None = None,
) -> PLDA | None
```

**Behavior:**
- Similar pattern to other getters
- Returns `PLDA` instance or `None` if loading fails

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:201-247]()

### Type Aliases

The module defines type aliases for flexibility:

```python
PipelineModel = Model | str | Mapping
PipelineCalibration = Calibration | str | Dict
PipelinePLDA = PLDA | str | Dict
PipelineAugmentation = BaseWaveformTransform | Mapping
```

These types allow pipeline components to accept components in multiple formats, providing a convenient API for users.

**Sources:** [src/pyannote/audio/pipelines/utils/getter.py:71-72, 142-143, 198-199]()

## Component Instantiation Flow

### Model Loading Sequence

```mermaid
sequenceDiagram
    participant User
    participant Model as Model.from_pretrained()
    participant Lightning as lightning.LightningModule
    participant Checkpoint as Checkpoint File
    participant Deps as check_dependencies()
    
    User->>Model: from_pretrained(checkpoint)
    
    Model->>Model: Resolve source type
    
    alt Remote source
        Model->>Checkpoint: download_from_hf_hub()
    else Local source
        Model->>Checkpoint: Direct file access
    end
    
    Model->>Checkpoint: pl_load(checkpoint)
    Checkpoint-->>Model: loaded_checkpoint dict
    
    Model->>Model: Extract architecture info<br/>module_name, class_name
    
    Model->>Deps: check_dependencies(versions)
    
    alt Dependencies OK
        Deps-->>Model: Continue
    else Dependencies fail
        Deps-->>Model: Raise exception
    end
    
    Model->>Lightning: Klass.load_from_checkpoint()
    
    alt Load succeeds
        Lightning-->>Model: model instance
    else RuntimeError with "loss_func"
        Lightning->>Lightning: Retry with strict=False
        Lightning-->>Model: model instance (with warning)
    end
    
    Model->>Model: Set _otel_origin attribute
    Model->>Model: track_model_init() for telemetry
    
    Model-->>User: Model instance
```

**Key Steps:**

1. **Source Resolution:** Determine if checkpoint is local, remote, or BytesIO buffer
2. **Checkpoint Loading:** Use `lightning.fabric.utilities.cloud_io._load()` to load the checkpoint dict
3. **Metadata Extraction:** Read `pyannote.audio` metadata containing:
   - Version information for dependency checking
   - Architecture module and class names
   - Model specifications
4. **Dependency Validation:** Call `check_dependencies()` with required versions
5. **Class Instantiation:** Dynamically import and instantiate the model class
6. **Loss Function Handling:** Retry with `strict=False` if loss function loading fails
7. **Telemetry:** Track origin and initialization for anonymous usage metrics

**Sources:** [src/pyannote/audio/core/model.py:498-655](), [src/pyannote/audio/core/model.py:244-256](), [src/pyannote/audio/core/model.py:258-262]()

### Pipeline Loading Sequence

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as Pipeline.from_pretrained()
    participant Config as YAML Config
    participant Expand as expand_subfolders()
    participant Deps as check_dependencies()
    participant Klass as Pipeline Class
    
    User->>Pipeline: from_pretrained(checkpoint)
    
    Pipeline->>Pipeline: Resolve source type
    
    alt Remote source
        Pipeline->>Config: download_from_hf_hub(AssetFileName.Pipeline)
    else Local directory
        Pipeline->>Config: Load from checkpoint/config.yaml
    else Local file
        Pipeline->>Config: Load file directly
    else Dict
        Pipeline->>Config: Use dict as config
    end
    
    Pipeline->>Config: yaml.load(config.yaml)
    Config-->>Pipeline: config dict
    
    Pipeline->>Expand: expand_subfolders(config, model_id, ...)
    
    loop For each $model/ reference
        Expand->>Expand: Replace with expanded dict
    end
    
    Expand-->>Pipeline: Expanded config
    
    alt Config has "version" key
        Pipeline->>Pipeline: Migrate to "dependencies"
    end
    
    Pipeline->>Deps: check_dependencies(config["dependencies"])
    
    alt Dependencies OK
        Deps-->>Pipeline: Continue
    else Dependencies fail
        Deps-->>Pipeline: Raise exception
    end
    
    Pipeline->>Klass: get_class_by_name(pipeline_name)
    Pipeline->>Klass: Klass(**params)
    Klass-->>Pipeline: pipeline instance
    
    Pipeline->>Pipeline: Apply freeze parameters
    Pipeline->>Pipeline: Instantiate with params
    Pipeline->>Pipeline: Load preprocessors
    Pipeline->>Pipeline: Set device if specified
    
    Pipeline->>Pipeline: Set _otel_origin, _otel_name
    Pipeline->>Pipeline: track_pipeline_init()
    
    Pipeline-->>User: Pipeline instance
```

**Key Steps:**

1. **Config Loading:** Load YAML configuration from various sources
2. **Subfolder Expansion:** Recursively expand `$model/` references
3. **Version Migration:** Convert old `"version"` key to `"dependencies"` format
4. **Dependency Validation:** Ensure required package versions are available
5. **Class Resolution:** Dynamically load pipeline class by name
6. **Initialization:** Instantiate with parameters from config
7. **Configuration:** Apply freeze settings, instantiate parameters, load preprocessors
8. **Device Setup:** Move to specified device if `"device"` in config
9. **Telemetry:** Track origin and initialization

**Sources:** [src/pyannote/audio/core/pipeline.py:136-301](), [src/pyannote/audio/core/pipeline.py:228-235]()

## Version Compatibility and Dependencies

### Dependency Checking System

The `check_dependencies()` function validates that required package versions are installed:

```mermaid
flowchart TD
    Start["check_dependencies(dependencies, what)"]
    
    CheckEnv{"PYANNOTE_SKIP_<br/>DEPENDENCY_CHECK<br/>env var?"}
    
    LoopStart["For each dependency"]
    
    TryImport{"Package<br/>installed?"}
    
    ParseVersion{"Version<br/>parseable?"}
    
    CheckMajor{"Major version<br/>matches?"}
    
    CheckSpecial{"dependency is<br/>pyannote.audio<br/>AND version < 4?"}
    
    Success["Continue"]
    WarnMissing["Warn: Missing dependency"]
    WarnVersion["Warn: Invalid version format"]
    WarnMajor["Warn: Version mismatch"]
    RaiseMissing["Raise MissingDependency"]
    RaiseWrong["Raise WrongDependencyVersion"]
    SkipCheck["Skip check, continue"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| Start
    CheckEnv -->|No| LoopStart
    
    LoopStart --> TryImport
    
    TryImport -->|Not found| CheckEnv
    CheckEnv -->|Skip=True| WarnMissing
    CheckEnv -->|Skip=False| RaiseMissing
    WarnMissing --> LoopStart
    RaiseMissing --> End[Abort]
    
    TryImport -->|Found| ParseVersion
    
    ParseVersion -->|Invalid| CheckEnv
    CheckEnv -->|Skip=False| WarnVersion
    WarnVersion --> Success
    
    ParseVersion -->|Valid| CheckMajor
    
    CheckMajor -->|Match| Success
    CheckMajor -->|Mismatch| CheckSpecial
    
    CheckSpecial -->|Yes| SkipCheck
    CheckSpecial -->|No| CheckEnv
    CheckEnv -->|Skip=True| WarnMajor
    CheckEnv -->|Skip=False| RaiseWrong
    
    SkipCheck --> Success
    WarnMajor --> LoopStart
    RaiseWrong --> End
    Success --> LoopStart
```

**Environment Variable:**

Users can bypass dependency checks by setting:
```bash
export PYANNOTE_SKIP_DEPENDENCY_CHECK=1
```

This converts errors into warnings, allowing users to proceed at their own risk.

**Version Comparison:**

The system uses `packaging.version.Version` to parse and compare versions. It enforces **major version compatibility** only:
- `pyannote.audio 4.0.1` is compatible with `pyannote.audio 4.0.3`
- `pyannote.audio 4.0.1` is **not** compatible with `pyannote.audio 5.0.0`

**Special Case:**

For backward compatibility, models trained with `pyannote.audio` version < 4.0 are allowed to load without strict version matching at [src/pyannote/audio/utils/dependencies.py:115-117]().

**Sources:** [src/pyannote/audio/utils/dependencies.py:59-128]()

### Dependency Storage in Checkpoints

**Model Checkpoints:**

Models store dependency information in their `on_save_checkpoint()` hook:

```python
checkpoint["pyannote.audio"] = {
    "versions": {
        "pyannote.audio": __version__,
    },
    "architecture": {
        "module": self.__class__.__module__,
        "class": self.__class__.__name__,
    },
    "specifications": self.specifications,
}
```

**Pipeline Configurations:**

Pipelines store dependencies in their YAML config:

```yaml
dependencies:
  pyannote.audio: "4.0.3"
  pyannote.core: "5.0.0"
  torch: "2.0.0"

pipeline:
  name: pyannote.audio.pipelines.SpeakerDiarization
  params:
    ...
```

Before version 4.0, pipelines used a `"version"` key instead, which is automatically migrated at [src/pyannote/audio/core/pipeline.py:228-231]().

**Sources:** [src/pyannote/audio/core/model.py:244-256](), [src/pyannote/audio/core/pipeline.py:228-235]()

## Component Attributes and Tracking

### Model Attributes

After loading, models are assigned tracking attributes for telemetry:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_otel_origin` | `str` | Source identifier: official model ID, `"huggingface"`, or `"local"` |

### Pipeline Attributes  

Pipelines track both their origin and class name:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_otel_origin` | `str` | Source identifier: official pipeline ID, `"huggingface"`, or `"local"` |
| `_otel_name` | `str` | Full Python class name (e.g., `"pyannote.audio.pipelines.SpeakerDiarization"`) |

### Origin Classification

The origin is determined as follows:

```python
if model_id.lower().startswith(("pyannote/", "pyannoteai/")):
    otel_origin = model_id  # Official model/pipeline
else:
    otel_origin = "huggingface"  # Third-party from HF Hub

# For local paths:
otel_origin = "local"
```

This allows telemetry to track usage of official models/pipelines without revealing specific third-party or local models used.

**Sources:** [src/pyannote/audio/core/model.py:588-592, 652-653](), [src/pyannote/audio/core/pipeline.py:208-212, 248-250]()

## Revision Management

All `from_pretrained()` methods support a `revision` parameter for specifying Git branches, tags, or commit hashes when loading from Hugging Face Hub:

```python
# Load specific revision
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    revision="v4.0.0",
    token="hf_..."
)
```

**Revision Validation:**

- Revisions **cannot** be used with local checkpoints (raises `ValueError`)
- The deprecated `@` syntax (e.g., `"model@v1.0"`) is rejected with an error message directing users to use the `revision` parameter

**Subfolder Revisions:**

In pipeline configs, subfolders can specify their own revisions:
```yaml
segmentation: $model/segmentation@v1.0
embedding: $model/embedding@v2.0
```

If no revision is specified in the subfolder syntax, the parent pipeline's revision is inherited.

**Sources:** [src/pyannote/audio/core/pipeline.py:166-168, 176-177, 183-184, 193-196](), [src/pyannote/audio/core/model.py:548-549, 558-559, 572-575](), [src/pyannote/audio/core/pipeline.py:81-86, 109-114]()

## Cache Management

### Hugging Face Hub Cache

All components loaded from Hugging Face Hub are cached locally using `huggingface_hub`'s caching mechanism:

- Default cache location: `~/.cache/huggingface/hub/`
- Custom location via `cache_dir` parameter or `HF_HOME` environment variable
- Cache is managed by `huggingface_hub.hf_hub_download()`

The cache directory structure follows Hugging Face conventions:
```
~/.cache/huggingface/hub/
├── models--pyannote--speaker-diarization-community-1/
│   ├── snapshots/
│   │   └── main/
│   │       ├── config.yaml
│   │       ├── segmentation/
│   │       │   └── pytorch_model.bin
│   │       └── embedding/
│   │           └── pytorch_model.bin
```

**Sources:** [src/pyannote/audio/utils/hf_hub.py:80-90](), [README.md:95-101]()

### BytesIO Buffer Support

Models support loading from in-memory `io.BytesIO` buffers, useful for streaming scenarios or when checkpoints are stored in non-filesystem storage:

```python
import io

# Load checkpoint into buffer
with open("model.ckpt", "rb") as f:
    buffer = io.BytesIO(f.read())

# Load from buffer
model = Model.from_pretrained(buffer)
```

The system automatically seeks to the beginning of the buffer before each load attempt, allowing retries on failure.

**Sources:** [src/pyannote/audio/core/model.py:547, 617-619, 630-632]()

---

