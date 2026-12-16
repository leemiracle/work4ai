<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 8 Examples & Demos · fetched 2026-11-25 -->

# Examples & Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio/paddleaudio/backends/common.py](audio/paddleaudio/backends/common.py)
- [audio/tests/features/base.py](audio/tests/features/base.py)
- [audio/tests/features/test_istft.py](audio/tests/features/test_istft.py)
- [audio/tests/features/test_log_melspectrogram.py](audio/tests/features/test_log_melspectrogram.py)
- [audio/tests/features/test_spectrogram.py](audio/tests/features/test_spectrogram.py)
- [audio/tests/features/test_stft.py](audio/tests/features/test_stft.py)
- [demos/audio_tagging/README.md](demos/audio_tagging/README.md)
- [demos/audio_tagging/README_cn.md](demos/audio_tagging/README_cn.md)
- [demos/automatic_video_subtitiles/README.md](demos/automatic_video_subtitiles/README.md)
- [demos/automatic_video_subtitiles/README_cn.md](demos/automatic_video_subtitiles/README_cn.md)
- [demos/metaverse/README.md](demos/metaverse/README.md)
- [demos/metaverse/README_cn.md](demos/metaverse/README_cn.md)
- [demos/metaverse/run.sh](demos/metaverse/run.sh)
- [demos/punctuation_restoration/README.md](demos/punctuation_restoration/README.md)
- [demos/punctuation_restoration/README_cn.md](demos/punctuation_restoration/README_cn.md)
- [demos/speech_recognition/README.md](demos/speech_recognition/README.md)
- [demos/speech_recognition/README_cn.md](demos/speech_recognition/README_cn.md)
- [demos/speech_translation/README.md](demos/speech_translation/README.md)
- [demos/speech_translation/README_cn.md](demos/speech_translation/README_cn.md)
- [demos/speech_web/README.md](demos/speech_web/README.md)
- [demos/speech_web/speech_server/src/ernie_sat.py](demos/speech_web/speech_server/src/ernie_sat.py)
- [demos/speech_web/speech_server/src/finetune.py](demos/speech_web/speech_server/src/finetune.py)
- [demos/speech_web/speech_server/src/ge2e_clone.py](demos/speech_web/speech_server/src/ge2e_clone.py)
- [demos/speech_web/speech_server/src/tdnn_clone.py](demos/speech_web/speech_server/src/tdnn_clone.py)
- [demos/speech_web/speech_server/src/util.py](demos/speech_web/speech_server/src/util.py)
- [demos/speech_web/speech_server/vc.py](demos/speech_web/speech_server/vc.py)
- [demos/speech_web/web_client/src/components/Experience.vue](demos/speech_web/web_client/src/components/Experience.vue)
- [demos/speech_web/web_client/src/components/SubMenu/ERNIE_SAT/ERNIE_SAT.vue](demos/speech_web/web_client/src/components/SubMenu/ERNIE_SAT/ERNIE_SAT.vue)
- [demos/speech_web/web_client/src/components/SubMenu/FineTune/FineTune.vue](demos/speech_web/web_client/src/components/SubMenu/FineTune/FineTune.vue)
- [demos/speech_web/web_client/src/components/SubMenu/VoiceClone/VoiceClone.vue](demos/speech_web/web_client/src/components/SubMenu/VoiceClone/VoiceClone.vue)
- [demos/story_talker/README.md](demos/story_talker/README.md)
- [demos/story_talker/README_cn.md](demos/story_talker/README_cn.md)
- [demos/story_talker/run.sh](demos/story_talker/run.sh)
- [demos/style_fs2/README.md](demos/style_fs2/README.md)
- [demos/style_fs2/README_cn.md](demos/style_fs2/README_cn.md)
- [demos/text_to_speech/README.md](demos/text_to_speech/README.md)
- [demos/text_to_speech/README_cn.md](demos/text_to_speech/README_cn.md)
- [docs/tutorial/asr/tutorial_deepspeech2.ipynb](docs/tutorial/asr/tutorial_deepspeech2.ipynb)
- [docs/tutorial/asr/tutorial_transformer.ipynb](docs/tutorial/asr/tutorial_transformer.ipynb)
- [docs/tutorial/cls/cls_tutorial.ipynb](docs/tutorial/cls/cls_tutorial.ipynb)
- [docs/tutorial/st/st_tutorial.ipynb](docs/tutorial/st/st_tutorial.ipynb)
- [docs/tutorial/tts/tts_tutorial.ipynb](docs/tutorial/tts/tts_tutorial.ipynb)
- [examples/tess/cls0/local/train.py](examples/tess/cls0/local/train.py)
- [paddlespeech/audio/backends/common.py](paddlespeech/audio/backends/common.py)
- [utils/compute-cmvn-stats.py](utils/compute-cmvn-stats.py)
- [utils/feat-to-shape.py](utils/feat-to-shape.py)

