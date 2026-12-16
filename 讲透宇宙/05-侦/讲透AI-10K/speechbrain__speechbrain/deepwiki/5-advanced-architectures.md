<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 5 Advanced Architectures · fetched 2026-11-19 -->

# Advanced Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/lobes/models/ContextNet.py](speechbrain/lobes/models/ContextNet.py)
- [speechbrain/lobes/models/convolution.py](speechbrain/lobes/models/convolution.py)
- [speechbrain/lobes/models/transformer/Conformer.py](speechbrain/lobes/models/transformer/Conformer.py)
- [speechbrain/lobes/models/transformer/Transformer.py](speechbrain/lobes/models/transformer/Transformer.py)
- [speechbrain/lobes/models/transformer/TransformerASR.py](speechbrain/lobes/models/transformer/TransformerASR.py)
- [speechbrain/lobes/models/transformer/TransformerLM.py](speechbrain/lobes/models/transformer/TransformerLM.py)
- [speechbrain/lobes/models/transformer/TransformerSE.py](speechbrain/lobes/models/transformer/TransformerSE.py)
- [speechbrain/nnet/attention.py](speechbrain/nnet/attention.py)
- [speechbrain/nnet/complex_networks/c_RNN.py](speechbrain/nnet/complex_networks/c_RNN.py)
- [tests/unittests/test_transformer_src_tgt_masks.py](tests/unittests/test_transformer_src_tgt_masks.py)

</details>



## Purpose and Scope

This page serves as a high-level parent overview of sophisticated model architectures available in SpeechBrain for advanced speech tasks such as Automatic Speech Recognition (ASR), speech enhancement, speaker recognition, and generative modeling. These architectures integrate foundational building blocks into powerful composite systems, supporting flexible encoder-decoder configurations, attention mechanisms, streaming inference, and generative pipelines.

