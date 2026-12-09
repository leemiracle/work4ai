<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 8 Calibration Datasets · fetched 2026-11-28 -->

# Calibration Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/algorithms/block_runner.py](auto_round/algorithms/block_runner.py)
- [auto_round/calib_dataset.py](auto_round/calib_dataset.py)
- [auto_round/calibration/base.py](auto_round/calibration/base.py)
- [auto_round/calibration/diffusion.py](auto_round/calibration/diffusion.py)
- [auto_round/calibration/inputs.py](auto_round/calibration/inputs.py)
- [auto_round/calibration/llm.py](auto_round/calibration/llm.py)
- [auto_round/calibration/mllm.py](auto_round/calibration/mllm.py)
- [auto_round/compressors/diffusion/README_CN.md](auto_round/compressors/diffusion/README_CN.md)
- [auto_round/compressors/diffusion/dataset.py](auto_round/compressors/diffusion/dataset.py)
- [auto_round/utils/dataset_utils.py](auto_round/utils/dataset_utils.py)
- [auto_round/utils/device_manager.py](auto_round/utils/device_manager.py)
- [test/unit/common/calibration/test_diffusion.py](test/unit/common/calibration/test_diffusion.py)
- [test/unit/common/core/test_calib_dataset_subprocess.py](test/unit/common/core/test_calib_dataset_subprocess.py)
- [test/unit/common/models/test_diffusion_dataset.py](test/unit/common/models/test_diffusion_dataset.py)
- [test/unit/common/utils/test_calib_dataset_helpers.py](test/unit/common/utils/test_calib_dataset_helpers.py)

</details>



Calibration datasets provide sample inputs used during the quantization tuning process to optimize weight rounding and minimize accuracy loss. AutoRound feeds calibration data through the model to collect intermediate activations, which guide the optimization of quantization parameters (e.g., via SignRound or AdamRound). The quality and relevance of calibration data directly impacts quantized model accuracy.

This page covers dataset loading, preprocessing, tokenization, and integration hooks. For details on the optimization algorithms themselves, see [Quantization Pipeline]().

## Dataset Registration System

AutoRound uses a decorator-based registry to map dataset names to loader functions. All registered datasets are stored in the `CALIB_DATASETS` dictionary [auto_round/calib_dataset.py:57]().

### Registration Pattern

Each dataset loader function is registered using the `@register_dataset` decorator with one or more alias names:

```python
@register_dataset(["NeelNanda/pile-10k", "pile-10k"])
def get_pile_dataset(tokenizer, seqlen, dataset_name, split, seed, 
                     apply_chat_template, system_prompt):
    # Implementation
    pass
```

The decorator supports multiple aliases to handle both full HuggingFace paths and short names [auto_round/calib_dataset.py:167-189](). Loaders are looked up in `get_dataset()` by matching against registered keys.

**Sources:** [auto_round/calib_dataset.py:57](), [auto_round/calib_dataset.py:167-189](), [test/unit/common/utils/test_calib_dataset_helpers.py:28-55]()

## Dataset Loading Pipeline

AutoRound implements a robust loading pipeline that includes deterministic fingerprinting for caching.

### Deterministic Caching
HuggingFace `datasets` uses `dill` to serialize transform functions. Since tokenizers are not reliably serializable, AutoRound computes a stable fingerprint in `_make_map_fingerprint` using the tokenizer name, sequence length, and prompt strings. This ensures that re-running quantization loads processed data from disk instead of re-tokenizing.

### Data Flow Diagram

```mermaid
graph TD
    Input["Dataset string<br/>e.g., 'pile-10k'"]
    Parse["Parse dataset syntax<br/>Extract split, num, concat<br/>auto_round/utils/dataset_utils.py:53-62"]
    
    Lookup["Lookup loader in<br/>CALIB_DATASETS<br/>auto_round/calib_dataset.py:185"]
    
    Load["Execute loader function<br/>e.g. get_pile_dataset<br/>auto_round/calib_dataset.py:185"]
    
    Tokenize["Apply tokenizer_function<br/>via Dataset.map()<br/>auto_round/calib_dataset.py:144-163"]
    
    Fingerprint["_make_map_fingerprint<br/>Stable cache hash<br/>auto_round/calib_dataset.py:120-141"]
    
    Filter["Filter by sequence length<br/>auto_round/calib_dataset.py:743-752"]
    
    Concat["Concatenate if enabled<br/>concat_dataset_element<br/>auto_round/calib_dataset.py:754-797"]
    
    Format["Set format to torch<br/>Cast to int64/int8<br/>auto_round/calib_dataset.py:854-864"]
    
    Output["Processed Dataset<br/>Ready for calibration"]
    
    Input --> Parse
    Parse --> Lookup
    Lookup --> Load
    Load --> Tokenize
    Tokenize --> Fingerprint
    Fingerprint --> Concat
    Concat --> Filter
    Filter --> Format
    Format --> Output
```

