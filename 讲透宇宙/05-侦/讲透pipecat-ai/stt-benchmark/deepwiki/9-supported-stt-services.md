<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 9 Supported STT Services · fetched 2026-11-25 -->

# Supported STT Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive reference for all STT (Speech-to-Text) services supported by the benchmark system. It covers service configuration, API key requirements, and provider-specific integration details.

For information about running benchmarks against these services, see [run](#3.2). For information about analyzing results across services, see [report](#3.5). For details on how the system integrates with external STT APIs, see [System Architecture](#10.2).

## Overview

The STT Benchmark system supports 20+ commercial and open-source STT providers through integration with the [pipecat-ai](https://github.com/pipecat-ai/pipecat) framework. Pipecat provides a unified abstraction layer that standardizes interactions with diverse STT APIs, enabling the benchmark to measure TTFS (Time To Final Segment) latency and transcription quality consistently across all providers.

**Key Architecture Points:**
- All STT services are accessed through pipecat-ai's `STTService` abstraction
- Each service is installed as an optional dependency in the pipecat-ai package
- Configuration is managed through environment variables in `.env`
- The system measures the same metrics (TTFS, transcription accuracy) regardless of provider implementation details

**Sources:** [README.md:145-149](), [pyproject.toml:24]()

## Service List & Configuration

### Complete Service Reference Table

The following table lists all supported STT services, their required configuration, and integration status:

| Service Name | Provider | Required Environment Variables | Notes |
|-------------|----------|-------------------------------|-------|
| `assemblyai` | AssemblyAI | `ASSEMBLYAI_API_KEY` | Real-time streaming STT |
| `aws` | Amazon Web Services | `AWS_ACCESS_KEY_ID`<br>`AWS_SECRET_ACCESS_KEY`<br>`AWS_REGION` | AWS Transcribe service |
| `azure` | Microsoft Azure | `AZURE_SPEECH_API_KEY`<br>`AZURE_SPEECH_REGION` | Azure Speech Service |
| `cartesia` | Cartesia | `CARTESIA_API_KEY` | Streaming STT service |
| `deepgram` | Deepgram | `DEEPGRAM_API_KEY` | Nova-2 model (default) |
| `deepgram_flux` | Deepgram | `DEEPGRAM_API_KEY` | Flux model variant |
| `elevenlabs` | ElevenLabs | `ELEVENLABS_API_KEY` | Streaming transcription |
| `fal` | Fal.ai | `FAL_KEY` | Open-source model hosting |
| `gladia` | Gladia | `GLADIA_API_KEY`<br>`GLADIA_REGION` | Real-time STT API |
| `google` | Google Cloud | `GOOGLE_APPLICATION_CREDENTIALS`<br>`GOOGLE_LOCATION` | Google Cloud Speech-to-Text |
| `gradium` | Gradium | `GRADIUM_API_KEY`<br>`GRADIUM_BASE_URL` | Custom deployment support |
| `groq` | Groq | `GROQ_API_KEY` | Whisper on Groq infrastructure |
| `hathora` | Hathora | `HATHORA_API_KEY` | Gaming-focused STT |
| `nvidia` | NVIDIA | `NVIDIA_API_KEY` | NVIDIA Riva service |
| `openai` | OpenAI | `OPENAI_API_KEY` | Whisper API |
| `sambanova` | SambaNova | `SAMBANOVA_API_KEY` | AI acceleration platform |
| `sarvam` | Sarvam AI | `SARVAM_API_KEY` | Indic language support |
| `soniox` | Soniox | `SONIOX_API_KEY` | Low-latency streaming |
| `speechmatics` | Speechmatics | `SPEECHMATICS_API_KEY`<br>`SPEECHMATICS_RT_URL` | Real-time transcription |
| `whisper` | Local Whisper | None (local model) | Runs locally, no API key needed |

**Sources:** [README.md:147-149](), [env.example:1-61]()

### Pipecat Dependency Structure

The system installs all STT providers as optional dependencies through pipecat-ai's extras syntax:

```toml
pipecat-ai[
  assemblyai, aws, azure, cartesia, deepgram, elevenlabs, 
  fal, gladia, google, gradium, groq, hathora, nvidia, 
  openai, sambanova, sarvam, soniox, speechmatics, whisper,
  silero, soundfile
]>=0.0.101
```

This modular approach means:
- Each provider's SDK is only installed if specified
- The benchmark system can support new providers as pipecat-ai adds them
- Providers can be tested individually without requiring all dependencies

**Sources:** [pyproject.toml:24]()

## Service Configuration Flow

The following diagram shows how services are configured and instantiated during benchmark execution:

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>API keys and credentials"]
        EnvExample["env.example<br/>Template with all variables"]
    end
    
    subgraph "Configuration Loading"
        GetConfig["get_config()<br/>stt_benchmark/config.py"]
        EnvVars["Environment Variables<br/>Loaded at runtime"]
    end
    
    subgraph "Service Instantiation"
        ServiceFactory["Service Factory<br/>create_stt_service()"]
        ServiceMap["Service Name → Class Mapping<br/>assemblyai → AssemblyAISTTService<br/>deepgram → DeepgramSTTService<br/>openai → OpenAISTTService<br/>etc."]
    end
    
    subgraph "Pipecat STT Services"
        PipecatServices["pipecat.services.* modules<br/>Each service implements STTService base"]
        AssemblyAI["AssemblyAISTTService"]
        Deepgram["DeepgramSTTService"]
        OpenAI["OpenAISTTService"]
        Azure["AzureSTTService"]
        Others["... 16+ other services"]
    end
    
    subgraph "Benchmark Execution"
        BenchmarkRunner["BenchmarkRunner<br/>Executes STT with TTFS measurement"]
        PipelineTask["PipelineTask<br/>Pipecat pipeline with observers"]
    end
    
    EnvExample -.->|"Template for"| EnvFile
    EnvFile -->|"Loaded by"| GetConfig
    GetConfig -->|"Provides credentials"| EnvVars
    
    EnvVars -->|"Service-specific keys"| ServiceFactory
    ServiceFactory -->|"Uses mapping"| ServiceMap
    ServiceMap -->|"Instantiates"| PipecatServices
    
    PipecatServices --> AssemblyAI
    PipecatServices --> Deepgram
    PipecatServices --> OpenAI
    PipecatServices --> Azure
    PipecatServices --> Others
    
    AssemblyAI -->|"Configured instance"| BenchmarkRunner
    Deepgram -->|"Configured instance"| BenchmarkRunner
    OpenAI -->|"Configured instance"| BenchmarkRunner
    
    BenchmarkRunner -->|"Runs in"| PipelineTask
```

**Key Configuration Details:**

1. **Environment Loading**: The `get_config()` function loads credentials from `.env` at runtime
2. **Service Factory Pattern**: Service names (e.g., `"deepgram"`) are mapped to pipecat-ai service classes
3. **Dynamic Instantiation**: Services are created only when needed for benchmarking
4. **Credential Injection**: Each service receives only its required credentials from the environment

**Sources:** [env.example:1-67](), [pyproject.toml:24]()

## Configuration Setup

### Step 1: Copy Environment Template

```bash
cp env.example .env
```

### Step 2: Configure Required Services

Edit `.env` and add API keys for the services you want to benchmark. You don't need to configure all services—only the ones you plan to test.

**Minimum Configuration for Quick Start:**
```bash
# One STT service (e.g., Deepgram)
DEEPGRAM_API_KEY=your_deepgram_key

# Ground truth generation
GOOGLE_API_KEY=your_gemini_key

# Semantic WER evaluation
ANTHROPIC_API_KEY=your_claude_key
```

### Step 3: Verify Configuration

Test that your service is configured correctly:

```bash
# Test a single service
uv run stt-benchmark run --services deepgram --limit 5 --test

# Test multiple services
uv run stt-benchmark run --services deepgram,openai,assemblyai --limit 5 --test
```

The `--test` flag uses a separate test database (`test_results.db`) to avoid affecting production benchmarks during configuration testing.

**Sources:** [README.md:88-94]()

## Service-Specific Notes

### Google Cloud (google)

**Special Configuration:**
- Requires a service account JSON file (not just an API key)
- Set `GOOGLE_APPLICATION_CREDENTIALS` to the path of the JSON file
- Set `GOOGLE_LOCATION` to your preferred region (e.g., `us-central1`)

**Note:** This is separate from `GOOGLE_API_KEY`, which is used for Gemini ground truth generation.

### AWS (aws)

**Required Credentials:**
- AWS Access Key ID and Secret Access Key
- Region specification (e.g., `us-east-1`)

**IAM Permissions Needed:**
- `transcribe:StartStreamTranscription`
- `transcribe:SendAudioEvent`

### Deepgram Variants

The system supports two Deepgram configurations:
- `deepgram`: Uses the default Nova-2 model
- `deepgram_flux`: Uses the Flux model variant

Both use the same `DEEPGRAM_API_KEY` but represent different model endpoints.

### Whisper (Local)

The `whisper` service runs locally and requires no API key. It uses the OpenAI Whisper model loaded into memory. Performance depends on your hardware (GPU recommended for reasonable latency).

**Sources:** [env.example:29-31](), [env.example:5-7](), [env.example:16-17]()

## Running Benchmarks with Specific Services

### Single Service

```bash
uv run stt-benchmark run --services deepgram
```

### Multiple Services

```bash
uv run stt-benchmark run --services deepgram,openai,assemblyai
```

### All Configured Services

```bash
uv run stt-benchmark run --services all
```

The `--services all` option benchmarks every service for which credentials are configured in `.env`. Services without credentials are automatically skipped.

**Sources:** [README.md:155-164]()

## Service Integration Architecture

The following diagram shows how the benchmark system integrates with STT service APIs through the pipecat-ai abstraction layer:

```mermaid
graph TB
    subgraph "STT Benchmark CLI"
        RunCommand["run command<br/>--services deepgram,openai"]
        ServiceList["Requested Services<br/>List of service names"]
    end
    
    subgraph "Service Factory Layer"
        CreateService["create_stt_service(name, config)<br/>Factory function"]
        ServiceRegistry["Service Registry<br/>name → pipecat class mapping"]
    end
    
    subgraph "Pipecat STT Abstraction"
        STTServiceBase["STTService<br/>Base class with standard interface"]
        
        subgraph "Concrete Implementations"
            DeepgramService["DeepgramSTTService<br/>from pipecat.services.deepgram"]
            OpenAIService["OpenAISTTService<br/>from pipecat.services.openai"]
            AssemblyAIService["AssemblyAISTTService<br/>from pipecat.services.assemblyai"]
        end
    end
    
    subgraph "External STT APIs"
        DeepgramAPI["Deepgram API<br/>wss://api.deepgram.com"]
        OpenAIAPI["OpenAI API<br/>https://api.openai.com"]
        AssemblyAIAPI["AssemblyAI API<br/>wss://api.assemblyai.com"]
    end
    
    subgraph "Benchmark Measurement"
        PipelineTask["PipelineTask<br/>Runs STT service in pipeline"]
        Observers["Observers:<br/>• MetricsCollector (TTFS)<br/>• TranscriptionCollector (text)"]
        Database["results.db<br/>benchmark_results table"]
    end
    
    RunCommand -->|"Parse service names"| ServiceList
    ServiceList -->|"For each service"| CreateService
    CreateService -->|"Lookup class"| ServiceRegistry
    
    ServiceRegistry -->|"Instantiate"| DeepgramService
    ServiceRegistry -->|"Instantiate"| OpenAIService
    ServiceRegistry -->|"Instantiate"| AssemblyAIService
    
    DeepgramService -->|"Inherits from"| STTServiceBase
    OpenAIService -->|"Inherits from"| STTServiceBase
    AssemblyAIService -->|"Inherits from"| STTServiceBase
    
    DeepgramService -->|"WebSocket connection"| DeepgramAPI
    OpenAIService -->|"HTTPS streaming"| OpenAIAPI
    AssemblyAIService -->|"WebSocket connection"| AssemblyAIAPI
    
    STTServiceBase -->|"Used in"| PipelineTask
    PipelineTask -->|"Emits frames to"| Observers
    Observers -->|"Store metrics"| Database
```

**Key Architecture Points:**

1. **Service Name Resolution**: The CLI accepts human-readable service names (e.g., `"deepgram"`) which are mapped to pipecat-ai service classes
2. **Standard Interface**: All services implement the `STTService` base class, providing a consistent API for the benchmark system
3. **Transport Abstraction**: Services handle their own API protocol (WebSocket, HTTPS streaming, etc.) internally
4. **Observer Pattern**: The benchmark system doesn't need to know service-specific details—it just observes the standard frames emitted by pipecat

**Sources:** [README.md:155-164](), [pyproject.toml:24]()

## Provider Verification

The `export` command enables STT service providers to verify benchmark results for their specific service. This is useful for providers who want to reproduce the measurements or investigate specific performance characteristics.

### Export Package Contents

When you run the export command for a service, it creates a timestamped directory containing:

```
stt_benchmark_data/exports/<service_name>_<timestamp>/
├── README.md                    # Service-specific analysis and metrics
├── results.csv                  # Detailed per-sample results
├── summary.json                 # Aggregate statistics
└── samples/                     # Audio files that were benchmarked
    ├── sample_001.wav
    ├── sample_002.wav
    └── ...
```

### Exporting Results

```bash
# Export results for a specific service
uv run stt-benchmark export --service deepgram

# Export with custom output directory
uv run stt-benchmark export --service deepgram --output-dir ./provider_verification
```

### Export Data Schema

The `results.csv` file contains the following columns:

| Column | Description |
|--------|-------------|
| `sample_id` | Unique identifier for the audio sample |
| `file_path` | Path to the audio file in the export package |
| `duration` | Audio duration in seconds |
| `ttfb_seconds` | Time to final segment (TTFS) for this sample |
| `transcription` | STT service output text |
| `ground_truth` | Reference transcription (if available) |
| `wer` | Semantic WER for this sample (if calculated) |
| `error` | Any error message if transcription failed |

The `summary.json` file contains aggregate statistics:

```json
{
  "service_name": "deepgram",
  "total_samples": 1000,
  "successful_transcriptions": 998,
  "success_rate": 0.998,
  "ttfs_metrics": {
    "median": 0.247,
    "p95": 0.298,
    "p99": 0.326,
    "mean": 0.256
  },
  "wer_metrics": {
    "pooled_wer": 0.0162,
    "mean_wer": 0.0171,
    "perfect_transcriptions": 765
  }
}
```

### Provider Verification Workflow

```mermaid
graph LR
    subgraph "Provider Receives Export"
        ExportPkg["Export Package<br/>Audio + CSV + README"]
    end
    
    subgraph "Provider Verification"
        LoadSamples["Load audio samples<br/>from samples/ directory"]
        RunOwnBenchmark["Run own benchmarking tool<br/>using same audio files"]
        CompareResults["Compare TTFS/accuracy<br/>against provided CSV"]
    end
    
    subgraph "Analysis"
        IdentifyDifferences["Identify discrepancies<br/>• Configuration differences?<br/>• Model version changes?<br/>• Regional routing?"]
        Feedback["Provide feedback<br/>to benchmark maintainers"]
    end
    
    ExportPkg -->|"Contains"| LoadSamples
    LoadSamples --> RunOwnBenchmark
    RunOwnBenchmark --> CompareResults
    CompareResults --> IdentifyDifferences
    IdentifyDifferences --> Feedback
```

**Use Cases for Provider Verification:**

1. **Reproduce Results**: Verify that the benchmark accurately represents your service's performance
2. **Investigate Outliers**: Deep-dive into specific samples with high latency or poor accuracy
3. **Configuration Validation**: Confirm that the benchmark used appropriate API parameters for your service
4. **Model Version Tracking**: Verify which model version was used (important for services with multiple models)

**Sources:** [README.md:200-221]()

## Adding or Testing New Services

### Prerequisites

1. The service must be supported by pipecat-ai (or you must add support to pipecat-ai first)
2. You must have API credentials for the service

### Adding a New Service to the Benchmark

If pipecat-ai already supports a service that isn't yet in the benchmark:

1. **Add the service to pipecat-ai dependencies** in `pyproject.toml`:
   ```toml
   pipecat-ai[...,new_service,...]
   ```

2. **Add environment variables** to `env.example`:
   ```bash
   # New Service
   NEW_SERVICE_API_KEY=
   ```

3. **Update the service registry** (if the service name mapping isn't automatic)

4. **Test the integration**:
   ```bash
   uv run stt-benchmark run --services new_service --limit 5 --test
   ```

### Testing Service Configuration Changes

Use the test database to experiment with different service configurations:

```bash
# Test with different VAD settings
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3 --limit 10 --test

# Test with limited samples to verify connectivity
uv run stt-benchmark run --services new_service --limit 5 --test

# Review test results without affecting production data
uv run stt-benchmark report --test
```

The `--test` flag ensures all data is written to `test_results.db` instead of `results.db`, allowing safe experimentation.

**Sources:** [pyproject.toml:24](), [env.example:1-67]()

## Service Performance Comparison

For a complete comparison of service performance metrics (TTFS latency, accuracy, success rates), see the [Results Summary](#1.1) and [report command](#3.5).

To understand how to interpret service performance in the context of production voice agents, see [Interpreting TTFS Metrics](#4.2) and [WER Quality Tiers](#5.3).

**Sources:** [README.md:5-50]()

---

