<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · extra page Data Preparation Pipeline · fetched 2026-11-24 -->

# Data Preparation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_main.py](non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_main.py)
- [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py](non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py)
- [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils_test.py](non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils_test.py)
- [non_semantic_speech_benchmark/data_prep/beam_dofns.py](non_semantic_speech_benchmark/data_prep/beam_dofns.py)
- [non_semantic_speech_benchmark/data_prep/beam_dofns_test.py](non_semantic_speech_benchmark/data_prep/beam_dofns_test.py)
- [non_semantic_speech_benchmark/data_prep/count_duration_beam.py](non_semantic_speech_benchmark/data_prep/count_duration_beam.py)
- [non_semantic_speech_benchmark/data_prep/count_duration_beam_test.py](non_semantic_speech_benchmark/data_prep/count_duration_beam_test.py)
- [non_semantic_speech_benchmark/data_prep/data_prep_utils.py](non_semantic_speech_benchmark/data_prep/data_prep_utils.py)
- [non_semantic_speech_benchmark/data_prep/data_prep_utils_test.py](non_semantic_speech_benchmark/data_prep/data_prep_utils_test.py)
- [non_semantic_speech_benchmark/data_prep/testdata/test.tfrecord](non_semantic_speech_benchmark/data_prep/testdata/test.tfrecord)
- [non_semantic_speech_benchmark/data_prep_and_eval_beam_main.py](non_semantic_speech_benchmark/data_prep_and_eval_beam_main.py)
- [non_semantic_speech_benchmark/data_prep_and_eval_beam_main_test.py](non_semantic_speech_benchmark/data_prep_and_eval_beam_main_test.py)

</details>



## Purpose and Scope

The Data Preparation Pipeline is an Apache Beam-based distributed system that converts raw audio data into embedding representations using pre-trained models. It processes audio files from either TFRecord format or TFDS datasets and outputs TFRecord files containing computed embeddings alongside metadata. This pipeline supports multiple embedding models, chunking strategies, and batch processing modes.

