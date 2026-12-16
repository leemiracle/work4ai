<!-- source: DeepWiki mcp.deepwiki.com · repo PointCloudLibrary/pcl · page 5 Spatial Data Structures · fetched 2026-11-19 -->

# Spatial Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octree/include/pcl/octree/impl/octree2buf_base.hpp](octree/include/pcl/octree/impl/octree2buf_base.hpp)
- [octree/include/pcl/octree/impl/octree_base.hpp](octree/include/pcl/octree/impl/octree_base.hpp)
- [octree/include/pcl/octree/impl/octree_iterator.hpp](octree/include/pcl/octree/impl/octree_iterator.hpp)
- [octree/include/pcl/octree/impl/octree_pointcloud.hpp](octree/include/pcl/octree/impl/octree_pointcloud.hpp)
- [octree/include/pcl/octree/impl/octree_pointcloud_voxelcentroid.hpp](octree/include/pcl/octree/impl/octree_pointcloud_voxelcentroid.hpp)
- [octree/include/pcl/octree/impl/octree_search.hpp](octree/include/pcl/octree/impl/octree_search.hpp)
- [octree/include/pcl/octree/octree.h](octree/include/pcl/octree/octree.h)
- [octree/include/pcl/octree/octree2buf_base.h](octree/include/pcl/octree/octree2buf_base.h)
- [octree/include/pcl/octree/octree_base.h](octree/include/pcl/octree/octree_base.h)
- [octree/include/pcl/octree/octree_container.h](octree/include/pcl/octree/octree_container.h)
- [octree/include/pcl/octree/octree_impl.h](octree/include/pcl/octree/octree_impl.h)
- [octree/include/pcl/octree/octree_iterator.h](octree/include/pcl/octree/octree_iterator.h)
- [octree/include/pcl/octree/octree_nodes.h](octree/include/pcl/octree/octree_nodes.h)
- [octree/include/pcl/octree/octree_pointcloud.h](octree/include/pcl/octree/octree_pointcloud.h)
- [octree/include/pcl/octree/octree_pointcloud_changedetector.h](octree/include/pcl/octree/octree_pointcloud_changedetector.h)
- [octree/include/pcl/octree/octree_pointcloud_density.h](octree/include/pcl/octree/octree_pointcloud_density.h)
- [octree/include/pcl/octree/octree_pointcloud_occupancy.h](octree/include/pcl/octree/octree_pointcloud_occupancy.h)
- [octree/include/pcl/octree/octree_pointcloud_pointvector.h](octree/include/pcl/octree/octree_pointcloud_pointvector.h)
- [octree/include/pcl/octree/octree_pointcloud_singlepoint.h](octree/include/pcl/octree/octree_pointcloud_singlepoint.h)
- [octree/include/pcl/octree/octree_pointcloud_voxelcentroid.h](octree/include/pcl/octree/octree_pointcloud_voxelcentroid.h)
- [octree/include/pcl/octree/octree_search.h](octree/include/pcl/octree/octree_search.h)
- [outofcore/CMakeLists.txt](outofcore/CMakeLists.txt)
- [outofcore/include/pcl/outofcore/impl/octree_base.hpp](outofcore/include/pcl/outofcore/impl/octree_base.hpp)
- [outofcore/include/pcl/outofcore/impl/octree_base_node.hpp](outofcore/include/pcl/outofcore/impl/octree_base_node.hpp)
- [outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp](outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp)
- [outofcore/include/pcl/outofcore/impl/octree_ram_container.hpp](outofcore/include/pcl/outofcore/impl/octree_ram_container.hpp)
- [outofcore/include/pcl/outofcore/octree_abstract_node_container.h](outofcore/include/pcl/outofcore/octree_abstract_node_container.h)
- [outofcore/include/pcl/outofcore/octree_base.h](outofcore/include/pcl/outofcore/octree_base.h)
- [outofcore/include/pcl/outofcore/octree_base_node.h](outofcore/include/pcl/outofcore/octree_base_node.h)
- [outofcore/include/pcl/outofcore/octree_disk_container.h](outofcore/include/pcl/outofcore/octree_disk_container.h)
- [outofcore/include/pcl/outofcore/octree_ram_container.h](outofcore/include/pcl/outofcore/octree_ram_container.h)
- [outofcore/tools/CMakeLists.txt](outofcore/tools/CMakeLists.txt)
- [outofcore/tools/outofcore_process.cpp](outofcore/tools/outofcore_process.cpp)
- [test/outofcore/test_outofcore.cpp](test/outofcore/test_outofcore.cpp)

