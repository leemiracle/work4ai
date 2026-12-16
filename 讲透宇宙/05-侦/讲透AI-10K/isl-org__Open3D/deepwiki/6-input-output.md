<!-- source: DeepWiki mcp.deepwiki.com · repo isl-org/Open3D · page 6 Input/Output · fetched 2026-11-19 -->

# Input/Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/io/PointCloudIO.cpp](cpp/open3d/io/PointCloudIO.cpp)
- [cpp/open3d/io/PointCloudIO.h](cpp/open3d/io/PointCloudIO.h)
- [cpp/open3d/io/file_format/FilePTS.cpp](cpp/open3d/io/file_format/FilePTS.cpp)
- [cpp/open3d/io/file_format/FileXYZ.cpp](cpp/open3d/io/file_format/FileXYZ.cpp)
- [cpp/open3d/t/geometry/TensorMap.cpp](cpp/open3d/t/geometry/TensorMap.cpp)
- [cpp/open3d/t/geometry/TensorMap.h](cpp/open3d/t/geometry/TensorMap.h)
- [cpp/open3d/t/io/CMakeLists.txt](cpp/open3d/t/io/CMakeLists.txt)
- [cpp/open3d/t/io/PointCloudIO.cpp](cpp/open3d/t/io/PointCloudIO.cpp)
- [cpp/open3d/t/io/PointCloudIO.h](cpp/open3d/t/io/PointCloudIO.h)
- [cpp/open3d/t/io/file_format/FilePLY.cpp](cpp/open3d/t/io/file_format/FilePLY.cpp)
- [cpp/open3d/t/io/file_format/FilePTS.cpp](cpp/open3d/t/io/file_format/FilePTS.cpp)
- [cpp/open3d/t/io/file_format/FileSPLAT.cpp](cpp/open3d/t/io/file_format/FileSPLAT.cpp)
- [cpp/open3d/t/io/file_format/FileTXT.cpp](cpp/open3d/t/io/file_format/FileTXT.cpp)
- [cpp/pybind/t/geometry/tensormap.cpp](cpp/pybind/t/geometry/tensormap.cpp)
- [cpp/pybind/t/io/io.cpp](cpp/pybind/t/io/io.cpp)
- [cpp/pybind/t/io/io.h](cpp/pybind/t/io/io.h)
- [cpp/pybind/t/t.cpp](cpp/pybind/t/t.cpp)
- [cpp/tests/io/PointCloudIO.cpp](cpp/tests/io/PointCloudIO.cpp)
- [cpp/tests/io/file_format/FileXYZ.cpp](cpp/tests/io/file_format/FileXYZ.cpp)
- [cpp/tests/t/io/PointCloudIO.cpp](cpp/tests/t/io/PointCloudIO.cpp)
- [python/test/core/test_sycl_utils.py](python/test/core/test_sycl_utils.py)
- [python/test/io/test_io.py](python/test/io/test_io.py)
- [python/test/t/geometry/test_tensormap.py](python/test/t/geometry/test_tensormap.py)

</details>



## Purpose and Scope

The Input/Output (I/O) system in Open3D provides functionality for reading and writing 3D data formats. This page documents the tensor-based I/O capabilities in the `t::io` namespace, which works with Open3D's tensor-based geometry data structures (`t::geometry::PointCloud`, `t::geometry::TriangleMesh`). The I/O system supports various file formats for point clouds, triangle meshes, and images.

This documentation focuses on the tensor-based I/O functionality implemented in [cpp/open3d/t/io/]() directory. Open3D also maintains a legacy I/O system in the `io` namespace for non-tensor-based geometries (see [cpp/open3d/io/]()).

Sources: [cpp/open3d/t/io/PointCloudIO.h:19-95](), [cpp/open3d/t/io/PointCloudIO.cpp:1-207]()

## Architecture Overview

The I/O system uses a modular architecture that separates high-level API functions from format-specific implementations. This design enables easy extension for new file formats while maintaining a consistent interface.

### I/O System Organization

**Diagram: I/O System Components and Data Flow**

