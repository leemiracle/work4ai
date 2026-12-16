<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page LoRA Configuration · fetched 2026-11-19 -->

# LoRA Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This document describes the LoRA (Low-Rank Adaptation) configuration system in the LTX-2 trainer, focusing on the `LoraConfig` class and target module selection strategies. LoRA configuration controls parameter-efficient fine-tuning by specifying which transformer modules receive adapter layers and with what capacity.

For general configuration system architecture, see [Configuration System](#5.3). For LoRA training implementation details, see [Video Generation Modes](#5.5.1). For memory optimization strategies that complement LoRA, see [Memory Optimization](#5.6).

---

## LoraConfig Class Structure

The `LoraConfig` class is a Pydantic model that defines all LoRA-specific parameters. It is embedded within the main `LtxTrainerConfig` and is only active when `training_mode: "lora"` is set in the model configuration [packages/ltx-trainer/src/ltx_trainer/config.py:32-34]().

**Configuration File Location:**

```mermaid
graph LR
    YAMLFile["YAML Config File<br/>(e.g., t2v_lora.yaml)"]
    LtxTrainerConfig["LtxTrainerConfig<br/>(packages/ltx-trainer/src/ltx_trainer/config.py)"]
    LoraConfig["LoraConfig<br/>(packages/ltx-trainer/src/ltx_trainer/config.py)"]
    
    YAMLFile -->|"parsed into"| LtxTrainerConfig
    LtxTrainerConfig -->|"contains"| LoraConfig
    
    LoraConfig -->|"rank: int"| Rank["Adapter Rank"]
    LoraConfig -->|"alpha: int"| Alpha["Scaling Factor"]
    LoraConfig -->|"dropout: float"| Dropout["Regularization"]
    LoraConfig -->|"target_modules: list[str]"| TargetModules["Module Patterns"]
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:8-12](), [packages/ltx-trainer/src/ltx_trainer/config.py:55-81]()

---

## Core LoRA Parameters

The LoRA configuration consists of four primary parameters that control adapter capacity and behavior:

| Parameter | Type | Typical Range | Description |
|-----------|------|---------------|-------------|
| `rank` | int | 8-128 | Number of low-rank dimensions in adapter matrices (A and B). Default: 64 [packages/ltx-trainer/src/ltx_trainer/config.py:58-62](). |
| `alpha` | int | Usually = rank | Alpha scaling factor for LoRA updates. Default: 64 [packages/ltx-trainer/src/ltx_trainer/config.py:64-68](). |
| `dropout` | float | 0.0-0.2 | Dropout probability for regularization during training. Default: 0.0 [packages/ltx-trainer/src/ltx_trainer/config.py:70-75](). |
| `target_modules` | list[str] | Module patterns | List of transformer module name patterns to apply LoRA adapters to [packages/ltx-trainer/src/ltx_trainer/config.py:77-80](). |

**Parameter Interactions:**

```mermaid
graph TB
    Rank["rank<br/>(Low-rank dimension)"]
    Alpha["alpha<br/>(Scaling factor)"]
    Dropout["dropout<br/>(Regularization)"]
    
    Rank -->|"Controls"| ParamCount["Trainable Parameter Count"]
    Rank -->|"Affects"| Capacity["Model Adaptation Capacity"]
    
    Alpha -->|"Scales"| Update["LoRA Update Magnitude"]
    Alpha -->|"Typical: alpha = rank"| Scaling["Standard Scaling: α/r = 1.0"]
    
    Dropout -->|"Prevents"| Overfit["Overfitting"]
    Dropout -->|"Typical: 0.0"| NoDropout["No Dropout (Common)"]
    
    ParamCount -->|"rank ↑"| MoreParams["More Parameters"]
    ParamCount -->|"rank ↓"| FewerParams["Fewer Parameters"]
    
    Capacity -->|"rank ↑"| HigherCap["Higher Capacity"]
    MemoryUse["GPU Memory Usage"]
    
    MoreParams --> MemoryUse
    HigherCap --> BetterAdapt["Better Adaptation<br/>(but slower, more memory)"]
```

**Memory vs. Capacity Tradeoff:**

- **Low Rank (16-32):** Minimal memory overhead, suitable for 32GB GPUs with aggressive optimizations [packages/ltx-trainer/docs/configuration-reference.md:42-43]().
- **Medium Rank (64):** Balanced capacity and memory, recommended for most use cases [packages/ltx-trainer/src/ltx_trainer/config.py:59]().
- **High Rank (128):** Maximum adaptation capacity, requires high VRAM for full-rank updates.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:92-97](), [packages/ltx-trainer/src/ltx_trainer/config.py:55-81]()

---

## Transformer Module Architecture

The LTX-2 transformer implements an asymmetric dual-stream architecture with separate processing paths for video and audio modalities, plus cross-modal attention modules for bidirectional information exchange.

### Module Hierarchy Diagram

```mermaid
graph TB
    subgraph TransformerBlock["BasicAVTransformerBlock<br/>(Repeated Blocks)"]
        subgraph VideoPath["Video Stream"]
            VidSelfAttn["attn1<br/>(Video Self-Attention)"]
            VidCrossAttn["attn2<br/>(Video-to-Text Cross-Attention)"]
            VidFFN["ff<br/>(Video Feed-Forward)"]
        end
        
        subgraph AudioPath["Audio Stream"]
            AudSelfAttn["audio_attn1<br/>(Audio Self-Attention)"]
            AudCrossAttn["audio_attn2<br/>(Audio-to-Text Cross-Attention)"]
            AudFFN["audio_ff<br/>(Audio Feed-Forward)"]
        end
        
        subgraph CrossModal["Bidirectional Cross-Modal Attention"]
            A2V["audio_to_video_attn<br/>(Audio → Video)"]
            V2A["video_to_audio_attn<br/>(Video → Audio)"]
        end
    end
    
    subgraph AttentionModule["Attention Module Structure<br/>(e.g., attn1, audio_attn1, etc.)"]
        ToQ["to_q<br/>(Query projection)"]
        ToK["to_k<br/>(Key projection)"]
        ToV["to_v<br/>(Value projection)"]
        ToOut["to_out.0<br/>(Output projection)"]
    end
    
    subgraph FFNModule["Feed-Forward Module Structure<br/>(ff, audio_ff)"]
        FFProj1["net.0.proj<br/>(First projection)"]
        FFProj2["net.2<br/>(Second projection)"]
    end
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:105-131](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]()

