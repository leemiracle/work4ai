<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL · page 8 Reference · fetched 2026-11-18 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [evaluation/mmmu/README.md](evaluation/mmmu/README.md)
- [evaluation/mmmu/dataset_utils.py](evaluation/mmmu/dataset_utils.py)
- [evaluation/mmmu/eval_utils.py](evaluation/mmmu/eval_utils.py)

</details>



This page provides comprehensive reference material for the Qwen3-VL codebase, including system dependencies, configuration parameters, API interfaces, evaluation settings, and deployment specifications. This reference is intended as a quick lookup guide for developers integrating, deploying, or extending Qwen3-VL systems.

For details, see [Dependencies and Environment](#8.1), [Evaluation Framework](#8.2), [API Reference](#8.3), and [Troubleshooting and FAQ](#8.4).

---

## System Requirements and Dependencies

The Qwen3-VL system requires specific versions of core packages to function correctly. Critical dependencies include `transformers >= 4.57.0`, `qwen-vl-utils == 0.0.14`, and `vllm >= 0.11.0` for high-throughput serving. Hardware requirements vary by model size, with FP8 inference requiring CUDA 12+ on H100/H200 architectures.

For details, see [Dependencies and Environment](#8.1).

### Dependency Resolution Diagram

```mermaid
graph TB
    subgraph "Core Runtime"
        transformers["transformers >= 4.57.0"]
        torch["torch (latest)"]
        accelerate["accelerate"]
    end
    
    subgraph "Vision Processing"
        qwenvlutils["qwen-vl-utils == 0.0.14"]
        decord["decord (optional)"]
        torchcodec["torchcodec == 0.7"]
        torchvision["torchvision >= 0.19.0"]
    end
    
    subgraph "Inference Engines"
        vllm["vllm >= 0.11.0"]
        sglang["sglang"]
        flashattn["flash-attn"]
    end
    
    subgraph "UI Components"
        gradio["gradio == 5.49.1"]
        streamgen["transformers-stream-generator"]
    end
    
    transformers --> torch
    transformers --> accelerate
    qwenvlutils --> decord
    qwenvlutils --> torchcodec
    qwenvlutils --> torchvision
    vllm --> torch
    vllm --> flashattn
    sglang --> torch
    gradio --> transformers
    gradio --> streamgen
    
    Model["Qwen3-VL Models"] --> transformers
    Model --> qwenvlutils
    WebDemo["web_demo_mm.py"] --> gradio
    WebDemo --> Model
    Deployment["Production Serving"] --> vllm
    Deployment --> sglang
```
Sources: [README.md:133-135](), [README.md:863-868](), [docker/Dockerfile-qwen3vl-cu128:5-11]()

---

## Evaluation Framework

Qwen3-VL utilizes a robust evaluation infrastructure for benchmarks such as MMMU, VideoMME, and MathVision. The framework supports high-speed inference via `vLLM` and uses GPT-based judge models (e.g., `gpt-4o`, `gpt-3.5-turbo-0125`) for metric calculation and answer extraction.

For details, see [Evaluation Framework](#8.2).

### Evaluation Workflow Diagram

```mermaid
graph LR
    subgraph "Data Preparation"
        dataset_utils["dataset_utils.py"]
        MMMU_preproc["MMMU_preproc()"]
        format_inputs["Format Inputs"]
    end
    
    subgraph "Inference Engine"
        vllm_engine["LLM (vLLM)"]
        sampling["SamplingParams"]
        run_mmmu["run_mmmu.py (infer)"]
    end
    
    subgraph "Post-processing"
        eval_utils["eval_utils.py"]
        judge_model["OpenAIWrapper / DashScopeWrapper"]
        compute_metrics["Accuracy Calculation"]
    end
    
    dataset_utils --> MMMU_preproc
    MMMU_preproc --> format_inputs
    format_inputs --> run_mmmu
    vllm_engine --> run_mmmu
    sampling --> run_mmmu
    run_mmmu --> eval_utils
    eval_utils --> judge_model
    eval_utils --> compute_metrics
```
Sources: [evaluation/mmmu/run_mmmu.py:1-50](), [evaluation/mmmu/eval_utils.py:13-170](), [evaluation/mmmu/dataset_utils.py:77-94]()

---

## API Reference

The primary programming interfaces include `AutoModelForImageTextToText` for model loading and `AutoProcessor` for multimodal input handling. The `qwen-vl-utils` package provides essential functions like `process_vision_info` to prepare image and video data for the model.

For details, see [API Reference](#8.3).

### API Interface Diagram

```mermaid
graph TB
    subgraph "Model Loading"
        AMFITT["AutoModelForImageTextToText"]
        from_pretrained["from_pretrained()"]
        generate["generate()"]
    end
    
    subgraph "Processor Interface"
        AP["AutoProcessor"]
        apply_chat["apply_chat_template()"]
        call_method["__call__()"]
        batch_decode["batch_decode()"]
    end
    
    subgraph "Input Processing"
        messages["List[Dict] messages"]
        text["str: formatted text"]
        inputs["BatchEncoding"]
    end
    
    subgraph "Vision Utils"
        process_vision["process_vision_info()"]
        fetch_image["fetch_image()"]
        fetch_video["fetch_video()"]
        smart_resize["smart_resize()"]
    end
    
    AMFITT --> from_pretrained
    from_pretrained --> generate
    AP --> apply_chat
    AP --> call_method
    AP --> batch_decode
    
    messages --> apply_chat
    apply_chat --> text
    messages --> process_vision
    process_vision --> fetch_image
    process_vision --> fetch_video
    fetch_image --> smart_resize
    
    text --> call_method
    call_method --> inputs
    inputs --> generate
```
Sources: [README.md:145-194](), [README.md:428-434]()

---

## Troubleshooting and FAQ

Common issues include `transformers` version mismatches, CUDA out-of-memory (OOM) errors during long-context processing, and video decoding failures. Solutions often involve switching video backends (e.g., to `torchcodec`) or adjusting `rope_scaling` factors for Interleaved-MRoPE.

For details, see [Troubleshooting and FAQ](#8.4).

### Configuration Hierarchy Diagram

```mermaid
graph TB
    subgraph "Model Config"
        config_json["config.json"]
        max_pos["max_position_embeddings"]
        rope_config["rope_scaling"]
        token_ids["Special Token IDs"]
    end
    
    subgraph "Processor Config"
        image_proc["image_processor.size"]
        video_proc["video_processor.size"]
        patch_size["patch_size"]
    end
    
    subgraph "Message-Level Config"
        image_params["Image Parameters"]
        video_params["Video Parameters"]
        min_pixels["min_pixels"]
        max_pixels["max_pixels"]
        total_pixels["total_pixels"]
        fps_param["fps"]
    end
    
    subgraph "Runtime Config"
        device_map["device_map"]
        dtype_param["dtype"]
        attn_impl["attn_implementation"]
        gen_config["GenerationConfig"]
    end
    
    config_json --> max_pos
    config_json --> rope_config
    config_json --> token_ids
    
    image_proc --> patch_size
    video_proc --> patch_size
    
    image_params --> min_pixels
    image_params --> max_pixels
    video_params --> total_pixels
    video_params --> fps_param
    
    gen_config --> max_pos
```
Sources: [README.md:768-787](), [README.md:339-409]()

---

## Citation and Licensing

### Citation Format

```bibtex
@article{Qwen3-VL,
    title={Qwen3-VL Technical Report}, 
    author={Shuai Bai and Yuxuan Cai and ...},
    journal={arXiv preprint arXiv:2511.21631},
    year={2025}
}
```
Sources: [README.md:1184-1204]()

---

