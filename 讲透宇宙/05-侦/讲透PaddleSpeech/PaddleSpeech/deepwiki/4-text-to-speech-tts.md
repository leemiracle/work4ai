<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 4 Text-to-Speech (TTS) · fetched 2026-11-25 -->

# Text-to-Speech (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tts/quick_start.md](docs/source/tts/quick_start.md)
- [docs/source/tts/quick_start_cn.md](docs/source/tts/quick_start_cn.md)
- [examples/aishell3/README.md](examples/aishell3/README.md)
- [examples/aishell3/tts3/README.md](examples/aishell3/tts3/README.md)
- [examples/aishell3/vc0/README.md](examples/aishell3/vc0/README.md)
- [examples/aishell3/vc1/README.md](examples/aishell3/vc1/README.md)
- [examples/aishell3/vc2/README.md](examples/aishell3/vc2/README.md)
- [examples/aishell3/vc2/conf/default.yaml](examples/aishell3/vc2/conf/default.yaml)
- [examples/aishell3/vc2/local/preprocess.sh](examples/aishell3/vc2/local/preprocess.sh)
- [examples/aishell3/vc2/local/synthesize.sh](examples/aishell3/vc2/local/synthesize.sh)
- [examples/aishell3/vc2/local/train.sh](examples/aishell3/vc2/local/train.sh)
- [examples/aishell3/vc2/local/voice_cloning.sh](examples/aishell3/vc2/local/voice_cloning.sh)
- [examples/aishell3/vc2/path.sh](examples/aishell3/vc2/path.sh)
- [examples/aishell3/vc2/run.sh](examples/aishell3/vc2/run.sh)
- [examples/aishell3/voc1/README.md](examples/aishell3/voc1/README.md)
- [examples/csmsc/README.md](examples/csmsc/README.md)
- [examples/csmsc/tts2/README.md](examples/csmsc/tts2/README.md)
- [examples/csmsc/tts3/README.md](examples/csmsc/tts3/README.md)
- [examples/csmsc/tts3/README_cn.md](examples/csmsc/tts3/README_cn.md)
- [examples/csmsc/tts3/local/inference.sh](examples/csmsc/tts3/local/inference.sh)
- [examples/csmsc/voc1/README.md](examples/csmsc/voc1/README.md)
- [examples/csmsc/voc3/README.md](examples/csmsc/voc3/README.md)
- [examples/ljspeech/README.md](examples/ljspeech/README.md)
- [examples/ljspeech/tts0/README.md](examples/ljspeech/tts0/README.md)
- [examples/ljspeech/tts1/README.md](examples/ljspeech/tts1/README.md)
- [examples/ljspeech/tts3/README.md](examples/ljspeech/tts3/README.md)
- [examples/ljspeech/voc1/README.md](examples/ljspeech/voc1/README.md)
- [examples/vctk/README.md](examples/vctk/README.md)
- [examples/vctk/tts3/README.md](examples/vctk/tts3/README.md)
- [examples/vctk/voc1/README.md](examples/vctk/voc1/README.md)
- [paddlespeech/t2s/exps/inference.py](paddlespeech/t2s/exps/inference.py)
- [paddlespeech/t2s/exps/inference_streaming.py](paddlespeech/t2s/exps/inference_streaming.py)
- [paddlespeech/t2s/exps/ort_predict.py](paddlespeech/t2s/exps/ort_predict.py)
- [paddlespeech/t2s/exps/ort_predict_e2e.py](paddlespeech/t2s/exps/ort_predict_e2e.py)
- [paddlespeech/t2s/exps/ort_predict_streaming.py](paddlespeech/t2s/exps/ort_predict_streaming.py)
- [paddlespeech/t2s/exps/speedyspeech/train.py](paddlespeech/t2s/exps/speedyspeech/train.py)
- [paddlespeech/t2s/exps/syn_utils.py](paddlespeech/t2s/exps/syn_utils.py)
- [paddlespeech/t2s/exps/synthesize.py](paddlespeech/t2s/exps/synthesize.py)
- [paddlespeech/t2s/exps/synthesize_e2e.py](paddlespeech/t2s/exps/synthesize_e2e.py)
- [paddlespeech/t2s/exps/synthesize_streaming.py](paddlespeech/t2s/exps/synthesize_streaming.py)
- [paddlespeech/t2s/exps/voice_cloning.py](paddlespeech/t2s/exps/voice_cloning.py)

</details>



## Overview

PaddleSpeech provides a Text-to-Speech (TTS) system that converts input text into synthesized speech audio. The system implements a three-stage pipeline architecture and supports multiple languages (Chinese, English, Cantonese, mixed language), multi-speaker synthesis, and voice cloning capabilities.

Users can interact with the TTS system through:
- Command-line synthesis scripts ([paddlespeech/t2s/exps/synthesize_e2e.py]())
- Python API via executor classes
- HTTP/WebSocket server deployment
- Static inference and ONNX runtime ([paddlespeech/t2s/exps/inference.py](), [paddlespeech/t2s/exps/ort_predict_e2e.py]())

