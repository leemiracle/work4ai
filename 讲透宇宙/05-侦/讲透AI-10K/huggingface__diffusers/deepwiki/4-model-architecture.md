<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/diffusers · page 4 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/diffusers/models/attention.py](src/diffusers/models/attention.py)
- [src/diffusers/models/attention_dispatch.py](src/diffusers/models/attention_dispatch.py)
- [src/diffusers/models/transformers/transformer_qwenimage21.py](src/diffusers/models/transformers/transformer_qwenimage21.py)
- [tests/models/test_attention_dispatch.py](tests/models/test_attention_dispatch.py)
- [tests/models/testing_utils/__init__.py](tests/models/testing_utils/__init__.py)
- [tests/models/testing_utils/attention.py](tests/models/testing_utils/attention.py)
- [tests/models/transformers/test_models_transformer_flux.py](tests/models/transformers/test_models_transformer_flux.py)
- [tests/models/transformers/test_models_transformer_flux2.py](tests/models/transformers/test_models_transformer_flux2.py)
- [tests/models/transformers/test_models_transformer_qwenimage.py](tests/models/transformers/test_models_transformer_qwenimage.py)
- [tests/models/transformers/test_models_transformer_qwenimage21.py](tests/models/transformers/test_models_transformer_qwenimage21.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the neural network architectures powering the diffusion models supported by the `diffusers` library. It introduces the principal architecture families, core building blocks, hardware dispatch layers, and how they interrelate. For deep technical details on specific architectural components, links to dedicated child pages are provided.

This document targets advanced users and developers who want to understand model design at the subsystem level without getting bogged down in implementation minutiae. All neural network modules in `diffusers` inherit from `ModelMixin` [src/diffusers/models/modeling_utils.py:1-80]() and `ConfigMixin` [src/diffusers/configuration_utils.py:1-60]().

---

## Core Model Types & Architecture Families

The library features two primary core model architecture paradigms for diffusion models:

- **UNet-Based Models:** Hierarchical encoder-decoder style convolutional models with skip connections processing image/video features across multiple resolutions, exemplified by `UNet2DConditionModel` [src/diffusers/models/unets/unet_2d_condition.py:1-90]().
- **Transformer-Based Models (DiT):** Attention-centric models leveraging self-attention, cross-attention, and feed-forward layers with rich conditioning, exemplified by `Transformer2DModel` [src/diffusers/models/transformers/transformer_2d.py:1-80]() and `FluxTransformer2DModel` [src/diffusers/models/transformers/transformer_flux.py:1-100]().

### Diagram: Natural Language Space to Code Entity Space for Core Models

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_UNet["UNet Diffusion Backbone"]
        NL_DiT["Diffusion Transformer (DiT)"]
        NL_VAE["Variational Autoencoder"]
    end

    subgraph "CodeEntitySpace"
        ModelMixin["ModelMixin<br/>src/diffusers/models/modeling_utils.py"]
        UNet2D["UNet2DConditionModel<br/>src/diffusers/models/unets/unet_2d_condition.py"]
        Transformer2D["Transformer2DModel<br/>src/diffusers/models/transformers/transformer_2d.py"]
        AutoencoderKL["AutoencoderKL<br/>src/diffusers/models/autoencoders/autoencoder_kl.py"]
    end

    NL_UNet --> UNet2D
    NL_DiT --> Transformer2D
    NL_VAE --> AutoencoderKL
    UNet2D --> ModelMixin
    Transformer2D --> ModelMixin
    AutoencoderKL --> ModelMixin
```
Sources: [src/diffusers/models/modeling_utils.py:1-80](), [src/diffusers/models/unets/unet_2d_condition.py:1-90](), [src/diffusers/models/transformers/transformer_2d.py:1-80](), [src/diffusers/models/autoencoders/autoencoder_kl.py:1-80]()

---

## 4.1 Attention System

Attention mechanisms are fundamental to both UNet and Transformer architectures. The library uses a flexible attention processor pattern allowing dynamic backend swapping for efficient computation via the `Attention` class [src/diffusers/models/attention_processor.py:52-139]() and `AttentionMixin` [src/diffusers/models/attention.py:39-120]().

For details on attention processor patterns, implementations, and the `Attention` class, see [Attention System](#4.1).
Sources: [src/diffusers/models/attention.py:39-120](), [src/diffusers/models/attention_processor.py:52-139]()

---

## 4.2 Transformer Blocks

Transformer blocks combine attention with feed-forward networks and normalization layers, forming the backbone of modern diffusion transformers. Classes like `BasicTransformerBlock` and `JointTransformerBlock` handle multi-stream token interactions (e.g., text and image streams in MMDiT and Flux architectures).

For details on transformer blocks and modern DiT implementations, see [Transformer Blocks](#4.2).
Sources: [src/diffusers/models/attention.py:39-168]()

---

## 4.3 ResNet and Convolutional Blocks

ResNet blocks provide hierarchical convolutional feature extraction with residual connections and conditioning integration in UNet architectures. Standard building blocks like `ResnetBlock2D` incorporate timestep embeddings via normalization layers to modulate feature maps across resolutions.

For details on ResNet block variants and their role in UNets, see [ResNet and Convolutional Blocks](#4.3).
Sources: [src/diffusers/models/resnet.py:43-147]()

---

## 4.4 Embeddings

Embeddings inject positional, temporal, and patch information into neural network layers. Timestep embeddings (`get_timestep_embedding`), sinusoidal spatial positional encodings, and rotary embeddings (RoPE) provide spatial and temporal grounding for attention operations.

For details on timestep, positional, rotary (RoPE), and patch embeddings, see [Embeddings](#4.4).
Sources: [src/diffusers/models/embeddings.py:27-152]()

---

## 4.5 Normalization Layers

Normalization layers stabilize training and inject external conditioning signals (such as timesteps or pooled text projections) into model activations. Variants include `AdaLayerNorm`, `AdaLayerNormZero`, and `SD35AdaLayerNormZeroX`, which predict scale, shift, and gating parameters dynamically.

For details on AdaLayerNorm variants and conditioning integration, see [Normalization Layers](#4.5).
Sources: [src/diffusers/models/normalization.py:27-171]()

---

## 4.6 Autoencoders and VAE

Diffusion models typically operate in compressed latent spaces. Autoencoders bridge pixel space and latent space via encoder-decoder interfaces. Classes like `AutoencoderKL`, tiny VAEs, and video VAE variants (`AutoencoderKLCogVideoX`, `AutoencoderKLWan`) handle spatial and temporal latent compression.

For details on `AutoencoderKL`, tiny/video VAEs, audio KVAEs, VQ-VAEs, and the encode/decode interface, see [Autoencoders and VAE](#4.6).
Sources: [src/diffusers/models/__init__.py:31-59]()

---

## 4.7 Attention Backend Dispatch and Parallelism

The library supports multiple attention execution backends (Flash Attention, SageAttention, xFormers, and native PyTorch SDPA) through the `attention_dispatch` module. It also coordinates context-parallel and tensor-parallel attention execution across distributed device meshes.

### Diagram: Natural Language Space to Code Entity Space for Attention Dispatch

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Dispatch["Attention Backend Dispatcher"]
        NL_Hub["Hub Kernels & Context Parallelism"]
    end

    subgraph "CodeEntitySpace"
        DispatchFn["dispatch_attention_fn<br/>src/diffusers/models/attention_dispatch.py"]
        BackendEnum["AttentionBackendName<br/>src/diffusers/models/attention_dispatch.py"]
        Registry["_AttentionBackendRegistry<br/>src/diffusers/models/attention_dispatch.py"]
        ParallelCfg["ContextParallelConfig<br/>src/diffusers/models/_modeling_parallel.py"]
    end

    NL_Dispatch --> DispatchFn
    NL_Dispatch --> BackendEnum
    NL_Hub --> Registry
    NL_Hub --> ParallelCfg
```
Sources: [src/diffusers/models/attention_dispatch.py:1-180](), [tests/models/test_attention_dispatch.py:20-45]()

For details on attention backends (`flash`, `sage`, `native`, `xformers`), hub kernels, and context-parallel attention, see [Attention Backend Dispatch and Parallelism](#4.7).
Sources: [src/diffusers/models/attention_dispatch.py:1-4508](), [tests/models/test_attention_dispatch.py:1-165]()

---

## 4.8 Hardware Backends: TPU, Neuron, and Compilation

To maximize performance across diverse hardware accelerators, `diffusers` integrates device-specific backends for AWS Neuron and Google TPU, alongside `torch.compile` graph optimization support, caching mechanisms (NEFF cache), and multi-chip sharding utilities.

For details on device backends, eager vs compiled modes, compilation constraints, and multi-chip sharding, see [Hardware Backends: TPU, Neuron, and Compilation](#4.8).
Sources: [tests/models/transformers/test_models_transformer_flux2.py:1-50]()

---

## References to Child Pages

- [Attention System](#4.1)
- [Transformer Blocks](#4.2)
- [ResNet and Convolutional Blocks](#4.3)
- [Embeddings](#4.4)
- [Normalization Layers](#4.5)
- [Autoencoders and VAE](#4.6)
- [Attention Backend Dispatch and Parallelism](#4.7)
- [Hardware Backends: TPU, Neuron, and Compilation](#4.8)

---

## Code Sources

- src/diffusers/models/modeling_utils.py:1-80
- src/diffusers/models/unets/unet_2d_condition.py:1-90
- src/diffusers/models/transformers/transformer_2d.py:1-80
- src/diffusers/models/transformers/transformer_flux.py:1-100
- src/diffusers/models/attention.py:39-168
- src/diffusers/models/attention_processor.py:52-139
- src/diffusers/models/attention_dispatch.py:1-180
- src/diffusers/models/resnet.py:43-147
- src/diffusers/models/embeddings.py:27-152
- src/diffusers/models/normalization.py:27-171
- src/diffusers/models/__init__.py:31-59
- tests/models/test_attention_dispatch.py:20-165
- tests/models/transformers/test_models_transformer_flux2.py:1-50

---

