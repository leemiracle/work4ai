<!-- source: DeepWiki mcp.deepwiki.com · repo PointCloudLibrary/pcl · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/azure-pipelines/azure-pipelines.yaml](.ci/azure-pipelines/azure-pipelines.yaml)
- [.ci/azure-pipelines/build/macos.yaml](.ci/azure-pipelines/build/macos.yaml)
- [.ci/azure-pipelines/build/ubuntu.yaml](.ci/azure-pipelines/build/ubuntu.yaml)
- [.ci/azure-pipelines/build/ubuntu_indices.yaml](.ci/azure-pipelines/build/ubuntu_indices.yaml)
- [.ci/azure-pipelines/build/windows.yaml](.ci/azure-pipelines/build/windows.yaml)
- [.ci/azure-pipelines/env.yml](.ci/azure-pipelines/env.yml)
- [.ci/azure-pipelines/release.yaml](.ci/azure-pipelines/release.yaml)
- [.ci/azure-pipelines/ubuntu-variety.yaml](.ci/azure-pipelines/ubuntu-variety.yaml)
- [.dev/docker/env/Dockerfile](.dev/docker/env/Dockerfile)
- [.dev/docker/perception_pcl_ros/Dockerfile](.dev/docker/perception_pcl_ros/Dockerfile)
- [.dev/docker/perception_pcl_ros/colcon.Dockerfile](.dev/docker/perception_pcl_ros/colcon.Dockerfile)
- [.dev/docker/perception_pcl_ros/kinetic_rosinstall.yaml](.dev/docker/perception_pcl_ros/kinetic_rosinstall.yaml)
- [.dev/docker/perception_pcl_ros/melodic_rosinstall.yaml](.dev/docker/perception_pcl_ros/melodic_rosinstall.yaml)
- [.dev/docker/perception_pcl_ros/noetic_rosinstall.yaml](.dev/docker/perception_pcl_ros/noetic_rosinstall.yaml)
- [.dev/docker/perception_pcl_ros/package.xml](.dev/docker/perception_pcl_ros/package.xml)
- [.dev/docker/release/Dockerfile](.dev/docker/release/Dockerfile)
- [.dev/docker/ubuntu-variety/Dockerfile](.dev/docker/ubuntu-variety/Dockerfile)
- [.dev/docker/windows/Dockerfile](.dev/docker/windows/Dockerfile)
- [.dev/docker/windows/x64-windows-rel.cmake](.dev/docker/windows/x64-windows-rel.cmake)
- [.dev/docker/windows/x86-windows-rel.cmake](.dev/docker/windows/x86-windows-rel.cmake)
- [.dev/scripts/bump_post_release.bash](.dev/scripts/bump_post_release.bash)
- [.dev/scripts/bump_release.bash](.dev/scripts/bump_release.bash)
- [.dev/scripts/generate_changelog.py](.dev/scripts/generate_changelog.py)
- [CHANGES.md](CHANGES.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [benchmarks/features/normal_3d.cpp](benchmarks/features/normal_3d.cpp)
- [cmake/Modules/NSIS.template.in](cmake/Modules/NSIS.template.in)
- [cmake/uninstall_target.cmake.in](cmake/uninstall_target.cmake.in)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/advanced/.readthedocs.yaml](doc/advanced/.readthedocs.yaml)
- [doc/advanced/CMakeLists.txt](doc/advanced/CMakeLists.txt)
- [doc/advanced/content/compiler_optimizations.rst](doc/advanced/content/compiler_optimizations.rst)
- [doc/advanced/content/conf.py](doc/advanced/content/conf.py)
- [doc/advanced/content/single_compile_unit.rst](doc/advanced/content/single_compile_unit.rst)
- [doc/doxygen/CMakeLists.txt](doc/doxygen/CMakeLists.txt)
- [doc/doxygen/doxyfile.in](doc/doxygen/doxyfile.in)
- [doc/doxygen/doxygen_layout.xml](doc/doxygen/doxygen_layout.xml)
- [doc/tutorials/.readthedocs.yaml](doc/tutorials/.readthedocs.yaml)
- [doc/tutorials/CMakeLists.txt](doc/tutorials/CMakeLists.txt)
- [doc/tutorials/content/conf.py](doc/tutorials/content/conf.py)
- [doc/tutorials/content/depth_sense_grabber.rst](doc/tutorials/content/depth_sense_grabber.rst)
- [doc/tutorials/content/images/PCD_icon.png](doc/tutorials/content/images/PCD_icon.png)
- [doc/tutorials/content/images/concatenate_data.jpg](doc/tutorials/content/images/concatenate_data.jpg)
- [doc/tutorials/content/images/concatenate_fields.jpg](doc/tutorials/content/images/concatenate_fields.jpg)
- [doc/tutorials/content/images/read_pcd.jpg](doc/tutorials/content/images/read_pcd.jpg)
- [doc/tutorials/content/images/write_pcd.jpg](doc/tutorials/content/images/write_pcd.jpg)
- [doc/tutorials/content/index.rst](doc/tutorials/content/index.rst)
- [doc/tutorials/content/pcd_file_format.rst](doc/tutorials/content/pcd_file_format.rst)
- [doc/tutorials/content/sources/CMakeLists.txt](doc/tutorials/content/sources/CMakeLists.txt)
- [test/outofcore/CMakeLists.txt](test/outofcore/CMakeLists.txt)
- [test/people/CMakeLists.txt](test/people/CMakeLists.txt)
- [visualization/include/pcl/visualization/simple_buffer_visualizer.h](visualization/include/pcl/visualization/simple_buffer_visualizer.h)

