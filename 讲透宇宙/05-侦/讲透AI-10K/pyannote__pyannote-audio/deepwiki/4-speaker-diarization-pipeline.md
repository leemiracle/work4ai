<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 4 Speaker Diarization Pipeline · fetched 2026-11-19 -->

# Speaker Diarization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/pyannote/audio/pipelines/pyannoteai/__init__.py](src/pyannote/audio/pipelines/pyannoteai/__init__.py)
- [src/pyannote/audio/pipelines/pyannoteai/local.py](src/pyannote/audio/pipelines/pyannoteai/local.py)
- [src/pyannote/audio/pipelines/pyannoteai/sdk.py](src/pyannote/audio/pipelines/pyannoteai/sdk.py)
- [src/pyannote/audio/pipelines/speaker_diarization.py](src/pyannote/audio/pipelines/speaker_diarization.py)
- [tests/io_test.py](tests/io_test.py)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the speaker diarization pipeline system in `pyannote.audio`. Speaker diarization is the task of determining "who spoke when" in an audio recording. The pipeline orchestrates multiple models and algorithms to produce a timeline of speaker turns.

For information about:
- Detailed pipeline workflow and internal processing stages, see [Pipeline Overview and Workflow](#4.1)
- Clustering algorithm implementations and configuration, see [Clustering Algorithms](#4.2)
- Segmentation and embedding model architectures, see [Segmentation and Embedding Models](#4.3)
- Integration with premium pyannoteAI services, see [pyannoteAI Integration](#4.4)

## Core Components

The speaker diarization system consists of two primary classes:

### SpeakerDiarization Pipeline

The `SpeakerDiarization` class [src/pyannote/audio/pipelines/speaker_diarization.py:127]() is the main pipeline implementation that inherits from both `SpeakerDiarizationMixin` and `Pipeline`. It orchestrates the complete diarization workflow from audio input to annotated output.

### DiarizeOutput Data Structure

The `DiarizeOutput` dataclass [src/pyannote/audio/pipelines/speaker_diarization.py:63-76]() encapsulates the pipeline output:

| Field | Type | Description |
|-------|------|-------------|
| `speaker_diarization` | `Annotation` | Regular speaker diarization with overlapping speech |
| `exclusive_speaker_diarization` | `Annotation` | Simplified diarization without overlaps (for transcription alignment) |
| `speaker_embeddings` | `np.ndarray \| None` | Speaker embeddings as `(num_speakers, dimension)` array |

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:63-125]()

## Pipeline Architecture

### Processing Flow

```mermaid
flowchart TD
    Input["AudioFile"]
    Init["SpeakerDiarization.__init__<br/>Load models and clustering"]
    
    subgraph "SpeakerDiarization.apply()"
        Stage1["get_segmentations()<br/>Inference.__call__<br/>Returns: SlidingWindowFeature"]
        Binarize["binarize()<br/>Convert to binary segmentation"]
        Count["speaker_count()<br/>Count instantaneous speakers"]
        Stage2["get_embeddings()<br/>PretrainedSpeakerEmbedding.__call__<br/>Returns: (chunks, speakers, dim)"]
        Stage3["clustering()<br/>VBxClustering/AHC/KMeans<br/>Returns: hard_clusters, centroids"]
        Stage4["reconstruct()<br/>Build discrete diarization"]
        ToAnnotation["to_annotation()<br/>Convert to Annotation"]
    end
    
    Output["DiarizeOutput"]
    
    Input --> Init
    Init --> Stage1
    Stage1 --> Binarize
    Binarize --> Count
    Count --> Stage2
    Binarize --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Count --> Stage4
    Stage1 --> Stage4
    Stage4 --> ToAnnotation
    ToAnnotation --> Output
```

**Pipeline Processing Stages**

The pipeline executes in four major stages [src/pyannote/audio/pipelines/speaker_diarization.py:530-784]():

1. **Segmentation** [src/pyannote/audio/pipelines/speaker_diarization.py:305-330](): Apply the segmentation model to detect when speakers are active
2. **Embedding Extraction** [src/pyannote/audio/pipelines/speaker_diarization.py:332-478](): Extract speaker embeddings for each detected speech segment
3. **Clustering** [src/pyannote/audio/pipelines/speaker_diarization.py:640-650](): Group embeddings by speaker identity
4. **Reconstruction** [src/pyannote/audio/pipelines/speaker_diarization.py:480-528](): Build final discrete diarization from clusters

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:305-784](), [CHANGELOG.md:27-48]()

### Component Relationships

```mermaid
graph TB
    SpeakerDiarization["SpeakerDiarization<br/>(Pipeline)"]
    Inference["_segmentation<br/>(Inference)"]
    Model["segmentation model<br/>(Model)"]
    PretrainedEmbed["_embedding<br/>(PretrainedSpeakerEmbedding)"]
    Clustering["clustering<br/>(VBxClustering/AHC/KMeans)"]
    PLDA["_plda<br/>(PLDA)"]
    Audio["_audio<br/>(Audio)"]
    
    SpeakerDiarization --> Inference
    SpeakerDiarization --> PretrainedEmbed
    SpeakerDiarization --> Clustering
    SpeakerDiarization --> PLDA
    SpeakerDiarization --> Audio
    
    Inference --> Model
    Clustering -.->|VBxClustering only| PLDA
    PretrainedEmbed --> Audio
```

**Component Initialization**

The pipeline initializes the following components [src/pyannote/audio/pipelines/speaker_diarization.py:193-278]():

- `_segmentation`: `Inference` object wrapping the segmentation model
- `_embedding`: `PretrainedSpeakerEmbedding` for extracting speaker vectors
- `clustering`: One of `VBxClustering`, `AgglomerativeClustering`, `KMeansClustering`, or `OracleClustering`
- `_plda`: PLDA transformation (only for VBx clustering)
- `_audio`: `Audio` object for loading and preprocessing audio

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:193-278]()

## Usage Patterns

### Basic Usage

```python
from pyannote.audio import Pipeline

# Load pretrained pipeline
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="HUGGINGFACE_ACCESS_TOKEN"
)

# Apply to audio file
output = pipeline("/path/to/audio.wav")

# Access diarization
for turn, speaker in output.speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s {speaker}")

# Access exclusive diarization (no overlaps)
for turn, speaker in output.exclusive_speaker_diarization:
    print(f"start={turn.start:.1f}s stop={turn.end:.1f}s {speaker}")

# Access speaker embeddings
print(output.speaker_embeddings.shape)  # (num_speakers, dimension)
```

**Sources:** [README.md:31-56](), [src/pyannote/audio/pipelines/speaker_diarization.py:167-191]()

### Speaker Constraints

The pipeline supports constraining the number of speakers:

```python
# Force exactly 4 speakers
output = pipeline("audio.wav", num_speakers=4)

# Force between 2 and 10 speakers
output = pipeline("audio.wav", min_speakers=2, max_speakers=10)
```

When using `KMeansClustering` or `OracleClustering`, `num_speakers` must be provided [src/pyannote/audio/pipelines/speaker_diarization.py:584-591]().

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:530-592](), [README.md:186-190]()

