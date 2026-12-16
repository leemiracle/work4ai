<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page Analyzer and Rate-Distortion Optimization · fetched 2026-11-16 -->

# Analyzer and Rate-Distortion Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Analyzer.cs](LibMobiclip/Codec/Mobiclip/Analyzer.cs)

</details>



## Purpose and Scope

The `Analyzer` class implements Rate-Distortion Optimization (RDO) for the Mobiclip video encoder. It evaluates multiple encoding strategies for each 16×16 macroblock and selects the optimal configuration based on a lambda-weighted cost function that balances visual quality (distortion) against bitrate (number of bits required). This optimization process is fundamental to achieving efficient compression.

For details on how macroblocks are subsequently encoded using the selected configuration, see [MacroBlock Processing](#6.2.6). For the overall encoder architecture, see [Encoder System Overview](#6.2.3).

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1-1342]()

---

## Rate-Distortion Optimization Overview

Rate-Distortion Optimization (RDO) is a technique that evaluates multiple encoding options and selects the one that provides the best trade-off between visual quality and bitrate. The `Analyzer` class implements this by:

1. **Generating candidate encoding configurations** for each macroblock
2. **Measuring distortion** by encoding/decoding each candidate and comparing to the original
3. **Counting bits required** for each candidate
4. **Computing a lambda-weighted cost**: `Cost = Distortion + λ × Bits`
5. **Selecting the configuration** with the lowest cost

```mermaid
flowchart TD
    MB["MacroBlock<br/>(16×16 pixels)"]
    
    MB --> GenOptions["Generate Encoding Options"]
    
    GenOptions --> IntraOpts["Intra Prediction Options<br/>8 modes + variations"]
    GenOptions --> InterOpts["Inter Prediction Options<br/>Motion estimation + partitioning"]
    
    IntraOpts --> Eval["Evaluate Each Option"]
    InterOpts --> Eval
    
    Eval --> Encode["MacroBlock.EncodeDecode8x8Block()<br/>or EncodeDecode4x4Block()"]
    Encode --> Measure["Measure Results"]
    
    Measure --> Distortion["Calculate Distortion<br/>GetScore8x8() / GetScore4x4()"]
    Measure --> Bits["Count Bits Required<br/>GetNrBitsRequired()"]
    
    Distortion --> Cost["Compute Cost:<br/>Score + λ × NrBits"]
    Bits --> Cost
    
    Cost --> Select["Select Configuration<br/>with Minimum Cost"]
    
    Select --> Output["Set MacroBlock Properties:<br/>YPredictionMode, UseInterPrediction,<br/>YUse4x4, InterPredictionConfig, etc."]
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1066]()

---

## Lambda Parameter and Cost Function

The lambda (λ) parameter controls the rate-distortion trade-off. A higher lambda places more weight on reducing bitrate at the expense of quality, while a lower lambda prioritizes quality.

### Lambda Calculation

The lambda value is computed based on the current quantizer setting:

```
λ = 0.85 × 2^((Quantizer - 12) / 3)
```

This exponential relationship ensures that:
- **Lower quantizer values** (higher quality) result in smaller lambda, prioritizing distortion reduction
- **Higher quantizer values** (lower quality) result in larger lambda, prioritizing bit reduction

### Cost Function

For each candidate encoding configuration, the cost is computed as:

```
Cost = Distortion + λ × Bits
```

Where:
- **Distortion** is the Sum of Absolute Differences (SAD) between original and reconstructed pixels
- **Bits** is the number of bits required to encode the configuration

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:706](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1070]()

---

## Main Entry Points

The `Analyzer` class provides two public static methods that serve as entry points for macroblock configuration:

### ConfigureBlockY

```csharp
public static int ConfigureBlockY(MobiEncoder Encoder, MacroBlock Block, bool PFrame)
```

Determines the optimal encoding configuration for the Y (luma) channel of a 16×16 macroblock. Returns the number of bits required for the selected configuration.

**Parameters:**
- `Encoder`: The encoder instance containing frame buffers and settings
- `Block`: The macroblock to configure
- `PFrame`: Whether this is a P-frame (enabling inter-prediction) or I-frame

**Process:**
1. Calculate lambda based on quantizer
2. Generate candidate configurations (intra modes and inter-prediction if P-frame)
3. Evaluate each candidate by encoding/decoding and measuring cost
4. Select best configuration and update `Block` properties

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1066]()

### ConfigureBlockUV

```csharp
public static int ConfigureBlockUV(MobiEncoder Encoder, MacroBlock Block)
```

Determines the optimal encoding configuration for the U and V (chroma) channels. Similar to `ConfigureBlockY` but operates on 8×8 chroma blocks and only evaluates intra-prediction modes (inter-prediction is handled at the luma level).

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1068-1199]()

---

## Motion Estimation

Motion estimation is performed for P-frames to find similar blocks in previous reference frames. This enables inter-prediction, which typically provides better compression than intra-prediction.

### Three-Step Search Algorithm

The `InterPredict2x2` method implements motion estimation using a three-step search algorithm:

```mermaid
flowchart TD
    Start["InterPredict2x2()<br/>Input: 2×2 block position"]
    
    Start --> InitLoop["For each reference frame<br/>(up to 5 past frames)"]
    
    InitLoop --> Step1["Step 1: Search radius S=6<br/>Center at (0,0)"]
    Step1 --> Eval1["Evaluate 9 positions<br/>in 6-pixel grid"]
    Eval1 --> Best1["Find position with<br/>lowest SAD"]
    
    Best1 --> Step2["Step 2: Search radius S=3<br/>Center at best position"]
    Step2 --> Eval2["Evaluate 9 positions<br/>in 3-pixel grid"]
    Eval2 --> Best2["Find position with<br/>lowest SAD"]
    
    Best2 --> Step3["Step 3: Search radius S=1<br/>Center at best position"]
    Step3 --> Eval3["Evaluate 9 positions<br/>in 1-pixel grid (refined)"]
    Eval3 --> Best3["Find best position"]
    
    Best3 --> NextFrame{"More frames?"}
    NextFrame -->|Yes| InitLoop
    NextFrame -->|No| Select["Select frame and motion vector<br/>with overall lowest SAD"]
    
    Select --> Return["Return InterPredict2x2Result:<br/>Delta (motion vector),<br/>Frame (reference index)"]