As a parent page, this document provides brief summaries of each architecture family. For deep technical details, configuration options, and implementation specifics, refer to the respective child pages:
- TransformerASR Framework: See [TransformerASR Framework](#5.1)
- Conformer and Variants: See [Conformer and Variants](#5.2)
- Streaming and Dynamic Chunk Training: See [Streaming and Dynamic Chunk Training](#5.3)
- CRDNN and Composite Architectures: See [CRDNN and Composite Architectures](#5.4)
- Generative Models: Diffusion, GANs and Vocoders: See [Generative Models: Diffusion, GANs and Vocoders](#5.5)

Sources:
- [speechbrain/lobes/models/transformer/Transformer.py:24-129]()
- [speechbrain/lobes/models/transformer/TransformerASR.py:169-210]()

---

## Architecture Ecosystem Overview

```mermaid
graph TB
    subgraph "Natural Language Space"
        TransASR["Transformer ASR System"]
        ConfArch["Conformer Architecture"]
        StreamTrain["Dynamic Chunk Streaming"]
        Composite["CRDNN & Composite Lobes"]
        Generative["Diffusion & GAN Vocoders"]
    end

    subgraph "Code Entity Space"
        TASR["TransformerASR<br/>speechbrain/lobes/models/transformer/TransformerASR.py:169"]
        CE["ConformerEncoder<br/>speechbrain/lobes/models/transformer/Conformer.py"]
        DC["DynChunkTrainConfig<br/>speechbrain/utils/dynamic_chunk_training.py"]
        CRDNNClass["CRDNN<br/>speechbrain/lobes/models/CRDNN.py:16"]
        GenMods["Generative/Vocoder Modules<br/>speechbrain/lobes/models/"]
    end

    TransASR --> TASR
    ConfArch --> CE
    StreamTrain --> DC
    Composite --> CRDNNClass
    Generative --> GenMods

    style TransASR fill:#f9f9f9
    style ConfArch fill:#f9f9f9
    style StreamTrain fill:#f9f9f9
    style Composite fill:#f9f9f9
    style Generative fill:#f9f9f9
```
**Diagram: Bridging Architecture Concepts to Code Entities**

Sources:
- [speechbrain/lobes/models/transformer/TransformerASR.py:169-210]()
- [speechbrain/lobes/models/CRDNN.py:16-50]()

---

## 5.1 TransformerASR Framework

The `TransformerASR` framework [speechbrain/lobes/models/transformer/TransformerASR.py:169]() builds upon `TransformerInterface` [speechbrain/lobes/models/transformer/Transformer.py:24]() to deliver sequence-to-sequence and hybrid encoder-decoder speech recognition models. It supports diverse attention mechanisms including standard multi-head attention (`regularMHA`), relative positional multi-head attention (`RelPosMHAXL`), and rotary embeddings (`RoPEMHA`).

For comprehensive documentation on encoder-decoder setups, attention options, and source/target masking functions like `make_transformer_src_tgt_masks` [speechbrain/lobes/models/transformer/TransformerASR.py:106](), see [TransformerASR Framework](#5.1).

Sources:
- [speechbrain/lobes/models/transformer/TransformerASR.py:106-210]()
- [speechbrain/lobes/models/transformer/Transformer.py:24-146]()

---

## 5.2 Conformer and Variants

The Conformer architecture combines self-attention with depthwise separable convolutions to capture both global context and local acoustic patterns. SpeechBrain implements `ConformerEncoder` and `ConvolutionModule` [speechbrain/lobes/models/transformer/Conformer.py:75](), alongside alternative parallel architectures like Branchformer and its Convolutional Spatial Gating Unit (`CSGU`) [speechbrain/lobes/models/convolution.py:22]().

For detailed breakdowns of Conformer layer stacks, convolution module normalization, and Branchformer integration, see [Conformer and Variants](#5.2).

Sources:
- [speechbrain/lobes/models/transformer/Conformer.py:75-150]()
- [speechbrain/lobes/models/convolution.py:22-60]()

---

## 5.3 Streaming and Dynamic Chunk Training

To support real-time and low-latency speech processing, SpeechBrain implements dynamic chunk training and inference strategies via `DynChunkTrainConfig` [speechbrain/utils/dynamic_chunk_training.py]() and streaming context classes [speechbrain/lobes/models/transformer/TransformerASR.py:32](). These utilities manage left context caching and chunk-wise attention masks to bridge the gap between offline training and online streaming execution.

For detailed guides on streaming configurations, chunk masking logic, and context state management, see [Streaming and Dynamic Chunk Training](#5.3).

Sources:
- [speechbrain/lobes/models/transformer/TransformerASR.py:32-104]()
- [speechbrain/lobes/models/transformer/Conformer.py:32-74]()

---

## 5.4 CRDNN and Composite Architectures

Composite architectures such as `CRDNN` [speechbrain/lobes/models/CRDNN.py:16]() sequentially chain Convolutional Neural Networks (CNN), Recurrent Neural Networks (RNN), and Deep Neural Networks (DNN) to handle acoustic feature extraction and sequence modeling efficiently. Additional composite models include `ContextNet` [speechbrain/lobes/models/ContextNet.py:19](), speaker embedding extractors (Xvector, ECAPA-TDNN), and ResNet-based lobes.

For complete descriptions of CRDNN blocks, pooling options, and composite acoustic models, see [CRDNN and Composite Architectures](#5.4).

Sources:
- [speechbrain/lobes/models/CRDNN.py:16-65]()
- [speechbrain/lobes/models/ContextNet.py:19-65]()

---

## 5.5 Generative Models: Diffusion, GANs and Vocoders

SpeechBrain supports advanced generative modeling tasks through UNet/diffusion modules, high-fidelity neural vocoders like HiFi-GAN and DiffWave, as well as GAN-based enhancement models such as MetricGAN and SEGAN. These modules generate high-quality waveforms from spectrograms or clean speech from noisy inputs.

For experiment structures, network layouts, and training recipes utilizing generative architectures, see [Generative Models: Diffusion, GANs and Vocoders](#5.5).

Sources:
- [speechbrain/lobes/models/transformer/TransformerSE.py:17-66]()

---

## Composite & Generative Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        CRDNNTask["Composite CRDNN Models"]
        ContextTask["ContextNet ASR Encoders"]
        VocoderTask["Generative Vocoders & GANs"]
    end

    subgraph "Code Entity Space"
        CRDNNFile["speechbrain/lobes/models/CRDNN.py"]
        CtxFile["speechbrain/lobes/models/ContextNet.py"]
        GenFile["speechbrain/lobes/models/"]
    end

    CRDNNTask --> CRDNNFile
    ContextTask --> CtxFile
    VocoderTask --> GenFile

    style CRDNNTask fill:#f9f9f9
    style ContextTask fill:#f9f9f9
    style VocoderTask fill:#f9f9f9
```
**Diagram: Composite and Generative Architecture Mapping**

Sources:
- [speechbrain/lobes/models/CRDNN.py:16-50]()
- [speechbrain/lobes/models/ContextNet.py:19-45]()

---