---

## Target Module Selection

The `target_modules` parameter accepts a list of string patterns. The trainer applies LoRA adapters to all modules whose names match any of the specified patterns [packages/ltx-trainer/docs/configuration-reference.md:97]().

### Module Pattern Reference

**Video-Only Modules:**

| Pattern | Description |
|---------|-------------|
| `attn1.to_k`, `attn1.to_q`, `attn1.to_v`, `attn1.to_out.0` | Video self-attention [packages/ltx-trainer/docs/configuration-reference.md:109](). |
| `attn2.to_k`, `attn2.to_q`, `attn2.to_v`, `attn2.to_out.0` | Video cross-attention (to text) [packages/ltx-trainer/docs/configuration-reference.md:110](). |
| `ff.net.0.proj`, `ff.net.2` | Video feed-forward network [packages/ltx-trainer/docs/configuration-reference.md:111](). |

**Audio-Only Modules:**

| Pattern | Description |
|---------|-------------|
| `audio_attn1.to_k`, `audio_attn1.to_q`, `audio_attn1.to_v`, `audio_attn1.to_out.0` | Audio self-attention [packages/ltx-trainer/docs/configuration-reference.md:117](). |
| `audio_attn2.to_k`, `audio_attn2.to_q`, `audio_attn2.to_v`, `audio_attn2.to_out.0` | Audio cross-attention (to text) [packages/ltx-trainer/docs/configuration-reference.md:118](). |
| `audio_ff.net.0.proj`, `audio_ff.net.2` | Audio feed-forward network [packages/ltx-trainer/docs/configuration-reference.md:119](). |

**Cross-Modal Attention Modules:**

| Pattern | Description |
|---------|-------------|
| `audio_to_video_attn.to_k`, `audio_to_video_attn.to_q`, `audio_to_video_attn.to_v`, `audio_to_video_attn.to_out.0` | Video attends to audio [packages/ltx-trainer/docs/configuration-reference.md:125](). |
| `video_to_audio_attn.to_k`, `video_to_audio_attn.to_q`, `video_to_audio_attn.to_v`, `video_to_audio_attn.to_out.0` | Audio attends to video [packages/ltx-trainer/docs/configuration-reference.md:126](). |

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:105-131](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]()

---

## Pattern Matching Behavior

The trainer uses substring matching. Shorter patterns match all variants across video, audio, and cross-modal branches.

### Pattern Matching Examples

