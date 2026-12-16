<!-- source: DeepWiki mcp.deepwiki.com · repo SparkAudio/Spark-TTS · extra page Triton Server Configuration · fetched 2026-11-19 -->

# Triton Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/model_repo/spark_tts/config.pbtxt](runtime/triton_trtllm/model_repo/spark_tts/config.pbtxt)
- [runtime/triton_trtllm/model_repo/tensorrt_llm/1/.gitkeep](runtime/triton_trtllm/model_repo/tensorrt_llm/1/.gitkeep)
- [runtime/triton_trtllm/model_repo/tensorrt_llm/config.pbtxt](runtime/triton_trtllm/model_repo/tensorrt_llm/config.pbtxt)
- [runtime/triton_trtllm/run.sh](runtime/triton_trtllm/run.sh)

</details>



This document provides detailed instructions for configuring and running NVIDIA Triton Inference Server with Spark-TTS models. It covers the model repository structure, configuration parameters, and deployment options. For Docker setup instructions, see [Docker Setup](#6.2.1), and for client interaction details, see [Client Interfaces](#6.2.3).

## Model Repository Structure

Triton Inference Server requires a specific model repository structure to properly serve the Spark-TTS models. The repository contains four main components that work together to provide the complete text-to-speech functionality.

```mermaid
graph TD
    subgraph "Triton Model Repository"
        root["model_repo/"]
        spark["spark_tts/"]
        tokenizer["audio_tokenizer/"]
        trt["tensorrt_llm/"]
        voc["vocoder/"]

        root --> spark
        root --> tokenizer
        root --> trt
        root --> voc

        spark_config["config.pbtxt<br>Main orchestration model"]
        tokenizer_config["config.pbtxt<br>BiCodecTokenizer configuration"]
        trt_config["config.pbtxt<br>TensorRT-LLM engine configuration"]
        voc_config["config.pbtxt<br>BiCodec vocoder configuration"]

        spark --> spark_config
        tokenizer --> tokenizer_config
        trt --> trt_config
        voc --> voc_config

        trt_engine["1/<br>TensorRT engine files"]
        trt --> trt_engine
    end
```

Sources: [runtime/triton_trtllm/run.sh:35-47]()

Each component serves a specific function:

- **spark_tts**: The main model that orchestrates the TTS pipeline, handling input processing and coordinating between other models.
- **audio_tokenizer**: Processes audio inputs for voice cloning, converting them to semantic and global tokens.
- **tensorrt_llm**: The optimized language model component that generates audio tokens from text.
- **vocoder**: Converts the generated audio tokens back into waveform audio.

## Configuration Files

Each model in the repository requires a configuration file that defines its inputs, outputs, parameters, and execution behavior.

### Main Spark-TTS Configuration

The main configuration file for the spark_tts model defines the core parameters for the TTS service.

```mermaid
graph TD
    subgraph "spark_tts/config.pbtxt"
        name["name: spark_tts"]
        backend["backend: python"]
        batching["max_batch_size: ${triton_max_batch_size}"]
        decoupling["decoupled: ${decoupled_mode}"]
        
        subgraph "Key Parameters"
            llm_tokenizer["llm_tokenizer_dir"]
            audio_chunk["audio_chunk_duration"]
            audio_scale["audio_chunk_size_scale_factor"]
            max_audio["max_audio_chunk_duration"]
            overlap["audio_chunk_overlap_duration"]
        end
        
        subgraph "I/O Definition"
            inputs["Inputs:<br>reference_wav<br>reference_wav_len<br>reference_text<br>target_text"]
            outputs["Outputs:<br>waveform"]
        end
    end
```

Sources: [runtime/triton_trtllm/model_repo/spark_tts/config.pbtxt:1-86]()

Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| llm_tokenizer_dir | Path to the LLM tokenizer directory |
| audio_chunk_duration | Duration of each audio chunk in seconds (for streaming) |
| max_audio_chunk_duration | Maximum duration of generated audio |
| audio_chunk_size_scale_factor | Scaling factor to estimate token-to-audio length |
| audio_chunk_overlap_duration | Overlap duration between consecutive chunks |
| decoupled_mode | Enable/disable streaming mode |

### TensorRT-LLM Configuration

The TensorRT-LLM model configuration is more complex and contains numerous settings for optimizing the language model inference.

```mermaid
graph TD
    subgraph "tensorrt_llm/config.pbtxt"
        name["name: tensorrt_llm"]
        backend["backend: tensorrtllm"]
        batching["max_batch_size: ${triton_max_batch_size}"]
        
        subgraph "Performance Parameters"
            engine_dir["engine_dir: Path to TensorRT engines"]
            kv_cache["max_tokens_in_paged_kv_cache: 2560"]
            mem_fraction["kv_cache_free_gpu_mem_fraction: 0.5"]
        end
        
        subgraph "I/O Definition"
            inputs["Inputs:<br>input_ids<br>input_lengths<br>request_output_len<br>..."]
            outputs["Outputs:<br>output_ids<br>sequence_length<br>..."]
        end
    end
```

Sources: [runtime/triton_trtllm/model_repo/tensorrt_llm/config.pbtxt:1-858]()

## Setting Up the Triton Server

The setup process involves several stages, from downloading models to configuring and starting the server. The `run.sh` script automates this process with several stages.

```mermaid
flowchart TD
    start["Start"]
    stage0["Stage 0:<br>Download Model"]
    stage1["Stage 1:<br>Convert checkpoint & Build TensorRT engines"]
    stage2["Stage 2:<br>Create model repository"]
    stage3["Stage 3:<br>Start Triton server"]
    stage4["Stage 4:<br>Run benchmark"]
    stage5["Stage 5:<br>Run single inference"]

    start --> stage0
    stage0 --> stage1
    stage1 --> stage2
    stage2 --> stage3
    stage3 --> stage4
    stage4 --> stage5
```

Sources: [runtime/triton_trtllm/run.sh:15-109]()

### Stage 0: Downloading the Model

The script first downloads the Spark-TTS-0.5B model from HuggingFace.

```bash
huggingface-cli download SparkAudio/Spark-TTS-0.5B --local-dir $huggingface_model_local_dir
```

Sources: [runtime/triton_trtllm/run.sh:15-18]()

### Stage 1: Converting and Building TensorRT Engines

Next, the HuggingFace checkpoint is converted to TensorRT-LLM format, and TensorRT engines are built.

```bash
python scripts/convert_checkpoint.py --model_dir $huggingface_model_local_dir/LLM \
                                    --output_dir $trt_weights_dir \
                                    --dtype $trt_dtype

trtllm-build --checkpoint_dir $trt_weights_dir \
            --output_dir $trt_engines_dir \
            --max_batch_size 16 \
            --max_num_tokens 32768 \
            --gemm_plugin $trt_dtype
```

Sources: [runtime/triton_trtllm/run.sh:21-33]()

### Stage 2: Creating the Model Repository

This stage creates the model repository structure and fills in template configuration files with the appropriate values.

```bash
# Create model repository structure
rm -rf $model_repo
mkdir -p $model_repo
cp -r ./model_repo/${spark_tts_dir} $model_repo
cp -r ./model_repo/audio_tokenizer $model_repo
cp -r ./model_repo/tensorrt_llm $model_repo
cp -r ./model_repo/vocoder $model_repo

# Fill configuration templates
python3 scripts/fill_template.py -i ${model_repo}/vocoder/config.pbtxt model_dir:${MODEL_DIR},...
python3 scripts/fill_template.py -i ${model_repo}/audio_tokenizer/config.pbtxt model_dir:${MODEL_DIR},...
python3 scripts/fill_template.py -i ${model_repo}/${spark_tts_dir}/config.pbtxt bls_instance_num:${BLS_INSTANCE_NUM},...
python3 scripts/fill_template.py -i ${model_repo}/tensorrt_llm/config.pbtxt triton_backend:tensorrtllm,...
```

Sources: [runtime/triton_trtllm/run.sh:35-67]()

### Stage 3: Starting the Triton Server

The Triton Inference Server is started with the configured model repository.

```bash
tritonserver --model-repository ${model_repo}
```

Sources: [runtime/triton_trtllm/run.sh:69-72]()

## Deployment Modes

Spark-TTS on Triton supports two main deployment modes: streaming and offline.

```mermaid
graph TD
    subgraph "Deployment Modes"
        streaming["Streaming Mode"]
        offline["Offline Mode"]
    end
    
    subgraph "Streaming Mode Details"
        stream_decoupled["decoupled_mode: True"]
        stream_chunk["Processes audio in chunks"]
        stream_client["Uses gRPC client"]
        stream_progressive["Progressive audio delivery"]
    end
    
    subgraph "Offline Mode Details"
        offline_decoupled["decoupled_mode: False"]
        offline_full["Processes full audio at once"]
        offline_client["Uses HTTP client"]
        offline_complete["Complete audio delivery"]
    end
    
    streaming --> stream_decoupled
    streaming --> stream_chunk
    streaming --> stream_client
    streaming --> stream_progressive
    
    offline --> offline_decoupled
    offline --> offline_full
    offline --> offline_client
    offline --> offline_complete
```

Sources: [runtime/triton_trtllm/run.sh:58-65](), [runtime/triton_trtllm/README.md:50-61]()

### Streaming Mode

Streaming mode enables real-time progressive audio generation, suitable for applications requiring low latency. Key characteristics:

- Uses decoupled mode (`decoupled_mode: True`)
- Processes audio in chunks defined by `audio_chunk_duration`
- Utilizes gRPC for client-server communication
- Provides incremental audio delivery as it's generated
- Configured with overlapping chunks for smooth transitions

### Offline Mode

Offline mode generates the entire audio at once, suitable for batch processing. Key characteristics:

- Uses standard mode (`decoupled_mode: False`)
- Processes the entire input and generates the complete audio
- Utilizes HTTP for client-server communication
- Delivers the audio only after complete generation
- Typically has higher throughput for batch processing

## Running Tests and Benchmarks

After configuring and starting the server, you can run tests and benchmarks to verify functionality and measure performance.

### Single Utterance Test

You can test the server with a single utterance using either streaming or offline mode:

```bash
# Streaming mode test (gRPC)
python client_grpc.py \
    --server-addr localhost \
    --reference-audio ../../example/prompt_audio.wav \
    --reference-text "吃燕窝就选燕之屋，本节目由26年专注高品质燕窝的燕之屋冠名播出。豆奶牛奶换着喝，营养更均衡，本节目由豆本豆豆奶特约播出。" \
    --target-text "身临其境，换新体验。塑造开源语音合成新范式，让智能语音更自然。" \
    --model-name spark_tts \
    --chunk-overlap-duration 0.1 \
    --mode streaming

# Offline mode test (HTTP)
python client_http.py \
    --reference-audio ../../example/prompt_audio.wav \
    --reference-text "吃燕窝就选燕之屋，本节目由26年专注高品质燕窝的燕之屋冠名播出。豆奶牛奶换着喝，营养更均衡，本节目由豆本豆豆奶特约播出。" \
    --target-text "身临其境，换新体验。塑造开源语音合成新范式，让智能语音更自然。" \
    --model-name spark_tts
```

Sources: [runtime/triton_trtllm/run.sh:91-109]()

### Benchmark Testing

For performance evaluation, you can run the benchmark client:

```bash
python3 client_grpc.py \
    --server-addr localhost \
    --model-name spark_tts \
    --num-tasks $num_task \
    --mode $mode \
    --log-dir ./log_concurrent_tasks_${num_task}_${mode}_new
```

Sources: [runtime/triton_trtllm/run.sh:73-89](), [runtime/triton_trtllm/README.md:62-82]()

## Performance Considerations

When deploying Spark-TTS with Triton, several parameters affect performance:

| Parameter | Impact |
|-----------|--------|
| max_batch_size | Higher values increase throughput but may increase latency |
| kv_cache_free_gpu_mem_fraction | Controls memory allocation for key-value cache |
| audio_chunk_duration | Affects streaming latency and smoothness |
| chunk_overlap_duration | Improves transitions between chunks |
| BLS_INSTANCE_NUM | Number of Backend Local Storage instances |

A benchmark on an L20 GPU showed the following performance metrics:

| Mode | Concurrency | Avg Latency | First Chunk Latency (P50) | RTF |
|------|-------------|-------------|---------------------------|-----|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

Sources: [runtime/triton_trtllm/README.md:84-94]()

## Docker Deployment

For production deployment, it's recommended to use the provided Docker configuration. You can start the server using:

```bash
docker compose up
```

Sources: [runtime/triton_trtllm/README.md:3-7]()

For custom deployments, you can create a Docker container with:

```bash
your_mount_dir=/mnt:/mnt
docker run -it --name "spark-tts-server" --gpus all --net host -v $your_mount_dir --shm-size=2g soar97/triton-spark-tts:25.02
```

Sources: [runtime/triton_trtllm/README.md:16-19]()

---

