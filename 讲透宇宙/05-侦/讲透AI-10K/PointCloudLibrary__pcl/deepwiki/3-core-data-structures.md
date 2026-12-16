<!-- source: DeepWiki mcp.deepwiki.com · repo PointCloudLibrary/pcl · page 3 Core Data Structures · fetched 2026-11-19 -->

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/include/pcl/common/bivariate_polynomial.h](common/include/pcl/common/bivariate_polynomial.h)
- [common/include/pcl/common/impl/generate.hpp](common/include/pcl/common/impl/generate.hpp)
- [common/include/pcl/common/impl/io.hpp](common/include/pcl/common/impl/io.hpp)
- [common/include/pcl/common/io.h](common/include/pcl/common/io.h)
- [common/include/pcl/impl/pcl_base.hpp](common/include/pcl/impl/pcl_base.hpp)
- [common/include/pcl/impl/point_types.hpp](common/include/pcl/impl/point_types.hpp)
- [common/include/pcl/pcl_base.h](common/include/pcl/pcl_base.h)
- [common/include/pcl/pcl_macros.h](common/include/pcl/pcl_macros.h)
- [common/include/pcl/point_cloud.h](common/include/pcl/point_cloud.h)
- [common/include/pcl/point_representation.h](common/include/pcl/point_representation.h)
- [common/include/pcl/point_types.h](common/include/pcl/point_types.h)
- [common/include/pcl/range_image/impl/range_image.hpp](common/include/pcl/range_image/impl/range_image.hpp)
- [common/include/pcl/range_image/range_image.h](common/include/pcl/range_image/range_image.h)
- [common/include/pcl/range_image/range_image_planar.h](common/include/pcl/range_image/range_image_planar.h)
- [common/src/PCLPointCloud2.cpp](common/src/PCLPointCloud2.cpp)
- [common/src/gaussian.cpp](common/src/gaussian.cpp)
- [common/src/io.cpp](common/src/io.cpp)
- [common/src/pcl_base.cpp](common/src/pcl_base.cpp)
- [common/src/point_types.cpp](common/src/point_types.cpp)
- [common/src/poses_from_matches.cpp](common/src/poses_from_matches.cpp)
- [common/src/range_image.cpp](common/src/range_image.cpp)
- [common/src/range_image_planar.cpp](common/src/range_image_planar.cpp)

</details>



This page documents the foundational data types and base classes in PCL that all algorithms build upon. These structures define how point data is stored, accessed, and passed between different components of the library.

This page is divided into four main sections:
- **Point Types** (page 3.1): The various point structures (`PointXYZ`, `PointXYZRGB`, etc.) and their implementation using macros
- **PointCloud Container** (page 3.2): The `PointCloud<PointT>` template class and its memory layout
- **PCLBase Interface** (page 3.3): The base class for algorithms with `setInputCloud()`, `setIndices()`, and `initCompute()` methods
- **Range Images** (page 3.4): `RangeImage` and `RangeImagePlanar` classes for viewpoint-centric representations

For spatial indexing structures (octrees, kd-trees), see page 5.

## Architecture Overview

**Core Data Structure Relationships**

```mermaid
classDiagram
    direction TB
    
    class PointCloud_PointT["PointCloud&lt;PointT&gt;"] {
        +vector~PointT~ points
        +uint32_t width
        +uint32_t height
        +bool is_dense
        +PCLHeader header
        +Vector4f sensor_origin_
        +Quaternionf sensor_orientation_
    }
    
    class PCLPointCloud2 {
        +vector~PCLPointField~ fields
        +uint32_t point_step
        +uint32_t row_step
        +vector~uint8_t~ data
    }
    
    class PCLBase_PointT["PCLBase&lt;PointT&gt;"] {
        #PointCloudConstPtr input_
        #IndicesPtr indices_
        #bool use_indices_
        +setInputCloud()
        +setIndices()
        #initCompute()
    }
    
    class RangeImage {
        +float angular_resolution_x_
        +float angular_resolution_y_
        +Affine3f to_range_image_system_
        +Affine3f to_world_system_
    }
    
    class PointXYZ {
        +float data[4]
        +float x, y, z
        +getVector3fMap()
    }
    
    class PointXYZRGB {
        +float data[4]
        +uint8_t r, g, b, a
        +getRGBVector3i()
    }
    
    class PointWithRange {
        +float x, y, z
        +float range
    }
    
    PointCloud_PointT --> PointXYZ : "stores"
    PointCloud_PointT --> PointXYZRGB : "stores"
    PCLPointCloud2 <--> PointCloud_PointT : "convertPointCloud()"
    PCLBase_PointT --> PointCloud_PointT : "input_"
    RangeImage --|> PointCloud_PointT : "inherits"
    RangeImage --> PointWithRange : "stores"
```

