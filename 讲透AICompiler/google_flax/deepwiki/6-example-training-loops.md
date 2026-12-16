<!-- source: DeepWiki mcp.deepwiki.com · repo google/flax · page 6 Example Training Loops · fetched 2026-11-17 -->

# Example Training Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/imagenet/requirements.txt](examples/imagenet/requirements.txt)
- [examples/imagenet/train.py](examples/imagenet/train.py)
- [examples/lm1b/requirements.txt](examples/lm1b/requirements.txt)
- [examples/lm1b/train.py](examples/lm1b/train.py)
- [examples/mnist/requirements.txt](examples/mnist/requirements.txt)
- [examples/nlp_seq/README.md](examples/nlp_seq/README.md)
- [examples/nlp_seq/models.py](examples/nlp_seq/models.py)
- [examples/nlp_seq/requirements.txt](examples/nlp_seq/requirements.txt)
- [examples/nlp_seq/train.py](examples/nlp_seq/train.py)
- [examples/ogbg_molpcba/requirements.txt](examples/ogbg_molpcba/requirements.txt)
- [examples/ppo/requirements.txt](examples/ppo/requirements.txt)
- [examples/seq2seq/requirements.txt](examples/seq2seq/requirements.txt)
- [examples/sst2/requirements.txt](examples/sst2/requirements.txt)
- [examples/wmt/requirements.txt](examples/wmt/requirements.txt)
- [examples/wmt/train.py](examples/wmt/train.py)

</details>



## Purpose and Scope

This section documents the complete end-to-end training examples provided in the Flax repository. These examples demonstrate best practices for training neural networks with Flax, covering different model architectures (LSTMs, CNNs, Transformers, LLMs) and training paradigms (single-device, multi-device with `pmap`, SPMD sharding). Each example illustrates data loading, model initialization, training loops, evaluation, checkpointing, and metric logging.

