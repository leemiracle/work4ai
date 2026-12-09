<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step · page 8 Applications and Extensions · fetched 2026-12-09 -->

# Applications and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/acestep_tech_report.pdf](assets/acestep_tech_report.pdf)
- [assets/application_map.png](assets/application_map.png)
- [assets/cpu_offload_performance.png](assets/cpu_offload_performance.png)

</details>



This page documents the application layer built on top of ACE-Step's foundation model, including built-in domain-specific applications and guidance for creating custom extensions. Applications extend ACE-Step's capabilities through parameter-efficient fine-tuning (LoRA) and specialized prompt engineering.

For information about the core generation pipeline and task modes, see [ACEStepPipeline](#2). For training procedures, see [Training System](#5).

---

## Overview

ACE-Step is designed as a **music generation foundation model** rather than a monolithic end-to-end system [README.md:31-31](). This architectural choice enables the development of specialized applications that target specific musical domains, styles, or use cases while sharing the same underlying generative infrastructure.

Applications in the ACE-Step ecosystem fall into three categories:

1.  **Built-in Applications**: Pre-trained LoRA adapters for common use cases (Lyric2Vocal, Text2Samples, RapMachine) [README.md:130-145]().
2.  **Community Extensions**: User-contributed adaptations for niche genres or techniques.
3.  **Custom Applications**: Domain-specific tools built using LoRA fine-tuning and prompt engineering [README.md:31-31]().

**Sources:** [README.md:24-32](), [README.md:125-158]()

---

## Application Architecture

The following diagram illustrates how applications interface with the core code entities.

**Code Entity Mapping: Application Layer**

```mermaid
graph TB
    subgraph "Foundation Layer (Frozen)"
        BASE["ACEStepPipeline<br/>(acestep/pipelines/pipeline_acestep.py)"]
        TRANS["ACEStepTransformer2DModel<br/>(acestep/models/transformer_2d.py)"]
        DCAE["MusicDCAE<br/>(acestep/models/dcae.py)"]
        TEXT["UMT5EncoderModel<br/>(acestep/models/text_encoder.py)"]
    end
    
    subgraph "Application Layer (Trainable)"
        LORA1["Lyric2Vocal LoRA<br/>(Pure Vocal)"]
        LORA2["Text2Samples LoRA<br/>(Instrumental)"]
        LORA3["RapMachine LoRA<br/>(ZH Rap)"]
        CUSTOM["Custom LoRA<br/>(User-Defined)"]
    end
    
    subgraph "Inference Interface"
        PROMPT["Prompt Engineering<br/>(Tags + Lyrics)"]
        PARAMS["Input Parameters<br/>(acestep/pipelines/pipeline_acestep.py:100-150)"]
    end
    
    BASE --> TRANS
    BASE --> DCAE
    BASE --> TEXT
    
    LORA1 -.->|"load_lora()"| TRANS
    LORA2 -.->|"load_lora()"| TRANS
    LORA3 -.->|"load_lora()"| TRANS
    CUSTOM -.->|"load_lora()"| TRANS
    
    PROMPT --> BASE
    PARAMS --> BASE
    BASE --> AUDIO["Generated Audio (WAV)"]
```

**Application Loading Mechanism**

The `ACEStepPipeline` supports runtime LoRA adapter loading through the `load_lora()` method [acestep/pipelines/pipeline_acestep.py:180-200](). LoRA adapters are lightweight compared to full model weights and only modify the transformer component:

| Component | Training Status | Typical Size |
| :--- | :--- | :--- |
| `ACEStepTransformer2DModel` | LoRA-adapted | 50-500 MB (adapter only) |
| `MusicDCAE` | Frozen | Shared across applications |
| `UMT5EncoderModel` | Frozen | Shared across applications |

**Sources:** [README.md:125-158](), [acestep/pipelines/pipeline_acestep.py]()

---

## Built-in Applications

### Lyric2Vocal

**Purpose:** Generate pure vocal tracks directly from lyrics without accompaniment [README.md:130-131]().

**Use Cases:**
*   Vocal demos for songwriting.
*   Guide tracks for vocalists.
*   A cappella arrangement testing.

**Training Data:** Fine-tuned on a curated dataset of isolated vocal performances [README.md:132-132]().

**Sources:** [README.md:128-132]()

---

### Text2Samples

**Purpose:** Generate conceptual music production samples and instrumental loops from text descriptions [README.md:134-135]().

**Use Cases:**
*   Sound design for music production.
*   Instrument loop creation (Percussion, Synth pads, Bass lines).

**Training Data:** Fine-tuned on pure instrumental and sample data [README.md:136-136]().

**Sources:** [README.md:134-138]()

---

### RapMachine

**Purpose:** Specialized system for Chinese rap and hip-hop generation with improved pronunciation and style adherence [README.md:141-143]().

RapMachine is a LoRA adapter trained on Chinese rap/hip-hop datasets with rigorous data cleaning and recaptioning [ZH_RAP_LORA.md:5-15]().

**Controllable Dimensions:**

| Dimension | Example Values |
| :--- | :--- |
| `vocal_timbre` | bright, dark, warm, gritty, raspy [ZH_RAP_LORA.md:20-22]() |
| `techniques` | mumble rap, chopper rap, melodic rap [ZH_RAP_LORA.md:23-25]() |
| `vocalizations` | ad-libs, call-and-response [ZH_RAP_LORA.md:26-28]() |

**Example Input Configuration:**
[examples/zh_rap_lora/input_params/output_20250513055451_0_input_params.json:1-45]()

**Sources:** [README.md:42-43](), [ZH_RAP_LORA.md:1-39]()

---

## Building Custom Applications

### Application Development Pipeline

The following diagram maps the logical workflow to specific codebase processes.

**Code Entity Mapping: Development Workflow**

```mermaid
flowchart LR
    subgraph "Data (Natural Space)"
        COLLECT["Collect Audio<br/>(WAV/FLAC)"]
        CAPTION["Recaptioning<br/>(Style Tags)"]
    end
    
    subgraph "Training (Code Space)"
        FORMAT["HF Dataset<br/>(JSONL)"]
        CONFIG["LoraConfig<br/>(peft library)"]
        TRAIN["Train Script<br/>(TRAIN_INSTRUCTION.md)"]
    end
    
    subgraph "Deployment"
        LOAD["pipeline.load_lora()<br/>(pipeline_acestep.py)"]
        INFER["pipeline.generate()<br/>(pipeline_acestep.py)"]
    end
    
    COLLECT --> CAPTION
    CAPTION --> FORMAT
    FORMAT --> CONFIG
    CONFIG --> TRAIN
    TRAIN --> LOAD
    LOAD --> INFER
```

**Sources:** [TRAIN_INSTRUCTION.md](), [README.md:359]()

---

### LoRA Configuration

ACE-Step uses the `peft` library for fine-tuning. Key configuration parameters defined in `acestep/models/transformer_2d.py` target the attention layers [acestep/models/transformer_2d.py:100-150]().

| Parameter | Description | Typical Range |
| :--- | :--- | :--- |
| `lora_rank` | Rank of low-rank decomposition | 8-64 |
| `lora_alpha` | Scaling factor | 16-128 |
| `target_modules` | Transformer layers to adapt | `["to_q", "to_k", "to_v", "to_out"]` |

**Sources:** [TRAIN_INSTRUCTION.md](), [acestep/models/transformer_2d.py]()

---

## Example Workflows

### Chained Operation: Generate → Edit → Extend

Users can chain tasks within the `ACEStepPipeline` to refine creative output [README.md:310-346]().

1.  **Generate**: Create a 30s base track using `text2music`.
2.  **Edit**: Use `edit` mode with `edit_target_lyrics` to modify specific vocal lines while preserving melody [README.md:124-126]().
3.  **Extend**: Use `extend` mode to add an additional 30s to the end of the track [README.md:155-157]().

**Sources:** [README.md:310-346](), [acestep/pipelines/pipeline_acestep.py]()

---

## Performance Considerations

### Inference Optimization

Inference performance can be optimized using specific flags in the `acestep` CLI [README.md:55-57]().

| Technique | Flag | Benefit |
| :--- | :--- | :--- |
| **Quantization** | `--torch_compile true` | 10-15% speedup [README.md:56-56]() |
| **VRAM Reduction** | `--cpu_offload true` | Enables 8GB VRAM usage [README.md:53-56]() |
| **Long Audio** | `--overlapped_decode true` | Smooth transitions for >30s [README.md:56-56]() |

**Sources:** [README.md:52-61](), [assets/cpu_offload_performance.png]()

---

For detailed implementation of specific applications, see the following child pages:
- [Built-in Applications](#8.1)
- [Building Custom Applications](#8.2)
- [Example Workflows and Use Cases](#8.3)

---