Sources: [common/include/pcl/point_cloud.h:172-415](), [common/include/pcl/pcl_base.h:68-177](), [common/include/pcl/range_image/range_image.h:54-98](), [common/include/pcl/impl/point_types.hpp:310-611]()

## Point Types (Page 3.1)

Point types are POD (Plain Old Data) structures that define the attributes stored per point. All point types are defined in the `pcl` namespace and use SSE-aligned memory for performance.

**Common Point Type Structures**

```mermaid
classDiagram
    direction LR
    
    class PointXYZ {
        +union data[4]
        +float x, y, z
        +getVector3fMap()
        +getVector4fMap()
    }
    
    class _PointXYZ {
        PCL_ADD_POINT4D
    }
    
    class PointXYZRGB {
        +union data[4]
        +float x, y, z
        +union rgba
        +uint8_t r, g, b, a
        +getRGBVector3i()
    }
    
    class PointNormal {
        +float x, y, z
        +float normal_x, normal_y, normal_z
        +float curvature
        +getNormalVector3fMap()
    }
    
    class PointXYZRGBNormal {
        +float x, y, z
        +uint8_t r, g, b, a
        +float normal_x, normal_y, normal_z
        +float curvature
    }
    
    PointXYZ --|> _PointXYZ : "inherits"
```

Sources: [common/include/pcl/impl/point_types.hpp:310-611](), [common/include/pcl/point_types.h:62-167]()

### Point Type Categories

PCL defines point types in several categories:

| Category | Point Types | Defined In |
|----------|-------------|------------|
| **Spatial** | `PointXYZ`, `PointXY`, `PointUV` | [common/include/pcl/impl/point_types.hpp:310-752]() |
| **Color** | `PointXYZRGB`, `PointXYZRGBA`, `RGB` | [common/include/pcl/impl/point_types.hpp:499-611]() |
| **Intensity** | `PointXYZI`, `Intensity`, `Intensity8u`, `Intensity32u` | [common/include/pcl/impl/point_types.hpp:373-462]() |
| **Normals** | `Normal`, `PointNormal`, `PointXYZRGBNormal`, `PointXYZINormal` | [common/include/pcl/impl/point_types.hpp:775-991]() |
| **Labels** | `Label`, `PointXYZL`, `PointXYZRGBL`, `PointXYZLNormal` | [common/include/pcl/impl/point_types.hpp:468-635]() |
| **Features** | `PFHSignature125`, `FPFHSignature33`, `VFHSignature308`, `SHOT352` | [common/include/pcl/impl/point_types.hpp:129-158]() |
| **Range** | `PointWithRange`, `PointWithViewpoint` | [common/include/pcl/point_types.h:169-177]() |

Sources: [common/include/pcl/impl/point_types.hpp:64-112](), [common/include/pcl/point_types.h:59-350]()

### Macro-Based Implementation

Point types use preprocessor macros to define common functionality:

| Macro | Purpose | File Reference |
|-------|---------|----------------|
| `PCL_ADD_POINT4D` | Defines x, y, z in aligned float[4] array with Eigen maps | [common/include/pcl/impl/point_types.hpp:233-235]() |
| `PCL_ADD_NORMAL4D` | Defines normal_x, normal_y, normal_z with Eigen maps | [common/include/pcl/impl/point_types.hpp:254-256]() |
| `PCL_ADD_RGB` | Defines r, g, b, a with union for packed rgba access | [common/include/pcl/impl/point_types.hpp:287-289]() |
| `PCL_ADD_INTENSITY` | Defines float intensity field | [common/include/pcl/impl/point_types.hpp:291-295]() |

The `PCL_ADD_POINT4D` macro expands to provide both direct field access and Eigen map accessors:

```cpp
// Expands to:
union EIGEN_ALIGN16 {
  float data[4];
  struct {
    float x;
    float y;
    float z;
  };
};
// Plus getVector3fMap(), getVector4fMap(), getArray3fMap(), etc.
```

