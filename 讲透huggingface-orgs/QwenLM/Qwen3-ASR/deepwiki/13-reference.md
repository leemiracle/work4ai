<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 13 Reference · fetched 2026-11-18 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This section provides comprehensive reference materials for the Qwen3-ASR system. It includes quick-lookup tables, diagrams mapping system concepts to code entities, and technical specifications that developers can reference during development and deployment.

For a complete list of supported languages, see [Supported Languages](#13.1). For detailed configuration options, see [Configuration Reference](#13.2). For licensing and citation information, see [License and Citations](#13.3).

## Model Identifiers and Locations

The following table lists all official model identifiers and their download locations:

| Model Name | HuggingFace ID | ModelScope ID | Size | Purpose |
|------------|----------------|---------------|------|---------|
| Qwen3-ASR-1.7B | `Qwen/Qwen3-ASR-1.7B` | `Qwen/Qwen3-ASR-1.7B` | 1.7B params | Large ASR model with SOTA performance |
| Qwen3-ASR-0.6B | `Qwen/Qwen3-ASR-0.6B` | `Qwen/Qwen3-ASR-0.6B` | 0.6B params | Small ASR model optimized for throughput |
| Qwen3-ForcedAligner-0.6B | `Qwen/Qwen3-ForcedAligner-0.6B` | `Qwen/Qwen3-ForcedAligner-0.6B` | 0.6B params | Timestamp alignment model |

**Sources**: [README.md:76-79](), [README.md:86-93]()

### Model Loading Code Paths

```mermaid
graph TB
    subgraph "Model Identifier Strings"
        HF1["'Qwen/Qwen3-ASR-1.7B'"]
        HF2["'Qwen/Qwen3-ASR-0.6B'"]
        HF3["'Qwen/Qwen3-ForcedAligner-0.6B'"]
        MS1["'Qwen/Qwen3-ASR-1.7B'<br/>via ModelScope"]
        Local["'/path/to/local/model'"]
    end
    
    subgraph "Initialization Methods"
        FromPretrained["Qwen3ASRModel.from_pretrained()"]
        LLMInit["Qwen3ASRModel.LLM()"]
        AlignerInit["Qwen3ForcedAligner.from_pretrained()"]
    end
    
    subgraph "Backend Loading"
        AutoModel["AutoModelForCausalLM<br/>transformers"]
        VLLMEngine["vllm.LLM()"]
    end
    
    HF1 --> FromPretrained
    HF2 --> FromPretrained
    HF1 --> LLMInit
    HF2 --> LLMInit
    HF3 --> AlignerInit
    MS1 --> FromPretrained
    Local --> FromPretrained
    Local --> LLMInit
    
    FromPretrained --> AutoModel
    LLMInit --> VLLMEngine
    AlignerInit --> AutoModel
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:122-157](), [qwen_asr/inference/qwen3_asr.py:159-200]()

## CLI Command Reference

The package provides three command-line entry points defined in `pyproject.toml`:

### Command Mapping

```mermaid
graph LR
    subgraph "Command Line"
        CMD1["qwen-asr-demo"]
        CMD2["qwen-asr-demo-streaming"]
        CMD3["qwen-asr-serve"]
    end
    
    subgraph "Python Entry Points"
        EP1["qwen_asr.cli.demo:main"]
        EP2["qwen_asr.cli.demo_streaming:main"]
        EP3["qwen_asr.cli.serve:main"]
    end
    
    subgraph "Implementation Files"
        F1["qwen_asr/cli/demo.py"]
        F2["qwen_asr/cli/demo_streaming.py"]
        F3["qwen_asr/cli/serve.py"]
    end
    
    CMD1 --> EP1
    CMD2 --> EP2
    CMD3 --> EP3
    
    EP1 --> F1
    EP2 --> F2
    EP3 --> F3
```

**Sources**: [pyproject.toml:45-48]()

### Common CLI Arguments

| Argument | Commands | Type | Purpose |
|----------|----------|------|---------|
| `--asr-checkpoint` / `--asr-model-path` | demo, demo-streaming | str | Path or ID of ASR model |
| `--aligner-checkpoint` | demo | str | Path or ID of aligner model (optional) |
| `--backend` | demo | str | Backend type: `transformers` or `vllm` |
| `--backend-kwargs` | demo | JSON str | Backend-specific initialization parameters |
| `--aligner-kwargs` | demo | JSON str | Aligner-specific initialization parameters |
| `--cuda-visible-devices` | demo, demo-streaming | str | GPU device selection (e.g., `"0,1"`) |
| `--gpu-memory-utilization` | demo-streaming, serve | float | GPU memory fraction (0.0-1.0) |
| `--host` / `--ip` | All | str | Server bind address (default: `0.0.0.0`) |
| `--port` | All | int | Server port (default: 8000) |
| `--ssl-certfile` | demo | str | Path to SSL certificate for HTTPS |
| `--ssl-keyfile` | demo | str | Path to SSL private key for HTTPS |

**Sources**: [qwen_asr/cli/demo.py:109-190](), [qwen_asr/cli/demo_streaming.py:260-276](), [README.md:330-444]()

## API Endpoints

When running `qwen-asr-serve` or using the vLLM backend, the following OpenAI-compatible endpoints are available:

### Endpoint Mapping

```mermaid
graph TB
    subgraph "HTTP Endpoints"
        EP1["/v1/chat/completions<br/>POST"]
        EP2["/v1/audio/transcriptions<br/>POST"]
    end
    
    subgraph "vLLM Server"
        Server["vllm.entrypoints.openai.api_server"]
    end
    
    subgraph "Request Format"
        Chat["JSON with messages array<br/>audio_url type content"]
        Audio["multipart/form-data<br/>with audio file"]
    end
    
    subgraph "Response Format"
        ChatResp["JSON: choices[0].message.content<br/>Format: 'Language: xxx\\nText'"]
        AudioResp["JSON: text field<br/>Plain transcription text"]
    end
    
    EP1 --> Server
    EP2 --> Server
    
    Chat --> EP1
    Audio --> EP2
    
    EP1 --> ChatResp
    EP2 --> AudioResp
```

**Sources**: [README.md:249-283](), [README.md:502-521](), [qwen_asr/cli/serve.py:30-33]()

### Chat Completions Request Format

```json
{
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "audio_url",
          "audio_url": {
            "url": "https://example.com/audio.wav"
          }
        }
      ]
    }
  ]
}
```

### Audio Transcriptions Request Format

```
POST /v1/audio/transcriptions
Content-Type: multipart/form-data

