<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-2.1 · extra page Online Serving (serve.sh and client.py) · fetched 2026-11-18 -->

# Online Serving (serve.sh and client.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/client.py](prompt_rewrite/client.py)
- [prompt_rewrite/serve.sh](prompt_rewrite/serve.sh)

</details>



## Purpose and Scope
This section covers the online serving subsystem for Qwen-Image-2.1 prompt enhancement checkpoints. It details how to deploy the model using an OpenAI-compatible vLLM server via `prompt_rewrite/serve.sh` and how to interact with it using the client script `prompt_rewrite/client.py` for both single prompts and batch JSONL workloads.

---

## 1. Server Deployment and Configuration (`serve.sh`)

The `prompt_rewrite/serve.sh` script launches a production-grade vLLM OpenAI-compatible API server tailored for the prompt-enhancer checkpoints (`CKPT`). It abstracts complex vLLM arguments into shell environment variables.

### Environment Parameters and Defaults
The server behavior is controlled by several optional environment variables [prompt_rewrite/serve.sh:10-21]():
- `CKPT`: Path to the prompt-enhancer checkpoint directory (required, no default) [prompt_rewrite/serve.sh:11]().
- `NAME`: Served model identifier registered with vLLM, defaulting to the basename of `CKPT` [prompt_rewrite/serve.sh:12]().
- `PORT`: Network port for the HTTP server, default `8100` [prompt_rewrite/serve.sh:13]().
- `GPUS`: Target `CUDA_VISIBLE_DEVICES`, default spans `0..TP-1` [prompt_rewrite/serve.sh:14]().
- `TP`: Tensor-parallel size, automatically inferred or set in `{1, 2, 4, 8}` [prompt_rewrite/serve.sh:15]().
- `MAX_LEN`: Maximum sequence length, default `24576` [prompt_rewrite/serve.sh:16]().
- `MEM_UTIL`: GPU memory fraction allocation, default `0.90` [prompt_rewrite/serve.sh:17]().
- `MAX_IMGS`: Maximum number of images per request (relevant for image-to-image/edit tasks), default `10` [prompt_rewrite/serve.sh:18]().
- `QUANT`: Quantization format (e.g., `fp8`), default `""` (`bf16`) [prompt_rewrite/serve.sh:19]().
- `EAGER`: Controls CUDA-graph capture (`1` enables `--enforce-eager`), default `0` [prompt_rewrite/serve.sh:20]().

### Initialization Flow and vLLM Invocation
Before invoking the server, the script performs hardware discovery and sanitizes environment variables [prompt_rewrite/serve.sh:43-58](). Specifically, it unsets stale distributed socket interface variables (`GLOO_SOCKET_IFNAME`, `TP_SOCKET_IFNAME`, `NVSHMEM_BOOTSTRAP_UID_SOCK_IFNAME`) if the target interface does not exist in `/sys/class/net/` to prevent Gloo backend initialization faults [prompt_rewrite/serve.sh:53-58]().

The core execution invokes `vllm.entrypoints.openai.api_server` with `--reasoning-parser qwen3` [prompt_rewrite/serve.sh:67-73]():

```bash
exec env CUDA_VISIBLE_DEVICES="$GPUS" "$PY" -m vllm.entrypoints.openai.api_server \
    --model "$CKPT" --served-model-name "$NAME" --port "$PORT" \
    --dtype bfloat16 "${EXTRA[@]}" \
    --tensor-parallel-size "$TP" --max-model-len "$MAX_LEN" \
    --gpu-memory-utilization "$MEM_UTIL" \
    --limit-mm-per-prompt "{\"image\": $MAX_IMGS}" \
    --reasoning-parser qwen3
```

The `--reasoning-parser qwen3` flag instructs the server to parse `` tag [prompt_rewrite/client.py:69-72, 102]().
Sources: [prompt_rewrite/client.py:62-103]()

---

## 3. Serving Architecture Diagram

The following diagram maps the logical components of the online serving subsystem to their physical script and function counterparts.

```mermaid
graph TD
    subgraph "Server_Side [serve.sh]"
        ENV["Environment_Vars<br>CKPT, PORT, TP, QUANT"] --> VLLM_INIT["vllm.entrypoints.openai.api_server"]
        VLLM_INIT --> PARSER["--reasoning-parser qwen3"]
        PARSER --> API["OpenAI_Compatible_Endpoint<br>localhost:PORT/v1"]
    end

    subgraph "Client_Side [client.py]"
        CLI["CLI_Arguments<br>--task, --model, --input"] --> PROFILE["core.get_profile()"]
        PROFILE --> PREP["image_to_data_uri() & _flatten()"]
        PREP --> REQ["openai.OpenAI() Client"]
        REQ --> STREAM["rewrite_one()<br>chat.completions.create(stream=True)"]
    end

    API -->|"HTTP / SSE"| STREAM

    Sources: [prompt_rewrite/serve.sh:1-73](), [prompt_rewrite/client.py:1-160]()
```

Sources: [prompt_rewrite/serve.sh:1-73](), [prompt_rewrite/client.py:1-160]()

---