</details>



This document describes PCL's spatial indexing structures used for efficient organization and querying of point cloud data. These structures enable fast nearest neighbor searches, radius queries, voxel operations, and spatial partitioning. The primary implementations are the in-memory octree system (`pcl::octree`) and the out-of-core octree system (`pcl::outofcore`) for datasets exceeding available RAM.

For information about the search module's unified interface and KdTree integration, see [5.3](#5.3).

---

## Overview of Spatial Indexing Structures

PCL provides two main spatial indexing approaches: in-memory octrees for standard point cloud operations and out-of-core octrees for massive datasets. Both use hierarchical spatial partitioning but differ in their storage strategies and intended use cases.

**Diagram: PCL Spatial Data Structure Taxonomy**

```mermaid
graph TB
    subgraph "In-Memory Octree System"
        OctreeBase["OctreeBase<br/>octree_base.h<br/>Generic octree implementation"]
        Octree2Buf["Octree2BufBase<br/>octree2buf_base.h<br/>Double-buffered octree"]
        OctreePointCloud["OctreePointCloud<br/>octree_pointcloud.h<br/>Point cloud specialization"]
        OctreeSearch["OctreePointCloudSearch<br/>octree_search.h<br/>k-NN and radius search"]
        OctreeOccupancy["OctreePointCloudOccupancy<br/>Voxel occupancy tracking"]
        OctreeDensity["OctreePointCloudDensity<br/>Point density per voxel"]
        OctreeChange["OctreePointCloudChangeDetector<br/>Change detection"]
    end
    
    subgraph "Out-of-Core Octree System"
        OutofcoreBase["OutofcoreOctreeBase<br/>outofcore/octree_base.h<br/>Disk-based octree manager"]
        OutofcoreNode["OutofcoreOctreeBaseNode<br/>outofcore/octree_base_node.h<br/>Recursive node structure"]
        DiskContainer["OutofcoreOctreeDiskContainer<br/>octree_disk_container.h<br/>PCD file storage"]
        RamContainer["OutofcoreOctreeRamContainer<br/>octree_ram_container.h<br/>Memory cache"]
    end
    
    subgraph "Supporting Components"
        OctreeKey["OctreeKey<br/>3D voxel addressing"]
        OctreeNodes["OctreeNode types<br/>Branch/Leaf nodes"]
        OctreeContainers["Containers<br/>Point indices storage"]
        Iterators["Iterators<br/>Tree traversal"]
    end
    
    OctreeBase --> OctreePointCloud
    Octree2Buf --> OctreePointCloud
    OctreePointCloud --> OctreeSearch
    OctreePointCloud --> OctreeOccupancy
    OctreePointCloud --> OctreeDensity
    OctreePointCloud --> OctreeChange
    
    OutofcoreBase --> OutofcoreNode
    OutofcoreNode --> DiskContainer
    OutofcoreNode --> RamContainer
    
    OctreeBase --> OctreeKey
    OctreeBase --> OctreeNodes
    OctreeBase --> OctreeContainers
    OctreeBase --> Iterators
    
    OutofcoreBase --> OctreeKey
    OutofcoreBase --> Iterators
    
    style OctreeBase fill:#f9f9f9
    style OutofcoreBase fill:#f9f9f9
```

Sources: [octree/include/pcl/octree/octree_base.h:52-62](), [octree/include/pcl/octree/octree_pointcloud.h:66-72](), [outofcore/include/pcl/outofcore/octree_base.h:149-150](), [outofcore/include/pcl/outofcore/octree_base_node.h:94-95]()

---

## Octree Fundamentals

### Core Octree Classes

The octree implementation in PCL uses a template-based design with customizable container types for branch and leaf nodes. The base class `OctreeBase` provides generic octree functionality, while `OctreePointCloud` specializes it for point cloud data.

| Class | Template Parameters | Purpose |
|-------|-------------------|---------|
| `OctreeBase` | `LeafContainerT`, `BranchContainerT` | Generic octree with customizable storage |
| `Octree2BufBase` | `LeafContainerT`, `BranchContainerT` | Double-buffered octree for change detection |
| `OctreePointCloud` | `PointT`, `LeafContainerT`, `BranchContainerT`, `OctreeT` | Point cloud specialized octree |
| `OctreePointCloudSearch` | `PointT`, `LeafContainerT`, `BranchContainerT` | Adds search operations (k-NN, radius) |

