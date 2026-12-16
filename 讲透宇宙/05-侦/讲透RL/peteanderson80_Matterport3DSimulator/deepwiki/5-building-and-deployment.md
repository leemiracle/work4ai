<!-- source: DeepWiki mcp.deepwiki.com · repo peteanderson80/Matterport3DSimulator · page 5 Building and Deployment · fetched 2026-11-13 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [Doxyfile](Doxyfile)
- [tasks/R2R/env.py](tasks/R2R/env.py)

</details>



This page provides detailed instructions for building and deploying the Matterport3D Simulator. It covers the CMake build system, rendering options, Docker container setup, and configuration details. For information about using the simulator once it's built, see [Python Integration](#3) and [Python Usage Examples](#3.2).

## 1. Build System Overview

The Matterport3D Simulator uses CMake as its build system. The project supports multiple rendering backends and can be configured for both desktop and headless (server) environments.

```mermaid
graph TD
    subgraph "Build System Components"
        CMake["CMake Build System"]
        RenderOpt["Rendering Options"]
        Deps["Dependencies"]
        Targets["Build Targets"]
    end

    subgraph "Rendering Backends"
        OpenGL["OpenGL + GLEW\n(Default, Desktop)"]
        EGL["EGL\n(Headless GPU)"]
        OSMesa["OSMesa\n(CPU Rendering)"]
    end

    subgraph "Build Targets"
        MatterSim["libMatterSim.so\n(Core C++ Library)"]
        PythonMod["MatterSimPython\n(Python Module)"]
        Tests["tests\n(Test Suite)"]
        Main["mattersim_main\n(C++ CLI)"]
    end

    CMake --> RenderOpt
    RenderOpt --> OpenGL
    RenderOpt --> EGL
    RenderOpt --> OSMesa
    CMake --> Deps
    CMake --> Targets
    Targets --> MatterSim
    Targets --> PythonMod
    Targets --> Tests
    Targets --> Main
```

Sources: [CMakeLists.txt:1-77]()

### 1.1 Dependencies

The simulator requires several dependencies:

| Dependency | Purpose | Required By |
|------------|---------|-------------|
| OpenCV | Image processing | Core simulator |
| jsoncpp | Parsing connectivity data | Navigation graph |
| OpenGL/GLEW | Default rendering backend | Desktop environments |
| EGL | Headless GPU rendering | Server environments |
| OSMesa | CPU-based rendering | Environments without GPUs |
| Python 3 | Python bindings | Python integration |
| pybind11 | C++/Python interface | Python bindings |
| CUDA + cuDNN | GPU acceleration | Docker environment |

Sources: [CMakeLists.txt:17-41](), [Dockerfile:5-16]()

## 2. Building from Source

### 2.1 Prerequisites

Before building, ensure you have the following installed:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y cmake libopencv-dev libjsoncpp-dev libglm-dev
# For OpenGL backend
sudo apt-get install -y libglew-dev
# For EGL backend
sudo apt-get install -y libepoxy-dev
# For OSMesa backend
sudo apt-get install -y libosmesa6-dev
```

For Python bindings:
```bash
sudo apt-get install -y python3-dev python3-pip
pip3 install numpy
```

Sources: [Dockerfile:21-22]()

### 2.2 CMake Configuration

The project provides three rendering backend options:

1. **OpenGL + GLEW (default)** - For desktop environments with a display
2. **EGL** - For headless GPU rendering (e.g., on servers)
3. **OSMesa** - For CPU-based rendering when no GPU is available

```mermaid
flowchart TD
    Start["Start Build"] --> Choice{"Choose Rendering Backend"}
    Choice -->|"Desktop\n(with display)"| OpenGL["OpenGL (Default)"]
    Choice -->|"Server\n(with GPU)"| EGL["EGL Rendering"]
    Choice -->|"Server\n(CPU only)"| OSMesa["OSMesa Rendering"]
    
    OpenGL --> Configure["cmake .."]
    EGL --> ConfigureEGL["cmake -DEGL_RENDERING=ON .."]
    OSMesa --> ConfigureOSM["cmake -DOSMESA_RENDERING=ON .."]
    
    Configure --> Build["make"]
    ConfigureEGL --> Build
    ConfigureOSM --> Build
    
    Build --> Install["make install (optional)"]
```

Sources: [CMakeLists.txt:4-41]()

### 2.3 Build Commands

Here are the basic commands to build the project:

```bash
# Clone the repository
git clone https://github.com/peteanderson80/Matterport3DSimulator.git
cd Matterport3DSimulator

# Create a build directory
mkdir build
cd build

# Configure CMake (choose one)
# Default (OpenGL)
cmake ..
# OR EGL (headless GPU)
cmake -DEGL_RENDERING=ON ..
# OR OSMesa (CPU rendering)
cmake -DOSMESA_RENDERING=ON ..

# Build
make

