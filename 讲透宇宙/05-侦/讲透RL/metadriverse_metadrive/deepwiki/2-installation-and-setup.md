<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 2 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [documentation/README.md](documentation/README.md)
- [documentation/source/index.rst](documentation/source/index.rst)
- [documentation/source/install.rst](documentation/source/install.rst)
- [documentation/source/simgen_render.ipynb](documentation/source/simgen_render.ipynb)
- [metadrive/engine/asset_loader.py](metadrive/engine/asset_loader.py)
- [metadrive/engine/core/draw.py](metadrive/engine/core/draw.py)
- [metadrive/examples/Basic_MetaDrive_Usages.ipynb](metadrive/examples/Basic_MetaDrive_Usages.ipynb)
- [metadrive/examples/point_cloud_lidar.py](metadrive/examples/point_cloud_lidar.py)
- [metadrive/pull_asset.py](metadrive/pull_asset.py)
- [metadrive/version.py](metadrive/version.py)
- [setup.py](setup.py)

</details>



**Purpose**: This page covers the installation of MetaDrive on different platforms, including core dependencies, asset management, verification procedures, and optional CUDA-accelerated rendering setup. For information about the overall system architecture after installation, see [Core System Architecture](#3). For details on using specific environment types after setup, see [Environment Types](#4).

---

## Installation Overview

MetaDrive separates its installation into two components: the Python package (code) and the asset files (3D models, textures, shaders). This separation allows for independent versioning and reduces package size. The installation process involves:

1. Installing the Python package and its dependencies
2. Pulling asset files that match the code version
3. Verifying the installation works correctly

**Sources:** [README.md:42-59](), [documentation/source/install.rst:1-50]()

---

## Installation Methods

### Recommended: Installation from Source

The recommended installation method clones the repository and installs in editable mode:

```bash
git clone https://github.com/metadriverse/metadrive.git
cd metadrive
pip install -e .
```

Using `--single-branch` during clone will only pull the main branch and save disk space:

```bash
git clone https://github.com/metadriverse/metadrive.git --single-branch
```

**Why editable mode?** The `-e` flag allows modifications to the source code to take effect immediately without reinstallation, useful for development and debugging.

### Alternative: Installation via PyPI

MetaDrive can be installed from PyPI, though this is **not recommended** as it may not provide the latest version:

```bash
pip install metadrive-simulator
```

**Sources:** [README.md:42-49](), [documentation/source/install.rst:8-22](), [setup.py:77-98]()

---

## Dependency Structure

```mermaid
graph TB
    subgraph "Core Package"
        MetaDrive["metadrive-simulator"]
    end
    
    subgraph "Required Dependencies"
        Panda3D["panda3d<br/>(version depends on Python)"]
        Gymnasium["gymnasium>=0.26"]
        NumPy["numpy"]
        OpenCV["opencv-python"]
        PandaGLTF["panda3d-gltf"]
        Pygame["pygame"]
        Requests["requests"]
        Matplotlib["matplotlib"]
        Other["tqdm, pillow, lxml,<br/>psutil, shapely, etc."]
    end
    
    subgraph "Optional Extras"
        CUDA["[cuda]<br/>cuda-python, PyOpenGL,<br/>glfw, pyrr"]
        Gym["[gym]<br/>gym>=0.19.0, <=0.26.0"]
        ROS["[ros]<br/>zmq"]
    end
    
    subgraph "Test Dependencies"
        Test["pytest, scipy, pandas"]
    end
    
    MetaDrive --> Panda3D
    MetaDrive --> Gymnasium
    MetaDrive --> NumPy
    MetaDrive --> OpenCV
    MetaDrive --> PandaGLTF
    MetaDrive --> Pygame
    MetaDrive --> Requests
    MetaDrive --> Matplotlib
    MetaDrive --> Other
    
    MetaDrive -.optional.-> CUDA
    MetaDrive -.optional.-> Gym
    MetaDrive -.optional.-> ROS
    MetaDrive -.optional.-> Test
```

**Dependency Installation Diagram**

### Python Version-Specific Dependencies

The package uses conditional dependencies based on Python version:

| Python Version | Panda3D | panda3d-gltf | Gymnasium | NumPy | OpenCV |
|----------------|---------|--------------|-----------|-------|--------|
| 3.6 | `==1.10.11` | `>=0.10, <1.0` | `>=0.26` | Any | `==4.5.5.64` |
| 3.7 | `>=1.10.11` | `>=0.10, <1.0` | `>=0.26` | Any | Any |
| 3.8+ | `>=1.10.14` | `>=0.13, <1.0` | `>=0.28` | `>=1.21.6` | Any |

**Sources:** [setup.py:36-93]()

---

## Asset Management System

### Architecture Overview

```mermaid
graph LR
    subgraph "Development Flow"
        Version["version.py<br/>VERSION constant"]
        SetupPy["setup.py<br/>Package Build"]
        CI["GitHub Actions<br/>Release Workflow"]
    end
    
    subgraph "Asset Storage"
        GitHub["GitHub Releases<br/>assets.zip"]
        AssetVersion["assets/version.txt"]
    end
    
    subgraph "User Machine"
        PullAsset["pull_asset.py<br/>Download Script"]
        Lock["assets.lock<br/>FileLock"]
        AssetsFolder["assets/<br/>Local Files"]
    end
    
    subgraph "Runtime"
        AssetLoader["AssetLoader<br/>Lazy Loading"]
        Engine["BaseEngine"]
    end
    
    Version --> SetupPy
    SetupPy --> CI
    CI --> GitHub
    
    GitHub --> PullAsset
    PullAsset --> Lock
    Lock --> AssetsFolder
    AssetsFolder --> AssetVersion
    
    AssetsFolder --> AssetLoader
    AssetLoader --> Engine
```

**Asset Management Flow Diagram**

### Pulling Assets

After installing the Python package, assets must be downloaded. This typically happens automatically on first run, but can be triggered manually:

```bash
python -m metadrive.pull_asset
```

To force update existing assets:

```bash
python -m metadrive.pull_asset --update
```

**Important:** These commands should **not** be run in a directory that contains a subdirectory named `./metadrive`, as this will cause import conflicts.

### How Asset Pulling Works

The asset pulling mechanism is implemented in `pull_asset.py` and uses several key components:

1. **Version Synchronization**: The code version ([metadrive/version.py:3]()) must match the asset version ([metadrive/assets/version.txt]())
2. **Download URL**: Assets are hosted on GitHub Releases at `https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{VERSION}/assets.zip`
3. **File Locking**: A `filelock.FileLock` prevents concurrent downloads from multiple processes
4. **Progress Bar**: Shows download progress when logger level is INFO

### File Lock Mechanism

When multiple MetaDrive instances start simultaneously, the file lock system ensures only one downloads assets:

```mermaid
sequenceDiagram
    participant P1 as Process 1
    participant Lock as assets.lock
    participant P2 as Process 2
    participant Assets as assets/
    
    P1->>Lock: Try acquire lock
    Lock-->>P1: Lock acquired
    P2->>Lock: Try acquire lock
    Lock-->>P2: Timeout (1 second)
    
    P1->>Assets: Download & extract
    
    P2->>Assets: Wait for version.txt
    
    P1->>Assets: Write version.txt
    P1->>Lock: Release lock
    
    P2->>Assets: Check version.txt exists
    Assets-->>P2: Assets ready
```

**Concurrent Asset Pull Handling**

The lock acquisition timeout is 1 second ([metadrive/pull_asset.py:73]()), and waiting processes check for `version.txt` every 10 seconds ([metadrive/pull_asset.py:51]()).

**Sources:** [metadrive/pull_asset.py:1-126](), [metadrive/version.py:1-19](), [metadrive/engine/asset_loader.py:92-104]()

---

## Asset Loading at Runtime

The `AssetLoader` class handles asset access during simulation:

```mermaid
graph TB
    subgraph "Initialization"
        Engine["BaseEngine"]
        InitLoader["AssetLoader.init_loader()"]
        PandaLoader["engine.loader"]
    end
    
    subgraph "Asset Access"
        FilePath["AssetLoader.file_path()"]
        LoadModel["AssetLoader.load_model()"]
        GetLoader["AssetLoader.get_loader()"]
    end
    
    subgraph "Version Check"
        ShouldUpdate["AssetLoader.should_update_asset()"]
        VersionMatch["asset_version() == VERSION"]
        GrassCheck["grass texture exists?"]
    end
    
    subgraph "Asset Types"
        Models["3D Models<br/>.gltf, .egg"]
        Textures["Textures<br/>.jpg, .png"]
        Shaders["Shaders<br/>.glsl"]
        Background["Background<br/>Images"]
    end
    
    Engine --> InitLoader
    InitLoader --> PandaLoader
    
    FilePath --> LoadModel
    PandaLoader --> LoadModel
    
    ShouldUpdate --> VersionMatch
    ShouldUpdate --> GrassCheck
    
    LoadModel --> Models
    FilePath --> Textures
    FilePath --> Shaders
    FilePath --> Background
```

**Runtime Asset Loading Architecture**

### Path Resolution

`AssetLoader` provides platform-independent path resolution. On Windows, it converts paths to Unix style because Panda3D uses Unix-style paths internally:

```python
# Example usage
model_path = AssetLoader.file_path("models", "vehicle.gltf")
texture_path = AssetLoader.file_path("textures", "road.jpg", unix_style=False)
```

The `asset_path` is determined at import time as `metadrive/assets/` ([metadrive/engine/asset_loader.py:17-18]()).

**Sources:** [metadrive/engine/asset_loader.py:1-151]()

---

## Verification Scripts

### Basic Installation Test

The most basic verification script tests core functionality:

```bash
python -m metadrive.examples.profile_metadrive
```

This script:
- Creates a `MetaDriveEnv` instance
- Runs a simulation episode with random actions
- Reports FPS (frames per second) performance
- Tests basic observation collection and physics stepping

**Note:** This test does **not** require onscreen rendering or image observations.

### Headless Rendering Verification

For environments that will use image observations in headless mode:

```bash
python -m metadrive.examples.verify_headless_installation
```

This script generates two images to verify offscreen rendering:
- `main_camera.png` - From the camera sensor
- `main_camera_from_observation.png` - From the observation system

Both images should be identical, confirming the image observation pipeline works correctly.

**Optional flags:**
- `--camera [rgb/depth/semantic]` - Test different camera types
- `--cuda` - Test CUDA-accelerated rendering

### Image Observation Verification

For detailed image observation testing:

```bash
cd metadrive/examples
python verify_image_observation.py
```

**Optional flags:**
- `--cuda` - Enable CUDA pipeline
- `--render` - Visualize observations in window
- `--camera [rgb/depth/semantic/main]` - Choose camera type

**Sources:** [README.md:51-59](), [documentation/source/install.rst:42-66]()

---

## CUDA-Accelerated Rendering (Optional)

### Overview and Benefits

By default, MetaDrive transfers rendered images from GPU to CPU as NumPy arrays. The CUDA pipeline keeps images in GPU memory, enabling direct access by PyTorch or TensorFlow. This provides **10x speedup** for image-based RL training.

### Requirements

| Component | Requirement |
|-----------|-------------|
| CUDA Runtime | >= 12.0 |
| Operating System | Linux or Windows |
| OpenGL | >= 4.3 (for compute shader support) |

### Installation Steps

```mermaid
graph TD
    Start["Start"]
    CloneRepo["Clone repository"]
    InstallCUDA["pip install -e .[cuda]"]
    InstallTorch["Install PyTorch with CUDA"]
    InstallCuPy["pip install cupy-cuda11x"]
    InstallCudaPython["conda install -c nvidia cuda-python"]
    Verify["python verify_image_observation.py --cuda"]
    End["CUDA setup complete"]
    
    Start --> CloneRepo
    CloneRepo --> InstallCUDA
    InstallCUDA --> InstallTorch
    InstallTorch --> InstallCuPy
    InstallCuPy --> InstallCudaPython
    InstallCudaPython --> Verify
    Verify --> End
```

**CUDA Setup Flow**

#### Step 1: Install MetaDrive with CUDA extras

```bash
pip install -e .[cuda]
```

This installs CUDA-specific dependencies defined in `setup.py`:
- `cuda-python==12.1.0`
- `PyOpenGL==3.1.6`
- `PyOpenGL-accelerate==3.1.6`
- `pyrr==0.10.3`
- `glfw`

#### Step 2: Install PyTorch with CUDA support

```bash
conda install pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cudatoolkit=11.6 -c pytorch -c conda-forge
```

#### Step 3: Install CuPy

```bash
pip install cupy-cuda11x
```

#### Step 4: Install CUDA Python bindings

```bash
conda install -c nvidia cuda-python
```

#### Step 5: Verify installation

```bash
cd metadrive/examples
python verify_image_observation.py --cuda
```

If no errors appear, the CUDA pipeline is working correctly. Add `--render` to visualize the captured images.

### How CUDA Rendering Works

The CUDA pipeline uses OpenGL-CUDA interoperability to avoid CPU-GPU transfers:

```mermaid
sequenceDiagram
    participant Sim as Simulation Loop
    participant GL as OpenGL Framebuffer
    participant CUDA as CUDA Graphics Resource
    participant CuPy as CuPy Array
    participant RL as RL Algorithm
    
    Sim->>GL: Render scene
    GL->>CUDA: cudaGraphicsGLRegister
    CUDA->>CUDA: cudaGraphicsMapResources
    CUDA->>CuPy: Create view of GPU memory
    CuPy->>RL: Zero-copy access
    RL->>RL: Process on GPU
    CUDA->>CUDA: cudaGraphicsUnmapResources
```

**CUDA Pipeline Data Flow**

The key advantage: images never leave GPU memory, eliminating PCIe bus bottlenecks. For implementation details, see [CUDA Rendering Pipeline](#6.4).

**Sources:** [documentation/source/install.rst:73-112](), [setup.py:61-67]()

---

## Platform-Specific Considerations

### Linux

Linux is the primary development and testing platform. All features are fully supported.

**CI Testing**: The GitHub Actions workflow tests on Ubuntu with Python 3.9 and 3.12 ([.github/workflows/main.yml:84-88]()).

**Headless Testing**: Uses Xvfb (X virtual framebuffer) for offscreen rendering:

```bash
sudo apt-get -y install xvfb
sudo /usr/bin/Xvfb :0 -screen 0 1280x1024x24 &
```

This setup is used in CI for sensor and example tests ([.github/workflows/main.yml:207-210]()).

### Windows

Windows is fully supported with some path handling differences.

**Known Issues:**
- Pygame 1.9.6 may cause issues on some systems; upgrade to pygame>=2.0.0
- PyOpenGL-accelerate compilation may fail with newer Python versions (3.9+); use Python 3.8 for CUDA features if compilation errors occur
- Path style conversion: Windows paths are automatically converted to Unix style for Panda3D ([metadrive/engine/asset_loader.py:52-76]())

**CI Testing**: Windows testing is limited to specific components ([.github/workflows/main.yml:252-273]()).

### macOS

macOS is supported for basic functionality.

**Known Issues:**
- Pygame 1.9.6 causes blank visualization windows on M1 chips; upgrade to pygame==2.0.0
- CUDA features are not available (macOS lacks CUDA support)
- Metal-based rendering works but with reduced performance compared to Linux

**Performance**: MetaDrive can run at 2000+ FPS on MacBook Pro in headless mode.

**Sources:** [documentation/source/install.rst:106-112](), [.github/workflows/main.yml:1-395]()

---

## CI/CD and Testing Infrastructure

The project uses GitHub Actions for continuous integration across multiple test suites:

| Test Suite | Purpose | Python Versions |
|------------|---------|-----------------|
| `code_style` | YAPF formatting check | 3.9, 3.12 |
| `docstring_coverage` | Documentation coverage | 3.9, 3.12 |
| `test_functionality` | Core functionality tests | 3.9, 3.12 |
| `test_environment` | Environment interface tests | 3.9, 3.12 |
| `test_policy` | Policy system tests | 3.9, 3.12 |
| `test_component` | Component tests | 3.9, 3.12 |
| `test_sensor_pipeline` | Sensor and rendering tests | 3.9, 3.12 |
| `test_examples` | Example scripts | 3.9, 3.12 |
| `test_ipynb` | Jupyter notebook tests | 3.9, 3.12 |
| `test_doc_code` | Documentation code blocks | 3.9, 3.12 |
| `test_ros` | ROS2 bridge tests | Ubuntu 22.04, ROS2 Humble |

All tests automatically pull assets using `python -m metadrive.pull_asset` before execution.

**Sources:** [.github/workflows/main.yml:1-395]()

---

## Troubleshooting

### Assets Not Found

**Symptom**: Error about missing `version.txt` or asset files

**Solution**:
1. Manually pull assets: `python -m metadrive.pull_asset --update`
2. Check internet connectivity to GitHub
3. Verify disk space for extraction (~500MB)

### Version Mismatch

**Symptom**: Warning about asset version not matching code version

**Solution**:
```bash
python -m metadrive.pull_asset --update
```

The system checks two conditions ([metadrive/engine/asset_loader.py:93-103]()):
1. Asset version matches code version
2. Grass texture exists (introduced in PR #531)

### Import Errors

**Symptom**: `ModuleNotFoundError` or import failures

**Solutions**:
- Ensure you're not in a directory with `./metadrive` subdirectory
- Reinstall with `pip install -e .`
- Check Python version (>=3.6 required, 3.8+ recommended)

### Blank Pygame Window (macOS M1)

**Symptom**: Pygame window opens but shows nothing

**Solution**:
```bash
pip install pygame==2.0.0
```

### CUDA Compilation Failures (Windows)

**Symptom**: PyOpenGL-accelerate fails to compile

**Solution**: Use Python 3.8 instead of 3.9+ for CUDA features

**Sources:** [documentation/source/install.rst:106-112]()

---

## Next Steps

After successful installation and verification:

1. **Learn the basics**: See [Overview](#1) for MetaDrive's key features and capabilities
2. **Understand the architecture**: Review [Core System Architecture](#3) to understand how components work together
3. **Try examples**: Explore example scripts for single-agent ([Examples and Usage Patterns](#12.1)), multi-agent ([#12.2](#12.2)), and scenario-based ([#12.3](#12.3)) environments
4. **Configure sensors**: For image-based observations, see [Sensors and Observations](#6)
5. **Customize environments**: Learn about [Environment Types](#4) and [Configuration System](#3.3)

**Sources:** [README.md:60-134](), [documentation/source/index.rst:22-49]()

---

