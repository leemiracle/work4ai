<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · page 4 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/_nbdev.py](fastai/_nbdev.py)
- [fastai/callback/fp16.py](fastai/callback/fp16.py)
- [fastai/callback/training.py](fastai/callback/training.py)
- [fastai/distributed.py](fastai/distributed.py)
- [nbs/18_callback.fp16.ipynb](nbs/18_callback.fp16.ipynb)
- [nbs/18a_callback.training.ipynb](nbs/18a_callback.training.ipynb)
- [nbs/20a_distributed.ipynb](nbs/20a_distributed.ipynb)
- [nbs/20b_tutorial.distributed.ipynb](nbs/20b_tutorial.distributed.ipynb)
- [nbs/examples/app_examples.ipynb](nbs/examples/app_examples.ipynb)

</details>



This page provides a high-level overview of advanced capabilities in the fastai library for scaling training across multiple devices, accelerating computations with mixed precision, and tracking experiments. 

As a PARENT page, this section outlines the major subsystems and links to dedicated child pages for deep technical details. For general information about the core library architecture, see [Architecture and Design](#1.1).

```mermaid
graph TD
    A["Learner"] --> B["DistributedTraining"]
    A --> C["MixedPrecisionTraining"]
    A --> D["ExperimentTracking"]
    
    B --> B1["DistributedTrainer<br>[fastai/distributed.py:142-151]()"]
    B --> B2["DistributedDL<br>[fastai/distributed.py:81-97]()"]
    
    C --> C1["MixedPrecision<br>[fastai/callback/fp16.py:25-49]()"]
    C --> C2["GradientAccumulation<br>[fastai/callback/training.py:25-36]()"]
    
    D --> D1["WandbCallback<br>[fastai/callback/wandb.py]()"]
    D --> D2["TensorBoardCallback<br>[fastai/callback/tensorboard.py]()"]
    
    class A,B,C,D bold
```

Sources:
- [fastai/distributed.py:81-151]()
- [fastai/callback/fp16.py:25-49]()
- [fastai/callback/training.py:25-36]()

---

## 4.1 Distributed Training

Distributed training allows users to scale model training across multiple GPUs on a single machine or across multiple nodes in a cluster. The fastai library integrates with Hugging Face's `Accelerate` library and provides native hooks like `DistributedTrainer`, `DistributedDL`, and the `distrib_ctx` context manager [fastai/distributed.py:81-151](), [nbs/20a_distributed.ipynb:33-67]().

For detailed documentation on multi-GPU setup, `Accelerate` configuration, `rank0_first`, and notebook launchers, see [Distributed Training](#4.1).

Sources:
- [fastai/distributed.py:81-151]()
- [nbs/20a_distributed.ipynb:33-84]()

---

## 4.2 Mixed Precision Training

Mixed precision training combines single-precision (`FP32`) and half-precision (`FP16` or `BF16`) data types to reduce GPU memory consumption and accelerate training throughput via Tensor Cores [fastai/callback/fp16.py:25-49](), [nbs/18_callback.fp16.ipynb:85-165](). The library implements this via the `MixedPrecision` callback, alongside auxiliary training utilities such as `GradientAccumulation` and `GradientClip` [fastai/callback/fp16.py:25-69](), [fastai/callback/training.py:24-43]().

For detailed explanations of gradient scaling, master models, `to_fp16()`, `to_bf16()`, and memory optimization callbacks, see [Mixed Precision Training](#4.2).

Sources:
- [fastai/callback/fp16.py:25-69]()
- [fastai/callback/training.py:24-43]()
- [nbs/18_callback.fp16.ipynb:85-165]()

---

## 4.3 Experiment Tracking

Experiment tracking integrations allow developers to log hyperparameters, training metrics, model architectures, and sample predictions in real time. fastai provides built-in callbacks for major platforms including Weights & Biases (`WandbCallback`) and TensorBoard (`TensorBoardCallback`), as well as support for Azure ML, Comet, and Hugging Face Hub [fastai/callback/wandb.py](), [fastai/callback/tensorboard.py:20-46]().

For guides on setting up loggers, visualizing predictions, and tracking model artifacts, see [Experiment Tracking](#4.3).

Sources:
- [fastai/callback/wandb.py]()
- [fastai/callback/tensorboard.py:20-46]()

---

## Integration of Advanced Features

These advanced subsystems operate as modular `Callback` instances [fastai/callback/fp16.py:28]() that hook into the standard training loop of the `Learner` class. They can be composed seamlessly together—for instance, combining mixed precision training with distributed execution and remote experiment logging [nbs/20a_distributed.ipynb:644-662]().

```mermaid
graph TD
    subgraph "Execution Pipeline"
        A["Learner.fit()"] --> B["MixedPrecision<br>[fastai/callback/fp16.py:28]()"]
        B --> C["WandbCallback<br>[fastai/callback/wandb.py]()"]
        C --> D["DistributedTrainer<br>[fastai/distributed.py:144]()"]
    end
    
    class A,B,C,D bold
```

Sources:
- [fastai/callback/fp16.py:28]()
- [fastai/callback/wandb.py]()
- [fastai/distributed.py:142-144]()

---