file: <audio_file_bytes>
model: Qwen/Qwen3-ASR-1.7B
```

**Sources**: [README.md:257-276](), [README.md:512-521]()

## Data Structures

### ASRTranscription Output Format

```mermaid
graph LR
    subgraph "ASRTranscription Fields"
        Lang["language: str<br/>Detected language name"]
        Text["text: str<br/>Transcribed text"]
        Stamps["time_stamps: List[TimeStamp]<br/>Optional word/char timestamps"]
    end
    
    subgraph "TimeStamp Fields"
        TText["text: str<br/>Word or character"]
        Start["start_time: float<br/>Start time in seconds"]
        End["end_time: float<br/>End time in seconds"]
    end
    
    Stamps --> TText
    Stamps --> Start
    Stamps --> End
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:210-327]()

### Audio Input Format Options

The system accepts audio in multiple formats:

| Format | Type | Example |
|--------|------|---------|
| File path | `str` | `"/path/to/audio.wav"` |
| URL | `str` | `"https://example.com/audio.wav"` |
| Base64 data URL | `str` | `"data:audio/wav;base64,UklGRi..."` |
| NumPy array tuple | `Tuple[np.ndarray, int]` | `(audio_array, 16000)` |

All formats are normalized to 16kHz mono float32 internally.

**Sources**: [qwen_asr/inference/qwen3_asr.py:228]()

## Configuration Parameters

### Qwen3ASRModel Initialization Parameters