Sources: [octree/include/pcl/octree/octree_base.h:60-62](), [octree/include/pcl/octree/octree2buf_base.h:220-222](), [octree/include/pcl/octree/octree_pointcloud.h:67-72]()

### OctreeKey: Voxel Addressing

The `OctreeKey` structure addresses individual voxels in the octree using discrete 3D coordinates. Each coordinate component uses unsigned integers, and the tree depth determines the maximum key values.

**Diagram: OctreeKey and Spatial Partitioning**

```mermaid
graph LR
    subgraph "3D Space to OctreeKey"
        Point["Point(x, y, z)<br/>Continuous coordinates"]
        Key["OctreeKey<br/>(key.x, key.y, key.z)<br/>Discrete voxel address"]
        Voxel["Voxel in Octree<br/>Resolution-based cell"]
    end
    
    subgraph "Key Generation"
        GenKey["genOctreeKeyforPoint()<br/>octree_pointcloud.hpp:766-776"]
        Resolution["resolution_<br/>Voxel side length"]
        BoundingBox["Bounding Box<br/>(min_x_, min_y_, min_z_)"]
    end
    
    subgraph "Octree Depth"
        DepthMask["depth_mask_<br/>Bit pattern for tree depth"]
        MaxKey["max_key_<br/>Maximum voxel indices"]
        TreeDepth["octree_depth_<br/>Tree depth in levels"]
    end
    
    Point --> GenKey
    Resolution --> GenKey
    BoundingBox --> GenKey
    GenKey --> Key
    Key --> Voxel
    
    TreeDepth --> DepthMask
    TreeDepth --> MaxKey
    DepthMask --> GenKey
```

Sources: [octree/include/pcl/octree/octree_pointcloud.h:766-776](), [octree/include/pcl/octree/octree_base.h:86-96]()

The key generation formula divides space into a uniform grid:
- `key.x = (point.x - min_x_) / resolution_`
- `key.y = (point.y - min_y_) / resolution_`
- `key.z = (point.z - min_z_) / resolution_`

### Node Architecture

Octree nodes come in two types: branch nodes and leaf nodes. Branch nodes have up to 8 children (one per octant), while leaf nodes store actual data via containers.

**Diagram: Octree Node Structure**

```mermaid
graph TB
    subgraph "Node Types"
        OctreeNode["OctreeNode<br/>octree_nodes.h<br/>Abstract base"]
        BranchNode["OctreeBranchNode<br/>Has 8 child pointers"]
        LeafNode["OctreeLeafNode<br/>Has container"]
    end
    
    subgraph "Branch Node Details"
        ChildArray["child_node_array_[8]<br/>Pointers to children"]
        BranchContainer["BranchContainerT<br/>Optional branch data"]
        ChildOps["Child operations:<br/>getChildPtr()<br/>setChildPtr()<br/>hasChild()"]
    end
    
    subgraph "Leaf Node Details"
        LeafContainer["LeafContainerT<br/>Actual data storage"]
        ContainerTypes["Container variants:<br/>OctreeContainerPointIndices<br/>OctreeContainerPointIndex<br/>OctreeContainerEmpty"]
    end
    
    subgraph "Double Buffer Extension"
        BufferedBranch["BufferedBranchNode<br/>octree2buf_base.h:54"]
        TwoBuffers["child_node_array_[2][8]<br/>Two tree structures"]
    end
    
    OctreeNode --> BranchNode
    OctreeNode --> LeafNode
    
    BranchNode --> ChildArray
    BranchNode --> BranchContainer
    BranchNode --> ChildOps
    
    LeafNode --> LeafContainer
    LeafContainer --> ContainerTypes
    
    BranchNode -.->|extends| BufferedBranch
    BufferedBranch --> TwoBuffers
    
    style OctreeNode fill:#f9f9f9
    style BranchNode fill:#e8e8e8
    style LeafNode fill:#e8e8e8
```

Sources: [octree/include/pcl/octree/octree_nodes.h:46-135](), [octree/include/pcl/octree/octree2buf_base.h:54-206](), [octree/include/pcl/octree/octree_container.h]()

### Point Cloud Integration

`OctreePointCloud` extends the generic octree to work efficiently with point cloud data by storing indices rather than copying points.

