<!-- source: DeepWiki mcp.deepwiki.com · repo isl-org/Open3D · page 8 Documentation & Examples · fetched 2026-11-19 -->

# Documentation & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/0-build-issue-report.yml](.github/ISSUE_TEMPLATE/0-build-issue-report.yml)
- [.github/ISSUE_TEMPLATE/1-bug-report.yml](.github/ISSUE_TEMPLATE/1-bug-report.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [cpp/benchmarks/t/pipelines/CMakeLists.txt](cpp/benchmarks/t/pipelines/CMakeLists.txt)
- [cpp/open3d/CMakeLists.txt](cpp/open3d/CMakeLists.txt)
- [cpp/open3d/Open3D.h.in](cpp/open3d/Open3D.h.in)
- [cpp/open3d/camera/CMakeLists.txt](cpp/open3d/camera/CMakeLists.txt)
- [cpp/open3d/geometry/CMakeLists.txt](cpp/open3d/geometry/CMakeLists.txt)
- [cpp/open3d/io/CMakeLists.txt](cpp/open3d/io/CMakeLists.txt)
- [cpp/open3d/pipelines/CMakeLists.txt](cpp/open3d/pipelines/CMakeLists.txt)
- [cpp/open3d/t/pipelines/CMakeLists.txt](cpp/open3d/t/pipelines/CMakeLists.txt)
- [cpp/open3d/t/pipelines/kernel/CMakeLists.txt](cpp/open3d/t/pipelines/kernel/CMakeLists.txt)
- [cpp/open3d/t/pipelines/kernel/FeatureCPU.cpp](cpp/open3d/t/pipelines/kernel/FeatureCPU.cpp)
- [cpp/open3d/t/pipelines/kernel/FeatureCUDA.cu](cpp/open3d/t/pipelines/kernel/FeatureCUDA.cu)
- [cpp/open3d/utility/CMakeLists.txt](cpp/open3d/utility/CMakeLists.txt)
- [cpp/pybind/t/pipelines/CMakeLists.txt](cpp/pybind/t/pipelines/CMakeLists.txt)
- [cpp/pybind/t/pipelines/registration/registration.h](cpp/pybind/t/pipelines/registration/registration.h)
- [cpp/tests/CMakeLists.txt](cpp/tests/CMakeLists.txt)
- [cpp/tests/t/pipelines/CMakeLists.txt](cpp/tests/t/pipelines/CMakeLists.txt)
- [cpp/tools/CMakeLists.txt](cpp/tools/CMakeLists.txt)
- [cpp/tools/ManuallyAlignPointCloud/CMakeLists.txt](cpp/tools/ManuallyAlignPointCloud/CMakeLists.txt)
- [docs/arm.rst](docs/arm.rst)
- [docs/builddocs.rst](docs/builddocs.rst)
- [docs/compilation.rst](docs/compilation.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.in.rst](docs/getting_started.in.rst)
- [docs/index.rst](docs/index.rst)
- [docs/introduction.rst](docs/introduction.rst)
- [docs/jupyter/visualization/3d_gaussian_splatting.ipynb](docs/jupyter/visualization/3d_gaussian_splatting.ipynb)
- [docs/make_docs.py](docs/make_docs.py)
- [docs/release.md](docs/release.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/sycl.rst](docs/sycl.rst)
- [docs/tutorial/visualization/tensorboard_plugin.rst](docs/tutorial/visualization/tensorboard_plugin.rst)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/cpp/GaussianSplat.cpp](examples/cpp/GaussianSplat.cpp)
- [python/README.rst](python/README.rst)
- [python/pyproject.toml](python/pyproject.toml)
- [python/requirements_jupyter_build.txt](python/requirements_jupyter_build.txt)
- [python/requirements_jupyter_install.txt](python/requirements_jupyter_install.txt)
- [python/requirements_test.txt](python/requirements_test.txt)
- [python/setup.py](python/setup.py)

</details>



Open3D provides comprehensive documentation, tutorials, and example programs to help users understand and use the library. This page provides an overview of the documentation system, example programs, and development resources available in the Open3D repository.

## Overview