### Progress Tracking

Use hooks to track pipeline progress:

```python
from pyannote.audio.pipelines.utils.hook import ProgressHook

with ProgressHook() as hook:
    output = pipeline("audio.wav", hook=hook)
```

The hook receives callbacks for major stages: `"segmentation"`, `"speaker_counting"`, `"embeddings"`, `"discrete_diarization"` [src/pyannote/audio/pipelines/speaker_diarization.py:594-637]().

**Sources:** [README.md:44-46](), [src/pyannote/audio/pipelines/speaker_diarization.py:530-637]()

## Pipeline Initialization Parameters

### Model Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `segmentation` | `PipelineModel` | `{"checkpoint": "pyannote/speaker-diarization-community-1", "subfolder": "segmentation"}` | Segmentation model specification |
| `embedding` | `PipelineModel` | `{"checkpoint": "pyannote/speaker-diarization-community-1", "subfolder": "embedding"}` | Embedding model specification |
| `plda` | `PipelinePLDA` | `{"checkpoint": "pyannote/speaker-diarization-community-1", "subfolder": "plda"}` | PLDA transformation |
| `clustering` | `str` | `"VBxClustering"` | Clustering algorithm name |

### Processing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `segmentation_step` | `float` | `0.1` | Sliding window step as ratio of duration |
| `segmentation_batch_size` | `int` | `1` | Batch size for segmentation inference |
| `embedding_batch_size` | `int` | `1` | Batch size for embedding extraction |
| `embedding_exclude_overlap` | `bool` | `False` | Exclude overlapping speech from embeddings |