Sources: [common/include/pcl/impl/point_types.hpp:211-256]()

For detailed information on implementing custom point types and the registration system, see page 3.1.

## PointCloud Container (Page 3.2)

The `PointCloud<PointT>` template class is the primary container for point data in PCL. It stores points in a contiguous `std::vector` with Eigen-aligned allocation.

**PointCloud Class Structure**

```mermaid
classDiagram
    direction TB
    
    class PointCloud_PointT["PointCloud&lt;PointT&gt;"] {
        +VectorType points
        +uint32_t width
        +uint32_t height
        +bool is_dense
        +PCLHeader header
        +Vector4f sensor_origin_
        +Quaternionf sensor_orientation_
        +size_t size()
        +bool empty()
        +PointT& operator[](size_t)
        +PointT& at(int column, int row)
        +bool isOrganized()
    }
    
    class VectorType["std::vector&lt;PointT, Eigen::aligned_allocator&gt;"] {
        +iterator begin()
        +iterator end()
        +void resize()
        +void reserve()
    }
    
    class PCLHeader {
        +uint64_t stamp
        +string frame_id
    }
    
    PointCloud_PointT --> VectorType : "points"
    PointCloud_PointT --> PCLHeader : "header"
```

Sources: [common/include/pcl/point_cloud.h:172-415]()

### Memory Layout

The `PointCloud<PointT>` class stores points in the `points` member, a `std::vector` with Eigen's aligned allocator:

```cpp
template <typename PointT>
class PointCloud {
  using VectorType = std::vector<PointT, Eigen::aligned_allocator<PointT>>;
  VectorType points;  // Contiguous memory
  
  std::uint32_t width = 0;   // Number of points per row (organized) or total points (unorganized)
  std::uint32_t height = 0;  // Number of rows (organized) or 1 (unorganized)
  bool is_dense = true;      // True if no NaN/Inf values present
};
```

Sources: [common/include/pcl/point_cloud.h:396-404](), [common/include/pcl/point_cloud.h:411-415]()

### Organized vs Unorganized Clouds

| Cloud Type | `height` | `width` | `isOrganized()` | Indexing |
|------------|----------|---------|-----------------|----------|
| **Unorganized** | 1 | Total points | `false` | Linear: `cloud[i]` |
| **Organized** | Rows | Columns | `true` | 2D: `cloud(col, row)` or `cloud.at(col, row)` |

An organized cloud preserves the 2D structure from the sensor:

```mermaid
graph TD
    subgraph "Unorganized: height=1"
        U["width = N points<br/>points[0] to points[N-1]"]
    end
    
    subgraph "Organized: height=H, width=W"
        O["points[row * width + col]<br/>at(col, row) or operator()(col, row)"]
    end
```

Sources: [common/include/pcl/point_cloud.h:307-314](), [common/include/pcl/point_cloud.h:262-305]()

### Key Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| **Access** | `operator[](size_t n)` | Linear access to point at index n |
| **2D Access** | `at(int col, int row)` | Throws if cloud is unorganized |
| **2D Access** | `operator()(size_t col, size_t row)` | No bounds checking |
| **Concatenate** | `operator+=(const PointCloud&)` | Appends another cloud |
| **Concatenate** | `concatenate(cloud1, cloud2, cloud_out)` | Static method |
| **Resize** | `resize(count)` | Sets height=1 if not exact fit |
| **Resize** | `resize(width, height)` | Preserves organized structure |
| **Add point** | `push_back(const PointT&)` | Sets height=1 |
| **Add point** | `transient_push_back(const PointT&)` | Doesn't update width/height |

Sources: [common/include/pcl/point_cloud.h:214-255](), [common/include/pcl/point_cloud.h:462-529](), [common/include/pcl/point_cloud.h:659-693]()

### Eigen Integration

`PointCloud<PointT>` provides methods to access data as Eigen matrices:

| Method | Returns | Use Case |
|--------|---------|----------|
| `getMatrixXfMap(dim, stride, offset)` | `Eigen::Map<MatrixXf>` | Access specific fields as matrix |
| `getMatrixXfMap()` | `Eigen::Map<MatrixXf>` | Access entire point data |

The stride accounts for memory alignment (e.g., `PointXYZ` has stride=4 due to alignment).