The Open3D project includes:
- **Documentation**: API references for C++ and Python, tutorials, and usage guides
- **Example Programs**: Standalone C++ and Python programs demonstrating library features
- **Development Resources**: Tools for building documentation, version tracking, and code style enforcement

For detailed information about specific components:
- Documentation build process: see **Page 8.1**
- Example programs and tools: see **Page 8.2**
- Version management and code style: see **Page 8.3**

## Documentation System

Open3D's documentation system generates API references, tutorials, and examples for both C++ and Python interfaces. The system is hosted at [www.open3d.org/docs](http://www.open3d.org/docs) and supports multiple versions.

### Documentation Types

**Documentation Type and Location**

| Type | Content | Location | Generator |
|------|---------|----------|-----------|
| Python API | Class and function references with docstrings | `docs/python_api/` | Sphinx + `PyAPIDocsBuilder` |
| C++ API | Class and function references from Doxygen comments | `docs/cpp_api/` | Doxygen |
| Tutorials | Interactive Jupyter notebooks | `docs/jupyter/` → `docs/tutorial/` | `JupyterDocsBuilder` + nbsphinx |
| Python Examples | Documented example scripts | `examples/python/` → `docs/python_example/` | `PyExampleDocsBuilder` |
| Getting Started | Installation and compilation guides | `docs/*.rst` | Sphinx |

Sources: [docs/index.rst:1-89](), [docs/make_docs.py:51-358](), [docs/conf.py:64-74]()

### Documentation Components

**Component Overview Diagram**

```mermaid
flowchart TB
    subgraph "Source_Materials"
        CPP["C++ Headers<br/>(cpp/open3d/)"]
        PYBIND["pybind11 Bindings<br/>(cpp/pybind/)"]
        RST["RST Files<br/>(docs/*.rst)"]
        JUPYTER["Jupyter Notebooks<br/>(docs/jupyter/)"]
        EXAMPLES["Python Examples<br/>(examples/python/)"]
    end
    
    subgraph "Build_System"
        MAKEDOCS["make_docs.py"]
        PYAPI["PyAPIDocsBuilder"]
        PYEX["PyExampleDocsBuilder"]
        JNB["JupyterDocsBuilder"]
        SPHINX["SphinxDocsBuilder"]
        DOXY["DoxygenDocsBuilder"]
    end
    
    subgraph "Output"
        HTML["docs/_out/html/"]
    end
    
    CPP --> DOXY
    PYBIND --> PYAPI
    RST --> SPHINX
    JUPYTER --> JNB
    EXAMPLES --> PYEX
    
    MAKEDOCS --> PYAPI
    MAKEDOCS --> PYEX
    MAKEDOCS --> JNB
    MAKEDOCS --> SPHINX
    MAKEDOCS --> DOXY
    
    PYAPI --> SPHINX
    PYEX --> SPHINX
    JNB --> SPHINX
    
    SPHINX --> HTML
    DOXY --> HTML
```

Sources: [docs/make_docs.py:360-443](), [docs/make_docs.py:445-467](), [docs/builddocs.rst:1-118]()

## Example Programs

Open3D includes example programs demonstrating various features and use cases. Examples are available in both C++ and Python and serve as starting points for building applications.

### C++ Examples

C++ examples are located in `examples/cpp/` and are built as standalone executables. Each example demonstrates a specific feature or workflow.

**C++ Example Build Process**

```mermaid
flowchart LR
    subgraph "Build_Configuration"
        CMAKE["examples/cpp/CMakeLists.txt"]
        MACRO["open3d_add_example()"]
    end
    
    subgraph "Example_Sources"
        DRAW["Draw.cpp"]
        VISUALIZER["Visualizer.cpp"]
        POINTCLOUD["PointCloud.cpp"]
        MESH["TriangleMesh.cpp"]
        SPLAT["GaussianSplat.cpp"]
        MORE["...30+ more examples"]
    end
    
    subgraph "Output"
        BINARIES["bin/examples/<example_name>"]
    end
    
    CMAKE --> MACRO
    MACRO --> DRAW
    MACRO --> VISUALIZER
    MACRO --> POINTCLOUD
    MACRO --> MESH
    MACRO --> SPLAT
    MACRO --> MORE
    
    DRAW --> BINARIES
    VISUALIZER --> BINARIES
    POINTCLOUD --> BINARIES
    MESH --> BINARIES
    SPLAT --> BINARIES
    MORE --> BINARIES
```

