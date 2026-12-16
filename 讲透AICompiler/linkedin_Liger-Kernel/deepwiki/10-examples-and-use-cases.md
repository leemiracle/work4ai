<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 10 Examples and Use Cases · fetched 2026-11-17 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Examples.md](docs/Examples.md)
- [examples/alignment/run_orpo.py](examples/alignment/run_orpo.py)
- [examples/huggingface/README.md](examples/huggingface/README.md)
- [examples/huggingface/callback.py](examples/huggingface/callback.py)
- [examples/huggingface/config/fsdp_config.json](examples/huggingface/config/fsdp_config.json)
- [examples/huggingface/training.py](examples/huggingface/training.py)
- [examples/huggingface/training_multimodal.py](examples/huggingface/training_multimodal.py)
- [examples/lightning/README.md](examples/lightning/README.md)
- [examples/lightning/requirements.txt](examples/lightning/requirements.txt)
- [examples/lightning/training.py](examples/lightning/training.py)
- [examples/medusa/callback.py](examples/medusa/callback.py)
- [examples/medusa/fsdp/acc-fsdp.conf](examples/medusa/fsdp/acc-fsdp.conf)
- [examples/medusa/medusa_util.py](examples/medusa/medusa_util.py)
- [examples/medusa/requirements.txt](examples/medusa/requirements.txt)
- [examples/medusa/scripts/llama3_8b_medusa.sh](examples/medusa/scripts/llama3_8b_medusa.sh)
- [examples/medusa/train.py](examples/medusa/train.py)

</details>



The Liger Kernel project provides a comprehensive set of examples demonstrating how to integrate memory-efficient Triton kernels into modern LLM training workflows. These examples cover a range of scenarios, from standard supervised fine-tuning (SFT) using popular frameworks to advanced use cases like multimodal training, preference alignment, and speculative decoding.

### Integration Frameworks

Liger Kernel is designed to be framework-agnostic but provides deep integration for the most common ecosystems in the AI community. The examples demonstrate how to achieve significant memory savings and throughput improvements with minimal code changes.

#### HuggingFace and Lightning
The examples showcase integration with:
*   **HuggingFace Transformers/TRL**: Using `AutoLigerKernelForCausalLM` [examples/huggingface/training.py:47-56]() or manual monkey patching [examples/huggingface/training_multimodal.py:48-55]() to wrap models like Llama, Qwen, and Gemma.
*   **PyTorch Lightning**: Demonstrating how to use Liger Kernel within a `LightningModule` [examples/lightning/training.py:67-80]() while utilizing distributed strategies like FSDP and DeepSpeed [examples/lightning/training.py:13-16]().
*   **Efficiency Callbacks**: Custom `EfficiencyCallback` implementations [examples/huggingface/callback.py:92-108]() are provided to track throughput (TPS) and peak memory usage [examples/huggingface/callback.py:215-230]() during training.

For details, see [HuggingFace and Lightning Examples](#10.1).

#### Multimodal Training
Support for vision-language models is demonstrated using `Qwen2-VL` [examples/huggingface/training_multimodal.py:28-63](). These examples highlight how Liger Kernel handles specific multimodal requirements, such as ignoring image token indices during loss computation [examples/huggingface/training_multimodal.py:148-150]().

### Advanced Use Cases

Beyond standard next-token prediction, Liger Kernel supports specialized training objectives and architectural extensions.

#### Alignment Training
Liger Kernel provides optimized trainers for preference alignment, such as `LigerORPOTrainer` [examples/alignment/run_orpo.py:8-33](). These trainers leverage chunked loss implementations to reduce the memory overhead typically associated with alignment algorithms like ORPO.

#### Speculative Decoding (Medusa)
The Medusa example demonstrates how to apply Liger's `LigerFusedLinearCrossEntropyLoss` [examples/medusa/medusa_util.py:13]() to models with multiple prediction heads [examples/medusa/medusa_util.py:109-118](). This setup allows for training speculative decoding heads while maintaining the memory efficiency of fused kernels [examples/medusa/medusa_util.py:179-190]().

For details, see [Alignment and Speculative Decoding Examples](#10.2).

### System Overview: Training Integration

The following diagram illustrates how Liger Kernel entities bridge the gap between user training scripts and optimized hardware execution.

**Training Workflow and Code Entities**
```mermaid
graph TD
    subgraph "User Space"
        Script["training.py"]
        Args["CustomArguments / Args"]
    end

    subgraph "Liger Kernel Integration"
        AutoLiger["AutoLigerKernelForCausalLM"]
        Patch["monkey_patch.apply_liger_kernel_to_*"]
        FusedLoss["LigerFusedLinearCrossEntropyLoss"]
    end

    subgraph "Frameworks"
        SFT["trl.SFTTrainer"]
        LTrainer["lightning.pytorch.Trainer"]
        FSDP["FSDPStrategy / DeepSpeedStrategy"]
    end

    Script --> Args
    Script --> AutoLiger
    AutoLiger -.-> Patch
    Script --> SFT
    Script --> LTrainer
    SFT --> FusedLoss
    LTrainer --> FSDP
```
**Sources:** [examples/huggingface/training.py:47-74](), [examples/lightning/training.py:78-84](), [examples/medusa/medusa_util.py:13-102]()

### Speculative Decoding Integration

The Medusa implementation serves as a primary example of extending Liger Kernel to custom architectures.

**Medusa Multi-Head Loss Architecture**
```mermaid
graph LR
    subgraph "Model Architecture"
        Base["Base Model (Llama/Qwen)"]
        MedusaHeads["nn.ModuleList (medusa_head)"]
    end

    subgraph "Loss Computation"
        LigerFLCE["LigerFusedLinearCrossEntropyLoss"]
        Contrib["calculate_loss_contribution"]
    end

    Base --> MedusaHeads
    MedusaHeads --> LigerFLCE
    LigerFLCE --> Contrib
    Contrib --> TotalLoss["Final Scalar Loss"]
```
**Sources:** [examples/medusa/medusa_util.py:87-126](), [examples/medusa/medusa_util.py:73-84](), [examples/medusa/medusa_util.py:179-200]()

### Summary of Example Components

| Component | File Reference | Purpose |
| :--- | :--- | :--- |
| **HuggingFace SFT** | [examples/huggingface/training.py]() | Standard supervised fine-tuning with Llama/Qwen. |
| **Lightning FSDP** | [examples/lightning/training.py]() | Distributed training with PyTorch Lightning and FSDP. |
| **Multimodal** | [examples/huggingface/training_multimodal.py]() | Training Qwen2-VL with optimized kernels. |
| **ORPO Alignment** | [examples/alignment/run_orpo.py]() | Memory-efficient Odds Ratio Preference Optimization. |
| **Medusa Heads** | [examples/medusa/train.py]() | Training multiple heads for speculative decoding. |
| **Efficiency Metrics** | [examples/huggingface/callback.py]() | Tracking memory and throughput gains. |

**Sources:** [examples/huggingface/training.py:1-79](), [examples/lightning/training.py:1-105](), [examples/huggingface/training_multimodal.py:1-169](), [examples/alignment/run_orpo.py:1-35](), [examples/medusa/train.py:1-193](), [examples/huggingface/callback.py:1-230]()

---

