<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 10 Utilities and Helper Functions · fetched 2026-11-13 -->

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/math_reward_func.py](examples/python/math_reward_func.py)
- [openrlhf/utils/__init__.py](openrlhf/utils/__init__.py)
- [openrlhf/utils/math_utils.py](openrlhf/utils/math_utils.py)
- [openrlhf/utils/utils.py](openrlhf/utils/utils.py)

</details>



This page documents the utility modules and helper functions used throughout OpenRLHF. These utilities provide core functionality for data type conversion, tokenizer management, sequence manipulation, mathematical operations, logging, and distributed training setup.

For details on core utility functions, see [Core Utilities](#10.1). For Ray-specific and distributed helpers, see [Ray and Distributed Utilities](#10.2).

---

## Utility Module Organization

The following diagram illustrates how utility modules bridge the gap between high-level training requirements and low-level code execution, including support for Vision Language Models (VLM), mathematical verification, and distributed sampling.

### Utility Interaction Flow
```mermaid
graph TB
    subgraph "Core System Utilities [openrlhf/utils/utils.py]"
        DTypeConv["convert_to_torch_dtype()"]
        StratGet["get_strategy()"]
        TokGet["get_tokenizer()"]
        VLMCheck["is_vlm_model()"]
        SeqPad["zero_pad_sequences()"]
        PadRm["remove_pad_token()"]
    end
    
    subgraph "Math Verification [openrlhf/utils/math_utils.py]"
        ExtBox["extract_boxed_answer()"]
        GradeAns["grade_answer()"]
    end

    subgraph "Distributed & Data [openrlhf/utils/distributed_sampler.py]"
        DistSamp["DistributedSampler"]
    end

    subgraph "Logging & Config [openrlhf/utils/]"
        WandbL["WandbLogger"]
        HierCfg["hierarchize()"]
    end
    
    subgraph "Primary Consumers"
        ActorModel["Actor / PolicyModelActor"]
        Trainers["ActorPPOTrainer / SFTTrainer"]
        MathRew["reward_func (math_reward_func.py)"]
    end
    
    DTypeConv --> ActorModel
    TokGet --> ActorModel
    VLMCheck --> TokGet
    StratGet --> Trainers
    SeqPad --> ActorModel
    ExtBox --> MathRew
    GradeAns --> MathRew
    HierCfg --> StratGet
```
Sources: [openrlhf/utils/utils.py:1-122](), [openrlhf/utils/math_utils.py:1-217](), [openrlhf/utils/__init__.py:1-9](), [examples/python/math_reward_func.py:1-52]()

---

## Core Utilities Overview

The core utility module provides foundational functions for environment setup, type conversion, tokenizer configuration, and mathematical validation. For deep technical details, implementation notes, and comprehensive function signatures, see [Core Utilities](#10.1).

- **System Initialization & Tokenization**: Functions like `convert_to_torch_dtype`, `get_strategy`, and `get_tokenizer` standardize how models, precision settings, and tokenizers are instantiated across trainers [openrlhf/utils/utils.py:8-82](). Special handling for Vision Language Models (VLMs) is built directly into `is_vlm_model` and `get_tokenizer` [openrlhf/utils/utils.py:40-81]().
- **Mathematical Answer Grading**: Utilities such as `extract_boxed_answer` and `grade_answer` support rigorous mathematical evaluation in RLHF tasks by parsing LaTeX tags and employing `sympy` for symbolic equivalence checking [openrlhf/utils/math_utils.py:1-217](), [examples/python/math_reward_func.py:10-38]().
- **Tensor Manipulation & Loss Aggregation**: Functions like `zero_pad_sequences`, `remove_pad_token`, and loss aggregation helpers manage variable-length batches and proper per-optimizer-step loss normalization [openrlhf/utils/utils.py:93-122]().

Sources: [openrlhf/utils/utils.py:1-122](), [openrlhf/utils/math_utils.py:1-217](), [examples/python/math_reward_func.py:1-52]()

---

## Ray and Distributed Utilities Overview

OpenRLHF leverages Ray for distributed orchestration, managing actor placement, GPU visibility, and parallel rollout generation. For complete implementation details and configuration options, see [Ray and Distributed Utilities](#10.2).

- **Actor Initialization and Resource Management**: Base classes like `BaseDistributedActor` and `BaseModelActor` handle environment variable configuration (`MASTER_ADDR`, `MASTER_PORT`, rank assignments) and GPU allocation across cluster nodes.
- **Distributed Sampling and Balancing**: Custom samplers and sequence length balancing utilities ensure even workload distribution across data-parallel ranks and prevent out-of-memory errors during generation.

Sources: []()

---