```mermaid
graph TD
    UserCode["User Code"] --> ReadPointCloud["t::io::ReadPointCloud()"]
    UserCode --> WritePointCloud["t::io::WritePointCloud()"]
    
    ReadPointCloud --> FormatDetection["Format Detection\nutility::filesystem::GetFileExtensionInLowerCase()"]
    WritePointCloud --> FormatDetection
    
    FormatDetection --> DispatchMap["Dispatch Maps"]
    
    DispatchMap --> ReadMap["file_extension_to_pointcloud_read_function"]
    DispatchMap --> WriteMap["file_extension_to_pointcloud_write_function"]
    
    ReadMap --> ReadHandlers["Format Read Handlers"]
    WriteMap --> WriteHandlers["Format Write Handlers"]
    
    ReadHandlers --> ReadPLY["ReadPointCloudFromPLY()"]
    ReadHandlers --> ReadPCD["ReadPointCloudFromPCD()"]
    ReadHandlers --> ReadTXT["ReadPointCloudFromTXT()"]
    ReadHandlers --> ReadPTS["ReadPointCloudFromPTS()"]
    ReadHandlers --> ReadSPLAT["ReadPointCloudFromSPLAT()"]
    ReadHandlers --> ReadNPZ["ReadPointCloudFromNPZ()"]
    
    WriteHandlers --> WritePLY["WritePointCloudToPLY()"]
    WriteHandlers --> WritePCD["WritePointCloudToPCD()"]
    WriteHandlers --> WriteTXT["WritePointCloudToTXT()"]
    WriteHandlers --> WritePTS["WritePointCloudToPTS()"]
    WriteHandlers --> WriteSPLAT["WritePointCloudToSPLAT()"]
    WriteHandlers --> WriteNPZ["WritePointCloudToNPZ()"]
    
    ReadPLY --> PointCloud["t::geometry::PointCloud"]
    ReadPCD --> PointCloud
    ReadTXT --> PointCloud
    ReadPTS --> PointCloud
    ReadSPLAT --> PointCloud
    ReadNPZ --> PointCloud
    
    PointCloud --> TensorMap["point_attr_\n(TensorMap)"]
    
    PointCloud --> WritePLY
    PointCloud --> WritePCD
    PointCloud --> WriteTXT
    PointCloud --> WritePTS
    PointCloud --> WriteSPLAT
    PointCloud --> WriteNPZ
```

The high-level API functions `ReadPointCloud()` and `WritePointCloud()` in [cpp/open3d/t/io/PointCloudIO.cpp]() detect the file format based on the file extension and delegate to the appropriate format-specific handler. Each handler is implemented in the [cpp/open3d/t/io/file_format/]() directory.

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:24-58](), [cpp/open3d/t/io/PointCloudIO.cpp:70-108](), [cpp/open3d/t/io/PointCloudIO.cpp:133-153](), [cpp/open3d/t/io/CMakeLists.txt:1-39]()

## Format Registration System

Open3D uses static dispatch maps to route file operations to format-specific handlers. These maps are defined in [cpp/open3d/t/io/PointCloudIO.cpp:24-58]() as `file_extension_to_pointcloud_read_function` and `file_extension_to_pointcloud_write_function`.

**Diagram: Format Registration and Dispatch**

```mermaid
graph TD
    FileExtension["File Extension\ne.g., '.ply', '.pcd'"] --> Lookup["Map Lookup"]
    
    Lookup --> ReadMap["file_extension_to_pointcloud_read_function\n(unordered_map)"]
    Lookup --> WriteMap["file_extension_to_pointcloud_write_function\n(unordered_map)"]
    
    ReadMap --> PLYKey["'ply' -> ReadPointCloudFromPLY"]
    ReadMap --> PCDKey["'pcd' -> ReadPointCloudFromPCD"]
    ReadMap --> XYZKey["'xyz' -> ReadPointCloudFromTXT"]
    ReadMap --> XYZNKey["'xyzn' -> ReadPointCloudFromTXT"]
    ReadMap --> XYZRGBKey["'xyzrgb' -> ReadPointCloudFromTXT"]
    ReadMap --> XYZIKey["'xyzi' -> ReadPointCloudFromTXT"]
    ReadMap --> XYZDKey["'xyzd' -> ReadPointCloudFromTXT"]
    ReadMap --> PTSKey["'pts' -> ReadPointCloudFromPTS"]
    ReadMap --> SPLATKey["'splat' -> ReadPointCloudFromSPLAT"]
    ReadMap --> NPZKey["'npz' -> ReadPointCloudFromNPZ"]
    
    PLYKey --> PLYHandler["FilePLY.cpp"]
    PCDKey --> PCDHandler["FilePCD.cpp"]
    XYZKey --> TXTHandler["FileTXT.cpp"]
    PTSKey --> PTSHandler["FilePTS.cpp"]
    SPLATKey --> SPLATHandler["FileSPLAT.cpp"]
    NPZKey --> NPZHandler["NumpyIO.cpp"]
```

