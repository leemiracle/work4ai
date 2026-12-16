<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/RWKV-LM · page 8 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [RWKV-v5/demo-training-prepare-v7-pile.sh](RWKV-v5/demo-training-prepare-v7-pile.sh)
- [RWKV-v5/demo-training-run-v7-pile.sh](RWKV-v5/demo-training-run-v7-pile.sh)

</details>



## Purpose and Scope

This page provides essential information for developers who want to work on the RWKV codebase, contribute improvements, or build custom implementations. It covers the development environment setup, dependency requirements, build processes, and community contribution guidelines.

For detailed information about specific aspects of development:
- Build requirements and CUDA compilation: see [Build and Dependencies](#8.1)
- Codebase organization and file structure: see [Repository Structure](#8.2)
- Training setup and configuration: see [Training Pipeline](#4)
- Model implementations: see [Model Implementations](#3)

## License and Contribution Model

The RWKV project operates under an open-source model with clear licensing and governance:

### License

RWKV is licensed under **Apache License 2.0**, providing permissive terms for use, modification, and distribution. The full license text is available in [LICENSE:1-202]().

**Key permissions:**
- Commercial use allowed
- Modification and distribution permitted
- Patent grant included
- No warranty provided (AS-IS basis)

### Governance

RWKV is a **Linux Foundation AI project**, ensuring:
- Totally free and open development [README.md:15]()
- Community-driven evolution
- Production deployment in major platforms (Windows & Office) [README.md:15]()

### Project Status

```mermaid
graph LR
    subgraph "Project Governance"
        LF["Linux Foundation AI<br/>Project Oversight"]
        Community["RWKV Community<br/>9k+ Discord Members"]
        BlinkDL["BlinkDL (Lead)<br/>Core Development"]
    end
    
    subgraph "Contribution Channels"
        Discord["Discord Server<br/>discord.gg/bDSBUMeFpc"]
        GitHub["GitHub Repository<br/>github.com/BlinkDL/RWKV-LM"]
        Twitter["Twitter Updates<br/>@BlinkDL_AI"]
        Website["RWKV Website<br/>rwkv.com<br/>90+ Papers"]
    end
    
    LF --> BlinkDL
    BlinkDL --> Community
    Community --> Discord
    Community --> GitHub
    Community --> Twitter
    Community --> Website
```

**Sources:** [README.md:1-24]()

## Development Environment Setup

### Supported Python Versions

**Recommended:** Python 3.10+ [README.md:95]()

### Critical Dependency Versions

The RWKV training pipeline has **strict version requirements** to ensure stability and performance:

| Dependency | Version | Status | Notes |
|------------|---------|--------|-------|
| PyTorch | 2.5+ | Required | Use CUDA 12.1+ build [README.md:95,102]() |
| PyTorch Lightning | 1.9.5 | **PINNED** | Exact version required [README.md:95,410]() |
| DeepSpeed | 0.16.8 | Recommended | **Avoid 0.17.x** - causes divergence [README.md:97]() |
| CUDA Toolkit | 12.4+ | Required | For kernel compilation [README.md:95]() |
| Ninja | Latest | Recommended | Fast parallel compilation [README.md:103]() |

**Critical Warnings:**
1. **DeepSpeed 0.17.x has known bugs** causing worse loss or divergence during training [README.md:97]()
2. PyTorch Lightning must be exactly 1.9.5 - other versions cause compatibility issues [README.md:95,410]()
3. Torch 2.x + DeepSpeed combination has "weird bugs" affecting model performance [README.md:410]()

### Installation Commands

```bash
# Install PyTorch with CUDA support (not limited to cu121)
pip install torch --upgrade --extra-index-url https://download.pytorch.org/whl/cu121

# Install exact versions of Lightning and DeepSpeed
pip install pytorch-lightning==1.9.5 deepspeed==0.16.8 ninja --upgrade

# Optional: Install monitoring tools
pip install wandb --upgrade
```

**Sources:** [README.md:95-103]()

### Environment Configuration

```mermaid
graph TB
    subgraph "Python Environment"
        Python["Python 3.10+"]
        PyTorch["PyTorch 2.5+<br/>CUDA 12.1+"]
        Lightning["Lightning 1.9.5<br/>(EXACT VERSION)"]
        DeepSpeed["DeepSpeed 0.16.8<br/>(AVOID 0.17.x)"]
    end
    
    subgraph "Build Tools"
        CUDA["CUDA Toolkit 12.4+<br/>nvcc compiler"]
        Ninja["Ninja Build<br/>Parallel compilation"]
        CPPExtension["torch.utils.cpp_extension<br/>JIT loading"]
    end
    
    subgraph "Optional Tools"
        WandB["Weights & Biases<br/>Experiment tracking"]
        Git["Git<br/>Version control"]
    end
    
    Python --> PyTorch
    PyTorch --> Lightning
    PyTorch --> DeepSpeed
    PyTorch --> CPPExtension
    
    CUDA --> CPPExtension
    Ninja --> CPPExtension
    
    Lightning --> WandB
```

**Sources:** [README.md:95-103,410]()

## CUDA Kernel Compilation

RWKV relies on custom CUDA kernels for efficient WKV operations. These kernels are compiled at runtime using PyTorch's JIT compilation system.

### Compilation Architecture

```mermaid
graph TB
    subgraph "Source Files"
        CUDASource["wkv7_cuda.cu<br/>CUDA kernel implementation"]
        CPPBinding["wkv7_op.cpp<br/>PyTorch binding layer"]
        Macros["Compile-time macros<br/>_C_, _CHUNK_LEN_"]
    end
    
    subgraph "Compilation Process"
        LoadExtension["load_inline()<br/>torch.utils.cpp_extension"]
        NVCCCompiler["NVCC Compiler<br/>CUDA device code"]
        CPPCompiler["C++ Compiler<br/>Host code"]
        LibraryReg["TORCH_LIBRARY<br/>Operator registration"]
    end
    
    subgraph "Runtime Integration"
        AutogradFunc["Autograd Function<br/>Custom forward/backward"]
        TorchOps["torch.ops.wind_backstepping<br/>Callable operations"]
        ModelLayer["RWKV Model Layers<br/>Time-mixing blocks"]
    end
    
    CUDASource --> LoadExtension
    CPPBinding --> LoadExtension
    Macros --> LoadExtension
    
    LoadExtension --> NVCCCompiler
    LoadExtension --> CPPCompiler
    
    NVCCCompiler --> LibraryReg
    CPPCompiler --> LibraryReg
    
    LibraryReg --> TorchOps
    TorchOps --> AutogradFunc
    AutogradFunc --> ModelLayer
```

**Sources:** [RWKV-v5/cuda/wkv7_cuda.cu:1-139](), [RWKV-v5/cuda/wkv7_op.cpp:1-30]()

### Compile-Time Configuration

CUDA kernels use template parameters for optimization:

| Macro | Purpose | Example Values | Impact |
|-------|---------|----------------|--------|
| `_C_` | Head dimension size | 64, 96, 128 | Memory layout, unrolling |
| `_CHUNK_LEN_` | Chunk size for state saving | 64, 128, 256 | Checkpointing frequency |

These macros are injected during compilation and allow the CUDA compiler to optimize for specific configurations [RWKV-v5/cuda/wkv7_cuda.cu:11,44]().

### Kernel Registration

CUDA operations are registered with PyTorch using the `TORCH_LIBRARY` macro:

```cpp
TORCH_LIBRARY(wind_backstepping, m) {
    m.def("forward(...)");
    m.def("backward(...)");
}
```

This creates callable operations accessible via `torch.ops.wind_backstepping.forward()` and `torch.ops.wind_backstepping.backward()` [RWKV-v5/cuda/wkv7_op.cpp:21-29]().

**Sources:** [RWKV-v5/cuda/wkv7_cuda.cu:1-139](), [RWKV-v5/cuda/wkv7_op.cpp:1-30]()

## Version-Specific Development Guidelines

### RWKV-7 as Reference Implementation

**RWKV-7 is the canonical reference implementation** for development and should be used as the baseline for any new work [README.md:27]().

```mermaid
graph LR
    subgraph "Reference Implementation"
        TrainTemp["RWKV-v7/train_temp/<br/>Complete training code<br/>Several hundred lines"]
        DemoScripts["demo-training-*.sh<br/>Prepare & Run scripts"]
        InitWeights["rwkv-init.pth<br/>Initialized weights"]
    end
    
    subgraph "Key Properties"
        Scalable["Readily scalable<br/>Tested 0.1-2.9B"]
        Stable["Spike-free training<br/>Verified stable"]
        PerParam["Per-parameter configs<br/>Init/LR/WD settings"]
    end
    
    subgraph "Implementation Constraints"
        NoSimpleLayer["No simple RWKV-7 layer<br/>Requires full context"]
        HyperDependent["Hyperparameter dependent<br/>Must preserve settings"]
        TaskAdaptation["For new tasks<br/>Study train_temp code"]
    end
    
    TrainTemp --> Scalable
    TrainTemp --> Stable
    TrainTemp --> PerParam
    
    PerParam --> NoSimpleLayer
    NoSimpleLayer --> HyperDependent
    HyperDependent --> TaskAdaptation
```

**Important constraints:**
- RWKV-7 cannot be extracted as a simple "layer" module because proper initialization and hyperparameters are integral to its design [README.md:33-35]()
- Different init/weight decay/learning rate for each parameter is required for stability [README.md:31]()
- FLA RWKV-7 implementations are not yet aligned with reference and will have degraded performance [README.md:29]()

**Sources:** [README.md:27-35]()

### Development Workflow by Version

```mermaid
graph TB
    subgraph "RWKV-7 Development"
        V7Start["Start: train_temp/<br/>reference code"]
        V7Modify["Modify for task<br/>Preserve hyperparameters"]
        V7Test["Test stability<br/>Verify spike-free"]
    end
    
    subgraph "RWKV-5/6 Development"
        V5Start["Start: RWKV-v5/<br/>with --my_testing flag"]
        V5Configure["x060 or x070 variant"]
        V5Train["Standard training<br/>pipeline"]
    end
    
    subgraph "RWKV-4neo Development"
        V4Start["Start: RWKV-v4neo/<br/>production code"]
        V4Features["Multi-head WKV5<br/>JIT compilation"]
        V4Deploy["Deploy to production"]
    end
    
    V7Start --> V7Modify
    V7Modify --> V7Test
    
    V5Start --> V5Configure
    V5Configure --> V5Train
    
    V4Start --> V4Features
    V4Features --> V4Deploy
```

**Sources:** [README.md:27-35,176](), [RWKV-v7/README.md:1-14]()

## Testing and Verification

### Loss Validation

RWKV training includes reference loss curves for validation. The output should match these patterns:

**Expected RWKV-7 loss progression (MiniPile):**
```
Step  Loss     Perplexity  LR         Timestamp
0     4.875856 131.0863   0.00059975 2025-04-24 02:23:42
1     4.028621 56.1834    0.00059899 2025-04-24 02:28:16
2     3.801625 44.7739    0.00059773 2025-04-24 02:32:51
...
11    3.295895 27.0016    0.00056441 2025-04-24 03:14:01
```

The loss curve should be "spike-free" with smooth convergence [README.md:115-127,200-201]().

### Verification Procedures

```mermaid
graph TB
    subgraph "Training Verification"
        CheckLoss["Check train_log.txt<br/>Compare to reference"]
        ValidateSmooth["Validate smoothness<br/>No spikes or divergence"]
        MonitorWandB["Monitor WandB<br/>Real-time metrics"]
    end
    
    subgraph "Model Verification"
        CrossValidate["verify.py<br/>Cross-validate implementations"]
        RNNvsGPT["Compare RNN vs GPT mode<br/>Same outputs"]
        StateConsistency["State consistency<br/>Across tokens"]
    end
    
    subgraph "Output Validation"
        LoadCheckpoint["Load checkpoint<br/>rwkv-*.pth"]
        InferenceTest["Run inference<br/>Multiple modes"]
        SamplingTest["Test sampling<br/>Generation quality"]
    end
    
    CheckLoss --> ValidateSmooth
    ValidateSmooth --> MonitorWandB
    
    CrossValidate --> RNNvsGPT
    RNNvsGPT --> StateConsistency
    
    LoadCheckpoint --> InferenceTest
    InferenceTest --> SamplingTest
```

**Key verification steps:**
1. **Loss validation:** Compare `train_log.txt` against reference curves [README.md:115-127]()
2. **Cross-implementation validation:** Use verification scripts to ensure RNN and GPT modes produce identical outputs
3. **Checkpoint validation:** Ensure model can load and run inference successfully
4. **State consistency:** Verify RNN state propagation maintains numerical stability

**Sources:** [README.md:115-127,200-201]()

### Common Issues and Debugging

**Training spikes (RWKV-6 and earlier):**
- Use `--adam_eps 1e-18` for numerical stability [README.md:269]()
- Set `--beta2 0.95` if spikes occur [README.md:271]()
- Apply `--warmup_steps 20` with modified warmup schedule [README.md:273]()
- Consider upgrading to RWKV-7 (inherently spike-free) [README.md:200,265]()

**DeepSpeed issues:**
- Avoid DeepSpeed 0.17.x - known to cause divergence [README.md:97]()
- Use 0.16.8 or try `--layerwise_lr 0` as potential fix [README.md:97]()

**CUDA compilation issues:**
- Ensure CUDA toolkit matches PyTorch CUDA version
- Check that `ninja` is installed for fast compilation [README.md:103]()
- Verify environment variable `CUDA_HOME` is set correctly

**Sources:** [README.md:97,200,265-275]()

## Repository Structure Overview

The RWKV repository is organized by version, with each version in its own directory. Developers should respect the `.gitignore` settings which exclude large data files and build artifacts [ .gitignore:1-143]().

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md<br/>Main documentation"]
        LICENSE["LICENSE<br/>Apache 2.0"]
        GITIGNORE[".gitignore<br/>Excluded files"]
    end
    
    subgraph "Version Directories"
        V7["RWKV-v7/<br/>Latest 'Goose' version<br/>Inference demos"]
        V5["RWKV-v5/<br/>Training scripts<br/>WKV6 & WKV7 kernels"]
        V4neo["RWKV-v4neo/<br/>Production version<br/>WKV5 multi-head"]
        V4["RWKV-v4/<br/>Legacy reference"]
    end
    
    subgraph "Shared Components"
        Tokenizer["rwkv_vocab_v20230424.txt<br/>Vocabulary file"]
        Images["*.png<br/>Documentation images"]
        Research["Research/<br/>Papers and experiments"]
    end
    
    README -.documents.-> V7
    README -.documents.-> V5
    
    V7 --> Tokenizer
    V5 --> Tokenizer
```

For detailed information about directory organization and file purposes, see [Repository Structure](#8.2).

**Sources:** [README.md:1-658](), [.gitignore:1-143]()

## Contributing to RWKV

### Community Engagement

The RWKV project welcomes contributions and maintains active community channels:

**Primary channels:**
- **Discord:** 9k+ members, active discussions [README.md:7]()
  - Server: https://discord.gg/bDSBUMeFpc
  - Ask for advice on upgrades, implementation questions
  - Get help from the community
  
- **GitHub:** Issue tracking, pull requests
  - Main repository: https://github.com/BlinkDL/RWKV-LM
  - 400+ related projects [README.md:71]()
  
- **Twitter:** Latest news and updates [README.md:5]()
  - Follow: @BlinkDL_AI

### Contribution Types

```mermaid
graph LR
    subgraph "Code Contributions"
        Kernels["CUDA Kernel<br/>Optimizations"]
        Models["Model<br/>Implementations"]
        Training["Training<br/>Infrastructure"]
    end
    
    subgraph "Documentation"
        Wiki["Wiki Pages<br/>Technical docs"]
        Examples["Example Code<br/>Tutorials"]
        Papers["Research Papers<br/>rwkv.com"]
    end
    
    subgraph "Community Projects"
        Inference["Inference Engines<br/>Various platforms"]
        Applications["Applications<br/>GUI, Server, etc"]
        Tools["Tools & Utilities<br/>Data processing"]
    end
```

**Popular community projects:**
- RWKV-Runner: GUI application [README.md:61]()
- ai00_server: Inference server [README.md:63]()
- RWKV-PEFT: LoRA and state tuning [README.md:67,317]()
- RWKV-RLHF: Reinforcement learning [README.md:69]()
- RWKV.cpp: Fast CPU/GPU inference [README.md:315]()
- Vision-RWKV: Vision models [README.md:307]()
- Diffusion-RWKV: Diffusion models [README.md:309]()

**Sources:** [README.md:5-24,61-72,305-327]()

### Getting Help

When working on RWKV:

1. **Review reference implementations** first, especially RWKV-7 train_temp/ [README.md:27]()
2. **Check Discord** for similar questions and discussions [README.md:17]()
3. **Ask the community** for advice on upgrading models or implementations [README.md:17]()
4. **Study existing projects** - 400+ RWKV repositories available [README.md:71,305]()
5. **Funding:** Support for the project can be provided via Ko-fi [ .github/FUNDING.yml:1]().

### Best Practices

1. **Use reference implementations** as baseline [README.md:27]()
2. **Maintain version compatibility** - especially dependency versions [README.md:95-97]()
3. **Validate against reference losses** when training [README.md:115-127]()
4. **Document hyperparameter choices** - critical for reproducibility
5. **Test across modes** - verify both RNN and GPT modes when applicable
6. **Preserve numerical stability** - use float32 for state when needed [README.md:207]()

**Sources:** [README.md:27-35,95-127,207]()

## Advanced Development Topics

### Parameter-Specific Configuration

RWKV-7 requires careful parameter-specific settings for optimal performance. Each parameter type has designated initialization, learning rate multipliers, and weight decay settings:

**Example parameter configuration (1.5B model):**

| Parameter Type | Shape | Learning Rate | Weight Decay | Initialization |
|---------------|--------|---------------|--------------|----------------|
| `emb.weight` | [65536, 2048] | 1x | Yes | See code |
| `blocks.*.att.w0` | [1, 1, 2048] | 2x | No | See code |
| `blocks.*.att.output.weight` | [2048, 2048] | 1x | Yes | Zero |
| `blocks.*.ffn.value.weight` | [2048, 8192] | 1x | Yes | Zero |
| `blocks.*.ln*.weight` | [2048] | 1x | No | 1 or special |

Full parameter table in [README.md:130-174]().

### Custom CUDA Kernel Development

When developing custom CUDA kernels:

1. **Use compile-time templates** for optimization (`_C_`, `_CHUNK_LEN_`) [RWKV-v5/cuda/wkv7_cuda.cu:11]()
2. **Implement both forward and backward** kernels [RWKV-v5/cuda/wkv7_cuda.cu:10,54]()
3. **Use shared memory** for thread communication [RWKV-v5/cuda/wkv7_cuda.cu:15]()
4. **Handle chunk-based state saving** for gradient checkpointing [RWKV-v5/cuda/wkv7_cuda.cu:44-50]()
5. **Register with TORCH_LIBRARY** for PyTorch integration [RWKV-v5/cuda/wkv7_op.cpp:21-24]()
6. **Test numerical stability** - use float32 for accumulations

**Sources:** [RWKV-v5/cuda/wkv7_cuda.cu:1-139](), [RWKV-v5/cuda/wkv7_op.cpp:1-30]()

### Training Script Development

When creating training scripts:

```mermaid
graph TB
    subgraph "Preparation Phase"
        GenerateInit["demo-training-prepare.sh<br/>Generate rwkv-init.pth<br/>Single epoch initialization"]
        ValidateData["Validate data files<br/>.bin + .idx format"]
        ComputeMagic["Compute magic_prime<br/>For dataset size"]
    end
    
    subgraph "Training Phase"
        LoadInit["demo-training-run.sh<br/>Load rwkv-init.pth<br/>or latest checkpoint"]
        ConfigHyperparams["Set hyperparameters<br/>LR schedule, batch size<br/>Weight decay, etc"]
        Monitor["Monitor training<br/>train_log.txt, WandB"]
    end
    
    subgraph "Validation"
        CheckLoss["Compare loss curve<br/>to reference"]
        SaveCheckpoints["Save periodic checkpoints<br/>rwkv-*.pth"]
    end
    
    GenerateInit --> ValidateData
    ValidateData --> ComputeMagic
    ComputeMagic --> LoadInit
    
    LoadInit --> ConfigHyperparams
    ConfigHyperparams --> Monitor
    
    Monitor --> CheckLoss
    CheckLoss --> SaveCheckpoints
```

**Key script components:**
1. **Prepare script:** Generates initial weights, requires CPU-only, single epoch [RWKV-v5/demo-training-prepare-v7-pile.sh:1-29]()
2. **Run script:** Loads initialization and trains with full configuration [RWKV-v5/demo-training-run-v7-pile.sh:1-47]()
3. **Magic prime calculation:** Essential for deterministic shuffling [README.md:184-192]()
4. **Exit tokens:** Defines total training duration [README.md:184-192]()

**Sources:** [RWKV-v5/demo-training-prepare-v7-pile.sh:1-29](), [RWKV-v5/demo-training-run-v7-pile.sh:1-47](), [README.md:184-192]()

## Development Checklist

Before submitting changes or deploying modifications:

- [ ] Environment uses correct dependency versions (Lightning 1.9.5, DeepSpeed 0.16.8)
- [ ] CUDA kernels compile successfully with target configuration
- [ ] Training produces spike-free loss curves matching reference
- [ ] Both RNN and GPT modes verified for consistency (if applicable)
- [ ] State propagation maintains numerical stability (float32 where needed)
- [ ] Parameter-specific configurations preserved (init, LR, weight decay)
- [ ] Code tested with reference implementation as baseline
- [ ] Changes documented with clear comments and citations
- [ ] Community notified on Discord for significant changes

**Sources:** [README.md:27-35,95-127,200-275]()

---

