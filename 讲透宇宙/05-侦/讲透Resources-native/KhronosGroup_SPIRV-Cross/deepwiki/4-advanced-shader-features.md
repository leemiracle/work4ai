<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/SPIRV-Cross · page 4 Advanced Shader Features · fetched 2026-11-16 -->

# Advanced Shader Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk](reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp)
- [reference/shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp.vk](reference/shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp.vk)
- [reference/shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp.vk](reference/shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp.vk)
- [reference/shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp.vk](reference/shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp.vk)
- [reference/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk](reference/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp)
- [shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp](shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp)
- [shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp](shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp)
- [shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp](shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp)
- [shaders/comp/cooperative-matrix.vk.nocompat.comp](shaders/comp/cooperative-matrix.vk.nocompat.comp)

</details>



This document covers how SPIRV-Cross handles modern GPU shader features that go beyond basic graphics and compute operations. These features enable high-performance parallel computing, advanced data types, and hardware-specific optimizations across different target platforms.

For information about basic shader compilation and target language backends, see [Target Language Backends](#3). For compute-specific pipeline features, see [Compute Shader Features](#4.1).

## Subgroup Operations

Subgroup operations allow threads within a GPU's execution unit to communicate and coordinate efficiently. SPIRV-Cross translates SPIR-V subgroup instructions to platform-specific implementations, with particularly sophisticated support for Metal Shading Language through SIMD-group intrinsics.

### Translation Architecture

```mermaid
graph TB
    subgraph "SPIR-V Input"
        A["OpGroupNonUniformBroadcast"] 
        B["OpGroupNonUniformBallot"]
        C["OpGroupNonUniformShuffle"]
        D["OpGroupNonUniformArithmetic"]
    end
    
    subgraph "SPIRV-Cross Processing"
        E["CompilerMSL::emit_subgroup_op"]
        F["subgroup intrinsic mapping"]
        G["platform capability detection"]
    end
    
    subgraph "Metal Output"
        H["simd_broadcast"]
        I["simd_ballot"] 
        J["simd_shuffle"]
        K["simd_sum/simd_product"]
    end
    
    subgraph "Vulkan/GLSL Output"
        L["subgroupBroadcast"]
        M["subgroupBallot"]
        N["subgroupShuffle"] 
        O["subgroupAdd/subgroupMul"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    
    G --> H
    G --> I
    G --> J
    G --> K
    
    G --> L
    G --> M
    G --> N
    G --> O
```

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:1-356](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:1-158]()

### Subgroup Basic Operations

Basic subgroup operations provide fundamental coordination primitives including barriers, election, and subgroup metadata access.

| SPIR-V Operation | Metal Translation | GLSL/Vulkan |
|------------------|------------------|--------------|
| `OpGroupNonUniformElect` | `simd_is_first()` | `subgroupElect()` |
| `OpControlBarrier` | `simdgroup_barrier()` | `subgroupBarrier()` |
| `gl_SubgroupSize` | `thread_execution_width` | `gl_SubgroupSize` |
| `gl_SubgroupInvocationID` | `thread_index_in_simdgroup` | `gl_SubgroupInvocationID` |

The Metal backend generates helper functions with template specializations to handle type conversions, particularly for boolean values that require casting to `ushort`.

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:267-273](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:26-36]()

### Subgroup Ballot Operations

Ballot operations enable bit-level voting and mask manipulation across subgroup threads.

```mermaid
graph LR
    subgraph "Ballot Operations Flow"
        A["spvSubgroupBallot"] --> B["simd_ballot"]
        B --> C["uint4 conversion"]
        C --> D["spvSubgroupBallotBitExtract"]
        D --> E["extract_bits"]
        
        F["spvSubgroupBallotFindLSB"] --> G["ctz + masking"]
        H["spvSubgroupBallotFindMSB"] --> I["clz + masking"]
    end
```

The Metal implementation includes sophisticated bit manipulation functions that handle subgroup sizes up to 128 lanes through `uint4` representation:

- `spvSubgroupBallotBitCount`: Population count with size masking
- `spvSubgroupBallotInclusiveBitCount`: Prefix population count
- `spvSubgroupBallotExclusiveBitCount`: Exclusive prefix population count

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:44-94](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:38-55]()

### Subgroup Shuffle Operations

Shuffle operations provide data exchange patterns between subgroup threads through various addressing modes.

| Operation Type | Metal Implementation | Description |
|----------------|---------------------|-------------|
| Direct shuffle | `simd_shuffle(value, lane)` | Read from specific lane |
| XOR shuffle | `simd_shuffle_xor(value, mask)` | XOR-based lane addressing |
| Up/Down shuffle | `simd_shuffle_up/down(value, delta)` | Relative lane addressing |
| Rotation | `simd_shuffle_rotate_down(value, delta)` | Circular data movement |

Template specializations handle boolean vectors by converting them to `ushort` vectors for Metal compatibility.

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:115-202](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:57-72]()

### Subgroup Arithmetic Operations

Arithmetic reductions perform parallel computations across subgroup threads with support for inclusive/exclusive scans and clustered operations.

```mermaid
graph TB
    subgraph "Reduction Types"
        A["simd_sum"] --> D["Parallel Addition"]
        B["simd_product"] --> D
        C["simd_min/simd_max"] --> D
    end
    
    subgraph "Scan Operations"
        E["simd_prefix_inclusive_sum"] --> F["Prefix Scan"]
        G["simd_prefix_exclusive_sum"] --> F
    end
    
    subgraph "Quad Operations"
        H["quad_sum"] --> I["4-thread Reduction"]
        J["quad_product"] --> I
    end
    
    D --> K["MSL Output"]
    F --> K
    I --> K
```