Each format handler is implemented as a separate source file in [cpp/open3d/t/io/file_format/]() and linked via function pointers stored in the dispatch maps.

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:24-58](), [cpp/open3d/t/io/CMakeLists.txt:11-20]()

## Supported File Formats

Open3D's I/O system supports various file formats for point cloud data:

| Format | Extensions | Description | Supported Features |
|--------|------------|-------------|-------------------|
| PLY    | .ply       | Polygon File Format | ASCII/Binary, Points, Normals, Colors, Custom Attributes, 3D Gaussian Splats |
| PCD    | .pcd       | Point Cloud Data | ASCII/Binary/Compressed, Points, Normals, Colors, Custom Attributes |
| TXT    | .xyz, .xyzn, .xyzrgb, .xyzi, .xyzd | Text-based formats | Format-specific attributes defined by extension |
| PTS    | .pts       | Points format | ASCII, Points, Colors, Intensities |
| SPLAT  | .splat     | Gaussian Splats | Binary, 3D Gaussian Splats attributes |
| NPZ    | .npz       | NumPy Compressed | Any tensor attributes |

Sources: [cpp/open3d/t/io/file_format/FilePLY.cpp](). [cpp/open3d/t/io/file_format/FilePTS.cpp](). [cpp/open3d/t/io/file_format/FileTXT.cpp](). [cpp/open3d/t/io/file_format/FileSPLAT.cpp]()

### Format-Specific Features

#### PLY Format
The PLY format handler in [cpp/open3d/t/io/file_format/FilePLY.cpp]() uses the rply library to support both ASCII and binary PLY files. It includes specialized support for 3D Gaussian Splat attributes.

**Diagram: PLY File Structure**

```mermaid
graph TD
    PLYFile["PLY File"] --> Header["Header Section"]
    PLYFile --> Data["Data Section"]
    
    Header --> Format["format ascii/binary_little_endian 1.0"]
    Header --> Elements["element vertex N"]
    Header --> Properties["property declarations"]
    
    Properties --> StandardProps["Standard Properties"]
    Properties --> CustomProps["Custom Properties"]
    
    StandardProps --> XYZ["property float x\nproperty float y\nproperty float z"]
    StandardProps --> NormalsProps["property float nx\nproperty float ny\nproperty float nz"]
    StandardProps --> ColorsProps["property uchar red\nproperty uchar green\nproperty uchar blue"]
    
    CustomProps --> GaussianProps["3DGS Properties"]
    GaussianProps --> ScaleProps["property float scale_0\nproperty float scale_1\nproperty float scale_2"]
    GaussianProps --> RotProps["property float rot_0..rot_3"]
    GaussianProps --> OpacityProps["property float opacity"]
    GaussianProps --> SHProps["property float f_dc_0..f_dc_2\nproperty float f_rest_0..f_rest_N"]
    
    Data --> VertexData["Vertex Data\n(N vertices)"]
```

Property mapping is handled by `GetNameStrideOffsetForAttribute()` [cpp/open3d/t/io/file_format/FilePLY.cpp:133-172]() which maps PLY property names to point cloud attribute names and tensor indices.

Sources: [cpp/open3d/t/io/file_format/FilePLY.cpp:176-319](), [cpp/open3d/t/io/file_format/FilePLY.cpp:354-514]()

#### PTS Format
The PTS format handler in [cpp/open3d/t/io/file_format/FilePTS.cpp]() is an ASCII format that starts with a point count followed by point data. Each line contains space-separated values.

**Diagram: PTS File Format Variants**