**Sources:** [auto_round/calib_dataset.py:120-141](), [auto_round/calib_dataset.py:144-163](), [auto_round/calib_dataset.py:185](), [auto_round/calib_dataset.py:754-797](), [auto_round/utils/dataset_utils.py:53-62]()

### Advanced Dataset Syntax

Dataset strings support colon-separated options [auto_round/utils/dataset_utils.py:53-62]():
`dataset_name:split=train:num=100:concat=false:apply_chat_template=true`

**Options:**
- `split`: Dataset split (e.g., `train`, `test`). Can combine: `split=train+test`.
- `num`: Number of samples to use.
- `concat`: Whether to concatenate samples to fill `seqlen` (default: `false` for most).
- `apply_chat_template`: Apply tokenizer's chat template (default: `false`).

**Code Calibration Mix**: The `get_code_calibration_dataset` function builds a balanced mix of `opencode-instruct` and `github-code-clean` based on the requested sample count [auto_round/calib_dataset.py:141-164]().

**Sources:** [auto_round/calib_dataset.py:141-164](), [auto_round/utils/dataset_utils.py:53-62]()

### Subprocess Preprocessing

To prevent issues with OpenMP thread pools and `multiprocessing.get_context("fork")` on macOS, dataset preprocessing is optionally run in a separate process. This uses `multiprocessing.get_context("spawn")` on macOS and `multiprocessing.get_context("fork")` on Linux [test/unit/common/core/test_calib_dataset_subprocess.py:55-70](), [test/unit/common/core/test_calib_dataset_subprocess.py:71-85](). Windows falls back to in-process processing [test/unit/common/core/test_calib_dataset_subprocess.py:87-99]().

Network errors during subprocess loading are caught, and if `modelscope` is installed, AutoRound attempts to fall back to the ModelScope FineWeb-Edu mirror [auto_round/calib_dataset.py:98-122](), [test/unit/common/core/test_calib_dataset_subprocess.py:101-142]().

**Sources:** [auto_round/calib_dataset.py:98-122](), [test/unit/common/core/test_calib_dataset_subprocess.py:55-70](), [test/unit/common/core/test_calib_dataset_subprocess.py:71-85](), [test/unit/common/core/test_calib_dataset_subprocess.py:87-99](), [test/unit/common/core/test_calib_dataset_subprocess.py:101-142]()

## Tokenization and Chat Templates

### Tokenization Logic
The `get_tokenizer_function` factory creates a processing function that applies truncation and max length.

### Chat Template Application
When `apply_chat_template=True`, the `apply_chat_template_to_samples` function wraps text in conversation format.

```mermaid
flowchart TD
    RawText["Raw text samples"]
    
    BuildMsg["Build message structure<br/>[role: system, content: prompt]<br/>[role: user, content: text]<br/>auto_round/utils/dataset_utils.py:100-108"]
    
    ApplyTemplate["tokenizer.apply_chat_template<br/>tokenize=False<br/>add_generation_prompt=True<br/>auto_round/utils/dataset_utils.py:110-114"]
    
    Fallback["Fallback: Remove system role<br/>If template fails<br/>auto_round/utils/dataset_utils.py:115-122"]
    
    Tokenize["tokenizer<br/>truncation=True<br/>max_length=seqlen<br/>auto_round/utils/dataset_utils.py:125"]
    
    Output["Tokenized chat inputs"]
    
    RawText --> BuildMsg
    BuildMsg --> ApplyTemplate
    ApplyTemplate -->|Success| Tokenize
    ApplyTemplate -->|Failure| Fallback
    Fallback --> Tokenize
    Tokenize --> Output
```

If the tokenizer's chat template fails with a system role, AutoRound automatically retries by removing the system role to ensure compatibility with models like DeepSeek [auto_round/utils/dataset_utils.py:115-122]().

**Sources:** [auto_round/utils/dataset_utils.py:100-108](), [auto_round/utils/dataset_utils.py:110-114](), [auto_round/utils/dataset_utils.py:115-122](), [auto_round/utils/dataset_utils.py:125]()

## Multimodal Calibration

Multimodal Large Language Models (MLLMs) require specialized datasets and templates to handle image-text interleaving.

### MLLM Dataset Registry
MLLM datasets are registered in `auto_round/compressors/mllm/dataset.py` via the `MLLM_DATASET` dictionary. Loaders like `LlavaDataset` handle downloading from HuggingFace or loading from local paths.

