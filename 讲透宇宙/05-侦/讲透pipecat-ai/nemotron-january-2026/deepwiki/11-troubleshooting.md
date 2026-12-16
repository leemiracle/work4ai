<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · page 11 Troubleshooting · fetched 2026-11-25 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/nemotron.sh](scripts/nemotron.sh)

</details>



This page provides diagnostic procedures, common issues, and solutions for the Nemotron Voice Agent system. It covers both local deployment (unified Docker container) and cloud deployment (Modal/Pipecat Cloud) scenarios.

For system architecture and component details, see [Architecture Overview](#3). For performance optimization, see [Performance and Optimization](#10). For API specifications when debugging service communication, see [API Reference](#9).

---

## Diagnostic Approach

When troubleshooting issues, follow this systematic approach to identify which component is failing:

**System Health Flow**
```mermaid
flowchart TD
    Start["Issue Detected"] --> CheckContainer["Container Running?"]
    CheckContainer -->|No| ContainerIssue["Container Issues:<br/>- Docker not running<br/>- Build failed<br/>- Startup error"]
    CheckContainer -->|Yes| CheckServices["Check Service Health"]
    
    CheckServices --> ASRHealth{"ASR Health<br/>:8080/health"}
    CheckServices --> TTSHealth{"TTS Health<br/>:8001/health"}
    CheckServices --> LLMHealth{"LLM Health<br/>:8000/health"}
    
    ASRHealth -->|FAIL| ASRDebug["ASR Issues:<br/>- Model download failed<br/>- NeMo compilation error<br/>- Port conflict"]
    TTSHealth -->|FAIL| TTSDebug["TTS Issues:<br/>- Model download failed<br/>- Audio processing error<br/>- Port conflict"]
    LLMHealth -->|FAIL| LLMDebug["LLM Issues:<br/>- Model not found<br/>- OOM error<br/>- Quantization mismatch"]
    
    ASRHealth -->|OK| BotIssue["Bot Connection Issues:<br/>- Wrong URL<br/>- WebSocket error<br/>- Transport config"]
    TTSHealth -->|OK| BotIssue
    LLMHealth -->|OK| BotIssue
    
    ContainerIssue --> Logs["Check Logs:<br/>nemotron.sh logs"]
    ASRDebug --> Logs
    TTSDebug --> Logs
    LLMDebug --> Logs
    BotIssue --> BotLogs["Bot Logs:<br/>stderr/stdout"]
```
**Sources:** [README.md:318-331](), [scripts/nemotron.sh:121-138](), [scripts/nemotron.sh:444-497]()

---

## 11.1 Common Issues and Solutions

This section details frequently encountered problems, ranging from OOM errors to DNS issues with vLLM. For a comprehensive list of fixes, see [Common Issues and Solutions](#11.1).

### Container and GPU Issues
*   **Docker Failures:** Ensure the Docker daemon is running and `nvidia-container-toolkit` is installed [scripts/nemotron.sh:129-138]().
*   **VRAM Constraints:** Running the LLM in `vllm` mode requires ~72GB VRAM [README.md:35-36](). For consumer cards like the RTX 5090, use `llamacpp-q4` [scripts/nemotron.sh:63-64]().

### Model Management
*   **Download Failures:** ASR and TTS models are auto-downloaded on the first run [scripts/nemotron.sh:56-58](). If downloads fail, verify your `HUGGINGFACE_ACCESS_TOKEN` for gated models [scripts/nemotron.sh:117]().
*   **vLLM DNS Issues:** vLLM may encounter DNS resolution issues with HuggingFace in certain Docker environments. The `nemotron.sh` script attempts to mitigate this by using `--network=host` when in `vllm` mode [scripts/nemotron.sh:308-321]().

**Sources:** [README.md:18-37](), [scripts/nemotron.sh:50-67](), [scripts/nemotron.sh:308-321]()

---

## 11.2 Service Health Checks

Checking service status is the first step in debugging. You can use the unified management script or direct HTTP calls. For detailed procedures, see [Service Health Checks](#11.2).

### Unified Status Command
The `nemotron.sh status` command provides a high-level overview of the container and individual service health [scripts/nemotron.sh:11-12]().

```bash
./scripts/nemotron.sh status
```

**Service Mapping to Code Entities**
```mermaid
graph LR
    subgraph "Host Environment"
        Shell["nemotron.sh status"]
    end

    subgraph "Docker Container (nemotron)"
        ASR["ASR Server<br/>:8080/health"]
        TTS["TTS Server<br/>:8001/health"]
        LLM["LLM Server<br/>:8000/health"]
    end

    Shell -->|curl| ASR
    Shell -->|curl| TTS
    Shell -->|curl| LLM
```

### Manual Health Endpoints
Each service exposes a `/health` endpoint [scripts/nemotron.sh:460-490]():
*   **ASR:** Port 8080
*   **TTS:** Port 8001
*   **LLM:** Port 8000

**Sources:** [scripts/nemotron.sh:8-14](), [scripts/nemotron.sh:444-497]()

---

## 11.3 Log Analysis

Logs are the primary source of truth for runtime errors. For a guide on interpreting service-specific logs, see [Log Analysis](#11.3).

### Accessing Logs
The `nemotron.sh logs` command allows you to view interleaved logs from all services or filter by a specific one [scripts/nemotron.sh:12]().

```bash
# View all logs
./scripts/nemotron.sh logs

# View only LLM logs (vLLM or llama.cpp)
./scripts/nemotron.sh logs llm
```

### Log Architecture
Logs are persisted within the container and streamed to the host [scripts/nemotron.sh:502-543]().

**Log Data Flow**
```mermaid
graph TD
    subgraph "Internal Container Paths"
        ASR_Log["/var/log/nemotron/asr.log"]
        TTS_Log["/var/log/nemotron/tts.log"]
        LLM_Log["/var/log/nemotron/llm.log"]
    end

    subgraph "User Interface"
        Cmd["nemotron.sh logs [SERVICE]"]
    end

    ASR_Log -->|tail -f| Cmd
    TTS_Log -->|tail -f| Cmd
    LLM_Log -->|tail -f| Cmd
```

**Sources:** [scripts/nemotron.sh:12](), [scripts/nemotron.sh:29-30](), [scripts/nemotron.sh:502-543]()

---

