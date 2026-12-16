<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 6 Decoding and Inference · fetched 2026-11-19 -->

# Decoding and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/dataio/sampler.py](speechbrain/dataio/sampler.py)
- [speechbrain/dataio/wer.py](speechbrain/dataio/wer.py)
- [speechbrain/decoders/ctc.py](speechbrain/decoders/ctc.py)
- [speechbrain/decoders/seq2seq.py](speechbrain/decoders/seq2seq.py)
- [speechbrain/utils/logger.py](speechbrain/utils/logger.py)
- [speechbrain/utils/profiling.py](speechbrain/utils/profiling.py)
- [speechbrain/utils/superpowers.py](speechbrain/utils/superpowers.py)

</details>



Decoding algorithms and inference systems are responsible for converting neural network outputs (such as log-probabilities, logits, or continuous waveforms) into discrete predictions, transcriptions, classifications, or enhanced signals. This page provides a high-level overview of SpeechBrain's decoding and inference infrastructure.

As a parent page, this overview outlines the main subsystems. For deep technical details, implementations, and algorithmic specifics, refer to the child pages:
- [Seq2Seq Decoding Strategies](#6.1)
- [CTC and Transducer Decoding](#6.2)
- [Scorers and Rescorers](#6.3)
- [Pretrained Inference Interfaces](#6.4)

---

## Decoding and Inference Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputAudio["Input Audio / Features"] --> ModelExec["Neural Network Execution"]
    end

    subgraph "Code Entity Space"
        ModelExec --> S2SBase["speechbrain/decoders/seq2seq.py: S2SBaseSearcher"]
        ModelExec --> CTCBase["speechbrain/decoders/ctc.py: CTCPrefixScore"]
        ModelExec --> TransducerBase["speechbrain/decoders/transducer.py: TransducerBeamSearcher"]
        ModelExec --> InferenceBase["speechbrain/inference/interfaces.py: Pretrained"]
    end

    S2SBase --> Seq2SeqOut["Seq2Seq Predictions"]
    CTCBase --> CTCOut["CTC / Transducer Predictions"]
    TransducerBase --> CTCOut
    InferenceBase --> AppOut["Task-Specific Outputs (ASR, VAD, TTS, etc.)"]
```
Sources: [speechbrain/decoders/seq2seq.py:54-102](), [speechbrain/decoders/ctc.py:26-44](), [speechbrain/inference/()]()

---

## Seq2Seq Decoding Strategies

Sequence-to-Sequence (Seq2Seq) decoding handles autoregressive encoder-decoder architectures where target tokens are generated step-by-step conditioned on encoder hidden states and previously emitted tokens. 

The core abstraction is `S2SBaseSearcher`, which defines standard interfaces for forward steps, memory management, and hypothesis tracking [speechbrain/decoders/seq2seq.py:54-175](). Specialized subclasses implement greedy decoding and beam search variations optimized for architectures like Transformers, RNNs, and Whisper [speechbrain/decoders/seq2seq.py:176-1012]().

For details, see [Seq2Seq Decoding Strategies](#6.1).

Sources: [speechbrain/decoders/seq2seq.py:1-1012]()

---

## CTC and Transducer Decoding

For alignment-free or streaming speech recognition, SpeechBrain provides Connectionist Temporal Classification (CTC) and Recurrent Neural Network Transducer (RNN-T) decoders. 

CTC decoding supports greedy search, beam search, and prefix scoring via `CTCPrefixScore` to efficiently compute sequence log-probabilities [speechbrain/decoders/ctc.py:26-44](). Transducer models combine transcription and prediction networks through a joint network, supporting dedicated greedy and beam search algorithms with pruning strategies.

For details, see [CTC and Transducer Decoding](#6.2).

Sources: [speechbrain/decoders/ctc.py:1-1905](), [speechbrain/decoders/transducer.py:1-459]()

---

## Scorers and Rescorers

To enhance transcription accuracy, SpeechBrain provides a modular scorer and rescorer system for integrating external Language Models (LMs) during beam search or via n-best list rescoring. 

Utilities such as `ScorerBuilder` and `RescorerBuilder` handle the composition of acoustic scores with N-gram, RNN, or Transformer language model probabilities dynamically during decoding or as a post-processing step.

For details, see [Scorers and Rescorers](#6.3).

Sources: [speechbrain/decoders/seq2seq.py:638-1012]()

---

## Pretrained Inference Interfaces

The `speechbrain/inference` package provides ready-to-use Python interfaces for downstream deployment and inference. Built around the `Pretrained` base class, these modules automate model downloading from HuggingFace, configuration parsing, and input/output preprocessing.

Covered interfaces include automatic speech recognition (`EncoderDecoderASR`), voice activity detection (VAD), speaker identification, source separation, enhancement, text-to-speech (TTS), and audio classification.

For details, see [Pretrained Inference Interfaces](#6.4).

Sources: [speechbrain/inference/()]()

---

