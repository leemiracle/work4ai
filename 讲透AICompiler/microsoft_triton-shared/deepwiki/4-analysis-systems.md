<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/triton-shared · page 4 Analysis Systems · fetched 2026-11-17 -->

# Analysis Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Analysis/OpFoldResultUtils.h](include/triton-shared/Analysis/OpFoldResultUtils.h)
- [include/triton-shared/AnalysisStructured/PtrAnalysis.h](include/triton-shared/AnalysisStructured/PtrAnalysis.h)
- [include/triton-shared/Dialect/TritonStructured/IR/TritonStructuredDialect.td](include/triton-shared/Dialect/TritonStructured/IR/TritonStructuredDialect.td)
- [lib/Analysis/OpFoldResultUtils.cpp](lib/Analysis/OpFoldResultUtils.cpp)
- [lib/Analysis/PtrAnalysis.cpp](lib/Analysis/PtrAnalysis.cpp)
- [lib/AnalysisStructured/PtrAnalysis.cpp](lib/AnalysisStructured/PtrAnalysis.cpp)
- [lib/Dialect/TritonStructured/IR/TritonStructuredOps.cpp](lib/Dialect/TritonStructured/IR/TritonStructuredOps.cpp)
- [test/Conversion/TritonToStructured/gather_scatter_ptr_simple.mlir](test/Conversion/TritonToStructured/gather_scatter_ptr_simple.mlir)
- [test/Conversion/TritonToStructured/masked_ldst_2d.mlir](test/Conversion/TritonToStructured/masked_ldst_2d.mlir)

</details>



The Analysis Systems in triton-shared provide crucial infrastructure for understanding and transforming pointer arithmetic, memory access patterns, and value usage in Triton IR. These systems enable the conversion passes to make informed decisions about how to lower high-level Triton operations to structured representations and ultimately to target dialects like Linalg and MemRef.