## Three-Stage Pipeline Architecture

The TTS pipeline consists of three sequential stages, each handled by specialized components:

**Pipeline: Text → Text Frontend → Acoustic Model → Vocoder → Audio**

```mermaid
graph LR
    InputText["Input Text<br/>(str)"] --> get_frontend["get_frontend()<br/>syn_utils.py:26"]
    get_frontend --> Frontend["Frontend Instance<br/>zh_frontend.Frontend<br/>en_frontend.English<br/>mix_frontend.MixFrontend"]
    Frontend --> PhoneIDs["Phone IDs<br/>(paddle.Tensor)"]
    PhoneIDs --> get_am_inference["get_am_inference()<br/>syn_utils.py:25"]
    get_am_inference --> AM["AM Inference<br/>FastSpeech2Inference<br/>SpeedySpeechInference<br/>Tacotron2Inference"]
    AM --> MelSpec["Mel Spectrogram<br/>(paddle.Tensor)"]
    MelSpec --> get_voc_inference["get_voc_inference()<br/>syn_utils.py:29"]
    get_voc_inference --> Vocoder["Vocoder Inference<br/>PWGInference<br/>HiFiGANInference<br/>MelGANInference"]
    Vocoder --> Waveform["Waveform<br/>(numpy.ndarray)"]
```