</details>



This page provides a high-level overview of the example applications and training configurations available in PaddleSpeech. These resources demonstrate how to use PaddleSpeech's capabilities for various speech AI tasks, ranging from basic CLI tools to advanced cross-modal applications like the Metaverse and Story Talker.

## Overview

PaddleSpeech includes two main categories of practical code:
1.  **Demos**: Ready-to-use applications (CLI, Web, Mobile) showcasing core functionality [demos/speech_recognition/README.md:2-8]().
2.  **Examples**: Training configurations and scripts for specific datasets (e.g., AISHELL, LibriSpeech) [demos/speech_web/README.md:19-27]().

### Bridge: Code Entities to Application Space
The following diagram maps high-level application features to the specific Python classes and server entry points that implement them.

```mermaid
graph TD
    subgraph "Application Layer"
        CLI["CLI Commands"]
        WebUI["Vue3 Web Client"]
        Notebooks["Jupyter Tutorials"]
    end

    subgraph "Logic & Execution Space"
        ASRExec["ASRExecutor"]
        TTSExec["TTSExecutor"]
        STExec["STExecutor"]
        CLSExec["CLSExecutor"]
        VC_Server["vc.py (Server)"]
        Main_Server["main.py (Server)"]
    end

    subgraph "Core Tasks"
        ASR["Speech Recognition"]
        TTS["Speech Synthesis"]
        ST["Speech Translation"]
        CLS["Audio Tagging"]
        VC["Voice Cloning"]
        SAT["ERNIE-SAT (Editing)"]
    end

    CLI --> ASRExec
    CLI --> TTSExec
    CLI --> STExec
    CLI --> CLSExec

    WebUI --> Main_Server
    WebUI --> VC_Server

    Main_Server --> ASRExec
    Main_Server --> TTSExec
    
    VC_Server --> VC
    VC_Server --> SAT

    ASRExec --> ASR
    TTSExec --> TTS
    STExec --> ST
    CLSExec --> CLS
```
Sources: [demos/speech_recognition/README.md:63-75](), [demos/text_to_speech/README_cn.md:128-135](), [demos/speech_web/README.md:10-27](), [demos/audio_tagging/README.md:60-70](), [demos/speech_translation/README.md:51-61]().

## Basic Speech Demos

Basic demos cover the essential building blocks of speech technology. These are accessible via the `paddlespeech` command-line tool or simple Python API calls.

*   **Automatic Speech Recognition (ASR)**: Transcribes audio files (WAV) into text. Supports Chinese, English, and Code-Switching models like `conformer_talcs` [demos/speech_recognition/README.md:24-33]().
*   **Text-to-Speech (TTS)**: Synthesizes speech from text using acoustic models (e.g., `FastSpeech2`) and vocoders (e.g., `HiFiGAN`) [demos/text_to_speech/README.md:18-23]().
*   **Audio Tagging (CLS)**: Labels audio clips with AudioSet tags (e.g., Cat, Music, Speech) using models like `panns_cnn14` [demos/audio_tagging/README.md:25-39]().
*   **Speech Translation (ST)**: Instantly translates spoken phrases into a second language using models like `fat_st_ted` [demos/speech_translation/README.md:3-7]().
*   **Punctuation Restoration**: A text-task demo often piped with ASR to add punctuation to raw transcriptions [demos/speech_recognition/README.md:32-33]().