Metal provides native SIMD intrinsics for most arithmetic operations, while some operations like inclusive/exclusive min/max require fallback implementations on certain Metal versions.

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:309-342](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp:83-139]()

## Cooperative Matrices

Cooperative matrices enable efficient matrix operations distributed across multiple threads, particularly targeting tensor/ML workloads on modern GPUs.

### Matrix Type System

```mermaid
graph TD
    subgraph "Matrix Type Parameters"
        A["ElementType"] --> E["coopmat definition"]
        B["Scope"] --> E
        C["Rows/Columns"] --> E  
        D["MatrixUse"] --> E
    end
    
    subgraph "Matrix Uses"
        F["gl_MatrixUseA"] --> G["Input Matrix A"]
        H["gl_MatrixUseB"] --> I["Input Matrix B"] 
        J["gl_MatrixUseAccumulator"] --> K["Result Matrix C"]
    end
    
    subgraph "Element Types"
        L["float/float16_t"] --> M["Floating Point"]
        N["int/uint"] --> O["Integer Types"]
        P["int16_t/uint16_t"] --> Q["16-bit Types"]
        R["bfloat16_t"] --> S["BFloat16"]
    end
    
    E --> F
    E --> H  
    E --> J
    E --> L
    E --> N
    E --> P
    E --> R
```

Sources: [shaders/comp/cooperative-matrix.vk.nocompat.comp:20-26](), [reference/shaders-msl-no-opt/comp/cooperative-matrix.vk.nocompat.comp.vk:16-24]()

### Matrix Operations

Cooperative matrices support a comprehensive set of operations including loading, storing, arithmetic, and matrix multiplication.

| Operation Category | Functions | Description |
|-------------------|-----------|-------------|
| Memory Operations | `coopMatLoad`, `coopMatStore` | Transfer between memory and matrix |
| Arithmetic | `+`, `-`, `*`, `/` | Element-wise operations |
| Matrix Multiply | `coopMatMulAdd` | Fused multiply-add: C = A*B + C |
| Element Access | `matrix[index]`, `matrix.length()` | Individual element manipulation |
| Construction | `coopmat<type>(scalar)` | Matrix initialization |

The matrix multiply operation supports operand flags for saturation and other matrix-specific behaviors:

```glsl
C = coopMatMulAdd(A, B, C, gl_MatrixOperandsSaturatingAccumulation);
```

Sources: [shaders/comp/cooperative-matrix.vk.nocompat.comp:78-102](), [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk:139-163]()

### Memory Layout Support

Cooperative matrices support multiple memory layouts to accommodate different data organization patterns:

- `gl_CooperativeMatrixLayoutColumnMajor`: Column-major memory layout
- `gl_CooperativeMatrixLayoutRowMajor`: Row-major memory layout  
- Configurable layout through specialization constants

The stride parameter in `coopMatLoad`/`coopMatStore` operations allows for non-contiguous memory access patterns, enabling submatrix operations and padding handling.

Sources: [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk:38-42](), [shaders/comp/cooperative-matrix.vk.nocompat.comp:165-171]()

## Advanced Data Types

SPIRV-Cross supports modern shader data types that enable specialized computational workloads and improved precision/performance trade-offs.

### BFloat16 Support

BFloat16 (Brain Floating Point) provides a 16-bit floating-point format optimized for machine learning workloads with the same exponent range as float32 but reduced mantissa precision.

```mermaid
graph LR
    subgraph "BFloat16 Operations"
        A["bf16vec4 data"] --> B["dot product"]
        B --> C["bfloat16_t result"]
        C --> D["type conversions"]
        
        E["bfloat16BitsToIntEXT"] --> F["bit manipulation"]
        G["intBitsToBFloat16EXT"] --> F
    end
    
    subgraph "Conversion Targets"  
        H["float (f32)"]
        I["double (f64)"]
        J["float16_t (f16)"]
    end
    
    D --> H
    D --> I
    D --> J
```

BFloat16 includes specialized intrinsics for bit manipulation and type conversion, allowing efficient data interchange between different precision domains.

Sources: [shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp:19-37](), [reference/shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp.vk:28-42]()

## Platform-Specific Feature Adaptations

SPIRV-Cross adapts advanced shader features to platform capabilities, with particularly sophisticated handling for Apple's Metal ecosystem.

### Metal Platform Variations

```mermaid
graph TB
    subgraph "Metal Platform Detection"
        A["MSL 2.1+"] --> B["Full SIMD support"]
        C["MSL 2.2 iOS"] --> D["Quad-group fallback"]
        E["MSL 2.3 iOS"] --> F["SIMD with limitations"]
    end
    
    subgraph "Feature Mapping"
        G["simdgroups_per_threadgroup"] --> H["Full subgroup"]
        I["quadgroups_per_threadgroup"] --> J["Quad-only subgroup"] 
        K["thread_execution_width"] --> L["Subgroup size"]
    end
    
    B --> G
    D --> I
    F --> G
    
    G --> M["Desktop Metal"]
    I --> N["iOS Metal (older)"]
    K --> O["Universal"]
```

The Metal backend automatically selects appropriate intrinsics based on platform capabilities:
- Full SIMD-group support on macOS and newer iOS versions
- Quad-group fallback for older iOS devices
- Fixed subgroup sizes where hardware guarantees are available

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp:251-311](), [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp:256-351]()

### Cross-Platform Compatibility

SPIRV-Cross ensures feature compatibility through capability detection and graceful degradation:

- Unsupported subgroup operations generate compilation warnings or alternative implementations
- Cooperative matrices require explicit capability checking in target environments  
- Advanced data types fall back to compatible formats when native support is unavailable

The compiler backends maintain feature matrices to validate operation support and select optimal translation strategies for each target platform.

Sources: [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp:101-124](), [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk:1-14]()

---

