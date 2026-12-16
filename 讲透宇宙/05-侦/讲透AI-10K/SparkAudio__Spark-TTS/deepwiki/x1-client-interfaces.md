<!-- source: DeepWiki mcp.deepwiki.com · repo SparkAudio/Spark-TTS · extra page Client Interfaces · fetched 2026-11-19 -->

# Client Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/triton_trtllm/Dockerfile.server](runtime/triton_trtllm/Dockerfile.server)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/client_grpc.py](runtime/triton_trtllm/client_grpc.py)
- [runtime/triton_trtllm/client_http.py](runtime/triton_trtllm/client_http.py)

</details>



This page explains how to interact with the Spark-TTS system deployed on Triton Inference Server. It covers the available client protocols (gRPC and HTTP), request/response formats, and provides guidance for both streaming and offline inference modes. For information about setting up the Triton server itself, see [Triton Server Configuration](#6.2.2).

## Client Protocol Options

Spark-TTS supports two client protocols for interacting with the Triton Inference Server:

1. **gRPC** - Supports both streaming and offline inference modes
2. **HTTP** - Supports offline inference mode only

```mermaid
flowchart LR
    subgraph "Client Applications"
        GClient["gRPC Client"]
        HClient["HTTP Client"]
    end

    subgraph "Triton Server"
        TIS["Triton Inference Server"]
        subgraph "Models"
            STTS["spark_tts"]
            ATKNZR["audio_tokenizer"]
            TRTLLM["tensorrt_llm"]
            VCDR["vocoder"]
        end
    end

    GClient -->|"gRPC (port 8001)"| TIS
    HClient -->|"HTTP (port 8000)"| TIS
    
    TIS --> STTS
    STTS --> ATKNZR
    STTS --> TRTLLM
    STTS --> VCDR
```

Sources: [runtime/triton_trtllm/README.md:46-61](), [runtime/triton_trtllm/client_grpc.py:17-42]()

## Protocol Comparison

| Feature | gRPC | HTTP |
|---------|------|------|
| Offline Mode | ✓ | ✓ |
| Streaming Mode | ✓ | ✗ |
| First-chunk Latency Measurement | ✓ | ✗ |
| Implementation File | `client_grpc.py` | `client_http.py` |
| Default Port | 8001 | 8000 |
| Concurrent Requests | Supported | Supported |
| Benchmark Tools | Built-in | None provided |

Sources: [runtime/triton_trtllm/client_grpc.py:245-251](), [runtime/triton_trtllm/client_http.py:26-42]()

## Request Format

Both client protocols use a similar request format with the following inputs:

```mermaid
graph TD
    subgraph "Request Inputs"
        REF_WAV["reference_wav<br>Audio waveform from reference voice"]
        REF_LEN["reference_wav_len<br>Length of reference audio"]
        REF_TXT["reference_text<br>Text of reference audio"]
        TGT_TXT["target_text<br>Text to synthesize"]
    end
    
    subgraph "Request Processing"
        INFER["Inference Request"]
    end
    
    subgraph "Response Output"
        OUT_WAV["waveform<br>Synthesized audio"]
    end
    
    REF_WAV --> INFER
    REF_LEN --> INFER
    REF_TXT --> INFER
    TGT_TXT --> INFER
    
    INFER --> OUT_WAV
```

Sources: [runtime/triton_trtllm/client_grpc.py:276-329](), [runtime/triton_trtllm/client_http.py:83-140]()

## gRPC Client Interface

The gRPC client supports both offline and streaming modes for inference.

### Offline Mode

In offline mode, the client sends a complete request and waits for the full response before processing the result.

```mermaid
sequenceDiagram
    participant Client
    participant TritonServer
    
    Client->>+TritonServer: Send Request(reference_wav, reference_text, target_text)
    Note right of TritonServer: Process entire request
    TritonServer-->>-Client: Return Complete Audio
    Client->>Client: Save/Process Audio
```

Sources: [runtime/triton_trtllm/client_grpc.py:517-562]()

### Streaming Mode

In streaming mode, the server returns audio chunks as they become available, allowing for lower first-chunk latency.

```mermaid
sequenceDiagram
    participant Client
    participant TritonServer
    
    Client->>+TritonServer: Start Stream
    Client->>TritonServer: Send Request(reference_wav, reference_text, target_text)
    Note right of TritonServer: Process begins
    TritonServer-->>Client: Audio Chunk 1
    Note left of Client: Measure first chunk latency
    Note right of TritonServer: Continue processing
    TritonServer-->>Client: Audio Chunk 2
    TritonServer-->>Client: Audio Chunk 3
    TritonServer-->>-Client: Final Chunk + End Signal
    Client->>Client: Reconstruct Audio with Cross-fade
```

Sources: [runtime/triton_trtllm/client_grpc.py:332-430](), [runtime/triton_trtllm/client_grpc.py:433-515]()

## HTTP Client Interface

The HTTP client provides a simpler interface for offline inference only.

```mermaid
sequenceDiagram
    participant Client
    participant TritonServer
    
    Client->>+TritonServer: HTTP POST to /v2/models/spark_tts/infer
    Note right of TritonServer: Process Request
    TritonServer-->>-Client: JSON Response with Audio Data
    Client->>Client: Convert Data to Audio
```

Sources: [runtime/triton_trtllm/client_http.py:141-165]()

## Client Implementation Details

### gRPC Client

The gRPC client is implemented in `client_grpc.py` and supports:

1. **Initialization** - Creates a gRPC client connection to the Triton server
2. **Input Preparation** - Formats audio and text inputs for the server
3. **Inference Request** - Sends the request in streaming or offline mode
4. **Response Processing** - Handles the response (full audio or chunks)
5. **Benchmarking** - Calculates latency and Real-Time Factor (RTF)

For streaming mode, the client:
- Establishes a bidirectional stream with the server
- Processes chunks as they arrive
- Measures first-chunk latency
- Reconstructs audio using cross-fading between chunks

Sources: [runtime/triton_trtllm/client_grpc.py:64-86](), [runtime/triton_trtllm/client_grpc.py:276-329](), [runtime/triton_trtllm/client_grpc.py:332-430]()

### HTTP Client

The HTTP client is implemented in `client_http.py` and is simpler:

1. **Request Preparation** - Formats inputs as JSON
2. **HTTP Request** - Sends a POST request to the server
3. **Response Processing** - Extracts and processes audio data from JSON

Sources: [runtime/triton_trtllm/client_http.py:83-140](), [runtime/triton_trtllm/client_http.py:141-165]()

## Client Usage Examples

### Running a Single Inference Request

For streaming (gRPC) mode:
```bash
bash run.sh 5 5 streaming
```

For offline (HTTP) mode:
```bash
bash run.sh 5 5 offline
```

These commands execute the appropriate client script with predefined example text and prompt audio.

Sources: [runtime/triton_trtllm/README.md:48-61]()

### Benchmarking with Multiple Requests

To run benchmark tests with multiple concurrent requests:

```bash
# Run benchmark in streaming mode
bash run.sh 4 4 streaming

# Run benchmark in offline mode
bash run.sh 4 4 offline
```

You can customize parameters like the number of concurrent tasks:

```bash
python3 client_grpc.py \
    --server-addr localhost \
    --model-name spark_tts \
    --num-tasks 2 \
    --mode streaming \
    --log-dir ./log_concurrent_tasks_2_streaming
```

Sources: [runtime/triton_trtllm/README.md:62-82]()

## Performance Considerations

When choosing between streaming and offline modes, consider these performance aspects:

1. **First-chunk latency** - Streaming mode provides lower first-chunk latency, allowing for faster initial audio playback
2. **Overall latency** - Offline mode may have lower total latency for short utterances
3. **Server load** - Streaming mode requires maintaining active connections, potentially impacting server capacity

Benchmark results from the repository show the following performance on a single L20 GPU:

| Mode | Concurrency | Avg Latency | First Chunk Latency (P50) | RTF |
|------|-------------|-------------|---------------------------|-----|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

Sources: [runtime/triton_trtllm/README.md:84-94]()

## Implementation Notes

### Audio Reconstruction in Streaming Mode

When using streaming mode, the client receives audio in chunks and must reconstruct them with proper cross-fading to avoid audible discontinuities:

```mermaid
graph LR
    subgraph "Audio Chunk Processing"
        C1["Chunk 1"]
        C2["Chunk 2"]
        C3["Chunk 3"]
        
        CF1["Cross-fade 1-2"]
        CF2["Cross-fade 2-3"]
        
        RA["Reconstructed Audio"]
    end
    
    C1 --> CF1
    C2 --> CF1
    
    CF1 --> RA
    
    C2 --> CF2
    C3 --> CF2
    
    CF2 --> RA
```

The `chunk_overlap_duration` parameter (default: 0.1 seconds) controls the amount of overlap between chunks for cross-fading.

Sources: [runtime/triton_trtllm/client_grpc.py:394-415](), [runtime/triton_trtllm/client_grpc.py:252-256]()

### Client Dependencies

Both client implementations require the following Python dependencies:

- `tritonclient` - For gRPC and HTTP communication with Triton
- `numpy` - For array handling
- `soundfile` - For audio file operations

The Docker image includes all necessary dependencies.

Sources: [runtime/triton_trtllm/Dockerfile.server:1-5]()

## Troubleshooting

Common issues when using the client interfaces:

1. **Connection errors** - Check if the Triton server is running and accessible at the specified address and port
2. **Empty audio response** - Ensure the reference audio is properly formatted (16kHz sample rate)
3. **High latency** - Try reducing concurrent requests or check server resource usage
4. **Choppy audio in streaming mode** - Increase the `chunk_overlap_duration` parameter

If experiencing performance issues, the client can generate detailed statistics about request processing:

```bash
# Get detailed performance statistics
python3 client_grpc.py --server-addr localhost --model-name spark_tts --log-dir ./logs
```

This will create files with detailed latency statistics and server performance metrics.

Sources: [runtime/triton_trtllm/client_grpc.py:89-142](), [runtime/triton_trtllm/client_grpc.py:790-818]()

---

