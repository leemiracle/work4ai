<!-- source: DeepWiki mcp.deepwiki.com · repo PointCloudLibrary/pcl · page 4 I/O System · fetched 2026-11-19 -->

# I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/CMakeLists.txt](features/CMakeLists.txt)
- [filters/CMakeLists.txt](filters/CMakeLists.txt)
- [io/CMakeLists.txt](io/CMakeLists.txt)
- [io/include/pcl/io/auto_io.h](io/include/pcl/io/auto_io.h)
- [io/include/pcl/io/file_io.h](io/include/pcl/io/file_io.h)
- [io/include/pcl/io/ifs_io.h](io/include/pcl/io/ifs_io.h)
- [io/include/pcl/io/impl/auto_io.hpp](io/include/pcl/io/impl/auto_io.hpp)
- [io/include/pcl/io/impl/pcd_io.hpp](io/include/pcl/io/impl/pcd_io.hpp)
- [io/include/pcl/io/obj_io.h](io/include/pcl/io/obj_io.h)
- [io/include/pcl/io/pcd_io.h](io/include/pcl/io/pcd_io.h)
- [io/include/pcl/io/vtk_io.h](io/include/pcl/io/vtk_io.h)
- [io/src/auto_io.cpp](io/src/auto_io.cpp)
- [io/src/ifs_io.cpp](io/src/ifs_io.cpp)
- [io/src/lzf.cpp](io/src/lzf.cpp)
- [io/src/obj_io.cpp](io/src/obj_io.cpp)
- [io/src/pcd_io.cpp](io/src/pcd_io.cpp)
- [io/src/vtk_io.cpp](io/src/vtk_io.cpp)
- [kdtree/CMakeLists.txt](kdtree/CMakeLists.txt)
- [keypoints/CMakeLists.txt](keypoints/CMakeLists.txt)
- [octree/CMakeLists.txt](octree/CMakeLists.txt)
- [people/CMakeLists.txt](people/CMakeLists.txt)
- [registration/CMakeLists.txt](registration/CMakeLists.txt)
- [sample_consensus/CMakeLists.txt](sample_consensus/CMakeLists.txt)
- [segmentation/CMakeLists.txt](segmentation/CMakeLists.txt)
- [surface/CMakeLists.txt](surface/CMakeLists.txt)
- [test/io/test_io.cpp](test/io/test_io.cpp)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/convert_pcd_ascii_binary.cpp](tools/convert_pcd_ascii_binary.cpp)
- [tools/converter.cpp](tools/converter.cpp)
- [tools/hdl_grabber_example.cpp](tools/hdl_grabber_example.cpp)
- [tools/openni_grabber_depth_example.cpp](tools/openni_grabber_depth_example.cpp)
- [tools/openni_grabber_example.cpp](tools/openni_grabber_example.cpp)
- [tools/openni_pcd_recorder.cpp](tools/openni_pcd_recorder.cpp)
- [visualization/CMakeLists.txt](visualization/CMakeLists.txt)

</details>



The I/O System in PCL provides facilities for reading and writing point cloud data from files and acquiring data from hardware sensors. This module handles multiple file formats (PCD, PLY, OBJ, VTK, IFS) with support for ASCII, binary, and compressed representations, as well as real-time data acquisition from various depth sensors and LiDAR devices.

