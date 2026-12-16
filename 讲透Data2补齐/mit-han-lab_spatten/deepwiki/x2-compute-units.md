<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · extra page Compute Units · fetched 2026-11-22 -->

# Compute Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala](spatten_hardware/hardware/src/main/scala/spatten/BMR.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala](spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala](spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala](spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala)

</details>



This page documents the computational units that perform arithmetic operations in the SpAtten hardware accelerator. These units implement the core mathematical operations of the attention mechanism: query-key dot products, score normalization, and attention-weighted value aggregation.

For information about the overall hardware pipeline and how these units are orchestrated, see [SpAttenController](#4.2.1). For memory access operations, see [Matrix Fetcher](#4.2.3).

## Overview

The SpAtten accelerator includes three primary compute units that implement the attention calculation:

| Component | Operation | Input | Output | Implementation |
|-----------|-----------|-------|--------|----------------|
| `DotProduct` | Q·K computation | Query vector + Key matrix | Attention scores | BMR with addition reduction |
| `Softmax` | Score normalization | Raw scores | Normalized probabilities | Currently passthrough (dummy) |
| `MultiplyValue` | Attention·V computation | Scores + Value matrix | Weighted aggregation | BMR with accumulation |

These units share a common underlying primitive called **BMR** (Broadcast-Multiply-Reduce) that provides a configurable pattern for parallel multiply-accumulate operations. The BMR primitive is instantiated with different configurations for dot product versus value multiplication, enabling hardware reuse while supporting different dataflow patterns.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala:1-62](), [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:1-67](), [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:1-136]()

## BMR Primitive: Broadcast-Multiply-Reduce

### Architecture

The BMR primitive implements a three-stage pipeline that broadcasts inputs, performs parallel multiplications, and hierarchically reduces results. This pattern is fundamental to both dot product and weighted sum operations.

```mermaid
graph TB
    subgraph "BMR Three-Stage Pipeline"
        INPUT["BMR.Request<br/>src1[sizeIn]<br/>src2[numMultipliers]<br/>num_broadcast"]
        
        subgraph Stage1["Stage 1: Broadcast"]
            BROADCAST["Broadcast Component<br/>Replicate src1 elements"]
            REVBIT1["Optional Bit-Reversal<br/>Permutation"]
        end
        
        subgraph Stage2["Stage 2: Parallel Multiply"]
            ALUARRAY["ALUArray<br/>numMultipliers ALUs<br/>aluName operation"]
        end
        
        subgraph Stage3["Stage 3: Hierarchical Reduce"]
            REVBIT2["Optional Bit-Reversal<br/>Permutation"]
            REDTREE["ReductionTree<br/>Apply reduceFunc"]
        end
        
        OUTPUT["BMR.Response<br/>results[sizeOut]"]
    end
    
    INPUT --> BROADCAST
    BROADCAST --> REVBIT1
    REVBIT1 --> ALUARRAY
    ALUARRAY --> REVBIT2
    REVBIT2 --> REDTREE
    REDTREE --> OUTPUT
    
    style BROADCAST fill:#f9f9f9
    style ALUARRAY fill:#f9f9f9
    style REDTREE fill:#f9f9f9
```

**Diagram: BMR Three-Stage Pipeline Architecture**

The BMR configuration determines the behavior of each stage:

- **`numMultipliers`**: Total number of parallel ALUs (must be power of 2)
- **`minBroadcast`**: Minimum broadcast factor (determines `sizeIn = numMultipliers / minBroadcast`)
- **`maxBroadcast`**: Maximum broadcast factor (determines `sizeOut`)
- **`aluName`**: ALU operation (e.g., `"FixedMult"` for multiplication)
- **`reduceFunc`**: Reduction function (e.g., addition: `(x, y) => x + y`)
- **`useRevbit`**: Enable bit-reversal permutation for data reordering

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:8-33]()

### Stage Details

#### Stage 1: Broadcast

The broadcast stage replicates elements from `src1` according to `num_broadcast`. The `Broadcast` component [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:67-93]() handles dynamic broadcast factors between `minBroadcast` and `maxBroadcast`.

When `useRevbit=true`, a bit-reversal permutation is applied [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:59-65, 75-80]() to reorder data elements. This is used by `MultiplyValue` to achieve the correct data layout for reduction.

#### Stage 2: ALU Array

