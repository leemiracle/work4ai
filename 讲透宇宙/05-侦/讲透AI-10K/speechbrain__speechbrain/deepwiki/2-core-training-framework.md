<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 2 Core Training Framework · fetched 2026-11-19 -->

# Core Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speechbrain/alignment/aligner.py](speechbrain/alignment/aligner.py)
- [speechbrain/core.py](speechbrain/core.py)
- [speechbrain/inference/interfaces.py](speechbrain/inference/interfaces.py)
- [speechbrain/nnet/schedulers.py](speechbrain/nnet/schedulers.py)
- [speechbrain/utils/checkpoints.py](speechbrain/utils/checkpoints.py)
- [speechbrain/utils/data_utils.py](speechbrain/utils/data_utils.py)
- [speechbrain/utils/epoch_loop.py](speechbrain/utils/epoch_loop.py)
- [speechbrain/utils/fetching.py](speechbrain/utils/fetching.py)
- [speechbrain/utils/parameter_transfer.py](speechbrain/utils/parameter_transfer.py)
- [speechbrain/utils/run_opts.py](speechbrain/utils/run_opts.py)
- [tests/unittests/test_core.py](tests/unittests/test_core.py)
- [tests/unittests/test_fetch.py](tests/unittests/test_fetch.py)
- [tests/utils/check_yaml.py](tests/utils/check_yaml.py)

</details>



The Core Training Framework in SpeechBrain provides the foundational infrastructure required to run machine learning experiments, from single-GPU training scripts to massive distributed training jobs. At its center is the `Brain` class [speechbrain/core.py:155-1491](), which orchestrates training, validation, and testing workflows, supported by robust utilities for state persistence, parameter transfer, and hardware acceleration.

This is a **PARENT page**. For deep technical details on specific sub-components, refer to the child pages:
- **[Brain Training Loop](#2.1)** — Detailed lifecycle of `fit()`, `evaluate()`, stage management, and hook methods.
- **[Checkpointing and Recovery](#2.2)** — The `Checkpointer` system, hook registration, recoverables, and checkpoint selection.
- **[Pretrainer and Model Loading](#2.3)** — The `Pretrainer` class and fetching utilities for local, HuggingFace, and URI parameter transfer.
- **[Distributed Training and Optimization](#2.4)** — DDP, multi-GPU setup, gradient accumulation, mixed precision, and schedulers.

---

## Brain Class and Core Components

The `Brain` class [speechbrain/core.py:155-1491]() serves as the central orchestrator that abstracts data loops and training semantics. Subclasses implement task-specific logic by defining how inputs pass through neural modules and how loss objectives are evaluated.

**Diagram: Natural Language to Code Entity Mapping: Training Infrastructure**

```mermaid
classDiagram
    class Brain {
        +modules: torch.nn.ModuleDict
        +opt_class: callable
        +hparams: SimpleNamespace
        +checkpointer: Checkpointer
        +fit(epoch_counter, train_set, valid_set)
        +evaluate(test_set, min_key, max_key)
        +compute_forward(batch, stage)*
        +compute_objectives(predictions, batch, stage)*
    }
    
    class Checkpointer {
        +checkpoints_dir: Path
        +recoverables: dict
        +save_checkpoint(meta, end_of_epoch)
        +recover_if_possible(max_key, min_key)
    }
    
    class Pretrainer {
        +collect_in: Path
        +loadables: dict
        +paths: dict
        +collect_files(default_source)
        +load_collected()
    }
    
    class EpochCounter {
        +current: int
        +limit: int
        +__iter__()
        +__next__()
    }
    
    Brain --> Checkpointer: "manages state via"
    Brain ..> Pretrainer: "initializes weights via"
    Brain --> EpochCounter: "iterates epochs via"
```

Sources: [speechbrain/core.py:155-184](), [speechbrain/utils/checkpoints.py:520-822](), [speechbrain/utils/parameter_transfer.py:33-94](), [speechbrain/utils/epoch_loop.py:23-48]()

---

## 2.1 Brain Training Loop

The `Brain` class orchestrates the execution of epochs across training, validation, and testing stages. By encapsulating batch iteration, gradient computation, and optimizer stepping, it minimizes boilerplate training code. Users subclass `Brain` [speechbrain/core.py:155-184]() and override core methods such as `compute_forward()` and `compute_objectives()`. Hook methods (`on_fit_start`, `on_stage_start`, `on_stage_end`) allow custom logging, metric calculation, and learning rate scheduling at precise lifecycle milestones.

For details, see [Brain Training Loop](#2.1).

Sources: [speechbrain/core.py:155-184](), [speechbrain/core.py:504-542]()

---

## 2.2 Checkpointing and Recovery

Experiment state persistence is handled by the `Checkpointer` system [speechbrain/utils/checkpoints.py:1-51](), which manages saving and recovering models, optimizers, learning rate schedulers, and epoch counters [speechbrain/utils/checkpoints.py:520-822](). Recoverable components are registered via dictionary mappings, enabling seamless fault tolerance and resumption of interrupted training runs. Checkpoint selection strategies support evaluation against validation metrics (such as word error rate or loss) to automatically retain the best performing models.

For details, see [Checkpointing and Recovery](#2.2).

Sources: [speechbrain/utils/checkpoints.py:1-51](), [speechbrain/utils/checkpoints.py:520-822]()

---

## 2.3 Pretrainer and Model Loading

The `Pretrainer` class [speechbrain/utils/parameter_transfer.py:33-68]() coordinates parameter transfer from external repositories or local paths before training or inference begins. It integrates with `speechbrain.utils.fetching` [speechbrain/utils/fetching.py:1-41]() to transparently fetch assets from local folders, Uniform Resource Identifiers (URIs), or the Hugging Face Hub. Standardized symlinking ensures consistent file structures across single-node and distributed training environments.

For details, see [Pretrainer and Model Loading](#2.3).

Sources: [speechbrain/utils/parameter_transfer.py:33-94](), [speechbrain/utils/fetching.py:1-41]()

---

## 2.4 Distributed Training and Optimization

SpeechBrain natively supports multi-GPU and distributed data parallel (DDP) training through PyTorch's distributed primitives [speechbrain/core.py:272-300](). The framework manages process groups, rank initialization, and gradient synchronization. Additionally, it integrates automatic mixed-precision (AMP) via PyTorch autocast contexts [speechbrain/core.py:45-45](), gradient clipping [speechbrain/utils/run_opts.py:39-40](), gradient accumulation [speechbrain/utils/run_opts.py:47-48](), and learning rate schedulers [speechbrain/nnet/schedulers.py:1-23]() to ensure stable and efficient model optimization.

For details, see [Distributed Training and Optimization](#2.4).

Sources: [speechbrain/core.py:272-300](), [speechbrain/utils/autocast.py:45-45](), [speechbrain/utils/run_opts.py:39-48](), [speechbrain/nnet/schedulers.py:1-23]()

---

