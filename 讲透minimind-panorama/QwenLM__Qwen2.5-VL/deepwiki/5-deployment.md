<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-VL · page 5 Deployment · fetched 2026-11-26 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



This page provides a high-level overview of deployment options for the Qwen2.5-VL and Qwen3-VL models. It covers containerized deployment, high-performance serving with vLLM, and interactive web interfaces. For implementation details, please refer to the specific child pages linked in each section.

## 1. Deployment Options Overview

The Qwen-VL ecosystem supports multiple deployment paths depending on the hardware environment and throughput requirements.

```mermaid
flowchart TB
    subgraph "Natural Language Space (User Input)"
        Input["User Request (Image/Video/Text)"]
    end

    subgraph "Code Entity Space (Deployment Layer)"
        Docker["Docker Container<br/>(Dockerfile-qwen3vl-cu128)"]
        vLLM["vLLM Serve Engine<br/>(vllm.LLM)"]
        WebDemo["Gradio Interface<br/>(web_demo_mm.py)"]
    end

    subgraph "Code Entity Space (Backend Logic)"
        HF["HuggingFace Transformers<br/>(AutoModelForImageTextToText)"]
        VLLM_BE["vLLM Backend<br/>(SamplingParams)"]
        Utils["Vision Processing<br/>(qwen_vl_utils.process_vision_info)"]
    end

    Input --> Docker
    Docker --> WebDemo
    WebDemo --> HF
    WebDemo --> VLLM_BE
    vLLM --> VLLM_BE
    HF --> Utils
    VLLM_BE --> Utils
```
Sources: [web_demo_mm.py:15-21](), [docker/Dockerfile-qwen3vl-cu128:1-14](), [README.md:697-704]()

## 2. Docker Deployment

Docker deployment provides a pre-configured environment with all necessary CUDA and Python dependencies, ensuring consistency across different host machines.

*   **Official Images**: The project provides images based on `vllm/vllm-openai` to support both Qwen2.5-VL and Qwen3-VL [docker/Dockerfile-qwen3vl-cu128:1-2]().
*   **Automated Scripts**: The `docker_web_demo.sh` script automates the process of pulling images, mounting model checkpoints, and exposing ports [docker/docker_web_demo.sh:5-8]().
*   **Checkpoint Mounting**: Models are typically mounted into the container at `/data/shared/Qwen/checkpoint` to avoid large image sizes [docker/docker_web_demo.sh:58-60]().

For detailed instructions, see [Docker Deployment](#5.1).

Sources: [docker/Dockerfile-qwen3vl-cu128:1-14](), [docker/docker_web_demo.sh:1-64]()

## 3. Web Demo

The Gradio-based web demo (`web_demo_mm.py`) serves as an interactive playground for testing model capabilities, including multi-image and video reasoning.

*   **Dual Backends**: Supports both HuggingFace (`hf`) and `vllm` backends via the `--backend` CLI argument [web_demo_mm.py:48-52]().
*   **Resource Management**: Includes automatic garbage collection and GPU cache clearing logic to maintain stability during long sessions [web_demo_mm.py:150-155]().
*   **Multimodal Support**: Handles file type detection for images and videos, automatically routing them to the appropriate processing pipeline [web_demo_mm.py:145-147]().

For configuration options and setup steps, see [Web Demo](#5.2).

Sources: [web_demo_mm.py:24-63](), [web_demo_mm.py:150-155](), [requirements_web_demo.txt:1-12]()

## 4. vLLM Serving

For production environments requiring high throughput and low latency, `vLLM` is the recommended serving engine.

```mermaid
flowchart LR
    subgraph "Client"
        C["API Request"]
    end

    subgraph "vLLM Serving Logic"
        S["vllm serve"]
        TP["Tensor Parallelism<br/>(tensor_parallel_size)"]
        MM["Multi-modal Controller<br/>(limit_mm_per_prompt)"]
    end

    subgraph "Qwen-VL Processing"
        P["AutoProcessor"]
        U["qwen_vl_utils"]
    end

    C --> S
    S --> TP
    S --> MM
    MM --> P
    P --> U
```
Sources: [README.md:709-711](), [web_demo_mm.py:72-84]()

*   **Scalability**: Supports tensor parallelism (`--tensor-parallel-size`) to distribute large models like Qwen3-VL-235B across multiple GPUs [web_demo_mm.py:57-60]().
*   **Optimization**: Leverages FP8 quantization and specialized multi-modal encoder modes for improved inference speed [README.md:65-66]().
*   **API Compatibility**: Provides an OpenAI-compatible interface, allowing easy integration with existing LLM clients [README.md:730-735]().

For advanced flags and performance tuning, see [vLLM Deployment](#5.3).

Sources: [README.md:709-761](), [web_demo_mm.py:66-88]()

## 5. Performance and Hardware Considerations

Deployment strategy is heavily influenced by the model size and available hardware.

| Model Size | Precision | Typical VRAM Requirement | Recommended Backend |
| :--- | :--- | :--- | :--- |
| 2B / 3B | BF16 / INT4 | 2GB - 6GB | HF / vLLM |
| 7B / 8B | BF16 | 14GB - 16GB | vLLM |
| 32B / 72B | BF16 / FP8 | 70GB - 140GB | vLLM (Multi-GPU) |
| 235B (MoE) | FP8 | 200GB+ | vLLM (Multi-Node/GPU) |

Sources: [README.md:200-210](), [web_demo_mm.py:30-31]()

---

