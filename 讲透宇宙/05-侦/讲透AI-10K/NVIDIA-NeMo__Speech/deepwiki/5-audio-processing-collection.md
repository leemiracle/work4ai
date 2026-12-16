<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 5 Audio Processing Collection · fetched 2026-11-19 -->

# Audio Processing Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/one_logger.rst](docs/source/core/one_logger.rst)
- [nemo/collections/asr/one_logger.py](nemo/collections/asr/one_logger.py)
- [nemo/collections/asr/parts/mixins/diarization.py](nemo/collections/asr/parts/mixins/diarization.py)
- [nemo/collections/asr/parts/mixins/transcription.py](nemo/collections/asr/parts/mixins/transcription.py)
- [nemo/collections/audio/models/audio_to_audio.py](nemo/collections/audio/models/audio_to_audio.py)
- [nemo/collections/audio/one_logger.py](nemo/collections/audio/one_logger.py)
- [nemo/collections/speechlm2/data/datamodule.py](nemo/collections/speechlm2/data/datamodule.py)
- [nemo/collections/speechlm2/models/duplex_ear_tts.py](nemo/collections/speechlm2/models/duplex_ear_tts.py)
- [nemo/collections/speechlm2/models/duplex_s2s_model.py](nemo/collections/speechlm2/models/duplex_s2s_model.py)
- [nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py](nemo/collections/speechlm2/models/duplex_s2s_speech_decoder_model.py)
- [tests/collections/audio/test_audio_modules_transforms.py](tests/collections/audio/test_audio_modules_transforms.py)

</details>



The NeMo Audio collection provides a modular framework for speech enhancement and restoration tasks. It is designed to handle both single-channel and multi-channel audio signals, supporting a variety of generative and predictive modeling paradigms. The collection leverages the `AudioToAudioModel` base class to unify different enhancement strategies, ranging from traditional mask-based beamforming to modern score-based diffusion, Schrödinger bridge, and flow-matching models.

For a comprehensive breakdown of specific model architectures, see **[Audio Enhancement Models](#5.1)**. For details on datasets, Lhotse integration, and loss functions, see **[Audio Data and Losses](#5.2)**.

Sources: [nemo/collections/audio/models/audio_to_audio.py:46-68]()

---

## Core Abstractions

The collection is built upon the `AudioToAudioModel` [nemo/collections/audio/models/audio_to_audio.py:46]() class, which extends NeMo's `ModelPT`. This base class standardizes how audio batches are parsed—handling both dict-style Lhotse batches and tuple-style standard audio datasets [nemo/collections/audio/models/audio_to_audio.py:139-162]()—and provides a common interface for training and evaluation metrics using `AudioMetricWrapper` [nemo/collections/audio/models/audio_to_audio.py:126]().

Sources: [nemo/collections/audio/models/audio_to_audio.py:46-162]()

---

## System Architecture

The following diagrams illustrate the relationship between the core `AudioToAudioModel` and the specific architectural implementations used for speech enhancement, bridging conceptual enhancement paradigms to code entities.

### Audio Enhancement Model Hierarchy
```mermaid
graph TD
    "ModelPT" --> "AudioToAudioModel"
    "AudioToAudioModel" --> "EncMaskDecAudioToAudioModel"
    "AudioToAudioModel" --> "PredictiveAudioToAudioModel"
    "AudioToAudioModel" --> "ScoreBasedGenerativeAudioToAudioModel"
    "AudioToAudioModel" --> "SchroedingerBridgeAudioToAudioModel"
    "AudioToAudioModel" --> "FlowMatchingAudioToAudioModel"
    "AudioToAudioModel" --> "BNR2"

    subgraph "Mask-Based Modules"
        "EncMaskDecAudioToAudioModel" --> "MaskEstimatorRNN"
        "EncMaskDecAudioToAudioModel" --> "MaskBasedBeamformer"
        "EncMaskDecAudioToAudioModel" --> "MaskBasedDereverbWPE"
    end

    subgraph "Generative Components"
        "ScoreBasedGenerativeAudioToAudioModel" --> "SpectrogramNoiseConditionalScoreNetworkPlusPlus"
        "SchroedingerBridgeAudioToAudioModel" --> "SBSampler"
        "FlowMatchingAudioToAudioModel" --> "ConditionalFlowMatchingSampler"
    end
```
Sources: [nemo/collections/audio/models/audio_to_audio.py:46-48]()

### Generative Signal Flow (Schrödinger Bridge Example)
This diagram maps the natural language pipeline of generative audio restoration to concrete transformation modules and classes.

```mermaid
graph LR
    "Input_Audio" --> "AudioToSpectrogram"
    "AudioToSpectrogram" --> "SBNoiseSchedule"
    "SBNoiseSchedule" --> "SpectrogramNoiseConditionalScoreNetworkPlusPlus"
    "SpectrogramNoiseConditionalScoreNetworkPlusPlus" --> "SBSampler"
    "SBSampler" --> "SpectrogramToAudio"
    "SpectrogramToAudio" --> "Output_Audio"

    subgraph "Model Class"
        "SchroedingerBridgeAudioToAudioModel"
    end
```
Sources: [tests/collections/audio/test_audio_modules_transforms.py:23-58]()

---

## Enhancement Strategies

The audio collection supports multiple distinct enhancement and restoration methodologies:

* **Mask-Based Enhancement:** Implemented via `EncMaskDecAudioToAudioModel`, handling classic spectral masking, beamforming (MVDR), and dereverberation (WPE).
* **Predictive & Generative Models:** Encompasses direct predictive ConformerUNets, score-based diffusion models (SGMSE+), Schrödinger bridge models, and flow-matching formulations.
* **Maxine BNR:** NVIDIA's Maxine Background Noise Removal models (`BNR2`) utilizing convolutional-recurrent network blocks (`_Seasr`) for real-time noise suppression.

For detailed code-level documentation of these architectures, see **[Audio Enhancement Models](#5.1)**.

Sources: [nemo/collections/audio/models/audio_to_audio.py:46-60]()

---

## Data and Training Infrastructure

Training audio-to-audio models requires specialized data pipelines and loss configurations:
* **Data Loaders:** Integrates with Lhotse cutsets and dynamic batching through `get_lhotse_dataloader_from_config` alongside traditional manifest formats.
* **Loss Functions:** Utilizes time-domain metrics (`MSELoss`, `MAELoss`, `SI-SNR`) combined with frequency-domain STFT losses wrapped via `AudioMetricWrapper`.

For configuration schemas, dataset parsing rules, and loss definitions, see **[Audio Data and Losses](#5.2)**.

Sources: [nemo/collections/audio/models/audio_to_audio.py:58-135]()

---

## Child Pages
- **[Audio Enhancement Models](#5.1)**: Detailed coverage of `AudioToAudioModel` variants, including mask-based enhancement, predictive ConformerUNets, score-based diffusion, Schrödinger bridge, flow matching, and Maxine BNR.
- **[Audio Data and Losses](#5.2)**: Documentation on Lhotse integration for audio-to-audio tasks, manifest formats, dataset configurations, STFT/SI-SNR losses, and streaming predictive setups.

---