The `ALUArray` component [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:95-111]() instantiates `numMultipliers` parallel ALUs that execute the configured operation (typically fixed-point multiplication). Each ALU computes `src1[i] ⊗ src2[i]` where ⊗ is the specified operation.

#### Stage 3: Reduction Tree

The `ReductionTree` [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:113-134]() hierarchically applies the `reduceFunc` to produce the final output. For addition reduction, this implements a tree-adder structure that sums groups of multiplier results.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BMR.scala:67-136]()

## DotProduct Unit

The `DotProduct` component computes attention scores by calculating dot products between a query vector and multiple key vectors.

### Configuration

```mermaid
graph LR
    subgraph "DotProduct BMR Configuration"
        CONFIG["BMR.Config<br/>numMultipliers<br/>minBroadcast = numMultipliers/sizeD<br/>maxBroadcast = numMultipliers/minD<br/>useRevbit = false<br/>aluName = FixedMult<br/>reduceFunc = addition"]
    end
    
    subgraph "Request Flow"
        REQ["DotProduct.Request<br/>query[sizeD]<br/>key[numMultipliers]<br/>size_d"]
        BMRREQ["BMR.Request<br/>src1 ← query<br/>src2 ← key<br/>num_broadcast ← numMultipliers/sizeD"]
    end
    
    subgraph "Response Flow"
        BMRRESP["BMR.Response<br/>results[numMultipliers/minD]"]
        RESP["DotProduct.Response<br/>results[numSoftMaxUnit]"]
    end
    
    REQ --> BMRREQ
    CONFIG --> BMRREQ
    BMRREQ --> BMRRESP
    BMRRESP --> RESP
```

**Diagram: DotProduct BMR Configuration and Dataflow**

### Operation

The dot product operation computes `Q·K^T` where:
- Query `Q` is a vector of dimension `sizeD`
- Keys `K` form a matrix with `numMultipliers` elements (representing multiple key vectors)

The BMR configuration broadcasts each query element to match against multiple key elements, multiplies them, and reduces by summation to produce dot products. The output dimension is `numSoftMaxUnit`, which equals `numMultipliers/minD`.

**Key Implementation Detail:** The `num_broadcast` parameter is hardcoded to `numMultipliers/sizeD` [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala:51](), though the comment notes it should ideally use the dynamic `size_d` value to support variable embedding dimensions.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala:22-62]()

## Softmax Unit

The `Softmax` component is responsible for normalizing attention scores into probabilities. However, the current implementation is a **dummy passthrough** module due to floating-point IP limitations in Verilator simulation.

### Current Implementation

```scala
// Lines 17-34 of Softmax.scala
io.resp.translateFrom(io.req) { (to, from) => 
    to.fragment.results := from.fragment.data
    to.fragment.context := from.fragment.context
    to.last := from.last
}
```

The current implementation simply copies input data to output without any transformation [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:30-34](). The component accepts `Vec(genFix(), numSoftMaxUnit)` as input and produces the same structure as output.

### Planned Implementation

The file contains a commented-out implementation [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:35-195]() that would perform true softmax computation:

```mermaid
graph TB
    INPUT["Input Data<br/>data[numSoftMaxUnit]"]
    
    subgraph "Softmax Pipeline (Commented Out)"
        FINDMAX["Stage 1: Find Maximum<br/>StreamStatistics with Max"]
        SUBTRACT["Stage 2: Subtract Max<br/>Stabilize for exponent"]
        EXPLUT["Stage 3: Exponent LUT<br/>Split into top/bottom bits"]
        MULT["Stage 4: Multiply<br/>Combine exp parts"]
        SUM["Stage 5: Compute Sum<br/>StreamStatistics with Add"]
        DIV["Stage 6: Divide<br/>Normalize by sum"]
    end
    
    OUTPUT["Output Probabilities<br/>results[numSoftMaxUnit]"]
    CURRENT["Current: Direct Passthrough"]
    
    INPUT --> FINDMAX
    FINDMAX --> SUBTRACT
    SUBTRACT --> EXPLUT
    EXPLUT --> MULT
    MULT --> SUM
    SUM --> DIV
    DIV --> OUTPUT
    
    INPUT -.Actual.-> CURRENT
    CURRENT -.Implementation.-> OUTPUT
    
    style CURRENT fill:#f9f9f9
```