For information about training student models on these embeddings, see [Model Distillation and Export](#3.1.2).

**Sources:** [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:16-24]()

## System Architecture

The pipeline follows a three-layer architecture where raw audio flows through Apache Beam workers to produce embeddings stored in TFRecord format:

```mermaid
graph TB
    subgraph Input["Input Layer"]
        TFR["TFRecord Files<br/>(audio samples)"]
        TFDS["TFDS Datasets<br/>(speech_commands, etc)"]
    end
    
    subgraph Beam["Apache Beam Pipeline Layer"]
        Main["audio_to_embeddings_beam_main.py<br/>Entry point"]
        Utils["audio_to_embeddings_beam_utils.py<br/>Pipeline construction"]
        DoFns["beam_dofns.py<br/>Processing functions"]
    end
    
    subgraph Models["Model Layer"]
        TFHub["TensorFlow Hub Models<br/>hub.load()"]
        TFLite["TFLite Models<br/>.tflite files"]
    end
    
    subgraph Output["Output Layer"]
        OutTFR["TFRecord Files<br/>(embeddings + metadata)"]
    end
    
    TFR --> Main
    TFDS --> Main
    Main --> Utils
    Utils --> DoFns
    DoFns --> TFHub
    DoFns --> TFLite
    TFHub --> OutTFR
    TFLite --> OutTFR
```

**Sources:** [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:41-92](), [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_main.py:39-68]()

## Pipeline Execution Modes

The pipeline supports four distinct execution modes controlled by the `data_prep_behavior` flag:

| Mode | Description | Use Case | Primary Function |
|------|-------------|----------|------------------|
| `many_models` | Multiple models process the same audio | Comparing different embedding models | `make_many_models_beam_pipeline()` |
| `many_embeddings_single_model` | Single model produces multiple embedding types | Multi-layer model outputs | `multiple_embeddings_from_single_model_pipeline()` |
| `chunked_audio` | Audio is chunked before embedding | Long audio files, streaming contexts | `precompute_chunked_audio_pipeline()` |
| `batched_single_model` | Batched processing for efficiency | Large-scale processing | `batched_chunked_single_model_pipeline()` |

**Sources:** [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:50-89]()

### Mode Selection Logic

```mermaid
graph TD
    Start["data_prep_pipeline()"] --> Check{"data_prep_behavior"}
    Check -->|"many_models"| MM["make_many_models_beam_pipeline"]
    Check -->|"many_embeddings_single_model"| ME["multiple_embeddings_from_single_model_pipeline"]
    Check -->|"chunked_audio"| CA["precompute_chunked_audio_pipeline"]
    Check -->|"batched_single_model"| BS["batched_chunked_single_model_pipeline"]
    
    MM --> Output["Write TFRecords"]
    ME --> Output
    CA --> Output
    BS --> Output
```

**Sources:** [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:50-91]()

## Data Flow

### Core Pipeline Flow

The pipeline follows a consistent pattern across all modes, utilizing common reading and writing utilities:

```mermaid
graph LR
    Read["_common_pipeline_beginning()<br/>reader_functions"] --> AddKeys["AddKeys<br/>random.getrandbits(128)"]
    AddKeys --> DoFn["Beam DoFn<br/>(ComputeEmbeddingMapFn, etc)"]
    DoFn --> Reshuffle["Reshuffle<br/>Load balancing"]
    Reshuffle --> ToTFEx["Map to tf.Example<br/>(add_embeddings_to_tfex, etc)"]
    ToTFEx --> Write["_common_pipeline_end()<br/>writer_functions"]
```

**Sources:** [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:165-188](), [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:210-224]()

### Detailed Audio-to-Embedding Transformation

The transformation within the DoFns handles everything from raw bytes to processed embeddings:

```mermaid
graph TB
    Input["tf.Example<br/>(audio bytes)"] --> Extract["_read_audio_from_tfexample()<br/>Extract audio samples"]
    Extract --> SampleRate["_read_sample_rate_from_tfexample()<br/>Get sample rate"]
    SampleRate --> Resample{"Sample rate<br/>!= 16000?"}
    Resample -->|Yes| ResampleOp["resample()<br/>librosa.resample()"]
    Resample -->|No| SkipResample["Use original"]
    ResampleOp --> Features
    SkipResample --> Features["_audio_to_features()<br/>Optional frontend"]
    Features --> Pad{"Length <<br/>min_length?"}
    Pad -->|Yes| PadOp["np.pad()<br/>symmetric mode"]
    Pad -->|No| SkipPad["Use as-is"]
    PadOp --> Inference
    SkipPad --> Inference["module_call_fn()<br/>TFHub or TFLite"]
    Inference --> AvgTime{"average_over_time?"}
    AvgTime -->|Yes| Avg["np.mean(axis=0)"]
    AvgTime -->|No| Keep["Keep 2D"]
    Avg --> OutputEmb["np.ndarray<br/>(1, emb_dim)"]
    Keep --> OutputEmb2["np.ndarray<br/>(time, emb_dim)"]
```

**Sources:** [non_semantic_speech_benchmark/data_prep/beam_dofns.py:77-208]()

## Processing Components (DoFns)

### DoFn Class Hierarchy

The pipeline implements several Apache Beam DoFn classes for distributed processing:

```mermaid
graph TB
    Base["ComputeEmbeddingMapFn<br/>Base embedding computation"]
    Base --> Multi["ComputeMultipleEmbeddingsFromSingleModel<br/>Multiple outputs from one model"]
    Multi --> Chunk["ChunkAudioAndComputeEmbeddings<br/>Process audio chunks"]
    Base --> Batched["ComputeBatchedChunkedSingleEmbeddings<br/>Batched processing"]
```

**Sources:** [non_semantic_speech_benchmark/data_prep/beam_dofns.py:34-482]()

### ComputeEmbeddingMapFn

The base DoFn processes individual audio examples. It is used in the `many_models` mode to parallelize inference across different models for the same input stream.

**Key Methods:**
- `setup()`: Initializes the embedding model using `setup_fn` (line 74).
- `_read_audio_from_tfexample()`: Extracts audio from `tf.Example` (lines 77-94).
- `_read_sample_rate_from_tfexample()`: Gets sample rate from metadata or defaults (lines 96-120).
- `resample()`: Resamples audio to target sample rate using `librosa` (lines 122-126).
- `_audio_to_features()`: Optionally converts audio to features using a `feature_fn` (lines 157-175).
- `process()`: Main processing method that orchestrates the flow (lines 177-208).

**Sources:** [non_semantic_speech_benchmark/data_prep/beam_dofns.py:34-209]()

### ComputeMultipleEmbeddingsFromSingleModel

Extends base DoFn to extract multiple embedding types from a single model (e.g., multiple internal layers).

**Key Features:**
- Accepts a list of `output_keys` to extract multiple outputs from a single model call (line 228).
- Supports audio chunking via `chunk_len` parameter (lines 240-246).
- Returns a dictionary of embeddings: `{embedding_name: np.ndarray}` (line 291).

**Sources:** [non_semantic_speech_benchmark/data_prep/beam_dofns.py:211-293]()

### ChunkAudioAndComputeEmbeddings

Processes audio by chunking it into fixed-length segments before or after embedding.

**Key Parameters:**
- `chunk_len`: Length of each audio chunk (lines 318, 409).
- `compute_embeddings_on_chunked_audio`: Whether to compute embeddings per chunk or on full audio (line 315).
- `label_key`, `speaker_id_key`: Metadata to propagate to each chunk (lines 313-314).

**Sources:** [non_semantic_speech_benchmark/data_prep/beam_dofns.py:295-383]()

### ComputeBatchedChunkedSingleEmbeddings

Optimizes throughput by processing multiple examples in batches using Beam's `BatchElements`.

**Key Operations:**
- Unzips a batch of key-value pairs (lines 433-434).
- Performs batched inference via `module_call_fn` (line 458).
- Yields individual results back to the pipeline (lines 477-482).

**Sources:** [non_semantic_speech_benchmark/data_prep/beam_dofns.py:385-482]()

## Model Integration

### TensorFlow Hub Models

TFHub models are loaded and invoked through `samples_to_embedding_tfhub`. The function is robust to different model signatures (lines 77-95).

**Signature Detection Logic:**
- Tries calling the model with 2 arguments (`input`, `sample_rate`) then 1 argument (`input`).
- Tries adding a batch dimension if the direct call fails.
- Supports dictionary outputs via `output_key` (lines 98-102).

**Sources:** [non_semantic_speech_benchmark/data_prep/data_prep_utils.py:44-110]()

### TFLite Models

TFLite models require special handling via `samples_to_embedding_tflite`.

**Key Operations:**
1. Build interpreter: `tf.lite.Interpreter` (lines 160-166).
2. Resize input tensor based on audio length: `resize_tensor_input` (line 127).
3. Set input tensors and sample rate (if supported) (lines 129-133).
4. Invoke and extract the specific output index (lines 135-138).

**Sources:** [non_semantic_speech_benchmark/data_prep/data_prep_utils.py:112-139](), [non_semantic_speech_benchmark/data_prep/data_prep_utils.py:160-166]()

### W2V2 Models

Wav2Vec2 models have a specialized inference function `samples_to_embedding_tfhub_w2v2` to handle specific signature requirements like `waveform_paddings` (lines 141-154).

**Sources:** [non_semantic_speech_benchmark/data_prep/data_prep_utils.py:141-154]()

## Configuration and Flags

The pipeline is configured through command-line flags. Key flags include:

| Flag | Purpose |
|------|---------|
| `embedding_modules` | Model locations (TFHub URIs or .tflite paths) |
| `embedding_names` | Short names for embeddings in output |
| `module_output_keys` | Keys/Indices to extract from models |
| `data_prep_behavior` | Selection of pipeline mode (e.g., `many_models`) |
| `audio_key` | Feature key for audio in input `tf.Example` |
| `chunk_len` | Duration of audio chunks |

**Sources:** [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_main.py:36-89](), [non_semantic_speech_benchmark/data_prep/audio_to_embeddings_beam_utils.py:41-89]()

## Common Processing Utilities

### Audio Preprocessing

**Normalization:**
`tfexample_audio_to_npfloat32` extracts audio and normalizes `int16` values to `[-1.0, 1.0]` by dividing by 32767 (lines 172-186).

**Resampling:**
`resample` uses `librosa.core.resample` with `res_type='kaiser_best'` to standardize input to the target sample rate (typically 16kHz) (lines 122-126).

**Sources:** [non_semantic_speech_benchmark/data_prep/data_prep_utils.py:172-186](), [non_semantic_speech_benchmark/data_prep/beam_dofns.py:122-126]()

### Output Formatting

Embeddings are saved back into `tf.Example` format. 
- `single_audio_emb_to_tfex` handles single embeddings (lines 313-328).
- `combine_multiple_embeddings_to_tfex` aggregates multiple model outputs into one record (lines 331-365).

**Sources:** [non_semantic_speech_benchmark/data_prep/data_prep_utils.py:313-365]()

## Duration Counting

A utility pipeline in `count_duration_beam.py` exists to calculate average audio length and total examples across datasets like `crema_d`, `savee`, and `voxceleb` (lines 88-118). It uses `duration_from_tfex` to calculate lengths based on sample rate and sample count (lines 50-80).

**Sources:** [non_semantic_speech_benchmark/data_prep/count_duration_beam.py:50-118]()

---