# The compiled library will be at:
# - libMatterSim.so (C++ library)
# - MatterSim.so (Python module)
```

Sources: [CMakeLists.txt:43-77]()

## 3. Docker Deployment

For convenience and environment consistency, the project provides a Docker configuration based on NVIDIA's CUDA image.

### 3.1 Docker Image Overview

```mermaid
graph TB
    subgraph "Docker Image Layers"
        Base["nvidia/cudagl:9.2-devel-ubuntu18.04\n(Base Image)"]
        CUDA["CUDA 9.2 + cuDNN 7.6.4"]
        Deps["System Dependencies\n(OpenCV, jsoncpp, etc.)"]
        Python["Python 3 + Libraries\n(torch, numpy, etc.)"]
        CMAKE["CMake 3.12.2"]
    end

    Base --> CUDA
    CUDA --> Deps
    Deps --> Python
    Python --> CMAKE
    
    subgraph "Runtime Configuration"
        PYTHONPATH["PYTHONPATH=/root/mount/Matterport3DSimulator/build"]
    end
```

Sources: [Dockerfile:1-32]()

### 3.2 Building and Running the Docker Container

```bash
# Build the Docker image
docker build -t matterport3d-simulator .

# Run the container with GPU support
docker run --runtime=nvidia -it --rm \
  -v /path/to/Matterport3DSimulator:/root/mount/Matterport3DSimulator \
  -v /path/to/matterport/data:/root/mount/matterport/data \
  matterport3d-simulator
```

Inside the container, you can build the simulator:

```bash
cd /root/mount/Matterport3DSimulator
mkdir -p build && cd build
# For headless rendering with GPU
cmake -DEGL_RENDERING=ON ..
# OR for CPU rendering
# cmake -DOSMESA_RENDERING=ON ..
make
```

Sources: [Dockerfile:31-32]()

## 4. Rendering Backends

The simulator supports three rendering backends, each suited for different environments:

| Backend | Option Flag | Use Case | Requirements |
|---------|-------------|----------|--------------|
| OpenGL + GLEW | (default) | Desktop development | Display, GPU |
| EGL | `-DEGL_RENDERING=ON` | Headless GPU rendering | NVIDIA GPU, no display needed |
| OSMesa | `-DOSMESA_RENDERING=ON` | CPU-only rendering | No GPU required |

```mermaid
graph TD
    subgraph "Rendering Backend Selection"
        Config["CMakeLists.txt\nConfiguration"]
        
        subgraph "OpenGL (Default)"
            OpenGL["OpenGL Libraries"]
            GLEW["GLEW"]
        end
        
        subgraph "EGL (Headless GPU)"
            EGLBackend["EGL Libraries"]
            Epoxy["libepoxy"]
        end
        
        subgraph "OSMesa (CPU)"
            OSMBackend["OSMesa Libraries"]
        end
    end

    Config -->|"Default"| OpenGL
    Config -->|"EGL_RENDERING=ON"| EGLBackend
    Config -->|"OSMESA_RENDERING=ON"| OSMBackend
    
    OpenGL --- GLEW
    EGLBackend --- Epoxy
```

Sources: [CMakeLists.txt:4-41]()

## 5. Python Integration

The Matterport3D Simulator builds Python bindings using pybind11, allowing you to use the simulator from Python.

### 5.1 Building Python Bindings

Python bindings are built automatically when you run `make`. The build system will:

1. Find your Python installation
2. Locate NumPy headers
3. Build the `MatterSim` Python module

After building, you can import the module in Python:

```python
import sys
sys.path.append('build')  # Add the build directory to the path
import MatterSim

# Initialize the simulator
sim = MatterSim.Simulator()
sim.setCameraResolution(640, 480)
sim.setCameraVFOV(math.radians(60))
sim.setRenderingEnabled(False)  # For headless operation
sim.initialize()
```

Sources: [CMakeLists.txt:57-77](), [tasks/R2R/env.py:1-50]()

## 6. Troubleshooting

### 6.1 Common Build Issues

1. **Missing dependencies**: Ensure all required packages are installed. The Docker file provides a good reference for required dependencies.

2. **Rendering backend issues**:
   - OpenGL issues: Typically related to display or GPU drivers
   - EGL issues: Ensure you have NVIDIA drivers installed
   - OSMesa issues: Verify OSMesa libraries are correctly installed

3. **Python binding issues**:
   - Verify Python 3 and NumPy are installed
   - Check that `PYTHONPATH` includes the build directory

Sources: [CMakeLists.txt:17-41](), [Dockerfile:21-31]()

### 6.2 Docker-Specific Issues

1. **NVIDIA GPU access**: Ensure you're using NVIDIA Container Toolkit (`nvidia-docker2` or `--gpus` flag in newer Docker versions).

2. **Volume mounting**: Proper path mapping is essential for accessing:
   - The source code repository
   - Matterport3D dataset files

3. **Environment variables**: The Docker container sets `PYTHONPATH` to include the build directory:
   ```
   PYTHONPATH=/root/mount/Matterport3DSimulator/build
   ```

Sources: [Dockerfile:31-32]()

## 7. Advanced Configuration

### 7.1 CMake Options

Beyond the rendering backends, other CMake configurations include:

| Option | Purpose | Default |
|--------|---------|---------|
| CMAKE_BUILD_TYPE | Build type (Release/Debug) | Release |
| OpenMP support | Enables parallel processing | Auto-detected |

Sources: [CMakeLists.txt:11-23]()

### 7.2 Documentation Generation

The repository includes a Doxyfile for generating code documentation:

```bash
# Install doxygen
sudo apt-get install doxygen

# Generate documentation
doxygen Doxyfile

# Documentation will be in ./doxygen/html/
```

Sources: [Doxyfile:1-35](), [Doxyfile:61-62]()

---