**Key C++ Example Categories**

| Category | Examples | Purpose |
|----------|----------|---------|
| Visualization | `Draw.cpp`, `Visualizer.cpp`, `ViewGeometry.cpp` | GUI and rendering demonstrations |
| Geometry | `PointCloud.cpp`, `TriangleMesh.cpp`, `LineSet.cpp` | Geometry processing |
| I/O | `Image.cpp`, `PCDFileFormat.cpp` | File format handling |
| Registration | `RegistrationRANSAC.cpp`, `RegistrationColoredICP.cpp` | Point cloud alignment |
| Integration | `IntegrateRGBD.cpp`, `TIntegrateRGBD.cpp` | RGBD integration |
| SLAM | `OnlineSLAMRGBD.cpp`, `OfflineSLAM.cpp` | Real-time reconstruction |
| Sensors | `RealSenseBagReader.cpp`, `AzureKinectViewer.cpp` | Sensor integration |
| 3D Gaussian Splatting | `GaussianSplat.cpp` | 3DGS visualization |

Sources: [examples/cpp/CMakeLists.txt:1-124](), [examples/cpp/GaussianSplat.cpp:1-41]()

### Python Examples

Python examples are organized by topic in `examples/python/` and are integrated into the documentation as example pages.

**Python Example Organization**

```mermaid
flowchart TB
    subgraph "Python_Examples"
        ROOT["examples/python/"]
        
        CAMERA["camera/"]
        GEOM["geometry/"]
        IO["io/"]
        PIPE["pipelines/"]
        UTIL["utility/"]
        VIS["visualization/"]
        
        ROOT --> CAMERA
        ROOT --> GEOM
        ROOT --> IO
        ROOT --> PIPE
        ROOT --> UTIL
        ROOT --> VIS
        
        GEOM --> PC["point_cloud_*.py"]
        GEOM --> MESH["triangle_mesh_*.py"]
        GEOM --> VOXEL["voxel_grid_*.py"]
        
        VIS --> DRAW["draw.py"]
        VIS --> VIS3D["visualization.py"]
        VIS --> CALLBACK["interactive_visualization.py"]
    end
```

Sources: [docs/make_docs.py:266-357]()

### Command-Line Tools

Open3D provides command-line tools in `cpp/tools/` for common tasks:

| Tool | Purpose | Source |
|------|---------|--------|
| `ConvertPointCloud` | Convert between point cloud formats | [cpp/tools/ConvertPointCloud.cpp]() |
| `ViewGeometry` | View 3D geometry files | [cpp/tools/ViewGeometry.cpp]() |
| `ManuallyCropGeometry` | Interactive geometry cropping | [cpp/tools/ManuallyCropGeometry.cpp]() |
| `ManuallyAlignPointCloud` | Interactive point cloud alignment | [cpp/tools/ManuallyAlignPointCloud/]() |

Sources: [cpp/tools/CMakeLists.txt:1-19]()

## Development Resources

### Documentation Quick Start

The main entry point for building documentation is `make_docs.py`:

```bash
# Build everything (Python + C++ docs)
python make_docs.py --execute_notebooks=auto --sphinx --doxygen

# Build only Python docs, skip notebooks
python make_docs.py --execute_notebooks=never --sphinx

# Build only C++ API docs
python make_docs.py --doxygen
```

Output is generated in `docs/_out/html/index.html`. See **Page 8.1** for detailed build instructions.

Sources: [docs/make_docs.py:586-717](), [docs/builddocs.rst:70-100]()

### Version Information

Open3D tracks version information in multiple locations:

