<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-2.1 · extra page Offline Batch with vLLM (run_vllm.py) · fetched 2026-11-18 -->

# Offline Batch with vLLM (run_vllm.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/run_vllm.py](prompt_rewrite/run_vllm.py)

</details>



## Purpose and Scope

The `prompt_rewrite/run_vllm.py` script serves as the high-throughput offline batch inference engine for prompt enhancement across both text-to-image (`t2i`) and image-editing (`edit`) tasks [prompt_rewrite/run_vllm.py:2-13](). By loading the checkpoint into memory once and processing input records via vLLM's optimized `LLM.chat()` interface, it avoids the per-sample overhead of online APIs, making it recommended for processing large JSONL datasets [prompt_rewrite/run_vllm.py:4-5]().

Sources: [prompt_rewrite/run_vllm.py:1-18]()

---

## Environment Sanitation & Cluster Compatibility

Before importing vLLM or initializing any runtime components, `run_vllm.py` sanitizes environment variables related to distributed socket interfaces [prompt_rewrite/run_vllm.py:28-34](). Certain compute clusters preset environment variables like `GLOO_SOCKET_IFNAME`, `TP_SOCKET_IFNAME`, or `NVSHMEM_BOOTSTRAP_UID_SOCK_IFNAME` to network interfaces (such as `bond1`) that may be absent on specific worker hosts [prompt_rewrite/run_vllm.py:28-33](). 

The script checks the `/sys/class/net/` directory for each specified interface and drops any variable whose interface cannot be found, allowing vLLM's distributed backend to fall back to an active network interface [prompt_rewrite/run_vllm.py:31-34]().

```mermaid
graph TD
  Start(["Start Script"]) --> CheckEnv["Check GLOO/TP/NVSHMEM Socket Envs"]
  CheckEnv --> ValidateSys["Verify /sys/class/net/{interface}"]
  ValidateSys --> Exists{"Interface Exists?"}
  Exists -- "No" --> DropEnv["os.environ.pop(var)"]
  Exists -- "Yes" --> KeepEnv["Keep Environment Variable"]
  DropEnv --> ImportVLLM["Import vLLM LLM & SamplingParams"]
  KeepEnv --> ImportVLLM

  sub: "Code Entity Space: prompt_rewrite/run_vllm.py"
  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Environment sanitation logic bridging host configuration checks to vLLM imports.*

Sources: [prompt_rewrite/run_vllm.py:28-36]()

---

## Data URI Image Encoding Pipeline

For image-editing tasks, input records contain references to source images on disk. To safely pass these inputs into vLLM's multimodal chat structure (`LLM.chat`), source images are processed through a pre-flight encoding pipeline [prompt_rewrite/run_vllm.py:103-109]().

The helper function `image_to_data_uri` uses `pe_core.load_image` to downscale and load the source image up to a specified pixel limit, compresses it into an in-memory PNG byte buffer using `io.BytesIO()`, and encodes it into a standard base64 data URI string [prompt_rewrite/run_vllm.py:41-46]().

```mermaid
graph TD
  LoadPath["core.resolve_image_paths"] --> LoadImg["core.load_image(path, max_pixels)"]
  LoadImg --> SaveBuf["im.save(buf, format='PNG')"]
  SaveBuf --> Base64["base64.b64encode(buf.getvalue())"]
  Base64 --> DataURI["Return 'data:image/png;base64,...'"]

  sub: "Code Entity Space: image_to_data_uri in prompt_rewrite/run_vllm.py"
  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Data URI encoding workflow mapping image paths to base64 strings.*

Sources: [prompt_rewrite/run_vllm.py:41-48](), [prompt_rewrite/run_vllm.py:103-110]()

---

## Configuration, Task Profiles, and CLI Arguments

Execution parameters are parsed via `argparse` to establish task configurations, hardware parallelism, and generation controls [prompt_rewrite/run_vllm.py:50-86](). The script supports two primary tasks via `core.PROFILES`: `t2i` (text-only expansion) and `edit` (instruction rewriting with source images) [prompt_rewrite/run_vllm.py:51-52]().

CLI arguments are merged with task-specific defaults retrieved via `core.get_profile(args.task)` [prompt_rewrite/run_vllm.py:88-96](). Unset CLI parameters (defaulting to `None`) fall back to production profile settings [prompt_rewrite/run_vllm.py:72-73](), ensuring safe hyperparameter defaults for temperature, top-p, top-k, min-p, presence penalty, and max new tokens [prompt_rewrite/run_vllm.py:90-96]().

Sources: [prompt_rewrite/run_vllm.py:50-97]()

---

## Engine Initialization and Execution

Once configuration parameters and system prompts are resolved, input records from the JSONL file are loaded, paths are verified, and messages are compiled into conversation lists [prompt_rewrite/run_vllm.py:98-109](). Early validation ensures that missing images fail immediately before heavy GPU allocations occur [prompt_rewrite/run_vllm.py:103-104]().

The vLLM engine is instantiated via the `LLM` class with parameters governing tensor parallelism (`--tp`), model length, memory utilization, and prefix caching constraints [prompt_rewrite/run_vllm.py:114-128](). Sampling configurations are packaged into `SamplingParams`, and execution proceeds via `llm.chat()` with `enable_thinking=True` passed through chat template keywords [prompt_rewrite/run_vllm.py:129-138]().

```mermaid
graph TD
  CLI["CLI Arguments (--task, --ckpt, --input)"] --> Parse["argparse.ArgumentParser"]
  Parse --> GetProfile["core.get_profile(args.task)"]
  GetProfile --> LoadSys["core.load_system_prompt()"]
  LoadSys --> LoadCases["core.load_cases(in_path)"]
  LoadCases --> EncodeImg["image_to_data_uri()"]
  EncodeImg --> InitLLM["vllm.LLM(model=args.ckpt, tp=args.tp)"]
  InitLLM --> InitSampling["vllm.SamplingParams()"]
  InitSampling --> RunChat["llm.chat(conversations, chat_template_kwargs)"]
  RunChat --> WriteOut["Output JSONL Records"]

  sub: "Code Entity Space: main() in prompt_rewrite/run_vllm.py"
  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 3: Execution lifecycle from CLI ingestion to vLLM batch generation.*

Sources: [prompt_rewrite/run_vllm.py:50-139]()

---