```mermaid
graph TD
    PTSFile["PTS File"] --> FirstLine["First Line: Point Count N"]
    FirstLine --> DataLines["Subsequent Lines: Point Data"]
    
    DataLines --> Format3["3 fields: X Y Z"]
    DataLines --> Format4["4 fields: X Y Z I"]
    DataLines --> Format6["6 fields: X Y Z R G B"]
    DataLines --> Format7["7 fields: X Y Z I R G B"]
    
    Format3 --> Positions["TensorMap['positions']"]
    Format4 --> Positions
    Format4 --> Intensities["TensorMap['intensities']"]
    Format6 --> Positions
    Format6 --> Colors["TensorMap['colors']"]
    Format7 --> Positions
    Format7 --> Intensities
    Format7 --> Colors
```

The number of fields is detected from the first data line [cpp/open3d/t/io/file_format/FilePTS.cpp:67-114](), and attributes are created accordingly.

Sources: [cpp/open3d/t/io/file_format/FilePTS.cpp:22-175](), [cpp/open3d/t/io/file_format/FilePTS.cpp:190-332]()

#### SPLAT Format
The SPLAT format is a binary format for 3D Gaussian Splats, with each Gaussian encoded in exactly 32 bytes. The format is defined by constant `SPLAT_GAUSSIAN_BYTE_SIZE` [cpp/open3d/t/io/file_format/FileSPLAT.cpp:31]().

**Diagram: SPLAT Binary Layout (32 bytes per Gaussian)**

```mermaid
graph LR
    Byte0["Bytes 0-11\nPosition\n(3 x float)"] --> Byte12["Bytes 12-23\nScale\n(3 x float)"]
    Byte12 --> Byte24["Bytes 24-27\nRGBA Color\n(4 x uint8)"]
    Byte24 --> Byte28["Bytes 28-31\nRotation Quat\n(4 x uint8)"]
```

The format uses quantization for colors and rotations to reduce file size. Reading converts from quantized values back to floating point [cpp/open3d/t/io/file_format/FileSPLAT.cpp:84-204](), while writing quantizes from floating point [cpp/open3d/t/io/file_format/FileSPLAT.cpp:206-315]().

Sources: [cpp/open3d/t/io/file_format/FileSPLAT.cpp:28-315]()

#### TXT Formats
The TXT format handler in [cpp/open3d/t/io/file_format/FileTXT.cpp]() supports multiple text-based formats distinguished by file extension:

| Extension | Fields | Attributes Created |
|-----------|--------|-------------------|
| `.xyz`    | X Y Z  | positions |
| `.xyzn`   | X Y Z Nx Ny Nz | positions, normals |
| `.xyzrgb` | X Y Z R G B | positions, colors |
| `.xyzi`   | X Y Z I | positions, intensities |
| `.xyzd`   | X Y Z D | positions, dopplers |

The format is determined from the file extension [cpp/open3d/t/io/file_format/FileTXT.cpp:47-61](), and data is read into a buffer tensor before being sliced into individual attributes [cpp/open3d/t/io/file_format/FileTXT.cpp:100-120]().

Sources: [cpp/open3d/t/io/file_format/FileTXT.cpp:26-128](), [cpp/open3d/t/io/file_format/FileTXT.cpp:130-278]()

## TensorMap Integration

Point cloud data in Open3D is stored in a `TensorMap` (see [cpp/open3d/t/geometry/TensorMap.h:31-214]()), which is an `std::unordered_map<std::string, core::Tensor>` with a primary key. Each attribute of a point cloud (positions, normals, colors, etc.) is stored as a named tensor in this map.

**Diagram: Point Cloud Data Structure**

```mermaid
graph TD
    PointCloud["t::geometry::PointCloud"] --> GetPointAttr["GetPointAttr()"]
    GetPointAttr --> TensorMap["point_attr_\n(TensorMap)"]
    
    TensorMap --> PrimaryKey["primary_key_ = 'positions'"]
    TensorMap --> Attributes["Attribute Tensors"]
    
    Attributes --> Positions["'positions': Tensor(N, 3, Float32)"]
    Attributes --> Normals["'normals': Tensor(N, 3, Float32)"]
    Attributes --> Colors["'colors': Tensor(N, 3, UInt8/Float32)"]
    Attributes --> Intensities["'intensities': Tensor(N, 1, Float32)"]
    Attributes --> Custom["Custom Attributes\nTensor(N, ...)"]
    
    PointCloud --> Methods["Convenience Methods"]
    Methods --> GetPointPositions["GetPointPositions()"]
    Methods --> GetPointNormals["GetPointNormals()"]
    Methods --> GetPointColors["GetPointColors()"]
    Methods --> SetPointAttr["SetPointAttr(key, tensor)"]
```

