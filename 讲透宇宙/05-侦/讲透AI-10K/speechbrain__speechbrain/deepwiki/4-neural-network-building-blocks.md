<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 4 Neural Network Building Blocks · fetched 2026-11-19 -->

# Neural Network Building Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/lobes/models/CRDNN.py](speechbrain/lobes/models/CRDNN.py)
- [speechbrain/nnet/CNN.py](speechbrain/nnet/CNN.py)
- [speechbrain/nnet/RNN.py](speechbrain/nnet/RNN.py)
- [speechbrain/nnet/containers.py](speechbrain/nnet/containers.py)
- [speechbrain/nnet/linear.py](speechbrain/nnet/linear.py)
- [speechbrain/nnet/normalization.py](speechbrain/nnet/normalization.py)
- [speechbrain/nnet/pooling.py](speechbrain/nnet/pooling.py)
- [speechbrain/utils/callchains.py](speechbrain/utils/callchains.py)
- [tests/unittests/test_callchains.py](tests/unittests/test_callchains.py)
- [tests/unittests/test_containers.py](tests/unittests/test_containers.py)

</details>



## Purpose and Scope

This page provides a high-level overview of fundamental neural network modules and containers in SpeechBrain that form the foundation for speech processing models. These components reside in `speechbrain.nnet` and are engineered to process tensors formatted as `(batch, time, features)` with support for automatic shape inference, flexible padding, and variable-length sequence handling.

Because this is a parent page, it introduces each major module category at a high level. For comprehensive technical details, parameter reference, and deep-dive usage examples, refer to the respective child pages linked below.

Sources: [speechbrain/nnet/CNN.py:1-120](), [speechbrain/nnet/RNN.py:1-110](), [speechbrain/nnet/containers.py:1-55]()

---

## Architecture Overview

SpeechBrain's neural network building blocks are modular, composable, and designed to minimize boilerplate code through shape inference during initialization. 

```mermaid
graph TB
    subgraph "speechbrain.nnet"
        CNN["CNN.py<br/>Convolutional Layers"]
        RNN["RNN.py<br/>Recurrent & Cell Layers"]
        Norm["normalization.py<br/>Norm Layers & PCEN"]
        Pool["pooling.py<br/>Spatial & Statistical Pooling"]
        Containers["containers.py<br/>Sequential & Composition"]
    end
    
    subgraph "Child Pages"
        CP1["4.1 Convolutional Layers"]
        CP2["4.2 Recurrent Layers"]
        CP3["4.3 Normalization and Pooling"]
        CP4["4.4 Sequential Containers and Composition"]
        CP5["4.5 Complex and Quaternion Networks"]
    end
    
    CNN --> CP1
    RNN --> CP2
    Norm --> CP3
    Pool --> CP3
    Containers --> CP4
```

Sources: [speechbrain/nnet/CNN.py:30-100](), [speechbrain/nnet/RNN.py:65-120](), [speechbrain/nnet/containers.py:20-75]()

---

## 4.1. Convolutional Layers

The convolutional layer library provides 1D and 2D temporal/spatial convolutions, transposed convolutions, depthwise separable variants, and specialized raw audio filters. These modules manage automatic padding modes (`"same"`, `"valid"`, `"causal"`) and integrate seamlessly with variable-length speech sequences.

For detailed documentation on `SincConv`, `GaborConv1d`, `Conv1d`, `Conv2d`, `ConvTranspose1d`, depthwise separable variants, and downsampling helpers, see [Convolutional Layers](#4.1).

Sources: [speechbrain/nnet/CNN.py:31-524]()

---

## 4.2. Recurrent Layers

Recurrent neural networks in SpeechBrain provide full-sequence and cell-based implementations designed for acoustic modeling and autoregressive sequence decoding. They support bidirectional processing, packed sequences, custom initial states, and integrated dropout.

For complete explanations of `RNN`, `LSTM`, `GRU`, `LiGRU`, `QuasiRNN`, cell wrappers, `AttentionalRNNDecoder`, and embedding dropouts, see [Recurrent Layers](#4.2).

Sources: [speechbrain/nnet/RNN.py:65-303]()

---

## 4.3. Normalization and Pooling

Normalization layers stabilize deep network training across varying batch sizes and sequence lengths, while pooling layers compress temporal or spatial dimensions to form compact representations.

For coverage of `BatchNorm1d`, `BatchNorm2d`, `LayerNorm`, `InstanceNorm`, `GroupNorm`, `PCEN`, spatial pooling (`Pooling1d`, `Pooling2d`), and statistical/attention-based pooling strategies, see [Normalization and Pooling](#4.3).

Sources: [speechbrain/nnet/normalization.py:13-109](), [speechbrain/nnet/pooling.py:21-367]()

---

## 4.4. Sequential Containers and Composition

Sequential containers automate layer composition, shape inference, and argument propagation. They allow dynamic chaining of arbitrary PyTorch modules while correctly forwarding relative sequence lengths to recurrent or normalization layers.

For documentation on `Sequential`, `LengthsCapableSequential`, `ModuleList`, `ConnectBlocks`, call chains (`LengthsCapableChain`), and adapters for parameter-efficient tuning, see [Sequential Containers and Composition](#4.4).

Sources: [speechbrain/nnet/containers.py:20-213](), [speechbrain/utils/callchains.py:50-111]()

---

## 4.5. Complex and Quaternion Networks

Phase-aware speech enhancement, acoustic separation, and multi-channel processing often require operating in the complex or quaternion domains. SpeechBrain provides dedicated layers that extend standard neural network operations to complex and hypercomplex number spaces.

For details on complex-valued and quaternion-valued layers (`c_CNN`, `c_RNN`, `q_CNN`, `q_RNN`, `q_ops`) and their speech processing use cases, see [Complex and Quaternion Networks](#4.5).

Sources: [speechbrain/nnet/CNN.py:1-25]()

---

