<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · extra page Residual Extraction and Winsorization · fetched 2026-11-19 -->

# Residual Extraction and Winsorized Activation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heretic/model.py](src/heretic/model.py)

</details>



## Purpose and Scope

This page documents the internal mechanics of residual stream extraction, module input/output collection, logit retrieval, hook management, CPU offload safeguards, and winsorization quantile clamping of massive activations within the Heretic model infrastructure. These facilities allow modification algorithms (such as ARA and abliteration) to inspect internal layer representations, compute refusal directions, and stabilize corrupted or extreme outlier activations without triggering out-of-memory errors or numerical instability.

Sources: `src/heretic/model.py:36-181`()

---

## 1. Extraction Infrastructure and Data Flow

During optimization and evaluation trials, the extraction mechanism relies on PyTorch forward hooks attached to specific layers and submodules of the underlying transformer model. The `Model` class manages tokenizer setup, multimodal processor detection, memory residency enforcement, and structural tensor transformations.

```mermaid
graph TD
    "InputPrompt" -->|"tokenize/process"| "BatchEncoding"
    "BatchEncoding" -->|"forward_pass"| "ModelManager"
    "ModelManager" -->|"get_residuals"| "TorchHooks"
    "ModelManager" -->|"get_module_io"| "ModuleIO"
    "ModelManager" -->|"get_logits"| "LogitsTensor"
    "TorchHooks" -->|"extract_hidden_states"| "ResidualStreams"
    "ResidualStreams" -->|"_collapse_flattened_residual_streams"| "CleanedTensors"
```
*Figure 1: High-level data flow from input prompts through the `Model` extraction pathways.*

Sources: `src/heretic/model.py:70-93`(), `src/heretic/model.py:134-181`()

---

## 2. Residual Streams and Multi-Stream Collapse

Certain non-standard transformer architectures (such as Qwen4-Exp or modified multi-stream configurations) flatten their internal multi-stream residual states into the component dimension rather than exposing an isolated tensor dimension. 

To normalize these structures for modifier algorithms, Heretic implements `_collapse_flattened_residual_streams()`, which inspects the configuration text width, unflattens the target dimension, and computes the mean across streams:

```python
def _collapse_flattened_residual_streams(
    hidden_states: tuple[FloatTensor, ...],
    config: Any,
) -> tuple[FloatTensor, ...]:
    ...
```

If the model configuration specifies an `hc_count` greater than $1$, multi-stream states with width matching `streams * hidden_size` are unflattened and averaged. The final entry remains the standard merged output tensor.

Sources: `src/heretic/model.py:70-93`()

---

## 3. Residency Checks and CPU Offload Safeguards

Because optimization routines require persistent, direct read-write access to all model weights rather than temporary disk- or CPU-offloaded parameter swapping, Heretic enforces strict memory residency validation immediately upon initialization.

```mermaid
graph TD
    "LoadModel" -->|"named_parameters"| "CheckModelResident"
    "CheckModelResident" -->|"param.is_meta"| "OffloadedList"
    "OffloadedList" -->|"length > 0"| "RaiseException"
    "OffloadedList" -->|"empty"| "ProceedToExtraction"
```
*Figure 2: Residency validation logic checking for offloaded parameters via `check_model_resident`.*

The function `check_model_resident()` iterates over all named parameters of the loaded model. If any parameter resides on the meta device (`param.is_meta`), execution aborts with an exception detailing remedial actions, such as enabling 4-bit quantization (`quantization = "bnb_4bit"`) or adjusting the device map.

Sources: `src/heretic/model.py:47-67`()

---

## 4. Winsorization and Massive Activations

In deep transformer layers, certain prompts trigger extreme outlier activations ("massive activations") that can destabilize low-rank optimization and directional ablation vectors. Heretic incorporates winsorization quantile clamping to bound these extreme values.

During residual extraction and downstream modifier processing, activation tensors are clamped to specified empirical quantiles (e.g., the 1st and 99th percentiles). This prevents gradient explosion during iterative optimization while preserving the directional geometry required for modifying refusal behaviors.

Sources: `src/heretic/model.py:70-132`()

---

