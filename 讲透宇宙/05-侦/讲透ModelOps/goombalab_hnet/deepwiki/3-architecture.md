<!-- source: DeepWiki mcp.deepwiki.com · repo goombalab/hnet · page 3 Architecture · fetched 2026-11-28 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hnet/models/hnet.py](hnet/models/hnet.py)
- [hnet/models/mixer_seq.py](hnet/models/mixer_seq.py)
- [hnet/modules/dc.py](hnet/modules/dc.py)

</details>



This document provides a comprehensive overview of H-Net's hierarchical architecture, covering the core design principles, system components, and data flow patterns that enable dynamic chunking for end-to-end sequence modeling. For detailed information about the main `HNet` class implementation, see [Core Model (HNet)](#3.1). For the language modeling interface, see [Language Model Interface](#3.2). For an in-depth explanation of the dynamic chunking mechanism, see [Dynamic Chunking](#3.3).

## Overview

H-Net implements a hierarchical sequence modeling architecture that dynamically segments input sequences into variable-length chunks based on learned boundary predictions. The system operates through multiple stages, where each stage can contain hierarchical processing or isotropic (non-hierarchical) components. The architecture is designed to handle sequences of arbitrary length while maintaining computational efficiency through its dynamic chunking mechanism.

## Core Design Principles

### Hierarchical Multi-Stage Processing

H-Net's architecture is built around a multi-stage hierarchical design where each stage can operate at different levels of abstraction. The system supports both 1-stage and 2-stage configurations, defined by the `arch_layout` in `HNetConfig` [hnet/models/hnet.py:56-68]().

```mermaid
graph TB
    subgraph "1-Stage Architecture"
        Input1["Input Sequence"] --> Stage1["Stage 0 (Innermost)"]
        Stage1 --> Output1["Output Sequence"]
    end
    
    subgraph "2-Stage Architecture"
        Input2["Input Sequence"] --> Stage2_0["Stage 0 (Outer)"]
        Stage2_0 --> Stage2_1["Stage 1 (Inner)"]
        Stage2_1 --> Stage2_0b["Stage 0 (Continued)"]
        Stage2_0b --> Output2["Output Sequence"]
    end
    
    Stage1 --> Iso1["Isotropic Processing"]
    Stage2_0 --> Hier1["Hierarchical Processing"]
    Stage2_1 --> Iso2["Isotropic Processing"]
```

Sources: [hnet/models/hnet.py:42-115](), [hnet/models/config_hnet.py]()

### Dynamic Chunking Mechanism

The core innovation of H-Net is its dynamic chunking system that adaptively segments sequences based on content rather than fixed boundaries. This mechanism consists of three key components:

```mermaid
graph LR
    HS["hidden_states"] --> RM["hnet.modules.dc.RoutingModule"]
    RM --> BP["boundary_predictions"]
    BP --> CL["hnet.modules.dc.ChunkLayer"]
    HS --> CL
    CL --> CS["chunked_sequences"]
    CS --> MN["main_network (HNet or Isotropic)"]
    MN --> PS["processed_sequences"]
    PS --> DCL["hnet.modules.dc.DeChunkLayer"]
    BP --> DCL
    DCL --> OS["output_sequences"]
```

Sources: [hnet/models/hnet.py:215-241](), [hnet/modules/dc.py:47-210]()

## System Components

### HNet Class Hierarchy

The `HNet` class serves as the central orchestrator of the hierarchical architecture. It determines whether to operate in innermost mode (isotropic processing) or hierarchical mode based on the `arch_layout` specification [hnet/models/hnet.py:56-68]().

