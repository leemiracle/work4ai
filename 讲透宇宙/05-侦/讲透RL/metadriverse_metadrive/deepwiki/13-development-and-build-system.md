<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 13 Development and Build System · fetched 2026-11-13 -->

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [metadrive/engine/asset_loader.py](metadrive/engine/asset_loader.py)
- [metadrive/examples/Basic_MetaDrive_Usages.ipynb](metadrive/examples/Basic_MetaDrive_Usages.ipynb)
- [metadrive/pull_asset.py](metadrive/pull_asset.py)
- [metadrive/version.py](metadrive/version.py)
- [setup.py](setup.py)

</details>



This document describes the build system, testing infrastructure, and CI/CD pipelines for MetaDrive. It covers package configuration, version management, asset handling, automated testing, and the release process for contributors and maintainers.

For information about installation and setup from a user perspective, see [Installation and Setup](#2). For information about the runtime asset loading system, see [Asset Management](#11.1).

## Package Structure and Build Configuration

MetaDrive uses setuptools for package management with a standard Python package structure. The build configuration is defined in [setup.py:1-132]() which orchestrates version management, dependency specification, and package metadata.

### Version Management System

Version synchronization between code and assets is critical for MetaDrive's operation. The system maintains two separate version numbers that must match:

```mermaid
graph TB
    subgraph "Version Sources"
        VersionPy["version.py<br/>VERSION constant"]
        AssetVersionTxt["assets/version.txt<br/>Asset version string"]
    end
    
    subgraph "Build Process"
        SetupPy["setup.py<br/>get_version()"]
        PullAsset["pull_asset.py<br/>ASSET_URL construction"]
    end
    
    subgraph "Runtime Checks"
        AssetLoader["AssetLoader<br/>should_update_asset()"]
        AssetVersionFunc["asset_version()<br/>Read from file"]
    end
    
    subgraph "Release Artifacts"
        PyPI["PyPI Package<br/>version x.y.z"]
        GitHubRelease["GitHub Release<br/>tag: MetaDrive-x.y.z<br/>assets.zip"]
    end
    
    VersionPy --> SetupPy
    VersionPy --> PullAsset
    VersionPy --> AssetLoader
    
    AssetVersionTxt --> AssetVersionFunc
    AssetVersionFunc --> AssetLoader
    
    SetupPy --> PyPI
    PullAsset --> GitHubRelease
    VersionPy --> GitHubRelease
    
    AssetLoader -->|"Mismatch triggers<br/>asset download"| PullAsset
```

**Sources:** [metadrive/version.py:1-19](), [setup.py:11-18](), [metadrive/engine/asset_loader.py:93-104]()

The version workflow operates as follows:

| Component | File | Function | Purpose |
|-----------|------|----------|---------|
| Code Version | `metadrive/version.py` | `VERSION` constant | Defines package version used by setup.py and asset URLs |
| Asset Version | `assets/version.txt` | Read by `asset_version()` | Records the version of downloaded assets |
| Version Check | `AssetLoader` | `should_update_asset()` | Compares code version with asset version at runtime |
| Asset URL | `pull_asset.py` | `ASSET_URL` | Constructs GitHub release URL using VERSION |

The `get_version()` function in [setup.py:11-15]() reads the version by executing `metadrive/version.py` in an isolated context:

```python
def get_version():
    context = {}
    with open('./metadrive/version.py', 'r') as file:
        exec(file.read(), context)
    return context['VERSION']
```

At runtime, [metadrive/version.py:6-18]() validates that asset files exist and match the expected version:

```python
def asset_version():
    root_dir = Path(__file__).parent
    asset_path = root_dir / "assets"
    asset_version_path = asset_path / "version.txt"
    if not asset_version_path.exists():
        raise ValueError("Asset version file does not exist!")
    # Read and return version string
```

**Sources:** [setup.py:11-18](), [metadrive/version.py:1-19](), [metadrive/pull_asset.py:18]()

### Dependency Groups and Platform-Specific Requirements

MetaDrive organizes dependencies into logical groups using setuptools' `extras_require` mechanism. The dependency structure supports different use cases while minimizing required packages for basic installations.

```mermaid
graph LR
    subgraph "Core Dependencies"
        Core["install_requires<br/>Always installed"]
    end
    
    subgraph "Optional Extras"
        CUDA["cuda<br/>GPU rendering"]
        Gym["gym<br/>Legacy API"]
        ROS["ros<br/>ROS bridge"]
        Test["test<br/>Development"]
    end
    
    subgraph "Platform Conditionals"
        Py36["Python 3.6<br/>panda3d==1.10.11"]
        Py37["Python 3.7<br/>panda3d>=1.10.11"]
        Py38["Python 3.8+<br/>panda3d>=1.10.14"]
    end
    
    Core -->|"pip install metadrive-simulator"| Basic[Basic Installation]
    Core --> CUDA
    Core --> Gym
    Core --> ROS
    
    CUDA -->|"pip install metadrive-simulator[cuda]"| CUDAInstall[CUDA-enabled]
    
    Py36 --> Basic
    Py37 --> Basic
    Py38 --> Basic
```

**Sources:** [setup.py:39-93]()

The core dependencies in [setup.py:39-53]() include essential packages for simulation:

| Package | Purpose |
|---------|---------|
| `requests` | HTTP downloads (asset pulling) |
| `matplotlib` | Plotting and visualization |
| `pygame` | 2D top-down rendering |
| `tqdm`, `progressbar` | Download progress tracking |
| `pillow` | Image processing |
| `psutil` | System resource monitoring |
| `shapely` | Geometric operations |
| `filelock` | Concurrent asset download safety |
| `mediapy` | Video export |

The CUDA extra in [setup.py:61-67]() enables GPU-accelerated rendering:

```python
cuda_requirement = [
    "cuda-python==12.1.0",
    "PyOpenGL==3.1.6",
    "PyOpenGL-accelerate==3.1.6",
    "pyrr==0.10.3",
    "glfw",
]
```

Platform-specific requirements in [setup.py:90-92]() ensure compatibility across Python versions:

- **Python 3.6**: Fixed `panda3d==1.10.11` for stability
- **Python 3.7**: Minimum `panda3d>=1.10.11` with flexible upper bound
- **Python 3.8+**: Minimum `panda3d>=1.10.14` with NumPy 1.21.6+ requirement

**Sources:** [setup.py:39-93]()

### Package Manifest and Data Files

The [MANIFEST.in:1-15]() file specifies non-Python files to include in the distribution package. MetaDrive includes several critical data directories:

```
recursive-include metadrive/examples/ *        # Example scripts
recursive-include metadrive/shaders/ *         # GLSL shader files
recursive-include metadrive/render_pipeline/ * # Render pipeline configs
recursive-include metadrive/third_party/simplepbr/shaders/ * # PBR shaders
```

The Windows-specific paths (using backslashes) ensure cross-platform compatibility. The `include_package_data=True` flag in [setup.py:94]() activates manifest processing.

**Sources:** [MANIFEST.in:1-15](), [setup.py:94]()

## Asset Management and Distribution

MetaDrive separates 3D models, textures, and shaders from the code package to reduce package size and enable independent asset updates. Assets are versioned separately and distributed through GitHub Releases.

### Asset Download Workflow

```mermaid
graph TB
    subgraph "User Actions"
        Install["pip install<br/>metadrive-simulator"]
        RunCode["Import MetaDrive<br/>env = MetaDriveEnv()"]
        ManualPull["python -m metadrive.pull_asset"]
    end
    
    subgraph "Version Check"
        CheckExists["Check assets/<br/>version.txt exists"]
        CompareVersion["Compare VERSION<br/>vs asset_version()"]
        CheckGrass["Check grass1/<br/>texture exists"]
    end
    
    subgraph "Download Process"
        AcquireLock["Acquire assets.lock<br/>filelock.FileLock"]
        Download["Download assets.zip<br/>from GitHub Release"]
        Extract["Extract to<br/>temp_assets/"]
        Move["Move to assets/"]
    end
    
    subgraph "Concurrent Safety"
        Locked["Lock held by<br/>another process"]
        Wait["Wait for<br/>version.txt"]
    end
    
    Install --> ManualPull
    RunCode --> CheckExists
    ManualPull --> CheckExists
    
    CheckExists -->|"Missing"| AcquireLock
    CheckExists -->|"Exists"| CompareVersion
    
    CompareVersion -->|"Mismatch"| CheckGrass
    CheckGrass -->|"Missing"| AcquireLock
    
    AcquireLock -->|"Success"| Download
    AcquireLock -->|"Timeout"| Locked
    
    Locked --> Wait
    Wait --> CheckExists
    
    Download --> Extract
    Extract --> Move
```

**Sources:** [metadrive/pull_asset.py:56-119](), [metadrive/engine/asset_loader.py:93-104]()

The asset pulling process in [metadrive/pull_asset.py:56-119]() implements several safety mechanisms:

**Concurrent Download Protection**: [metadrive/pull_asset.py:73-100]() uses `filelock.FileLock` with 1-second timeout to prevent multiple processes from downloading simultaneously:

```python
lock = filelock.FileLock(lock_path, timeout=1)
try:
    with lock:
        # Download and extract assets
        urllib.request.urlretrieve(ASSET_URL, zip_path, *extra_arg)
        shutil.unpack_archive(filename=zip_path, extract_dir=temp_assets_folder)
except Timeout:
    # Wait for another process to finish
    wait_asset_lock()
```

**Atomic Extraction**: Assets are extracted to a temporary directory first, then moved atomically to prevent incomplete asset states.

**Version Validation**: [metadrive/pull_asset.py:113-118]() verifies the asset folder and version file exist after extraction.

The asset URL in [metadrive/pull_asset.py:18]() follows the pattern:
```
https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{VERSION}/assets.zip
```

**Sources:** [metadrive/pull_asset.py:1-126]()

### Runtime Asset Version Checking

The `AssetLoader` class in [metadrive/engine/asset_loader.py:93-103]() performs runtime validation:

```python
@classmethod
def should_update_asset(cls):
    """Return should pull the asset or not."""
    asset_version_match = asset_version() == VERSION
    
    # Check for missing assets from newer releases
    grass_texture_exists = os.path.exists(
        AssetLoader.file_path("textures", "grass1", "GroundGrassGreen002_COL_1K.jpg", unix_style=False)
    )
    
    return (not asset_version_match) or (not grass_texture_exists)
```

This check handles two cases:
1. **Version mismatch**: Asset version doesn't match code version
2. **Missing assets**: New assets added in releases (e.g., PR #531 introduced grass textures)

**Sources:** [metadrive/engine/asset_loader.py:93-104](), [metadrive/pull_asset.py:56-119]()

## Testing Infrastructure

MetaDrive employs a comprehensive testing strategy with multiple test suites organized by component and executed via GitHub Actions CI/CD.

### Test Organization and Structure

The test suite is organized into logical groups under `metadrive/tests/`:

```mermaid
graph TB
    subgraph "Test Categories"
        Functionality["test_functionality<br/>Core systems"]
        Environment["test_env<br/>Environment API"]
        Policy["test_policy<br/>Control policies"]
        Component["test_component<br/>Individual components"]
        Export["test_export_record_scenario<br/>Scenario export/import"]
        Sensors["test_sensors<br/>Camera and rendering"]
        Examples["test_examples<br/>Example scripts"]
        IPython["test_ipynb<br/>Jupyter notebooks"]
        DocCode["Documentation code<br/>documentation/source"]
    end
    
    subgraph "Test Requirements"
        BasicDeps["Basic:<br/>pytest, pytest-cov"]
        OpenGL["OpenGL:<br/>xvfb on Linux"]
        Media["Media:<br/>mediapy, ffmpeg"]
        Notebook["Notebook:<br/>nbmake, pytest-xdist"]
    end
    
    Functionality --> BasicDeps
    Environment --> BasicDeps
    Policy --> BasicDeps
    Component --> BasicDeps
    Export --> BasicDeps
    
    Sensors --> BasicDeps
    Sensors --> OpenGL
    
    Examples --> BasicDeps
    Examples --> OpenGL
    Examples --> Media
    
    IPython --> OpenGL
    IPython --> Notebook
    
    DocCode --> OpenGL
    DocCode --> Media
    DocCode --> Notebook
```

**Sources:** [.github/workflows/main.yml:80-349]()

Each test job follows a standard pattern in the CI workflow:

1. **Environment Setup**: Python 3.9 or 3.12 installation
2. **Dependency Installation**: Core packages + test extras
3. **Asset Download**: `python -m metadrive.pull_asset`
4. **Test Execution**: pytest with coverage reporting

**Sources:** [.github/workflows/main.yml:86-101]()

### CI/CD Pipeline Architecture

The GitHub Actions workflow in [.github/workflows/main.yml:1-395]() implements a comprehensive test matrix:

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PullRequest["Pull request to main"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Code Quality"
        CodeStyle["code_style<br/>Python 3.9, 3.12<br/>yapf format check"]
        Docstring["docstring_coverage<br/>Python 3.9, 3.12<br/>Coverage non-decreasing"]
    end
    
    subgraph "Functionality Tests"
        TestFunc["test_functionality<br/>Python 3.9, 3.12"]
        TestEnv["test_environment<br/>Python 3.9, 3.12"]
        TestPolicy["test_policy<br/>Python 3.9, 3.12"]
        TestComponent["test_component<br/>Python 3.9, 3.12"]
        TestExport["test_export_record_scenario<br/>Python 3.9, 3.12"]
    end
    
    subgraph "Rendering Tests"
        TestSensors["test_sensor_pipeline<br/>Python 3.9, 3.12<br/>xvfb required"]
        TestExamples["test_examples<br/>Python 3.9, 3.12<br/>xvfb + ffmpeg"]
        TestIPython["test_ipynb<br/>Python 3.9, 3.12<br/>xvfb + nbmake"]
        TestDoc["test_doc_code<br/>Python 3.9, 3.12<br/>xvfb + ffmpeg"]
    end
    
    subgraph "Platform Tests"
        TestWindows["test_policy_windows<br/>Windows<br/>Python 3.9, 3.12"]
        TestROS["test_ros<br/>Ubuntu 22.04<br/>ROS2 Humble"]
    end
    
    subgraph "External Integration"
        ScenarioNet["scenarionet_test<br/>Trigger metadriverse/scenarionet<br/>repository dispatch"]
    end
    
    PushMain --> CodeStyle
    PushMain --> ScenarioNet
    PullRequest --> CodeStyle
    PullRequest --> Docstring
    Manual --> CodeStyle
    
    CodeStyle --> TestFunc
    CodeStyle --> TestEnv
    CodeStyle --> TestPolicy
    CodeStyle --> TestComponent
    CodeStyle --> TestExport
    
    TestFunc --> TestSensors
    TestSensors --> TestExamples
    TestExamples --> TestIPython
    TestIPython --> TestDoc
    
    TestPolicy --> TestWindows
    TestExamples --> TestROS
```

**Sources:** [.github/workflows/main.yml:1-395]()

### Key Testing Jobs

**Code Style Enforcement** [.github/workflows/main.yml:14-28]():
```yaml
- name: Check code style
  run: |
    pip install "yapf==0.30.0"
    bash format.sh --test
```

**Docstring Coverage Check** [.github/workflows/main.yml:41-78]():
- Measures docstring coverage before and after PR
- Fails if coverage decreases
- Uses `docstr-coverage` tool
- Checkout both PR branch and main for comparison

**Headless Rendering Setup** [.github/workflows/main.yml:207-210]():
```yaml
- name: Prepare OpenGL
  run: |
    sudo apt-get -y install xvfb
    sudo /usr/bin/Xvfb :0 -screen 0 1280x1024x24 &
```

Xvfb (X virtual framebuffer) enables OpenGL rendering without physical display hardware, critical for testing camera systems and rendering pipelines.

**ROS Integration Testing** [.github/workflows/main.yml:350-387]():
- Ubuntu 22.04 with ROS2 Humble
- Builds MetaDrive ROS bridge packages with `colcon`
- Launches ROS2 nodes and tests socket server communication
- Located in `bridges/ros_bridge/` directory

**ScenarioNet Coordination** [.github/workflows/main.yml:30-39]():
```yaml
- name: Repository Dispatch
  uses: peter-evans/repository-dispatch@v1
  with:
    token: ${{ secrets.APP_REPO_TOKEN }}
    repository: metadriverse/scenarionet
    event-type: metadrive-update
```

When changes are pushed to main, this triggers CI tests in the dependent ScenarioNet repository to ensure compatibility.

**Sources:** [.github/workflows/main.yml:14-387]()

### Test Execution Patterns

Standard test job structure [.github/workflows/main.yml:91-101]():

```yaml
- name: Blackbox tests
  run: |
    pip install cython
    pip install numpy
    pip install -e .
    python -m metadrive.pull_asset
    pip install pytest
    pip install pytest-cov
    
    cd metadrive/
    pytest --cov=./ --cov-config=.coveragerc --cov-report=xml -sv tests/test_functionality
```

Key aspects:
- **Editable install**: `pip install -e .` for development mode
- **Asset download**: Always run `pull_asset` before tests
- **Coverage reporting**: Uses `.coveragerc` configuration
- **Verbose output**: `-sv` flags for detailed test output

**Sources:** [.github/workflows/main.yml:91-101]()

## Release and Publishing Workflow

The release process for MetaDrive involves coordinated publishing to PyPI and GitHub Releases with synchronized versions between code and assets.

### Release Procedure

The publishing workflow is documented in [setup.py:100-131]() as a step-by-step guide:

```mermaid
graph TD
    Start["Start Release"] --> Branch["Create branch:<br/>releases/x.y.z"]
    
    Branch --> UpdateVersion["Update VERSION in<br/>metadrive/version.py"]
    UpdateVersion --> UpdateAssetVersion["Update version in<br/>metadrive/assets/version.txt"]
    UpdateAssetVersion --> CompressAssets["Compress assets:<br/>zip -r assets.zip assets"]
    
    CompressAssets --> Commit["Commit changes<br/>Push branch"]
    Commit --> CleanBuild["Clean build artifacts:<br/>rm -rf dist/ build/<br/>*.egg-info/"]
    
    CleanBuild --> BuildWheel["Build wheel:<br/>python setup.py<br/>sdist bdist_wheel"]
    BuildWheel --> UploadPyPI["Upload to PyPI:<br/>twine upload dist/*"]
    
    UploadPyPI --> DraftRelease["Draft GitHub Release<br/>- Tag: MetaDrive-x.y.z<br/>- Target: main<br/>- Upload assets.zip<br/>- Upload .whl files"]
    
    DraftRelease --> PublishRelease["Publish Release"]
    PublishRelease --> MergeBranch["Merge releases/x.y.z<br/>into main"]
    
    MergeBranch --> End["Release Complete"]
```

**Sources:** [setup.py:100-131]()

### Detailed Release Steps

The release process ensures synchronization between multiple artifacts:

**Step 0-1: Version Management** [setup.py:103-106]()
```
0. Checkout a new branch from main called releases/x.y.z
1. Rename VERSION in metadrive/version.py to x.y.z
```

**Step 2: Asset Preparation** [setup.py:107]()
```
2. Revise the version in metadrive/assets/version.txt to x.y.z, and compress the folder:
   zip -r assets.zip assets
```

This creates the `assets.zip` that will be uploaded to GitHub Releases. The zip structure must place files directly in an `assets/` directory when extracted (not `assets/assets/`).

**Step 3-4: Commit and Clean** [setup.py:109-112]()
```
3. Commit changes and push this branch to remote

4. Remove old files to get a clean wheel:
   rm -rf dist/ build/ documentation/build/ metadrive_simulator.egg-info/ docs/build/
```

**Step 5-6: Build and Publish** [setup.py:114-118]()
```
5. Get wheel:
   python setup.py sdist bdist_wheel

6. Upload to production channel:
   twine upload dist/*
```

This produces a platform-independent wheel (`py3-none-any.wheel`) since no compiled extensions are included.

**Step 7-9: GitHub Release and Merge** [setup.py:120-129]()
```
7. Draft a release on github with new version number.
   - Create new tag
   - Set target to main
   - Upload assets.zip and the generated .whl files to the release

8. Publish the release

9. Merge this branch into main
```

**Critical Note** [setup.py:129](): The assets.zip structure must ensure `unzip assets.zip` generates an `assets/` folder, not loose files. This prevents path resolution issues when users download assets.

**Sources:** [setup.py:100-131]()

### Build Configuration Details

The setuptools configuration in [setup.py:77-98]() specifies:

```python
setup(
    name="metadrive-simulator",
    version=VERSION,
    description="An open-ended driving simulator with infinite scenes",
    url="https://github.com/metadriverse/metadrive",
    author="MetaDrive Team",
    author_email="quanyili0057@gmail.com, pzh@cs.ucla.edu",
    packages=packages,
    install_requires=install_requires,
    extras_require={...},
    include_package_data=True,
    license="Apache 2.0",
    long_description=long_description,
    long_description_content_type='text/markdown',
)
```

Key configuration aspects:
- **Package name**: `metadrive-simulator` (PyPI identifier)
- **Package discovery**: `find_namespace_packages()` excludes docs and build directories
- **Data files**: `include_package_data=True` activates MANIFEST.in
- **Long description**: README.md content for PyPI page

**Sources:** [setup.py:77-98](), [setup.py:29-34]()

### Ignored Files and Build Artifacts

The [.gitignore:1-60]() file specifies build artifacts and temporary files excluded from version control:

**Build Directories**:
```
/build/
/dist/
*.egg-info
/documentation/build/
```

**Asset Files**:
```
**/assets.zip
**/**.zip.lock
**/assets/
```

Assets are excluded from git because they are distributed separately through GitHub Releases. The `.lock` files from the filelock mechanism are also excluded.

**Test Artifacts**:
```
**/test_export/
**/test_export_record_scenario/
**/tests/**/*.jpg
**/tests/**/*.png
**/**.mp4
```

Test outputs including exported scenarios, rendered images, and videos are regenerated during test runs.

**ROS Bridge Build**:
```
/bridges/ros_bridge/build
/bridges/ros_bridge/install
/bridges/ros_bridge/log
```

ROS2 `colcon build` outputs are excluded as they are platform-specific.

**Sources:** [.gitignore:1-60]()

## Development Workflow Summary

For contributors working on MetaDrive, the typical development workflow involves:

| Phase | Actions | Key Files |
|-------|---------|-----------|
| **Setup** | Clone repo, `pip install -e .`, run `pull_asset.py` | `setup.py`, `pull_asset.py` |
| **Development** | Make changes, run local tests with pytest | `metadrive/tests/*` |
| **Quality Checks** | Run `bash format.sh` for code style | `.github/workflows/main.yml` |
| **Testing** | Push to PR triggers CI, check all test jobs pass | `.github/workflows/main.yml` |
| **Asset Updates** | Update `assets/version.txt`, create new `assets.zip` | `version.py`, GitHub Releases |
| **Release** | Follow release procedure, publish to PyPI and GitHub | `setup.py` comments |

The CI/CD system ensures code quality and functionality across Python versions (3.9, 3.12) and platforms (Linux, Windows), with specialized tests for rendering, ROS integration, and external dependencies like ScenarioNet.

**Sources:** [setup.py:100-131](), [.github/workflows/main.yml:1-395](), [metadrive/pull_asset.py:1-126]()

---