```

### Implementation Details

The search evaluates candidate positions using Sum of Absolute Differences (SAD):

```
SAD = |pixel[0,0] - ref[0,0]| + |pixel[0,1] - ref[0,1]| + 
      |pixel[1,0] - ref[1,0]| + |pixel[1,1] - ref[1,1]|
```

Boundary checks ensure that reference blocks don't extend outside the frame boundaries. When multiple positions have equal SAD, the one with smaller motion vector magnitude is preferred.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:608-679]()

---

## Hierarchical Block Partitioning

For inter-prediction, the encoder supports hierarchical block partitioning, allowing different parts of a macroblock to use different motion vectors and reference frames. This is implemented through the `PBlock` class.

### PBlock Data Structure

```mermaid
classDiagram
    class PBlock {
        +int Width
        +int Height
        +InterPredict2x2Result[] Contents
        +DivisionType Division
        +PBlock[] ChildBlocks
        +Partitionize(int MinSize)
        +GetCompvalsY(MobiEncoder, MacroBlock, int, int)
        +GetCompvalsU(MobiEncoder, MacroBlock, int, int)
        +GetCompvalsV(MobiEncoder, MacroBlock, int, int)
        +Encode(BitWriter, int, int, ref Point)
        +GetNrBitsRequired(int, int, ref Point)
    }
    
    class DivisionType {
        <<enumeration>>
        Unset
        None
        Horizontal
        Vertical
    }
    
    class InterPredict2x2Result {
        +Point Delta
        +int Frame
        +Point BlockPos
    }
    
    PBlock --> DivisionType
    PBlock --> InterPredict2x2Result
    PBlock --> PBlock : ChildBlocks
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:53-606]()

### Partitioning Strategy

The `Partitionize` method recursively divides blocks to minimize the number of unique motion vectors:

```mermaid
flowchart TD
    Start["Partitionize(MinSize)"]
    
    Start --> CheckUnique["Count unique motion vectors<br/>in Contents[]"]
    
    CheckUnique --> IsOne{"Only one<br/>unique?"}
    IsOne -->|Yes| NoDiv["Division = None<br/>Return"]
    
    IsOne -->|No| CheckMin{"Width/Height<br/>≤ MinSize?"}
    CheckMin -->|Yes| Average["Average all motion vectors<br/>Division = None<br/>Return"]
    
    CheckMin -->|No| EvalDiv["Evaluate division options"]
    
    EvalDiv --> SplitData["Split Contents[] into:<br/>Left/Right (horizontal)<br/>Top/Bottom (vertical)"]
    
    SplitData --> CountClusters["Count clusters in each part<br/>using GetNrClusters()"]
    
    CountClusters --> Compare{"Horizontal clusters<br/>< Vertical clusters?"}
    Compare -->|Yes| DoHoriz["Division = Horizontal<br/>Create 2 child PBlocks"]
    Compare -->|No| DoVert["Division = Vertical<br/>Create 2 child PBlocks"]
    
    DoHoriz --> Recurse["Recursively call<br/>Partitionize() on children"]
    DoVert --> Recurse
    
    Recurse --> Done["Return"]
```

The clustering algorithm (`GetNrClusters`) groups adjacent 2×2 blocks with identical motion vectors into rectangular regions, counting how many distinct regions exist. This heuristic guides the partitioning decision.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:79-301](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:303-387]()

### Partition Hierarchy

The encoder generates four different partitioning hierarchies with different minimum block sizes:

| Hierarchy | MinSize | Description |
|-----------|---------|-------------|
| `baseblock2` | 2 | Finest partitioning, down to 2×2 blocks |
| `baseblock4` | 4 | Medium partitioning, down to 4×4 blocks |
| `baseblock8` | 8 | Coarse partitioning, down to 8×8 blocks |
| `baseblock16` | 16 | No partitioning, full 16×16 block |

Each hierarchy is evaluated as a separate candidate configuration, allowing the RDO process to select the optimal trade-off between partition complexity and compression efficiency.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:681-701]()

---

## Evaluation Process

The evaluation process for `ConfigureBlockY` generates and evaluates multiple candidate configurations:

```mermaid
flowchart LR
    subgraph "Inter-Prediction Candidates (P-frames only)"
        IP1["baseblock2<br/>(MinSize=2)"]
        IP2["baseblock4<br/>(MinSize=4)"]
        IP3["baseblock8<br/>(MinSize=8)"]
        IP4["baseblock16<br/>(MinSize=16)"]
        IP5["Simple 16×16<br/>(frame 0, delta=0)"]
    end
    
    subgraph "Intra-Prediction Candidates"
        I0["Mode 0: Vertical<br/>(if Y≥8)"]
        I1["Mode 1: Horizontal<br/>(if X≥8)"]
        I2["Mode 2: Plane<br/>(if X≥8 && Y≥8)"]
        I3["Mode 3: DC"]
        I4["Mode 4: Down-left<br/>(if X≥8 && Y≥8)"]
        I5["Mode 5: Down-right<br/>(if X≥8 && Y≥8)"]
        I6["Mode 6: Vertical-right<br/>(if X≥8 && Y≥8)"]
        I7["Mode 7: Horizontal-down<br/>(if X≥8 && Y≥8)"]
        ISub["Sub-block mode:<br/>Per-4×4 prediction"]
    end
    
    subgraph "DCT Variants"
        D1["8×8 DCT<br/>for all candidates"]
        D2["4×4 DCT<br/>for most candidates"]
    end
    
    IP1 --> Eval["Evaluation"]
    IP2 --> Eval
    IP3 --> Eval
    IP4 --> Eval
    IP5 --> Eval
    I0 --> Eval
    I1 --> Eval
    I2 --> Eval
    I3 --> Eval
    I4 --> Eval
    I5 --> Eval
    I6 --> Eval
    I7 --> Eval
    ISub --> Eval
    
    D1 -.-> Eval
    D2 -.-> Eval
    
    Eval --> Select["Select Best<br/>Based on Cost"]
```

### Candidate Generation Logic

**Inter-Prediction (P-frames only):**
- 4 hierarchical partition configurations (MinSize = 2, 4, 8, 16)
- 1 simple full-block configuration (previous frame, zero motion vector)
- Each evaluated with 8×8 DCT