</details>



## Purpose and Scope

The Point Cloud Library (PCL) is a standalone, large-scale, open-source project for 2D/3D image and point cloud processing. PCL provides a comprehensive suite of algorithms and data structures for acquiring, filtering, analyzing, segmenting, registering, and visualizing three-dimensional point cloud data captured from sensors such as LiDAR, depth cameras, and stereo systems.

This document provides a high-level overview of PCL's architecture, module system, and core concepts. For detailed information about specific subsystems, refer to:
- Build system configuration: [Build System](#2)
- Core data structures: [Core Data Structures](#3)
- Input/output operations: [I/O System](#4)
- Processing algorithms: [Processing Algorithms](#7)
- Visualization capabilities: [Visualization](#6)

**Sources:** [README.md:72-76](), [doc/tutorials/content/index.rst:1-18]()

## Architecture Overview

PCL follows a layered, modular architecture where functionality is organized into distinct libraries with explicit dependency relationships. The system is built on a foundation of core data structures and spatial indexing, upon which processing algorithms operate, with visualization and application layers on top.

```mermaid
graph TB
    subgraph "Foundation"
        CMake["CMake Build System<br/>PCLConfig.cmake<br/>Module Management"]
        Common["pcl_common<br/>PointCloud&lt;PointT&gt;<br/>PCLBase&lt;PointT&gt;<br/>Point Type System"]
    end
    
    subgraph "Data Acquisition"
        IO["pcl_io<br/>PCDReader/PCDWriter<br/>PLYReader/PLYWriter<br/>VTKReader/VTKWriter"]
        Grabbers["Hardware Grabbers<br/>OpenNIGrabber<br/>RealSenseGrabber<br/>VLPGrabber"]
    end
    
    subgraph "Spatial Structures"
        Octree["pcl_octree<br/>OctreePointCloud<br/>OctreePointCloudSearch"]
        KdTree["pcl_kdtree<br/>KdTreeFLANN"]
        Search["pcl_search<br/>Search&lt;PointT&gt;<br/>OrganizedNeighbor"]
    end
    
    subgraph "Processing"
        Filters["pcl_filters<br/>VoxelGrid<br/>PassThrough<br/>StatisticalOutlierRemoval"]
        Features["pcl_features<br/>NormalEstimation<br/>FPFHEstimation<br/>VFHEstimation"]
        Segmentation["pcl_segmentation<br/>SACSegmentation<br/>EuclideanClusterExtraction<br/>RegionGrowing"]
        Registration["pcl_registration<br/>IterativeClosestPoint<br/>GeneralizedIterativeClosestPoint<br/>NormalDistributionsTransform"]
        SampleConsensus["pcl_sample_consensus<br/>SampleConsensusModel<br/>RandomSampleConsensus"]
        Surface["pcl_surface<br/>MovingLeastSquares<br/>GreedyProjectionTriangulation<br/>ConcaveHull"]
    end
    
    subgraph "Visualization"
        Viz["pcl_visualization<br/>PCLVisualizer<br/>CloudViewer<br/>ImageViewer"]
    end
    
    subgraph "Applications"
        Apps["Command-Line Tools<br/>pcl_viewer<br/>pcl_converter"]
        CloudComposer["Cloud Composer GUI<br/>Plugin Architecture"]
    end
    
    CMake -.-> Common
    Common --> IO
    Common --> Grabbers
    Common --> Octree
    Common --> KdTree
    Octree --> Search
    KdTree --> Search
    
    Common --> Filters
    Search --> Filters
    
    Search --> Features
    Filters --> Features
    
    Common --> SampleConsensus
    SampleConsensus --> Segmentation
    Features --> Segmentation
    
    Features --> Registration
    Search --> Registration
    
    Features --> Surface
    Search --> Surface
    
    IO --> Viz
    Common --> Viz
    
    Viz --> Apps
    IO --> Apps
    Viz --> CloudComposer
```

**Layered Architecture:**

| Layer | Purpose | Key Modules |
|-------|---------|-------------|
| Build & Configuration | CMake-based build system with module dependency management | cmake/, CMakeLists.txt |
| Foundation | Core data structures, point types, base algorithm interfaces | pcl_common |
| Data Acquisition | File I/O and hardware sensor interfaces | pcl_io |
| Spatial Indexing | Efficient nearest-neighbor and spatial queries | pcl_octree, pcl_kdtree, pcl_search |
| Processing | Filtering, feature extraction, segmentation, registration | pcl_filters, pcl_features, pcl_segmentation, pcl_registration |
| Visualization | Interactive 3D/2D rendering and inspection | pcl_visualization |
| Applications | End-user tools and GUI applications | tools/, apps/ |

**Sources:** [README.md:72-76](), [CMakeLists.txt](), high-level architecture diagrams

## Module System and Dependencies

PCL is organized into 20+ modules, each compiled as a separate library with explicit dependencies. The `pcl_common` module forms the foundation, providing no external PCL dependencies, while higher-level modules depend on combinations of lower-level ones.

```mermaid
graph LR
    common["pcl_common<br/>No PCL deps"]
    
    octree["pcl_octree"]
    kdtree["pcl_kdtree"]
    search["pcl_search"]
    io["pcl_io"]
    
    filters["pcl_filters"]
    features["pcl_features"]
    sample_consensus["pcl_sample_consensus"]
    
    segmentation["pcl_segmentation"]
    keypoints["pcl_keypoints"]
    registration["pcl_registration"]
    surface["pcl_surface"]
    recognition["pcl_recognition"]
    
    visualization["pcl_visualization"]
    
    common --> octree
    common --> kdtree
    octree --> search
    kdtree --> search
    
    common --> io
    octree --> io
    
    common --> filters
    search --> filters
    
    search --> features
    filters --> features
    
    search --> sample_consensus
    
    sample_consensus --> segmentation
    features --> segmentation
    
    features --> keypoints
    
    features --> registration
    search --> registration
    
    search --> surface
    features --> surface
    
    features --> recognition
    segmentation --> recognition
    
    common --> visualization
    io --> visualization
```

**Module Compilation:** Each module is built as a shared library (e.g., `libpcl_common.so`, `libpcl_filters.so`) with CMake handling dependency resolution through topological sorting. The build system uses `PCL_ADD_LIBRARY` and `PCL_ADD_EXECUTABLE` macros to create targets and manage inter-module dependencies.

**Sources:** [CMakeLists.txt](), module dependency diagram, [cmake/pcl_targets.cmake]()

## Core Data Structures

PCL's foundation rests on templated data structures that provide type safety while maintaining flexibility for different point representations.

```mermaid
graph TB
    PointT["Point Type System<br/>PointXYZ, PointXYZRGB<br/>PointNormal, PointXYZRGBA<br/>Macro-based definitions"]
    
    PointCloud["PointCloud&lt;PointT&gt;<br/>std::vector&lt;PointT&gt; points<br/>width, height fields<br/>sensor_origin_, sensor_orientation_"]
    
    PCLPointCloud2["PCLPointCloud2<br/>Generic blob format<br/>std::vector&lt;PCLPointField&gt; fields<br/>std::vector&lt;uint8_t&gt; data"]
    
    PCLBase["PCLBase&lt;PointT&gt;<br/>setInputCloud()<br/>setIndices()<br/>initCompute()"]
    
    RangeImage["RangeImage<br/>Organized 2D structure<br/>Spherical projection"]
    
    PointT --> PointCloud
    PointCloud --> PCLPointCloud2
    PointCloud --> PCLBase
    PointCloud --> RangeImage
    
    PCLBase --> Algorithms["Algorithm Classes<br/>Filter&lt;PointT&gt;<br/>Feature&lt;PointT&gt;<br/>Registration&lt;PointT&gt;"]
```

**Key Classes:**

- **`PointCloud<PointT>`**: Primary container storing point data as `std::vector<PointT> points` with metadata (`width`, `height`, `is_dense`, `sensor_origin_`, `sensor_orientation_`)
- **`PCLPointCloud2`**: Format-agnostic representation for I/O operations and inter-process communication
- **`PCLBase<PointT>`**: Base class providing common interface (`setInputCloud()`, `setIndices()`) inherited by all algorithms
- **Point Types**: Macro-defined structures (e.g., `POINT_CLOUD_REGISTER_POINT_STRUCT` for `PointXYZ`, `PointXYZRGB`) supporting various field combinations

**Sources:** [common/include/pcl/point_cloud.h](), [common/include/pcl/point_types.h](), [common/include/pcl/pcl_base.h](), [common/include/pcl/PCLPointCloud2.h]()

## Processing Pipeline Data Flow

Point cloud data flows through PCL in a typical sequence: acquisition → filtering → feature extraction → analysis (segmentation/registration) → surface reconstruction → visualization/output.

```mermaid
flowchart LR
    Input["Data Sources<br/>Sensor/File"]
    
    Load["PCDReader::read()<br/>PLYReader::read()<br/>Grabber::start()"]
    
    PointCloud["PointCloud&lt;PointT&gt;<br/>In-memory representation"]
    
    Index["Spatial Index<br/>KdTreeFLANN<br/>OctreePointCloudSearch"]
    
    Filter["Filtering<br/>VoxelGrid::filter()<br/>PassThrough::filter()"]
    
    Feature["Features<br/>NormalEstimation::compute()<br/>FPFHEstimation::compute()"]
    
    Analysis["Analysis<br/>SACSegmentation::segment()<br/>ICP::align()"]
    
    Output["Output<br/>PCLVisualizer::addPointCloud()<br/>PCDWriter::write()"]
    
    Input --> Load
    Load --> PointCloud
    PointCloud --> Index
    PointCloud --> Filter
    Filter --> Feature
    Index -.->|nearest neighbors| Feature
    Feature --> Analysis
    Index -.->|spatial queries| Analysis
    Analysis --> Output
```

**Processing Stages:**

| Stage | Classes | Methods | Purpose |
|-------|---------|---------|---------|
| I/O | `PCDReader`, `PLYReader`, `OpenNIGrabber` | `read()`, `start()`, `registerCallback()` | Data acquisition |
| Indexing | `KdTreeFLANN`, `OctreePointCloudSearch` | `setInputCloud()`, `nearestKSearch()`, `radiusSearch()` | Accelerate spatial queries |
| Filtering | `VoxelGrid`, `StatisticalOutlierRemoval` | `setInputCloud()`, `filter()` | Downsample, denoise |
| Features | `NormalEstimation`, `FPFHEstimation` | `compute()`, `computeFeature()` | Extract geometric descriptors |
| Segmentation | `SACSegmentation`, `EuclideanClusterExtraction` | `segment()`, `extract()` | Identify structures |
| Registration | `IterativeClosestPoint`, `GeneralizedIterativeClosestPoint` | `align()`, `setInputSource()`, `setInputTarget()` | Align point clouds |

**Sources:** Data flow diagram, [io/include/pcl/io/pcd_io.h](), [filters/include/pcl/filters/voxel_grid.h](), [features/include/pcl/features/normal_3d.h]()

## Build System and Configuration

PCL uses CMake as its build system, with sophisticated module management, external dependency detection, and multi-platform support. The build importance score (785.96) reflects its critical role in the project.

```mermaid
graph TB
    CMakeLists["CMakeLists.txt<br/>Project configuration<br/>Version: PCL_VERSION"]
    
    Options["cmake/pcl_options.cmake<br/>BUILD_* options<br/>WITH_* feature flags<br/>PCL_ONLY_CORE_POINT_TYPES"]
    
    FindModules["cmake/Modules/<br/>pcl_find_boost.cmake<br/>pcl_find_eigen.cmake<br/>pcl_find_sse.cmake"]
    
    Config["PCLConfig.cmake<br/>Exported targets<br/>Dependency information"]
    
    Modules["Module CMakeLists<br/>common/CMakeLists.txt<br/>filters/CMakeLists.txt<br/>PCL_ADD_LIBRARY()"]
    
    Targets["Build Targets<br/>libpcl_common<br/>libpcl_filters<br/>Executables"]
    
    CMakeLists --> Options
    CMakeLists --> FindModules
    Options --> Config
    FindModules --> Config
    CMakeLists --> Modules
    Modules --> Targets
    Config -.->|installation| ExternalProjects["Downstream Projects<br/>find_package(PCL)"]
```

**Configuration Options:**

- **Module Control**: `BUILD_<module>=ON/OFF` enables/disables individual modules
- **Feature Detection**: `pcl_find_sse.cmake`, `pcl_find_avx.cmake` detect CPU capabilities
- **External Dependencies**: Boost (required), Eigen3 (required), VTK (optional), FLANN (optional), OpenNI (optional)
- **Point Type Optimization**: `PCL_ONLY_CORE_POINT_TYPES=ON` reduces compilation time by instantiating only common types

**Key Files:**
- [CMakeLists.txt](): Top-level project configuration
- [cmake/pcl_options.cmake](): Build option definitions
- [cmake/pcl_targets.cmake](): `PCL_ADD_LIBRARY`, `PCL_ADD_EXECUTABLE` macros
- [cmake/PCLConfig.cmake.in](): Template for installed configuration

**Sources:** [CMakeLists.txt](), [cmake/pcl_options.cmake](), [cmake/pcl_targets.cmake](), [.ci/azure-pipelines/azure-pipelines.yaml]()

## External Dependencies

PCL relies on several external libraries, categorized as required or optional based on functionality needs.

**Required Dependencies:**

| Library | Purpose | Minimum Version |
|---------|---------|-----------------|
| Boost | Filesystem, serialization, smart pointers | 1.71 |
| Eigen3 | Linear algebra, transformations | 3.3.7 |

**Optional Dependencies:**

| Library | Enables | Modules |
|---------|---------|---------|
| VTK | Visualization, mesh I/O | pcl_visualization, pcl_io (VTK formats) |
| FLANN | Fast approximate nearest neighbors | pcl_kdtree (alternative to native) |
| Nanoflann | Header-only k-NN alternative | pcl_search |
| Qhull | Convex hull computation | pcl_surface |
| OpenNI/OpenNI2 | Kinect, Asus sensors | pcl_io (grabbers) |
| RealSense SDK | Intel RealSense cameras | pcl_io (grabbers) |
| CUDA | GPU-accelerated algorithms | pcl_gpu, pcl_cuda |
| OpenMP | Multi-threading | Various modules |

**Detection:** The build system uses `find_package()` calls wrapped in `pcl_find_*.cmake` scripts to detect libraries and set appropriate preprocessor definitions (e.g., `HAVE_OPENNI`, `HAVE_QHULL`).

**Sources:** [.dev/docker/env/Dockerfile:26-82](), [cmake/Modules/](), external dependency diagram

## Continuous Integration and Quality Assurance

PCL maintains a comprehensive CI/CD pipeline using Azure Pipelines, testing across multiple platforms, compilers, and configurations.

**CI Matrix:**

| Platform | Compiler | Configurations | Special Tests |
|----------|----------|----------------|---------------|
| Ubuntu 20.04/22.04/24.04 | GCC 9-15, Clang | C++14/17, Debug/Release | GPU builds (CUDA 11-14) |
| macOS 14/15 | Apple Clang | MinSizeRel | Homebrew dependencies |
| Windows | MSVC 2019/2022 | x86, x64 | vcpkg dependencies |
| Debian | Latest | Multiple index types | INT32/64, SIGNED/UNSIGNED |

**Pipeline Stages:**

1. **Formatting**: `clang-format` style validation
2. **Build**: Multi-platform compilation with various compilers
3. **Testing**: CTest execution with result publication
4. **Documentation**: Doxygen API docs, Sphinx tutorials
5. **Release**: Source packaging, changelog generation, GitHub release creation

**Key Configuration Files:**
- [.ci/azure-pipelines/azure-pipelines.yaml](): Main pipeline definition
- [.ci/azure-pipelines/build/ubuntu.yaml](): Ubuntu build steps
- [.ci/azure-pipelines/build/macos.yaml](): macOS build steps
- [.ci/azure-pipelines/build/windows.yaml](): Windows build steps

**Sources:** [.ci/azure-pipelines/azure-pipelines.yaml](), [.ci/azure-pipelines/env.yml](), [.ci/azure-pipelines/release.yaml](), CI/CD diagram

## Documentation System

PCL provides two complementary documentation systems: API reference via Doxygen and user-facing tutorials via Sphinx.

**Documentation Structure:**

```mermaid
graph TB
    Source["Source Code<br/>Header files with<br/>Doxygen comments"]
    
    Doxyfile["doc/doxygen/doxyfile.in<br/>Doxygen configuration<br/>EXTRACT_ALL=YES"]
    
    API["API Documentation<br/>Classes, functions<br/>Inheritance graphs"]
    
    Tutorials["doc/tutorials/content/<br/>reStructuredText files<br/>Code examples"]
    
    Sphinx["Sphinx<br/>conf.py configuration<br/>doxylink extension"]
    
    HTML["Generated HTML<br/>pointclouds.org/documentation/<br/>pcl-tutorials.readthedocs.io"]
    
    Source --> Doxyfile
    Doxyfile --> API
    
    Tutorials --> Sphinx
    Sphinx --> HTML
    API -.->|doxylink| Sphinx
```

**API Documentation (Doxygen):**
- **Configuration**: [doc/doxygen/doxyfile.in]()
- **Output**: HTML with class/function reference, inheritance diagrams
- **Features**: Full extraction (`EXTRACT_ALL=YES`), source browsing, search engine
- **Build Target**: `make doc`

**Tutorials (Sphinx):**
- **Configuration**: [doc/tutorials/content/conf.py]()
- **Content**: [doc/tutorials/content/index.rst]() with 100+ tutorials
- **Categories**: Basic usage, features, filtering, I/O, segmentation, registration, visualization
- **Extensions**: `sphinxcontrib.doxylink` for cross-referencing API docs
- **Build Target**: `make tutorials`

**Sources:** [doc/doxygen/doxyfile.in](), [doc/tutorials/content/conf.py](), [doc/tutorials/content/index.rst](), [doc/CMakeLists.txt]()

## Platform Support and Installation

PCL supports multiple platforms with both binary packages and source compilation options.

**Supported Platforms:**

- **Linux**: Ubuntu 20.04+, Debian, Arch (via system package managers)
- **macOS**: Homebrew, MacPorts (10.14+)
- **Windows**: vcpkg, manual compilation (Visual Studio 2019/2022)

**Installation Methods:**

| Method | Platforms | Command/Tool |
|--------|-----------|--------------|
| System Package | Ubuntu/Debian | `apt install libpcl-dev` |
| Homebrew | macOS | `brew install pcl` |
| vcpkg | Windows | `vcpkg install pcl` |
| Source | All | CMake + compiler |

**Compilation Requirements:**
- CMake 3.16.3+
- C++17 compiler (default), C++14 still supported with flag
- 4+ GB RAM recommended
- Dependencies as listed in External Dependencies section

**Docker Images:**
PCL provides pre-built Docker images for CI and development:
- `pointcloudlibrary/env:20.04`, `22.04`, `24.04` (Ubuntu with dependencies)
- `pointcloudlibrary/env:windows2022-x86`, `windows2022-x64` (Windows with vcpkg)

**Sources:** [README.md:78-84](), [.dev/docker/env/Dockerfile](), [.dev/docker/windows/Dockerfile](), [doc/tutorials/content/index.rst:70-189]()

## File Format Support

PCL provides comprehensive I/O support for point cloud and mesh formats through the `pcl_io` module.

**Point Cloud Formats:**

| Format | Read | Write | Compression | Features |
|--------|------|-------|-------------|----------|
| PCD | ✓ | ✓ | LZF, binary | Native format, fastest, supports all PCL types |
| PLY | ✓ | ✓ | ASCII/binary | Mesh support, material properties |
| OBJ | ✓ | ✓ | No | Wavefront format, mesh with normals |
| VTK | ✓ | ✓ | No | Legacy and XML formats |
| STL | ✓ | ✓ | No | Triangle meshes |
| IFS | ✓ | ✓ | No | Simple point format |

**Reader/Writer Classes:**

```mermaid
graph TB
    FileReader["FileReader<br/>Abstract base class"]
    FileWriter["FileWriter<br/>Abstract base class"]
    
    PCDReader["PCDReader<br/>read(filename, cloud)<br/>ASCII/binary/compressed"]
    PCDWriter["PCDWriter<br/>write(filename, cloud)<br/>writeBinary()"]
    
    PLYReader["PLYReader<br/>read(filename, cloud)"]
    PLYWriter["PLYWriter<br/>write(filename, cloud)"]
    
    OBJReader["OBJReader<br/>read(filename, mesh)"]
    VTKReader["VTKPolyDataReader<br/>read(filename, mesh)"]
    
    FileReader --> PCDReader
    FileReader --> PLYReader
    FileReader --> OBJReader
    FileReader --> VTKReader
    
    FileWriter --> PCDWriter
    FileWriter --> PLYWriter
```

**PCD Format Details:**
- **Header**: VERSION, FIELDS, SIZE, TYPE, COUNT, WIDTH, HEIGHT, VIEWPOINT, POINTS, DATA
- **Storage**: ASCII (human-readable), binary (mmap-optimized), binary_compressed (LZF)
- **Specification**: [doc/tutorials/content/pcd_file_format.rst]()

**Sources:** [io/include/pcl/io/pcd_io.h](), [io/include/pcl/io/ply_io.h](), [io/include/pcl/io/obj_io.h](), [doc/tutorials/content/pcd_file_format.rst]()

## Getting Started Resources

**Essential Documentation:**
- **Tutorials**: [pcl-tutorials.readthedocs.io](https://pcl-tutorials.readthedocs.io/) - 100+ step-by-step guides
- **API Reference**: [pointclouds.org/documentation](https://pointclouds.org/documentation/) - Complete class documentation
- **Advanced Topics**: [pcl.readthedocs.io/projects/advanced](https://pcl.readthedocs.io/projects/advanced/) - Style guide, optimization tips

**Community Support:**
- **Stack Overflow**: Tag `point-cloud-library` for Q&A
- **Discord**: [discord.gg/JFFMAXS](https://discord.gg/JFFMAXS) for real-time chat
- **GitHub Issues**: Bug reports and feature requests

**Quick Start:**
1. Install dependencies (Boost, Eigen3, optionally VTK)
2. Clone repository: `git clone https://github.com/PointCloudLibrary/pcl`
3. Configure: `cmake -B build -S . -DCMAKE_BUILD_TYPE=Release`
4. Build: `cmake --build build`
5. Install: `cmake --install build`

**First Program:**
```cpp
#include <pcl/point_cloud.h>
#include <pcl/point_types.h>

int main() {
  pcl::PointCloud<pcl::PointXYZ>::Ptr cloud(new pcl::PointCloud<pcl::PointXYZ>);
  // Use cloud...
  return 0;
}
```

**Sources:** [README.md](), [CONTRIBUTING.md](), [doc/tutorials/content/index.rst]()

---

