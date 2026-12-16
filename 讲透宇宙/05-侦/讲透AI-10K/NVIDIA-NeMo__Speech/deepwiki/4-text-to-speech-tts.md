<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 4 Text-to-Speech (TTS) · fetched 2026-11-19 -->

# Text-to-Speech (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tts/easy_magpietts.py](examples/tts/easy_magpietts.py)
- [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py](nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py)
- [nemo/collections/tts/models/easy_magpietts.py](nemo/collections/tts/models/easy_magpietts.py)
- [nemo/collections/tts/models/easy_magpietts_cfg_distillation.py](nemo/collections/tts/models/easy_magpietts_cfg_distillation.py)
- [nemo/collections/tts/models/easy_magpietts_inference.py](nemo/collections/tts/models/easy_magpietts_inference.py)
- [nemo/collections/tts/models/easy_magpietts_preference_optimization.py](nemo/collections/tts/models/easy_magpietts_preference_optimization.py)
- [nemo/collections/tts/models/fastpitch.py](nemo/collections/tts/models/fastpitch.py)
- [nemo/collections/tts/modules/utmosv2.py](nemo/collections/tts/modules/utmosv2.py)
- [nemo/collections/tts/parts/utils/reward_asr.py](nemo/collections/tts/parts/utils/reward_asr.py)
- [scripts/tts/reward_asr_worker.py](scripts/tts/reward_asr_worker.py)
- [tests/collections/tts/data/test_magpietts_dataset_lhotse.py](tests/collections/tts/data/test_magpietts_dataset_lhotse.py)
- [tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh](tests/functional_tests/L2_TTS_Fast_dev_runs_EasyMagpietts_OnlinePO.sh)

</details>



## Purpose and Scope

The NeMo Text-to-Speech (TTS) collection provides a modular, production-ready framework for synthesizing natural-sounding speech from text. The system is organized into cascaded pipelines—comprising text analysis, acoustic models (spectrogram generators), and vocoders—as well as modern decoder-only and encoder-decoder autoregressive architectures like **MagpieTTS** and **EasyMagpieTTS** [nemo/collections/tts/models/easy_magpietts.py:109-116](). 