For information about the `TrainState` abstraction used across examples, see [TrainState and Optimization](#4.1). For checkpointing details, see [Checkpointing with Orbax](#4.2). For distributed training utilities, see [Distributed Training Utilities](#4.3).

Sources: [examples/imagenet/train.py:1-428](), [examples/wmt/train.py:1-701](), [examples/lm1b/train.py:1-608]()

## Overview of Training Examples

The Flax repository provides a wide range of training examples, each demonstrating specific architectural patterns and training strategies across both Linen and NNX APIs:

| Example | API / Paradigm | Task | Key Features | Primary Source |
|---------|---------------|------|--------------|----------------|
| **seq2seq** | Linen / Single Device | Addition (toy task) | Teacher forcing, RNG management, simple loop | `examples/seq2seq/train.py` |
| **imagenet** | Linen / Multi-Device | Image Classification (ResNet-50) | Multi-device `pmap`, mixed precision, batch stats | [examples/imagenet/train.py:15-18]() |
| **wmt** | Linen / Multi-Device | Machine Translation (Transformer) | Beam search decoding, packed sequences, learning rate schedules | [examples/imagenet/train.py:15-18](), [examples/wmt/train.py:15-18]() |
| **lm1b** | Linen / SPMD | Language Modeling | Autoregressive generation, device mesh, temperature sampling | [examples/lm1b/train.py:15-18]() |
| **gemma** | NNX / Multi-Device | LLM Training & Inference | NNX modules, sampling, tokenization, config variants | `examples/nnx/gemma/` |
| **other** | Linen/NNX Mix | VAE, PPO, Graph Nets, NLP | Variational autoencoders, reinforcement learning, graph convolutions | `examples/` |

Sources: [examples/imagenet/train.py:15-18](), [examples/wmt/train.py:15-18](), [examples/lm1b/train.py:15-18]()

## Training Example Architecture

```mermaid
graph TB
    subgraph "Training Examples"
        Seq2Seq["\"seq2seq/train.py\""]
        ImageNet["\"imagenet/train.py\""]
        WMT["\"wmt/train.py\""]
        LM1B["\"lm1b/train.py\""]
        Gemma["\"nnx/gemma/\""]
    end
    
    subgraph "Infrastructure"
        TS["\"TrainState / Optimizer\""]
        TrainStep["\"train_step()\""]
        EvalStep["\"eval_step()\""]
        Checkpoint["\"Orbax Checkpointing\""]
    end
    
    subgraph "Core Modules"
        Models["\"models.py\""]
        InputPipe["\"input_pipeline.py\""]
    end
    
    Seq2Seq --> TS
    ImageNet --> TS
    WMT --> TS
    LM1B --> TS
    Gemma --> TS
    
    TS --> TrainStep
    TS --> EvalStep
    
    Seq2Seq --> Models
    ImageNet --> Models
    WMT --> Models
    LM1B --> Models
    Gemma --> Models
    
    Seq2Seq --> InputPipe
    ImageNet --> InputPipe
    WMT --> InputPipe
    LM1B --> InputPipe
```

**Diagram: Training Example Architecture**

This diagram depicts how diverse training examples share common infrastructure components such as `TrainState`, optimization loops, and input pipelines while implementing specialized model architectures.

Sources: [examples/imagenet/train.py:28-44](), [examples/wmt/train.py:30-47](), [examples/lm1b/train.py:29-44]()

---

## 6.1 Training Loop Patterns

Flax examples follow a consistent structure centered around `ml_collections` configurations, modular directory layouts (`main.py`, `models.py`, `input_pipeline.py`), and standard training step execution. Training loops manage iteration over prefetched iterators, periodic evaluation, checkpoint saving via Orbax, and metric logging via `clu.metric_writers`.

For details, see [Training Loop Patterns](#6.1).

Sources: [examples/imagenet/train.py:21-45](), [examples/wmt/train.py:27-48]()

---

## 6.2 Sequence-to-Sequence (LSTM Addition)

The sequence-to-sequence addition example demonstrates basic sequence processing using an encoder-decoder architecture built with LSTM cells. It covers character-level tokenization (`CharacterTable`), teacher forcing during training, and proper PRNG key management for stochastic operations.

For details, see [Sequence-to-Sequence (LSTM Addition)](#6.2).

Sources: [examples/seq2seq/train.py:1-161]()

---

## 6.3 Image Classification (ResNet on ImageNet)

The ImageNet example implements a ResNet-50 image classification pipeline using Flax Linen. It showcases multi-device scaling with `jax.pmap`, dynamic loss scaling for mixed-precision training on GPUs, batch normalization state management (`batch_stats`), and dataset preprocessing with TensorFlow Datasets.

For details, see [Image Classification (ResNet on ImageNet)](#6.3).

Sources: [examples/imagenet/train.py:15-218]()

---

## 6.4 Transformer Models (Translation and Language Modeling)

The WMT translation and LM1B language modeling examples cover Transformer architectures configured for sequence tasks. They demonstrate packed datasets, custom learning rate schedules (warmup + inverse square root), beam search decoding, and SPMD device mesh sharding using `NamedSharding`.

For details, see [Transformer Models (Translation and Language Modeling)](#6.4).

Sources: [examples/wmt/train.py:15-264](), [examples/lm1b/train.py:15-218]()

---

## 6.5 Gemma Implementation

The Gemma example illustrates how to implement large language models using the modern Flax NNX API. It features NNX module structures, custom samplers, tokenizers, state manipulation via variable filters, and distributed training setup scripts.

For details, see [Gemma Implementation](#6.5).

Sources: [examples/nlp_seq/models.py:26-45]()

---

## 6.6 Other Examples (VAE, PPO, SST2, OGBG, NLP-Seq, NNX Toys)

The repository includes several specialized examples covering variational autoencoders (VAE), Proximal Policy Optimization (PPO) reinforcement learning, SST2 text classification, OGBG graph neural networks, Universal Dependencies sequence tagging (`nlp_seq`), and standalone NNX toy examples.

For details, see [Other Examples (VAE, PPO, SST2, OGBG, NLP-Seq, NNX Toys)](#6.6).

Sources: [examples/nlp_seq/train.py:15-41](), [examples/nlp_seq/models.py:26-45]()

---

