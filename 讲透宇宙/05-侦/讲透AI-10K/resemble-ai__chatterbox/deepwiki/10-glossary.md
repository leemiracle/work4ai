<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/chatterbox · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chatterbox-Turbo.jpg](Chatterbox-Turbo.jpg)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/chatterbox/models/s3gen/flow.py](src/chatterbox/models/s3gen/flow.py)
- [src/chatterbox/models/t3/modules/t3_config.py](src/chatterbox/models/t3/modules/t3_config.py)
- [src/chatterbox/models/t3/t3.py](src/chatterbox/models/t3/t3.py)
- [src/chatterbox/mtl_tts.py](src/chatterbox/mtl_tts.py)
- [src/chatterbox/tts.py](src/chatterbox/tts.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used within the Chatterbox codebase. It serves as a reference for engineers to understand the mapping between high-level TTS concepts and their specific implementations.

## Core Architectural Components

The Chatterbox pipeline is divided into three primary stages: Text-to-Tokens (T3), Speech-to-Mel (S3Gen Flow), and Mel-to-Waveform (S3Gen Vocoder).

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **T3** | Token-to-Token model. A transformer-based backbone that predicts discrete speech tokens from text tokens. | [src/chatterbox/models/t3/t3.py:40-48]() |
| **S3Gen** | The generation suite that converts speech tokens into audio. It includes a flow-matching decoder and a vocoder. | [src/chatterbox/models/s3gen/s3gen.py:28-35]() |
| **VoiceEncoder** | An LSTM-based model used to extract speaker embeddings (d-vectors) from reference audio for zero-shot cloning. | [src/chatterbox/models/voice_encoder.py:113-120]() |
| **HiFTGenerator** | The neural vocoder component within S3Gen that synthesizes the final waveform from mel-spectrograms. | [src/chatterbox/models/s3gen/s3gen.py:13-13]() |

### System Flow: Natural Language to Code Entities
The following diagram illustrates how a user request flows through the system's primary classes.

**Pipeline Execution Flow**
```mermaid
graph TD
    User["User Text/Audio"] -->|ChatterboxTTS.generate| TTS["ChatterboxTTS Class"]
    TTS -->|EnTokenizer.encode| Tok["EnTokenizer"]
    TTS -->|VoiceEncoder.embeds_from_wavs| VE["VoiceEncoder"]
    Tok -->|text_tokens| T3["T3 Model (Transformer)"]
    VE -->|speaker_emb| T3
    T3 -->|speech_tokens| S3["S3Gen Class"]
    S3 -->|CausalMaskedDiffWithXvec| Flow["Flow Matching Decoder"]
    Flow -->|mel_spectrogram| Vocoder["HiFTGenerator"]
    Vocoder -->|Waveform| Output["Final Audio Output"]
```
*Sources: [src/chatterbox/tts.py:106-128](), [src/chatterbox/models/t3/t3.py:40-88](), [src/chatterbox/models/s3gen/s3gen.py:100-115]()*

## TTS Domain Terms

### Tokenization & Text Processing
*   **Speech Tokens**: Discrete representations of audio, specifically the indices produced by the `S3Tokenizer`. The T3 model predicts these tokens [src/chatterbox/models/t3/modules/t3_config.py:11-13]().
*   **Grapheme-to-Phoneme (G2P)**: While the base model uses character/grapheme tokens, the `MTLTokenizer` handles complex mappings for languages like Chinese (Cangjie) and Japanese (Hiragana) [src/chatterbox/mtl_tts.py:191-194]().
*   **Paralinguistic Tags**: Special tokens in the `ChatterboxTurboTTS` model that represent non-speech sounds like `[laugh]`, `[cough]`, or `[chuckle]` [README.md:17-17]().

### Model Conditioning
*   **CFG (Classifier-Free Guidance)**: A technique used during inference to balance adherence to the prompt vs. creativity. Controlled via `cfg_weight` [src/chatterbox/tts.py:216-216]().
*   **Exaggeration**: A conditioning parameter (mapped to `emotion_adv` in `T3Cond`) that scales the prosodic variance of the output [src/chatterbox/tts.py:204-204]().
*   **Zero-Shot Cloning**: The ability to mimic a voice from a previously unseen reference clip (typically 6-10 seconds) [src/chatterbox/tts.py:182-207]().

## Configuration and Hyperparameters

### T3 Model Constants
The `T3Config` class defines the structural constraints for the transformer backbone.

| Key | Description | Default (English) |
| :--- | :--- | :--- |
| `text_tokens_dict_size` | Vocabulary size for input text. | 704 [src/chatterbox/models/t3/modules/t3_config.py:5-5]() |
| `speech_tokens_dict_size`| Vocabulary size for output speech tokens. | 8194 [src/chatterbox/models/t3/modules/t3_config.py:13-13]() |
| `max_speech_tokens` | Maximum sequence length for audio generation. | 4096 [src/chatterbox/models/t3/modules/t3_config.py:14-14]() |
| `speaker_embed_size` | Dimension of the d-vector from `VoiceEncoder`. | 256 [src/chatterbox/models/t3/modules/t3_config.py:21-21]() |

### Audio Processing Constants
*   **S3_SR**: 16,000 Hz. The sample rate used for the `VoiceEncoder` and the `S3Tokenizer` [src/chatterbox/tts.py:186-186]().
*   **S3GEN_SR**: 22,050 Hz. The final output sample rate of the synthesized audio [src/chatterbox/tts.py:119-119]().
*   **ENC_COND_LEN**: The amount of reference audio (6 seconds) used for the `T3` prompt [src/chatterbox/tts.py:107-107]().
*   **DEC_COND_LEN**: The amount of reference audio (10 seconds) used for the `S3Gen` flow-matching prompt [src/chatterbox/tts.py:108-108]().

## Implementation Logic

**T3 Conditioning Structure**
The `T3Cond` class is the central data structure for providing context to the transformer.

```mermaid
classDiagram
    class T3Cond {
        +Tensor speaker_emb
        +Tensor clap_emb
        +Tensor cond_prompt_speech_tokens
        +Tensor cond_prompt_speech_emb
        +Tensor emotion_adv
    }
    T3CondEnc --|> T3Cond : Processes
    T3 --|> T3CondEnc : Uses for Forward Pass
```
*Sources: [src/chatterbox/models/t3/modules/cond_enc.py:1-20](), [src/chatterbox/models/t3/t3.py:93-101]()*

### Flow Matching Concepts
*   **Euler Solver**: The numerical integration method used to solve the Ordinary Differential Equation (ODE) during inference in the flow-matching decoder [src/chatterbox/models/s3gen/flow.py:58-58]().
*   **MeanFlow**: A specific inference variant used in the **Turbo** model to reduce the number of sampling steps (distillation) [src/chatterbox/models/s3gen/flow.py:143-143]().
*   **CausalMaskedDiffWithXvec**: The core decoder class that implements the conditional flow matching (CFM) logic, incorporating speaker x-vectors [src/chatterbox/models/s3gen/flow.py:43-43]().

## Code Pointer Reference Table

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `ChatterboxTTS` | `src/chatterbox/tts.py` | Top-level English TTS API. |
| `ChatterboxMultilingualTTS` | `src/chatterbox/mtl_tts.py` | Top-level Multilingual API (23+ languages). |
| `ChatterboxTurboTTS` | `src/chatterbox/tts_turbo.py` | Low-latency API for the 350M model. |
| `T3` | `src/chatterbox/models/t3/t3.py` | Main transformer model implementation. |
| `S3Gen` | `src/chatterbox/models/s3gen/s3gen.py` | Waveform generation orchestrator. |
| `punc_norm` | `src/chatterbox/tts.py` | Text normalization for punctuation and casing. |

*Sources: [src/chatterbox/tts.py:106-110](), [src/chatterbox/mtl_tts.py:135-140](), [src/chatterbox/models/t3/t3.py:40-45](), [src/chatterbox/models/s3gen/s3gen.py:28-30]()*