This page serves as a high-level parent overview of the TTS collection. For deep technical details, implementation specifics, and configuration schemas, refer to the child pages:
- [FastPitch Acoustic Model](#4.1)
- [MagpieTTS and EasyMagpieTTS Models](#4.2)
- [HifiGAN Vocoder and Audio Codec](#4.3)
- [TTS Tokenization, G2P and Datasets](#4.4)

---

## System Architecture Overview

The NeMo TTS pipeline bridges natural language text inputs to high-fidelity audio waveforms via intermediate linguistic representations, acoustic generators, and neural vocoders or audio codecs.

### From Text to Audio: Pipeline Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Text["RawTextString"]
        Tokens["TokenizedSequence"]
    end

    subgraph "Acoustic Modeling Space"
        G2P["EnglishG2p / setup_tokenizers"]
        AM["FastPitchModel / EasyMagpieTTSModel"]
        Spec["MelSpectrogram / AudioCodes"]
    end

    subgraph "Vocoding Space"
        VC["HifiGanModel / AudioCodecModel"]
        Audio["PCMAudioWaveform"]
    end

    Text -->|[nemo/collections/tts/models/fastpitch.py:90-97]()| G2P
    G2P -->|[nemo/collections/tts/models/fastpitch.py:115-119]()| Tokens
    Tokens -->|[nemo/collections/tts/models/easy_magpietts.py:109-116]()| AM
    AM -->|[nemo/collections/tts/models/base.py:29-30]()| Spec
    Spec -->|[nemo/collections/tts/models/hifigan.py:58-60]()| VC
    VC --> Audio
```
**Sources:** [nemo/collections/tts/models/base.py:29-30](), [nemo/collections/tts/models/easy_magpietts.py:109-116](), [nemo/collections/tts/models/fastpitch.py:90-119](), [nemo/collections/tts/models/hifigan.py:58-60]()

---

## Acoustic Models and LLM Synthesizers

The collection supports both traditional feed-forward parallel spectrogram generators and state-of-the-art autoregressive token-based models.

### FastPitch
`FastPitchModel` is a non-autoregressive feed-forward transformer that predicts fundamental frequency (pitch), duration, and energy to generate mel-spectrograms in parallel [nemo/collections/tts/models/fastpitch.py:85-86](). It supports alignment learning via `AlignmentEncoder` and `ForwardSumLoss` [nemo/collections/tts/models/fastpitch.py:99-144]().
* **For details, see [FastPitch Acoustic Model](#4.1)**.

### MagpieTTS and EasyMagpieTTS
`EasyMagpieTTSModel` and its variants (`EasyMagpieCFGDistillation`, `EasyMagpieTTSModelOnlinePO`) operate directly on discrete audio codebooks produced by `AudioCodecModel` [nemo/collections/tts/models/easy_magpietts.py:109-116](), [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-123](). They support multi-mode streaming, classifier-free guidance (CFG) distillation, and online preference optimization using group-relative policy optimization (GRPO / DR-GRPO) with configurable ASR rewards (`RewardASRRouter`) and subjective quality estimators (`UTMOSv2Calculator`) [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-157](), [nemo/collections/tts/modules/utmosv2.py:41-81]().
* **For details, see [MagpieTTS and EasyMagpieTTS Models](#4.2)**.

### Code Entity Mapping: Training Modes and Optimization
```mermaid
graph LR
    subgraph "Execution Config"
        Mode["EasyMagpieTTSModel / OnlinePO / CFGDistillation"]
    end

    subgraph "Core Modules"
        Inference["EasyMagpieTTSInferenceModel"]
        RewardRouter["RewardASRRouter"]
        UTMOS["UTMOSv2Calculator"]
    end

    subgraph "Optimization Execution"
        TrainStep["training_step / process_batch"]
        LossFn["CrossEntropyLoss / KLDivergenceLoss"]
    end

    Mode -->|[nemo/collections/tts/models/easy_magpietts.py:109-116]()| Inference
    Mode -->|[nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-157]()| RewardRouter
    Mode -->|[nemo/collections/tts/models/easy_magpietts.py:58-63]()| UTMOS
    Inference -->|[nemo/collections/tts/models/easy_magpietts.py:70-106]()| TrainStep
    TrainStep -->|[nemo/collections/tts/models/easy_magpietts.py:131-132]()| LossFn
```
**Sources:** [nemo/collections/tts/models/easy_magpietts.py:58-132](), [nemo/collections/tts/models/easy_magpietts_preference_optimization.py:112-157](), [nemo/collections/tts/modules/utmosv2.py:41-81]()

---

## Vocoders and Audio Codecs

Vocoders and audio codecs map intermediate spectral or discrete token representations back into high-fidelity temporal audio waveforms.

* **HiFi-GAN (`HifiGanModel`)**: GAN-based vocoder utilizing a generator combined with `MultiPeriodDiscriminator` (MPD) and `MultiScaleDiscriminator` (MSD) for robust adversarial training.
* **Audio Codec (`AudioCodecModel`)**: Encodes and decodes audio using residual vector quantization (RVQ), serving as the tokenization backbone for `MagpieTTS` models [nemo/collections/tts/models/easy_magpietts_inference.py:37-39]().
* **For details, see [HifiGAN Vocoder and Audio Codec](#4.3)**.

**Sources:** [nemo/collections/tts/models/easy_magpietts_inference.py:37-39]()

---

## Tokenization, G2P and Datasets

Text preprocessing, grapheme-to-phoneme conversion, and data loading pipelines are integrated across the collection to support multilingual corpora and multi-turn dialogues.

* **Tokenizers & G2P**: Supports character, IPA, and ARPABET tokenizers via `setup_tokenizers` and pluggable G2P models [nemo/collections/tts/data/text_to_speech_dataset_lhotse.py:36]().
* **Datasets**: Implements `TextToSpeechDataset` for acoustic models and Lhotse-backed dataset classes (`MagpieTTSLhotseDataset`, `MagpieTTSLhotseMultiturnDataset`) for single-turn and multi-turn conversational synthesis [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py:82-140]().
* **For details, see [TTS Tokenization, G2P and Datasets](#4.4)**.

**Sources:** [nemo/collections/tts/data/text_to_speech_dataset_lhotse.py:36](), [nemo/collections/tts/data/text_to_speech_dataset_lhotse_multiturn.py:82-140]()

---

## Child Pages
* [FastPitch Acoustic Model](#4.1) — Covers `FastPitchModel` architecture, `TemporalPredictor`, `AlignmentEncoder`, alignment learning losses, multi-speaker conditioning, and `AlignerModel`.
* [MagpieTTS and EasyMagpieTTS Models](#4.2) — Covers MagpieTTS models, encoder-decoder and decoder-only variants, training modes, streaming generation, CFG distillation, online preference optimization (GRPO/DR-GRPO) with ASR/UTMOSv2 rewards, and multi-turn Lhotse datasets.
  * [Magpie Inference, Evaluation and Comparison Reporting](#4.2.1) — Covers inference configuration, evaluation scripts, metrics (CER/WER, SSIM, UTMOSv2, FCD), and reporting pipelines.
  * [EasyMagpie vLLM-Omni Serving Tool](#4.2.2) — Covers the two-stage streaming TTS deployment stack and vLLM integration.
* [HifiGAN Vocoder and Audio Codec](#4.3) — Covers `HifiGanModel`, MPD/MSD discriminators, GAN training, `AudioCodecModel` with residual vector quantization, and codec losses.
* [TTS Tokenization, G2P and Datasets](#4.4) — Covers TTS tokenizers, G2P models, pronunciation dictionaries, `TextToSpeechDataset`, and language-specific dataset handling.

---