**Diagram: Softmax Implementation (Planned vs. Current)**

The commented implementation includes:
- **`StreamStatistics`** helper for computing max/sum over streaming data
- **Exponent LUTs** for computing e^x using table lookup
- **ALUArray** for parallel arithmetic operations

**Area/Power Consideration:** External area and power numbers are used to evaluate the cost of softmax in the overall design, even though the functional implementation is disabled [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:18-19]().

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:1-196]()

## MultiplyValue Unit

The `MultiplyValue` component performs the final attention computation by multiplying normalized attention scores with value vectors to produce the weighted output.

### Architecture

```mermaid
graph TB
    INPUT["MultiplyValue.Request<br/>scores[numSoftMaxUnit]<br/>values[numMultipliers]<br/>size_d"]
    
    subgraph "BMR Stage"
        BMRCONFIG["BMR.Config<br/>minBroadcast = minD<br/>maxBroadcast = sizeD<br/>useRevbit = true"]
        BMR["BMR Instance<br/>src1 ← scores<br/>src2 ← values<br/>num_broadcast ← size_d"]
        BMROUT["BMR Output<br/>partial_results[sizeD]"]
    end
    
    subgraph "Accumulation Stage"
        SUMREGS["Sum Registers<br/>sum[sizeD]"]
        ACCUM["Accumulator Logic<br/>sum[i] += partial_results[i]"]
        LASTCHECK{"context.last?"}
    end
    
    OUTPUT["MultiplyValue.Response<br/>results[sizeD]"]
    
    INPUT --> BMR
    BMRCONFIG --> BMR
    BMR --> BMROUT
    BMROUT --> ACCUM
    ACCUM --> SUMREGS
    SUMREGS --> ACCUM
    ACCUM --> LASTCHECK
    LASTCHECK -->|Yes| OUTPUT
    LASTCHECK -->|No| SUMREGS
    
    style BMR fill:#f9f9f9
    style ACCUM fill:#f9f9f9
```

**Diagram: MultiplyValue Architecture with BMR and Accumulation**

### Configuration Differences from DotProduct

The `MultiplyValue` BMR configuration differs critically from `DotProduct`:

| Parameter | DotProduct | MultiplyValue | Reason |
|-----------|------------|---------------|--------|
| `minBroadcast` | `numMultipliers/sizeD` | `minD` | Different broadcast pattern |
| `maxBroadcast` | `numMultipliers/minD` | `sizeD` | Different reduction pattern |
| `useRevbit` | `false` | `true` | Requires data reordering for correct reduction |
| `src1` | Query vector | Attention scores | Different operands |
| `src2` | Key vectors | Value vectors | Different operands |

The `useRevbit=true` setting is essential for `MultiplyValue` [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:34]() because it ensures the broadcast and reduction stages operate on the correct data layout for computing weighted sums across the embedding dimension.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:31-45]()

### Accumulation Mechanism

The accumulation stage [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:47-66]() maintains running sums across multiple input fragments:

```scala
// Simplified from lines 50-60
val sum = Vec(Reg(genFix()) init(0), sizeD)

when (input.fire) {
    for (i <- 0 until sizeD) {
        when (input.context.last) {
            sum(i) := 0  // Reset on last fragment
        } otherwise {
            sum(i) := sum(i) + input.results(i)  // Accumulate
        }
    }
}
```

This accumulation is necessary because the attention computation may process keys/values in multiple batches (fragments). Each fragment contributes a partial sum, and the final result is only output when `context.last=true` [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:62]().

The output combines the accumulated sum with the current fragment's result: `output = sum + partial_results` [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:63]().

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:47-67]()

## Data Type Considerations

All compute units operate on fixed-point arithmetic using `genFix()` from the global `SpAttenConfig`. The fixed-point representation enables:

- Hardware-efficient multiply-accumulate operations
- Deterministic simulation in Verilator
- Area/power advantages over floating-point

The softmax unit's passthrough implementation is a direct consequence of this choice, as true softmax requires exponential and division operations that are challenging in fixed-point. The external evaluation approach allows the design to proceed with fixed-point arithmetic while accounting for the cost of softmax through separate analysis.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/DotProduct.scala:10-19](), [spatten_hardware/hardware/src/main/scala/spatten/MultiplyValue.scala:6-16](), [spatten_hardware/hardware/src/main/scala/spatten/Softmax.scala:7-14]()

---

