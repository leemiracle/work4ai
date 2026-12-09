<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 12 Evaluation · fetched 2026-11-28 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/__main__.py](auto_round/__main__.py)
- [auto_round/compressors/diffusion/eval.py](auto_round/compressors/diffusion/eval.py)
- [auto_round/eval/eval_cli.py](auto_round/eval/eval_cli.py)
- [auto_round/eval/evaluation.py](auto_round/eval/evaluation.py)
- [test/e2e/test_cuda/conftest.py](test/e2e/test_cuda/conftest.py)
- [test/e2e/test_cuda/test_sglang_throughput.py](test/e2e/test_cuda/test_sglang_throughput.py)
- [test/e2e/test_cuda/test_vllm_throughput.py](test/e2e/test_cuda/test_vllm_throughput.py)
- [test/unit/common/advanced/test_evaluation_functions.py](test/unit/common/advanced/test_evaluation_functions.py)

</details>



This page provides a high-level overview of the evaluation system within AutoRound, which enables accuracy benchmarking and performance assessment of quantized models. Evaluation supports diverse model types—including text-only language models, multimodal models (vision-language), and diffusion models—and integrates multiple backends such as HuggingFace and vLLM for scalable, flexible evaluation workflows. Various quantization formats (AutoRound native, GGUF, GPTQ, AWQ) are accommodated in evaluation operations.

