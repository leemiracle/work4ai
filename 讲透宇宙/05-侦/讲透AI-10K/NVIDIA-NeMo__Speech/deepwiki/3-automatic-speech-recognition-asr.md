<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 3 Automatic Speech Recognition (ASR) · fetched 2026-11-19 -->

# Automatic Speech Recognition (ASR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/asr/asr_ctc/speech_to_text_ctc_bpe.py](examples/asr/asr_ctc/speech_to_text_ctc_bpe.py)
- [examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml](examples/asr/conf/asr_streaming_inference/cache_aware_rnnt.yaml)
- [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py](nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py)
- [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py](nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py)
- [nemo/collections/asr/models/ctc_models.py](nemo/collections/asr/models/ctc_models.py)
- [nemo/collections/asr/modules/__init__.py](nemo/collections/asr/modules/__init__.py)
- [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py](nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py)
- [tests/collections/asr/inference/test_cache_aware_rnnt_state.py](tests/collections/asr/inference/test_cache_aware_rnnt_state.py)
- [tests/collections/asr/test_asr_ctcencdec_model.py](tests/collections/asr/test_asr_ctcencdec_model.py)
- [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py](tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py)
- [tests/collections/asr/test_asr_rnnt_encdec_model.py](tests/collections/asr/test_asr_rnnt_encdec_model.py)
- [tests/collections/asr/test_ctc_timestamp_artifact.py](tests/collections/asr/test_ctc_timestamp_artifact.py)

</details>



This page provides an architectural overview of the NeMo Automatic Speech Recognition (ASR) collection. The ASR collection offers comprehensive modular tools for end-to-end speech transcription, model fine-tuning, streaming inference, language model integration, and speaker/speech tasks. Built around core PyTorch Lightning abstractions, the collection centers on `ASRModel` [nemo/collections/asr/models/asr_model.py:1()]() and specialized mixins that govern transcription [nemo/collections/asr/parts/mixins/transcription.py:1()], adapters, and CTC/RNN-T auxiliary behaviors.

---

## ASR Model Families and Code Entities