For information about the conversion passes that utilize these analysis systems, see [Conversion Systems](#3). For details about specific pointer analysis implementations used during conversion, see [Pointer Analysis](#4.1) and [Mask Analysis](#4.2).

## Overview of Analysis Infrastructure

The analysis systems form the analytical foundation that supports triton-shared's conversion passes. The primary analysis components work together to decode complex pointer arithmetic patterns and enable structured transformations.

```mermaid
graph TB
    subgraph "Analysis Systems Architecture"
        PtrAnalysis["PtrAnalysis<br/>lib/AnalysisStructured/PtrAnalysis.cpp"]
        MaskAnalysis["MaskAnalysis<br/>triton-shared/Analysis/MaskAnalysis.h"]
        UseAnalysis["UseAnalysis<br/>Value Usage Tracking"]
        OpFoldUtils["OpFoldResultUtils<br/>lib/Analysis/OpFoldResultUtils.cpp"]
    end
    
    subgraph "Core Data Structures"
        PtrState["PtrState<br/>Pointer State Representation"]
        MaskState["MaskState<br/>Memory Access Patterns"]
    end
    
    subgraph "Conversion Passes"
        TritonToStructured["TritonToStructuredPass"]
        StructuredToMemref["StructuredToMemrefPass"]
        TritonArithToLinalg["TritonArithToLinalgPass"]
    end
    
    PtrAnalysis --> PtrState
    MaskAnalysis --> MaskState
    PtrAnalysis --> OpFoldUtils
    
    PtrState --> TritonToStructured
    MaskState --> StructuredToMemref
    UseAnalysis --> TritonArithToLinalg
    
    OpFoldUtils --> PtrAnalysis
    OpFoldUtils --> MaskAnalysis
```

**Analysis Systems Integration**

Sources: [lib/AnalysisStructured/PtrAnalysis.cpp:8-18](), [include/triton-shared/AnalysisStructured/PtrAnalysis.h:8-30](), [lib/Analysis/OpFoldResultUtils.cpp:8-18]()

## Pointer Analysis System

The pointer analysis system is the most comprehensive analysis component, responsible for decoding complex pointer arithmetic patterns and creating structured representations that enable efficient lowering to target dialects.

### PtrState Data Structure

The `PtrState` class serves as the central data structure for representing the results of pointer arithmetic analysis:

```mermaid
graph LR
    subgraph "PtrState Structure"
        offsets["offsets: SmallVector&lt;OpFoldResult&gt;<br/>Element-wise offsets"]
        sizes["sizes: SmallVector&lt;OpFoldResult&gt;<br/>Dimension sizes"]  
        strides["strides: SmallVector&lt;OpFoldResult&gt;<br/>Memory strides"]
        shape["shape: SmallVector&lt;OpFoldResult&gt;<br/>Modulo bounds"]
        source["source: Value<br/>Base pointer"]
        scalar["scalar: Value<br/>Scalar component"]
        order["order: SmallVector&lt;int32_t&gt;<br/>Block pointer order"]
    end
    
    subgraph "PtrState Types"
        structured["Structured Pointers<br/>dimIsStructured() == true"]
        unstructured["Unstructured Pointers<br/>For gather/scatter access"]  
        blockptr["Block Pointers<br/>isBlockPtr() == true"]
    end
    
    offsets --> structured
    offsets --> unstructured
    order --> blockptr
    shape --> structured
```

**PtrState Core Methods and Properties**

Sources: [include/triton-shared/AnalysisStructured/PtrAnalysis.h:52-129](), [lib/AnalysisStructured/PtrAnalysis.cpp:44-112]()

### Analysis Visitor Pattern

The `PtrAnalysis` class implements a comprehensive visitor pattern to traverse and analyze different Triton operations:

| Operation Category | Visitor Methods | Purpose |
|-------------------|----------------|---------|
| Arithmetic | `visitOperandAdd`, `visitOperandMul`, `visitOperandRem` | Decode arithmetic operations on pointers |
| Tensor Operations | `visitOperandMakeRange`, `visitOperandExpandDims`, `visitOperandBroadcast`, `visitOperandSplat` | Handle tensor shape manipulations |
| Pointer Operations | `visitOperandAddptr`, `visitOperandMakeTensorPtr` | Process pointer arithmetic and creation |
| Control Flow | `visitOperandForOp`, `rewriteForOp` | Analyze loops and pointer updates |

```mermaid
graph TD
    subgraph "PtrAnalysis Visitor Flow"
        visitOperand["visitOperand(Value, PtrState&)"]
        
        visitAdd["visitOperandAdd<br/>arith::AddIOp"]
        visitMul["visitOperandMul<br/>arith::MulIOp"] 
        visitRem["visitOperandRem<br/>arith::RemSIOp"]
        visitMakeRange["visitOperandMakeRange<br/>triton::MakeRangeOp"]
        visitAddPtr["visitOperandAddptr<br/>triton::AddPtrOp"]
        visitSplat["visitOperandSplat<br/>triton::SplatOp"]
        
        addState["PtrState::addState<br/>Combine two pointer states"]
        mulState["PtrState::mulState<br/>Scale pointer state"]
        rebuildGatherScatter["rebuildAsGatherScatter<br/>Handle unstructured access"]
    end
    
    visitOperand --> visitAdd
    visitOperand --> visitMul
    visitOperand --> visitRem
    visitOperand --> visitMakeRange
    visitOperand --> visitAddPtr
    visitOperand --> visitSplat
    
    visitAdd --> addState
    visitMul --> mulState
    visitRem --> rebuildGatherScatter
```

**Analysis Operation Dispatch**

Sources: [lib/AnalysisStructured/PtrAnalysis.cpp:629-675](), [lib/AnalysisStructured/PtrAnalysis.cpp:677-716](), [lib/AnalysisStructured/PtrAnalysis.cpp:718-797]()

### Structured vs Unstructured Analysis

The pointer analysis system supports two distinct analysis modes for handling different access patterns:

```mermaid
graph TB
    subgraph "Analysis Modes"
        structured["Structured Analysis<br/>isAnalysisingUnstructured = false"]
        unstructured["Unstructured Analysis<br/>isAnalysisingUnstructured = true"]
    end
    
    subgraph "Structured Patterns"
        contiguous["Contiguous Access<br/>Regular stride patterns"]
        modulo["Modulo Operations<br/>Wraparound behavior"]
        blockptr["Block Pointers<br/>tt.make_tensor_ptr"]
    end
    
    subgraph "Unstructured Patterns"  
        gather["Gather Operations<br/>Indirect memory access"]
        scatter["Scatter Operations<br/>Sparse writes"]
        irregular["Irregular Patterns<br/>Complex offset tensors"]
    end
    
    structured --> contiguous
    structured --> modulo  
    structured --> blockptr
    
    unstructured --> gather
    unstructured --> scatter
    unstructured --> irregular
    
    contiguous --> |"createTTSMakeTensorPtrOp"| TTSMakePtr["tts::MakeTensorPtrOp"]
    gather --> |"createTTSMakeGatherScatterTensorPtrOp"| TTSGatherPtr["tts::MakeGatherScatterTensorPtrOp"]
```

**Dual-Mode Analysis Architecture**

Sources: [lib/AnalysisStructured/PtrAnalysis.cpp:152-188](), [lib/AnalysisStructured/PtrAnalysis.cpp:564-627](), [lib/AnalysisStructured/PtrAnalysis.cpp:583-627]()

## Supporting Analysis Utilities

### OpFoldResult Utilities

The `OpFoldResultUtils` module provides essential utilities for working with MLIR's `OpFoldResult` type, which represents values that can be either compile-time constants or runtime values:

| Utility Function | Purpose | Usage in Analysis |
|-----------------|---------|------------------|
| `getIntAttr` | Extract integer constants | Detecting static offsets and strides |
| `hasConstZero` | Check for zero constants | Optimizing trivial cases |
| `addOFRs`, `mulOFRs` | Arithmetic on mixed values | Combining pointer state components |
| `ofrToIndexValue` | Convert to runtime values | Generating analysis results |
| `expandOFRIndex` | Type-aware expansion | Handling tensor type conversions |

```mermaid
graph LR
    subgraph "OpFoldResult Processing"
        input["OpFoldResult<br/>(Attribute | Value)"]
        
        constPath["Constant Path<br/>IntegerAttr"]
        valuePath["Runtime Path<br/>Value"]
        
        constOps["Constant Folding<br/>Compile-time arithmetic"]
        runtimeOps["Runtime Operations<br/>arith.addi, arith.muli"]
        
        result["OpFoldResult<br/>Optimized representation"]
    end
    
    input --> constPath
    input --> valuePath
    
    constPath --> constOps
    valuePath --> runtimeOps
    
    constOps --> result
    runtimeOps --> result
```

**OpFoldResult Utility Functions**

Sources: [lib/Analysis/OpFoldResultUtils.cpp:22-53](), [lib/Analysis/OpFoldResultUtils.cpp:165-196](), [lib/Analysis/OpFoldResultUtils.cpp:230-281]()

## Integration with Conversion Infrastructure

The analysis systems integrate tightly with triton-shared's conversion passes, providing the analytical foundation for transformation decisions:

```mermaid
graph TB
    subgraph "Analysis to Conversion Flow"
        analysis["PtrAnalysis<br/>Decode pointer arithmetic"]
        rewrite["Analysis Rewrite Methods"]
        conversion["Conversion Passes"]
        target["Target Operations"]
    end
    
    subgraph "Rewrite Methods"
        rewriteAddPtr["rewriteAddptrOp<br/>Transform tt.addptr"]
        rewriteLoad["rewriteLoadOp<br/>Transform tt.load"]  
        rewriteStore["rewriteStoreOp<br/>Transform tt.store"]
        rewriteFor["rewriteForOp<br/>Transform scf.for"]
    end
    
    subgraph "Target Operations"
        ttsMakePtr["tts.make_tptr<br/>Structured pointers"]
        ttsGatherPtr["tts.make_gather_scatter_tptr<br/>Unstructured access"]
        ttsLoad["tts.load<br/>Structured load"]
        ttsStore["tts.store<br/>Structured store"]
    end
    
    analysis --> rewrite
    rewrite --> rewriteAddPtr
    rewrite --> rewriteLoad
    rewrite --> rewriteStore  
    rewrite --> rewriteFor
    
    rewriteAddPtr --> ttsMakePtr
    rewriteAddPtr --> ttsGatherPtr
    rewriteLoad --> ttsLoad
    rewriteStore --> ttsStore
    
    conversion --> target
```

**Analysis-Driven Transformation Pipeline**

Sources: [lib/AnalysisStructured/PtrAnalysis.cpp:1345-1372](), [lib/AnalysisStructured/PtrAnalysis.cpp:1526-1572](), [lib/AnalysisStructured/PtrAnalysis.cpp:1629-1675]()

The analysis systems serve as the foundation for triton-shared's ability to understand and transform complex Triton pointer arithmetic into structured representations that can be efficiently lowered to target execution platforms.

---

