<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-stable-diffusion · page 3 Web Runtime · fetched 2026-11-18 -->

# Web Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/local-config.json](web/local-config.json)
- [web/stable_diffusion.html](web/stable_diffusion.html)
- [web/stable_diffusion.js](web/stable_diffusion.js)

</details>



The Web Runtime component represents the browser-side execution environment responsible for loading and running the compiled Stable Diffusion models. This page documents the JavaScript implementation that orchestrates model execution, memory management, and GPU-accelerated inference through WebGPU. For information about how models are compiled for this runtime, see [Build Pipeline](#2).

## Runtime Architecture Overview

The Web Runtime consists of several integrated components that work together to enable Stable Diffusion image generation directly in the browser:

```mermaid
graph TD
    subgraph "Web Runtime Components"
        SDJS["StableDiffusionInstance"] --> Pipeline["Pipeline Classes"]
        Pipeline --> PNDM["TVMPNDMScheduler"]
        Pipeline --> DPM["TVMDPMSolverMultistepScheduler"]
        Pipeline --> Euler["EulerDiscreteScheduler"]
        Pipeline --> ModelFuncs["Model Functions"]
        
        ModelFuncs --> CLIP["clipToTextEmbeddings"]
        ModelFuncs --> UNET["unetLatentsToNoisePred"]
        ModelFuncs --> VAE["vaeToImage"]
        
        TVM["TVM.js Runtime"] --> WebGPU["WebGPU Execution"]
        TVM --> MemoryMgmt["Memory Management"]
        TVM --> ParamCache["Parameter Cache"]
        
        Pipeline --> TVM
    end
    
    User["Browser User"] --> HTML["HTML Interface"]
    HTML --> SDJS
    
    WebGPU --> GPU["GPU Hardware"]
```

Sources: [web/stable_diffusion.js:250-493](), [web/stable_diffusion.js:737-988]()

The Web Runtime employs two main pipeline implementations:
- `StableDiffusionPipeline` for Stable Diffusion 1.5
- `DiffusionXLPipeline` for Stable Diffusion XL

Both are orchestrated by the `StableDiffusionInstance` class which handles initialization, model loading, and execution flow.

## Initialization Sequence

The runtime follows a multi-stage initialization process to prepare the environment for inference:

```mermaid
sequenceDiagram
    participant User
    participant Instance as "StableDiffusionInstance"
    participant TVM as "TVM Runtime"
    participant WebGPU
    participant Cache as "Parameter Cache"
    participant Tokenizer

    User->>Instance: asyncInit()
    Note over Instance: Start initialization
    
    Instance->>Instance: asyncInitConfig()
    Note over Instance: Load configuration from JSON
    
    Instance->>TVM: asyncInitTVM(wasmUrl, cacheUrl)
    TVM->>WebGPU: initWebGPU(device)
    Note over WebGPU: Initialize WebGPU device
    
    TVM->>Cache: fetchNDArrayCache(cacheUrl)
    Note over Cache: Load model parameters
    
    Instance->>Instance: asyncInitPipeline(schedulerConstUrl, tokenizer)
    Instance->>Tokenizer: getTokenizer(tokenizerName)
    Note over Tokenizer: Initialize CLIP tokenizer
    
    Instance->>TVM: createVirtualMachine(device)
    Note over TVM: Create TVM virtual machine
    
    TVM->>TVM: getParamsFromCache(...)
    Note over TVM: Fetch model parameters
    
    TVM->>WebGPU: asyncLoadWebGPUPipelines()
    Note over WebGPU: Prepare WebGPU pipelines
    
    Instance->>User: Ready for inference
```

Sources: [web/stable_diffusion.js:752-898]()

## Scheduler Implementations

The Web Runtime includes three different schedulers that control the diffusion process:

### 1. PNDM Scheduler

The PNDM scheduler (Pseudo Numerical Methods for Diffusion Models) implements a multi-step denoising process with an internal history of noise prediction.

```mermaid
graph TD
    subgraph "TVMPNDMScheduler"
        Input["Sample + Model Output"] --> History["History Management"]
        History --> Step["Step Function"]
        
        Step --> SelectFunc["Select Function Based on Counter"]
        SelectFunc --> Predict["Calculate New Latents"]
        
        Predict --> Output["New Latents"]
    end
```

Sources: [web/stable_diffusion.js:4-102]()

### 2. DPM-Solver Multistep Scheduler

The DPM-Solver Multistep scheduler provides a faster generation process with fewer steps while maintaining quality.

```mermaid
graph TD
    subgraph "TVMDPMSolverMultistepScheduler"
        Input["Sample + Model Output"] --> Convert["Convert Model Output"]
        Convert --> Step["Step Function"]
        
        Step --> ApplyCoefficients["Apply c0, c1, c2 Coefficients"]
        ApplyCoefficients --> SaveHistory["Save Current Output"]
        
        SaveHistory --> Output["New Latents"]
    end
```

Sources: [web/stable_diffusion.js:107-181]()

### 3. Euler Discrete Scheduler

The Euler Discrete scheduler implements a simpler approach with direct stepping based on sigma values.

```mermaid
graph TD
    subgraph "EulerDiscreteScheduler"
        Input["Sample + Model Output"] --> Scale["Scale Model Input"]
        Scale --> Step["Step Function"]
        
        Step --> ApplySigma["Apply Sigma Transition"]
        
        ApplySigma --> Output["New Latents"]
    end
```

Sources: [web/stable_diffusion.js:183-248]()

## Inference Pipeline Execution Flow

The generation process follows a precise sequence of steps, orchestrated by the pipeline classes:

```mermaid
sequenceDiagram
    participant User
    participant SD as "StableDiffusionInstance"
    participant Pipeline as "Pipeline Class"
    participant CLIP as "CLIP Text Encoder"
    participant UNet as "UNet Denoiser"
    participant Scheduler
    participant VAE as "VAE Decoder"
    
    User->>SD: generate()
    
    SD->>Pipeline: generate(prompt, negPrompt, ...)
    
    Note over Pipeline: Text Embedding Stage
    Pipeline->>CLIP: tokenize(prompt)
    Pipeline->>CLIP: clipToTextEmbeddings(tokens)
    CLIP-->>Pipeline: text embeddings
    
    Note over Pipeline: Initial Latent Generation
    Pipeline->>Pipeline: Generate initial random latents
    
    Note over Pipeline: Denoising Loop
    loop For each step in scheduler
        Pipeline->>UNet: unetLatentsToNoisePred(latents, timestep, embeddings)
        UNet-->>Pipeline: noise prediction
        
        Pipeline->>Scheduler: step(modelOutput, sample, counter)
        Scheduler-->>Pipeline: updated latents
        
        opt If rendering intermediate steps
            Pipeline->>VAE: vaeToImage(latents)
            VAE-->>Pipeline: intermediate image
            Pipeline-->>User: Display intermediate image
        end
    end
    
    Note over Pipeline: Final Image Generation
    Pipeline->>VAE: vaeToImage(latents)
    VAE-->>Pipeline: final image
    Pipeline-->>User: Display final image
```

Sources: [web/stable_diffusion.js:344-488](), [web/stable_diffusion.js:591-727]()

## Memory Management

A critical aspect of the Web Runtime is efficient memory management, which is particularly important for browser environments where memory is constrained.

```mermaid
graph TD
    subgraph "Memory Management Techniques"
        BeginScope["tvm.beginScope()"] --> Allocation["Temporary Allocations"]
        Allocation --> EndScope["tvm.endScope()"]
        EndScope --> Recycle["Recycle Memory"]
        
        Detach["tvm.detachFromCurrentScope()"] --> Persist["Persistent Objects"]
        Persist --> ManualDispose["dispose() Method"]
        
        WithScope["tvm.withNewScope(function)"] --> AutoScope["Automatic Scope Management"]
    end
```

The Web Runtime employs several techniques for efficient memory management:

1. **Scoped Memory Management**: Using `beginScope()`/`endScope()` pairs to automatically recycle temporary allocations
2. **Object Detachment**: Using `detachFromCurrentScope()` to preserve objects beyond their allocation scope
3. **Manual Disposal**: Explicit `dispose()` methods on long-lived objects like scheduler instances
4. **Scope Function**: The `withNewScope()` helper that automatically manages the scope for a function execution

Sources: [web/stable_diffusion.js:358-395](), [web/stable_diffusion.js:426-437](), [web/stable_diffusion.js:51-69]()

## WebGPU Integration

The Web Runtime leverages WebGPU for GPU-accelerated model execution:

```mermaid
graph TD
    subgraph "WebGPU Execution Path"
        Init["TVM WebGPU Initialization"] --> Device["WebGPU Device Detection"]
        Device --> Pipelines["WebGPU Pipeline Compilation"]
        Pipelines --> Execution["Model Function Execution"]
        
        Execution --> Sync["Device Synchronization"]
        Sync --> Canvas["Canvas Rendering"]
    end
```

Key aspects of WebGPU integration include:

| Component | Purpose |
|-----------|---------|
| Device Detection | Detects and initializes the WebGPU device |
| Pipeline Compilation | Pre-compiles shader pipelines for efficient execution |
| Function Execution | Executes model functions on GPU |
| Synchronization | Manages GPU/CPU coordination with `device.sync()` |
| Canvas Rendering | Directly renders generated images to HTML canvas |

Sources: [web/stable_diffusion.js:774-800](), [web/stable_diffusion.js:328-330](), [web/stable_diffusion.js:456-457]()

## Pipeline Configuration

The Web Runtime can be configured for different models and schedulers through the user interface:

```mermaid
graph TD
    subgraph "Runtime Configuration"
        Config["stable-diffusion-config.json"] --> Models["Model Selection"]
        Models --> SD15["Stable Diffusion 1.5"]
        Models --> SDXL["Stable Diffusion XL"]
        
        Config --> Schedulers["Scheduler Selection"]
        Schedulers --> DPMSolver["DPM-Solver Multistep"]
        Schedulers --> PNDM["PNDM Scheduler"]
        Schedulers --> Euler["Euler Discrete"]
        
        Config --> Tokenizers["Tokenizer Configuration"]
    end
```

The configuration specifies:
- Available models (SD 1.5, SDXL)
- Scheduler constants and implementations
- WebAssembly module locations
- Parameter cache locations
- Tokenizer sources

Sources: [web/local-config.json:1-17](), [web/stable_diffusion.html:20-50]()

## User Interface Integration

The Web Runtime integrates with the HTML user interface to provide control over the generation process:

```mermaid
graph TD
    subgraph "HTML Interface Integration"
        Interface["stable_diffusion.html"] --> Canvas["canvas Element"]
        Interface --> PromptInput["Prompt Inputs"]
        Interface --> Controls["Generation Controls"]
        
        PromptInput --> Positive["Positive Prompt"]
        PromptInput --> Negative["Negative Prompt"]
        
        Controls --> ModelSelector["Model Selection"]
        Controls --> SchedulerSelector["Scheduler Selection"]
        Controls --> VaeCycle["Intermediate Rendering"]
        
        GlobalEnv["tvmjsGlobalEnv"] --> Instance["StableDiffusionInstance"]
        Interface --> GenerateButton["Generate Button"]
        GenerateButton --> AsyncCall["asyncOnGenerate()"]
    end
```

The user interface provides:
- Text input for prompts and negative prompts
- Model selection dropdown
- Scheduler selection with appropriate options per model
- Progress tracking during generation
- Canvas for displaying the generated image

Sources: [web/stable_diffusion.html:20-96](), [web/stable_diffusion.js:969-988]()

## Performance Considerations

The Web Runtime implements several techniques to optimize performance in the browser environment:

1. **Pipeline Preloading**: Pre-compiles WebGPU pipelines with `asyncLoadWebGPUPipelines()`
2. **Asynchronous Execution**: Uses asynchronous patterns with `await device.sync()` to avoid UI blocking
3. **Selective Rendering**: Only renders intermediate VAE results when explicitly requested
4. **Parameter Caching**: Loads model parameters from optimized cache format
5. **Scope-based Memory Management**: Recycles temporary allocations promptly

These optimizations balance generation quality with browser performance constraints.

Sources: [web/stable_diffusion.js:328-330](), [web/stable_diffusion.js:436-457]()

---