For step-by-step guides on these core features, see **[Basic Speech Demos](#8.1)**.

## Advanced Demos & Deployment

Advanced demos showcase the integration of PaddleSpeech with other toolkits (like PaddleNLP and PaddleGAN) and deployment on specific hardware.

### Cross-Modal & Interactive Demos
*   **Metaverse**: Combines `TTS` with `PaddleGAN` to make a person in a static image "speak" with synchronized lip movements [demos/metaverse/README.md:4-10]().
*   **Story Talker**: Integrates `PaddleOCR` to read text from books and `PaddleSpeech` to synthesize the audio [docs/tutorial/tts/tts_tutorial.ipynb:9-12]().
*   **Speech Web App**: A full-stack demo using a **Vue3** frontend and a **FastAPI** backend (`main.py` or `vc.py`) supporting real-time ASR, voice cloning, and ERNIE-SAT speech editing [demos/speech_web/README.md:3-15]().

### Specialized Synthesis
*   **Style FastSpeech2**: Demonstrates fine-grained control over speech variables including `phoneme duration`, `energy`, and `pitch` to create "robot-style" or "child-style" timbres [demos/style_fs2/README.md:4-17]().
*   **Voice Cloning (VC)**: Implements one-shot synthesis using `GE2E` or `ECAPA-TDNN` speaker embeddings [demos/speech_web/README.md:18-20]().

### System Component Interaction
The following diagram illustrates how the Advanced Demos orchestrate multiple Paddle toolkits.

```mermaid
flowchart LR
    subgraph "Input Source"
        IMG["Image (Lamarr.png)"]
        TXT["Text (sentences.txt)"]
        BOOK["Book Photo"]
    end

    subgraph "Processing Engines"
        OCR["PaddleOCR"]
        TTS["PaddleSpeech TTS"]
        GAN["PaddleGAN (LipSync)"]
        NLP["PaddleNLP (Dialogue)"]
    end

    subgraph "Demo Output"
        MV["Metaverse Video"]
        ST["Story Audio"]
        WEB["Web Chatbot"]
    end

    IMG --> GAN
    TXT --> TTS
    TTS --> GAN
    GAN --> MV

    BOOK --> OCR
    OCR --> TTS
    TTS --> ST

    NLP --> TTS
    TTS --> WEB
```
Sources: [demos/metaverse/README.md:7-21](), [docs/tutorial/tts/tts_tutorial.ipynb:9-12](), [demos/speech_web/README.md:8-15]().

For details on advanced applications, mobile deployment, and C++ runtimes, see **[Advanced Demos & Mobile Deployment](#8.2)**.

## Pretrained Models List
Demos rely on a robust set of pretrained models hosted by PaddlePaddle.

| Task | Notable Models | Language Support |
| :--- | :--- | :--- |
| **ASR** | `conformer_wenetspeech`, `transformer_librispeech`, `conformer_talcs` | zh, en, zh_en [demos/speech_recognition/README.md:89-100]() |
| **TTS** | `fastspeech2_csmsc`, `speedyspeech_csmsc`, `fastspeech2_mix`, `fastspeech2_canton` | zh, en, mix, canton [demos/text_to_speech/README.md:101-113]() |
| **Vocoder** | `pwgan_csmsc`, `hifigan_csmsc`, `mb_melgan_csmsc` | zh, en [demos/text_to_speech/README.md:109-112]() |
| **CLS** | `panns_cnn6`, `panns_cnn10`, `panns_cnn14` | N/A (AudioSet) [demos/audio_tagging/README.md:92-96]() |

Sources: [demos/speech_recognition/README.md:89-100](), [demos/text_to_speech/README.md:101-113](), [demos/audio_tagging/README.md:92-96]().

---