**Key features:**
- **Zero-copy storage**: Leaf nodes store indices into the input point cloud via `OctreeContainerPointIndices`
- **Automatic bounding box**: The tree automatically adjusts its bounding box to fit all points or uses a predefined box
- **Resolution-based depth**: Tree depth is computed from the desired voxel resolution
- **Dynamic expansion**: The tree can expand its bounding box by adding tree levels when points outside the current bounds are inserted

**Diagram: Point Insertion Flow**

```mermaid
flowchart TB
    Start["addPointsFromInputCloud()<br/>octree_pointcloud.hpp:77-97"]
    CheckFinite["isFinite(point)<br/>Validate point coordinates"]
    AddPoint["addPointIdx(index)<br/>octree_pointcloud.hpp:636-675"]
    
    AdoptBB["adoptBoundingBoxToPoint()<br/>octree_pointcloud.hpp:493-577<br/>Expand if needed"]
    GenKey["genOctreeKeyforPoint()<br/>Generate OctreeKey"]
    
    CreateLeaf["createLeafRecursive()<br/>octree_base.hpp:281-367<br/>Navigate tree"]
    
    DynamicCheck{{"dynamic_depth_enabled_<br/>&&<br/>leaf_obj_count >= max_objs_per_leaf_"}}
    ExpandLeaf["expandLeafNode()<br/>octree_pointcloud.hpp:586-627<br/>Split leaf"]
    
    AddIndex["(*leaf_node)->addPointIndex()<br/>Store point index"]
    
    Start --> CheckFinite
    CheckFinite -->|Valid| AddPoint
    CheckFinite -->|Invalid| Start
    
    AddPoint --> AdoptBB
    AdoptBB --> GenKey
    GenKey --> CreateLeaf
    
    CreateLeaf --> DynamicCheck
    DynamicCheck -->|Yes| ExpandLeaf
    ExpandLeaf --> CreateLeaf
    DynamicCheck -->|No| AddIndex
```

Sources: [octree/include/pcl/octree/impl/octree_pointcloud.hpp:77-97](), [octree/include/pcl/octree/impl/octree_pointcloud.hpp:636-675](), [octree/include/pcl/octree/impl/octree_pointcloud.hpp:493-577]()

### Container Types

Containers determine what data is stored in octree nodes. PCL provides several built-in container types:

| Container | Storage | Use Case |
|-----------|---------|----------|
| `OctreeContainerPointIndices` | `std::vector<index_t>` | Multiple point indices per voxel |
| `OctreeContainerPointIndex` | Single `index_t` | One point per voxel |
| `OctreeContainerEmpty` | No data | Occupancy detection only |

Sources: [octree/include/pcl/octree/octree_container.h]()

---

## Search Operations

The `OctreePointCloudSearch` class extends `OctreePointCloud` with spatial search capabilities including k-nearest neighbors, radius search, and voxel search.

**Diagram: Search Operations Architecture**

```mermaid
graph TB
    subgraph "Search Methods"
        VoxelSearch["voxelSearch()<br/>octree_search.hpp:50-69<br/>Points in same voxel"]
        KNN["nearestKSearch()<br/>octree_search.hpp:82-122<br/>k closest points"]
        ApproxNN["approxNearestSearch()<br/>octree_search.hpp:135-149<br/>Fast approximate NN"]
        RadiusSearch["radiusSearch()<br/>octree_search.hpp:163-188<br/>Points within radius"]
        BoxSearch["boxSearch()<br/>Points in axis-aligned box"]
    end
    
    subgraph "Recursive Implementations"
        KNNRecursive["getKNearestNeighborRecursive()<br/>octree_search.hpp:433-540<br/>Priority queue of candidates"]
        ApproxRecursive["approxNearestSearchRecursive()<br/>octree_search.hpp:543-599<br/>First leaf traversal"]
        RadiusRecursive["getNeighborsWithinRadiusRecursive()<br/>octree_search.hpp:602-710<br/>Bounded search"]
    end
    
    subgraph "Helper Structures"
        PriorityQueue["prioPointQueueEntry<br/>Point + distance"]
        VoxelBounds["getVoxelSquaredSideLen()<br/>Voxel size calculation"]
        BBoxCheck["pointInBoundingBox()<br/>Boundary validation"]
    end
    
    VoxelSearch --> OctreeKey["Generate OctreeKey<br/>Find leaf"]
    KNN --> KNNRecursive
    ApproxNN --> ApproxRecursive
    RadiusSearch --> RadiusRecursive
    
    KNNRecursive --> PriorityQueue
    KNNRecursive --> VoxelBounds
    RadiusRecursive --> VoxelBounds
    
    KNNRecursive --> BBoxCheck
    RadiusRecursive --> BBoxCheck
    
    style VoxelSearch fill:#e8f4f8
    style KNN fill:#e8f4f8
    style RadiusSearch fill:#e8f4f8
```

