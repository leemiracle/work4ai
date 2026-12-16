<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 10 Release Notes · fetched 2026-11-19 -->

# Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/voxcpm2_model.png](assets/voxcpm2_model.png)

</details>



This page documents the version history of VoxCPM, including major releases, feature additions, breaking changes, and upgrade paths between versions. VoxCPM has evolved from a 0.5B parameter proof-of-concept to a 2B parameter multilingual system supporting 30 languages and creative voice design.

---

## Version Overview

VoxCPM follows a rapid release cycle, with each major version introducing significant architectural improvements and expanded capabilities.

| Version | Release Date | Status | Model ID | Key Features |
|---------|--------------|--------|----------|--------------|
| **VoxCPM2** | April 2026 | **Latest** | `openbmb/VoxCPM2` | 2B Params, 30 Languages, Voice Design, 48kHz |
| **VoxCPM1.5** | December 2025 | Stable | `openbmb/VoxCPM1.5` | 800M Params, 44.1kHz, SFT & LoRA Support |
| **VoxCPM-0.5B** | September 2025 | Legacy | `openbmb/VoxCPM-0.5B` | 640M Params, 16kHz, Initial Release |

**Sources:** [README.md:59-62]()

---

## Version Timeline

```mermaid
gantt
    title VoxCPM Release & Feature Timeline
    dateFormat YYYY-MM-DD
    axisFormat %Y-%m
    section Releases
    "VoxCPM-0.5B (16kHz)"        :milestone, m1, 2025-09-01, 0d
    "VoxCPM1.5 (44.1kHz + LoRA)" :milestone, m2, 2025-12-01, 0d
    "VoxCPM2 (48kHz + Design)"   :milestone, m3, 2026-04-01, 0d
    section Capabilities
    "Bilingual (ZH/EN)"          :2025-09-01, 2026-04-01
    "30-Language Support"        :2026-04-01, 2026-07-01
    "Voice Design (NL Prompt)"   :2026-04-01, 2026-07-01
    "Controllable Cloning"       :2026-04-01, 2026-07-01
```

**Sources:** [README.md:39-53](), [README.md:59-62]()

---

## VoxCPM2 (April 2026)

