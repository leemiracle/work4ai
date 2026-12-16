<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-stable-diffusion · page 2 Build Pipeline · fetched 2026-11-18 -->

# Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.py](build.py)
- [requirements.txt](requirements.txt)
- [walkthrough.ipynb](walkthrough.ipynb)

</details>



The Build Pipeline transforms PyTorch-based Stable Diffusion models into optimized WebGPU-compatible modules that can run entirely in the browser without server support. This page details the process of importing models from HuggingFace, optimizing them through TVM (Apache TVM Unity), and compiling them for web deployment. For details on using the compiled modules, see [Web Runtime](#3).

## Overview of the Build Process

The build pipeline handles the conversion of machine learning models into browser-deployable artifacts through a series of transformations.

```mermaid
flowchart TD
    subgraph "Input"
        PyTorch["PyTorch SD Models"]
        HF["HuggingFace Diffusers"]
    end
    
    subgraph "Build Pipeline"
        Trace["trace_models()"]
        Detach["relax.frontend.detach_params()"]
        Optimize["relax.pipeline.get_pipeline()"]
        Lift["relax.transform.LiftTransformParams()"]
        Split["split_transform_deploy_mod()"]
        BuildFunc["build()"]
        SaveParams["transform_params() & save_params()"]
        SaveScheduler["compute_save_scheduler_consts()"]
    end
    
    subgraph "Output"
        WASM["WebGPU WASM Module"]
        Params["Transformed Parameters"]
        SchedConst["Scheduler Constants"]
    end
    
    PyTorch --> HF
    HF --> Trace
    Trace --> Detach
    Detach --> Optimize
    Optimize --> Lift
    Lift --> Split
    Split --> BuildFunc
    Split --> SaveParams
    Split --> SaveScheduler
    BuildFunc --> WASM
    SaveParams --> Params
    SaveScheduler --> SchedConst
```

**Diagram Title: Build Pipeline Workflow**

Sources: [build.py:74-95](), [build.py:98-125](), [build.py:128-147](), [walkthrough.ipynb]()

## Build Process Components

The build process consists of several key stages, implemented in `build.py`:

| Stage | Description | Key Function |
|-------|-------------|--------------|
| Tracing Models | Imports models from HuggingFace and converts to TVM IRModules | `trace_models()` |
| Parameter Management | Separates model weights from computational graph | `legalize_and_lift_params()` |
| Optimization | Applies TVM optimization passes | `build()` |
| Compilation | Compiles for target platform (WebGPU/CUDA/Metal) | `relax.build()` |

Sources: [build.py:74-169]()

## Model Tracing and Import

The first step imports PyTorch models from HuggingFace's Stable Diffusion implementation and converts them to TVM's intermediate representation (IRModule).

```mermaid
flowchart LR
    subgraph "PyTorch Models"
        CLIP["CLIP Text Encoder"]
        UNet["UNet Denoiser"]
        VAE["VAE Decoder"]
    end
    
    subgraph "Additional Components"
        Concat["concat_embeddings"]
        ImageRGBA["image_to_rgba"]
        Schedulers["scheduler_steps"]
    end
    
    subgraph "TVM Integration"
        Merge["utils.merge_irmodules()"]
        IRMod["IRModule"]
        Detach["relax.frontend.detach_params()"]
        IRParams["IRModule + Parameters"]
    end
    
    CLIP --> Merge
    UNet --> Merge
    VAE --> Merge
    Concat --> Merge
    ImageRGBA --> Merge
    Schedulers --> Merge
    Merge --> IRMod
    IRMod --> Detach
    Detach --> IRParams
```

**Diagram Title: Model Tracing Process**

The model tracing process captures:

1. CLIP Text Encoder: Processes tokenized text prompts into embeddings
2. UNet: The core denoising network that predicts noise
3. VAE: Decoder that converts latent representations to images
4. Various utility functions and scheduler implementations

Sources: [build.py:74-95](), [walkthrough.ipynb:80-486]()

## Parameter Management

A critical aspect of the build pipeline is separating model parameters (weights) from computation. This optimization makes the browser deployment more efficient.

```mermaid
flowchart TD
    subgraph "Parameter Management"
        IRMod["Original IRModule"]
        Params["Model Parameters"]
        DCE["DeadCodeElimination"]
        LiftParams["LiftTransformParams"]
        Bundle["BundleModelParams"]
        Split["split_transform_deploy_mod"]
        ModTransform["mod_transform"]
        ModDeploy["mod_deploy"]
        TransformParams["transform_params()"]
        SaveParams["save_params()"]
    end
    
    IRMod --> DCE
    DCE --> LiftParams
    LiftParams --> Bundle
    Bundle --> Split
    Split --> ModTransform
    Split --> ModDeploy
    ModTransform --> TransformParams
    TransformParams --> SaveParams
```

**Diagram Title: Parameter Lifting and Transformation**

The parameter management process:

1. Separates model weights from computation
2. Lifts parameter transformations to build time
3. Creates two separate modules:
   - A transform module for build-time parameter computation
   - A deploy module that will be compiled for the browser

Sources: [build.py:98-125](), [walkthrough.ipynb:684-837]()

## Optimization and Compilation

After separating and transforming parameters, the pipeline applies TVM's optimization passes to the deploy module.

```mermaid
flowchart LR
    subgraph "Optimization & Compilation"
        ModDeploy["mod_deploy"]
        DB["meta_schedule.database"]
        MSApply["MetaScheduleApplyDatabase"]
        OptModule["Optimized Module"]
        Build["relax.build"]
        Target["Target (WebGPU/CUDA/Metal)"]
        Executable["Compiled Executable"]
        Export["export_library"]
        WASM["WASM/SO Output"]
    end
    
    ModDeploy --> MSApply
    DB --> MSApply
    MSApply --> OptModule
    OptModule --> Build
    Target --> Build
    Build --> Executable
    Executable --> Export
    Export --> WASM
```

**Diagram Title: Module Optimization and Compilation**

The optimization and compilation process:

1. Applies a pre-tuned optimization database to the IRModule
2. Compiles the module for the target platform (WebGPU for browser deployment)
3. Exports the compiled module as a WebAssembly file (.wasm) for web deployment or native library (.so) for local testing

Sources: [build.py:128-147](), [walkthrough.ipynb:983-1112]()

## Build Artifacts and Output

The build pipeline produces several artifacts that are used by the web runtime:

| Artifact | Description | Format | Purpose |
|----------|-------------|--------|---------|
| WebGPU Module | Compiled model code | .wasm | Core computation for browser |
| Transformed Parameters | Model weights | JSON+Binary | Model weights in optimized format |
| Scheduler Constants | Diffusion coefficients | JSON | Control diffusion process |

These artifacts are later loaded by the JavaScript runtime in the browser to execute the Stable Diffusion pipeline.

Sources: [build.py:147-169](), [walkthrough.ipynb:1113-1124]()

## Command-Line Interface

The build pipeline can be executed via command line using `build.py` with the following options:

| Option | Description | Default |
|--------|-------------|---------|
| `--target` | Target platform (auto/webgpu) | auto |
| `--db-path` | Path to optimization database | log_db/ |
| `--artifact-path` | Output directory | dist |
| `--use-cache` | Whether to use cached IRModule | 1 |
| `--debug-dump` | Enable debug dumps | False |

Example usage:
```
python build.py --target webgpu --artifact-path dist
```

Sources: [build.py:14-43](), [build.py:150-169]()

## Build Process Execution Flow

The complete execution flow of the build pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Build as build.py
    participant Trace as trace.py
    participant TVM as tvm/relax
    participant Filesystem
    
    User->>Build: Execute build.py
    Build->>Build: Parse arguments
    
    alt use_cache=0 or no cache exists
        Build->>Trace: trace_models()
        Trace->>TVM: Convert PyTorch models to IRModules
        TVM-->>Build: IRModule + Parameters
        Build->>Build: legalize_and_lift_params()
        Build->>Filesystem: Save cached module
    else use_cache=1 and cache exists
        Build->>Filesystem: Load cached module
    end
    
    Build->>Build: build()
    Build->>TVM: Apply optimization database
    TVM-->>Build: Optimized module
    Build->>TVM: relax.build()
    TVM-->>Build: Compiled executable
    Build->>Filesystem: Save artifacts (WASM, parameters, constants)
    Build-->>User: Build complete
```

**Diagram Title: Build Pipeline Execution Flow**

Sources: [build.py:150-169](), [walkthrough.ipynb:852-1124]()

## Technical Details and Optimizations

The build pipeline incorporates several key optimizations to make Stable Diffusion viable in a browser environment:

1. **Parameter Separation**: Moves model weights out of the computational graph for efficient loading
2. **Computation Lifting**: Performs parameter transformations at build time instead of runtime
3. **Dead Code Elimination**: Removes unused parts of the model
4. **Meta Schedule Optimization**: Applies platform-specific optimizations for WebGPU
5. **Parameter Bundling**: Combines and organizes parameters for faster loading

For more details on specific optimization techniques used in the build pipeline, see [Memory Optimization Techniques](#6.3).

Sources: [build.py:98-125](), [walkthrough.ipynb:684-837]()

## Integration with the Web Runtime

The build pipeline produces artifacts that are consumed by the [Web Runtime](#3) component. The handoff between build and runtime happens through:

1. **WASM Module**: Loaded by TVM.js in the browser
2. **Parameter Files**: Loaded on demand using cached shards
3. **Scheduler Constants**: Loaded at initialization to control the diffusion process

Understanding this interface is critical for maintaining compatibility between build and runtime components.

Sources: [walkthrough.ipynb:1125-1148]()

---

