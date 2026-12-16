<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · page 5 Memory Optimization · fetched 2026-11-19 -->

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_checkpoint.py](tests/test_checkpoint.py)
- [xformers/checkpoint.py](xformers/checkpoint.py)
- [xformers/utils.py](xformers/utils.py)

</details>



## Purpose and Scope

This page provides an overview of xFormers' selective activation checkpointing system, which reduces memory consumption during training by intelligently deciding which intermediate activations to store versus recompute during the backward pass. The system provides both manual policy control and automatic optimization based on memory budgets.

For detailed information about the checkpointing implementation and policy functions, see [Checkpointing System](#5.1). For information about automatic policy optimization using MILP, see [Policy Optimization](#5.2).

For memory-efficient attention operations, see [Memory-Efficient Attention (FMHA)](#2).

## Overview

Activation checkpointing is a technique that trades computation for memory by recomputing intermediate activations during the backward pass instead of storing them. The xFormers checkpointing system extends PyTorch's native `torch.utils.checkpoint` with selective policies that allow fine-grained control over which operations to store versus recompute.

The system consists of three main capabilities:

1.  **Selective Checkpointing**: Apply custom policies to decide which operations to cache during forward pass.
2.  **Automatic Policy Optimization**: Use MILP (Mixed Integer Linear Programming) to find optimal policies given a memory budget.
3.  **Module Wrapping**: Wrap entire modules with checkpointing via `SelectiveCheckpointWrapper`.

**Sources:** [xformers/checkpoint.py:1-547]()

## High-Level Architecture

### Checkpointing System Flow
The checkpointing system is built on PyTorch's `TorchDispatchMode` mechanism, which intercepts operator calls during both forward and backward passes.

```mermaid
graph TB
    subgraph "Public API"
        checkpoint_fn["checkpoint() [xformers/checkpoint.py:175]"]
        wrapper["selective_checkpoint_wrapper() [xformers/checkpoint.py:528]"]
        get_policy["get_optimal_checkpoint_policy() [xformers/checkpoint.py:309]"]
        list_ops["list_operators() [xformers/checkpoint.py:109]"]
    end
    
    subgraph "Policy System"
        policy_fn["Policy Function<br/>(ctx, func, *args, **kwargs) -> bool"]
        default_policy["_get_default_policy() [xformers/checkpoint.py:82]"]
        optimal_policy["_OptimalPolicy [xformers/checkpoint.py:461]"]
    end
    
    subgraph "TorchDispatchMode Integration"
        context_fn["selective_checkpoint_context_fn() [xformers/checkpoint.py:144]"]
        caching_mode["_CachingTorchDispatchMode [xformers/checkpoint.py:39]"]
        cached_mode["CachedTorchDispatchMode [xformers/checkpoint.py:120]"]
        verbose_mode["VerboseTorchDispatchMode [xformers/checkpoint.py:98]"]
    end
    
    subgraph "Profiling and Optimization"
        profile_mode["ProfileOperatorsTorchDispatchMode [xformers/checkpoint.py:209]"]
        analyze["_analyze_operators() [xformers/checkpoint.py:287]"]
        optimize["_optimize_runtime_with_given_memory() [xformers/checkpoint.py:386]"]
        milp["scipy.optimize.milp [xformers/checkpoint.py:25]"]
    end
    
    checkpoint_fn --> context_fn
    wrapper --> checkpoint_fn
    
    context_fn --> caching_mode
    context_fn --> cached_mode
    
    get_policy --> profile_mode
    get_policy --> analyze
    analyze --> optimize
    optimize --> milp
    optimize --> optimal_policy
```

**Sources:** [xformers/checkpoint.py:25-28](), [xformers/checkpoint.py:39-40](), [xformers/checkpoint.py:82-95](), [xformers/checkpoint.py:98-107](), [xformers/checkpoint.py:120-134](), [xformers/checkpoint.py:144-172](), [xformers/checkpoint.py:209-284](), [xformers/checkpoint.py:309-383](), [xformers/checkpoint.py:386-458](), [xformers/checkpoint.py:461-472]()

## Core Components

### Checkpoint Function
The primary entry point is the `checkpoint()` function [xformers/checkpoint.py:175-206](), which wraps PyTorch's checkpoint with custom policy support. It accepts a `policy_fn` which can be a list of operators or a callable.

### Policy Functions
Policy functions determine which operations to cache. The default policy [xformers/checkpoint.py:82-95]() prioritizes caching expensive operations like attention and matrix multiplications:

| Operator Category | Example Operator Strings |
| :--- | :--- |
| **Attention** | `xformers.efficient_attention_forward_cutlass.default`, `xformers_flash.flash_fwd.default` |
| **Matrix Ops** | `aten.addmm.default`, `aten.mm.default` |

**Sources:** [xformers/checkpoint.py:83-88](), [xformers/checkpoint.py:175-206]()

### SelectiveCheckpointWrapper
The `SelectiveCheckpointWrapper` class [xformers/checkpoint.py:475-525]() provides a convenient way to wrap entire modules. It uses `_get_policy_fn` [xformers/checkpoint.py:491-513]() to resolve policies, including automatic optimization when a `memory_budget` is provided.

```mermaid
graph LR
    subgraph "SelectiveCheckpointWrapper [xformers/checkpoint.py:475]"
        forward["forward() [xformers/checkpoint.py:515]"]
        get_pol["_get_policy_fn() [xformers/checkpoint.py:491]"]
    end
    
    subgraph "Policy Logic"
        auto_opt["get_optimal_checkpoint_policy() [xformers/checkpoint.py:309]"]
        dist_sync["torch.distributed.broadcast_object_list() [xformers/checkpoint.py:507]"]
    end
    
    forward --> get_pol
    get_pol --> auto_opt
    auto_opt --> dist_sync
```

**Sources:** [xformers/checkpoint.py:475-525](), [xformers/checkpoint.py:491-513]()

## TorchDispatchMode Integration

The system uses PyTorch's `TorchDispatchMode` to intercept operator calls at runtime:

*   **Forward Pass (Caching Mode)**: `_CachingTorchDispatchMode` [xformers/checkpoint.py:39]() intercepts calls. If the policy returns `True`, the result is stored in `temp_storage`.
*   **Backward Pass (Cached Mode)**: `CachedTorchDispatchMode` [xformers/checkpoint.py:120-134]() runs during recomputation. It pops results from storage via `pop_from_storage` [xformers/checkpoint.py:129-134]() instead of re-executing if they were cached.

**Special Handling**: The system maintains `OPS_TO_ALWAYS_SKIP` [xformers/checkpoint.py:67](), which includes `aten.lift_fresh.default`, `aten.clone.default`, and profiler operations [xformers/checkpoint.py:62-66]().

**Sources:** [xformers/checkpoint.py:39-40](), [xformers/checkpoint.py:62-67](), [xformers/checkpoint.py:120-134]()

## Profiling and Policy Optimization

The automatic policy optimization uses a profiling and optimization pipeline:

1.  **Profiling**: `ProfileOperatorsTorchDispatchMode` [xformers/checkpoint.py:209-284]() collects `ProfileMetadata` [xformers/checkpoint.py:71-80]() (time, memory, output IDs).
2.  **Analysis**: `_analyze_operators` [xformers/checkpoint.py:287-306]() identifies dependencies, view-like ops, and in-place updates.
3.  **Optimization**: `_optimize_runtime_with_given_memory` [xformers/checkpoint.py:386-458]() formulates the MILP problem to maximize recomputation savings within a memory budget.

**Sources:** [xformers/checkpoint.py:71-80](), [xformers/checkpoint.py:209-284](), [xformers/checkpoint.py:287-306](), [xformers/checkpoint.py:386-458]()

## Usage Patterns

### Manual vs Automatic Checkpointing

| Feature | Manual Policy | Automatic Policy |
| :--- | :--- | :--- |
| **API** | `checkpoint(..., policy_fn=my_fn)` | `get_optimal_checkpoint_policy(..., memory_budget=0.5)` |
| **Control** | Granular per-operator logic | Global memory target optimization |
| **Discovery** | Use `list_operators()` [xformers/checkpoint.py:109]() | Internal profiling via `ProfileOperatorsTorchDispatchMode` |

**Sources:** [xformers/checkpoint.py:109-117](), [xformers/checkpoint.py:175-206](), [xformers/checkpoint.py:309-383](), [tests/test_checkpoint.py:188-208]()

## Memory vs Compute Tradeoffs

The memory budget parameter (a float representing bytes or a fraction of total usage) directly controls the MILP optimizer. It balances the `time_taken` and `memory_used` metrics captured in `ProfileMetadata` [xformers/checkpoint.py:71-80]().

*   **View Operations**: Identified via `is_view_fn` [xformers/checkpoint.py:18]() and always recomputed.
*   **In-place Operations**: Identified via `is_inplace` [xformers/checkpoint.py:16]() and handled as constraints in the optimizer.

**Sources:** [xformers/checkpoint.py:15-19](), [xformers/checkpoint.py:71-80](), [xformers/checkpoint.py:386-458]()

---