```mermaid
graph TB
    subgraph "Common Parameters"
        Model["model: str<br/>Model path or ID"]
        MaxTokens["max_new_tokens: int<br/>Max generation length"]
        Batch["max_inference_batch_size: int<br/>Batch size limit"]
        Aligner["forced_aligner: str | None<br/>Aligner model path"]
        AlignerKwargs["forced_aligner_kwargs: dict<br/>Aligner init params"]
    end
    
    subgraph "Transformers-Specific"
        Dtype["dtype: torch.dtype<br/>Model precision"]
        DeviceMap["device_map: str<br/>Device placement"]
        AttnImpl["attn_implementation: str<br/>'flash_attention_2' etc"]
    end
    
    subgraph "vLLM-Specific"
        GPUMem["gpu_memory_utilization: float<br/>GPU memory fraction"]
        TensorParallel["tensor_parallel_size: int<br/>Number of GPUs"]
    end
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:122-200](), [README.md:154-161](), [README.md:217-228]()

### Backend-Specific Configuration

| Parameter | Backend | Type | Default | Description |
|-----------|---------|------|---------|-------------|
| `dtype` | transformers | torch.dtype | torch.bfloat16 | Model data type |
| `device_map` | transformers | str | "cuda:0" | Device placement strategy |
| `attn_implementation` | transformers | str | None | Attention implementation |
| `max_inference_batch_size` | Both | int | 32 | Maximum batch size (-1 for unlimited) |
| `max_new_tokens` | Both | int | 256 | Maximum tokens to generate |
| `gpu_memory_utilization` | vllm | float | 0.9 | GPU memory fraction |
| `tensor_parallel_size` | vllm | int | 1 | Number of GPUs for tensor parallelism |

**Sources**: [README.md:154-189](), [README.md:217-228]()

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `CUDA_VISIBLE_DEVICES` | Select GPU devices | `CUDA_VISIBLE_DEVICES=0,1` |
| `MAX_JOBS` | Limit parallel jobs during flash-attn compilation | `MAX_JOBS=4` |
| `HF_HOME` | HuggingFace cache directory | `HF_HOME=/path/to/cache` |
| `MODELSCOPE_CACHE` | ModelScope cache directory | `MODELSCOPE_CACHE=/path/to/cache` |

**Sources**: [README.md:136-140](), [README.md:383-391]()

## Audio Processing Constants

```mermaid
graph TB
    subgraph "Audio Normalization"
        SampleRate["TARGET_SAMPLE_RATE = 16000<br/>All audio resampled to 16kHz"]
        Channels["CHANNELS = 1<br/>Mono audio"]
        Format["FORMAT = float32<br/>Normalized to [-1, 1]"]
    end
    
    subgraph "Chunking Parameters"
        MaxChunk["MAX_CHUNK_SEC<br/>Maximum chunk duration"]
        Overlap["OVERLAP_SEC<br/>Overlap between chunks"]
    end
    
    subgraph "Processing Pipeline"
        Input["Various input formats"]
        Norm["normalize_audios()"]
        Chunk["Audio chunking"]
        Inference["Model inference"]
        Merge["Chunk merging"]
    end
    
    Input --> Norm
    Norm --> Chunk
    Chunk --> Inference
    Inference --> Merge
    
    SampleRate -.-> Norm
    Channels -.-> Norm
    Format -.-> Norm
    MaxChunk -.-> Chunk
    Overlap -.-> Chunk