Sources: [octree/include/pcl/octree/impl/octree_search.hpp:50-710](), [octree/include/pcl/octree/octree_search.h]()

### k-Nearest Neighbor Search

The k-NN search recursively traverses the octree, maintaining a priority queue of candidate points. It prunes branches that cannot contain closer points based on voxel bounding box distances.

**Algorithm steps:**
1. Start at root with the query point
2. For each branch node, compute distance to each child's bounding box
3. Visit children in order of increasing distance
4. At leaf nodes, compute exact distances to all points
5. Maintain top-k candidates in a priority queue
6. Prune branches when their minimum distance exceeds the k-th nearest distance found so far

Sources: [octree/include/pcl/octree/impl/octree_search.hpp:433-540]()

### Radius Search

Radius search finds all points within a specified Euclidean distance from a query point. It uses similar recursive traversal but with different pruning criteria.

**Algorithm steps:**
1. Start at root with query point and radius
2. For each branch node, check if child bounding box intersects query sphere
3. Skip children that don't intersect
4. At leaf nodes, test each point against radius threshold
5. Accumulate all points within radius

Sources: [octree/include/pcl/octree/impl/octree_search.hpp:602-710]()

### Approximate Nearest Neighbor

For faster but approximate results, `approxNearestSearch()` returns the nearest point within the same voxel as the query point, or the nearest point in an adjacent voxel if the query voxel is empty.

Sources: [octree/include/pcl/octree/impl/octree_search.hpp:135-149](), [octree/include/pcl/octree/impl/octree_search.hpp:543-599]()

---

## Out-of-Core Octree System

The out-of-core octree system (`pcl::outofcore`) extends the octree concept to handle datasets that exceed available RAM by storing point data on disk in PCD files and loading only the necessary nodes during queries.

**Diagram: Out-of-Core Architecture**

```mermaid
graph TB
    subgraph "Out-of-Core Octree Components"
        OutofcoreBase["OutofcoreOctreeBase<br/>outofcore/octree_base.h:149<br/>Tree manager"]
        OutofcoreNode["OutofcoreOctreeBaseNode<br/>outofcore/octree_base_node.h:94<br/>Recursive nodes"]
        Metadata["OutofcoreOctreeBaseMetadata<br/>Tree-level metadata"]
        NodeMetadata["OutofcoreOctreeNodeMetadata<br/>Per-node metadata"]
    end
    
    subgraph "Disk Storage"
        TreeStructure["tree.octree<br/>JSON tree metadata"]
        NodeIndex["node.oct_idx<br/>JSON node metadata"]
        NodeData["node-uuid.pcd<br/>Binary point data"]
        DirStructure["Directory hierarchy:<br/>0/ 1/ 2/ ... 7/<br/>One per child"]
    end
    
    subgraph "Container Implementations"
        DiskContainer["OutofcoreOctreeDiskContainer<br/>octree_disk_container.h:75<br/>PCD read/write"]
        RamContainer["OutofcoreOctreeRamContainer<br/>octree_ram_container.h<br/>Memory cache"]
        AbstractContainer["OutofcoreAbstractNodeContainer<br/>Container interface"]
    end
    
    subgraph "LOD Generation"
        LODSystem["Multi-resolution LOD<br/>Random sampling"]
        SamplePercent["sample_percent_<br/>Default: 12.5%"]
        AddWithLOD["addPointCloud_and_genLOD()<br/>octree_base_node.hpp:707-804"]
    end
    
    OutofcoreBase --> OutofcoreNode
    OutofcoreBase --> Metadata
    OutofcoreNode --> NodeMetadata
    
    Metadata --> TreeStructure
    NodeMetadata --> NodeIndex
    OutofcoreNode --> NodeData
    OutofcoreNode --> DirStructure
    
    OutofcoreNode --> AbstractContainer
    AbstractContainer --> DiskContainer
    AbstractContainer --> RamContainer
    
    OutofcoreNode --> LODSystem
    LODSystem --> SamplePercent
    LODSystem --> AddWithLOD
    
    style OutofcoreBase fill:#fff8e1
    style OutofcoreNode fill:#fff8e1
```