The `MLLMCalibrator` [auto_round/calibration/mllm.py:36]() is responsible for driving the multimodal model during calibration. It uses `get_mllm_dataloader` [auto_round/calibration/mllm.py:146-154]() to prepare the data, which can switch to a default dataset like `liuhaotian/llava_conv_58k` if the provided dataset is unsuitable for calibrating non-text modules [auto_round/calibration/mllm.py:102-109]().

### Template Processing
The `Template` class in MLLM workflows abstracts the model-specific prompt formatting. It uses the model's `processor` to convert text and images into tensors.

**Sources:** [auto_round/calibration/mllm.py:36](), [auto_round/calibration/mllm.py:102-109](), [auto_round/calibration/mllm.py:146-154]()

## Diffusion Calibration

Diffusion models also have specific calibration requirements, handled by the `DiffusionCalibrator` [auto_round/calibration/diffusion.py:53]().

### Diffusion Dataset Loading
The `DiffusionCalibrator` uses `get_diffusion_dataloader` [auto_round/calibration/diffusion.py:103-105]() to load datasets. This function supports various sources, including COCO and OpenS2V [auto_round/compressors/diffusion/dataset.py:32-43](). For image-to-video (I2V) tasks, it handles downloading and caching images [auto_round/compressors/diffusion/dataset.py:138-166]().

### Pipeline Preparation
The `_prepare_pipeline_for_calibration` function moves the diffusion pipeline to the target device, optionally enabling CPU offload for low GPU memory usage [auto_round/calibration/diffusion.py:39-47]().

### Block Forward Wrapping
Diffusion models often have different forward signature conventions (e.g., positional arguments). The `_wrap_block_forward` method in `DiffusionCalibrator` converts positional arguments to keyword arguments for compatibility [auto_round/calibration/diffusion.py:65-67](). The `BlockForwardRunner` also registers specific output key orders for various diffusion transformer blocks (e.g., `FluxTransformerBlock`, `StableAudioDiTBlock`) [auto_round/algorithms/block_runner.py:73-78]().

**Sources:** [auto_round/algorithms/block_runner.py:73-78](), [auto_round/calibration/diffusion.py:39-47](), [auto_round/calibration/diffusion.py:53](), [auto_round/calibration/diffusion.py:65-67](), [auto_round/calibration/diffusion.py:103-105](), [auto_round/compressors/diffusion/dataset.py:32-43](), [auto_round/compressors/diffusion/dataset.py:138-166](), [test/unit/common/models/test_diffusion_dataset.py:32-54](), [test/unit/common/models/test_diffusion_dataset.py:57-96](), [test/unit/common/models/test_diffusion_dataset.py:98-115]()

## Calibration Hooks and Input Handling

During the calibration phase, AutoRound captures the inputs to each block to allow for local, block-wise optimization.

### Capture and Preprocessing
The `BlockForwardRunner` executes the block forwards [auto_round/algorithms/block_runner.py:90-108](). Captured inputs are processed by `preprocess_block_inputs` [auto_round/calibration/inputs.py:66-72]() which:
1. **Splits** inputs into `input_ids` (primary hidden states) and `input_others` (auxiliary kwargs like masks) [auto_round/calibration/inputs.py:26-55]().
2. **Moves** data to the `cache_device` (usually CPU) to save GPU memory [auto_round/calibration/inputs.py:89-93]().
3. **Casts** tensors to the appropriate precision (e.g., `amp_dtype`) [auto_round/calibration/inputs.py:96-108]().

### Algorithm Hooks
The `Calibrator` base class [auto_round/calibration/base.py:38]() defines the interface for calibration. The `LLMCalibrator` [auto_round/calibration/llm.py:53]() implements the core logic for text-only models, including handling device mapping and memory management during calibration [auto_round/calibration/llm.py:101-155]().

Quantizers can register specific hooks to collect statistics during calibration:
- `register_fp_input_forward_hooks`: Used to collect statistics from the reference FP model (e.g., `imatrix` for Optimized RTN).
- `register_qinput_forward_hooks`: Used to collect stats from quantized activations when cascaded quantization is enabled.

**Sources:** [auto_round/algorithms/block_runner.py:90-108](), [auto_round/calibration/base.py:38](), [auto_round/calibration/inputs.py:26-55](), [auto_round/calibration/inputs.py:66-72](), [auto_round/calibration/inputs.py:89-93](), [auto_round/calibration/inputs.py:96-108](), [auto_round/calibration/llm.py:53](), [auto_round/calibration/llm.py:101-155]()

---