**Stage 1: Text Frontend** - Converts raw text to phoneme ID sequences. It handles normalization, G2P, and language-specific prosody rules. For details, see [Text Frontend](#4.2).

**Stage 2: Acoustic Model (AM)** - Generates mel spectrograms from phoneme sequences. Supported models include FastSpeech2, SpeedySpeech, and Tacotron2. For details, see [Acoustic Models & Vocoders](#4.1).

**Stage 3: Vocoder** - Converts mel spectrograms to audio waveforms. Supported vocoders include Parallel WaveGAN, HiFiGAN, and MB-MelGAN. For details, see [Acoustic Models & Vocoders](#4.1).

Sources:
- [paddlespeech/t2s/exps/synthesize_e2e.py:49-78]()
- [paddlespeech/t2s/exps/syn_utils.py:48-92]()
- [paddlespeech/t2s/exps/syn_utils.py:37-41]()

## Text Frontend

The text frontend converts raw text strings into phoneme ID sequences suitable for acoustic model input. Implementation is in `paddlespeech.t2s.frontend` with language-specific modules.

**Frontend Processing Flow (Chinese Example)**

```mermaid
graph TD
    RawText["Input: '你好世界'"] --> TextNormalizer["TextNormalizer<br/>zh_normalization.TextNormalizer"]
    TextNormalizer --> NormText["Normalized: '你好世界'"]
    NormText --> G2P["G2P Conversion<br/>pypinyin/g2pM/G2PWOnnxConverter"]
    G2P --> Pinyin["Pinyin: ni3 hao3 shi4 jie4"]
    Pinyin --> ToneSandhi["ToneSandhi.modified_tone()"]
    ToneSandhi --> Finals["Finals with tone: i3 ao3 i4 ie4"]
    Finals --> PhoneSplit["_get_phone_tone()"]
    PhoneSplit --> Phones["Phones: n i ao sh i j ie"]
    PhoneSplit --> Tones["Tones: 0 3 3 0 4 0 4"]
    Phones --> P2ID["_p2id()"]
    Tones --> T2ID["_t2id()"]
    P2ID --> PhoneIDs["Phone IDs: [249, 153, 100, ...]"]
    T2ID --> ToneIDs["Tone IDs: [0, 3, 3, 0, 4, 0, 4]"]
```

### Language-Specific Frontends

| Frontend Class | Language | G2P Method | Key Features |
|----------------|----------|------------|--------------|
| `Frontend` | Chinese (Mandarin) | pypinyin / g2pM / G2pW | Tone sandhi, erhua, polyphonic disambiguation |
| `English` | English | G2p_en | Phoneme vocabulary from CMU dict |
| `MixFrontend` | Chinese + English | Combines zh + en | Auto language detection via `split_by_lang()` |
| `CantonFrontend` | Cantonese | ToJyutping | Jyutping romanization system |
| `SingFrontend` | Singing (Chinese) | Custom | Note/duration/slur support for singing voice |

For more details on text preprocessing and SSML support, see [Text Frontend](#4.2).

Sources:
- [paddlespeech/t2s/exps/syn_utils.py:37-41]()
- [paddlespeech/t2s/exps/synthesize_e2e.py:50-55]()

## Acoustic Models & Vocoders

Acoustic models convert phoneme ID sequences to mel spectrograms (80-dim features), while Vocoders reconstruct the waveform from these features.

**Model Selection via `model_alias` Dictionary**

The `model_alias` dict ([paddlespeech/t2s/exps/syn_utils.py:48-92]()) maps model names to implementation classes:

| Model Name | Class | Type | Characteristics |
|------------|-------|------|-----------------|
| `fastspeech2` | `FastSpeech2` / `FastSpeech2Inference` | Non-autoregressive | Fast, stable, multi-speaker support |
| `speedyspeech` | `SpeedySpeech` / `SpeedySpeechInference` | Non-autoregressive | Lightweight, CNN-based, uses Tone IDs |
| `tacotron2` | `Tacotron2` / `Tacotron2Inference` | Autoregressive | Attention-based, sequential generation |
| `diffsinger` | `DiffSinger` / `DiffSingerInference` | Diffusion-based | Singing voice synthesis with note/duration control |
| `pwgan` | `PWGGenerator` / `PWGInference` | GAN | Fast waveform generation |
| `hifigan` | `HiFiGANGenerator` / `HiFiGANInference` | GAN | High-fidelity audio quality |

For details on architecture and specific use cases, see [Acoustic Models & Vocoders](#4.1).

Sources:
- [paddlespeech/t2s/exps/syn_utils.py:48-92]()
- [paddlespeech/t2s/exps/synthesize_e2e.py:146-177]()

## Multi-Speaker and Voice Cloning Support

PaddleSpeech TTS supports three speaker control modes:

**Speaker Control Modes**

```mermaid
graph TD
    PhoneIDs["phone_ids"] --> CheckDataset{"Check am_dataset"}
    CheckDataset -->|"single-speaker<br/>(csmsc, ljspeech)"| SingleMode["Single-Speaker Mode<br/>mel = am_inference(phone_ids)"]
    CheckDataset -->|"multi-speaker<br/>(aishell3, vctk, mix)"| MultiMode["Multi-Speaker Mode<br/>mel = am_inference(phone_ids, spk_id)"]
    CheckDataset -->|"voice_cloning=True"| CloneMode["Voice Cloning Mode<br/>mel = am_inference(phone_ids, spk_emb=spk_emb)"]
    
    SpkID["spk_id<br/>int (0 to N-1)"] --> MultiMode
    RefAudio["reference_audio.wav"] --> SpkEncoder["Speaker Encoder"]
    SpkEncoder --> SpkEmb["spk_emb<br/>Tensor"]
    SpkEmb --> CloneMode
```

### Multi-Speaker Mode
Multi-speaker models (e.g., trained on AISHELL-3 or VCTK) accept a `spk_id` to control voice characteristics.
```python
# Multi-speaker FastSpeech2 invocation
mel = am_inference(part_phone_ids, paddle.to_tensor([args.spk_id]))
```

### Voice Cloning
Voice cloning synthesizes speech in voices not seen during training by using speaker embeddings extracted from reference audio. This is typically enabled by setting `voice_cloning=True` in synthesis scripts.

Sources:
- [paddlespeech/t2s/exps/synthesize_e2e.py:147-165]()
- [paddlespeech/t2s/exps/synthesize.py:94-99]()
- [paddlespeech/t2s/exps/syn_utils.py:155-180]()

## TTS Synthesis Modes

PaddleSpeech supports multiple inference and deployment modes:

- **End-to-End Synthesis**: Using `synthesize_e2e.py` for direct text-to-wav generation.
- **Static Inference**: Using `inference.py` with Paddle Inference for optimized performance.
- **ONNX Runtime**: Using `ort_predict_e2e.py` for cross-platform deployment.
- **Streaming TTS**: Chunk-based synthesis for low-latency applications.

For details on synthesis modes and deployment (including Paddle-Lite), see [TTS Synthesis Modes](#4.3).

Sources:
- [paddlespeech/t2s/exps/inference.py:124-214]()
- [paddlespeech/t2s/exps/ort_predict_e2e.py:29-142]()
- [paddlespeech/t2s/exps/synthesize_e2e.py:81-94]()

## TTS Training & Examples

PaddleSpeech provides standardized training workflows across different datasets.

**Training Workflow Overview**
1. **Data Preprocessing**: Prepares normalized features (mel, pitch, energy) and `metadata.jsonl`.
2. **MFA Alignment**: Uses Montreal Forced Aligner to get phoneme durations.
3. **Model Training**: Standard training scripts (e.g., `local/train.sh`) calling `train.py`.
4. **Synthesis & Evaluation**: Generating audio from test sets or custom text.

**Supported Datasets**
- **CSMSC**: Mandarin single speaker.
- **AISHELL-3**: Mandarin multi-speaker (218 speakers).
- **LJSpeech**: English single speaker.
- **VCTK**: English multi-speaker (108 speakers).

For details on training configurations and fine-tuning on custom data, see [TTS Training & Examples](#4.4).

Sources:
- [examples/csmsc/tts3/README.md:13-61]()
- [examples/aishell3/tts3/README.md:15-59]()
- [examples/vctk/tts3/README.md:15-59]()
- [docs/source/tts/quick_start.md:3-7]()

---

