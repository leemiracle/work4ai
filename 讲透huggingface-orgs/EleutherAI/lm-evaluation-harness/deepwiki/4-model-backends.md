<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm-evaluation-harness · page 4 Model Backends · fetched 2026-11-18 -->

# Model Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)

</details>



The `lm-evaluation-harness` provides a unified interface for evaluating language models across diverse backends including local models (`HFLM`, `VLLM`, `SGLang`), API services (OpenAI, Anthropic), and specialized hardware backends (AWS Inferentia, Intel OpenVINO, IPEX). The system abstracts model-specific implementation details behind a common `LM` interface while supporting advanced features like multimodal evaluation, quantization, and distributed inference.

This page documents all supported model backends, their installation, and key capabilities at a high level. For detailed technical specifications, initialization parameters, and advanced features, refer to the respective child pages. For the base model interface architecture, see [Model Interface](#2.4). For task configuration details, see [Task Configuration](#3).

## Installation

Model backends must be installed separately from the core evaluation framework using optional dependency extras defined in `pyproject.toml` [pyproject.toml:52-74]():

**HuggingFace Transformers:**
```bash
pip install "lm_eval[hf]"
```

**vLLM (high-throughput inference):**
```bash
pip install "lm_eval[vllm]"
```

**API-based models (OpenAI, Anthropic, LiteLLM):**
```bash
pip install "lm_eval[api]"
```

**Intel optimizations:**
```bash
pip install "lm_eval[ipex]"  # or "lm_eval[optimum]" for OpenVINO
```

Multiple backends can be installed together in a single command:
```bash
pip install "lm_eval[hf,vllm,api]"
```

Sources: [pyproject.toml:52-74]()

## Model Interface Architecture

The model system implements a hierarchical interface rooted in the abstract base class `LM` [lm_eval/api/model.py:25]() and extended by `TemplateLM` [lm_eval/api/model.py:29](). All concrete backends implement three core evaluation operations: `loglikelihood`, `loglikelihood_rolling`, and `generate_until` [lm_eval/api/model.py:40-111]().

Title: Model Interface Hierarchy Class Diagram
```mermaid
classDiagram
    class LM {
        <<abstract>>
        +loglikelihood(requests) list[tuple[float, bool]]
        +loglikelihood_rolling(requests) list[float] 
        +generate_until(requests) list[str]
        +apply_chat_template(chat_history) str
        +_rank int
        +_world_size int
    }
    
    class TemplateLM {
        <<abstract>>
        +eot_token_id int
        +prefix_token_id int
        +tok_encode(string) list[int]
        +_loglikelihood_tokens(requests) list[tuple[float, bool]]
        +_encode_pair(context, continuation) tuple[list[int], list[int]]
    }
    
    class HFLM {
        +AUTO_MODEL_CLASS
        +model PreTrainedModel
        +tokenizer PreTrainedTokenizer
        +batch_size int
    }
    
    class VLLM {
        +model LLM
        +model_args dict
        +data_parallel_size int
        +tensor_parallel_size int
    }
    
    class TemplateAPI {
        +base_url str
        +tokenizer_backend str
        +model_call(messages) dict
    }

    LM <|-- TemplateLM
    TemplateLM <|-- HFLM
    TemplateLM <|-- VLLM  
    TemplateLM <|-- TemplateAPI
```
Sources: [lm_eval/api/model.py:25-130](), [lm_eval/models/huggingface.py:61-67](), [lm_eval/models/vllm_causallms.py:58-61]()

**Core Evaluation Operations**

| Method | Input Signature | Purpose | Output Format |
|--------|-----------------|---------|---------------|
| `loglikelihood` | `Instance` with `(context, continuation)` | Compute log probability of a continuation given context | `(logprob: float, is_greedy: bool)` [lm_eval/api/model.py:40-54]() |
| `loglikelihood_rolling` | `Instance` with `(string,)` | Compute full sequence log-likelihood over rolling windows for perplexity [lm_eval/api/model.py:58-96]() | `logprob: float` [lm_eval/api/model.py:93]() |
| `generate_until` | `Instance` with `(context, gen_kwargs)` | Generate free-form text up to stopping criteria [lm_eval/api/model.py:100-111]() | `generated_text: str` [lm_eval/api/model.py:109]() |

Sources: [lm_eval/api/model.py:40-111]()

## Model Registration System

The framework discovers and instantiates models dynamically via a decorator registry system [lm_eval/api/registry.py:65-78](). The `@register_model` decorator maps string identifiers (such as `"hf"`, `"vllm"`, or `"openvino"`) to concrete model classes [lm_eval/models/huggingface.py:61](), [lm_eval/models/vllm_causallms.py:58](), [lm_eval/models/optimum_lm.py:13]().

Title: Model Registration and Instantiation Flow
```mermaid
flowchart TD
    RegisterModel["register_model('hf', 'huggingface')"] --> ModelRegistry["MODEL_REGISTRY"]
    RegisterModelVLLM["register_model('vllm')"] --> ModelRegistry
    
    CLI["CLI: --model hf"] --> GetModel["get_model()"]
    
    GetModel --> Lookup["MODEL_REGISTRY[model_name]"]
    Lookup --> ModelClass["HFLM Class"]
    
    ModelClass --> CreateArgString["create_from_arg_string()"]
    ModelClass --> CreateArgObj["create_from_arg_obj()"] 
    
    CreateArgString --> ModelInstance["HFLM Instance"]
    CreateArgObj --> ModelInstance
```
Sources: [lm_eval/api/model.py:131-169](), [lm_eval/api/registry.py:65-78]()

## Hugging Face Models (HFLM)

The `HFLM` class (`hf`, `hf-auto`, `huggingface`) serves as the primary wrapper for Hugging Face `transformers` models, supporting both `AutoModelForCausalLM` and `AutoModelForSeq2SeqLM` architectures [lm_eval/models/huggingface.py:61-67](). It handles multi-GPU data parallelism via HF Accelerate [lm_eval/models/huggingface.py:66](), quantization integrations (`AutoGPTQ`, `GPTQModel`, GGUF) [lm_eval/models/huggingface.py:107-109](), PEFT adapters, and delta weight merging [lm_eval/models/huggingface.py:105-106]().

For detailed configuration options, device placement, memory management, and parallelization, see [Hugging Face Models (HFLM)](#4.1).

Sources: [lm_eval/models/huggingface.py:61-116]()

## vLLM Backend

The `VLLM` class (`vllm`) integrates the vLLM high-throughput inference engine into the evaluation harness [lm_eval/models/vllm_causallms.py:58-59](). It leverages continuous batching, paged attention, and customizable tensor parallelism (`tensor_parallel_size`) alongside Ray-based data parallelism (`data_parallel_size`) [lm_eval/models/vllm_causallms.py:74,82]().

For details on vLLM integration specifics, sequence length configuration, and LoRA request routing, see [vLLM Backend](#4.2).

Sources: [lm_eval/models/vllm_causallms.py:58-92]()

## API-based Models

API-based models use the `TemplateAPI` base class and dedicated subclasses to communicate with hosted inference endpoints such as OpenAI, Anthropic, LiteLLM, TextSynth, and IBM WatsonX. These backends handle HTTP request formatting, rate-limiting with exponential backoff, and asynchronous payload chunking.

For instructions on configuring endpoint URLs, custom headers, and API keys, see [API-based Models](#4.3).

Sources: [lm_eval/api/model.py:25-30]()

## Multimodal Models

Vision and audio-language models are supported through dedicated multimodal wrappers. `HFMultimodalLM` (`hf-multimodal`) interfaces with Transformers-based image-text models using `AutoModelForImageTextToText` [lm_eval/models/hf_vlms.py:29-35](), while `VLLM_VLM` (`vllm-vlm`) provides high-throughput multimodal evaluation via vLLM [lm_eval/models/vllm_vlms.py:32-33]().

For details on image preprocessing, pixel limits, interleaving rules, and audio support, see [Multimodal Models](#4.4).

Sources: [lm_eval/models/hf_vlms.py:29-37](), [lm_eval/models/vllm_vlms.py:32-35]()

## Specialized Backends

The harness includes specialized backends tailored for hardware accelerators and alternative architectures:
- **Neuron** (`neuronx`): Optimized for AWS Inferentia/Trainium instances using `optimum-neuron` [lm_eval/models/neuron_optimum.py:125-131]().
- **OpenVINO** (`openvino`): Accelerated CPU/GPU execution via Intel Optimum [lm_eval/models/optimum_lm.py:13-18]().
- **Mamba** (`mamba_ssm`): Support for state-space sequence models [lm_eval/models/mamba_lm.py:9-10]().
- **SGLang**, **IPEX**, **Megatron**, **NeMo**, and **ONNX Runtime**.

For architecture-specific configuration parameters and setup guides, see [Specialized Backends](#4.5).

Sources: [lm_eval/models/neuron_optimum.py:125-131](), [lm_eval/models/optimum_lm.py:13-18](), [lm_eval/models/mamba_lm.py:9-10]()

## BOS Token Handling and Tokenization

Different model families exhibit varying behaviors regarding start-of-sentence (BOS) token injection and prefix detection. The harness provides robust utilities (`add_bos_token`, `has_bos_prefix`) [lm_eval/models/utils.py:38]() to ensure consistent prompt tokenization across huggingface tokenizers, custom vocabularies, and steered adapters.

For details on automatic BOS prefix detection, tokenizer backend configurations, and adapter patterns, see [BOS Token Handling and Tokenization](#4.6).

Sources: [lm_eval/models/utils.py:38]()

---