Sources: [common/include/pcl/point_cloud.h:333-390]()

For details on `PointCloud` methods, memory management, and best practices, see page 3.2.

## Range Images (Page 3.4)

`RangeImage` and `RangeImagePlanar` are specialized point cloud representations that organize points based on a specific viewpoint. They inherit from `PointCloud<PointWithRange>`.

**RangeImage Class Hierarchy**

```mermaid
classDiagram
    direction TB
    
    class PointCloud_PointWithRange["PointCloud&lt;PointWithRange&gt;"] {
        +vector~PointWithRange~ points
        +uint32_t width, height
    }
    
    class RangeImage {
        +float angular_resolution_x_
        +float angular_resolution_y_
        +Affine3f to_range_image_system_
        +Affine3f to_world_system_
        +int image_offset_x_, image_offset_y_
        +PointWithRange unobserved_point
        +createFromPointCloud(cloud, angular_res, ...)
        +calculate3DPoint(image_x, image_y, range, point)
        +getImagePoint(x, y, z, image_x, image_y, range)
        +isMaxRange(image_x, image_y)
    }
    
    class RangeImagePlanar {
        +float focal_length_x_, focal_length_y_
        +float center_x_, center_y_
        +setDisparityImage(disparity, focal, baseline)
        +setDepthImage(depth, focal_x, focal_y, ...)
        +calculate3DPoint(image_x, image_y, range, point)
        +getImagePoint(x, y, z, image_x, image_y)
    }
    
    class PointWithRange {
        +float x, y, z
        +float range
        +union data[4]
    }
    
    PointCloud_PointWithRange <|-- RangeImage : "inherits"
    RangeImage <|-- RangeImagePlanar : "inherits"
    PointCloud_PointWithRange --> PointWithRange : "stores"
```

Sources: [common/include/pcl/range_image/range_image.h:54-98](), [common/include/pcl/range_image/range_image_planar.h:44-145]()

### RangeImage: Spherical Projection

`RangeImage` represents a spherical projection from a sensor viewpoint with angular resolution. It's suitable for 3D LIDAR scanners like Velodyne.

**Key Members:**

| Member | Type | Purpose |
|--------|------|---------|
| `angular_resolution_x_` | `float` | Angular resolution in x direction (radians per pixel) |
| `angular_resolution_y_` | `float` | Angular resolution in y direction |
| `to_range_image_system_` | `Affine3f` | Transform from world to sensor frame |
| `to_world_system_` | `Affine3f` | Transform from sensor to world frame |
| `image_offset_x_`, `image_offset_y_` | `int` | Offset in full spherical image |

Sources: [common/include/pcl/range_image/range_image.h:554-566](), [common/src/range_image.cpp:106-129]()

**Creation from Point Cloud:**

```cpp
// Create range image from spherical projection
void createFromPointCloud(
  const PointCloudType& point_cloud,
  float angular_resolution_x,
  float angular_resolution_y,
  float max_angle_width,
  float max_angle_height,
  const Eigen::Affine3f& sensor_pose,
  CoordinateFrame coordinate_frame = CAMERA_FRAME,
  float noise_level = 0.0f,
  float min_range = 0.0f,
  int border_size = 0
);
```

Sources: [common/include/pcl/range_image/impl/range_image.hpp:108-134]()

### RangeImagePlanar: Pinhole Projection

`RangeImagePlanar` represents a standard pinhole camera projection with focal length and principal point. It's used for depth cameras like Kinect.

**Key Members:**

| Member | Type | Purpose |
|--------|------|---------|
| `focal_length_x_`, `focal_length_y_` | `float` | Focal lengths in pixels |
| `center_x_`, `center_y_` | `float` | Principal point (image center) |

**Creation from Depth Image:**

```cpp
void setDepthImage(
  const float* depth_image,
  int width, int height,
  float focal_length_x, float focal_length_y,
  float center_x, float center_y,
  const Affine3f& sensor_pose = Affine3f::Identity()
);
```

Sources: [common/include/pcl/range_image/range_image_planar.h:84-113](), [common/src/range_image_planar.cpp:73-132]()

### Coordinate Frames

Range images support two coordinate frames:

| Frame | X-axis | Y-axis | Z-axis | Use Case |
|-------|--------|--------|--------|----------|
| `CAMERA_FRAME` | Right | Down | Forward | Standard camera convention |
| `LASER_FRAME` | Forward | Left | Up | LIDAR/laser scanner convention |

