<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemmlowp · page 6 Kernel System · fetched 2026-11-17 -->

# Kernel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/dispatch_gemm_shape.h](internal/dispatch_gemm_shape.h)
- [internal/kernel.h](internal/kernel.h)
- [internal/kernel_default.h](internal/kernel_default.h)
- [internal/kernel_msa.h](internal/kernel_msa.h)
- [internal/kernel_neon.h](internal/kernel_neon.h)
- [internal/output_msa.h](internal/output_msa.h)
- [internal/pack_msa.h](internal/pack_msa.h)
- [internal/pack_sse.h](internal/pack_sse.h)
- [internal/simd_wrappers_msa.h](internal/simd_wrappers_msa.h)
- [public/bit_depth.h](public/bit_depth.h)
- [standalone/encode.py](standalone/encode.py)
- [standalone/neon-gemm-kernel-benchmark.cc](standalone/neon-gemm-kernel-benchmark.cc)

</details>



The Kernel System provides platform-specific optimized implementations for the core matrix multiplication operations in gemmlowp. This system automatically selects the most efficient kernel implementation based on the target architecture and operand characteristics, while providing a unified interface for the higher-level GEMM execution engine.

For information about the overall GEMM execution flow, see [Core Architecture](#3). For details about the mathematical foundations underlying these kernels, see [Mathematical Foundation](#5).

## Architecture Overview

The kernel system is built around a hierarchical selection mechanism that chooses optimal implementations based on platform capabilities and data characteristics.

**Kernel System Architecture**

```mermaid
graph TB
    subgraph "Kernel Selection Layer"
        DK["DefaultKernel&lt;BitDepthParams&gt;"] --> DKI["DefaultKernelImpl&lt;MaxProduct, IsUnsigned, LhsNonZero&gt;"]
        DKI --> "Platform Detection"
    end
    
    subgraph "Platform Implementations"
        NEON32["NEON_32_Kernel12x4Depth2"] 
        NEON64["NEON_64_Kernel12x8Depth2"]
        MSA["MSA_Kernel12x8Depth2"]
        SSE32["SSE4_32_Kernel4x4Depth2"]
        REF["ReferenceKernel"]
    end
    
    subgraph "Kernel Base Infrastructure"
        KB["KernelBase"] --> RUN["Run()"]
        KB --> NAME["Name()"]
        KF["KernelFormat&lt;Lhs, Rhs&gt;"] --> LHS["LhsFormat"]
        KF --> RHS["RhsFormat"]
    end
    
    subgraph "Data Layout Specifications"
        CF["CellFormat&lt;Width, Depth, Order&gt;"]
        KSF["KernelSideFormat&lt;CellFormat, Cells&gt;"]
        CO["CellOrder:DepthMajor|WidthMajor|Diagonal"]
    end
    
    DKI --> NEON32
    DKI --> NEON64  
    DKI --> MSA
    DKI --> SSE32
    DKI --> REF
    
    NEON32 --> KB
    NEON64 --> KB
    MSA --> KB
    SSE32 --> KB
    REF --> KB
    
    KB --> KF
    KF --> KSF
    KSF --> CF
    CF --> CO
```

Sources: [internal/kernel_default.h:1-112](), [internal/kernel.h:213-229](), [internal/kernel.h:121-179]()

## Kernel Selection System

The kernel selection mechanism uses template specialization to automatically choose the optimal implementation at compile time based on operand characteristics and platform capabilities.

**DefaultKernel Selection Logic**

```mermaid
graph TD
    BD["BitDepthParams"] --> DK["DefaultKernel&lt;BitDepthParams&gt;"]
    DK --> "MaxProduct &lt; 4096?"
    DK --> "IsUnsigned?"  
    DK --> "LhsNonZero?"
    
    subgraph "Template Specialization Chain"
        DKI1["DefaultKernelImpl&lt;false, true, false&gt;"]
        DKI2["DefaultKernelImpl&lt;true, true, false&gt;"]
        DKI3["DefaultKernelImpl&lt;false, true, true&gt;"]
        DKI4["DefaultKernelImpl&lt;false, false, true&gt;"]
    end
    
    DKI1 --> "GEMMLOWP_SET_DEFAULT_KERNEL"
    DKI2 --> "GEMMLOWP_SET_DEFAULT_KERNEL" 
    DKI3 --> "GEMMLOWP_SET_DEFAULT_KERNEL"
    DKI4 --> "GEMMLOWP_SET_DEFAULT_KERNEL"
    
    subgraph "Platform-Specific Macros"
        ARM32["#ifdef GEMMLOWP_NEON_32"]
        ARM64["#ifdef GEMMLOWP_NEON_64"] 
        MIPS["#ifdef GEMMLOWP_MSA"]
        X86["#ifdef GEMMLOWP_SSE4_32"]
    end
```

The selection process evaluates three key characteristics:

| Characteristic | Purpose | Impact |
|---|---|---|
| `MaxProductIsLessThan4096` | Enables optimizations for small operand values | Allows use of 16-bit intermediate accumulators |
| `IsUnsigned` | Determines if operands are unsigned integers | Affects arithmetic overflow handling |
| `LhsNonZero` | Indicates LHS operands exclude zero | Enables signed arithmetic optimizations |

Sources: [internal/kernel_default.h:28-54](), [internal/kernel_default.h:58-110](), [public/bit_depth.h:22-54]()

## Kernel Format and Data Layout

Kernels operate on small matrix blocks with specific data layouts optimized for SIMD operations. The format system describes how data is organized in memory for efficient kernel consumption.

**Kernel Format Hierarchy**

```mermaid
graph TB
    subgraph "Format Components"
        KF["KernelFormat&lt;Lhs, Rhs&gt;"] --> LHS_KSF["Lhs: KernelSideFormat"]
        KF --> RHS_KSF["Rhs: KernelSideFormat"]
        
        LHS_KSF --> LHS_CF["CellFormat&lt;Width, Depth, Order&gt;"]
        LHS_KSF --> LHS_CELLS["Cell Count"]
        
        RHS_KSF --> RHS_CF["CellFormat&lt;Width, Depth, Order&gt;"]  
        RHS_KSF --> RHS_CELLS["Cell Count"]
    end
    
    subgraph "Cell Orders"
        DM["DepthMajor"] --> "LHS: Column-major<br/>RHS: Row-major"
        WM["WidthMajor"] --> "LHS: Row-major<br/>RHS: Column-major" 
        DIAG["Diagonal"] --> "Diagonal traversal pattern"
    end
    
    subgraph "Example: NEON_32_Kernel12x4Depth2"
        EX_LHS["LHS: KernelSideFormat&lt;<br/>CellFormat&lt;4,2&gt;, 3&gt;"]
        EX_RHS["RHS: KernelSideFormat&lt;<br/>CellFormat&lt;4,2&gt;, 1&gt;"]
        EX_LHS --> "3 cells of 4x2"
        EX_RHS --> "1 cell of 4x2"
        EX_LHS --> "Total: 12x2"
        EX_RHS --> "Total: 4x2"
    end
```

### Cell Layout Example

For a `CellFormat<4, 2, DepthMajor>`, the memory layout in the LHS (column-major) would be:

```
0  4
1  5  
2  6
3  7
```

Sources: [internal/kernel.h:121-179](), [internal/kernel.h:84-119](), [internal/kernel_neon.h:34-37]()

## Platform-Specific Implementations

### ARM NEON Kernels

The NEON implementation provides highly optimized kernels for ARM processors, with separate variants for 32-bit and 64-bit architectures.

**NEON Kernel Variants**

```mermaid
graph LR
    subgraph "NEON 32-bit"
        N32_STD["NEON_32_Kernel12x4Depth2"] --> "Standard uint8 kernel"
        N32_12BIT["NEON_32_Kernel12x4Depth2Assuming12BitProducts"] --> "Optimized for small products"
        N32_INT8["NEON_32bit_GEMM_Int8Operands_LhsNonzero"] --> "Signed int8 operands"
    end
    
    subgraph "NEON 64-bit"  
        N64_STD["NEON_64_Kernel12x8Depth2"] --> "Standard 64-bit kernel"
        N64_DOT["NEON_64_Kernel12x8Depth4_dotprod"] --> "ARM v8.2 dot product"
        N64_INT8["NEON_64bit_GEMM_Int8Operands_LhsNonzero"] --> "Signed int8 variant"
    end
```

The NEON kernels use sophisticated register allocation and instruction scheduling. For example, `NEON_32_Kernel12x4Depth2` uses a 12x4 accumulator block stored in 32-bit registers q4-q15, with careful load/store scheduling to maximize throughput.

Sources: [internal/kernel_neon.h:31-292](), [internal/kernel_default.h:67-87]()

### MIPS MSA Kernels  

The MSA (MIPS SIMD Architecture) implementation provides optimized kernels for MIPS processors with MSA extensions.

**MSA Kernel Structure**

```mermaid
graph TB
    subgraph "MSA Implementation"
        MSA_MAIN["MSA_Kernel12x8Depth2"] --> "12x8 accumulator block"
        MSA_INT8["MSA_GEMM_Int8Operands_LhsNonzero"] --> "4x4 int8 optimized"
    end
    
    subgraph "MSA Register Usage"
        MSA_MAIN --> "24 MSA registers (w0-w23)"
        MSA_MAIN --> "dpadd_u.w instructions"
        MSA_MAIN --> "Depth-2 processing"
    end
    
    subgraph "Architecture Compatibility"  
        MIPS32["MIPS32 with MSA"] --> "32-bit addressing"
        MIPS64["MIPS64 with MSA"] --> "64-bit addressing"
    end
```

Sources: [internal/kernel_msa.h:44-272](), [internal/kernel_msa.h:281-427]()

### Intel SSE Kernels

The SSE implementation provides optimized kernels for x86 processors with SSE4 extensions.

| Kernel | Format | Target Architecture |
|---|---|---|
| `SSE4_32_Kernel4x4Depth2` | 4x4 blocks, depth 2 | 32-bit x86 with SSE4 |
| `SSE4_64_Kernel12x4Depth2` | 12x4 blocks, depth 2 | 64-bit x86 with SSE4 |
| `AVX2_64_Kernel24x8Depth2` | 24x8 blocks, depth 2 | 64-bit x86 with AVX2 |

Sources: [internal/kernel_default.h:92-100]()

### Reference Implementation

The reference kernel provides a portable fallback implementation that works on any architecture without SIMD optimizations.

```mermaid
graph TB
    REF["ReferenceKernel"] --> CF["CellFormat&lt;4,16,WidthMajor&gt;"]
    REF --> "Pure C++ implementation"
    REF --> "No SIMD dependencies"
    REF --> "Debugging and verification"
```

Sources: [internal/kernel_default.h:102-109]()

## Integration with GEMM Pipeline

Kernels integrate into the broader GEMM execution pipeline through a standardized interface defined by `KernelBase`.

**Kernel Execution Interface**

```mermaid
graph LR
    subgraph "GEMM Pipeline Integration"
        PACK["Data Packing"] --> KERNEL["Kernel::Run()"]
        KERNEL --> UNPACK["Data Unpacking"]
    end
    
    subgraph "Kernel::Run() Parameters"
        KERNEL --> DST["dst_ptr: result pointer"]
        KERNEL --> STRIDES["dst_row_stride, dst_col_stride"]  
        KERNEL --> LHS_PTR["lhs_ptr: packed LHS data"]
        KERNEL --> RHS_PTR["rhs_ptr: packed RHS data"]
        KERNEL --> DEPTH["start_depth, run_depth"]
    end
```

The `Run()` method signature provides a uniform interface across all kernel implementations:

```cpp
virtual void Run(std::int32_t* dst_ptr, std::size_t dst_row_stride,
                 std::size_t dst_col_stride, const std::uint8_t* lhs_ptr,
                 const std::uint8_t* rhs_ptr, std::size_t start_depth,
                 std::size_t run_depth) const = 0;
```

Sources: [internal/kernel.h:223-226](), [internal/dispatch_gemm_shape.h:199-202]()

---