The ASR collection supports several prominent decoding paradigms and model classes. Non-autoregressive models rely on Connectionist Temporal Classification (`EncDecCTCModel`) [nemo/collections/asr/models/ctc_models.py:50](), while autoregressive models utilize Recurrent Neural Network Transducers (`EncDecRNNTModel`) [tests/collections/asr/test_asr_rnnt_encdec_model.py:27](). Hybrid models combine both loss functions (`EncDecHybridRNNTCTCModel`), and multi-task models handle sequence-to-sequence translation and transcription (`EncDecMultiTaskModel`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_CTC[""CTC Transcription Model""]
        NS_RNNT[""RNN Transducer Model""]
        NS_Hybrid[""Hybrid CTC/RNN-T Model""]
        NS_AED[""Multitask AED Canary Model""]
    end

    subgraph "CodeEntitySpace"
        CE_CTC[""nemo.collections.asr.models.EncDecCTCModel""]
        CE_RNNT[""nemo.collections.asr.models.EncDecRNNTModel""]
        CE_Hybrid[""nemo.collections.asr.models.EncDecHybridRNNTCTCModel""]
        CE_MultiTask[""nemo.collections.asr.models.EncDecMultiTaskModel""]
    end

    NS_CTC --> CE_CTC
    NS_RNNT --> CE_RNNT
    NS_Hybrid --> CE_Hybrid
    NS_AED --> CE_MultiTask
```
Sources: [nemo/collections/asr/models/ctc_models.py:50](), [tests/collections/asr/test_asr_rnnt_encdec_model.py:27](), [tests/collections/asr/test_asr_hybrid_rnnt_ctc_model_char.py:25]()

For exhaustive details on all architectures, prompt-conditioned variants, and speaker label models, see [ASR Model Architectures](#3.1).

---

## Encoders and Subsampling Modules

Acoustic representations are extracted via highly optimized encoder backbones, including `ConformerEncoder`, `FastConformer`, and `StreamingTransformerEncoder` [nemo/collections/asr/modules/__init__.py:24](). These encoders feature dynamic chunked convolutions, sub-sampling layers, and multi-head attention mechanisms optimized for both offline and streaming environments.

For deeper technical specifications on Conformer/Transformer layers, FlexAttention, RoPE, and Triton-accelerated kernels, see [Conformer and Transformer Encoders](#3.2).

---

## Decoding Strategies and Loss Functions

NeMo implements robust decoding strategies and loss computations for both transducer and CTC models:
*   **RNN-T Decoding & Loss:** Managed by `BeamRNNTInfer` [nemo/collections/asr/parts/submodules/rnnt_beam_decoding.py:117](), supporting greedy decoding alongside advanced alignment-length synchronous decoding (ALSD, mAES, TSD, MALSD) and CUDA-graph accelerated paths.
*   **CTC Decoding & Loss:** Managed via `CTCDecoding` [nemo/collections/asr/parts/submodules/ctc_decoding.py:29](), supporting greedy expansion, beam search, KenLM/Flashlight integration, WFST decoding, and context biasing trees.

For comprehensive coverage of joint networks, beam algorithms, CUDA graphs, and Triton loss kernels, see [RNN-T Decoding and Loss](#3.3) and [CTC Decoding, Loss and Metrics](#3.4).

---

## Canary Multitask Model (AED)

The Attention-based Encoder-Decoder (AED) family is anchored by `EncDecMultiTaskModel`, which powers the Canary and Canary2 models [docs/source/asr/intro.rst:16](). These models accept complex prompt formats via `CanaryTokenizer` and `PromptFormatter` to perform speech recognition, punctuation restoration, and multi-language translation simultaneously.

For details on prompt structures, transformer generators, long-form chunking, and timestamp extraction, see [Canary Multitask Model (AED)](#3.5).

---

## Data Pipeline and Preprocessing

The ASR data pipeline ingests JSONL manifest files, feeding datasets such as `AudioToBPEDataset` [nemo/collections/asr/data/audio_to_text.py:186]() and Lhotse cutsets [nemo/collections/asr/data/audio_to_text_lhotse.py:26](). Input audio waveforms pass through `AudioToMelSpectrogramPreprocessor` [nemo/collections/asr/modules/audio_preprocessing.py:17]() followed by `SpectrogramAugmentation` (SpecAugment) and audio perturbation routines.

For complete coverage of manifest structures, WebDataset integration, and DALI pipelines, see [ASR Data Pipeline and Preprocessing](#3.6).

---

## Streaming ASR Inference and Processing Pipelines

Production streaming is driven by cache-aware inference components such as `CacheAwareRNNTPipeline` [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64]() and `CacheAwareRNNTBeamStreamingState` [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:76](). These systems manage encoder and decoder memory states across streaming audio chunks, handle endpointing (EndOfUtterance detection), apply per-stream context biasing, and integrate downstream Inverse Text Normalization (ITN) and Neural Machine Translation (NMT).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_Pipeline[""Cache-Aware Streaming Pipeline""]
        NS_State[""Beam Streaming State Management""]
        NS_Endpoint[""Endpointing and EOU Detection""]
    end

    subgraph "CodeEntitySpace"
        CE_Pipeline[""nemo.collections.asr.inference.pipelines.CacheAwareRNNTPipeline""]
        CE_State[""nemo.collections.asr.inference.streaming.state.CacheAwareRNNTBeamStreamingState""]
        CE_Endpoint[""nemo.collections.asr.inference.streaming.endpointing.RNNTGreedyEndpointing""]
    end

    NS_Pipeline --> CE_Pipeline
    NS_State --> CE_State
    NS_Endpoint --> CE_Endpoint
```
Sources: [nemo/collections/asr/inference/pipelines/cache_aware_rnnt_pipeline.py:64](), [nemo/collections/asr/inference/streaming/state/cache_aware_rnnt_state.py:76](), [nemo/collections/asr/inference/streaming/endpointing/greedy/greedy_rnnt_endpointing.py:31]()

For architectural details on streaming state, model wrappers, and voice agent integrations, see [Streaming ASR Inference](#3.7).

---

## Speaker Recognition, Diarization, and VAD

Beyond pure transcription, the ASR collection includes specialized modules for speaker and speech tasks:
*   **Speaker Tasks:** Speaker verification and embedding extraction using `EncDecSpeakerLabelModel` [nemo/collections/asr/models/label_models.py:30]() and `SpeakerDecoder` [nemo/collections/asr/modules/conv_asr.py:37](), alongside clustering and end-to-end SortFormer diarization pipelines.
*   **Classification & VAD:** Voice Activity Detection using MarbleNet (`EncDecClassificationModel`) [nemo/collections/asr/models/classification_models.py:19]() and frame-level VAD post-processing.

For details, see [Speaker Recognition and Diarization](#3.8) and [Speech Classification and VAD](#3.9).

---

## Inference, Evaluation, and Language Modeling

Offline transcription, evaluation scripts, and model deployment utilities are centralized around CLI drivers like `transcribe_speech.py`, parallel transcription scripts, RTFx measurement tools, N-gram language model shallow fusion, neural rescoring, and model export handlers (ONNX, TorchScript, TensorRT).

For implementation specifics, see [ASR Inference, Evaluation, and Language Modeling](#3.10).

---