The transformation is set via `getCoordinateFrameTransformation()`:

Sources: [common/src/range_image.cpp:86-103]()

### Lookup Tables for Trigonometry

`RangeImage` uses pre-computed lookup tables for fast trigonometric operations:

| Function | Lookup Table | Size |
|----------|--------------|------|
| `asinLookUp()` | `asin_lookup_table` | 20001 entries |
| `atan2LookUp()` | `atan_lookup_table` | 20001 entries |
| `cosLookUp()` | `cos_lookup_table` | 20001 entries |

These tables are created once via `createLookupTables()` and provide ~10x speedup over standard library functions.

Sources: [common/src/range_image.cpp:47-81](), [common/include/pcl/range_image/impl/range_image.hpp:53-94]()

For detailed information on range image operations, interpolation, and integration methods, see page 3.4.

## PCLBase Interface (Page 3.3)

`PCLBase<PointT>` is the template base class for most PCL algorithms. It provides standardized input management, point indices, and initialization lifecycle methods.

**PCLBase Class Hierarchy**

```mermaid
classDiagram
    direction TB
    
    class PCLBase_PointT["PCLBase&lt;PointT&gt;"] {
        #PointCloudConstPtr input_
        #IndicesPtr indices_
        #bool use_indices_
        #bool fake_indices_
        +setInputCloud(cloud)
        +getInputCloud()
        +setIndices(indices)
        +getIndices()
        #initCompute()
        #deinitCompute()
    }
    
    class Filter_PointT["Filter&lt;PointT&gt;"] {
        +filter(output)
    }
    
    class Feature_PointT["Feature&lt;PointT&gt;"] {
        +compute(output)
    }
    
    class SACSegmentation_PointT["SACSegmentation&lt;PointT&gt;"] {
        +segment(inliers, coefficients)
    }
    
    PCLBase_PointT <|-- Filter_PointT : "inherits"
    PCLBase_PointT <|-- Feature_PointT : "inherits"
    PCLBase_PointT <|-- SACSegmentation_PointT : "inherits"
```

Sources: [common/include/pcl/pcl_base.h:68-177]()

### Input Management

`PCLBase` manages the input cloud and optional point indices:

```cpp
template <typename PointT>
class PCLBase {
protected:
  PointCloudConstPtr input_;      // Input point cloud
  IndicesPtr indices_;             // Subset of points to process
  bool use_indices_;               // Whether indices_ is used
  bool fake_indices_;              // True if indices_ is auto-generated
  
public:
  virtual void setInputCloud(const PointCloudConstPtr &cloud);
  virtual void setIndices(const IndicesPtr &indices);
  virtual void setIndices(const PointIndicesConstPtr &indices);
  virtual void setIndices(size_t row_start, size_t col_start, 
                          size_t nb_rows, size_t nb_cols);
};
```

Sources: [common/include/pcl/pcl_base.h:146-125]()

### Initialization Lifecycle

The `initCompute()` and `deinitCompute()` methods provide a standard lifecycle:

| Method | Purpose | Behavior |
|--------|---------|----------|
| `initCompute()` | Prepare for computation | Creates fake indices if none provided; validates input cloud |
| `deinitCompute()` | Cleanup after computation | Release temporary resources |

The typical usage pattern in derived classes:

```cpp
// In a derived algorithm class
void MyAlgorithm::compute(PointCloudOut &output) {
  if (!initCompute()) {
    // Input validation failed
    return;
  }
  
  // Process points using input_ and indices_
  for (const auto &idx : *indices_) {
    const PointT &pt = (*input_)[idx];
    // ... algorithm logic ...
  }
  
  deinitCompute();
}
```

Sources: [common/include/pcl/impl/pcl_base.hpp:102-139](), [common/src/pcl_base.cpp:95-134]()

### Point Index Access

`PCLBase` provides convenient access to points:

```cpp
// Access point by index in the indices_ array
const PointT& operator[](std::size_t pos) const {
  return (*input_)[(*indices_)[pos]];
}
```

This allows algorithms to iterate over selected points without directly accessing `input_` and `indices_`.

Sources: [common/include/pcl/pcl_base.h:140-143]()

### PCLBase for PCLPointCloud2