| Location | Purpose | Format |
|----------|---------|--------|
| `cpp/open3d/version.txt` | C++ version definition | Three lines: `OPEN3D_VERSION_MAJOR`, `OPEN3D_VERSION_MINOR`, `OPEN3D_VERSION_PATCH` |
| `CHANGELOG.md` | Release notes and changes | Markdown with sections per version |
| Git tags | Release markers | Format: `vX.Y.Z` |
| `docs/conf.py` | Documentation version | Extracted from git or version file |

The documentation build system uses different version strings for development and release builds:
- Development: `"primary (git_hash)"` - shows git commit
- Release: `"X.Y.Z"` - shows version number

Sources: [docs/conf.py:106-111](), [docs/make_docs.py:402-428](), [CHANGELOG.md:1-77]()

### README and Getting Started

The project includes user-facing documentation at multiple levels:

**README Structure**

```mermaid
flowchart TB
    subgraph "User_Documentation"
        MAIN["README.md<br/>(Root)"]
        PYTHON["python/README.rst<br/>(Python Package)"]
        INTRO["docs/introduction.rst"]
        GET["docs/getting_started.in.rst"]
        
        MAIN --> INTRO
        PYTHON --> INTRO
        
        GET --> INSTALL["Installation"]
        GET --> COMPILE["Compilation"]
        GET --> VIEWER["Viewer App"]
    end
```

- `README.md`: Project overview, quick start, links to documentation
- `python/README.rst`: Python package description for PyPI
- `docs/getting_started.in.rst`: Detailed installation and quick start guide
- `docs/introduction.rst`: Links to `README.md` for documentation

Sources: [README.md:1-144](), [python/README.rst:1-60](), [docs/introduction.rst:1-8](), [docs/getting_started.in.rst:1-271]()

### Release Process

The release process is documented in `docs/release.md` and includes:

1. Version bump and tagging
2. Building wheels for all platforms (Linux, macOS, Windows)
3. Building C++ binaries and viewer apps
4. Documentation generation and deployment
5. PyPI upload
6. Release announcement

The checklist covers platform-specific builds, testing, and distribution channels.

Sources: [docs/release.md:1-43]()

## System Integration

**Complete Documentation and Example System**

```mermaid
flowchart TB
    subgraph "Source_Code"
        CPP_SRC["C++ Source<br/>(cpp/open3d/)"]
        PY_SRC["Python Source<br/>(python/open3d/)"]
        PYBIND_SRC["pybind11<br/>(cpp/pybind/)"]
    end
    
    subgraph "Documentation_Sources"
        DOXY_COM["Doxygen Comments"]
        DOCSTR["Python Docstrings"]
        RST_FILES["RST Files<br/>(docs/*.rst)"]
        JUPYTER_NB["Jupyter Notebooks<br/>(docs/jupyter/)"]
    end
    
    subgraph "Example_Sources"
        CPP_EX["C++ Examples<br/>(examples/cpp/)"]
        PY_EX["Python Examples<br/>(examples/python/)"]
    end
    
    subgraph "Build_Tools"
        MAKEDOCS["make_docs.py"]
        CMAKE_EX["CMakeLists.txt"]
    end
    
    subgraph "Outputs"
        DOCS["Documentation<br/>(www.open3d.org/docs)"]
        CPP_BIN["C++ Example Binaries"]
        PY_CLI["Python CLI<br/>(open3d command)"]
    end
    
    CPP_SRC --> DOXY_COM
    PY_SRC --> DOCSTR
    PYBIND_SRC --> DOCSTR
    
    DOXY_COM --> MAKEDOCS
    DOCSTR --> MAKEDOCS
    RST_FILES --> MAKEDOCS
    JUPYTER_NB --> MAKEDOCS
    PY_EX --> MAKEDOCS
    
    CPP_EX --> CMAKE_EX
    
    MAKEDOCS --> DOCS
    CMAKE_EX --> CPP_BIN
    PY_SRC --> PY_CLI
```

Sources: [docs/make_docs.py:1-718](), [examples/cpp/CMakeLists.txt:1-124](), [python/setup.py:106-115]()

## Conclusion

The Open3D documentation system provides a comprehensive framework for documenting the library's APIs, tutorials, and examples. The system combines multiple documentation tools to create a unified documentation experience for users of both the C++ and Python interfaces.

---