Sources: [outofcore/include/pcl/outofcore/octree_base.h:149-235](), [outofcore/include/pcl/outofcore/octree_base_node.h:94-123](), [outofcore/include/pcl/outofcore/octree_disk_container.h:75-94]()

### Disk-Based Storage

Each out-of-core node stores its point data in a PCD file on disk. The directory structure mirrors the octree hierarchy:

```
tree_name/
├── tree_name.octree          # Tree metadata (JSON)
├── tree_name.oct_idx          # Root node metadata (JSON)
├── tree_name-uuid.pcd         # Root LOD points (if LOD enabled)
├── 0/
│   ├── tree_name.oct_idx      # Child 0 metadata
│   ├── tree_name-uuid.pcd     # Child 0 points
│   ├── 0/
│   │   └── ...
│   └── 1/
│       └── ...
├── 1/
│   └── ...
└── 7/
    └── ...
```

Sources: [outofcore/include/pcl/outofcore/octree_base.h:123-142]()

### Level-of-Detail (LOD) System

The out-of-core octree supports multi-resolution queries through automatic LOD generation. When points are inserted with `addPointCloud_and_genLOD()`, the system randomly samples a percentage of points at each level for faster coarse queries.

**LOD insertion process:**
1. Insert points at current node
2. Randomly sample `sample_percent_` (default 12.5%) of points for this LOD
3. Store sampled points in node's PCD file
4. Subdivide remaining points to children
5. Recursively repeat until max depth reached

Sources: [outofcore/include/pcl/outofcore/impl/octree_base_node.hpp:707-804](), [outofcore/include/pcl/outofcore/octree_base_node.h:121]()

### Point Insertion and Query Flow

**Diagram: Out-of-Core Point Insertion**

```mermaid
flowchart TB
    AddCloud["addPointCloud()<br/>octree_base.hpp:237-242"]
    RootAdd["root_node_->addDataToLeaf()<br/>octree_base_node.hpp:355-409"]
    
    CheckDepth{"depth == max_depth?"}
    AddAtMax["addDataAtMaxDepth()<br/>octree_base_node.hpp:620-654<br/>Write to PCD"]
    
    LoadChildren["loadChildren(false)<br/>octree_base_node.hpp:314-334<br/>Load if needed"]
    
    Subdivide["Subdivide points<br/>by octant"]
    CreateChild["createChild(i)<br/>Create missing children"]
    RecurseAdd["Recursively add<br/>to children"]
    
    IncrementLOD["incrementPointsInLOD()<br/>Update LOD counts"]
    WritePCD["payload_->insertRange()<br/>Write to disk"]
    
    AddCloud --> RootAdd
    RootAdd --> CheckDepth
    CheckDepth -->|Yes| AddAtMax
    CheckDepth -->|No| LoadChildren
    
    LoadChildren --> Subdivide
    Subdivide --> CreateChild
    CreateChild --> RecurseAdd
    
    AddAtMax --> IncrementLOD
    IncrementLOD --> WritePCD
    
    style AddCloud fill:#e1f5e1
    style WritePCD fill:#f5e1e1
```

Sources: [outofcore/include/pcl/outofcore/impl/octree_base.hpp:237-242](), [outofcore/include/pcl/outofcore/impl/octree_base_node.hpp:355-409](), [outofcore/include/pcl/outofcore/impl/octree_base_node.hpp:620-654]()

### OutofcoreOctreeDiskContainer

The disk container manages reading and writing point data to PCD files with buffering for efficiency.

**Key operations:**
- `insertRange()`: Writes points to PCD file [outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp:466-506]()
- `readRange()`: Reads points from PCD file [outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp:239-261]()
- `readRangeSubSample()`: Reads random subset for LOD [outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp:358-451]()
- `flushWritebuff()`: Flushes write buffer to disk [outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp:167-194]()

**Write buffering:**
The container maintains a `writebuff_` vector to accumulate points before writing. When the buffer size exceeds `WRITE_BUFF_MAX_` (2 trillion bytes), it automatically flushes to disk.

Sources: [outofcore/include/pcl/outofcore/octree_disk_container.h:75-155](), [outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp:84-86]()

### Spatial Queries in Out-of-Core Mode

Out-of-core queries traverse the tree structure without loading point data unnecessarily. Queries return file paths to relevant PCD files rather than loading all points into memory.