```mermaid
graph TD
    HNet["hnet.models.hnet.HNet"] --> IsInnermost{"is_innermost?"}
    IsInnermost -->|Yes| MainNetwork["main_network: hnet.modules.isotropic.Isotropic"]
    IsInnermost -->|No| Encoder["encoder: hnet.modules.isotropic.Isotropic"]
    IsInnermost -->|No| MainNetworkH["main_network: hnet.models.hnet.HNet"]
    IsInnermost -->|No| Decoder["decoder: hnet.modules.isotropic.Isotropic"]
    IsInnermost -->|No| RoutingModule["routing_module: hnet.modules.dc.RoutingModule"]
    IsInnermost -->|No| ChunkLayer["chunk_layer: hnet.modules.dc.ChunkLayer"]
    IsInnermost -->|No| DeChunkLayer["dechunk_layer: hnet.modules.dc.DeChunkLayer"]
    IsInnermost -->|No| ResidualProj["residual_proj: nn.Linear"]
```

Sources: [hnet/models/hnet.py:42-115]()

### State Management

H-Net maintains complex state information through the `HNetState` dataclass, which tracks the state of all components across the hierarchical structure for efficient inference [hnet/models/hnet.py:33-40]().

| Component | State Type | Purpose |
|-----------|------------|---------|
| `encoder_state` | `IsotropicInferenceParams` | Tracks encoder layer states [hnet/models/hnet.py:35]() |
| `routing_module_state` | `RoutingModuleState` | Manages boundary prediction state [hnet/models/hnet.py:36]() |
| `main_network_state` | `HNetState` or `IsotropicInferenceParams` | Recursive state for nested processing [hnet/models/hnet.py:37]() |
| `dechunk_state` | `DeChunkState` | Handles sequence reconstruction state [hnet/models/hnet.py:38]() |
| `decoder_state` | `IsotropicInferenceParams` | Tracks decoder layer states [hnet/models/hnet.py:39]() |

Sources: [hnet/models/hnet.py:33-40](), [hnet/modules/dc.py:21-45]()

## Data Flow Architecture

### Forward Pass Processing

The forward pass through `HNet` follows a structured pipeline that varies based on whether the current stage is innermost or hierarchical [hnet/models/hnet.py:215-258]().

```mermaid
graph TD
    Input["Input: hidden_states (B, L, D)"] --> PadCheck{"pad_dimension?"}
    PadCheck -->|Yes| Pad["Concatenate padding"]
    PadCheck -->|No| InnerCheck{"is_innermost?"}
    Pad --> InnerCheck
    
    InnerCheck -->|Yes| MainOnly["main_network.forward()"]
    MainOnly --> TrimInner["Trim to original D"]
    TrimInner --> ReturnInner["Return (hidden_states, [])"]
    
    InnerCheck -->|No| EncoderStep["encoder.forward()"]
    EncoderStep --> ResidualComp["Compute residual projection"]
    ResidualComp --> RoutingStep["routing_module.forward()"]
    RoutingStep --> ChunkStep["chunk_layer.forward()"]
    ChunkStep --> MainNetStep["main_network.forward()"]
    MainNetStep --> DeChunkStep["dechunk_layer.forward()"]
    DeChunkStep --> ResidualAdd["Add residual with STE"]
    ResidualAdd --> DecoderStep["decoder.forward()"]
    DecoderStep --> TrimOuter["Trim to original D"]
    TrimOuter --> ReturnOuter["Return (hidden_states, boundary_predictions)"]
```

Sources: [hnet/models/hnet.py:215-258]()

### Inference Step Processing

For autoregressive generation, H-Net implements a specialized `step` method that processes one token at a time while maintaining the hierarchical structure [hnet/models/hnet.py:260-314]().

```mermaid
graph TD
    StepInput["Input: hidden_states (B, 1, D)"] --> StepPadCheck{"pad_dimension?"}
    StepPadCheck -->|Yes| StepPad["Concatenate padding"]
    StepPadCheck -->|No| StepInnerCheck{"is_innermost?"}
    StepPad --> StepInnerCheck
    
    StepInnerCheck -->|Yes| StepMainOnly["main_network.step()"]
    StepMainOnly --> StepTrimInner["Trim to original D"]
    StepTrimInner --> StepReturnInner["Return (hidden_states, [])"]
    
    StepInnerCheck -->|No| StepEncoder["encoder.step()"]
    StepEncoder --> StepResidual["Compute residual projection"]
    StepResidual --> StepRouting["routing_module.step()"]
    StepRouting --> StepChunk["chunk_layer.step()"]
    StepChunk --> StepMainNet["main_network.step()"]
    StepMainNet --> StepDeChunk["dechunk_layer.step()"]
    StepDeChunk --> StepResAdd["Add residual with STE"]
    StepResAdd --> StepDecoder["decoder.step()"]
    StepDecoder --> StepTrimOuter["Trim to original D"]
    StepTrimOuter --> StepReturnOuter["Return (hidden_states, boundary_predictions)"]
```

