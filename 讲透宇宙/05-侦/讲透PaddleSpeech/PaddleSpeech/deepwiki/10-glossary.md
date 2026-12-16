<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 10 Glossary · fetched 2026-11-25 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_cn.md](README_cn.md)
- [demos/speech_server/README.md](demos/speech_server/README.md)
- [demos/speech_server/README_cn.md](demos/speech_server/README_cn.md)
- [demos/speech_server/conf/application.yaml](demos/speech_server/conf/application.yaml)
- [demos/speech_server/conf/conformer_talcs_application.yaml](demos/speech_server/conf/conformer_talcs_application.yaml)
- [demos/streaming_asr_server/README.md](demos/streaming_asr_server/README.md)
- [demos/streaming_asr_server/README_cn.md](demos/streaming_asr_server/README_cn.md)
- [demos/streaming_tts_server/README.md](demos/streaming_tts_server/README.md)
- [demos/streaming_tts_server/README_cn.md](demos/streaming_tts_server/README_cn.md)
- [demos/streaming_tts_server/client.sh](demos/streaming_tts_server/client.sh)
- [demos/streaming_tts_server/conf/tts_online_application.yaml](demos/streaming_tts_server/conf/tts_online_application.yaml)
- [demos/streaming_tts_server/conf/tts_online_ws_application.yaml](demos/streaming_tts_server/conf/tts_online_ws_application.yaml)
- [demos/streaming_tts_server/server.sh](demos/streaming_tts_server/server.sh)
- [docs/source/asr/models_introduction.md](docs/source/asr/models_introduction.md)
- [docs/source/asr/quick_start.md](docs/source/asr/quick_start.md)
- [docs/source/install.md](docs/source/install.md)
- [docs/source/install_cn.md](docs/source/install_cn.md)
- [docs/source/reference.md](docs/source/reference.md)
- [docs/source/released_model.md](docs/source/released_model.md)
- [docs/source/tts/models_introduction.md](docs/source/tts/models_introduction.md)
- [docs/source/tts/zh_text_frontend.md](docs/source/tts/zh_text_frontend.md)
- [docs/topic/ctc/ctc_loss_compare.ipynb](docs/topic/ctc/ctc_loss_compare.ipynb)
- [docs/topic/package_release/python_package_release.md](docs/topic/package_release/python_package_release.md)
- [examples/aishell/asr1/RESULTS.md](examples/aishell/asr1/RESULTS.md)
- [examples/canton/tts3/local/synthesize_e2e.sh](examples/canton/tts3/local/synthesize_e2e.sh)
- [paddlespeech/cli/__init__.py](paddlespeech/cli/__init__.py)
- [paddlespeech/cli/asr/infer.py](paddlespeech/cli/asr/infer.py)
- [paddlespeech/cli/base_commands.py](paddlespeech/cli/base_commands.py)
- [paddlespeech/cli/cls/infer.py](paddlespeech/cli/cls/infer.py)
- [paddlespeech/cli/entry.py](paddlespeech/cli/entry.py)
- [paddlespeech/cli/executor.py](paddlespeech/cli/executor.py)
- [paddlespeech/cli/kws/infer.py](paddlespeech/cli/kws/infer.py)
- [paddlespeech/cli/st/infer.py](paddlespeech/cli/st/infer.py)
- [paddlespeech/cli/text/infer.py](paddlespeech/cli/text/infer.py)
- [paddlespeech/cli/tts/infer.py](paddlespeech/cli/tts/infer.py)
- [paddlespeech/cli/utils.py](paddlespeech/cli/utils.py)
- [paddlespeech/resource/pretrained_models.py](paddlespeech/resource/pretrained_models.py)
- [paddlespeech/s2t/__init__.py](paddlespeech/s2t/__init__.py)
- [paddlespeech/s2t/decoders/beam_search/beam_search.py](paddlespeech/s2t/decoders/beam_search/beam_search.py)
- [paddlespeech/s2t/decoders/scorers/ctc.py](paddlespeech/s2t/decoders/scorers/ctc.py)
- [paddlespeech/s2t/exps/u2/bin/test_wav.py](paddlespeech/s2t/exps/u2/bin/test_wav.py)
- [paddlespeech/s2t/exps/u2/model.py](paddlespeech/s2t/exps/u2/model.py)
- [paddlespeech/s2t/models/u2/u2.py](paddlespeech/s2t/models/u2/u2.py)
- [paddlespeech/s2t/modules/attention.py](paddlespeech/s2t/modules/attention.py)
- [paddlespeech/s2t/modules/conformer_convolution.py](paddlespeech/s2t/modules/conformer_convolution.py)
- [paddlespeech/s2t/modules/decoder.py](paddlespeech/s2t/modules/decoder.py)
- [paddlespeech/s2t/modules/decoder_layer.py](paddlespeech/s2t/modules/decoder_layer.py)
- [paddlespeech/s2t/modules/embedding.py](paddlespeech/s2t/modules/embedding.py)
- [paddlespeech/s2t/modules/encoder.py](paddlespeech/s2t/modules/encoder.py)
- [paddlespeech/s2t/modules/encoder_layer.py](paddlespeech/s2t/modules/encoder_layer.py)
- [paddlespeech/s2t/modules/loss.py](paddlespeech/s2t/modules/loss.py)
- [paddlespeech/s2t/modules/mask.py](paddlespeech/s2t/modules/mask.py)
- [paddlespeech/s2t/modules/positionwise_feed_forward.py](paddlespeech/s2t/modules/positionwise_feed_forward.py)
- [paddlespeech/s2t/modules/subsampling.py](paddlespeech/s2t/modules/subsampling.py)
- [paddlespeech/s2t/utils/dynamic_import.py](paddlespeech/s2t/utils/dynamic_import.py)
- [paddlespeech/server/engine/asr/online/python/asr_engine.py](paddlespeech/server/engine/asr/online/python/asr_engine.py)
- [paddlespeech/server/engine/engine_warmup.py](paddlespeech/server/engine/engine_warmup.py)
- [paddlespeech/t2s/assets/__init__.py](paddlespeech/t2s/assets/__init__.py)
- [paddlespeech/t2s/exps/vits/__init__.py](paddlespeech/t2s/exps/vits/__init__.py)
- [paddlespeech/t2s/frontend/canton_frontend.py](paddlespeech/t2s/frontend/canton_frontend.py)
- [paddlespeech/t2s/frontend/en_frontend.py](paddlespeech/t2s/frontend/en_frontend.py)
- [paddlespeech/t2s/frontend/g2pw/__init__.py](paddlespeech/t2s/frontend/g2pw/__init__.py)
- [paddlespeech/t2s/frontend/g2pw/dataset.py](paddlespeech/t2s/frontend/g2pw/dataset.py)
- [paddlespeech/t2s/frontend/g2pw/onnx_api.py](paddlespeech/t2s/frontend/g2pw/onnx_api.py)
- [paddlespeech/t2s/frontend/g2pw/utils.py](paddlespeech/t2s/frontend/g2pw/utils.py)
- [paddlespeech/t2s/frontend/polyphonic.py](paddlespeech/t2s/frontend/polyphonic.py)
- [paddlespeech/t2s/frontend/polyphonic.yaml](paddlespeech/t2s/frontend/polyphonic.yaml)
- [paddlespeech/t2s/frontend/sing_frontend.py](paddlespeech/t2s/frontend/sing_frontend.py)
- [paddlespeech/t2s/frontend/ssml/__init__.py](paddlespeech/t2s/frontend/ssml/__init__.py)
- [paddlespeech/t2s/frontend/ssml/xml_processor.py](paddlespeech/t2s/frontend/ssml/xml_processor.py)
- [paddlespeech/t2s/frontend/tone_sandhi.py](paddlespeech/t2s/frontend/tone_sandhi.py)
- [paddlespeech/t2s/frontend/zh_frontend.py](paddlespeech/t2s/frontend/zh_frontend.py)
- [runtime/README.md](runtime/README.md)
- [runtime/tools/venv.sh](runtime/tools/venv.sh)
- [tests/unit/cli/test_cli.sh](tests/unit/cli/test_cli.sh)
- [tests/unit/doc/test_cli.md](tests/unit/doc/test_cli.md)
- [tools/extras/install_miniconda.sh](tools/extras/install_miniconda.sh)
- [tools/setup_anaconda.sh](tools/setup_anaconda.sh)