For in-depth technical details, see the following child pages:
- [LM-Eval Harness Integration](#12.1) — covers internals of evaluation.py and eval_cli.py including task selection, OOM retry strategies, vLLM/SGLang backends, and GGUF evaluation.
- [Diffusion and Multimodal Evaluation](#12.2) — details evaluation of diffusion pipelines with metrics (CLIP score, CLIP-IQA, ImageReward) and multimodal model evaluation paths.

---

## Evaluation Architecture

The evaluation system in AutoRound integrates tightly with the external `lm-eval` library to provide robust accuracy benchmarking of quantized models. It supports standalone evaluation of prequantized models as well as evaluation integrated post-quantization. Key evaluation components include command-line entry points, CLI-layer argument parsing and dispatch, core evaluation functions for various model types, and backend wrapper layers.

```mermaid
  graph TB
    subgraph "EntryPoints"
      CLI["CLI Entry<br/>`run_eval()` in __main__.py"]
      STANDALONE["Standalone Eval<br/>`auto-round --eval`"]
      POST_QUANT["Post-Quantization<br/>Automatic eval flow"]
    end
    
    subgraph "Eval CLI Layer"
      EVAL_PARSER["`EvalArgumentParser` in eval_cli.py"]
      EVAL_MAIN["`eval()` main function"]
      EVAL_TASK_SEQ["`eval_task_by_task()`<br/>Sequential task evaluation"]
    end
    
    subgraph "Core Eval Functions"
      SIMPLE_EVAL["`simple_evaluate()`<br/>general lm-eval wrapper"]
      USER_MODEL_EVAL["`simple_evaluate_user_model()`<br/>in-memory model eval"]
      DIFF_EVAL["`evaluate_diffusion_model()`<br/>diffusion eval"]
    end
    
    subgraph "Backend Wrappers"
      HFLM["`HFLM`<br/>lm_eval.models.huggingface"]
      HFVLM["`HFMultimodalLM`<br/>lm_eval.models.hf_vlms"]
      VLLM["vLLM backend<br/>custom lm_eval wrapper"]
    end
    
    subgraph "External Libraries"
      LM_EVAL["`lm_eval` library - core evaluation"]
      DIFFUSERS["`diffusers` - diffusion pipeline"]
    end
    
    CLI --> EVAL_PARSER
    STANDALONE --> EVAL_PARSER
    POST_QUANT --> EVAL_MAIN
    EVAL_PARSER --> EVAL_MAIN
    EVAL_PARSER --> EVAL_TASK_SEQ
    EVAL_MAIN --> SIMPLE_EVAL
    EVAL_MAIN --> USER_MODEL_EVAL
    EVAL_MAIN --> DIFF_EVAL
    EVAL_TASK_SEQ --> HFLM
    EVAL_TASK_SEQ --> HFVLM
    SIMPLE_EVAL --> LM_EVAL
    USER_MODEL_EVAL --> HFLM
    USER_MODEL_EVAL --> HFVLM
    DIFF_EVAL --> DIFFUSERS
    HFLM --> LM_EVAL
    HFVLM --> LM_EVAL
```

This layered architecture allows flexible evaluation across formats and backends, enabling both quick single-run evaluation and comprehensive task-by-task analysis with memory optimizations.

**Sources:** [auto_round/__main__.py:17-17](), [auto_round/eval/eval_cli.py:33-117](), [auto_round/eval/evaluation.py:57-120]()

---

## Model Format Handling in Evaluation

AutoRound evaluation automatically detects quantization format to select the appropriate loading and evaluation path:

- **GGUF format**: Uses specialized GGUF loaders and model identifier extraction. GGUF files are scanned in the evaluation folder via `select_gguf_eval_file` to pick appropriate files matching requested format variants.
- **Quantized checkpoint directory**: Loaded directly with saved AutoRound/GPTQ/AWQ weights.
- **In-memory/fake models**: Used for evaluation of models not serialized on disk.

```mermaid
  graph LR
    MODEL_PATH["Model path or object"]
    FORMAT_CHECK["Format detection & validation"]
    GGUF_SELECTION["`select_gguf_eval_file`"]
    
    MODEL_PATH --> FORMAT_CHECK
    FORMAT_CHECK -->|GGUF found| GGUF_SELECTION
    GGUF_SELECTION --> GGUF_PATH["GGUF Model loading path (AutoModelForCausalLM with gguf_file)"]
    FORMAT_CHECK -->|format=fake| FAKE_PATH["In-memory model eval path"]
    FORMAT_CHECK -->|Saved checkpoint| QUANT_PATH["Normal quantized model eval path"]
```

This abstraction allows plug-and-play support for new formats and ensures evaluation workflows adapt transparently.

**Sources:** [auto_round/eval/evaluation.py:187-210](), [auto_round/eval/eval_cli.py:173-210]()

---

## Command Line Evaluation Overview

The CLI supports standalone model evaluation without running quantization. Users invoke the `run_eval` function or the `--eval` CLI flag to evaluate saved quantized models.

Example CLI command:

```bash
auto-round --eval \
  --model /path/to/quantized/model \
  --tasks mmlu,wikitext,piqa \
  --eval_bs 16 \
  --device 0
```

- `--model`: Path or model identifier.
- `--tasks`: Comma-separated list of accuracy tasks.
- `--eval_bs`: Batch size for evaluation.
- `--device`: Device ID(s) for evaluation.

The evaluation CLI parses these options through the `EvalArgumentParser`.

**Sources:** [auto_round/__main__.py:17-17](), [auto_round/eval/eval_cli.py:37-63](), [auto_round/eval/eval_cli.py:104-109]()

### Key CLI Evaluation Arguments

| Argument | Description | Default | Notes |
| --- | --- | --- | --- |
| `--tasks` | List of lm-eval tasks for evaluation | `"lambada_openai,hellaswag,winogrande,piqa,mmlu,wikitext,truthfulqa_mc1,truthfulqa_mc2,openbookqa,boolq,rte,arc_easy,arc_challenge"` | Can specify specific subsets |
| `--eval_bs` | Batch size for evaluation runs | None (auto mode) | Controls throughput vs memory usage |
| `--limit` | Limit number or fraction of examples per task | None | Useful for quick/economical eval |
| `--eval_task_by_task` | Flag to evaluate each task sequentially | False | Saves GPU memory, useful for large models |
| `--eval_model_dtype` | Data type to load model with (`float16`, `bfloat16`, `float32`) | None | Helps align with hardware precision |
| `--mllm` | Evaluate a multimodal model | False | Uses HFMultimodalLM wrapper |
| `--eval_backend` | Backend to run evaluation | `"hf"` | Choices: `"hf"` (default), `"vllm"` |

**Sources:** [auto_round/eval/eval_cli.py:33-178]()

---

## Python API Evaluation

### Evaluating In-Memory User Models

`simple_evaluate_user_model` enables evaluation of a model object held in memory together with its tokenizer. It constructs the appropriate `lm_eval` wrapper depending on whether the model is monomodal or multimodal.

Example usage:

```python
from auto_round.eval.evaluation import simple_evaluate_user_model
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained("path/to/model")
tokenizer = AutoTokenizer.from_pretrained("path/to/model")

results = simple_evaluate_user_model(
    user_model=model,
    tokenizer=tokenizer,
    tasks=["piqa"],
    batch_size=16,
    eval_model_dtype="auto"
)
print(results)
```

This function handles dtype normalization, batch sizing, and backend wrapping.

**Sources:** [auto_round/eval/evaluation.py:57-96]()

### Task-by-Task Evaluation for Memory Efficiency

For memory-constrained setups, evaluation can be forced to run tasks one by one using the `eval_task_by_task` flag in CLI or an analogous function, which reloads or re-dispatches the model between tasks to reduce peak memory usage and avoid OOM errors.

**Sources:** [auto_round/eval/eval_cli.py:84-86]()

---

## Evaluation Backend Details

### HuggingFace Backend (`hf`)

- Uses `HFLM` (`lm_eval.models.huggingface`) for text LMs.
- Uses `HFMultimodalLM` (`lm_eval.models.hf_vlms`) when evaluating vision-language models (`mllm=True`).
- For multimodal evals, batch size auto mode is disabled and defaults to 16.
- Handles dtype normalization across mixed floating parameters via `_normalize_model_eval_dtype`.
- Integrates with the `lm_eval.simple_evaluate` method for core execution.

### vLLM Backend (`vllm`)

- Uses the `vLLM` acceleration framework for sampling and throughput gains.
- Accepts custom backend arguments via `--vllm_args` (parsed and typed).
- Supports GPU memory utilization, tensor parallelism, and other config options.
- Provides a fast backend option for evaluation to stress test quantized models under realistic serving conditions.

```bash
auto-round --eval \
  --model /path/to/model \
  --eval_backend vllm \
  --vllm_args "tensor_parallel_size=2,gpu_memory_utilization=0.9"
```

**Sources:** [auto_round/eval/eval_cli.py:115-128](), [test/unit/common/advanced/test_evaluation_functions.py:55-125]()

---

## Special Model Types and Evaluation

### GGUF Format Evaluation

AutoRound supports GGUF format evaluation by detecting GGUF files in the model folder and applying specialized loading mechanisms. The `select_gguf_eval_file` function identifies candidate GGUF files matching requested subformats, defaulting to the first text-compatible file if multiple matches exist.

This enables seamless evaluation of gguf-format quantized checkpoints with HuggingFace compatible loading paths.

**Sources:** [auto_round/eval/evaluation.py:187-210]()

### Diffusion Model Evaluation

Evaluation of diffusion models is handled by the `evaluate_diffusion_model()` function in `evaluation.py`. It supports either:

- Single prompt generation and saving an output image.
- Batch prompt evaluation via a prompt file, running diffusion model inferences and gathering outputs.

This pipeline integrates with the `diffusion_eval` method from `compressors.diffusion.eval` which computes several meaningful metrics:

| Metric Name  | Meaning                                  | Source Function                  |
|--------------|------------------------------------------|---------------------------------|
| `clip`       | CLIP score measuring text-image alignment | `compute_clip()`                |
| `clip-iqa`   | CLIP-based image quality assessment       | `compute_clip_iqa()`            |
| `imagereward`| Learned image quality reward metric       | `compute_image_reward_metrics()`|

These metrics enable quantitative assessment of diffusion outputs with respect to prompt relevance and image quality.

**Sources:** [auto_round/eval/evaluation.py:121-185](), [auto_round/compressors/diffusion/eval.py:30-63](), [auto_round/compressors/diffusion/eval.py:66-120]()

---

This overview equips users and developers with the big picture of AutoRound's evaluation system. For detailed usage instructions, internal mechanics, and supporting utilities, refer to the linked child pages.

---

# References

- Evaluation entry points and CLI: `auto_round/__main__.py:17-17`  
- CLI argument parsing and dispatch: `auto_round/eval/eval_cli.py:33-178`  
- Core evaluation functions for LM, multimodal, diffusion: `auto_round/eval/evaluation.py:24-120, 121-185`  
- Diffusion evaluation metrics and pipelines: `auto_round/compressors/diffusion/eval.py:30-63, 66-120`  
- GGUF evaluation file selection logic: `auto_round/eval/evaluation.py:187-210`  
- vLLM argument parsing tests examples: `test/unit/common/advanced/test_evaluation_functions.py:55-125`

---