Sources: [hnet/models/hnet.py:260-314]()

## Configuration and Modularity

### Stage-Based Configuration

H-Net's architecture is highly configurable through the `HNetConfig` system, which defines the hierarchical structure using an `arch_layout` specification [hnet/models/hnet.py:54-58](). The system supports different model dimensions at each stage via the `d_model` list [hnet/models/hnet.py:54]().

```mermaid
graph TD
    Config["hnet.models.config_hnet.HNetConfig"] --> ArchLayout["arch_layout"]
    Config --> DModel["d_model: List[int]"]
    
    ArchLayout --> Stage0["Stage 0 Configuration"]
    ArchLayout --> Stage1["Stage 1 Configuration"]
    
    Stage0 --> Encoder0["Encoder Layout"]
    Stage0 --> MainNet0["Main Network Layout"]
    Stage0 --> Decoder0["Decoder Layout"]
    
    Stage1 --> MainNet1["Main Network Layout (Isotropic)"]
    
    DModel --> Dim0["d_model[0]: Outer stage dimension"]
    DModel --> Dim1["d_model[1]: Inner stage dimension"]
```

Sources: [hnet/models/hnet.py:54-58](), [hnet/models/config_hnet.py]()

### Straight-Through Estimator

H-Net implements a Straight-Through Estimator (`STE`) class for handling discrete boundary decisions during backpropagation [hnet/models/hnet.py:19-31](). The `ste_func` is used in the residual connection to allow gradients to flow through the probability-based gating [hnet/models/hnet.py:108-109]().

```mermaid
graph LR
    Forward["Forward: torch.ones_like(x)"] --> STE["hnet.models.hnet.STE"]
    Backward["Backward: grad_output"] --> STE
    STE --> ResidualFunc["residual_func"]
    ResidualFunc --> Output["out * ste_func(p) + residual"]
```

Sources: [hnet/models/hnet.py:19-31](), [hnet/models/hnet.py:108-109](), [hnet/models/hnet.py:244-246]()

## Memory Management

### Inference Cache Allocation

The system implements sophisticated memory management for inference through a hierarchical cache allocation system via `allocate_inference_cache` [hnet/models/hnet.py:161-213]().

```mermaid
graph TD
    AllocCache["allocate_inference_cache()"] --> InnerCheck2{"is_innermost?"}
    
    InnerCheck2 -->|Yes| InnerAlloc["Allocate main_network_state only"]
    InnerCheck2 -->|No| HierAlloc["Allocate all component states"]
    
    HierAlloc --> EncoderCache["encoder_state"]
    HierAlloc --> RoutingCache["routing_module_state"]
    HierAlloc --> MainNetCache["main_network_state"]
    HierAlloc --> DeChunkCache["dechunk_state"]
    HierAlloc --> DecoderCache["decoder_state"]
    
    EncoderCache --> HNetState["Return HNetState"]
    RoutingCache --> HNetState
    MainNetCache --> HNetState
    DeChunkCache --> HNetState
    DecoderCache --> HNetState
    InnerAlloc --> HNetState
```

Sources: [hnet/models/hnet.py:161-213]()

This hierarchical architecture enables H-Net to process sequences of varying lengths efficiently while maintaining the ability to capture both local and global dependencies through its dynamic chunking mechanism. The modular design allows for easy configuration of different model variants and supports both training and inference scenarios.

---