</details>



This page provides technical definitions, architectural context, and code pointers for terminology used throughout the PaddleSpeech codebase. It covers domain-specific jargon for Automatic Speech Recognition (ASR), Text-to-Speech (TTS), Speaker Verification, and Server infrastructure.

## Core System Concepts

### Executor
The fundamental unit of execution for CLI commands. Every task (ASR, TTS, etc.) implements an `Executor` class that inherits from `BaseExecutor`. It encapsulates model initialization, preprocessing, inference, and post-processing.
*   **Code Pointer:** `BaseExecutor` in [paddlespeech/cli/executor.py:32-32]()
*   **Key Implementations:** `ASRExecutor` [paddlespeech/cli/asr/infer.py:45-45](), `TTSExecutor` [paddlespeech/cli/tts/infer.py:64-64]()

### Task Resource
A management system that maps model tags (e.g., `conformer_wenetspeech-zh-16k`) to their respective download URLs, configuration files, and checkpoint paths.
*   **Code Pointer:** `CommonTaskResource` in [paddlespeech/resource/pretrained_models.py:1-30]()
*   **Configuration:** [paddlespeech/resource/pretrained_models.py:173-173]()

### Model Tag
A unique identifier string for pretrained models following the pattern `{model_name}_{dataset}-{lang}-{sample_rate}`.
*   **Example:** `conformer_online_wenetspeech-zh-16k` [paddlespeech/resource/pretrained_models.py:186-186]()