For information about point cloud data structures that the I/O system operates on, see [Core Data Structures](#3). For visualization of loaded point clouds, see [Visualization](#6).

## Overview and Architecture

The I/O module (`pcl_io`) depends on `pcl_common` and `pcl_octree`, with optional dependencies on hardware SDKs (OpenNI, RealSense, Ensenso), VTK for mesh I/O, libpcap for network capture, and PNG for image compression. The module is organized into two main subsystems: file I/O and hardware grabbers.

**I/O System Architecture**

```mermaid
graph TB
    subgraph "File I/O Layer"
        FileReader["FileReader<br/>(Abstract Base)"]
        FileWriter["FileWriter<br/>(Abstract Base)"]
        
        PCDReader["PCDReader"]
        PCDWriter["PCDWriter"]
        OBJReader["OBJReader"]
        PLYReader["PLYReader"]
        VTKReader["VTKPolyDataReader"]
        IFSReader["IFSReader"]
        
        PCDWriter2["PCDWriter"]
        OBJWriter["OBJWriter"]
        PLYWriter["PLYWriter"]
        VTKWriter["VTKPolyDataWriter"]
        IFSWriter["IFSWriter"]
        
        AutoIO["load/save functions<br/>auto format detection"]
    end
    
    subgraph "Compression"
        LZF["lzfCompress<br/>lzfDecompress"]
        OctreeCompression["OctreePointCloudCompression"]
    end
    
    subgraph "Hardware Grabbers"
        Grabber["Grabber<br/>(Abstract Base)"]
        
        OpenNIGrabber["OpenNIGrabber"]
        OpenNI2Grabber["OpenNI2Grabber"]
        RealSenseGrabber["RealSenseGrabber"]
        RealSense2Grabber["RealSense2Grabber"]
        HDLGrabber["HDLGrabber"]
        VLPGrabber["VLPGrabber"]
        EnsensoGrabber["EnsensoGrabber"]
        PCDGrabber["PCDGrabber"]
        ImageGrabber["ImageGrabber"]
    end
    
    subgraph "Data Formats"
        PCLPointCloud2["PCLPointCloud2<br/>(Generic Blob)"]
        PointCloudT["PointCloud&lt;PointT&gt;<br/>(Typed)"]
        PolygonMesh["PolygonMesh"]
        TextureMesh["TextureMesh"]
    end
    
    FileReader --> PCDReader
    FileReader --> OBJReader
    FileReader --> PLYReader
    FileReader --> VTKReader
    FileReader --> IFSReader
    
    FileWriter --> PCDWriter2
    FileWriter --> OBJWriter
    FileWriter --> PLYWriter
    FileWriter --> VTKWriter
    FileWriter --> IFSWriter
    
    PCDReader --> PCLPointCloud2
    PCDReader --> PointCloudT
    OBJReader --> PolygonMesh
    OBJReader --> TextureMesh
    
    PCDWriter --> LZF
    PCDWriter --> OctreeCompression
    
    Grabber --> OpenNIGrabber
    Grabber --> OpenNI2Grabber
    Grabber --> RealSenseGrabber
    Grabber --> RealSense2Grabber
    Grabber --> HDLGrabber
    Grabber --> VLPGrabber
    Grabber --> EnsensoGrabber
    Grabber --> PCDGrabber
    Grabber --> ImageGrabber
    
    OpenNIGrabber --> PointCloudT
    HDLGrabber --> PointCloudT
    
    AutoIO --> PCDReader
    AutoIO --> OBJReader
    AutoIO --> PLYReader
```

Sources: [io/CMakeLists.txt:1-443](), [io/include/pcl/io/file_io.h:1-275](), [io/include/pcl/io/pcd_io.h:40-320](), [io/include/pcl/io/obj_io.h:1-239]()

## File I/O Architecture

### FileReader and FileWriter Interface Hierarchy

The file I/O subsystem is built on abstract base classes `FileReader` and `FileWriter` that define a common interface for all format handlers. This enables polymorphic file I/O and automatic format detection.

**FileReader Interface**

The `FileReader` abstract base class defines three key methods:

| Method | Purpose |
|--------|---------|
| `readHeader()` | Load metadata (fields, dimensions, point count) without loading actual point data |
| `read()` with PCLPointCloud2 | Load data into generic blob format |
| `read()` template method | Load data into typed `PointCloud<PointT>` |

The `readHeader()` method is particularly useful for inspecting file contents without loading the full dataset into memory. It returns field information, point dimensions, and sensor origin/orientation metadata.

```mermaid
graph LR
    subgraph "FileReader Abstract Interface"
        FRBase["FileReader<br/>virtual base class"]
        FRHeader["readHeader()<br/>origin, orientation, version, data_type"]
        FRRead1["read(PCLPointCloud2&)"]
        FRRead2["read&lt;PointT&gt;(PointCloud&lt;PointT&gt;&)"]
    end
    
    subgraph "Concrete Readers"
        PCDReader["PCDReader<br/>readHeader()<br/>readBodyASCII()<br/>readBodyBinary()"]
        OBJReader["OBJReader<br/>readHeader()<br/>companion MTLReader"]
        PLYReader["PLYReader"]
        VTKReader["VTKPolyDataReader"]
        IFSReader["IFSReader"]
    end
    
    subgraph "Data Targets"
        PCLPointCloud2["PCLPointCloud2<br/>fields[], data[]<br/>width, height"]
        PointCloudT["PointCloud&lt;PointT&gt;<br/>points[]<br/>sensor_origin_<br/>sensor_orientation_"]
    end
    
    FRBase --> FRHeader
    FRBase --> FRRead1
    FRBase --> FRRead2
    
    FRBase -.->|implements| PCDReader
    FRBase -.->|implements| OBJReader
    FRBase -.->|implements| PLYReader
    FRBase -.->|implements| VTKReader
    FRBase -.->|implements| IFSReader
    
    FRRead1 --> PCLPointCloud2
    FRRead2 --> PointCloudT
    FRRead2 -.->|converts via| PCLPointCloud2
```

Sources: [io/include/pcl/io/file_io.h:51-155]()

**FileWriter Interface**

The `FileWriter` abstract base class provides methods to save point clouds in various formats:

```mermaid
graph TB
    subgraph "FileWriter Abstract Interface"
        FWBase["FileWriter<br/>virtual base class"]
        FWWrite1["write(PCLPointCloud2&)"]
        FWWrite2["write&lt;PointT&gt;(PointCloud&lt;PointT&gt;&)"]
    end
    
    subgraph "Concrete Writers"
        PCDWriter["PCDWriter<br/>writeASCII()<br/>writeBinary()<br/>writeBinaryCompressed()"]
        OBJWriter["OBJWriter<br/>supports TextureMesh<br/>writes MTL companion"]
        PLYWriter["PLYWriter"]
        VTKWriter["VTKPolyDataWriter"]
        IFSWriter["IFSWriter"]
    end
    
    subgraph "Data Sources"
        PC2["PCLPointCloud2"]
        PCT["PointCloud&lt;PointT&gt;"]
        PM["PolygonMesh"]
        TM["TextureMesh"]
    end
    
    FWBase --> FWWrite1
    FWBase --> FWWrite2
    
    FWBase -.->|implements| PCDWriter
    FWBase -.->|implements| OBJWriter
    FWBase -.->|implements| PLYWriter
    FWBase -.->|implements| VTKWriter
    FWBase -.->|implements| IFSWriter
    
    PC2 --> FWWrite1
    PCT --> FWWrite2
    PM --> OBJWriter
    TM --> OBJWriter
```

Sources: [io/include/pcl/io/file_io.h:162-275]()

### Auto I/O Format Detection

The `auto_io.h` header provides convenience functions that automatically detect file format based on extension and delegate to the appropriate reader/writer:

| Function | Purpose |
|----------|---------|
| `load(filename, cloud)` | Auto-detect format and load point cloud |
| `save(filename, cloud)` | Auto-detect format and save point cloud |

Format detection logic checks file extensions: `.pcd` → `PCDReader`, `.ply` → `PLYReader`, `.obj` → `OBJReader`, etc.

Sources: [io/include/pcl/io/auto_io.h:1-129](), [io/src/auto_io.cpp:1-189](), [io/include/pcl/io/impl/auto_io.hpp:1-120]()

## PCD Format Specification

The PCD (Point Cloud Data) format is PCL's native file format, designed for efficient storage and retrieval of point cloud data with arbitrary fields. It supports three storage modes: ASCII, binary, and binary compressed.

### PCD File Structure

**PCD Header Format**

```mermaid
graph TB
    subgraph "PCD File Structure"
        Header["Header Section"]
        Data["Data Section"]
    end
    
    subgraph "Header Fields (order matters)"
        Version["VERSION 0.7"]
        Fields["FIELDS x y z rgb normal_x ..."]
        Size["SIZE 4 4 4 4 4 ..."]
        Type["TYPE F F F U F ..."]
        Count["COUNT 1 1 1 1 1 ..."]
        Width["WIDTH n"]
        Height["HEIGHT m"]
        Viewpoint["VIEWPOINT tx ty tz qw qx qy qz"]
        Points["POINTS n*m"]
        DataType["DATA ascii | binary | binary_compressed"]
    end
    
    Header --> Version
    Version --> Fields
    Fields --> Size
    Size --> Type
    Type --> Count
    Count --> Width
    Width --> Height
    Height --> Viewpoint
    Viewpoint --> Points
    Points --> DataType
    DataType --> Data
```

| Header Field | Description | Example |
|--------------|-------------|---------|
| `VERSION` | PCD format version (0.6 or 0.7) | `VERSION 0.7` |
| `FIELDS` | Space-separated field names | `FIELDS x y z rgb` |
| `SIZE` | Byte size of each field | `SIZE 4 4 4 4` |
| `TYPE` | Data type: I (signed int), U (unsigned), F (float) | `TYPE F F F U` |
| `COUNT` | Number of elements per field | `COUNT 1 1 1 1` |
| `WIDTH` | Number of points per row (organized clouds) or total points | `WIDTH 640` |
| `HEIGHT` | Number of rows (organized clouds) or 1 | `HEIGHT 480` |
| `VIEWPOINT` | Sensor origin (tx ty tz) and orientation quaternion (qw qx qy qz) | `VIEWPOINT 0 0 0 1 0 0 0` |
| `POINTS` | Total number of points (WIDTH × HEIGHT) | `POINTS 307200` |
| `DATA` | Storage mode: `ascii`, `binary`, or `binary_compressed` | `DATA binary` |

The `_` field name is used for padding in binary formats and is ignored during ASCII reading.

Sources: [io/src/pcd_io.cpp:114-390]()

### PCDReader Implementation

The `PCDReader` class implements reading for all three PCD storage modes.

**Reading Process Flow**

```mermaid
graph TB
    Start["PCDReader::read()"]
    
    ReadHeader["readHeader()<br/>parse VERSION, FIELDS, SIZE, TYPE, COUNT<br/>parse WIDTH, HEIGHT, VIEWPOINT, POINTS<br/>detect DATA type"]
    
    CheckType{"data_type?"}
    
    ASCII["readBodyASCII()<br/>std::getline() + tokenize<br/>parse each point<br/>copyStringValue&lt;T&gt;()"]
    
    Binary["readBodyBinary()<br/>mmap() or MapViewOfFile()<br/>memcpy() data block"]
    
    Compressed["readBodyBinary(compressed=true)<br/>lzfDecompress()<br/>unpack xxyyzz to xyz layout"]
    
    CheckDense["Check is_dense<br/>isValueFinite() for each field"]
    
    End["Return PCLPointCloud2"]
    
    Start --> ReadHeader
    ReadHeader --> CheckType
    CheckType -->|"0 (ascii)"| ASCII
    CheckType -->|"1 (binary)"| Binary
    CheckType -->|"2 (compressed)"| Compressed
    ASCII --> CheckDense
    Binary --> CheckDense
    Compressed --> CheckDense
    CheckDense --> End
```

**ASCII Mode Reading**: Uses `std::getline()` to read each point line-by-line, tokenizes using `pcl::split()`, and converts each token to the appropriate type using `copyStringValue<T>()` [io/src/pcd_io.cpp:456-557]().

**Binary Mode Reading**: Uses memory-mapped file I/O (`mmap()` on Unix, `MapViewOfFile()` on Windows) for efficient reading. Data is directly copied from the mapped memory region [io/src/pcd_io.cpp:561-673](), [io/src/pcd_io.cpp:677-814]().

**Binary Compressed Mode Reading**: Data is compressed using LZF algorithm with fields stored in structure-of-arrays layout (all x values, then all y values, etc.). The reader decompresses using `lzfDecompress()` and unpacks to array-of-structures layout [io/src/pcd_io.cpp:568-632]().

Sources: [io/src/pcd_io.cpp:114-814](), [io/include/pcl/io/pcd_io.h:54-274]()

### PCDWriter Implementation

The `PCDWriter` class provides three writing modes: ASCII, binary, and binary compressed.

**Writing Process Overview**

```mermaid
graph TB
    subgraph "PCDWriter Write Methods"
        WriteASCII["writeASCII()<br/>generateHeader()<br/>fprintf() each point"]
        WriteBinary["writeBinary()<br/>generateHeader()<br/>mmap() + memcpy()"]
        WriteBinaryCompressed["writeBinaryCompressed()<br/>generateHeader()<br/>pack xyz to xxyyzz<br/>lzfCompress()"]
    end
    
    subgraph "Helper Functions"
        GenHeader["generateHeader&lt;PointT&gt;()<br/>build VERSION, FIELDS, SIZE, TYPE, COUNT<br/>build WIDTH, HEIGHT, VIEWPOINT, POINTS<br/>append DATA mode"]
        FileLock["setLockingPermissions()<br/>boost::interprocess::file_lock<br/>set_gid_on_exe"]
    end
    
    subgraph "Memory Mapping"
        MMap["mmap() (Unix)<br/>CreateFileMapping() (Windows)"]
        Unlock["resetLockingPermissions()"]
    end
    
    WriteASCII --> GenHeader
    WriteBinary --> GenHeader
    WriteBinaryCompressed --> GenHeader
    
    WriteBinary --> FileLock
    WriteBinary --> MMap
    WriteBinary --> Unlock
    
    WriteBinaryCompressed --> FileLock
    WriteBinaryCompressed --> MMap
    WriteBinaryCompressed --> Unlock
```

**generateHeader()**: Creates the PCD header string from a `PointCloud<PointT>`. It queries the point type fields using `pcl::getFields<PointT>()`, extracts field metadata (size, type, count), and formats them into the header structure [io/include/pcl/io/impl/pcd_io.hpp:56-107]().

**writeBinary()**: Uses memory-mapped I/O to write binary data efficiently. The process:
1. Generate header and determine data index
2. Create memory mapping of required size
3. Copy header string to mapped region
4. Copy point data field-by-field from `PointCloud<PointT>`
5. Optional `msync()` for synchronization
6. Unmap and close file

[io/include/pcl/io/impl/pcd_io.hpp:110-237]()

**writeBinaryCompressed()**: Compresses data using LZF algorithm:
1. Generate header with `DATA binary_compressed`
2. Pack data from array-of-structures to structure-of-arrays layout
3. Compress each field block using `lzfCompress()`
4. Write compressed size, uncompressed size, then compressed data

[io/include/pcl/io/impl/pcd_io.hpp:240-357]()

**File Locking**: On non-Windows platforms, PCDWriter uses mandatory file locking via `boost::interprocess::file_lock` and sets the `set_gid_on_exe` permission bit. This prevents concurrent writes to the same file [io/src/pcd_io.cpp:57-111]().

Sources: [io/include/pcl/io/impl/pcd_io.hpp:1-469](), [io/src/pcd_io.cpp:57-111]()

### LZF Compression

PCL uses the LZF (Lempel-Ziv-Free) compression algorithm for binary compressed PCD files. LZF provides fast compression with moderate compression ratios, suitable for real-time applications.

**LZF Algorithm Functions**

| Function | Purpose | Location |
|----------|---------|----------|
| `lzfCompress()` | Compress data block | [io/src/lzf.cpp:97-207]() |
| `lzfDecompress()` | Decompress data block | [io/src/lzf.cpp:213-285]() |

The implementation uses a hash table (size `1 << HLOG` where `HLOG = 13`) to find repeated sequences. Compressed data contains literal bytes and back-reference commands (offset + length).

Sources: [io/src/lzf.cpp:1-285](), [io/include/pcl/io/lzf.h:1-103]()

## Other File Formats

### OBJ Format and MTL Materials

The `OBJReader` class reads Wavefront OBJ files, which can contain both point clouds and polygon meshes with texture coordinates and materials.

**OBJ File Elements**

```mermaid
graph TB
    subgraph "OBJ File Structure"
        Vertices["v x y z<br/>(geometric vertices)"]
        TexCoords["vt u v<br/>(texture coordinates)"]
        Normals["vn nx ny nz<br/>(vertex normals)"]
        Faces["f v1/vt1/vn1 v2/vt2/vn2 ...<br/>(face definitions)"]
        MTLLib["mtllib material.mtl<br/>(material library reference)"]
        UseMTL["usemtl material_name<br/>(apply material to faces)"]
    end
    
    subgraph "MTL File Structure"
        NewMTL["newmtl material_name"]
        Ka["Ka r g b (ambient color)"]
        Kd["Kd r g b (diffuse color)"]
        Ks["Ks r g b (specular color)"]
        Ns["Ns value (shininess)"]
        D["d value (transparency)"]
        MapKd["map_Kd texture.png (texture file)"]
    end
    
    MTLLib -.->|references| NewMTL
    UseMTL -.->|applies| NewMTL
```

**OBJReader Process**

1. **Header Reading** [io/src/obj_io.cpp:344-507](): Parse file to count vertices and detect presence of normals and texture coordinates. Discover material library files (`mtllib` directive).

2. **MTL Loading** [io/src/obj_io.cpp:146-342](): If MTL files are found, `MTLReader` parses them to extract material properties:
   - Ambient/diffuse/specular colors (`Ka`, `Kd`, `Ks`)
   - Transparency (`d` or `Tr`)
   - Shininess (`Ns`)
   - Illumination model (`illum`)
   - Texture files (`map_Kd`)

3. **Data Reading** [io/src/obj_io.cpp:509-753](): Parse vertices (`v`), normals (`vn`), texture coordinates (`vt`), and faces (`f`). Face definitions reference vertices by index and can include texture and normal indices.

**TextureMesh Output**: For OBJ files with materials, `OBJReader` creates a `TextureMesh` structure containing:
- `PolygonMesh` with vertices and faces
- `std::vector<TexMaterial>` with material properties
- Material-to-submesh associations

Sources: [io/src/obj_io.cpp:1-896](), [io/include/pcl/io/obj_io.h:1-239]()

### PLY Format

The PLY (Polygon File Format) reader/writer handles Stanford PLY files. PCL includes a custom PLY parser implementation.

**PLY Parser Components**

The PLY parsing is handled by classes in the `pcl::io::ply` namespace:

- `ply_parser`: Main parser class that processes PLY headers and data
- Format support: ASCII, binary little-endian, binary big-endian
- Element/property system for flexible data structures

Sources: [io/CMakeLists.txt:198-214](), [io/include/pcl/io/ply_io.h](), PLY parser headers at [io/include/pcl/io/ply/]()

### VTK Format

The `VTKPolyDataReader` and `VTKPolyDataWriter` classes interface with VTK library for reading/writing VTK PolyData files. These support both point clouds and polygon meshes.

VTK I/O is only available when PCL is compiled with VTK support (`VTK_FOUND=TRUE`). The implementation uses VTK's native readers/writers to handle the VTK XML and legacy formats.

Sources: [io/include/pcl/io/vtk_io.h:1-101](), [io/src/vtk_io.cpp:1-339]()

### IFS Format

The IFS (Inventor File Format) reader/writer supports a simple ASCII format. The `IFSReader` and `IFSWriter` classes provide basic I/O for this legacy format.

Sources: [io/include/pcl/io/ifs_io.h:1-208](), [io/src/ifs_io.cpp:1-291]()

## Hardware Grabbers

Hardware grabbers provide real-time point cloud acquisition from depth sensors and LiDAR devices. All grabbers inherit from the abstract `Grabber` interface and use a callback mechanism for delivering data.

### Grabber Interface

The `Grabber` base class defines the interface for all hardware acquisition:

**Grabber Interface Methods**

```mermaid
graph TB
    subgraph "Grabber Abstract Interface"
        GrabberBase["Grabber<br/>pure virtual base"]
        
        Start["start()<br/>begin acquisition"]
        Stop["stop()<br/>halt acquisition"]
        IsRunning["isRunning()<br/>check state"]
        GetName["getName()<br/>return device name"]
        GetFPS["getFramesPerSecond()<br/>return capture rate"]
        
        RegisterCallback["registerCallback()<br/>boost::signals2<br/>template&lt;typename T&gt;"]
    end
    
    subgraph "Callback Mechanism"
        Signal["boost::signals2::signal"]
        Callback["User Callback Function<br/>void callback(const PointCloud&lt;T&gt;::Ptr&)"]
    end
    
    GrabberBase --> Start
    GrabberBase --> Stop
    GrabberBase --> IsRunning
    GrabberBase --> GetName
    GrabberBase --> GetFPS
    GrabberBase --> RegisterCallback
    
    RegisterCallback --> Signal
    Signal --> Callback
```

**Callback Registration**: Users register callbacks using `registerCallback()` which takes a function signature template parameter. When new data arrives, the grabber calls all registered callbacks with the new point cloud:

```cpp
// Example usage pattern
OpenNI2Grabber grabber;
boost::function<void (const PointCloud<PointXYZRGBA>::Ptr&)> f = 
    [](const PointCloud<PointXYZRGBA>::Ptr& cloud) { /* process */ };
grabber.registerCallback(f);
grabber.start();
```

Sources: Based on grabber patterns observed in [io/CMakeLists.txt:27-179]() and tools usage in [tools/openni_grabber_example.cpp:1-189]()

### OpenNI and OpenNI2 Grabbers

The OpenNI grabbers provide access to structured-light depth sensors like Microsoft Kinect, Asus Xtion, and PrimeSense devices.

**OpenNI2 Architecture**

```mermaid
graph TB
    subgraph "OpenNI2Grabber Components"
        Grabber["OpenNI2Grabber"]
        DeviceManager["OpenNI2DeviceManager<br/>device enumeration"]
        Device["OpenNI2Device<br/>device handle"]
        FrameListener["OpenNI2FrameListener<br/>depth/color callbacks"]
        Convert["openni2_convert.cpp<br/>format conversion"]
    end
    
    subgraph "OpenNI2 SDK"
        ONI2SDK["OpenNI2 Library"]
        VideoStream["VideoStream<br/>depth/color streams"]
    end
    
    subgraph "Image Abstractions"
        ImageRGB["Image (rgb24)"]
        ImageDepth["Image (depth)"]
        ImageIR["Image (IR)"]
    end
    
    subgraph "Output Clouds"
        XYZRGBA["PointCloud&lt;PointXYZRGBA&gt;"]
        XYZ["PointCloud&lt;PointXYZ&gt;"]
    end
    
    Grabber --> DeviceManager
    DeviceManager --> Device
    Device --> FrameListener
    Device --> ONI2SDK
    ONI2SDK --> VideoStream
    
    FrameListener --> ImageRGB
    FrameListener --> ImageDepth
    
    Convert --> ImageRGB
    Convert --> ImageDepth
    Convert --> XYZRGBA
    Convert --> XYZ
```

**Image Abstraction Layer**: OpenNI2 uses an image abstraction with classes `Image`, `ImageRGB24`, `ImageYUV422`, `ImageIR`, and `ImageDepth` that wrap OpenNI2 frame data [io/CMakeLists.txt:28-42]().

**Conversion Functions**: The `openni2_convert.cpp` module converts OpenNI2 depth and color frames to PCL point clouds, handling:
- Depth to XYZ conversion using camera intrinsics
- RGB color mapping to 3D points
- Registration between depth and color streams

Sources: [io/CMakeLists.txt:27-76](), OpenNI2 includes at [io/include/pcl/io/openni2/]()

### RealSense Grabbers

PCL supports two generations of Intel RealSense cameras:

| Grabber Class | SDK | Supported Cameras |
|---------------|-----|-------------------|
| `RealSenseGrabber` | RealSense SDK (RSSDK) | SR300, R200 (legacy) |
| `RealSense2Grabber` | librealsense2 (RSSDK2) | D400 series, L515 |

The RealSense2Grabber uses the modern librealsense2 API and supports newer devices with improved depth quality.

Sources: [io/CMakeLists.txt:153-170]()

### Velodyne Grabbers

PCL includes grabbers for Velodyne LiDAR sensors that capture 360-degree point clouds:

**Velodyne Grabber Classes**

```mermaid
graph TB
    subgraph "Velodyne HDL Grabber"
        HDLGrabber["HDLGrabber"]
        HDLDevices["Supports:<br/>HDL-32E<br/>HDL-64E<br/>VLP-16"]
        HDLSources["Data Sources:<br/>Live UDP (port 2368)<br/>PCAP file playback"]
    end
    
    subgraph "Velodyne VLP Grabber"
        VLPGrabber["VLPGrabber"]
        VLPDevices["Optimized for:<br/>VLP-16<br/>VLP-32C"]
    end
    
    subgraph "Network Capture"
        PCAP["libpcap<br/>packet capture<br/>PCAP file format"]
    end
    
    HDLGrabber --> HDLDevices
    HDLGrabber --> HDLSources
    HDLSources --> PCAP
    
    VLPGrabber --> VLPDevices
    VLPGrabber --> PCAP
```

**HDL Data Format**: Velodyne sensors send UDP packets containing laser firing data. The grabbers parse these packets to extract:
- Azimuth angle (rotation position)
- Distance measurements per laser
- Intensity values
- Timestamp information

The grabbers convert this data to `PointCloud<PointXYZ>` or `PointCloud<PointXYZI>` with intensity values.

**PCAP Playback**: Both grabbers support reading from PCAP files (packet capture format), allowing offline processing of recorded sensor data. PCAP support requires `libpcap` [io/CMakeLists.txt:253-257]().

Sources: [io/CMakeLists.txt:229-234](), [tools/hdl_grabber_example.cpp:1-116]()

### Other Sensors

PCL supports additional depth sensors through optional grabbers:

| Grabber | Sensor Type | SDK Required |
|---------|-------------|--------------|
| `EnsensoGrabber` | IDS Ensenso stereo cameras | Ensenso SDK |
| `DavidSDKGrabber` | David SLS structured-light scanner | David SDK |
| `DepthSenseGrabber` | SoftKinetic DepthSense cameras | DSSDK |
| `DinastGrabber` | Dinast depth cameras | libusb |

Sources: [io/CMakeLists.txt:124-179]()

### File-Based Grabbers

**PCDGrabber**: Plays back PCD files as if they were live sensor data, useful for testing and debugging without hardware. It reads PCD files from a directory and delivers them through callbacks at a specified frame rate [io/CMakeLists.txt:218]().

**ImageGrabber**: Reads sequences of image files and converts them to point clouds, supporting applications like RGBD dataset playback [io/CMakeLists.txt:228]().

Sources: [io/CMakeLists.txt:216-234]()

## Module Configuration and Dependencies

### Build System Configuration

The I/O module is configured via CMake with a complex dependency tree:

**Core Dependencies**

```mermaid
graph LR
    IO["pcl_io"]
    Common["pcl_common"]
    Octree["pcl_octree"]
    Boost["Boost<br/>iostreams, filesystem<br/>interprocess"]
    Eigen["Eigen3<br/>matrix operations"]
    
    IOPly["pcl_io_ply<br/>separate library"]
    
    IO --> Common
    IO --> Octree
    IO --> Boost
    IO --> Eigen
    IO --> IOPly
```

**Optional Dependencies**

The module conditionally compiles additional components based on available external libraries:

| CMake Variable | Library | Components Enabled |
|----------------|---------|-------------------|
| `WITH_OPENNI` | OpenNI SDK | `OpenNIGrabber`, `ONIGrabber` |
| `WITH_OPENNI2` | OpenNI2 SDK | `OpenNI2Grabber` |
| `WITH_ENSENSO` | Ensenso SDK | `EnsensoGrabber` |
| `WITH_DAVIDSDK` | David SDK | `DavidSDKGrabber` |
| `WITH_DSSDK` | DepthSense SDK | `DepthSenseGrabber` |
| `WITH_RSSDK` | RealSense SDK | `RealSenseGrabber` |
| `WITH_RSSDK2` | librealsense2 | `RealSense2Grabber` |
| `VTK_FOUND` | VTK | VTK I/O, PNG I/O |
| `PCAP_FOUND` | libpcap | PCAP support in Velodyne grabbers |
| `PNG_FOUND` | libpng | PNG I/O, organized compression |
| `LIBUSB_FOUND` | libusb | `DinastGrabber` |

Sources: [io/CMakeLists.txt:1-443]()

### Separate PLY Library

The PLY parser is built as a separate library `pcl_io_ply` to reduce compilation dependencies. This allows applications that only need PLY support to link against a smaller subset of PCL:

```cmake
PCL_ADD_LIBRARY(pcl_io_ply COMPONENT io SOURCES ${PLY_SOURCES} ${PLY_INCLUDES})
target_link_libraries(pcl_io_ply pcl_common Boost::boost)
```

Sources: [io/CMakeLists.txt:206-214]()

### Mandatory Locking (Linux)

On Linux systems, PCL supports mandatory file locking when writing PCD files. This is controlled by the CMake option:

```cmake
option(PCL_IO_ENABLE_MAND_LOCKING "Enables the use of mandatory locking..." ON)
```

When enabled, PCDWriter sets the `set_gid_on_exe` permission bit and uses `boost::interprocess::file_lock`. This requires mounting the filesystem with the `mand` option. If disabled, the macro `NO_MANDATORY_LOCKING` is defined.

Sources: [io/CMakeLists.txt:15-21](), [io/src/pcd_io.cpp:57-111]()

## Command-Line Tools

The `tools` module provides command-line utilities for common I/O operations:

| Tool | Purpose | Dependencies |
|------|---------|--------------|
| `pcl_pcd2ply` | Convert PCD to PLY | `pcl_io` |
| `pcl_ply2pcd` | Convert PLY to PCD | `pcl_io` |
| `pcl_converter` | Multi-format converter | `pcl_io`, VTK |
| `pcl_pcd_convert_NaN_nan` | Fix NaN representation | `pcl_io` |
| `pcl_convert_pcd_ascii_binary` | Change PCD storage mode | `pcl_io` |
| `pcl_openni_pcd_recorder` | Record from OpenNI sensor | `pcl_io`, OpenNI |
| `pcl_hdl_grabber` | Test Velodyne grabber | `pcl_io` |

**pcl_converter**: The most versatile tool, supporting conversions between PCD, PLY, OBJ, VTK formats with options for ASCII/binary output [tools/converter.cpp:1-359]().

Sources: [tools/CMakeLists.txt:1-411](), [tools/converter.cpp:1-359](), [tools/convert_pcd_ascii_binary.cpp:1-97](), [tools/openni_pcd_recorder.cpp:1-532](), [tools/hdl_grabber_example.cpp:1-116]()

---