### Other Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `legacy` | `bool` | `False` | Return only `Annotation` instead of `DiarizeOutput` |
| `der_variant` | `dict` | `{"collar": 0.0, "skip_overlap": False}` | DER metric configuration |
| `token` | `str \| None` | `None` | Hugging Face token for model download |
| `cache_dir` | `Path \| str \| None` | `None` | Cache directory for downloaded models |

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:193-244]()

## Runtime Application

### apply() Method Signature

```python
def apply(
    self,
    file: AudioFile,
    num_speakers: Optional[int] = None,
    min_speakers: Optional[int] = None,
    max_speakers: Optional[int] = None,
    hook: Optional[Callable] = None,
    **kwargs,
) -> DiarizeOutput | Annotation:
```

**Parameters:**
- `file`: Audio file path, file-like object, or dict with `"waveform"` and `"sample_rate"` keys
- `num_speakers`: Force exact number of speakers
- `min_speakers`: Minimum number of speakers (only when `num_speakers` is not provided)
- `max_speakers`: Maximum number of speakers (only when `num_speakers` is not provided)
- `hook`: Callback for progress tracking

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:530-563]()

### Processing Stages Detail

#### Stage 1: Segmentation

The `get_segmentations()` method [src/pyannote/audio/pipelines/speaker_diarization.py:305-330]() applies the segmentation model to detect speaker activity:

- Uses `Inference` object with sliding window strategy
- Returns `SlidingWindowFeature` with shape `(num_chunks, num_frames, num_speakers)`
- Supports caching during training for faster optimization

#### Stage 2: Binarization and Speaker Counting

For non-powerset models, segmentation is binarized using a threshold [src/pyannote/audio/pipelines/speaker_diarization.py:599-606]().

The `speaker_count()` method [src/pyannote/audio/pipelines/speaker_diarization.py:609-614]() estimates the instantaneous number of active speakers at each frame.

#### Stage 3: Embedding Extraction

The `get_embeddings()` method [src/pyannote/audio/pipelines/speaker_diarization.py:332-478]() extracts speaker embeddings:

- Processes each `(chunk, speaker)` pair
- Optionally excludes overlapping speech regions
- Returns array with shape `(num_chunks, num_speakers, dimension)`
- Implements caching for faster hyperparameter optimization

#### Stage 4: Clustering

The clustering algorithm groups embeddings by speaker identity [src/pyannote/audio/pipelines/speaker_diarization.py:640-650]():

- Returns `hard_clusters` array mapping local speakers to global speaker IDs
- Returns `centroids` array with mean embedding per speaker
- Respects `num_speakers`, `min_speakers`, `max_speakers` constraints

#### Stage 5: Reconstruction

The `reconstruct()` method [src/pyannote/audio/pipelines/speaker_diarization.py:480-528]() builds the final discrete diarization:

- Maps local speaker IDs to global speaker IDs using cluster assignments
- Uses instantaneous speaker count to handle overlapping speech
- Returns discrete diarization as `SlidingWindowFeature`

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:305-528](), [src/pyannote/audio/pipelines/speaker_diarization.py:593-693]()

## Output Structure

### Regular Diarization

The `speaker_diarization` field contains the complete diarization with overlapping speech segments. Multiple speakers can be active simultaneously.

### Exclusive Diarization

The `exclusive_speaker_diarization` field contains a simplified version without overlaps [CHANGELOG.md:35-39](). This is generated by:

1. Limiting instantaneous speaker count to 1 [src/pyannote/audio/pipelines/speaker_diarization.py:702]()
2. Reconstructing diarization with this constraint [src/pyannote/audio/pipelines/speaker_diarization.py:703-707]()

This output is designed for easier alignment with transcription timestamps.

### Speaker Embeddings

The `speaker_embeddings` field contains one embedding vector per speaker:
- Shape: `(num_speakers, dimension)`
- Ordered according to `diarization.labels()`
- Derived from cluster centroids [src/pyannote/audio/pipelines/speaker_diarization.py:758-773]()

### Serialization

The `serialize()` method [src/pyannote/audio/pipelines/speaker_diarization.py:78-124]() converts output to JSON-compatible format:

```python
output.serialize()
# Returns:
# {
#     "diarization": [
#         {"start": 6.665, "end": 7.165, "speaker": "SPEAKER_00"},
#         ...
#     ],
#     "exclusive_diarization": [
#         {"start": 6.665, "end": 7.165, "speaker": "SPEAKER_00"},
#         ...
#     ]
# }
```

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:63-124](), [src/pyannote/audio/pipelines/speaker_diarization.py:694-784]()

## Device Management

The pipeline can be moved to GPU for faster processing:

```python
import torch

pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="HUGGINGFACE_ACCESS_TOKEN"
)

# Move to GPU
pipeline.to(torch.device("cuda"))

# Convenience method
pipeline.cuda()
```

The `to()` method moves all internal models and inference objects to the specified device.

**Sources:** [README.md:42](), [CHANGELOG.md:15]()

## Hyperparameter Optimization

The pipeline exposes hyperparameters through `ParamDict` for optimization:

### Segmentation Parameters

For non-powerset models [src/pyannote/audio/pipelines/speaker_diarization.py:252-255]():
- `segmentation.threshold`: Binarization threshold (range: 0.1 to 0.9)
- `segmentation.min_duration_off`: Minimum duration of silence between speech turns

For powerset models [src/pyannote/audio/pipelines/speaker_diarization.py:247-249]():
- `segmentation.min_duration_off`: Minimum duration of silence between speech turns

### Clustering Parameters

Clustering-specific parameters (e.g., `clustering.threshold`, `clustering.Fa`, `clustering.Fb` for VBx) are defined by the clustering implementation.

**Default values** [src/pyannote/audio/pipelines/speaker_diarization.py:289-293]():
```python
{
    "segmentation": {"min_duration_off": 0.0},
    "clustering": {"threshold": 0.6, "Fa": 0.07, "Fb": 0.8}
}
```

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:247-255](), [src/pyannote/audio/pipelines/speaker_diarization.py:289-293]()

## pyannoteAI Integration

Two wrapper classes provide access to premium pyannoteAI models:

### SDK (Cloud API)

The `SDK` class [src/pyannote/audio/pipelines/pyannoteai/sdk.py:33-133]() uploads audio to pyannoteAI cloud servers:

```python
from pyannote.audio.pipelines.pyannoteai.sdk import SDK

pipeline = SDK(token="PYANNOTEAI_API_KEY")
output = pipeline("audio.wav")
```

### Local (On-Premise)

The `Local` class [src/pyannote/audio/pipelines/pyannoteai/local.py:32-127]() runs premium models locally:

```python
from pyannote.audio.pipelines.pyannoteai.local import Local

pipeline = Local(token="PYANNOTEAI_API_KEY")
output = pipeline("audio.wav")
```

Both wrappers return `DiarizeOutput` with the same structure as the community pipeline.

**Sources:** [src/pyannote/audio/pipelines/pyannoteai/sdk.py:33-133](), [src/pyannote/audio/pipelines/pyannoteai/local.py:32-127](), [README.md:58-81]()

## Benchmarking and Metrics

The pipeline uses `GreedyDiarizationErrorRate` metric [src/pyannote/audio/pipelines/speaker_diarization.py:786-787]() for evaluation. The metric configuration is specified via `der_variant` parameter.

Community and premium pipelines achieve state-of-the-art performance across multiple benchmarks [README.md:84-110]():

| Dataset | community-1 DER | precision-2 DER |
|---------|-----------------|-----------------|
| AISHELL-4 | 11.7% | 11.4% |
| AMI (IHM) | 17.0% | 12.9% |
| DIHARD 3 | 20.2% | 14.7% |
| VoxConverse | 11.2% | 8.5% |

**Sources:** [README.md:84-110](), [src/pyannote/audio/pipelines/speaker_diarization.py:786-787]()

## Training and Optimization

During training mode (`self.training = True`), the pipeline implements caching:

1. **Segmentation caching** [src/pyannote/audio/pipelines/speaker_diarization.py:321-326](): Reuse segmentation across trials
2. **Embedding caching** [src/pyannote/audio/pipelines/speaker_diarization.py:361-376](): Reuse embeddings when segmentation threshold is frozen

This dramatically speeds up hyperparameter optimization [CHANGELOG.md:49-52]().

**Sources:** [src/pyannote/audio/pipelines/speaker_diarization.py:321-376](), [CHANGELOG.md:49-52]()

---

