<!-- source: DeepWiki mcp.deepwiki.com · repo pgvector/pgvector · extra page IVFFlat Overview and Structure · fetched 2026-11-19 -->

# IVFFlat Overview and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/ivfbuild.c](src/ivfbuild.c)
- [src/ivfflat.h](src/ivfflat.h)
- [src/ivfinsert.c](src/ivfinsert.c)
- [src/ivfkmeans.c](src/ivfkmeans.c)
- [src/ivfutils.c](src/ivfutils.c)

</details>



This document provides a technical overview of the IVFFlat (Inverted File with Flat compression) index access method in pgvector. It covers the algorithm design, data structures, inverted list organization, and k-means clustering implementation.

For information on building IVFFlat indexes, see [Building IVFFlat Indexes](#5.2.2). For query processing details, see [Querying IVFFlat Indexes](#5.2.3). For configuration parameters, see [IVFFlat Configuration Parameters](#5.2.4).

## What is IVFFlat?

IVFFlat is an approximate nearest neighbor (ANN) index that partitions vectors into clusters (called "lists") using k-means clustering. At query time, it searches only the lists whose centroids are closest to the query vector, providing a speed/accuracy tradeoff.

**Key Characteristics:**
- **Faster build times** compared to HNSW - typically 2-10x faster on large datasets
- **Lower memory usage** during build and at runtime
- **Lower recall** at equivalent query speeds compared to HNSW
- **Requires data** at index creation time for k-means clustering (unlike HNSW)
- **Two-level search**: find closest lists, then scan those lists exhaustively

Sources: [README.md:330-348]()

## IVFFlat Algorithm Overview

```mermaid
graph TB
    subgraph "Index Build Process"
        SAMPLE["1. Sample Rows<br/>reservoir_sampling<br/>~50 samples per list"]
        KMEANS["2. K-means Clustering<br/>ElkanKmeans()<br/>Compute centroids"]
        ASSIGN["3. Assign Tuples<br/>AddTupleToSort()<br/>Assign to nearest centroid"]
        LOAD["4. Load Tuples<br/>InsertTuples()<br/>Write sorted tuples to pages"]
    end
    
    subgraph "Query Process"
        FIND["1. Find Closest Lists<br/>GetScanLists()<br/>Compare to centroids"]
        PROBE["2. Probe Lists<br/>GetScanItems()<br/>Exhaustive scan of lists"]
        SORT["3. Sort Results<br/>tuplesort<br/>Order by distance"]
    end
    
    subgraph "Insert Process"
        FINDLIST["FindInsertPage()<br/>Find closest centroid"]
        ADDTUPLE["InsertTuple()<br/>Add to list's pages"]
    end
    
    SAMPLE --> KMEANS
    KMEANS --> ASSIGN
    ASSIGN --> LOAD
    
    FIND --> PROBE
    PROBE --> SORT
    
    FINDLIST --> ADDTUPLE
    
    style KMEANS fill:#f9f9f9
    style PROBE fill:#f9f9f9
```

**IVFFlat Algorithm Flow**

The algorithm operates in three distinct phases: build, query, and insert. Each phase uses different code paths optimized for its specific requirements.

Sources: [src/ivfbuild.c:1-1000](), [src/ivfkmeans.c:1-584](), [README.md:330-419]()

## Core Data Structures

### Metapage Structure

The metapage stores global index metadata and is always located at block 0 (`IVFFLAT_METAPAGE_BLKNO`).

```mermaid
graph LR
    subgraph "IvfflatMetaPageData"
        MAGIC["magicNumber<br/>0x14FF1A7"]
        VERSION["version<br/>IVFFLAT_VERSION (1)"]
        DIM["dimensions<br/>uint16"]
        LISTS["lists<br/>uint16"]
    end
    
    MAGIC --> VERSION
    VERSION --> DIM
    DIM --> LISTS
```

**Metapage Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `magicNumber` | `uint32` | Magic number for validation (`0x14FF1A7`) |
| `version` | `uint32` | Index version (`IVFFLAT_VERSION = 1`) |
| `dimensions` | `uint16` | Number of dimensions in vectors |
| `lists` | `uint16` | Number of inverted lists |

Sources: [src/ivfflat.h:226-234](), [src/ivfbuild.c:448-471]()

### List Metadata Structure

Each inverted list has metadata describing its centroid and page locations.

```mermaid
graph TB
    subgraph "IvfflatListData"
        START["startPage<br/>BlockNumber<br/>First data page"]
        INSERT["insertPage<br/>BlockNumber<br/>Current insert page"]
        CENTER["center<br/>Vector<br/>Cluster centroid"]
    end
    
    START -.->|"points to"| DATAPAGE1["Data Page Chain"]
    INSERT -.->|"points to"| DATAPAGE2["Current insert point"]
    CENTER -.->|"compared with"| QUERY["Query vector"]
```

**List Metadata Components**

The `IvfflatListData` structure contains:
- `startPage`: First page in the chain of data pages for this list
- `insertPage`: Page where new tuples should be inserted (may differ from start during concurrent operations)
- `center`: The centroid vector for this cluster

Sources: [src/ivfflat.h:245-252](), [src/ivfutils.c:188-230]()

### Page Opaque Data

All IVFFlat index pages share a common opaque structure for chaining pages together.

```c
typedef struct IvfflatPageOpaqueData
{
    BlockNumber nextblkno;    // Next page in chain
    uint16      unused;       // Reserved
    uint16      page_id;      // IVFFLAT_PAGE_ID (0xFF84)
} IvfflatPageOpaqueData;
```

The `page_id` field is used to verify that a page belongs to an IVFFlat index. The `nextblkno` field creates linked lists of pages for list metadata and data pages.

Sources: [src/ivfflat.h:236-243]()

## Inverted List Structure

```mermaid
graph TB
    subgraph "Disk Layout"
        META["Block 0<br/>Metapage<br/>IvfflatMetaPageData"]
        
        subgraph "List Metadata Pages"
            LIST_PAGE1["Block 1<br/>List Page<br/>Multiple IvfflatList entries"]
            LIST_PAGE2["Block 2<br/>List Page<br/>(if needed)"]
        end
        
        subgraph "List 0 Data"
            L0_START["Block N<br/>Start Page<br/>Vector tuples"]
            L0_NEXT["Block N+1<br/>Next Page<br/>Vector tuples"]
            L0_INSERT["Block N+M<br/>Insert Page<br/>Vector tuples"]
        end
        
        subgraph "List 1 Data"
            L1_START["Block P<br/>Start Page"]
            L1_DOTS["..."]
        end
    end
    
    META --> LIST_PAGE1
    LIST_PAGE1 -->|"nextblkno"| LIST_PAGE2
    
    LIST_PAGE1 -.->|"list[0].startPage"| L0_START
    LIST_PAGE1 -.->|"list[0].insertPage"| L0_INSERT
    LIST_PAGE1 -.->|"list[1].startPage"| L1_START
    
    L0_START -->|"nextblkno"| L0_NEXT
    L0_NEXT -->|"nextblkno"| L0_INSERT
    
    L1_START -->|"nextblkno"| L1_DOTS
```

**IVFFlat On-Disk Structure**

The index consists of three types of pages:

1. **Metapage** (Block 0): Contains global metadata
2. **List Pages** (Starting at Block 1): Store `IvfflatList` entries with centroids and page pointers
3. **Data Pages**: Store actual index tuples, organized into chains per list

### List Organization

Each inverted list maintains:
- A **centroid vector** representing the cluster center
- A **page chain** containing all vectors assigned to this list
- **Insert tracking** to efficiently add new vectors

When vectors are added to the index, they are assigned to the list with the nearest centroid using the index's distance function.

Sources: [src/ivfflat.h:245-252](), [src/ivfbuild.c:254-314](), [src/ivfbuild.c:476-521]()

## K-means Clustering Implementation

IVFFlat uses Elkan's k-means algorithm for efficient clustering with triangle inequality bounds.

### Algorithm Selection

```mermaid
graph TD
    START["IvfflatKmeans()"]
    CHECK{{"samples.length == 0?"}}
    RANDOM["RandomCenters()<br/>Generate random centroids"]
    ELKAN["ElkanKmeans()<br/>Triangle inequality optimization"]
    CHECK_CENTERS["CheckCenters()<br/>Validate results"]
    END["Return centers"]
    
    START --> CHECK
    CHECK -->|"yes"| RANDOM
    CHECK -->|"no"| ELKAN
    RANDOM --> CHECK_CENTERS
    ELKAN --> CHECK_CENTERS
    CHECK_CENTERS --> END
```

**K-means Entry Point**

Sources: [src/ivfkmeans.c:566-583]()

### Elkan's K-means Algorithm

The implementation uses Elkan's algorithm, which leverages the triangle inequality to avoid unnecessary distance calculations. This is critical for performance when clustering high-dimensional vectors.

**Key Components:**

| Component | Function | Purpose |
|-----------|----------|---------|
| **Initialization** | `InitCenters()` | k-means++ initialization for better convergence |
| **Lower Bounds** | `lowerBound[j * numCenters + k]` | Lower bound on distance from sample j to center k |
| **Upper Bounds** | `upperBound[j]` | Upper bound on distance from sample j to closest center |
| **Center Distances** | `halfcdist[j * numCenters + k]` | Half the distance between centers j and k |
| **Assignment** | `closestCenters[j]` | Closest center for each sample |

### Triangle Inequality Optimization

Elkan's algorithm uses three key optimizations:

1. **Skip calculations** when `upperBound[j] <= s[c]` where `s[c]` is the minimum distance to other centers
2. **Avoid recomputation** when `upperBound[j] <= lowerBound[j * numCenters + k]`
3. **Use center distances** to prune: `upperBound[j] <= halfcdist[closestCenter[j] * numCenters + k]`

```mermaid
graph LR
    subgraph "Iteration Loop (max 500)"
        STEP1["Step 1: Compute<br/>Center-to-Center<br/>Distances"]
        STEP2["Step 2-3: Assign<br/>Samples to Centers<br/>Using Bounds"]
        STEP4["Step 4: Compute<br/>New Centers<br/>ComputeNewCenters()"]
        STEP5["Step 5-6: Update<br/>Bounds Based on<br/>Center Movement"]
        STEP7["Step 7: Replace<br/>Old Centers"]
        
        STEP1 --> STEP2
        STEP2 --> STEP4
        STEP4 --> STEP5
        STEP5 --> STEP7
        STEP7 -.->|"converged?"| END["Done"]
        STEP7 -.->|"continue"| STEP1
    end
```

**Elkan K-means Iteration Steps**

Sources: [src/ivfkmeans.c:263-498]()

### K-means++ Initialization

The algorithm uses k-means++ for intelligent center initialization, which provides provably better results than random initialization.

**Initialization Process:**

1. Choose first center uniformly at random
2. For each remaining center:
   - Compute distance squared from each sample to nearest existing center
   - Choose next center with probability proportional to distance squared
3. Build initial lower bounds during initialization

The implementation maintains a `weight` array storing the squared distance from each sample to its nearest center, which is updated incrementally as centers are added.

Sources: [src/ivfkmeans.c:20-93]()

### Spherical K-means for Inner Product

For distance functions based on inner product or cosine similarity, IVFFlat uses **spherical k-means** where centroids are normalized to unit length. This is controlled by the `IVFFLAT_KMEANS_NORM_PROC` support function.

The normalization is applied:
- During center initialization: `InitCenters()` → `NormCenters()`
- After each iteration: `ComputeNewCenters()` → `NormCenters()`

Sources: [src/ivfkmeans.c:95-121](), [src/ivfkmeans.c:196-252]()

## Build State and Memory Management

### Build State Structure

```mermaid
graph TB
    subgraph "IvfflatBuildState"
        INFO["Relations & Metadata<br/>heap, index, indexInfo<br/>typeInfo, dimensions, lists"]
        STATS["Statistics<br/>indtuples, reltuples"]
        FUNCS["Support Functions<br/>procinfo, normprocinfo<br/>kmeansnormprocinfo"]
        DATA["Vector Data<br/>samples, centers<br/>listInfo"]
        SORT["Sorting State<br/>sortstate, sortdesc<br/>slot"]
        PARALLEL["Parallel Build<br/>ivfleader"]
    end
    
    INFO --> STATS
    STATS --> FUNCS
    FUNCS --> DATA
    DATA --> SORT
    SORT --> PARALLEL
```

**IvfflatBuildState Components**

The `IvfflatBuildState` structure maintains all state during index construction:

| Category | Fields | Purpose |
|----------|--------|---------|
| Relations | `heap`, `index`, `indexInfo` | Access to base table and index |
| Type Info | `typeInfo`, `dimensions`, `lists` | Vector type and configuration |
| Functions | `procinfo`, `normprocinfo`, `kmeansnormprocinfo` | Distance and normalization functions |
| Clustering | `samples`, `centers`, `listInfo` | K-means data structures |
| Sorting | `sortstate`, `sortdesc`, `slot` | Tuple sorting for list assignment |
| Parallel | `ivfleader` | Parallel build coordination |

Sources: [src/ivfflat.h:175-224](), [src/ivfbuild.c:318-385]()

### Memory Requirements

The k-means clustering phase requires substantial memory, calculated as:

```
totalSize = samplesSize + centersSize + newCentersSize + 
            aggSize + centerCountsSize + closestCentersSize +
            lowerBoundSize + upperBoundSize + sSize + 
            halfcdistSize + newcdistSize
```

Where the dominant terms are:
- `lowerBoundSize = numSamples * numCenters * sizeof(float)` - O(samples × lists)
- `halfcdistSize = numCenters * numCenters * sizeof(float)` - O(lists²)

The implementation enforces that `totalSize <= maintenance_work_mem`, raising an error if exceeded.

Sources: [src/ivfkmeans.c:281-303]()

## Type-Specific Support

IVFFlat supports multiple vector types through the `IvfflatTypeInfo` abstraction:

| Type | Max Dimensions | Item Size | Update Function | Sum Function |
|------|---------------|-----------|-----------------|--------------|
| `vector` | 2,000 | `4 * dims + 8` | `VectorUpdateCenter` | `VectorSumCenter` |
| `halfvec` | 4,000 | `2 * dims + 8` | `HalfvecUpdateCenter` | `HalfvecSumCenter` |
| `bit` | 64,000 | `dims / 8 + 8` | `BitUpdateCenter` | `BitSumCenter` |

Each type provides:
- **itemSize()**: Calculate storage size for a center
- **updateCenter()**: Convert float array to type-specific format
- **sumCenter()**: Accumulate vector into float array for averaging
- **normalize()**: Optional normalization function for distance metrics

Sources: [src/ivfutils.c:236-377](), [src/ivfflat.h:28-29]()

## Configuration Limits

```c
#define IVFFLAT_MAX_DIM 2000
#define IVFFLAT_MIN_LISTS 1
#define IVFFLAT_MAX_LISTS 32768
#define IVFFLAT_DEFAULT_LISTS 100
#define IVFFLAT_DEFAULT_PROBES 1
```

**Index Constraints:**

- **Maximum dimensions**: 2,000 (or higher for `halfvec` and `bit` types)
- **List range**: 1 to 32,768 lists
- **Default configuration**: 100 lists, 1 probe
- **Recommended lists**: `rows / 1000` for up to 1M rows, `sqrt(rows)` for larger datasets

Sources: [src/ivfflat.h:28-49](), [README.md:332-347]()

---

