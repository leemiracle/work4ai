<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/stripedhyena · page 4 Inference Engine · fetched 2026-12-02 -->

# Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [stripedhyena/engine.py](stripedhyena/engine.py)

</details>



The StripedHyena Inference Engine is a specialized component that handles efficient text generation by managing the computational flow through the model's hybrid architecture. This document provides a technical overview of the inference engine's architecture, processing methods, and optimization techniques.

For information about specific prefill mechanisms used in the inference engine, see [Prefill Mechanisms](#4.1). For details on caching strategies, see [Caching Strategies](#4.2).

## Purpose and Role

The inference engine enables efficient text generation using the StripedHyena model by:

1. Managing both parallel processing (for context prefill) and step-by-step processing (for token-by-token generation)
2. Implementing specialized filtering operations (FIR and IIR filters)
3. Providing multiple prefill mechanisms to balance memory usage and computation speed
4. Supporting optimized custom kernels for accelerated inference

```mermaid
flowchart TD
    subgraph "StripedHyena Model"
        IE["HyenaInferenceEngine"] --> PF["Parallel Processing"]
        IE --> SP["Step-by-Step Processing"]
        
        PF --> PF_FIR["parallel_fir()"]
        PF --> PF_IIR["parallel_iir()"]
        
        SP --> SP_FIR["step_fir()"]
        SP --> SP_IIR["step_iir()"]
        
        subgraph "Prefill Methods"
            PM[("Prefill\nMechanisms")]
            PM --> FFT["prefill_via_modal_fft()"]
            PM --> DR["prefill_via_direct_recurrence()"]
        end
        
        PF_IIR --> PM
    end
    
    IE --> CK["Custom Kernels"]
    CK --> FA["FlashAttention-v2"]
    CK --> FFT_CONV["FlashFFTConv"]
    
    subgraph "Caching"
        CP["Inference Parameters"]
        CP --> SD["state_dict"]
    end
    
    IE --> CP
```

Sources: [stripedhyena/engine.py:52-65](), [configs/7b-sh-32k-v1.yml:38-48]()

## Inference Engine Architecture

The `HyenaInferenceEngine` class is the central component that orchestrates the inference process. It manages both parallel processing for sequence prefill and step-by-step processing for autoregressive generation.

```mermaid
classDiagram
    class HyenaInferenceEngine {
        +fir_fn
        +iir_prefill_style
        +layer_idx
        +low_mem_mode
        +parallel_fir()
        +parallel_iir()
        +step_fir()
        +step_iir()
        +prefill_via_direct_recurrence()
        +prefill_via_modal_fft()
    }
    
    class IIR_PREFILL_MODES {
        "recurrence"
        "modal-fft"
        "hybrid-modal-recurrence"
        "modal-scan"
        "canonical-fft"
        "iir-fir-caching"
    }
    
    HyenaInferenceEngine -- IIR_PREFILL_MODES : uses
```

The inference engine handles two primary types of filters:

1. **FIR (Finite Impulse Response) filters**: Implemented through `parallel_fir()` and `step_fir()` methods
2. **IIR (Infinite Impulse Response) filters**: Implemented through `parallel_iir()` and `step_iir()` methods

The engine is initialized with configuration parameters:
- `fir_fn`: A function to compute FIR filter outputs
- `iir_prefill_style`: The method used for prefilling IIR states (e.g., "modal-fft" or "recurrence")
- `layer_idx`: The index of the layer being processed
- `low_mem_mode`: Flag to enable memory-efficient operation at the cost of speed

Sources: [stripedhyena/engine.py:52-65](), [stripedhyena/engine.py:16-23]()

## Parallel Processing

Parallel processing is used during the prefill phase to process the entire input sequence at once. This is faster than step-by-step processing but requires more memory.

### Parallel FIR Processing

The `parallel_fir()` method handles the long convolutional filter in parallel mode:

```mermaid
flowchart LR
    Input["Input Sequence"] --> Layout["Prepare Input Layout"]
    Layout --> Kernel["Dispatch to FIR Kernel"]
    Kernel --> Apply["Apply FIR Filter"]
    Apply --> Handle["Handle Padding"]
    Handle --> Output["Output FIR Result"]
    Handle --> Cache["Cache FIR State for Decoding"]
```

Key operations:
- Prepares input layout for efficient computation
- Dispatches to the appropriate FIR kernel (either custom convolution or standard `nn.functional.conv1d`)
- Handles padding and applies the filter
- Returns both the filtered output and the state needed for subsequent autoregressive generation

Sources: [stripedhyena/engine.py:65-109]()

### Parallel IIR Processing

The `parallel_iir()` method processes the short convolutional filter:

```mermaid
flowchart LR
    Input["z_pre from FIR"] --> Split["Split into x2, x1, v Components"]
    Split --> MultiplyX1V["Multiply x1 * v"]
    MultiplyX1V --> Prefill{"prefill_style?"}
    Prefill -->|"recurrence"| Recurrence["Direct Recurrence"]
    Prefill -->|"fft"| FFT["FFT-based Processing"]
    Recurrence --> CombineY["y = (y + x1v * D) * x2"]
    FFT --> CombineY
    CombineY --> Output["Output IIR Result"]
```

Key operations:
- Splits input into components (`x2`, `x1`, `v`) for processing
- Handles the computation based on the selected prefill style
- For "fft" style, uses FFT-based convolution for efficient computation
- For "recurrence" style, uses explicit recurrence for memory efficiency
- Combines the processed components to produce the final output

Sources: [stripedhyena/engine.py:111-225]()

## Step-by-Step Processing

Step-by-step processing is used during autoregressive generation to process one token at a time, using cached states from previous tokens.

### Step FIR Processing

The `step_fir()` method implements token-by-token processing for the FIR filter:

```mermaid
flowchart LR
    Input["Current Token u"] --> Extract["Extract Filter Coefficients"]
    Extract --> Apply["Apply h0 * u + Sum(fir_state * h)"]
    Apply --> Update["Update FIR State"]
    Update --> Output["Output Token and Updated State"]
```

Key operations:
- Extracts filter coefficients (`h0` and `h`) from weights
- Applies the filter to the current token using the cached state
- Updates the state by rolling previous values and adding the current token
- Returns both the filtered output and the updated state

Sources: [stripedhyena/engine.py:227-241]()

### Step IIR Processing

The `step_iir()` method implements token-by-token processing for the IIR filter:

```mermaid
flowchart LR
    Input["Current Token Components"] --> Multiply["Compute x1v = x1 * v"]
    Multiply --> Convert["Convert Residues and Poles to Complex"]
    Convert --> Update["Update IIR State"]
    Update --> Sum["Sum Residues * State"]
    Sum --> Combine["Combine with Input: y = x2 * (res_state + D * x1v)"]
    Combine --> Output["Output Token and Updated State"]
```

Key operations:
- Computes intermediate value `x1v = x1 * v`
- Converts system parameters (residues and poles) to complex numbers
- Updates the state using the recurrence relation: `state = poles * state + x1v`
- Computes the output as a combination of the state and input
- Returns both the filtered output and the updated state

Sources: [stripedhyena/engine.py:243-261]()

## Prefill Methods

The inference engine supports multiple methods for prefilling the IIR state before autoregressive generation. These methods balance memory usage and computation speed.

### Direct Recurrence Prefill

The `prefill_via_direct_recurrence()` method computes the IIR state via explicit SSM (State Space Model) recurrence:

```mermaid
flowchart TD
    Input["Input x1v"] --> Reshape["Reshape for State Computation"]
    Reshape --> Initialize["Initialize State and Output"]
    Initialize --> Loop["Loop Through Sequence"]
    Loop --> UpdateState["Update State Using Poles"]
    UpdateState --> ComputeOutput["Compute Output Using Residues"]
    ComputeOutput --> NextToken{"More Tokens?"}
    NextToken -->|"Yes"| UpdateState
    NextToken -->|"No"| Store["Store Final State in inference_params"]
    Store --> Return["Return Output"]
```

This is the most memory-efficient prefill method but is slower due to the sequential processing.

Sources: [stripedhyena/engine.py:267-300]()

### Modal FFT Prefill

The `prefill_via_modal_fft()` method computes the IIR state via a single FFT operation:

```mermaid
flowchart TD
    Input["Input x1v and FFT Data"] --> Check{"Using FlashFFT?"}
    Check -->|"Yes"| Flash["Compute with FlashFFTConv"]
    Check -->|"No"| Standard["Compute with Standard FFT"]
    Flash --> Reshape["Reshape State Data"]
    Standard --> FFT["Compute State via FFT"]
    Reshape --> Store["Store State in inference_params"]
    FFT --> Store
```

This method is faster than direct recurrence but uses more memory due to the FFT computations.

Sources: [stripedhyena/engine.py:321-374]()

## Custom Kernels and Optimizations

The StripedHyena inference engine supports several custom kernels to optimize performance:

| Kernel | Required/Compatible | Purpose |
|--------|---------------------|---------|
| FlashAttention-v2 | Required | Accelerates attention computation |
| FusedRMSNorm | Required | Optimizes normalization operations |
| FlashDepthwise | Compatible | Accelerates FIR filter computation |
| FlashFFTConv | Compatible | Optimizes FFT-based convolution for prefill |
| LaughingHyena | Unreleased | Future optimization for decoding |

These optimizations can be enabled through configuration settings and significantly impact inference speed.

```mermaid
flowchart LR
    Config["Model Config"] --> EnableOpt["Enable Optimizations"]
    EnableOpt --> FA["use_flash_attn: True"]
    EnableOpt --> FRN["use_flash_rmsnorm: True"]
    EnableOpt --> FD["use_flash_depthwise: False"]
    EnableOpt --> FFFT["use_flashfft: False"]
    EnableOpt --> LH["use_laughing_hyena: False"]
    
    FA --> IE["HyenaInferenceEngine"]
    FRN --> IE
    FD --> IE
    FFFT --> IE
    LH --> IE
```

Sources: [configs/7b-sh-32k-v1.yml:38-48]()

## Inference Parameters and Caching

The inference engine uses parameter objects to manage state information across processing steps:

1. **InferenceParams**: Stores general inference parameters and states
2. **state_dict**: A dictionary within inference parameters that maps layer indices to their states

During autoregressive generation, these parameters store and update the states of both FIR and IIR filters, allowing efficient token-by-token processing.

```mermaid
flowchart TD
    IP["InferenceParams"] --> SD["state_dict: {layer_idx: state}"]
    SD --> L0["Layer 0 State"]
    SD --> L1["Layer 1 State"]
    SD --> LE["..."]
    
    Engine["HyenaInferenceEngine"] --> Methods["Processing Methods"]
    Methods --> PF["parallel_fir/iir"]
    Methods --> SF["step_fir/iir"]
    
    PF --> Update["Update States"]
    SF --> UseState["Use & Update States"]
    
    Update --> SD
    UseState --> SD
```

Sources: [stripedhyena/engine.py:298-299](), [stripedhyena/engine.py:374]()

## Memory Management

The inference engine includes options for memory management during inference:

- `low_mem_mode`: When enabled, the engine aggressively frees memory after certain operations
- Prefill style selection: Using "recurrence" for prefill uses less memory than "fft" style
- State dtype control: The engine can use different precision for state variables

These options allow users to balance memory usage and computation speed based on their hardware constraints.

Sources: [stripedhyena/engine.py:220-223](), [stripedhyena/engine.py:333]()

---

