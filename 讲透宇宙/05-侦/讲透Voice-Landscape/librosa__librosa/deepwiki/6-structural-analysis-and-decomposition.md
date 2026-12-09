<!-- source: DeepWiki mcp.deepwiki.com · repo librosa/librosa · page 6 Structural Analysis and Decomposition · fetched 2026-12-09 -->

# Structural Analysis and Decomposition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librosa/decompose.py](librosa/decompose.py)
- [librosa/segment.py](librosa/segment.py)
- [tests/test_decompose.py](tests/test_decompose.py)
- [tests/test_met_features.py](tests/test_met_features.py)
- [tests/test_segment.py](tests/test_segment.py)

</details>



This page documents librosa's capabilities for analyzing musical structure through similarity analysis and decomposing audio signals into component parts. These methods enable the identification of repetitive sections, segmentation of audio into meaningful units, and separation of harmonic and percussive content.

**Scope**: This page covers the `librosa.segment` and `librosa.decompose` modules. For beat tracking and onset detection that often precede structural analysis, see [Onset and Beat Analysis](#5). For feature extraction that provides input to these methods, see [Feature Extraction](#4).

## System Overview

The structural analysis and decomposition system consists of two primary modules that work together to analyze and separate audio content:

```mermaid
graph TB
    subgraph "Input Features"
        Chroma["Chroma Features<br/>librosa.feature.chroma_*"]
        MFCC["MFCCs<br/>librosa.feature.mfcc"]
        Spectral["Spectral Features<br/>librosa.feature.spectral_*"]
        STFT["STFT Matrix<br/>librosa.stft"]
    end
    
    subgraph "librosa.segment Module"
        RecMat["recurrence_matrix()<br/>Self-similarity analysis"]
        CrossSim["cross_similarity()<br/>Compare sequences"]
        LagDom["recurrence_to_lag()<br/>lag_to_recurrence()<br/>Time-lag transforms"]
        PathEnh["path_enhance()<br/>Diagonal enhancement"]
        Cluster["agglomerative()<br/>Temporal clustering"]
        SubSeg["subsegment()<br/>Segment subdivision"]
    end
    
    subgraph "librosa.decompose Module"
        HPSS["hpss()<br/>Harmonic-percussive separation"]
        Decomp["decompose()<br/>NMF/matrix factorization"]
        NNFilt["nn_filter()<br/>Nearest-neighbor filtering"]
    end
    
    subgraph "Analysis Outputs"
        Boundaries["Segment Boundaries<br/>Frame indices"]
        Components["Signal Components<br/>H, P, or basis matrices"]
        SimilarityMat["Similarity Matrices<br/>Recurrence/affinity"]
    end
    
    Chroma --> RecMat
    MFCC --> RecMat
    Spectral --> RecMat
    Chroma --> CrossSim
    MFCC --> CrossSim
    
    RecMat --> LagDom
    RecMat --> PathEnh
    RecMat --> NNFilt
    RecMat --> Cluster
    CrossSim --> Cluster
    
    PathEnh --> Cluster
    Cluster --> SubSeg
    
    STFT --> HPSS
    STFT --> Decomp
    Spectral --> Decomp
    
    RecMat --> NNFilt
    
    RecMat --> SimilarityMat
    CrossSim --> SimilarityMat
    Cluster --> Boundaries
    SubSeg --> Boundaries
    HPSS --> Components
    Decomp --> Components
```

**Sources**: [librosa/segment.py:1-57](), [librosa/decompose.py:1-29]()

## Recurrence and Self-Similarity Analysis

The `recurrence_matrix()` function forms the foundation of structural analysis by computing a self-similarity matrix that reveals repetitive patterns in audio.

### Core Functionality

```mermaid
graph LR
    subgraph "Input Processing"
        Data["data<br/>[d, n] feature matrix"]
        Flatten["Flatten leading dims<br/>to [t, -1]"]
    end
    
    subgraph "Nearest Neighbor Search"
        KNN["sklearn.neighbors<br/>NearestNeighbors"]
        KGraph["kneighbors_graph()<br/>Build adjacency"]
    end
    
    subgraph "Post-Processing"
        Diagonal["Remove diagonal<br/>width parameter"]
        Topk["Retain top-k<br/>per frame"]
        Symmetry["Apply sym=True<br/>mutual nearest neighbors"]
    end
    
    subgraph "Output Modes"
        Connectivity["mode='connectivity'<br/>Binary matrix"]
        Distance["mode='distance'<br/>Distance values"]
        Affinity["mode='affinity'<br/>exp(-dist/bandwidth)"]
    end
    
    Data --> Flatten
    Flatten --> KNN
    KNN --> KGraph
    KGraph --> Diagonal
    Diagonal --> Topk
    Topk --> Symmetry
    Symmetry --> Connectivity
    Symmetry --> Distance
    Symmetry --> Affinity
```

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `k` | Number of nearest neighbors | `2 * ceil(sqrt(t - 2*width + 1))` |
| `width` | Diagonal suppression band | `1` |
| `metric` | Distance metric | `'euclidean'` |
| `sym` | Enforce mutual nearest neighbors | `False` |
| `sparse` | Return sparse matrix | `False` |
| `mode` | Output type | `'connectivity'` |
| `bandwidth` | Affinity kernel bandwidth | `'med_k_scalar'` |
| `self` | Include self-loops | `False` |

**Sources**: [librosa/segment.py:383-689](), [tests/test_segment.py:148-191]()

### Bandwidth Estimation Strategies

When `mode='affinity'`, the `bandwidth` parameter controls the affinity kernel. Multiple automatic estimation strategies are supported:

```mermaid
graph TB
    Input["Distance Matrix<br/>from k-NN search"]
    
    subgraph "Bandwidth Modes"
        MedK["'med_k_scalar'<br/>Median of k-th distances<br/>scalar value"]
        MeanK["'mean_k'<br/>Arithmetic mean per pair<br/>(d_i^k + d_j^k) / 2"]
        GMeanK["'gmean_k'<br/>Geometric mean per pair<br/>sqrt(d_i^k * d_j^k)"]
        MeanKAvg["'mean_k_avg'<br/>Mean of avg k distances"]
        GMeanKAvg["'gmean_k_avg'<br/>Geometric mean of avg k distances"]
        MeanKPair["'mean_k_avg_and_pair'<br/>Include pairwise distance"]
        Custom["ndarray or float<br/>User-provided bandwidth"]
    end
    
    Output["Affinity Values<br/>exp(-distance / bandwidth)"]
    
    Input --> MedK
    Input --> MeanK
    Input --> GMeanK
    Input --> MeanKAvg
    Input --> GMeanKAvg
    Input --> MeanKPair
    Input --> Custom
    
    MedK --> Output
    MeanK --> Output
    GMeanK --> Output
    MeanKAvg --> Output
    GMeanKAvg --> Output
    MeanKPair --> Output
    Custom --> Output
```

**Sources**: [librosa/segment.py:459-500](), [librosa/segment.py:1101-1213]()

### Multi-Channel Support

Both `recurrence_matrix()` and `cross_similarity()` support multi-channel inputs by automatically flattening leading dimensions:

```python
# Input: (channels, features, time)
data.shape == (2, 10, 100)

# Automatically reshaped to: (time, channels * features)
# Internal shape: (100, 20)
```

**Sources**: [librosa/segment.py:418-424](), [librosa/segment.py:257-273](), [tests/test_segment.py:301-312]()

## Cross-Similarity Analysis

The `cross_similarity()` function computes similarity between two different sequences, useful for comparing sections or matching query patterns:

```mermaid
graph TB
    subgraph "Input Sequences"
        DataRef["data_ref<br/>[d, n_ref]"]
        Data["data<br/>[d, n]"]
    end
    
    subgraph "Processing"
        Reshape["Reshape to<br/>[n_ref, -1] and [n, -1]"]
        FitKNN["Fit k-NN on data_ref"]
        Query["Query with data"]
        BuildGraph["Build k-NN graph<br/>n_ref x n"]
    end
    
    subgraph "Output Options"
        SparseMat["sparse=True<br/>scipy.sparse.csc_matrix"]
        DenseMat["sparse=False<br/>np.ndarray"]
        FullMat["full=True<br/>Complete distance/affinity"]
    end
    
    DataRef --> Reshape
    Data --> Reshape
    Reshape --> FitKNN
    FitKNN --> Query
    Query --> BuildGraph
    BuildGraph --> SparseMat
    BuildGraph --> DenseMat
    BuildGraph --> FullMat
```

**Key Difference from Recurrence**: `cross_similarity()` produces a non-square matrix `[n_ref, n]` where rows correspond to reference sequence frames and columns to comparison sequence frames.

**Sources**: [librosa/segment.py:90-344](), [tests/test_segment.py:27-44]()

## Time-Lag Domain Analysis

The time-lag domain transformation reveals diagonal structures in recurrence matrices as horizontal patterns, enabling detection of section changes:

### Transformation Pipeline

```mermaid
graph LR
    subgraph "Time-Time Domain"
        Rec["Recurrence Matrix<br/>[n, n]<br/>rec[i,j] = similarity"]
    end
    
    subgraph "Shear Transform"
        ShearOp["util.shear(factor=-1)<br/>Diagonal to horizontal"]
        Pad["Optional zero-padding<br/>pad=True adds n zeros"]
    end
    
    subgraph "Time-Lag Domain"
        Lag["Lag Matrix<br/>[2n, n] or [n, n]<br/>lag[i,j] = rec[i+j, j]"]
    end
    
    subgraph "Inverse Transform"
        UnShear["util.shear(factor=+1)<br/>Horizontal to diagonal"]
        Unpad["Extract [n, n] slice"]
    end
    
    Rec --> ShearOp
    ShearOp --> Pad
    Pad --> Lag
    Lag --> UnShear
    UnShear --> Unpad
    Unpad --> Rec
```

**Purpose**: Diagonal structures in recurrence matrices (repeated sections) become horizontal bands in the lag domain, which can be filtered using standard image processing techniques.

**Sources**: [librosa/segment.py:697-800](), [librosa/segment.py:803-878]()

### Filtering in Time-Lag Space

The `timelag_filter()` decorator automates the conversion pipeline for applying filters:

```python
# Typical usage
from scipy.ndimage import median_filter

diagonal_median = librosa.segment.timelag_filter(median_filter)
rec_filtered = diagonal_median(rec, size=(1, 31), mode='mirror')
```

This is equivalent to:
```python
lag = librosa.segment.recurrence_to_lag(rec)
lag_filtered = median_filter(lag, size=(1, 31), mode='mirror')
rec_filtered = librosa.segment.lag_to_recurrence(lag_filtered)
```

**Sources**: [librosa/segment.py:884-961](), [tests/test_segment.py:456-468]()

## Path Enhancement

The `path_enhance()` function enhances diagonal structures in recurrence matrices using multi-scale filtering:

```mermaid
graph TB
    subgraph "Input"
        R["Recurrence Matrix R"]
    end
    
    subgraph "Multi-Scale Filtering"
        Filters["Generate n_filters<br/>diagonal filters<br/>at different scales"]
        Apply["Apply each filter<br/>via scipy.ndimage"]
        Ratios["Filter ratios from<br/>min_ratio to max_ratio"]
    end
    
    subgraph "Processing Options"
        ZeroMean["zero_mean=True<br/>Subtract mean"]
        Clip["clip=True<br/>Clamp negatives to 0"]
    end
    
    subgraph "Output"
        Enhanced["Enhanced Matrix<br/>Diagonal paths emphasized"]
    end
    
    R --> Filters
    Filters --> Ratios
    Ratios --> Apply
    Apply --> ZeroMean
    ZeroMean --> Clip
    Clip --> Enhanced
```

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `n` | Window size for filter | Required |
| `n_filters` | Number of diagonal filters | `1` |
| `window` | Window function ('hann', 'rect') | `'hann'` |
| `max_ratio` | Maximum filter slope | `1.0` |
| `min_ratio` | Minimum filter slope | `None` |
| `zero_mean` | Subtract mean before filtering | `False` |
| `clip` | Clamp negative values | `False` |

**Sources**: [librosa/segment.py:1217-1433](), [tests/test_segment.py:525-560]()

## Temporal Clustering and Segmentation

### Agglomerative Clustering

The `agglomerative()` function performs constrained hierarchical clustering to detect segment boundaries:

```mermaid
graph TB
    subgraph "Input"
        Data["Feature Matrix<br/>[d, n]"]
        RecMat["Or pre-computed<br/>recurrence matrix"]
    end
    
    subgraph "Clustering Process"
        Compute["Compute recurrence<br/>if not provided"]
        Conn["Build connectivity<br/>constraint graph"]
        SKLearn["sklearn.cluster<br/>AgglomerativeClustering"]
        Merge["Hierarchical merging<br/>with constraints"]
    end
    
    subgraph "Boundary Detection"
        Labels["Cluster labels<br/>per frame"]
        Changes["Detect label changes<br/>np.flatnonzero(diff)"]
        Bound["Boundary indices<br/>frame positions"]
    end
    
    Data --> Compute
    RecMat --> Conn
    Compute --> Conn
    Conn --> SKLearn
    SKLearn --> Merge
    Merge --> Labels
    Labels --> Changes
    Changes --> Bound
```

**Sources**: [librosa/segment.py:1045-1215](), [tests/test_segment.py:577-613]()

### Subsegmentation

The `subsegment()` function subdivides existing segments using constrained clustering:

```mermaid
graph TB
    Input["Input Boundaries<br/>Beat or segment frames"]
    
    subgraph "For Each Interval"
        Extract["Extract data slice<br/>between boundaries"]
        Check["Check n_frames"]
        Cluster["Cluster into<br/>n_segments parts"]
        Fallback["If too few frames<br/>split per-frame"]
    end
    
    Output["Refined Boundaries<br/>Sub-segment positions"]
    
    Input --> Extract
    Extract --> Check
    Check --> Cluster
    Check --> Fallback
    Cluster --> Output
    Fallback --> Output
```

**Use Case**: Given beat boundaries, further subdivide each beat into sub-beats based on feature clustering.

**Sources**: [librosa/segment.py:964-1042](), [tests/test_segment.py:488-515]()

## Matrix Decomposition

The `decompose()` function provides a unified interface for matrix factorization methods, with Non-negative Matrix Factorization (NMF) as the default:

### Decomposition Architecture

```mermaid
graph TB
    subgraph "Input"
        S["Spectrogram S<br/>[n_features, n_samples]"]
        Multi["Multi-channel support<br/>Flattens leading dims"]
    end
    
    subgraph "Transformer Selection"
        Default["transformer=None<br/>Uses sklearn.decomposition.NMF"]
        Custom["Custom transformer<br/>Any sklearn-compatible object"]
    end
    
    subgraph "Decomposition"
        Transpose["Transpose to [n_samples, n_features]<br/>sklearn convention"]
        FitTrans["fit_transform() or transform()<br/>Controlled by fit parameter"]
        Extract["Extract components_ and activations"]
    end
    
    subgraph "Post-Processing"
        Reshape["Reshape components<br/>Restore original dims"]
        Sort["Optional sorting<br/>By peak frequency"]
    end
    
    subgraph "Output"
        Components["components<br/>[n_features, n_components]"]
        Activations["activations<br/>[n_components, n_samples]"]
        Approx["S ≈ components @ activations"]
    end
    
    S --> Multi
    Multi --> Default
    Multi --> Custom
    Default --> Transpose
    Custom --> Transpose
    Transpose --> FitTrans
    FitTrans --> Extract
    Extract --> Reshape
    Reshape --> Sort
    Sort --> Components
    Sort --> Activations
    Components --> Approx
    Activations --> Approx
```

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `n_components` | Number of basis components | `n_features` |
| `transformer` | Decomposition object | `None` (uses NMF) |
| `sort` | Sort by peak frequency | `False` |
| `fit` | Fit or use pre-trained | `True` |
| `**kwargs` | Passed to NMF constructor | - |

**Sources**: [librosa/decompose.py:32-207](), [tests/test_decompose.py:24-100]()

### Using Custom Transformers

Any sklearn-compatible decomposition object can be used:

```python
import sklearn.decomposition

# Dictionary learning
T = sklearn.decomposition.MiniBatchDictionaryLearning(n_components=16)
comps, acts = librosa.decompose.decompose(S, transformer=T)

# PCA (components may be negative)
T = sklearn.decomposition.PCA(n_components=10)
comps, acts = librosa.decompose.decompose(S, transformer=T)
```

**Sources**: [tests/test_decompose.py:33-41](), [tests/test_decompose.py:44-60]()

## Harmonic-Percussive Source Separation (HPSS)

HPSS separates spectrograms into harmonic and percussive components using median filtering:

### Algorithm Overview

```mermaid
graph TB
    subgraph "Input Processing"
        Input["Input S<br/>Real or complex"]
        MagPhase["Extract magnitude<br/>and phase if complex"]
    end
    
    subgraph "Median Filtering"
        HarmFilter["Horizontal median filter<br/>size=(1, kernel_harm)<br/>Enhances horizontal lines"]
        PercFilter["Vertical median filter<br/>size=(kernel_perc, 1)<br/>Enhances vertical lines"]
    end
    
    subgraph "Soft Masking"
        HarmMask["mask_H = softmask()<br/>harm vs perc*margin_harm"]
        PercMask["mask_P = softmask()<br/>perc vs harm*margin_perc"]
        Power["Wiener filter exponent<br/>power parameter"]
    end
    
    subgraph "Output"
        Harmonic["Harmonic: S * mask_H * phase"]
        Percussive["Percussive: S * mask_P * phase"]
        Residual["Residual: S - H - P<br/>if margin > 1"]
    end
    
    Input --> MagPhase
    MagPhase --> HarmFilter
    MagPhase --> PercFilter
    HarmFilter --> HarmMask
    PercFilter --> PercMask
    HarmMask --> Power
    PercMask --> Power
    Power --> Harmonic
    Power --> Percussive
    Harmonic --> Residual
    Percussive --> Residual
```

**Key Principles**:
- **Harmonic content**: Tends to persist horizontally (constant frequency over time)
- **Percussive content**: Tends to be localized vertically (broadband transients)
- **Median filtering**: Enhances these characteristic patterns
- **Soft masking**: Allocates energy proportionally rather than binary assignment

**Sources**: [librosa/decompose.py:210-408]()

### HPSS Parameters

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `kernel_size` | Median filter widths `(harm, perc)` | `31` (both) |
| `power` | Wiener filter exponent | `2.0` |
| `mask` | Return masks instead of components | `False` |
| `margin` | Separation margins `(harm, perc)` | `1.0` (both) |

**Margin Effects**:
- `margin = 1.0`: Hard separation, `H + P = S`
- `margin > 1.0`: Soft separation, `H + P < S`, creates residual `R = S - H - P`
- Larger margins increase separation but lose more energy

**Sources**: [librosa/decompose.py:244-353](), [tests/test_decompose.py:119-143]()

## Nearest-Neighbor Filtering

The `nn_filter()` function denoises spectrograms by aggregating similar frames:

### Filtering Pipeline

```mermaid
graph TB
    subgraph "Input"
        S["Input Data S<br/>[d, n]"]
        RecOpt["Optional recurrence<br/>matrix"]
    end
    
    subgraph "Recurrence Computation"
        ComputeRec["Compute if not provided<br/>recurrence_matrix(S)"]
        Sparse["Force sparse format<br/>scipy.sparse.csc_matrix"]
    end
    
    subgraph "Aggregation"
        Extract["For each frame i<br/>Extract neighbors j from rec[i]"]
        Aggregate["Apply aggregate function<br/>np.mean or np.median"]
        Weighted["If aggregate=np.average<br/>Use rec values as weights"]
    end
    
    subgraph "Output"
        Filtered["S_filtered<br/>Denoised data"]
    end
    
    S --> ComputeRec
    RecOpt --> Sparse
    ComputeRec --> Sparse
    Sparse --> Extract
    Extract --> Aggregate
    Extract --> Weighted
    Aggregate --> Filtered
    Weighted --> Filtered
```

**Aggregation Strategies**:

| Function | Effect | Use Case |
|----------|--------|----------|
| `np.mean` | Average neighbors equally | Default smoothing |
| `np.median` | Robust to outliers | Sparse denoising (REPET-SIM) |
| `np.average` | Weighted by affinity | Non-local means |

**Sources**: [librosa/decompose.py:411-597](), [tests/test_decompose.py:150-245]()

### Non-Local Means Implementation

For non-local means denoising, provide an affinity matrix and use weighted averaging:

```python
# Compute affinity recurrence matrix
rec = librosa.segment.recurrence_matrix(S, mode='affinity', 
                                        metric='cosine', sparse=True)

# Apply weighted averaging
S_nlm = librosa.decompose.nn_filter(S, rec=rec, aggregate=np.average)
```

**Sources**: [tests/test_decompose.py:231-244]()

## Common Workflows

### Structure Analysis Workflow

```mermaid
graph TB
    Audio["Load Audio<br/>librosa.load()"]
    
    subgraph "Feature Extraction"
        Chroma["Compute Chroma<br/>librosa.feature.chroma_cqt()"]
        Stack["Time-delay embedding<br/>librosa.feature.stack_memory()"]
    end
    
    subgraph "Similarity Analysis"
        Rec["Recurrence matrix<br/>segment.recurrence_matrix()"]
        Enhance["Path enhancement<br/>segment.path_enhance()"]
        Lag["Convert to lag domain<br/>segment.recurrence_to_lag()"]
    end
    
    subgraph "Segmentation"
        Cluster["Agglomerative clustering<br/>segment.agglomerative()"]
        Boundaries["Extract boundaries"]
    end
    
    Audio --> Chroma
    Chroma --> Stack
    Stack --> Rec
    Rec --> Enhance
    Enhance --> Lag
    Lag --> Cluster
    Cluster --> Boundaries
```

**Sources**: [tests/test_segment.py:470-486](), [librosa/segment.py:217-256]()

### Source Separation Workflow

```mermaid
graph TB
    Audio["Load Audio<br/>librosa.load()"]
    STFT["Compute STFT<br/>librosa.stft()"]
    
    subgraph "HPSS Separation"
        Separate["Separate components<br/>decompose.hpss()"]
        Harmonic["Harmonic component"]
        Percussive["Percussive component"]
    end
    
    subgraph "Reconstruction"
        ISTFTH["Inverse STFT<br/>librosa.istft(H)"]
        ISTFTP["Inverse STFT<br/>librosa.istft(P)"]
        AudioH["Harmonic audio"]
        AudioP["Percussive audio"]
    end
    
    Audio --> STFT
    STFT --> Separate
    Separate --> Harmonic
    Separate --> Percussive
    Harmonic --> ISTFTH
    Percussive --> ISTFTP
    ISTFTH --> AudioH
    ISTFTP --> AudioP
```

**Sources**: [tests/test_decompose.py:145-148](), [librosa/decompose.py:294-348]()

### Combined Analysis and Decomposition

```mermaid
graph TB
    Audio["Audio Signal"]
    
    subgraph "Decomposition First"
        HPSS1["HPSS separation"]
        HComp["Harmonic component"]
        PComp["Percussive component"]
    end
    
    subgraph "Feature Extraction"
        HChroma["Chroma from harmonic<br/>Tonal analysis"]
        POnset["Onset strength from percussive<br/>Rhythm analysis"]
    end
    
    subgraph "Structure Analysis"
        HSim["Harmonic similarity<br/>Chord/key changes"]
        PSim["Percussive similarity<br/>Rhythmic patterns"]
        Combined["Combined analysis<br/>Multi-faceted structure"]
    end
    
    Audio --> HPSS1
    HPSS1 --> HComp
    HPSS1 --> PComp
    HComp --> HChroma
    PComp --> POnset
    HChroma --> HSim
    POnset --> PSim
    HSim --> Combined
    PSim --> Combined
```

This workflow leverages both decomposition and structural analysis to understand different aspects of musical structure.

**Sources**: [librosa/decompose.py:210-408](), [librosa/segment.py:383-689]()

---

