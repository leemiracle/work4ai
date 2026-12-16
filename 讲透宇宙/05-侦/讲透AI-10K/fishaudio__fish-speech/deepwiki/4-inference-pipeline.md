<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 4 Inference Pipeline · fetched 2026-11-19 -->

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/inference.md](docs/en/inference.md)
- [docs/zh/inference.md](docs/zh/inference.md)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [uv.lock](uv.lock)

</details>



This page provides an architectural overview of how text and reference audio are transformed into synthesized speech across Fish Speech's two flagship models: the S2-Pro three-stage token pipeline and the Drama 3 single-command generation engine. The system automatically detects model types via `config.json` at startup [docs/en/inference.md:3-3]().

For detailed command-line interface instructions, see [Running Inference](#4.1). For generation algorithms, sampling routines, and text chunking internals, see [Sampling, Chunking and Generation Internals](#4.2). For voice cloning and reference audio management, see [Inference Engine and Reference Audio](#4.3).

## System Architecture and Pipeline Overview

Fish Speech bridges natural language processing and neural audio codecs through two distinct generation paradigms. S2-Pro relies on a decoupled three-stage pipeline (reference VQ extraction, DualAR semantic token generation, and DAC audio decoding), whereas Drama 3 utilizes a unified single-pass FishOmni Mixture-of-Experts (MoE) backbone to produce final audio directly from text and prompt audio.

### Pipeline Architecture Bridge

The following diagram bridges natural language processing tasks to their corresponding execution modules in the codebase for both pipeline variants.

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TextIn["Text & Reference Audio Input"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TextIn --> S2Pro["S2-Pro Pipeline<br/>fish_speech/models/text2semantic/inference.py"]
        TextIn --> Drama3["Drama 3 Pipeline<br/>fish_speech/models/text2semantic/fish_omni/generate.py"]

        S2Pro --> DACEnc["VQ Extraction<br/>fish_speech/models/dac/inference.py"]
        S2Pro --> DualAR["Semantic Generation<br/>DualARTransformer"]
        DualAR --> DACDec["Audio Decoding<br/>modded_dac.py"]

        Drama3 --> OmniGen["FishOmniModel Generation<br/>FishOmniModel"]
    end
```

**Sources:** [docs/en/inference.md:14-72](), [fish_speech/models/text2semantic/inference.py:35-56]()

## 4.1 Running Inference

The command-line interface and API server provide unified entry points for both model families. S2-Pro requires a sequential execution of VQ extraction, semantic token generation, and audio decoding, while Drama 3 handles end-to-end generation in a single command [docs/en/inference.md:13-72](). 

Key configuration flags include `--compile` for kernel fusion (S2-Pro only), `--half` for FP16 precision on non-BF16 hardware, `--chunk_length` for S2-Pro stream splitting, `--single_chunk` for unified Drama 3 blocks, and multi-GPU device assignment via `--device` [docs/en/inference.md:39-74](). Environment variables such as `FISH_DRAMA3_FP8_EXPERTS` and `FISH_DRAMA3_CUDA_GRAPH` further tune execution performance for Drama 3 [docs/en/inference.md:189-190]().

For step-by-step CLI commands, server endpoints, request schemas, and flag definitions, see [Running Inference](#4.1).

**Sources:** [docs/en/inference.md:13-190]()

## 4.2 Sampling, Chunking and Generation Internals

At the core of the token generation loop are specialized autoregressive decoding routines, repetition-aware sampling (RAS), and intelligent text segmentation. Functions like `decode_one_token_ar()` handle per-step sequence advancement for the DualAR model, applying semantic logit biasing and fallback sampling temperatures to prevent looping [fish_speech/models/text2semantic/inference.py:132-183]().

For long-form generation, text is split by speaker boundaries and byte-budget batching via utilities in `chunking.py` before being processed through thread-safe worker queues [docs/en/inference.md:182-183](). 

For deep dives into `generate()`, `generate_long()`, Repetition Aware Sampling (RAS), and queue execution, see [Sampling, Chunking and Generation Internals](#4.2).

**Sources:** [fish_speech/models/text2semantic/inference.py:1-210](), [docs/en/inference.md:182-183]()

## 4.3 Inference Engine and Reference Audio

Voice cloning and multi-speaker synthesis are managed by the `fish_speech/inference_engine/` subsystem. This layer coordinates `TTSInferenceEngine`, reference audio loading (`reference_loader.py`), vector quantization management (`vq_manager.py`), and prosody control [docs/en/inference.md:131-142](). It processes 10–30 second reference audio samples to extract and cache speaker embeddings, enabling consistent zero-shot voice cloning across inference requests.

For complete details on reference caching, multi-speaker token assignment, and inline prosody tag interpretation, see [Inference Engine and Reference Audio](#4.3).

**Sources:** [docs/en/inference.md:131-142]()

---