**Diagram: I/O Operations and TensorMap**

```mermaid
graph LR
    File["File\n(.ply, .pcd, etc.)"] -->|"Read"| Parser["Format Parser\ne.g., ReadPointCloudFromPLY()"]
    Parser -->|"Create Tensors"| Tensors["core::Tensor objects"]
    Tensors -->|"Insert"| TensorMap["TensorMap\npoint_attr_"]
    TensorMap -->|"Wrap"| PointCloud["t::geometry::PointCloud"]
    
    PointCloud2["t::geometry::PointCloud"] -->|"Get Attributes"| TensorMap2["TensorMap\npoint_attr_"]
    TensorMap2 -->|"Access Tensors"| Writer["Format Writer\ne.g., WritePointCloudToPLY()"]
    Writer -->|"Serialize"| File2["File\n(.ply, .pcd, etc.)"]
```

The TensorMap design provides:
- **Unified storage**: All attributes stored in a single container
- **Arbitrary attributes**: Support for custom attributes beyond positions/normals/colors
- **Type safety**: Each tensor has a specific dtype (Float32, UInt8, etc.)
- **Size synchronization**: `IsSizeSynchronized()` checks all tensors have the same length
- **Python-friendly**: Exposes dict-like interface via [cpp/pybind/t/geometry/tensormap.cpp]()

Sources: [cpp/open3d/t/geometry/TensorMap.h:20-214](), [cpp/open3d/t/geometry/TensorMap.cpp:22-180](), [cpp/pybind/t/geometry/tensormap.cpp:119-214]()

## Read/Write Process

### Reading Point Clouds

The `ReadPointCloud()` function in [cpp/open3d/t/io/PointCloudIO.cpp:70-108]() orchestrates the reading process.

**Diagram: Point Cloud Read Flow**

```mermaid
graph TD
    Start["t::io::ReadPointCloud(filename, pointcloud, params)"] --> CheckFormat["params.format == 'auto' ?"]
    CheckFormat -->|"Yes"| ExtractExt["format = GetFileExtensionInLowerCase(filename)"]
    CheckFormat -->|"No"| UseFormat["format = params.format"]
    ExtractExt --> Lookup
    UseFormat --> Lookup
    
    Lookup["map_itr = file_extension_to_pointcloud_read_function.find(format)"] --> Found{"Handler\nfound?"}
    Found -->|"No"| Error["LogWarning\nReturn false"]
    Found -->|"Yes"| CallHandler["success = map_itr->second(filename, pointcloud, params)"]
    
    CallHandler --> HandlerExec["Format-Specific Handler Executes"]
    HandlerExec --> OpenFile["Open file\ne.g., ply_open() for PLY"]
    OpenFile --> ParseHeader["Parse header/metadata\ne.g., ply_read_header()"]
    ParseHeader --> AllocTensors["Allocate Tensors\ne.g., Tensor::Empty({N, 3}, dtype)"]
    AllocTensors --> ReadData["Read data into tensors\ne.g., ply_read() with callbacks"]
    ReadData --> SetAttrs["pointcloud.SetPointAttr(name, tensor)"]
    SetAttrs --> Progress["Update progress\nparams.update_progress()"]
    Progress --> ReturnSuccess["Return true"]
    
    ReturnSuccess --> LogDebug["LogDebug attributes"]
    Error --> End["End"]
    LogDebug --> End
```

Key steps:
1. **Format detection**: Use `utility::filesystem::GetFileExtensionInLowerCase()` if format is "auto"
2. **Handler lookup**: Find handler in `file_extension_to_pointcloud_read_function` map
3. **Handler execution**: Format-specific handler opens file, parses header, allocates tensors, reads data
4. **Attribute population**: Tensors are inserted into point cloud's `TensorMap` via `SetPointAttr()`

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:70-108]()

### Writing Point Clouds

The `WritePointCloud()` function in [cpp/open3d/t/io/PointCloudIO.cpp:133-153]() handles the writing process.

**Diagram: Point Cloud Write Flow**