**Query types:**
- **Bounding box queries**: `queryBBIncludes()` returns points within an axis-aligned box [outofcore/include/pcl/outofcore/impl/octree_base.hpp:318-324]()
- **Frustum queries**: `queryFrustum()` returns nodes intersecting a view frustum [outofcore/include/pcl/outofcore/impl/octree_base.hpp:286-299]()
- **File list queries**: `queryBBIntersects()` returns list of PCD file paths without loading data [outofcore/include/pcl/outofcore/impl/octree_base.hpp:421-433]()

Sources: [outofcore/include/pcl/outofcore/impl/octree_base.hpp:286-433]()

---

## Octree Iterators

PCL provides multiple iterator types for traversing octree structures, each with different traversal orders and use cases.

**Diagram: Iterator Types and Traversal Patterns**

```mermaid
graph TB
    subgraph "Iterator Base"
        IteratorBase["OctreeIteratorBase<br/>octree_iterator.h:70<br/>Abstract base class"]
        State["IteratorState<br/>node_, key_, depth_"]
    end
    
    subgraph "Depth-First Iterators"
        DepthFirst["OctreeDepthFirstIterator<br/>octree_iterator.h:168<br/>Stack-based traversal"]
        LeafDepthFirst["OctreeLeafNodeDepthFirstIterator<br/>octree_iterator.h:323<br/>Leaf nodes only"]
    end
    
    subgraph "Breadth-First Iterators"
        BreadthFirst["OctreeBreadthFirstIterator<br/>octree_iterator.h:428<br/>Queue-based traversal"]
        LeafBreadthFirst["OctreeLeafNodeBreadthFirstIterator<br/>octree_iterator.h:558<br/>Leaf nodes only"]
        FixedDepth["OctreeFixedDepthIterator<br/>octree_iterator.h:693<br/>Single depth level"]
    end
    
    subgraph "Usage Pattern"
        Begin["begin() / leaf_depth_begin()"]
        Increment["operator++()"]
        Dereference["operator*()<br/>getCurrentOctreeNode()"]
        End["end() / leaf_depth_end()"]
    end
    
    IteratorBase --> State
    IteratorBase --> DepthFirst
    IteratorBase --> LeafDepthFirst
    IteratorBase --> BreadthFirst
    IteratorBase --> LeafBreadthFirst
    IteratorBase --> FixedDepth
    
    Begin --> Increment
    Increment --> Dereference
    Dereference --> Increment
    Increment --> End
    
    style IteratorBase fill:#f9f9f9
```

Sources: [octree/include/pcl/octree/octree_iterator.h:70-693](), [octree/include/pcl/octree/impl/octree_iterator.hpp]()

### Iterator Usage Example

All octrees provide iterator access through standard begin/end methods:

```cpp
// Depth-first iteration over all nodes
for (auto it = octree.begin(); it != octree.end(); ++it) {
    const OctreeNode* node = it.getCurrentOctreeNode();
    uindex_t depth = it.getCurrentOctreeDepth();
    OctreeKey key = it.getCurrentOctreeKey();
}

// Leaf-only depth-first iteration
for (auto it = octree.leaf_depth_begin(); it != octree.leaf_depth_end(); ++it) {
    LeafContainer* container = it.getLeafContainer();
}

// Breadth-first iteration
for (auto it = octree.breadth_begin(); it != octree.breadth_end(); ++it) {
    // Process nodes level by level
}
```

Sources: [octree/include/pcl/octree/octree_base.h:114-309]()

---

## Specialized Octree Variants

PCL includes several specialized octree classes for specific use cases beyond basic spatial indexing.

**Table: Specialized Octree Types**

| Class | Purpose | Container Type | Key Features |
|-------|---------|----------------|--------------|
| `OctreePointCloudOccupancy` | Voxel occupancy detection | `OctreeContainerEmpty` | Stores only presence/absence information |
| `OctreePointCloudDensity` | Point density per voxel | Integer counter | Counts points in each voxel |
| `OctreePointCloudChangeDetector` | Temporal change detection | Double-buffered | Compares two point clouds |
| `OctreePointCloudVoxelCentroid` | Voxel centroid computation | Centroid accumulator | Computes mean position per voxel |

Sources: [octree/include/pcl/octree/octree_pointcloud_occupancy.h](), [octree/include/pcl/octree/octree_pointcloud_density.h](), [octree/include/pcl/octree/octree_pointcloud_changedetector.h](), [octree/include/pcl/octree/octree_pointcloud_voxelcentroid.h]()

