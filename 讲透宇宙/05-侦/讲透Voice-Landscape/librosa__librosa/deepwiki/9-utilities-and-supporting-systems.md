<!-- source: DeepWiki mcp.deepwiki.com · repo librosa/librosa · page 9 Utilities and Supporting Systems · fetched 2026-12-09 -->

# Utilities and Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/util/__init__.py](librosa/util/__init__.py)
- [librosa/util/utils.py](librosa/util/utils.py)
- [tests/test_util.py](tests/test_util.py)

</details>



## Purpose and Scope

The utilities module (`librosa.util`) provides foundational support functions used throughout librosa. This system encompasses array manipulation, numerical stability controls, validation routines, and performance optimization techniques that enable the higher-level audio processing capabilities.

For audio I/O operations, see [Audio I/O and Signal Manipulation](#2.1). For unit conversion between different audio representations (time, frequency, MIDI, etc.), see [Unit Conversions and Transformations](#9.2). For detailed coverage of array operations, see [Array Operations and Manipulation](#9.1). For performance techniques, see [Performance Optimization](#9.3).

## Architecture Overview

The utility system is organized into several functional categories that serve different cross-cutting concerns:

```mermaid
graph TB
    subgraph "Array Operations"
        Frame["frame()<br/>Sliding window view"]
        PadCenter["pad_center()<br/>Center padding"]
        FixLength["fix_length()<br/>Resize arrays"]
        Stack["stack()<br/>Array concatenation"]
        Sync["sync()<br/>Boundary aggregation"]
        Shear["shear()<br/>Matrix transform"]
    end
    
    subgraph "Numerical Stability"
        Tiny["tiny()<br/>Epsilon values"]
        Normalize["normalize()<br/>Normalization"]
        Softmask["softmask()<br/>Soft masking"]
        BufToFloat["buf_to_float()<br/>Integer conversion"]
    end
    
    subgraph "Peak Detection"
        LocalMax["localmax()<br/>Local maxima"]
        LocalMin["localmin()<br/>Local minima"]
        PeakPick["peak_pick()<br/>Peak selection"]
    end
    
    subgraph "Type Management"
        ValidAudio["valid_audio()<br/>Audio validation"]
        ValidInt["valid_int()<br/>Integer cast"]
        DtypeR2C["dtype_r2c()<br/>Real to complex"]
        DtypeC2R["dtype_c2r()<br/>Complex to real"]
    end
    
    subgraph "Sparse Operations"
        SparsifyRows["sparsify_rows()<br/>Row sparsification"]
    end
    
    subgraph "Performance"
        Cache["@cache decorator<br/>Memoization"]
        NumbaJIT["@numba.guvectorize<br/>JIT compilation"]
    end
    
    Frame --> CoreSpectrum["librosa.core.spectrum"]
    Sync --> BeatTracking["librosa.beat"]
    Normalize --> FeatureExtraction["librosa.feature"]
    PeakPick --> OnsetDetection["librosa.onset"]
    
    Tiny --> AllModules["All modules"]
    ValidAudio --> CoreAudio["librosa.core.audio"]
    
    Cache --> FeatureExtraction
    NumbaJIT --> LocalMax
    NumbaJIT --> LocalMin
    NumbaJIT --> PeakPick
    
    SparsifyRows --> Segment["librosa.segment"]
```

**Sources:** [librosa/util/utils.py:1-2399](), [librosa/util/__init__.py:1-85]()

## Frame-Based Array Processing

The frame-based processing system provides efficient sliding window operations used extensively in time-frequency analysis:

```mermaid
graph LR
    subgraph "Input Signal"
        AudioArray["Audio Array<br/>shape: (n_samples,)"]
    end
    
    subgraph "frame() Function"
        StrideView["as_strided()<br/>Zero-copy view"]
        AxisControl["axis parameter<br/>Control frame dimension"]
        HopControl["hop_length parameter<br/>Frame spacing"]
    end
    
    subgraph "Output Frames"
        Frames2D["Framed Array<br/>shape: (frame_length, n_frames)"]
        FramesAxis0["or (n_frames, frame_length)<br/>depending on axis"]
    end
    
    AudioArray --> StrideView
    StrideView --> AxisControl
    AxisControl --> HopControl
    HopControl --> Frames2D
    HopControl --> FramesAxis0
    
    subgraph "STFT Usage"
        STFTCompute["librosa.stft()<br/>Uses frame internally"]
    end
    
    subgraph "Feature Usage"
        OnsetStrength["librosa.onset.onset_strength()<br/>Frame aggregation"]
    end
    
    Frames2D --> STFTCompute
    Frames2D --> OnsetStrength
```

**Key Implementation Details:**

The `frame()` function at [librosa/util/utils.py:71-234]() uses NumPy's stride tricks to create memory-efficient views without copying data:

- **Zero-copy operation**: Uses `numpy.lib.stride_tricks.as_strided` to create views
- **Multi-dimensional support**: Works with arbitrary dimensionality via `axis` parameter
- **Writeable control**: `writeable` parameter controls whether frames can be modified
- **Validation**: Checks that `x.shape[axis] >= frame_length` and `hop_length >= 1`

The frame axis placement follows this convention:
- `axis < 0`: New frame axis appears before the specified axis
- `axis >= 0`: New frame axis appears after the specified axis

**Sources:** [librosa/util/utils.py:71-234](), [tests/test_util.py:27-116]()

## Array Length and Padding Operations

Length management functions ensure arrays meet specific size requirements:

| Function | Purpose | Key Parameters | Typical Use |
|----------|---------|----------------|-------------|
| `pad_center()` | Center-pad array to target size | `size`, `axis`, `mode` | Window zero-padding |
| `fix_length()` | Trim or pad to exact size | `size`, `axis`, `mode` | Signal length adjustment |
| `fix_frames()` | Clamp frame indices to range | `x_min`, `x_max`, `pad` | Beat/onset frame validation |
| `expand_to()` | Add singleton dimensions | `ndim`, `axes` | Broadcasting preparation |

**Implementation at:**
- [librosa/util/utils.py:376-447]() - `pad_center`
- [librosa/util/utils.py:521-577]() - `fix_length`
- [librosa/util/utils.py:580-666]() - `fix_frames`
- [librosa/util/utils.py:450-518]() - `expand_to`

**Sources:** [librosa/util/utils.py:376-666](), [tests/test_util.py:130-200]()

## Normalization and Numerical Stability

The normalization system provides robust scaling with multiple norm types and threshold handling:

```mermaid
graph TB
    subgraph "normalize() Function"
        Input["Input Array S<br/>any shape"]
        NormType["norm parameter<br/>inf, -inf, 0, p>0, None"]
        AxisParam["axis parameter<br/>normalization axis"]
        Threshold["threshold parameter<br/>small-value handling"]
        Fill["fill parameter<br/>None, False, True"]
    end
    
    subgraph "Norm Computation"
        InfNorm["np.inf: max(abs(S))"]
        NegInfNorm["-np.inf: min(abs(S))"]
        L0Norm["0: count(S != 0)"]
        LpNorm["p: sum(abs(S)^p)^(1/p)"]
    end
    
    subgraph "Threshold Handling"
        SmallIdx["Identify norm < threshold"]
        NoFill["fill=None: leave unchanged"]
        ZeroFill["fill=False: set to zero"]
        UniformFill["fill=True: uniform unit-norm"]
    end
    
    Input --> NormType
    NormType --> InfNorm
    NormType --> NegInfNorm
    NormType --> L0Norm
    NormType --> LpNorm
    
    InfNorm --> Threshold
    NegInfNorm --> Threshold
    L0Norm --> Threshold
    LpNorm --> Threshold
    
    Threshold --> SmallIdx
    SmallIdx --> NoFill
    SmallIdx --> ZeroFill
    SmallIdx --> UniformFill
```

**The `tiny()` function** [librosa/util/utils.py:1796-1860]() computes machine epsilon for numerical stability:

- Returns `np.finfo(dtype).tiny` for floating-point types
- Defaults to `float32` epsilon for integer types
- Used throughout librosa to avoid division by zero and underflow

**Caching**: `normalize()` is cached at level 40 via `@cache(level=40)` decorator [librosa/util/utils.py:791]()

**Sources:** [librosa/util/utils.py:791-1020](), [librosa/util/utils.py:1796-1860](), [tests/test_util.py:202-309]()

## Peak Detection System

The peak detection system uses Numba-accelerated stencil operations for efficient local extrema identification:

```mermaid
graph TB
    subgraph "Local Extrema Detection"
        LocalMaxFunc["localmax(x, axis)<br/>@numba.guvectorize"]
        LocalMinFunc["localmin(x, axis)<br/>@numba.guvectorize"]
        Stencil["Numba stencil operations<br/>_localmax_sten, _localmin_sten"]
    end
    
    subgraph "Peak Picking Algorithm"
        PeakPickFunc["peak_pick(x, ...)<br/>@numba.guvectorize"]
        PreMax["pre_max: window before"]
        PostMax["post_max: window after"]
        PreAvg["pre_avg: mean window before"]
        PostAvg["post_avg: mean window after"]
        Delta["delta: threshold offset"]
        Wait["wait: minimum separation"]
    end
    
    subgraph "Peak Conditions"
        Cond1["1. x[n] = max(x[n-pre_max:n+post_max])"]
        Cond2["2. x[n] >= mean(x[n-pre_avg:n+post_avg]) + delta"]
        Cond3["3. n - previous_n > wait"]
    end
    
    LocalMaxFunc --> Stencil
    LocalMinFunc --> Stencil
    
    PeakPickFunc --> PreMax
    PeakPickFunc --> PostMax
    PeakPickFunc --> PreAvg
    PeakPickFunc --> PostAvg
    PeakPickFunc --> Delta
    PeakPickFunc --> Wait
    
    PreMax --> Cond1
    PostMax --> Cond1
    PreAvg --> Cond2
    PostAvg --> Cond2
    Delta --> Cond2
    Wait --> Cond3
    
    subgraph "Usage Examples"
        OnsetDetect["librosa.onset.onset_detect()<br/>Uses peak_pick"]
        BeatTrack["librosa.beat.beat_track()<br/>Uses peak_pick"]
    end
    
    PeakPickFunc --> OnsetDetect
    PeakPickFunc --> BeatTrack
```

**Numba Implementation Details:**

The local extrema functions use Numba's generalized universal functions:
- `_localmax()` [librosa/util/utils.py:1035-1050](): Vectorized wrapper with signature `(n)->(n)`
- `_localmin()` [librosa/util/utils.py:1052-1066](): Vectorized wrapper with signature `(n)->(n)`
- `__peak_pick()` [librosa/util/utils.py:1193-1232](): Greedy peak selection with multiple signatures

**Stencil Operations** [librosa/util/utils.py:1023-1032]():
```
x[0] > x[-1] & x[0] >= x[1]  # Local maximum condition
x[0] < x[-1] & x[0] <= x[1]  # Local minimum condition
```

**Sources:** [librosa/util/utils.py:1023-1358](), [tests/test_util.py:449-579]()

## Synchronization and Aggregation

The `sync()` function aggregates multi-dimensional data across specified boundaries:

```mermaid
graph LR
    subgraph "Input"
        Data["Feature Matrix<br/>e.g., CQT spectrogram"]
        Boundaries["Boundary Indices<br/>e.g., beat positions"]
    end
    
    subgraph "sync() Processing"
        SliceConv["Convert to slices<br/>index_to_slice()"]
        Aggregate["Aggregate function<br/>default: np.mean"]
        AxisProc["Process along axis"]
    end
    
    subgraph "Output"
        Synced["Synchronized Data<br/>reduced along axis"]
    end
    
    Data --> AxisProc
    Boundaries --> SliceConv
    SliceConv --> AxisProc
    Aggregate --> AxisProc
    AxisProc --> Synced
    
    subgraph "Common Use Cases"
        BeatSync["Beat-synchronous<br/>feature matrices"]
        SegmentSync["Segment-synchronous<br/>aggregation"]
    end
    
    Synced --> BeatSync
    Synced --> SegmentSync
```

**Key Features:**
- **Automatic padding**: `pad=True` ensures coverage from `0` to `data.shape[axis]`
- **Flexible aggregation**: Accepts any reduction function (mean, median, max, etc.)
- **Dual input modes**: Accepts either integer indices or slice objects
- **Multi-dimensional**: Works with arrays of arbitrary dimensionality

**Implementation:** [librosa/util/utils.py:1548-1675]()

**Sources:** [librosa/util/utils.py:1490-1675](), [tests/test_util.py:887-963]()

## Type Management and Validation

The type system ensures data integrity and appropriate dtype handling:

### Data Type Conversion Functions

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `dtype_r2c()` | Real dtype | Complex dtype | float32→complex64, float64→complex128 |
| `dtype_c2r()` | Complex dtype | Real dtype | complex64→float32, complex128→float64 |
| `buf_to_float()` | Integer buffer | Float array | Audio buffer conversion |
| `valid_int()` | Float | Integer | Safe integer casting |

### Validation Functions

| Function | Validates | Error Condition |
|----------|-----------|-----------------|
| `valid_audio()` | Audio array | Non-finite, wrong dtype, wrong ndim |
| `valid_int()` | Integer value | Non-callable cast function |
| `is_positive_int()` | Positive integer | x ≤ 0 or non-integer |
| `valid_intervals()` | Interval array | Wrong shape, negative duration |

**Implementation Locations:**
- Type conversions: [librosa/util/utils.py:1459-1487]() (`buf_to_float`), [librosa/util/_dtype.py]()
- Validation: [librosa/util/utils.py:237-374]()

**Sources:** [librosa/util/utils.py:237-374](), [librosa/util/utils.py:1459-1487](), [tests/test_util.py:708-773](), [tests/test_util.py:1306-1338]()

## Soft Masking and Sparse Operations

### Soft Masking

The `softmask()` function computes numerically stable masks for source separation:

```
M = X^power / (X^power + X_ref^power)
```

**Key parameters:**
- `power`: Controls mask "hardness" (1=linear, ∞=hard/binary mask)
- `split_zeros`: When `True`, assigns 0.5 to positions where both inputs are near-zero
- **Numerical stability**: Rescales by maximum value to avoid overflow/underflow

**Implementation:** [librosa/util/utils.py:1678-1793]()

### Row Sparsification

The `sparsify_rows()` function creates sparse approximations by magnitude quantiles:

- Returns `scipy.sparse.csr_matrix`
- Retains only elements above per-row magnitude threshold
- `quantile` parameter specifies fraction of magnitude to discard
- Cached at level 40

**Implementation:** [librosa/util/utils.py:1360-1456]()

**Sources:** [librosa/util/utils.py:1360-1456](), [librosa/util/utils.py:1678-1793](), [tests/test_util.py:583-636](), [tests/test_util.py:966-1011]()

## Geometric Transformations

### Shear Transformation

The `shear()` function applies time-frequency shearing for analysis:

```mermaid
graph LR
    subgraph "Input Matrix"
        OrigMatrix["Original<br/>Matrix X"]
    end
    
    subgraph "shear(X, factor, axis)"
        Factor["factor: shear amount"]
        Axis["axis: 0 (vertical) or 1 (horizontal)"]
        SparseSupport["Supports dense and sparse"]
    end
    
    subgraph "Applications"
        LogFreq["Log-frequency warping"]
        TimeAlign["Time alignment"]
    end
    
    OrigMatrix --> Factor
    Factor --> Axis
    Axis --> SparseSupport
    SparseSupport --> LogFreq
    SparseSupport --> TimeAlign
```

**Implementation:** [librosa/util/utils.py:2045-2175]()

### Fill Off-Diagonal

The `fill_off_diagonal()` function implements Sakoe-Chiba banding for dynamic time warping:

- Sets cells to specified value outside constraint region
- Constraint region follows main diagonal with specified radius
- Automatically expands radius for non-square matrices to ensure corner connectivity

**Implementation:** [librosa/util/utils.py:1863-1928]()

**Sources:** [librosa/util/utils.py:1863-1928](), [librosa/util/utils.py:2045-2175](), [tests/test_util.py:1031-1078](), [tests/test_util.py:1165-1201]()

## Advanced Array Operations

### Cyclic Gradient

Estimates gradients assuming periodicity (wraps edges):

```python
# Standard gradient has edge effects
np.gradient(periodic_signal)

# Cyclic gradient assumes periodicity
librosa.util.cyclic_gradient(periodic_signal)
```

**Implementation:** [librosa/util/utils.py:1931-2042]()

### Mathematical Utilities

| Function | Purpose | Key Feature |
|----------|---------|-------------|
| `abs2()` | Squared magnitude | Fast computation, type-aware |
| `phasor()` | Unit complex exponential | `exp(1j * angles)`, optional magnitude |
| `count_unique()` | Count unique along axis | Broadcasting support |
| `is_unique()` | Test uniqueness | Boolean array output |

**Implementations:**
- `abs2()`: [librosa/util/utils.py:2356-2399]()
- `phasor()`: [librosa/util/utils.py:2280-2353]()
- `count_unique()`, `is_unique()`: [librosa/util/utils.py:2178-2277]()

**Sources:** [librosa/util/utils.py:1931-2042](), [librosa/util/utils.py:2178-2399](), [tests/test_util.py:1141-1163](), [tests/test_util.py:1391-1466]()

## Stack and Index Operations

### Stack Function

The `stack()` function concatenates arrays with Fortran-order optimization:

```python
# Creates F-contiguous result for axis=0
librosa.util.stack([x1, x2, x3], axis=0)
```

**Features:**
- Enforces shape consistency across all inputs
- Optimizes memory layout for column-major access
- Raises `ParameterError` for empty lists or shape mismatches

**Implementation:** [librosa/util/utils.py:2010-2089]()

### Index-to-Slice Conversion

The `index_to_slice()` function converts boundary indices to slice objects:

```python
idx = [0, 10, 20, 30]
slices = librosa.util.index_to_slice(idx)
# Returns: [slice(0, 10), slice(10, 20), slice(20, 30)]
```

**Used by:** `sync()` function for boundary-based aggregation

**Implementation:** [librosa/util/utils.py:1490-1545]()

**Sources:** [librosa/util/utils.py:1490-1545](), [librosa/util/utils.py:2010-2089](), [tests/test_util.py:851-885](), [tests/test_util.py:1208-1241]()

## Performance Optimization Infrastructure

### Caching System

Functions decorated with `@cache` use memoization to avoid redundant computation:

**Cache Levels in utils:**
- Level 20: `valid_audio()` - Input validation
- Level 40: `normalize()`, `sync()`, `sparsify_rows()` - Expensive operations

**Cache decorator location:** [librosa/_cache.py]() (imported as `from .._cache import cache`)

### Numba JIT Compilation

Performance-critical functions use Numba's `@guvectorize` and `@stencil` decorators:

**Numba-accelerated functions:**
- `localmax()` / `localmin()`: Stencil operations [librosa/util/utils.py:1023-1066]()
- `peak_pick()`: Greedy peak selection [librosa/util/utils.py:1193-1232]()

**Compilation flags:**
- `cache=True`: Caches compiled machine code
- `nopython=True`: Ensures pure JIT compilation

### Sparse Matrix Support

Sparse operations reduce memory footprint for large matrices:

- `sparsify_rows()`: Returns `scipy.sparse.csr_matrix`
- `shear()`: Preserves sparse format (`csc`, `csr`, `lil`, `dok`)
- Used in segmentation and decomposition modules

**Sources:** [librosa/util/utils.py:1-68](), [librosa/_cache.py](), [tests/test_util.py:1-25]()

## Integration with Core Library

The utility system serves as foundational infrastructure for all librosa modules:

```mermaid
graph TB
    subgraph "Core Modules"
        CoreAudio["librosa.core.audio<br/>load, resample"]
        CoreSpectrum["librosa.core.spectrum<br/>stft, istft"]
        CorePitch["librosa.core.pitch<br/>piptrack, yin"]
    end
    
    subgraph "Feature Modules"
        FeatureSpectral["librosa.feature.spectral<br/>mfcc, chroma"]
        FeatureRhythm["librosa.feature.rhythm<br/>tempogram"]
    end
    
    subgraph "Analysis Modules"
        Beat["librosa.beat<br/>beat_track"]
        Onset["librosa.onset<br/>onset_detect"]
        Segment["librosa.segment<br/>recurrence, clustering"]
    end
    
    subgraph "Utility Functions"
        FrameUtil["frame()<br/>Zero-copy windowing"]
        NormalizeUtil["normalize()<br/>Scaling"]
        PeakUtil["peak_pick()<br/>Event detection"]
        SyncUtil["sync()<br/>Aggregation"]
        ValidateUtil["valid_audio()<br/>Validation"]
        TinyUtil["tiny()<br/>Epsilon values"]
    end
    
    CoreAudio --> ValidateUtil
    CoreSpectrum --> FrameUtil
    CoreSpectrum --> TinyUtil
    
    FeatureSpectral --> NormalizeUtil
    FeatureSpectral --> TinyUtil
    FeatureRhythm --> SyncUtil
    
    Onset --> PeakUtil
    Beat --> PeakUtil
    Beat --> SyncUtil
    Segment --> NormalizeUtil
    
    TinyUtil -.-> AllModules["All Modules<br/>(numerical stability)"]
```

**Key Integration Points:**

1. **Frame processing**: STFT computation uses `frame()` for overlapping windows
2. **Peak detection**: Onset and beat tracking use `peak_pick()` for event localization
3. **Synchronization**: Beat-synchronous features use `sync()` for aggregation
4. **Normalization**: Feature extraction uses `normalize()` for consistent scaling
5. **Validation**: Audio loading uses `valid_audio()` to ensure data integrity
6. **Numerical stability**: All modules use `tiny()` to avoid division by zero

**Sources:** [librosa/util/utils.py:1-2399](), [librosa/util/__init__.py:1-85]()

---