A specialized version exists for the untyped `PCLPointCloud2` format:

```cpp
template <>
class PCLBase<pcl::PCLPointCloud2> {
  PCLPointCloud2ConstPtr input_;
  IndicesPtr indices_;
  std::vector<uindex_t> field_sizes_;
  index_t x_idx_, y_idx_, z_idx_;
  // ...
};
```

This version handles dynamic field lookup and stores field information for efficient access.

Sources: [common/include/pcl/pcl_base.h:180-249](), [common/src/pcl_base.cpp:46-134]()

For details on deriving from `PCLBase`, implementing custom algorithms, and best practices, see page 3.3.

## PCLPointCloud2 and Conversions

`PCLPointCloud2` is an untyped, dynamically-structured point cloud format used for I/O and interchange between systems.

**PCLPointCloud2 Structure**

```mermaid
classDiagram
    direction TB
    
    class PCLPointCloud2 {
        +PCLHeader header
        +vector~PCLPointField~ fields
        +uint32_t height, width
        +uint32_t point_step
        +uint32_t row_step
        +vector~uint8_t~ data
        +bool is_bigendian
        +bool is_dense
        +concatenate(cloud1, cloud2, output)
    }
    
    class PCLPointField {
        +string name
        +uint32_t offset
        +uint8_t datatype
        +uint32_t count
    }
    
    class Conversions["pcl::conversions"] {
        +fromPCLPointCloud2(cloud2, cloud)
        +toPCLPointCloud2(cloud, cloud2)
        +copyPointCloud(in, indices, out)
        +concatenateFields(cloud1, cloud2, out)
    }
    
    PCLPointCloud2 --> PCLPointField : "fields"
    PCLPointCloud2 <--> Conversions : "converts"
```

Sources: [common/src/PCLPointCloud2.cpp:48-146](), [common/include/pcl/common/io.h:60-262]()

### Field Description

Each `PCLPointField` describes a data field in the point structure:

| Field | Type | Meaning |
|-------|------|---------|
| `name` | `string` | Field name (e.g., "x", "rgb", "normal_x") |
| `offset` | `uint32_t` | Byte offset from start of point |
| `datatype` | `uint8_t` | Data type enum (`FLOAT32`, `UINT8`, etc.) |
| `count` | `uint32_t` | Number of elements (1 for scalar, >1 for array) |

The `point_step` is the total size of one point in bytes. The `data` array contains `width * height * point_step` bytes.

Sources: [common/include/pcl/common/io.h:132-229]()

### Conversion Between Formats

| Function | Converts | File Reference |
|----------|----------|----------------|
| `fromPCLPointCloud2(cloud2, cloud)` | `PCLPointCloud2` → `PointCloud<PointT>` | [common/include/pcl/conversions.h:143-199]() |
| `toPCLPointCloud2(cloud, cloud2)` | `PointCloud<PointT>` → `PCLPointCloud2` | [common/include/pcl/conversions.h:201-240]() |
| `copyPointCloud(in, indices, out)` | Extract subset by indices | [common/include/pcl/common/impl/io.hpp:225-365]() |
| `concatenateFields(cloud1, cloud2, out)` | Merge fields from two clouds | [common/src/io.cpp:68-210]() |

The conversion functions use point traits and field metadata to map between typed and untyped representations.

Sources: [common/include/pcl/conversions.h:134-247](), [common/include/pcl/common/io.h:302-462]()

## Eigen Integration and Memory Alignment

PCL uses Eigen for linear algebra operations and requires proper memory alignment for SSE/AVX instructions.

**Eigen Map Types**

```mermaid
classDiagram
    direction LR
    
    class PointXYZ {
        +float data[4]
        +getVector3fMap()
        +getVector4fMap()
        +getArray3fMap()
    }
    
    class Vector3fMap["Eigen::Map&lt;Vector3f&gt;"] {
        Maps to data[0:2]
    }
    
    class Vector4fMap["Eigen::Map&lt;Vector4f, Aligned&gt;"] {
        Maps to data[0:3]
    }
    
    class Array3fMap["Eigen::Map&lt;Array3f&gt;"] {
        Element-wise ops on data[0:2]
    }
    
    PointXYZ --> Vector3fMap : "getVector3fMap()"
    PointXYZ --> Vector4fMap : "getVector4fMap()"
    PointXYZ --> Array3fMap : "getArray3fMap()"
```