```mermaid
graph TB
    Pattern1["Pattern: 'to_k'"]
    Pattern2["Pattern: 'attn1.to_k'"]
    Pattern3["Pattern: 'audio_attn1.to_k'"]
    
    Pattern1 -->|"Matches ALL"| All["• attn1.to_k<br/>• attn2.to_k<br/>• audio_attn1.to_k<br/>• audio_attn2.to_k<br/>• audio_to_video_attn.to_k<br/>• video_to_audio_attn.to_k"]
    
    Pattern2 -->|"Matches ONLY"| Video["• attn1.to_k<br/>(Video self-attention)"]
    
    Pattern3 -->|"Matches ONLY"| Audio["• audio_attn1.to_k<br/>(Audio self-attention)"]
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:105-131](), [packages/ltx-trainer/src/ltx_trainer/config.py:77-80]()

---

## Configuration Strategies

### Video-Only Training Configuration

For training without audio, target only the video attention layers [packages/ltx-trainer/docs/configuration-reference.md:105-111]():

```yaml
lora:
  target_modules:
    - "attn1.to_k"
    - "attn1.to_q"
    - "attn1.to_v"
    - "attn1.to_out.0"
    - "attn2.to_k"
    - "attn2.to_q"
    - "attn2.to_v"
    - "attn2.to_out.0"
```

### Audio-Video Joint Training Configuration

For joint audio-video generation, use short patterns to match all branches [packages/ltx-trainer/docs/configuration-reference.md:83-88]():

```yaml
lora:
  target_modules:
    - "to_k"
    - "to_q"
    - "to_v"
    - "to_out.0"
```

### Feed-Forward Network Inclusion

Including FFN layers often improves transformation quality in tasks like IC-LoRA [packages/ltx-trainer/docs/configuration-reference.md:111]():

```yaml
lora:
  target_modules:
    - "attn1.to_k"
    - "attn1.to_q"
    - "attn1.to_v"
    - "attn1.to_out.0"
    - "ff.net.0.proj"
    - "ff.net.2"
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:78-131](), [packages/ltx-trainer/src/ltx_trainer/config.py:77-80]()

---

## Interaction with Quantization

When using LoRA in combination with model quantization (e.g., `fp8-quanto`), certain modules are automatically excluded from quantization to preserve stability and compatibility with LoRA adapters. The `EXCLUDE_PATTERNS` in the quantization logic ensure that critical projection and embedding layers remain in high precision [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]().

| Excluded Module Type | Examples | Reason |
|----------------------|----------|--------|
| Input/Output Projections | `patchify_proj`, `proj_out` | Preserves latent space mapping fidelity [packages/ltx-trainer/src/ltx_trainer/quantization.py:24-27](). |
| Timestep Embeddings | `*adaln*`, `time_proj` | Sinusoidal embeddings require strict BF16/FP32 precision [packages/ltx-trainer/src/ltx_trainer/quantization.py:30-32](). |
| Normalization | `*norm*` | Norm layers are sensitive to low-bit quantization [packages/ltx-trainer/src/ltx_trainer/quantization.py:37](). |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]()

---

## Module Selection Decision Tree

```mermaid
graph TB
    Start["Configure LoRA<br/>Target Modules"]
    
    Q1{"Training with<br/>audio generation?"}
    Q3{"Limited VRAM<br/>(32GB or less)?"}
    Q4{"Need FFN<br/>adaptation?"}
    
    Config1["Video-Only Config<br/>(attn1, attn2 patterns)"]
    Config2["Audio-Video Config<br/>(short patterns like 'to_k')"]
    Config3["AV + FFN Config<br/>(Attention + ff.net patterns)"]
    Config4["Low-Memory Config<br/>(Rank 16 + Attention)"]
    
    Start --> Q1
    Q1 -->|"No"| Config1
    Q1 -->|"Yes"| Q3
    
    Q3 -->|"Yes"| Config4
    Q3 -->|"No"| Q4
    
    Q4 -->|"No"| Config2
    Q4 -->|"Yes"| Config3
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:105-131](), [packages/ltx-trainer/docs/configuration-reference.md:42-43]()

---

## Configuration File Examples

### Standard Text-to-Video LoRA
From `configs/t2v_lora.yaml` [packages/ltx-trainer/docs/configuration-reference.md:27]():
- `rank: 32`, `alpha: 32`
- `target_modules`: `["to_k", "to_q", "to_v", "to_out.0"]`

### IC-LoRA Video-to-Video
From `configs/v2v_ic_lora.yaml` [packages/ltx-trainer/docs/configuration-reference.md:29]():
- `rank: 32`, `alpha: 32`
- `target_modules`: Specific video attention and FFN modules.

### Low VRAM Audio-Video
From `configs/t2v_lora_low_vram.yaml` [packages/ltx-trainer/docs/configuration-reference.md:42]():
- Reduced LoRA rank (e.g., 16).
- Uses memory-efficient settings for 32GB GPUs.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:23-43](), [packages/ltx-trainer/src/ltx_trainer/config.py:55-81]()

---

