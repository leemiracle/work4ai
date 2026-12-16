<!-- source: DeepWiki mcp.deepwiki.com · repo ysharma3501/LuxTTS · page 6 Model Optimization and Export · fetched 2026-11-12 -->

# Model Optimization and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- zipvoice/bin/generate_averaged_model.py
- zipvoice/bin/onnx_export.py
- zipvoice/bin/tensorrt_export.py

</details>



This section covers post-training optimization techniques for deploying ZipVoice models in production environments. After training completes (see [Training](#5)), models can be optimized through checkpoint averaging, exported to cross-platform formats (ONNX), or accelerated for NVIDIA GPUs (TensorRT). For training configuration and checkpoint management during training, see [Checkpoint Management](#5.3). For using these optimized models at inference time, see [Command-Line Inference](#3.2).

## Overview

The optimization pipeline transforms trained PyTorch checkpoints into production-ready formats through three optional stages:

```mermaid
graph LR
    CKPT["Training Checkpoints<br/>epoch-N.pt"]
    AVG["generate_averaged_model.py<br/>Checkpoint Averaging"]
    SCALED["Averaged Model<br/>epoch-N-avg-M.pt"]
    
    ONNX["onnx_export.py<br/>ONNX Export"]
    ONNX_FILES["text_encoder.onnx<br/>fm_decoder.onnx<br/>*_int8.onnx"]
    
    TRT["tensorrt_export.py<br/>TensorRT Optimization"]
    TRT_FILE["fm_decoder.fp16.plan"]
    
    CKPT --> AVG
    AVG --> SCALED
    SCALED --> ONNX
    SCALED --> TRT
    ONNX --> ONNX_FILES
    TRT --> TRT_FILE
```

**Sources:** [zipvoice/bin/generate_averaged_model.py:1-230](), [zipvoice/bin/onnx_export.py:1-430](), [zipvoice/bin/tensorrt_export.py:1-383]()

### Optimization Stages Comparison

| Stage | Output Format | Target Platform | Speed Gain | Model Size | Use Case |
|-------|---------------|-----------------|------------|------------|----------|
| Checkpoint Averaging | PyTorch (.pt) | Any | Stability only | No change | Improve generalization |
| ONNX Export | ONNX (.onnx) | Cross-platform | ~1.2-1.5x | No change | CPU/non-NVIDIA GPU |
| ONNX INT8 Quantization | ONNX (.onnx) | Cross-platform | ~1.5-2x | ~4x smaller | Resource-constrained |
| TensorRT Export | TensorRT (.plan) | NVIDIA GPU | ~2-3x | Optimized | Production GPU inference |

**Sources:** [zipvoice/bin/onnx_export.py:403-419](), [zipvoice/bin/tensorrt_export.py:134-188]()

---

## Checkpoint Averaging

Checkpoint averaging improves model stability and generalization by averaging parameters from multiple consecutive training checkpoints. This technique reduces overfitting to individual checkpoint noise and often improves inference quality without retraining.

### Usage

```bash
python3 -m zipvoice.bin.generate_averaged_model \
    --epoch 11 \
    --avg 4 \
    --model-name zipvoice \
    --exp-dir exp/zipvoice
```

This averages checkpoints from epoch 7 (excluded) to epoch 11 (included), producing `epoch-11-avg-4.pt`.

**Sources:** [zipvoice/bin/generate_averaged_model.py:18-30]()

### Command-Line Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--epoch` | int | 11 | Final epoch checkpoint to include in averaging |
| `--avg` | int | 4 | Number of consecutive checkpoints to average |
| `--iter` | int | 0 | Use iteration checkpoints instead of epoch checkpoints (if > 0) |
| `--exp-dir` | str | exp/zipvoice | Experiment directory containing checkpoints |
| `--model-name` | str | zipvoice | Model architecture: `zipvoice`, `zipvoice_distill`, `zipvoice_dialog`, `zipvoice_dialog_stereo` |

**Sources:** [zipvoice/bin/generate_averaged_model.py:50-103]()

### Implementation Details

```mermaid
graph TB
    INPUT["Input Parameters<br/>epoch, avg, exp_dir"]
    FIND["find_checkpoints()<br/>Locate checkpoint files"]
    CKPTS["Checkpoint List<br/>epoch-7.pt to epoch-11.pt"]
    
    LOAD_CONFIG["Load model.json<br/>Load tokens.txt"]
    CREATE["Create Model Instance<br/>ZipVoice/ZipVoiceDistill/<br/>ZipVoiceDialog"]
    
    AVG_FUNC["average_checkpoints_with_averaged_model()<br/>Average state_dict parameters"]
    LOAD_STATE["model.load_state_dict()"]
    
    SAVE["torch.save()<br/>Save averaged model"]
    OUTPUT["epoch-11-avg-4.pt"]
    
    INPUT --> FIND
    FIND --> CKPTS
    CKPTS --> AVG_FUNC
    
    INPUT --> LOAD_CONFIG
    LOAD_CONFIG --> CREATE
    CREATE --> LOAD_STATE
    
    AVG_FUNC --> LOAD_STATE
    LOAD_STATE --> SAVE
    SAVE --> OUTPUT
```

**Sources:** [zipvoice/bin/generate_averaged_model.py:106-223]()

The script follows this workflow:

1. **Checkpoint Discovery** ([zipvoice/bin/generate_averaged_model.py:164-177]()): Uses `find_checkpoints()` to locate consecutive checkpoints in the experiment directory
2. **Model Initialization** ([zipvoice/bin/generate_averaged_model.py:114-162]()): Loads `model.json` configuration and creates model instance matching the specified architecture
3. **Parameter Averaging** ([zipvoice/bin/generate_averaged_model.py:184-210]()): Calls `average_checkpoints_with_averaged_model()` to compute element-wise mean of state dictionaries
4. **State Loading** ([zipvoice/bin/generate_averaged_model.py:184-210]()): Loads averaged parameters into model with `strict=True` validation
5. **Output Saving** ([zipvoice/bin/generate_averaged_model.py:211-217]()): Saves averaged model as `{"model": state_dict}`

### Averaging Algorithm

The averaging process operates on PyTorch state dictionaries, computing the element-wise mean across all parameters:

```
averaged_params[key] = mean(checkpoint_i[key] for i in range(start, end))
```

This is performed by the `average_checkpoints_with_averaged_model()` utility function imported from `zipvoice.utils.checkpoint`.

**Sources:** [zipvoice/bin/generate_averaged_model.py:43-46](), [zipvoice/bin/generate_averaged_model.py:184-210]()

### Supported Model Types

The script supports all four ZipVoice model variants by dynamically instantiating the correct class:

- **zipvoice**: Base model with 16-step inference ([zipvoice/bin/generate_averaged_model.py:141-145]())
- **zipvoice_distill**: Distilled model with 8-step inference ([zipvoice/bin/generate_averaged_model.py:146-150]())
- **zipvoice_dialog**: Mono dialog model ([zipvoice/bin/generate_averaged_model.py:151-155]())
- **zipvoice_dialog_stereo**: Stereo dialog model ([zipvoice/bin/generate_averaged_model.py:156-160]())

Each model type requires specific tokenizer configuration fields (e.g., dialog models need `spk_a_id` and `spk_b_id` tokens).

**Sources:** [zipvoice/bin/generate_averaged_model.py:39-41](), [zipvoice/bin/generate_averaged_model.py:117-131]()

---

## ONNX Export

ONNX (Open Neural Network Exchange) export enables cross-platform deployment on CPU, non-NVIDIA GPUs, and edge devices. The ZipVoice model is split into two separate ONNX models for efficient inference: a text encoder and a flow-matching decoder.

### Usage

```bash
python3 -m zipvoice.bin.onnx_export \
    --model-name zipvoice \
    --model-dir exp/zipvoice \
    --checkpoint-name epoch-11-avg-4.pt \
    --onnx-model-dir exp/zipvoice
```

This generates four ONNX files:
- `text_encoder.onnx` - Standard precision text encoder
- `fm_decoder.onnx` - Standard precision flow-matching decoder
- `text_encoder_int8.onnx` - INT8 quantized text encoder
- `fm_decoder_int8.onnx` - INT8 quantized flow-matching decoder

**Sources:** [zipvoice/bin/onnx_export.py:18-32]()

### Command-Line Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-name` | str | zipvoice | Model variant: `zipvoice` or `zipvoice_distill` |
| `--model-dir` | str | None | Directory containing checkpoint, model.json, tokens.txt |
| `--checkpoint-name` | str | model.pt | Checkpoint filename to export |
| `--onnx-model-dir` | str | exp | Output directory for ONNX models |

**Sources:** [zipvoice/bin/onnx_export.py:55-91]()

### Two-Stage Export Architecture

```mermaid
graph TB
    PYTORCH["PyTorch ZipVoice Model<br/>epoch-11-avg-4.pt"]
    
    subgraph "Model Components"
        EMBED["embed<br/>Token Embeddings"]
        TEXT_ENC["text_encoder<br/>Zipformer Blocks"]
        FM_DEC["fm_decoder<br/>Flow Matching Decoder"]
    end
    
    WRAP_TEXT["OnnxTextModel<br/>Wrapper Class"]
    WRAP_FM["OnnxFlowMatchingModel<br/>Wrapper Class"]
    
    EXPORT_TEXT["export_text_encoder()<br/>torch.onnx.export()"]
    EXPORT_FM["export_fm_decoder()<br/>torch.onnx.export()"]
    
    TEXT_ONNX["text_encoder.onnx<br/>Inputs: tokens, prompt_tokens,<br/>prompt_features_len, speed<br/>Outputs: text_condition"]
    FM_ONNX["fm_decoder.onnx<br/>Inputs: t, x, text_condition,<br/>speech_condition, guidance_scale<br/>Outputs: v"]
    
    PYTORCH --> EMBED
    PYTORCH --> TEXT_ENC
    PYTORCH --> FM_DEC
    
    EMBED --> WRAP_TEXT
    TEXT_ENC --> WRAP_TEXT
    FM_DEC --> WRAP_FM
    
    WRAP_TEXT --> EXPORT_TEXT
    WRAP_FM --> EXPORT_FM
    
    EXPORT_TEXT --> TEXT_ONNX
    EXPORT_FM --> FM_ONNX
```

**Sources:** [zipvoice/bin/onnx_export.py:112-217](), [zipvoice/bin/onnx_export.py:219-327]()

### Text Encoder Export

The `OnnxTextModel` wrapper extracts text encoding functionality from the full model:

**Class Definition** ([zipvoice/bin/onnx_export.py:112-118]()):
```python
class OnnxTextModel(nn.Module):
    def __init__(self, model: nn.Module):
        self.embed = model.embed
        self.text_encoder = model.text_encoder
        self.pad_id = model.pad_id
```

**Forward Pass Logic** ([zipvoice/bin/onnx_export.py:120-166]()):
1. Concatenates prompt tokens and target tokens
2. Adds padding token at the end
3. Runs through token embeddings and text encoder
4. Computes features length based on prompt duration and speed
5. Expands token embeddings to match target duration
6. Returns `text_condition` tensor

**Dynamic Axes** ([zipvoice/bin/onnx_export.py:249-253]()):
- `tokens`: Dynamic batch (N) and sequence length (T)
- `prompt_tokens`: Dynamic batch (N) and sequence length (T)
- `text_condition`: Dynamic batch (N) and sequence length (T)

**Sources:** [zipvoice/bin/onnx_export.py:112-267]()

### Flow-Matching Decoder Export

The `OnnxFlowMatchingModel` wrapper handles the denoising process:

**Class Definition** ([zipvoice/bin/onnx_export.py:169-177]()):
```python
class OnnxFlowMatchingModel(nn.Module):
    def __init__(self, model: nn.Module, distill: bool = False):
        self.distill = distill
        self.fm_decoder = model.fm_decoder
        self.model_func = getattr(model, "forward_fm_decoder")
        self.feat_dim = model.feat_dim
```

**Guidance Scale Implementation** ([zipvoice/bin/onnx_export.py:179-216]()):

For **non-distilled models** (ZipVoice):
- Doubles batch size for conditional and unconditional passes
- Computes classifier-free guidance manually: `v = (1 + scale) * cond - scale * uncond`
- Applies adaptive guidance based on timestep `t`

For **distilled models** (ZipVoice-Distill):
- Uses single-pass guidance built into the model
- Directly applies guidance scale parameter

**Dynamic Axes** ([zipvoice/bin/onnx_export.py:304-309]()):
- `x`, `text_condition`, `speech_condition`, `v`: Dynamic batch (N) and time (T)

**Sources:** [zipvoice/bin/onnx_export.py:169-327]()

### Scaling Conversion

Before export, all `ScaledLinear` and `ScaledConv1d` layers are converted to standard PyTorch layers:

```python
convert_scaled_to_non_scaled(model, inplace=True, is_onnx=True)
```

This function ([zipvoice/bin/onnx_export.py:380]()) replaces scaled operations with equivalent standard operations, ensuring ONNX compatibility. The `is_onnx=True` flag applies ONNX-specific transformations.

**Sources:** [zipvoice/bin/onnx_export.py:52](), [zipvoice/bin/onnx_export.py:380]()

### INT8 Quantization

After exporting FP32 ONNX models, the script automatically generates INT8 quantized versions:

**Quantization Process** ([zipvoice/bin/onnx_export.py:403-419]()):
```python
quantize_dynamic(
    model_input=text_encoder_file,
    model_output=text_encoder_int8_file,
    op_types_to_quantize=["MatMul"],
    weight_type=QuantType.QInt8,
)
```

**Benefits:**
- Reduces model size by ~4x
- Speeds up inference by ~1.5-2x on CPU
- Minimal quality degradation (typically < 1% MOS difference)

**Quantization Target:** Only `MatMul` operations are quantized, leaving other operations in FP32 for better accuracy-performance balance.

**Sources:** [zipvoice/bin/onnx_export.py:44](), [zipvoice/bin/onnx_export.py:403-419]()

### ONNX Metadata

Each exported ONNX model includes metadata for runtime configuration:

**Text Encoder Metadata** ([zipvoice/bin/onnx_export.py:256-264]()):
```python
meta_data = {
    "version": "1",
    "model_author": "k2-fsa",
    "comment": "ZipVoice text encoder",
    "use_espeak": "1",
    "use_pinyin": "1",
}
```

**FM Decoder Metadata** ([zipvoice/bin/onnx_export.py:312-323]()):
```python
meta_data = {
    "version": "1",
    "model_author": "k2-fsa",
    "comment": "ZipVoice flow-matching decoder",
    "feat_dim": "300",
    "sample_rate": "24000",
    "n_fft": "1024",
    "hop_length": "256",
    "window_length": "1024",
    "num_mels": "100",
}
```

Metadata is embedded using `onnx.ModelProto.metadata_props` ([zipvoice/bin/onnx_export.py:94-109]()).

**Sources:** [zipvoice/bin/onnx_export.py:94-109](), [zipvoice/bin/onnx_export.py:256-264](), [zipvoice/bin/onnx_export.py:312-323]()

### ONNX Inference Integration

The exported ONNX models are used by `infer_zipvoice_onnx.py` for cross-platform inference. See [ONNX Runtime Inference](#3.2.3) for usage details.

**Sources:** [zipvoice/bin/onnx_export.py:1-430]()

---

## TensorRT Export

TensorRT optimization provides maximum inference speed on NVIDIA GPUs through kernel fusion, layer optimization, and precision calibration. The export targets the flow-matching decoder, which is the computational bottleneck during inference.

### Usage

```bash
python3 -m zipvoice.bin.tensorrt_export \
    --model-name zipvoice_distill \
    --model-dir models/zipvoice_distill \
    --checkpoint-name model.pt \
    --trt-engine-file-name fm_decoder.fp16.max_batch_4.plan \
    --tensorrt-model-dir models/zipvoice_distill_trt
```

This generates:
- `fm_decoder.onnx` - Intermediate ONNX file
- `fm_decoder.fp16.max_batch_4.plan` - Optimized TensorRT engine

**Sources:** [zipvoice/bin/tensorrt_export.py:19-34]()

### Command-Line Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-name` | str | zipvoice | Model variant: `zipvoice` or `zipvoice_distill` |
| `--model-dir` | str | None | Directory containing checkpoint, model.json, tokens.txt |
| `--checkpoint-name` | str | model.pt | Checkpoint filename to export |
| `--tensorrt-model-dir` | str | exp | Output directory for TensorRT engine |
| `--trt-engine-file-name` | str | None | Name for TensorRT engine file (.plan) |
| `--max-batch-size` | int | 4 | Maximum batch size for dynamic batching |

**Sources:** [zipvoice/bin/tensorrt_export.py:190-240]()

### TensorRT Optimization Pipeline

```mermaid
graph TB
    PYTORCH["PyTorch Checkpoint<br/>model.pt"]
    
    SCALE_CONV["convert_scaled_to_non_scaled()<br/>Replace ScaledLinear/ScaledConv1d"]
    
    ONNX_EXP["export_onnx_fm_decoder()<br/>Export to ONNX format"]
    ONNX_FILE["fm_decoder.onnx<br/>Intermediate ONNX"]
    
    TRT_BUILD["convert_onnx_to_trt()<br/>Build TensorRT Engine"]
    
    subgraph "TensorRT Optimization"
        PROFILE["Create Optimization Profile<br/>min/opt/max shapes"]
        FP16["Set FP16 Precision Flag"]
        FUSE["Kernel Fusion"]
        MEMORY["Memory Pool Configuration"]
    end
    
    TRT_ENGINE["fm_decoder.fp16.plan<br/>TensorRT Engine"]
    
    PYTORCH --> SCALE_CONV
    SCALE_CONV --> ONNX_EXP
    ONNX_EXP --> ONNX_FILE
    
    ONNX_FILE --> TRT_BUILD
    TRT_BUILD --> PROFILE
    PROFILE --> FP16
    FP16 --> FUSE
    FUSE --> MEMORY
    MEMORY --> TRT_ENGINE
```

**Sources:** [zipvoice/bin/tensorrt_export.py:300-374]()

### Dynamic Batch Configuration

TensorRT engines are built with dynamic shape profiles supporting variable batch sizes and sequence lengths:

**Shape Configuration** ([zipvoice/bin/tensorrt_export.py:112-131]()):
```python
def get_trt_kwargs_dynamic_batch(
    min_batch_size: int = 1,
    opt_batch_size: int = 2,
    max_batch_size: int = 4,
) -> Dict:
    feat_dim = 300
    min_seq_len = 100
    opt_seq_len = 200
    max_seq_len = 3000
    
    min_shape = [(min_batch_size, min_seq_len, feat_dim), ...]
    opt_shape = [(opt_batch_size, opt_seq_len, feat_dim), ...]
    max_shape = [(max_batch_size, max_seq_len, feat_dim), ...]
```

**Input Dimensions:**
- **Batch size:** 1 (min) → 2 (optimal) → 4 (max)
- **Sequence length:** 100 (min) → 200 (optimal) → 3000 (max)
- **Feature dimension:** 300 (fixed)

The optimizer uses the optimal shape for performance tuning while maintaining flexibility for smaller/larger inputs.

**Sources:** [zipvoice/bin/tensorrt_export.py:112-131]()

### TensorRT Engine Building

The `convert_onnx_to_trt()` function ([zipvoice/bin/tensorrt_export.py:134-188]()) performs the conversion:

**Build Process:**
1. **Parse ONNX:** Load intermediate ONNX model
2. **Create Builder:** Initialize TensorRT builder with explicit batch flag
3. **Configure Precision:** Enable FP16 mode for speed (2x faster than FP32)
4. **Set Dynamic Shapes:** Configure optimization profiles for min/opt/max shapes
5. **Build Engine:** Compile optimized engine with kernel fusion
6. **Serialize:** Save serialized engine to `.plan` file

**Precision Configuration** ([zipvoice/bin/tensorrt_export.py:154-155]()):
```python
if dtype == torch.float16:
    config.set_flag(trt.BuilderFlag.FP16)
```

**Data Type Handling** ([zipvoice/bin/tensorrt_export.py:167-181]()):
All input/output tensors are configured for FP16 precision to match the builder flag.

**Sources:** [zipvoice/bin/tensorrt_export.py:134-188]()

### ONNX Export for TensorRT

Unlike standard ONNX export, TensorRT requires a specialized ONNX format:

**FM Decoder Export** ([zipvoice/bin/tensorrt_export.py:242-298]()):
- Uses ONNX opset version 18 (higher than standard export's 13)
- Concatenates input tensors `[x, text_condition, speech_condition]` into single input
- Duplicates batch for conditional/unconditional inference
- Exports raw `fm_decoder` module without wrapper class

**Key Differences from Standard ONNX:**
1. **Input Packing:** Combines three separate inputs into one concatenated tensor
2. **Batch Duplication:** Prepares for classifier-free guidance
3. **No Guidance Wrapper:** TensorRT handles guidance at inference time
4. **Higher Opset:** Leverages newer ONNX operators for better optimization

**Sources:** [zipvoice/bin/tensorrt_export.py:242-298]()

### CompactRelPositionalEncoding Patch

TensorRT requires deterministic operations. The script monkey-patches `CompactRelPositionalEncoding.extend_pe` ([zipvoice/bin/tensorrt_export.py:57-109]()) to always recompute positional encodings instead of caching:

**Original Behavior:** Caches positional encodings in `self.pe` for reuse  
**Patched Behavior:** Recomputes encodings every forward pass for TensorRT compatibility

This change is applied at import time ([zipvoice/bin/tensorrt_export.py:109]()) before model loading.

**Sources:** [zipvoice/bin/tensorrt_export.py:54-109]()

### Performance Considerations

**Speed Gains:**
- FP16 TensorRT: ~2-3x faster than PyTorch FP32
- Kernel fusion reduces memory bandwidth
- Dynamic batching improves throughput for batch inference

**Memory:**
- Engine file size similar to PyTorch checkpoint
- Runtime memory depends on max batch size configuration

**Tradeoffs:**
- Engine is GPU-specific (must rebuild for different architectures)
- Build time: 5-15 minutes depending on hardware
- No CPU fallback (requires NVIDIA GPU)

**Sources:** [zipvoice/bin/tensorrt_export.py:1-383]()

---

## Optimization Selection Guide

### Decision Matrix

```mermaid
graph TD
    START["Trained PyTorch Model"]
    
    Q1{"Deployment<br/>Platform?"}
    Q2{"Optimize for<br/>Speed or Size?"}
    Q3{"NVIDIA<br/>GPU Available?"}
    Q4{"Need<br/>Quantization?"}
    
    AVG["Checkpoint Averaging<br/>generate_averaged_model.py"]
    ONNX_STD["ONNX Standard<br/>onnx_export.py"]
    ONNX_INT8["ONNX INT8<br/>onnx_export.py"]
    TRT["TensorRT<br/>tensorrt_export.py"]
    PYTORCH["PyTorch Direct<br/>No Export"]
    
    START --> AVG
    AVG --> Q1
    
    Q1 -->|"CPU or<br/>Non-NVIDIA"| Q2
    Q1 -->|"NVIDIA GPU"| Q3
    
    Q2 -->|"Speed"| ONNX_STD
    Q2 -->|"Size"| Q4
    
    Q3 -->|"Yes, Production"| TRT
    Q3 -->|"No or Development"| ONNX_STD
    
    Q4 -->|"Yes"| ONNX_INT8
    Q4 -->|"No"| ONNX_STD
    
    Q1 -->|"Research/Dev"| PYTORCH
```

**Sources:** [zipvoice/bin/generate_averaged_model.py:1-230](), [zipvoice/bin/onnx_export.py:1-430](), [zipvoice/bin/tensorrt_export.py:1-383]()

### Use Case Recommendations

| Scenario | Recommended Path | Reasoning |
|----------|------------------|-----------|
| Research & Development | Checkpoint Averaging → PyTorch | Fast iteration, full debugging support |
| Production CPU Deployment | Checkpoint Averaging → ONNX Standard | Cross-platform, good CPU performance |
| Mobile/Edge Devices | Checkpoint Averaging → ONNX INT8 | Small size, acceptable quality loss |
| Cloud NVIDIA GPU | Checkpoint Averaging → TensorRT | Maximum throughput, lowest latency |
| Multi-Cloud (GPU mix) | Checkpoint Averaging → ONNX Standard | Platform-agnostic, reasonable speed |
| Rapid Prototyping | Direct PyTorch Checkpoint | No export overhead, immediate testing |

**Sources:** [zipvoice/bin/generate_averaged_model.py:1-230](), [zipvoice/bin/onnx_export.py:1-430](), [zipvoice/bin/tensorrt_export.py:1-383]()

### Export Workflow Summary

**Complete Optimization Pipeline:**
```bash
# Step 1: Average checkpoints (always recommended)
python3 -m zipvoice.bin.generate_averaged_model \
    --epoch 11 --avg 4 \
    --model-name zipvoice_distill \
    --exp-dir exp/zipvoice_distill

# Step 2a: ONNX export (cross-platform)
python3 -m zipvoice.bin.onnx_export \
    --model-name zipvoice_distill \
    --model-dir exp/zipvoice_distill \
    --checkpoint-name epoch-11-avg-4.pt \
    --onnx-model-dir exp/zipvoice_distill_onnx

# Step 2b: TensorRT export (NVIDIA GPU)
python3 -m zipvoice.bin.tensorrt_export \
    --model-name zipvoice_distill \
    --model-dir exp/zipvoice_distill \
    --checkpoint-name epoch-11-avg-4.pt \
    --trt-engine-file-name fm_decoder.fp16.max_batch_4.plan \
    --tensorrt-model-dir exp/zipvoice_distill_trt
```

**Sources:** [zipvoice/bin/generate_averaged_model.py:22-26](), [zipvoice/bin/onnx_export.py:24-28](), [zipvoice/bin/tensorrt_export.py:25-30]()

---