**Intra-Prediction:**
- 8 prediction modes (0-7), subject to boundary constraints
- Each mode evaluated with both 8×8 and 4×4 DCT variants
- Mode 2 (Plane) includes parameter optimization
- Sub-block mode evaluates best prediction per 4×4 block

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-977]()

---

## Distortion Measurement

Distortion is measured using the Sum of Absolute Differences (SAD) metric. The `Analyzer` provides two distortion calculation methods:

### GetScore8x8

Computes SAD for an 8×8 block (64 pixels):

```csharp
private unsafe static int GetScore8x8(byte[] Block, byte[] Result)
```

Implementation uses unsafe pointer arithmetic for performance, calculating:

```
SAD = Σ |Block[i] - Result[i]| for i = 0 to 63
```

The loop is manually unrolled for optimization, processing 16 pixels per iteration.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1201-1267]()

### GetScore4x4

Computes SAD for a 4×4 block (16 pixels):

```csharp
private unsafe static int GetScore4x4(byte[] Block, byte[] Result)
```

Similar to `GetScore8x8` but processes 16 pixels, fully unrolled for maximum performance.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1269-1326]()

### Why SAD?

SAD is chosen over other metrics (like Mean Squared Error) because:
- **Computationally efficient**: Only requires absolute differences and additions
- **Good perceptual correlation**: Provides reasonable visual quality assessment
- **Integer arithmetic**: No floating-point operations needed
- **Fast in tight loops**: Enables real-time encoding

---

## Encoding Options Detail

### BlockScore Structure

Each candidate configuration is represented by a `BlockScore` object:

```csharp
private class BlockScore
{
    public int BlockConfigId;  // Encodes configuration type and parameters
    public int Score;          // Distortion (SAD)
    public int NrBits;         // Bits required
}
```

The `BlockConfigId` uses bit fields to encode configuration information:

| Bit Range | Meaning |
|-----------|---------|
| 0-4 | Prediction mode (0-7) or partition index |
| 5 | Use 4×4 DCT instead of 8×8 |
| 6 | Inter-prediction flag |
| 7 | Sub-block intra mode flag |
| 8-15 | Additional parameters (e.g., partition type, plane parameter) |

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:13-23]()

### Intra-Prediction Modes

The eight intra-prediction modes correspond to different directional predictions:

| Mode | Name | Description | Constraint |
|------|------|-------------|------------|
| 0 | Vertical | Copy from above row | Y ≥ 8 |
| 1 | Horizontal | Copy from left column | X ≥ 8 |
| 2 | Plane | Planar interpolation with parameter | X ≥ 8, Y ≥ 8 |
| 3 | DC | Average of available neighbors | Always available |
| 4 | Down-left | Diagonal prediction | X ≥ 8, Y ≥ 8 |
| 5 | Down-right | Diagonal prediction | X ≥ 8, Y ≥ 8 |
| 6 | Vertical-right | Mixed vertical/diagonal | X ≥ 8, Y ≥ 8 |
| 7 | Horizontal-down | Mixed horizontal/diagonal | X ≥ 8, Y ≥ 8 |

Constraints exist because prediction requires reconstructed pixels from neighboring macroblocks.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:788-927]()

### Sub-Block Intra Mode

The sub-block intra mode allows each 4×4 block within the 16×16 macroblock to use a different prediction mode. The `ConfigureBlockY` method evaluates all valid modes for each 4×4 block and selects the best:

```csharp
// For every 4x4 block, find which predictor is the best
for (int i = 0; i <= 7; i++)
{
    if ((Block.Y + y + y2 == 0 && i == 0) || 
        (Block.X + x + x2 == 0 && i == 1) || 
        i == 2 || 
        ((Block.X + x + x2 == 0 || Block.Y + y + y2 == 0) && i >= 4))
        continue;
    
    // Evaluate this mode...
}
```

This provides fine-grained control but requires 2 bits per 4×4 block (32 bits total for a 16×16 macroblock) to encode the mode selections.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:929-977]()

---

## Selection Logic and Output

### Best Configuration Selection

The selection logic chooses the candidate with the minimum lambda-weighted cost:

```csharp
BlockScore best = null;
foreach (BlockScore s in scores)
{
    if (best == null || 
        s.Score + labda * s.NrBits < best.Score + labda * best.NrBits)
        best = s;
}
```