```mermaid
graph TD
    Start["t::io::WritePointCloud(filename, pointcloud, params)"] --> ExtractExt["format = GetFileExtensionInLowerCase(filename)"]
    ExtractExt --> Lookup["map_itr = file_extension_to_pointcloud_write_function.find(format)"]
    
    Lookup --> Found{"Handler\nfound?"}
    Found -->|"No"| FallbackLegacy["Try legacy io::WritePointCloud()\nwith pointcloud.ToLegacy()"]
    Found -->|"Yes"| EnsureCPU["pointcloud_cpu = pointcloud.To(Device('CPU:0'))"]
    
    EnsureCPU --> CallHandler["success = map_itr->second(filename, pointcloud_cpu, params)"]
    CallHandler --> HandlerExec["Format-Specific Handler Executes"]
    
    HandlerExec --> Validate["Validate data\ne.g., check attributes exist"]
    Validate --> PrepareData["Prepare data for format\ne.g., contiguous tensors, dtype conversion"]
    PrepareData --> OpenFile["Open file for writing"]
    OpenFile --> WriteHeader["Write header/metadata\ne.g., ply_write_header()"]
    WriteHeader --> WriteData["Write data\ne.g., loop over points, ply_write()"]
    WriteData --> Progress["Update progress\nparams.update_progress()"]
    Progress --> CloseFile["Close file"]
    CloseFile --> ReturnSuccess["Return true"]
    
    FallbackLegacy --> End["End"]
    ReturnSuccess --> End
```

Key steps:
1. **Format detection**: Extract format from file extension
2. **Handler lookup**: Find handler in `file_extension_to_pointcloud_write_function` map
3. **CPU transfer**: Ensure point cloud is on CPU with `pointcloud.To(Device("CPU:0"))`
4. **Handler execution**: Format-specific handler validates, prepares, and writes data
5. **Fallback**: If tensor handler not found, try legacy I/O with `ToLegacy()` conversion

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:133-153]()

## Read/Write Options

Both read and write operations support options to control the process:

### Read Options
- **format**: File format to use (auto-detected by default)
- **remove_nan_points**: Whether to remove points with NaN values (not implemented in tensor version)
- **remove_infinite_points**: Whether to remove points with infinite values (not implemented in tensor version)
- **print_progress**: Whether to display progress information

### Write Options
- **write_ascii**: Whether to write in ASCII format (if supported by the format)
- **compressed**: Whether to use compression (if supported by the format)
- **print_progress**: Whether to display progress information

| Format | ASCII Support | Compression Support | Notes |
|--------|--------------|---------------------|-------|
| PLY    | Yes          | No                  | Both ASCII and binary formats supported |
| PCD    | Yes          | Yes                 | Supports ASCII, binary, and binary compressed |
| TXT/XYZ| Yes (only)   | No                  | Always ASCII format |
| PTS    | Yes (only)   | No                  | Always ASCII format |
| SPLAT  | No           | No                  | Binary format only |
| NPZ    | No           | No                  | Binary format only |

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:110-131](). [cpp/open3d/t/io/PointCloudIO.cpp:155-171]()

## Implementation Examples

### PLY Handler Implementation

The PLY handler uses the rply library to parse PLY files. It creates a mapping between PLY properties and point cloud attributes:

```mermaid
graph TD
    PLYProperty["PLY Properties\n(x, y, z, nx, ny, nz, etc.)"] --> Mapping["Property Mapping\nGetNameStrideOffsetForAttribute()"]
    Mapping --> PCAttribute["Point Cloud Attributes\n(positions, normals, colors, etc.)"]
    
    ReadCB["Read Callbacks\nReadAttributeCallback<T>"] --> AttributeState["Attribute State\n(name, offset, stride, etc.)"]
    AttributeState --> TensorPtr["Tensor Data Pointer\nGetDataPtr<T>()"]
    
    PLYRead["ReadPointCloudFromPLY()"] --> OpenPLY["ply_open()"]
    OpenPLY --> ReadHeader["ply_read_header()"]
    ReadHeader --> FindVertex["Find vertex element"]
    FindVertex --> SetupCallbacks["Setup read callbacks\nfor each property"]
    SetupCallbacks --> ReadData["ply_read()"]
    ReadData --> PopulateTensors["Populate tensors via callbacks"]
```