### Double-Buffered Octrees for Change Detection

The `Octree2BufBase` class maintains two complete octree structures in memory simultaneously, enabling efficient change detection between successive point clouds.

**Double buffer operations:**
- `switchBuffers()`: Swaps active and inactive buffers [octree/include/pcl/octree/octree2buf_base.h:456-458]()
- `deleteCurrentBuffer()`: Clears current tree structure [octree/include/pcl/octree/octree2buf_base.h:447-453]()
- `serializeTree(..., do_XOR_encoding=true)`: Generates differential encoding [octree/include/pcl/octree/octree2buf_base.h:459-495]()

The `OctreePointCloudChangeDetector` uses this to identify added, removed, or unchanged voxels between frames.

Sources: [octree/include/pcl/octree/octree2buf_base.h:208-277](), [octree/include/pcl/octree/octree_pointcloud_changedetector.h]()

---

## Performance Considerations

### Memory Layout and Cache Efficiency

The octree stores points by index rather than copying data, keeping memory overhead low. Each leaf node's container stores indices as `std::vector<index_t>` or single `index_t` values.

**Memory per node:**
- Branch node: 8 child pointers + container (typically empty) ≈ 64-128 bytes
- Leaf node (point indices): 8 bytes header + vector overhead + N × sizeof(index_t)
- Leaf node (single index): 8 bytes header + sizeof(index_t)

Sources: [octree/include/pcl/octree/octree_nodes.h](), [octree/include/pcl/octree/octree_container.h]()

### Dynamic Depth vs. Fixed Depth

The octree supports dynamic depth expansion when `dynamic_depth_enabled_` is true and a leaf exceeds `max_objs_per_leaf_`. This splits overcrowded leaves into deeper levels, maintaining better balance but increasing tree depth.

**Trade-offs:**
- **Fixed depth**: Predictable memory, faster lookups, may have many points per leaf
- **Dynamic depth**: Balanced distribution, deeper tree, more memory overhead

Sources: [octree/include/pcl/octree/impl/octree_pointcloud.hpp:655-672](), [octree/include/pcl/octree/octree_base.h:92-93]()

### Out-of-Core Performance

Out-of-core performance depends heavily on disk I/O patterns. The system optimizes through:
- **Lazy loading**: Nodes loaded only when accessed
- **Write buffering**: Points accumulated in memory before disk writes
- **LOD sampling**: Coarse queries avoid loading full-resolution data
- **Sequential access**: Iterators can minimize random disk seeks

**Configuration parameters:**
- `READ_BLOCK_SIZE_`: Maximum bytes per read operation (2TB default) [outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp:84]()
- `WRITE_BUFF_MAX_`: Write buffer threshold (2TB default) [outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp:86]()
- `sample_percent_`: LOD sampling rate (12.5% default) [outofcore/include/pcl/outofcore/octree_base_node.h:121]()

Sources: [outofcore/include/pcl/outofcore/impl/octree_disk_container.hpp:84-86](), [outofcore/include/pcl/outofcore/octree_base_node.h:121]()

---

## Integration with Processing Algorithms

Spatial data structures serve as critical infrastructure for many PCL algorithms. The octree and kdtree are used internally by filters, features, segmentation, and registration modules.

**Common usage patterns:**
- **Nearest neighbor search** in normal estimation, feature descriptors
- **Radius search** in outlier removal, clustering algorithms  
- **Voxel grid filtering** using octree occupancy
- **Change detection** for dynamic scene analysis
- **Spatial hashing** for correspondence finding in registration

For details on the unified search interface and kdtree integration, see [5.3](#5.3).

---

## Summary

PCL's spatial data structures provide efficient organization and querying of point cloud data through:

1. **In-memory octrees** (`pcl::octree`) for fast spatial partitioning and search
2. **Out-of-core octrees** (`pcl::outofcore`) for datasets exceeding available RAM
3. **Flexible container system** supporting different storage strategies
4. **Rich iterator interface** for tree traversal
5. **Specialized variants** for occupancy, density, and change detection
6. **Integration with search module** for unified nearest neighbor queries

The octree resolution parameter determines the fundamental space partitioning, while the tree depth is automatically computed based on the bounding box and resolution. Points are stored by index for zero-copy efficiency, and the recursive node structure enables fast spatial queries with logarithmic complexity.

Sources: All files in [octree/include/pcl/octree/](), [outofcore/include/pcl/outofcore/]()

---