This implements the fundamental RDO decision: minimize `Distortion + λ × Bits`.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:979-992]()

### MacroBlock Configuration Update

Based on the selected `BlockConfigId`, the analyzer updates various properties of the `MacroBlock` object:

```mermaid
flowchart TD
    Best["Selected BlockConfigId"]
    
    Best --> CheckSub{"Bit 7 set?<br/>(Sub-block mode)"}
    CheckSub -->|Yes| SetSub["Set UseIntraSubBlockMode = true<br/>Set YIntraSubBlockModeTypes[][]<br/>Set YUse4x4[] = true<br/>Set YUseDCT4x4[][] = true"]
    
    CheckSub -->|No| CheckInter{"Bit 6 set?<br/>(Inter-prediction)"}
    CheckInter -->|Yes| SetInter["Set UseInterPrediction = true<br/>Set InterPredictionConfig = PBlock<br/>Set UVUseComplex8x8[] = true<br/>Encode UV channels"]
    
    CheckInter -->|No| SetIntra["Set YPredictionMode = bits[0-4]<br/>Set YPredict16x16Arg if mode 2"]
    
    SetInter --> CheckDCT{"Bit 5 set?<br/>(Use 4×4 DCT)"}
    SetIntra --> CheckDCT
    SetSub --> Done
    
    CheckDCT -->|Yes| Set4x4["Set YUse4x4[] = true<br/>Set YUseDCT4x4[][] = true"]
    CheckDCT -->|No| Set8x8["Use 8×8 DCT (default)"]
    
    Set4x4 --> Done["Return NrBits"]
    Set8x8 --> Done
```

These properties control how the `MacroBlock.Encode` method subsequently generates the bitstream.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:993-1065]()

---

## Integration with Encoder Pipeline

The `Analyzer` fits into the broader encoding pipeline as follows:

```mermaid
sequenceDiagram
    participant Enc as MobiEncoder
    participant Blk as MacroBlock
    participant Anlz as Analyzer
    participant BW as BitWriter
    
    Enc->>Blk: new MacroBlock(x, y, bitmap)
    Note over Blk: Convert RGB to YUV<br/>Extract 8×8 and 4×4 blocks
    
    Enc->>Anlz: ConfigureBlockY(Encoder, Block, PFrame)
    Note over Anlz: Generate candidates<br/>Evaluate with RDO<br/>Select best configuration
    Anlz->>Blk: Update MacroBlock properties
    Anlz-->>Enc: Return bits required
    
    Enc->>Anlz: ConfigureBlockUV(Encoder, Block)
    Note over Anlz: Evaluate UV configurations<br/>Select best
    Anlz->>Blk: Update MacroBlock properties
    Anlz-->>Enc: Return bits required
    
    Enc->>Blk: Encode(BitWriter)
    Blk->>BW: Write prediction mode
    
    alt Inter-prediction
        Blk->>BW: InterPredictionConfig.Encode()
        Note over BW: Write motion vectors
    end
    
    Blk->>BW: Write DCT coefficients
    Note over BW: Quantize, zigzag, VLC
    
    BW-->>Enc: Compressed data
```

The `Analyzer` makes all RDO decisions, while the `MacroBlock` performs the actual encoding based on those decisions.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1199]()

---

## Key Implementation Characteristics

### Performance Optimizations

1. **Unsafe pointer operations** in distortion calculation methods for speed
2. **Loop unrolling** in SAD computation
3. **Early termination** in motion search when SAD = 0
4. **Boundary checks** before expensive evaluations
5. **Shared evaluation code** via `MacroBlock.EncodeDecode8x8Block` and `EncodeDecode4x4Block`

### Memory Management

- Temporary arrays allocated for partition candidates
- Block data reused across evaluations
- No dynamic allocation during evaluation loops
- Reference frame data accessed via indices into encoder arrays

### Design Decisions

- **SAD vs MSE**: SAD chosen for computational efficiency
- **Lambda formula**: Based on H.264 standard practice
- **Three-step search**: Balance between quality and speed
- **Hierarchical partitioning**: Enables efficient motion vector coding
- **Per-block optimization**: Each macroblock independently optimized

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1-1342]()

---

