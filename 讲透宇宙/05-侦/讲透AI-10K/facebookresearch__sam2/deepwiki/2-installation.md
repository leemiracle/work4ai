<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 2 Installation · fetched 2026-11-19 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [sam2/modeling/sam/transformer.py](sam2/modeling/sam/transformer.py)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and setting up the SAM2 (Segment Anything Model 2) system for image and video segmentation. For information about the general system architecture and components, see [Core Architecture](#3).

## System Requirements

Before installing SAM2, ensure your system meets these requirements:

- **Operating System**: Linux (recommended)
  - If using Windows, it's strongly recommended to use Windows Subsystem for Linux (WSL) with Ubuntu
- **Python**: Version ≥ 3.10
- **PyTorch**: Version ≥ 2.5.1 with matching torchvision
  - Install them together from https://pytorch.org to ensure compatibility
- **CUDA Toolkit**: Version matching your PyTorch CUDA version (typically CUDA 12.1)

Note that older versions of Python or PyTorch may work, but the versions above are strongly recommended to provide all features such as `torch.compile`.

Sources: [INSTALL.md:4-8]()

## Installation Process

```mermaid
flowchart TD
    subgraph "Preparation"
        requirements["System Requirements Check"]
        git["Clone Repository"]
    end
    
    subgraph "Installation Options"
        basicInstall["Basic Installation<br>pip install -e ."]
        notebookInstall["With Notebooks<br>pip install -e .[notebooks]"]
        demoInstall["With Interactive Demo<br>pip install -e .[interactive-demo]"]
        devInstall["With Development Tools<br>pip install -e .[dev]"]
    end
    
    subgraph "CUDA Extension"
        cudaYes["Build CUDA Extension<br>(Default)"]
        cudaNo["Skip CUDA Extension<br>SAM2_BUILD_CUDA=0"]
        buildError["Allow Build Errors<br>(Default)"]
        buildStrict["Raise Build Errors<br>SAM2_BUILD_ALLOW_ERRORS=0"]
    end
    
    subgraph "Verification"
        importTest["Import Test<br>import sam2"]
        modelLoad["Load Model Test"]
    end
    
    requirements --> git
    git --> basicInstall
    git --> notebookInstall
    git --> demoInstall
    git --> devInstall
    
    basicInstall --> cudaYes
    notebookInstall --> cudaYes
    demoInstall --> cudaYes
    devInstall --> cudaYes
    
    basicInstall --> cudaNo
    notebookInstall --> cudaNo
    demoInstall --> cudaNo
    devInstall --> cudaNo
    
    cudaYes --> buildError
    cudaYes --> buildStrict
    
    buildError --> importTest
    buildStrict --> importTest
    cudaNo --> importTest
    
    importTest --> modelLoad
```

Sources: [INSTALL.md:10-20](), [setup.py:24-65]()

## Basic Installation

To install SAM2:

1. Clone the repository:
   ```bash
   git clone https://github.com/facebookresearch/sam2.git
   cd sam2
   ```

2. Install the package with notebook dependencies:
   ```bash
   pip install -e ".[notebooks]"
   ```

The `-e` flag installs the package in development mode, allowing you to modify the code without reinstalling.

Sources: [INSTALL.md:10-13]()

## Installation Options

SAM2 provides several installation options for different use cases:

| Option | Command | Purpose |
|--------|---------|---------|
| Basic | `pip install -e .` | Core functionality only |
| Notebooks | `pip install -e ".[notebooks]"` | Includes dependencies for example notebooks |
| Interactive Demo | `pip install -e ".[interactive-demo]"` | Includes dependencies for the web demo |
| Development | `pip install -e ".[dev]"` | Includes development tools and testing dependencies |

Sources: [setup.py:34-65]()

## CUDA Extension

SAM2 includes a CUDA extension for post-processing operations (removing small holes and sprinkles in output masks). Understanding how this extension works and how to control its installation is important for optimal performance.

```mermaid
flowchart TD
    subgraph "CUDA Extension Building"
        install["Installation Process"]
        envCheck["Check Environment Variables<br>SAM2_BUILD_CUDA<br>SAM2_BUILD_ALLOW_ERRORS"]
        buildAttempt["Attempt to Build Extension<br>sam2/_C.so"]
        
        buildSuccess["Success:<br>Full Functionality"]
        buildFail["Failure:<br>Skip Post-processing"]
        
        rebuildOption["Rebuild Option<br>SAM2_BUILD_ALLOW_ERRORS=0"]
    end
    
    install --> envCheck
    envCheck -->|"SAM2_BUILD_CUDA=1 (default)"| buildAttempt
    envCheck -->|"SAM2_BUILD_CUDA=0"| buildFail
    
    buildAttempt -->|"Success"| buildSuccess
    buildAttempt -->|"Failure + SAM2_BUILD_ALLOW_ERRORS=1 (default)"| buildFail
    buildAttempt -->|"Failure + SAM2_BUILD_ALLOW_ERRORS=0"| errorStop["Stop Installation<br>with Error"]
    
    buildFail -->|"Need Post-processing"| rebuildOption
    rebuildOption --> install
```

Sources: [setup.py:67-153](), [INSTALL.md:15-37]()

### Controlling CUDA Extension Building

You can control the CUDA extension building behavior with environment variables:

- **Skip building the CUDA extension**:
  ```bash
  SAM2_BUILD_CUDA=0 pip install -e ".[notebooks]"
  ```

- **Force building the CUDA extension** (will raise errors if building fails):
  ```bash
  SAM2_BUILD_ALLOW_ERRORS=0 pip install -e ".[notebooks]"
  ```

Note: If the CUDA extension fails to build, you can still use SAM2 for both image and video applications. The post-processing step (removing small holes and sprinkles in the output masks) will be skipped, but this shouldn't affect the results in most cases.

Sources: [INSTALL.md:15-27]()

### Rebuilding the CUDA Extension

If you need to rebuild the CUDA extension after a failed build:

```bash
pip uninstall -y SAM-2 && \
rm -f ./sam2/*.so && \
SAM2_BUILD_ALLOW_ERRORS=0 pip install -v -e ".[notebooks]"
```

Sources: [INSTALL.md:28-33]()

## Dependencies Structure

The following diagram shows the key dependencies required for SAM2 installation:

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        torch["torch>=2.5.1"]
        torchvision["torchvision>=0.20.1"]
        numpy["numpy>=1.24.4"]
        tqdm["tqdm>=4.66.1"]
        hydra["hydra-core>=1.3.2"]
        iopath["iopath>=0.1.10"]
        pillow["pillow>=9.4.0"]
    end
    
    subgraph "Optional Dependencies"
        subgraph "Notebooks [notebooks]"
            matplotlib["matplotlib>=3.9.1"]
            jupyter["jupyter>=1.0.0"]
            opencv1["opencv-python>=4.7.0"]
            decord1["eva-decord>=0.6.1"]
        end
        
        subgraph "Interactive Demo [interactive-demo]"
            flask["Flask>=3.0.3"]
            flaskCors["Flask-Cors>=5.0.0"]
            av["av>=13.0.0"]
            dataclassesJson["dataclasses-json>=0.6.7"]
            decord2["eva-decord>=0.6.1"]
            gunicorn["gunicorn>=23.0.0"]
            imagesize["imagesize>=1.4.1"]
            pycocotools1["pycocotools>=2.0.8"]
            strawberry["strawberry-graphql>=0.243.0"]
        end
        
        subgraph "Development [dev]"
            black["black==24.2.0"]
            usort["usort==1.0.2"]
            ufmt["ufmt==2.0.0b2"]
            fvcore["fvcore>=0.1.5.post20221221"]
            pandas["pandas>=2.2.2"]
            scikitImage["scikit-image>=0.24.0"]
            tensorboard["tensorboard>=2.17.0"]
            pycocotools2["pycocotools>=2.0.8"]
            tensordict["tensordict>=0.6.0"]
            opencv2["opencv-python>=4.7.0"]
            submitit["submitit>=1.5.1"]
        end
    end
    
    sam2["SAM2 Package"] --> Core["Core Dependencies"]
    Core --> torch
    Core --> torchvision
    Core --> numpy
    Core --> tqdm
    Core --> hydra
    Core --> iopath
    Core --> pillow
    
    sam2 -.-> Notebooks["Notebooks [notebooks]"]
    Notebooks --> matplotlib
    Notebooks --> jupyter
    Notebooks --> opencv1
    Notebooks --> decord1
    
    sam2 -.-> Demo["Interactive Demo [interactive-demo]"]
    Demo --> flask
    Demo --> flaskCors
    Demo --> av
    Demo --> dataclassesJson
    Demo --> decord2
    Demo --> gunicorn
    Demo --> imagesize
    Demo --> pycocotools1
    Demo --> strawberry
    
    sam2 -.-> Dev["Development [dev]"]
    Dev --> black
    Dev --> usort
    Dev --> ufmt
    Dev --> fvcore
    Dev --> pandas
    Dev --> scikitImage
    Dev --> tensorboard
    Dev --> pycocotools2
    Dev --> tensordict
    Dev --> opencv2
    Dev --> submitit
```

Sources: [setup.py:24-65]()

## Common Installation Issues

Here are solutions to common installation problems:

### Import Errors

If you encounter `ImportError: cannot import name '_C' from 'sam2'`:
- Run `pip install -e ".[notebooks]"` to install SAM2
- Try `python setup.py build_ext --inplace` to build the extension manually

Sources: [INSTALL.md:43-52]()

### Configuration Errors

For `MissingConfigException: Cannot find primary config 'configs/sam2.1/sam2.1_hiera_l.yaml'`:
- Ensure SAM2 is properly installed
- Add the repository root to your Python path:
  ```bash
  export SAM2_REPO_ROOT=/path/to/sam2
  export PYTHONPATH="${SAM2_REPO_ROOT}:${PYTHONPATH}"
  ```

Sources: [INSTALL.md:53-67]()

### Model Loading Errors

For `RuntimeError: Error(s) in loading state_dict for SAM2Base`:
1. Pull the latest code from the main branch
2. Uninstall any previous SAM2 installations: `pip uninstall -y SAM-2`
3. Reinstall: `pip install -e ".[notebooks]"`

Sources: [INSTALL.md:68-89]()

### CUDA-Related Issues

#### CUDA_HOME Not Set

If installation fails with `CUDA_HOME environment variable is not set`:
1. Install CUDA toolkits matching your PyTorch's CUDA version
2. Set the CUDA_HOME environment variable:
   ```bash
   export CUDA_HOME=/usr/local/cuda  # Change to your CUDA toolkit path
   ```
3. Try adding the `--no-build-isolation` flag to pip:
   ```bash
   pip install --no-build-isolation -e .
   ```

Sources: [INSTALL.md:90-114]()

#### Symbol Errors

For errors like `undefined symbol: _ZN3c1015SmallVectorBaseIjE8grow_podEPKvmm`:
- This usually happens due to mismatched PyTorch or CUDA versions
- Try using a single version of PyTorch and CUDA
- Some users report success with downgrading to PyTorch 2.1.0

Sources: [INSTALL.md:115-127]()

#### CUDA Capability Errors

For `CUDA error: no kernel image is available for execution on the device`:
```bash
export TORCH_CUDA_ARCH_LIST="9.0 8.0 8.6 8.9 7.0 7.2 7.5 6.0"
```
before installation to specify CUDA capabilities matching your GPU.

Sources: [INSTALL.md:128-142]()

#### Kernel Availability Errors

For `RuntimeError: No available kernel. Aborting execution.`:
- Modify `sam2/modeling/sam/transformer.py` to relax the attention kernel setting:
  ```python
  OLD_GPU, USE_FLASH_ATTN, MATH_KERNEL_ON = True, True, True
  ```

Sources: [INSTALL.md:143-159](), [sam2/modeling/sam/transformer.py:152]()

#### Visual Studio Compatibility Errors

On Windows, if you encounter `unsupported Microsoft Visual Studio version!`:
- Add `-allow-unsupported-compiler` to the NVCC arguments in `setup.py`

Sources: [INSTALL.md:160-189]()

## Installation Verification

To verify your SAM2 installation is working properly:

1. Run a simple import test:
   ```python
   import sam2
   print("SAM2 imported successfully")
   ```

2. Try loading a model:
   ```python
   from sam2.build_sam2 import build_sam2
   model = build_sam2(checkpoint="default")
   print("Model loaded successfully")
   ```

If these steps complete without errors, your SAM2 installation is working correctly.

---