---

## ASR Terminology (Speech-to-Text)

### U2 (Unified Streaming and Non-streaming)
A hybrid model architecture that supports both streaming (chunk-based) and non-streaming (full utterance) speech recognition within a single model. It typically uses a Conformer/Transformer encoder and a Bi-Transformer decoder.
*   **Implementation:** `U2Model` in [paddlespeech/s2t/models/u2/u2.py:61-61]()
*   **Reference:** [paddlespeech/s2t/models/u2/u2.py:16-19]()

### Attention Rescoring
A decoding strategy used in U2 models where CTC generates N-best candidates, and the Attention-decoder calculates the score for these candidates to pick the best result.
*   **Logic:** `ASRExecutor._init_from_path` handles the `decode_method` parameter [paddlespeech/cli/asr/infer.py:138-138]()

### CTC (Connectionist Temporal Classification)
An algorithm used to train deep neural networks for sequence problems where the timing is variable. In PaddleSpeech, it often acts as a branch in hybrid models.
*   **Implementation:** `CTCDecoderBase` [paddlespeech/s2t/models/u2/u2.py:42-42]()
*   **Loss Calculation:** `self.ctc(encoder_out, ...)` in [paddlespeech/s2t/models/u2/u2.py:144-145]()

### CER/WER
Metrics for evaluating ASR performance.
*   **CER (Character Error Rate):** Used for character-based languages like Chinese.
*   **WER (Word Error Rate):** Used for word-based languages like English.
*   **Usage:** Cited in released model tables [docs/source/released_model.md:8-10]()

### Natural Language to ASR Code Mapping
The following diagram shows how a user's CLI request flows into the internal ASR code entities.

**ASR Execution Flow**
```mermaid
graph TD
    User["User Command: paddlespeech asr"] --> Executor["ASRExecutor (cli/asr/infer.py)"]
    Executor --> Resource["CommonTaskResource (resource/pretrained_models.py)"]
    Resource --> Model["U2Model (s2t/models/u2/u2.py)"]
    Model --> Encoder["ConformerEncoder (s2t/modules/encoder.py)"]
    Model --> Decoder["BiTransformerDecoder (s2t/modules/decoder.py)"]
    Model --> CTC["CTCDecoderBase (s2t/modules/ctc.py)"]
    Executor --> Featurizer["TextFeaturizer (s2t/frontend/featurizer/text_featurizer.py)"]
```
**Sources:** [paddlespeech/cli/asr/infer.py:45-185](), [paddlespeech/s2t/models/u2/u2.py:66-94]()

---

## TTS Terminology (Text-to-Speech)