```

**Sources**: [qwen_asr/inference/qwen3_asr.py:228](), [qwen_asr/inference/qwen3_asr.py:249-260]()

## Package Metadata

```mermaid
graph LR
    subgraph "Package Information"
        Name["name: 'qwen-asr'"]
        Version["version: '0.0.6'"]
        Python["requires-python: '>=3.9'"]
        License["license: 'Apache-2.0'"]
        Author["authors: Alibaba Qwen Team"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI: qwen-asr"]
        Source["GitHub: QwenLM/Qwen3-ASR"]
        Docker["Docker Hub: qwenllm/qwen3-asr"]
    end
    
    Name --> PyPI
    Source --> PyPI
    Source --> Docker
```

**Sources**: [pyproject.toml:1-44]()

## Dependency Version Requirements

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| transformers | ==4.57.6 | HuggingFace transformers backend |
| accelerate | ==1.12.0 | Multi-GPU and device placement |
| nagisa | ==0.2.11 | Japanese morphological analysis |
| soynlp | ==0.0.493 | Korean NLP processing |
| qwen-omni-utils | latest | Qwen utilities |
| librosa | latest | Audio loading and processing |
| soundfile | latest | Audio I/O |
| sox | latest | Audio manipulation |
| gradio | latest | Web demo UI |
| flask | latest | Streaming demo server |
| pytz | latest | Timezone handling |

### Optional Dependencies

| Package | Version | Install Command | Purpose |
|---------|---------|-----------------|---------|
| vllm | ==0.14.0 | `pip install qwen-asr[vllm]` | High-performance vLLM backend |
| flash-attn | latest | `pip install flash-attn --no-build-isolation` | FlashAttention 2 optimization |

**Sources**: [pyproject.toml:22-39](), [README.md:111-143]()

## Fine-tuning Data Format

Fine-tuning requires JSONL format with the following structure:

```json
{
  "audio": "/path/to/audio.wav",
  "text": "transcription text",
  "language": "English"
}
```

Each line in the JSONL file represents one training sample.

**Sources**: [finetuning/]()/README reference in [README.md:573-575]()

## Docker Configuration

```mermaid
graph TB
    subgraph "Docker Image"
        Image["qwenllm/qwen3-asr:cu128"]
        Tag["CUDA 12.8 support"]
    end
    
    subgraph "Volume Mounts"
        Workspace["--mount source=$LOCAL_WORKDIR<br/>target=/data/shared/Qwen3-ASR"]
        Socket["--mount /var/run/docker.sock"]
    end
    
    subgraph "Port Mapping"
        Host["Host: $HOST_PORT"]
        Container["Container: $CONTAINER_PORT"]
    end
    
    subgraph "Resource Limits"
        GPU["--gpus all"]
        SHM["--shm-size=4gb"]
    end
    
    Image --> Workspace
    Image --> Socket
    Image --> Host
    Image --> GPU
    Image --> SHM
    Host --> Container
```

**Sources**: [README.md:578-608](), [docker/Dockerfile-qwen3-asr-cu128]()

## Language Code Constants

The system uses full language names (not ISO codes) for the `language` parameter. Examples:

| Language | Parameter Value |
|----------|----------------|
| English | `"English"` |
| Chinese | `"Chinese"` |
| Cantonese | `"Cantonese"` |
| Japanese | `"Japanese"` |
| Spanish | `"Spanish"` |

See [Supported Languages](#13.1) for the complete list of 52 supported languages.

**Sources**: [README.md:57-58](), [README.md:165-166]()

## Streaming State Management

```mermaid
graph LR
    subgraph "Streaming API Flow"
        Init["model.init_streaming_state()"]
        State["ASRStreamingState object"]
        Stream["model.streaming_transcribe()"]
        Finish["model.finish_streaming_transcribe()"]
        Result["ASRTranscription"]
    end
    
    Init --> State
    State --> Stream
    Stream --> State
    State --> Stream
    State --> Finish
    Finish --> Result
```

The `ASRStreamingState` object maintains internal buffer and model state across streaming chunks.

**Sources**: [qwen_asr/inference/qwen3_asr.py:429-614](), [README.md:285-288]()

## Model Performance Metrics

### Throughput Reference Values

| Model | Backend | Batch Size | Concurrency | Throughput |
|-------|---------|------------|-------------|------------|
| Qwen3-ASR-0.6B | vLLM | 128 | 128 | ~2000x realtime |
| Qwen3-ASR-1.7B | vLLM | 128 | 128 | ~1500x realtime |

These are approximate values; actual performance depends on hardware and configuration.

**Sources**: [README.md:59]()

## File Structure Reference

```
qwen-asr/
├── qwen_asr/              # Main package directory
│   ├── cli/               # Command-line interfaces
│   │   ├── demo.py        # Gradio demo
│   │   ├── demo_streaming.py  # Flask streaming demo
│   │   └── serve.py       # vLLM server wrapper
│   ├── inference/         # Inference implementations
│   │   ├── qwen3_asr.py   # Main ASR model class
│   │   └── qwen3_forced_aligner.py  # Forced aligner
│   └── utils/             # Utility functions
├── finetuning/            # Fine-tuning scripts
│   └── qwen3_asr_sft.py   # SFT training script
├── docker/                # Docker configurations
│   └── Dockerfile-qwen3-asr-cu128
├── examples/              # Usage examples
├── pyproject.toml         # Package configuration
└── README.md              # Documentation
```

**Sources**: [pyproject.toml:50-55](), General repository structure

---

