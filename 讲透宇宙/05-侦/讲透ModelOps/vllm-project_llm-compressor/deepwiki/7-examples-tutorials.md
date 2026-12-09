<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 7 Examples & Tutorials · fetched 2026-11-28 -->

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/compression_schemes.md](docs/guides/compression_schemes.md)
- [docs/guides/entrypoints/model-free-ptq.md](docs/guides/entrypoints/model-free-ptq.md)
- [docs/index.md](docs/index.md)
- [docs/steps/choosing-scheme.md](docs/steps/choosing-scheme.md)
- [examples/model_free_ptq/qwen3_8_27b_mxfp6.py](examples/model_free_ptq/qwen3_8_27b_mxfp6.py)
- [examples/quantization_w4a16/README.md](examples/quantization_w4a16/README.md)
- [examples/quantization_w4a16/llama3_example.py](examples/quantization_w4a16/llama3_example.py)
- [examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py](examples/quantization_w6a8_mxfp6/qwen3_example_w6a8_mxfp6.py)
- [examples/quantization_w8a8_fp8/README.md](examples/quantization_w8a8_fp8/README.md)
- [examples/quantization_w8a8_fp8/llama3_example.py](examples/quantization_w8a8_fp8/llama3_example.py)
- [examples/quantization_w8a8_int8/README.md](examples/quantization_w8a8_int8/README.md)
- [examples/quantization_w8a8_int8/llama3_example.py](examples/quantization_w8a8_int8/llama3_example.py)
- [tests/examples/test_example_scripts.py](tests/examples/test_example_scripts.py)

</details>



The `examples/` directory in `llm-compressor` provides complete, executable scripts and guides demonstrating how to apply post-training quantization, activation smoothing, data-free conversion, and sparsification to various language and multimodal models. These examples serve as practical references for setting up recipes, preparing calibration datasets, running the `oneshot` or `model_free_ptq` entry points, and validating outputs with `vllm` and `lm_eval`.

For details, see [Examples by Quantization Format](#7.1) and [Examples by Model Family](#7.2).

Sources: [tests/examples/test_example_scripts.py:61-202](), [docs/index.md:46-83]()

---

## The Examples Directory Structure

The `examples/` tree is organized logically by quantization format, target hardware, specific model architectures, and advanced optimization workflows. The test suite (`tests/examples/test_example_scripts.py`) automatically validates these examples against expected output formats and compression flags across supported GPU backends.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLRequest["User requests quantization example<br/>for specific hardware or format"]
    end
    
    subgraph "Code Entity Space"
        Tree["examples/ directory structure"]
        TestCase["tests/examples/test_example_scripts.py<br/>TestCase namedtuple"]
        Verifier["tests.examples.test_example_scripts:<br/>verify_quantization_config()"]
    end
    
    NLRequest --> Tree
    Tree --> TestCase
    TestCase --> Verifier
```

**Sources:** [tests/examples/test_example_scripts.py:16-38](), [docs/guides/compression_schemes.md:1-90]()

### Natural Language Space to Code Entity Space: Example Execution

This diagram bridges natural language compression intent to the specific python modules and test hooks executed in the example scripts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserGoal["User wants to compress and validate model"]
    end
    
    subgraph "Code Entity Space"
        Loader["transformers.AutoModelForCausalLM<br/>transformers.AutoTokenizer"]
        Modifier["llmcompressor.modifiers.gptq.GPTQModifier<br/>llmcompressor.modifiers.quantization.QuantizationModifier"]
        Runner["llmcompressor.oneshot()<br/>llmcompressor.model_free_ptq()"]
        Saver["transformers.PreTrainedModel.save_pretrained()"]
    end
    
    UserGoal --> Loader
    Loader --> Modifier
    Modifier --> Runner
    Runner --> Saver
```

**Sources:** [examples/quantization_w8a8_int8/llama3_example.py:5-31](), [examples/quantization_w8a8_fp8/llama3_example.py:4-23]()

---

## 7.1. Examples by Quantization Format

Different hardware targets and performance constraints require distinct numerical formats and precision combinations. The repository provides dedicated subdirectories for integer, floating-point, microscale, and KV cache quantization schemes.

For comprehensive walk-throughs covering W8A8 INT8/FP8, W4A16, NVFP4, MXFP4/MXFP6/MXFP8, KV-cache quantization, and embedding/attention quantization examples, see [Examples by Quantization Format](#7.1).

Sources: [docs/index.md:65-81](), [docs/guides/compression_schemes.md:1-90](), [tests/examples/test_example_scripts.py:61-180]()

---

## 7.2. Examples by Model Family

Modern language models incorporate architectural variations such as Mixture of Experts (MoE), Multi-Token Prediction (MTP), multimodal vision encoders, and custom attention mechanisms (e.g., Llama, Qwen3, Gemma, DeepSeek, Kimi, and Mistral). The examples directory includes specialized scripts tailored to these architectures.

For model-specific guides covering Llama/Llama4, Qwen3 family, Gemma2/4, GLM, DeepSeek, Kimi, Mistral, Granite, InternVL, and key model reference guides, see [Examples by Model Family](#7.2).

Sources: [docs/index.md:22-45](), [tests/examples/test_example_scripts.py:81-202]()

---