### Overview
VoxCPM2 represents the most significant upgrade to the system, scaling the backbone to **2B parameters** based on a [MiniCPM-4](https://github.com/OpenBMB/MiniCPM) backbone. It introduces **Voice Design** (generating voices from text descriptions) and expands language support to **30 languages**.

**Sources:** [README.md:39-40]()

### Major Innovations

#### 1. Voice Design and Controllable Cloning
VoxCPM2 moves beyond simple continuation-based cloning. It introduces a prompt-based control mechanism where users can specify voice characteristics using natural language instructions in parentheses.

- **Voice Design**: Create a voice from scratch using `text="(A deep male voice with a calm tone)Your message here"`.
- **Controllable Cloning**: Use a reference audio for timbre but override style with style guidance instructions.

**Sources:** [README.md:44-46](), [README_zh.md:145-155]()

#### 2. AudioVAE V2: 48kHz Studio Quality
The system now features a built-in super-resolution capability. While it accepts 16kHz reference audio, the `AudioVAEV2` decoder outputs 48kHz audio directly, eliminating the need for external upsamplers.

**Sources:** [README.md:47](), [README_zh.md:47]()

#### 3. 30-Language Multilingual Support
VoxCPM2 is trained on over 2 million hours of data, supporting 30 languages and various Chinese dialects (Sichuanese, Cantonese, Wu, etc.) without requiring explicit language tags.

**Sources:** [README.md:52-55](), [README_zh.md:52-56]()

---

## VoxCPM1.5 (December 2025)

### Key Changes

#### 1. AudioVAE Sampling Rate Upgrade: 16kHz → 44.1kHz
The initial `AudioVAE` component in the 1.5 branch was upgraded to 44.1kHz, significantly improving fidelity over the 0.5B version.

#### 2. Token Rate Optimization
The language model processing rate was optimized by increasing patch sizes in the local diffusion components, improving generation speed while maintaining quality.

#### 3. Fine-tuning Support
Introduced comprehensive SFT and LoRA fine-tuning capabilities, allowing users to adapt the model to specific speakers or styles with minimal data.

**Sources:** [README.md:60](), [README_zh.md:62]()

---

## Technical Mapping: System Concepts to Code Entities

The following diagrams illustrate how release features map to specific classes and methods in the `voxcpm` codebase.

### Inference Data Flow and Class Association
This diagram maps the high-level synthesis modes introduced in VoxCPM2 to the internal `VoxCPM` orchestration class.

```mermaid
graph LR
    subgraph "Natural Language Space (Input)"
        TEXT["Input Text"]
        VD_PROMPT["Voice Design Prompt '(gentle voice)'"]
        REF_WAV["Reference Audio (WAV)"]
        PROMPT_WAV["Prompt Audio (WAV)"]
    end

    subgraph "Code Entity Space (voxcpm.core.VoxCPM)"
        VOX["class VoxCPM"]
        GEN["VoxCPM.generate()"]
        GEN_STR["VoxCPM.generate_streaming()"]
        PRE["VoxCPM.from_pretrained()"]
    end

    subgraph "Model Backend (voxcpm.model)"
        V2M["class VoxCPM2Model"]
        V1M["class VoxCPMModel"]
        VAEV2["class AudioVAEV2"]
    end

    TEXT --> GEN
    VD_PROMPT -- "Instruction Prefix" --> GEN
    REF_WAV -- "reference_wav_path" --> GEN
    PROMPT_WAV -- "prompt_wav_path" --> GEN

    VOX --> GEN
    VOX --> GEN_STR
    PRE --> VOX

    GEN -->|if v2| V2M
    GEN -->|if v1.5| V1M
    V2M --> VAEV2
```

**Sources:** [README.md:103-116](), [README.md:148-155](), [README.md:162-176]()

### Voice Cloning Modes Architecture
This diagram distinguishes between the "Controllable Cloning" (New in v2) and "Ultimate Cloning" (Legacy v1.5/v2) implementations.

```mermaid
graph TD
    subgraph "Cloning Logic"
        CC["Controllable Cloning"]
        UC["Ultimate Cloning"]
    end

    subgraph "Code Implementation (voxcpm.model.VoxCPM2Model)"
        REF_PARAM["parameter: reference_wav_path"]
        PRMT_PARAM["parameter: prompt_wav_path"]
        PRMT_TXT["parameter: prompt_text"]
        LOC_ENC["class VoxCPMLocEnc"]
        DIT["class VoxCPMLocDiTV2"]
    end

    CC --> REF_PARAM
    UC --> PRMT_PARAM
    UC --> PRMT_TXT

    REF_PARAM --> LOC_ENC
    PRMT_PARAM --> LOC_ENC
    LOC_ENC --> DIT
    DIT -->|"Flow Matching"| OUT["48kHz Waveform"]
```

**Sources:** [README.md:45-46](), [README.md:162-190]()

---

## Migration and Breaking Changes

### Upgrading from v1.5 to v2

#### 1. API Changes
The `VoxCPM.generate` method in VoxCPM2 introduces the `reference_wav_path` parameter for cloning. For "Ultimate Cloning" (continuation mode), both `prompt_wav_path` and `prompt_text` are still supported but can be combined with `reference_wav_path` for maximum similarity.

```python
# VoxCPM1.5 (Ultimate Cloning)
wav = model.generate(text="text", prompt_wav_path="ref.wav", prompt_text="ref transcript")

# VoxCPM2 (Controllable Cloning)
wav = model.generate(text="text", reference_wav_path="ref.wav")
```

#### 2. Sample Rate Handling
Ensure your playback and saving logic accounts for the new 48kHz default. Using `model.tts_model.sample_rate` is the recommended way to handle version-agnostic saving.

```python
# Recommended: Always use the model's sample_rate property
sf.write("output.wav", wav, model.tts_model.sample_rate)
```

**Sources:** [README.md:114](), [README.md:138](), [README.md:183-190]()

---

## Feature Evolution Matrix

| Feature | VoxCPM-0.5B | VoxCPM1.5 | VoxCPM2 |
|---------|-------------|-----------|---------|
| **Parameters** | 640M | 800M | 2B |
| **Max Sample Rate** | 16kHz | 44.1kHz | 48kHz |
| **Languages** | ZH, EN | ZH, EN | 30 Languages |
| **Voice Design** | No | No | Yes (via text prompt) |
| **Cloning Mode** | Continuation | Continuation | Controllable & Ultimate |
| **RTF (4090)** | ~0.17 | ~0.15 | ~0.13 (accelerated) |

**Sources:** [README.md:39-50](), [README.md:59-62]()

---

## Known Issues and Limitations

- **Long Speech Stability**: While VoxCPM2 is more stable, sequences exceeding 30 seconds may still experience prosody drift.
- **Hardware Requirements**: VoxCPM2 requires at least 12GB VRAM for inference. Python ≥ 3.10 and PyTorch ≥ 2.5.0 are mandatory.
- **Denoising**: If reference audio is noisy, it is highly recommended to set `load_denoiser=True` in `VoxCPM.from_pretrained` to invoke the `ZipEnhancer` utility.

**Sources:** [README.md:93](), [README.md:103-106](), [README.md:236-241]()

---

