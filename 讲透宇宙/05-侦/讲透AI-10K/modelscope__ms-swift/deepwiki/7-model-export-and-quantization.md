<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 7 Model Export and Quantization · fetched 2026-11-19 -->

# Model Export and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Export-and-push.md](docs/source/Instruction/Export-and-push.md)
- [docs/source_en/Instruction/Export-and-push.md](docs/source_en/Instruction/Export-and-push.md)
- [examples/export/quantize/awq.sh](examples/export/quantize/awq.sh)
- [examples/export/quantize/gptq.sh](examples/export/quantize/gptq.sh)
- [examples/export/quantize/gptq_v2.sh](examples/export/quantize/gptq_v2.sh)
- [examples/export/quantize/mllm/awq.sh](examples/export/quantize/mllm/awq.sh)
- [examples/export/quantize/mllm/gptq.sh](examples/export/quantize/mllm/gptq.sh)
- [examples/export/quantize/moe/awq.sh](examples/export/quantize/moe/awq.sh)
- [swift/model/models/llava.py](swift/model/models/llava.py)
- [swift/model/models/valley.py](swift/model/models/valley.py)
- [swift/model/utils.py](swift/model/utils.py)
- [swift/pipelines/export/merge_lora.py](swift/pipelines/export/merge_lora.py)
- [swift/pipelines/export/quant.py](swift/pipelines/export/quant.py)
- [swift/template/templates/llava.py](swift/template/templates/llava.py)
- [swift/utils/tb_utils.py](swift/utils/tb_utils.py)
- [tests/export/test_gptq_save.py](tests/export/test_gptq_save.py)
- [tests/export/test_startlux_merge.py](tests/export/test_startlux_merge.py)
- [tests/test_decision_export.py](tests/test_decision_export.py)
- [tests/utils/test_tb_utils.py](tests/utils/test_tb_utils.py)

</details>



This page provides a high-level overview of model export, LoRA adapter merging, post-training quantization (PTQ), hub pushing, and format conversion capabilities in `ms-swift`. The `swift export` CLI command and its underlying modules unify these operations to prepare models for deployment, efficient inference, or continued training.

For detailed documentation, refer to the child pages:
- [LoRA Merging and Hub Push](#7.1)
- [Post-Training Quantization](#7.2)

---

## Overview of Export Capabilities

The export subsystem in `ms-swift` bridges training artifacts with serving engines and model registries. It handles adapter merging, quantization, model hub uploads, and cross-framework weight conversion.

**Export subsystem to code mapping**

```mermaid
flowchart TD
  CLI["swift export CLI"] -->|dispatches to| EA["ExportArguments\nswift/arguments"]
  EA -->|operates on| ME["prepare_model_template()\nswift/pipelines/utils.py"]
  ME -->|merges adapters| ML["merge_lora()\nswift/pipelines/export/merge_lora.py"]
  ME -->|quantizes model| QE["QuantEngine\nswift/pipelines/export/quant.py"]
  ME -->|converts weights| MC["convert_hf2mcore()\nswift/megatron/convert.py"]
```

Sources: [swift/arguments/base.py:1-50](), [swift/pipelines/export/merge_lora.py:28-82](), [swift/pipelines/export/quant.py:21-76](), [swift/megatron/convert.py:32-120]()

---

## 7.1 LoRA Merging and Hub Push

LoRA adapters trained via PEFT or `Swift` [swift/tuners/swift.py:1-50]() can be permanently folded into the base model weights using `merge_lora()` [swift/pipelines/export/merge_lora.py:28-82](). This produces a standalone model checkpoint compatible with standard inference engines and vLLM without requiring dynamic adapter loading overhead. Furthermore, `swift export` supports pushing trained checkpoints, merged models, or quantized weights directly to the ModelScope Hub or HuggingFace Hub using unified hub configuration arguments [docs/source_en/Instruction/Export-and-push.md:46-62]().

For detailed instructions on adapter merging semantics, Ollama/GGUF-style exports, hub pushing configurations, and Megatron format conversions, see [LoRA Merging and Hub Push](#7.1).

Sources: [swift/pipelines/export/merge_lora.py:28-82](), [docs/source_en/Instruction/Export-and-push.md:46-62]()

---

## 7.2 Post-Training Quantization

Post-training quantization (PTQ) reduces memory footprint and accelerates inference by casting weights to lower bit-widths. `ms-swift` implements a unified quantization pipeline via `QuantEngine` [swift/pipelines/export/quant.py:21-76]() supporting AWQ, GPTQ, BNB 4/8-bit, HQQ, FP8, and EntroPack. While AWQ and GPTQ require a calibration dataset (`--dataset`) to optimize quantization scaling factors [swift/pipelines/export/quant.py:90-135](), BNB and FP8 operate directly on uncalibrated weights [docs/source_en/Instruction/Export-and-push.md:7-10]().

For detailed configuration of calibration datasets, MoE/MLLM quantization scripts, and hardware constraints, see [Post-Training Quantization](#7.2).

Sources: [swift/pipelines/export/quant.py:21-135](), [docs/source_en/Instruction/Export-and-push.md:7-34]()

---

## Megatron Format Conversion Pipeline

In addition to HuggingFace checkpoints, `ms-swift` supports bidirectional conversion between HuggingFace format and Megatron Core (`mcore`) sharded checkpoints through `convert_hf2mcore()` and `convert_mcore2hf()` [swift/megatron/convert.py:32-120](). This allows models trained using Megatron parallelism (TP/PP/SP) to be exported to standard HuggingFace format or vice-versa using `GPTBridge` weight mapping utilities.

**Megatron conversion mapping**

```mermaid
flowchart LR
  subgraph "HuggingFace Space"
    HF["PreTrainedModel\nTransformers"]
  end
  subgraph "Conversion Bridge"
    GB["GPTBridge\nswift/megatron/bridge.py"]
  end
  subgraph "Megatron Space"
    MC["GPTModel\nMegatron Core"]
  end
  HF -->|convert_hf2mcore| GB
  GB -->|load_weights| MC
  MC -->|convert_mcore2hf| GB
  GB -->|save_weights| HF
```

Sources: [swift/megatron/convert.py:32-120](), [swift/megatron/arguments/export_args.py:13-68]()

---