### Acoustic Model (AM)
The component that transforms input text (phonemes) into acoustic features, typically a mel-spectrogram.
*   **Supported Models:** `FastSpeech2`, `SpeedySpeech`, `Tacotron2`.
*   **Code Pointer:** `get_am_inference` in [paddlespeech/cli/tts/infer.py:33-33]()

### Vocoder
The component that transforms acoustic features (mel-spectrograms) into audible waveforms.
*   **Supported Models:** `HiFiGAN`, `Parallel WaveGAN (PWGAN)`, `MB-MelGAN`.
*   **Code Pointer:** `get_voc_inference` in [paddlespeech/cli/tts/infer.py:36-36]()

### Frontend
The module responsible for text preprocessing, including Text Normalization (TN) and Grapheme-to-Phoneme (G2P) conversion.
*   **Code Pointer:** `get_frontend` in [paddlespeech/cli/tts/infer.py:34-34]()
*   **Chinese Implementation:** `ZhFrontend` [paddlespeech/t2s/frontend/zh_frontend.py:1-1]()

### TTS Pipeline Entity Mapping
This diagram bridges the conceptual TTS pipeline stages to specific classes and functions in the PaddleSpeech codebase.

**TTS Pipeline Code Association**
```mermaid
graph LR
    subgraph "Text Processing"
        Text["Input Text"] --> Frontend["get_frontend() (t2s/exps/syn_utils.py)"]
        Frontend --> G2P["G2PW (t2s/frontend/g2pw/onnx_api.py)"]
    end
    
    subgraph "Acoustic Modeling"
        G2P --> AM["get_am_inference() (t2s/exps/syn_utils.py)"]
        AM --> FS2["FastSpeech2 (t2s/models/fastspeech2)"]
    end
    
    subgraph "Waveform Synthesis"
        FS2 --> VOC["get_voc_inference() (t2s/exps/syn_utils.py)"]
        VOC --> PWG["PWGAN (t2s/models/parallel_wavegan)"]
    end
```
**Sources:** [paddlespeech/cli/tts/infer.py:200-220](), [paddlespeech/t2s/exps/syn_utils.py:33-37]()

---

## Server & Infrastructure

### Engine List
A configuration parameter in `application.yaml` that defines which speech tasks and engine types (python or inference) are enabled on the server.
*   **Format:** `<task>_<engine_type>` (e.g., `asr_python`, `tts_inference`).
*   **Code Pointer:** [demos/speech_server/README_cn.md:25-29]()

### Paddle Inference
The high-performance inference engine for PaddlePaddle models, used in "inference" type engines for lower latency.
*   **Context:** [demos/speech_server/README_cn.md:29-29]()

### RTF (Real-Time Factor)
A performance metric defined as the ratio of processing time to the duration of the audio processed.
*   **CLI Flag:** `--rtf` in [paddlespeech/cli/asr/infer.py:112-115]()

---

## Development & Training

### Accum Grad (Gradient Accumulation)
A technique to simulate a larger batch size by accumulating gradients over multiple steps before performing an optimizer update.
*   **Logic:** `(batch_index + 1) % train_conf.accum_grad == 0` in [paddlespeech/s2t/exps/u2/model.py:90-90]()

### AMP (Automatic Mixed Precision)
Speeds up training and reduces memory usage by using both FP16 and FP32 precision.
*   **Logic:** `paddle.amp.auto_cast` in [paddlespeech/s2t/exps/u2/model.py:57-58]()

### CMVN (Cepstral Mean and Variance Normalization)
A technique used to normalize acoustic features to improve robustness against channel distortion.
*   **Implementation:** `GlobalCMVN` [paddlespeech/s2t/models/u2/u2.py:41-41]()
*   **Loading:** `load_cmvn` [paddlespeech/s2t/models/u2/u2.py:39-39]()

### Sources:
*   [paddlespeech/cli/asr/infer.py:45-140]()
*   [paddlespeech/cli/tts/infer.py:32-61]()
*   [paddlespeech/s2t/models/u2/u2.py:16-154]()
*   [paddlespeech/s2t/exps/u2/model.py:47-113]()
*   [demos/speech_server/README_cn.md:23-32]()
*   [paddlespeech/resource/pretrained_models.py:32-37]()