Sources: [cpp/open3d/t/io/file_format/FilePLY.cpp:132-319]()

### SPLAT Handler Implementation

The SPLAT handler reads and writes binary Gaussian Splat data:

```mermaid
graph TD
    ReadSPLAT["ReadPointCloudFromSPLAT()"] --> OpenFile["Open Binary File"]
    OpenFile --> CheckSize["Check file size\n(multiple of 32 bytes)"]
    CheckSize --> AllocateTensors["Allocate Tensors\n(positions, scale, rot, etc.)"]
    AllocateTensors --> ReadLoop["Read Data Loop\n(32 bytes per splat)"]
    ReadLoop --> ParsePosition["Parse Position\n(12 bytes)"]
    ParsePosition --> ParseScale["Parse Scale\n(12 bytes)"]
    ParseScale --> ParseColor["Parse RGBA Color\n(4 bytes)"]
    ParseColor --> ParseRotation["Parse Rotation\n(4 bytes)"]
    
    WriteSPLAT["WritePointCloudToSPLAT()"] --> ValidateData["Validate Gaussian Splat Data"]
    ValidateData --> PrepareData["Prepare Data\n(convert to float32, make contiguous)"]
    PrepareData --> SortSplats["Sort Splats by Importance\nSortedSplatIndices()"]
    SortSplats --> WriteLoop["Write Data Loop"]
    WriteLoop --> WritePosition["Write Position\n(12 bytes)"]
    WritePosition --> WriteScale["Write Scale\n(12 bytes)"]
    WriteScale --> ComputeColor["Compute RGBA Color\nfrom f_dc and opacity"]
    ComputeColor --> WriteColor["Write Color\n(4 bytes)"]
    WriteColor --> NormalizeRotation["Normalize Rotation Quaternion"]
    NormalizeRotation --> QuantizeRotation["Quantize Rotation\nto 8-bit values"]
    QuantizeRotation --> WriteRotation["Write Rotation\n(4 bytes)"]
```

Sources: [cpp/open3d/t/io/file_format/FileSPLAT.cpp:84-204](). [cpp/open3d/t/io/file_format/FileSPLAT.cpp:206-315]()

## Usage Examples

### Reading Point Clouds

```python
import open3d as o3d

# Read a point cloud from a PLY file
pointcloud = o3d.t.io.ReadPointCloud("example.ply")

# Access point attributes
positions = pointcloud.GetPointPositions()
if pointcloud.HasPointColors():
    colors = pointcloud.GetPointColors()
if pointcloud.HasPointNormals():
    normals = pointcloud.GetPointNormals()

# Access custom attributes
if pointcloud.HasPointAttr("intensities"):
    intensities = pointcloud.GetPointAttr("intensities")
```

### Writing Point Clouds

```python
import open3d as o3d
import numpy as np

# Create a point cloud
pointcloud = o3d.t.geometry.PointCloud()
pointcloud.SetPointPositions(o3d.core.Tensor(np.random.rand(100, 3).astype(np.float32)))
pointcloud.SetPointColors(o3d.core.Tensor(np.random.rand(100, 3).astype(np.float32)))

# Write to different formats
o3d.t.io.WritePointCloud("output.ply", pointcloud, write_ascii=True)
o3d.t.io.WritePointCloud("output.pcd", pointcloud, compressed=True)
o3d.t.io.WritePointCloud("output.xyz", pointcloud)
```

### Working with 3D Gaussian Splats

```python
import open3d as o3d

# Read a 3D Gaussian Splat
splat = o3d.t.io.ReadPointCloud("example.splat")

# Check if it's a Gaussian splat
if splat.IsGaussianSplat():
    # Access splat-specific attributes
    positions = splat.GetPointPositions()
    scale = splat.GetPointAttr("scale")
    rotation = splat.GetPointAttr("rot")
    opacity = splat.GetPointAttr("opacity")
    
    # Convert between formats while preserving splat attributes
    o3d.t.io.WritePointCloud("converted.ply", splat)
```

Sources: [cpp/tests/t/io/PointCloudIO.cpp:83-136](), [cpp/tests/t/io/PointCloudIO.cpp:376-397](), [cpp/tests/t/io/PointCloudIO.cpp:582-612]()

---