Sources: [common/include/pcl/impl/point_types.hpp:193-231]()

### Eigen Mapping Types

PCL defines mapping types for efficient access to point fields:

| Type | Definition | Alignment | Use |
|------|------------|-----------|-----|
| `Vector3fMap` | `Eigen::Map<Eigen::Vector3f>` | No | Map x, y, z |
| `Vector4fMap` | `Eigen::Map<Eigen::Vector4f, Eigen::Aligned>` | 16-byte | Map x, y, z, w |
| `Array3fMap` | `Eigen::Map<Eigen::Array3f>` | No | Element-wise operations |
| `Array4fMap` | `Eigen::Map<Eigen::Array4f, Eigen::Aligned>` | 16-byte | Element-wise operations |
| `Vector3cMap` | `Eigen::Map<Vector3c>` | No | Map r, g, b |

Sources: [common/include/pcl/impl/point_types.hpp:193-209]()

### Memory Alignment Macros

Point types use alignment macros for SSE compatibility:

| Macro | Purpose | Expands To |
|-------|---------|------------|
| `EIGEN_ALIGN16` | Align struct to 16 bytes | `__attribute__((aligned(16)))` or `__declspec(align(16))` |
| `PCL_MAKE_ALIGNED_OPERATOR_NEW` | Override new/delete for alignment | Custom allocators for dynamic allocation |

These ensure that point data is aligned for SIMD operations.

Sources: [common/include/pcl/pcl_macros.h:351-357](), [common/include/pcl/memory.h:47-83]()

### PointCloud Eigen Integration

`PointCloud<PointT>` can be accessed as an Eigen matrix:

```cpp
// Get xyz data as Eigen matrix
Eigen::Map<Eigen::MatrixXf> mat = cloud.getMatrixXfMap(
  3,      // dim: x, y, z
  4,      // stride: sizeof(PointXYZ)/sizeof(float)
  0       // offset: start at x field
);
```

The matrix shape depends on Eigen's storage order (column-major by default).

Sources: [common/include/pcl/point_cloud.h:333-390]()

## Data Flow

The following diagram illustrates how data typically flows through PCL's core data structures in a common processing pipeline:

```mermaid
flowchart TD
    subgraph "Input Sources"
        pcd["PCD Files"]
        sensor["Sensor Data"]
        other["Other Formats"]
    end
    
    subgraph "Core Data Structures"
        pc2["PCLPointCloud2"]
        pcT["PointCloud&lt;PointT&gt;"]
    end
    
    subgraph "Processing"
        algo["PCLBase Algorithms"]
        idx["Point Indices"]
    end
    
    subgraph "Output"
        viz["Visualization"]
        save["File Export"]
    end
    
    pcd --> pc2
    sensor --> pc2
    other --> pc2
    
    pc2 <--> pcT: "convertPointCloud()"
    
    pcT --> algo
    idx --> algo
    
    algo --> pcT: "results"
    pcT --> viz
    pcT --> save
```

Sources: [common/include/pcl/conversions.h:134-247](). [common/include/pcl/common/io.h:60-164]().

## IO Operations

PCL provides several functions for data conversion and IO operations on the core data structures:

- **Field Access**: Functions to access specific fields in point clouds
- **Cloud Conversion**: Functions to convert between different point cloud representations
- **Concatenation**: Functions to combine point clouds with different field structures
- **Field Information**: Functions to get information about field types and sizes

Sources: [common/include/pcl/common/io.h:60-252](). [common/src/io.cpp:44-177]().

## Conclusion

The core data structures in PCL provide a flexible and efficient foundation for point cloud processing. Understanding these structures is essential for effectively using PCL and for developing custom algorithms that integrate with the library.

The main components to remember are:

1. **Point Types**: Structures that define different point attributes (`PointXYZ`, `PointXYZRGB`, etc.)
2. **PointCloud&lt;PointT&gt;**: The primary container for storing collections of points
3. **PCLPointCloud2**: A more general representation for interchange and storage
4. **PCLBase**: Base class for most algorithms with common functionality
5. **PointRepresentation**: Tools for converting point structures to feature vectors
6. **Eigen Integration**: Mathematical operations on point data

For more detailed information on point types specifically, see [Point Types](#3.1), and for the PointCloud container, see [PointCloud](#3.2).

---

