<!-- source: DeepWiki mcp.deepwiki.com · repo vikhyat/moondream · page 7 Development · fetched 2026-11-26 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [moondream/torch/image_crops.py](moondream/torch/image_crops.py)
- [requirements.txt](requirements.txt)
- [tests/test_image_crops.py](tests/test_image_crops.py)

</details>



This page provides essential information for developers who want to contribute to or extend the Moondream project. It covers the development environment setup, code standards, testing frameworks, continuous integration process, and contribution guidelines.

For specific information about finetuning the Moondream model on custom datasets, see page 6.

## Development Environment Setup

### Core Dependencies

The Moondream development environment requires specific versions of PyTorch, Transformers, and image processing libraries. The project uses a carefully managed set of dependencies to ensure compatibility across different systems.

**Development Environment Setup**

```mermaid
graph TD
    subgraph "Moondream Development Setup"
        Clone["`git clone repository`"] --> Python["`Python 3.9-3.12`"]
        Python --> InstallDeps["`pip install -r requirements.txt`"]
        
        InstallDeps --> CoreDeps["`Core Dependencies`"]
        InstallDeps --> EvalDeps["`Evaluation Dependencies`"]
        InstallDeps --> ImageDeps["`Image Processing`"]
        
        CoreDeps --> Torch["`torch==2.5.1`"]
        CoreDeps --> Transformers["`transformers==4.44.0`"]
        CoreDeps --> HfHub["`huggingface-hub==0.24.0`"]
        CoreDeps --> Accelerate["`accelerate==0.32.1`"]
        
        ImageDeps --> Pillow["`Pillow==10.4.0`"]
        ImageDeps --> Pyvips["`pyvips==2.2.3`"]
        ImageDeps --> PyvipsBinary["`pyvips-binary==8.16.0`"]
        
        EvalDeps --> Datasets["`datasets==3.2.0`"]
        EvalDeps --> EditDistance["`editdistance==0.8.1`"]
        
        InstallDeps --> Gradio["`gradio==4.38.1`"]
    end
```

**Setup Steps:**

1. Clone the repository:
   ```bash
   git clone https://github.com/vikhyat/moondream.git
   cd moondream
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Verify installation:
   ```bash
   python -c "import torch; import transformers; print('Setup complete')"
   ```

Sources: [requirements.txt:1-13]()

## Code Standards and Style

Moondream maintains high code quality standards through automated formatting and linting tools. All contributed code must adhere to these standards before being merged.

### Python Code Standards

The project enforces code quality using two primary tools:

| Tool | Purpose | Command |
|------|---------|---------|
| `autoflake` | Remove unused imports | `autoflake -c -r .` |
| `black` | Code formatting | `black --check .` |

**Linting Workflow Process:**

```mermaid
graph TD
    subgraph "Code Quality Pipeline"
        PR["`Pull Request`"] --> Checkout["`actions/checkout@v4`"]
        Checkout --> SetupPython["`setup-python@v4`"]
        SetupPython --> InstallTools["`pip install autoflake black`"]
        
        InstallTools --> AutoflakeCheck["`autoflake -c -r .`"]
        InstallTools --> BlackCheck["`black --check .`"]
        
        AutoflakeCheck --> UnusedImports{"`Unused imports found?`"}
        BlackCheck --> FormatIssues{"`Format issues found?`"}
        
        UnusedImports -->|Yes| FailCI["`CI Failure`"]
        FormatIssues -->|Yes| FailCI
        UnusedImports -->|No| PassCI["`CI Success`"]
        FormatIssues -->|No| PassCI
    end
```

**To check your code locally:**

```bash
# Check for unused imports
autoflake -c -r .

# Check code formatting  
black --check .

# Fix formatting automatically
black .
```

The linting workflow runs on Python 3.12 and triggers on pushes to main and all pull requests.

Sources: [.github/workflows/pylint.yml:1-35]()

## Testing Framework

Moondream uses `pytest` for testing core functionality, particularly focusing on image processing components and model utilities. The testing infrastructure validates critical image cropping and reconstruction algorithms.

**Testing Architecture:**

```mermaid
graph TD
    subgraph "Moondream Testing Infrastructure"
        TestSuite["`pytest Test Suite`"] --> ImageCropTests["`test_image_crops.py`"]
        
        ImageCropTests --> BasicCrop["`test_overlap_crop_basic`"]
        ImageCropTests --> SmallImage["`test_overlap_crop_small_image`"] 
        ImageCropTests --> Reconstruction["`test_reconstruction`"]
        
        BasicCrop --> OverlapCropImage["`overlap_crop_image()`"]
        SmallImage --> OverlapCropImage
        Reconstruction --> OverlapCropImage
        Reconstruction --> ReconstructFromCrops["`reconstruct_from_crops()`"]
        
        OverlapCropImage --> SelectTiling["`select_tiling()`"]
        OverlapCropImage --> VipsProcessing["`pyvips backend`"]
        OverlapCropImage --> PillowFallback["`PIL fallback`"]
    end
```

**Test Coverage:**

| Test Function | Purpose | Key Validations |
|---------------|---------|-----------------|
| `test_overlap_crop_basic` | Standard image cropping | Crop dimensions (378x378), tiling output |
| `test_overlap_crop_small_image` | Small image handling | Proper padding, single tile output |
| `test_reconstruction` | Crop reconstruction | Pattern preservation, seamless stitching |

### Running Tests

**Local Test Execution:**
```bash
# Run all image processing tests
python -m pytest tests/test_image_crops.py -v

# Run specific test
python -m pytest tests/test_image_crops.py::test_reconstruction -v
```

**CI Test Matrix:**
The automated testing runs on Python versions 3.9, 3.10, 3.11, and 3.12 to ensure compatibility across environments.

```mermaid
graph LR
    subgraph "CI Test Matrix"
        Python39["`Python 3.9`"] --> InstallDeps["`Install requirements.txt`"]
        Python310["`Python 3.10`"] --> InstallDeps
        Python311["`Python 3.11`"] --> InstallDeps  
        Python312["`Python 3.12`"] --> InstallDeps
        
        InstallDeps --> RunTests["`pytest tests/test_image_crops.py -v`"]
    end
```

Sources: [tests/test_image_crops.py:1-58](), [.github/workflows/test.yml:1-29]()

## Continuous Integration

Moondream uses GitHub Actions for continuous integration with two primary workflows that automatically run on pull requests and pushes to the main branch.

**CI/CD Pipeline Overview:**

```mermaid
graph TD
    subgraph "Moondream CI/CD Pipeline"
        Event["`Push/PR to main`"] --> LintWorkflow["`Lint Workflow (pylint.yml)`"]
        Event --> TestWorkflow["`Test Workflow (test.yml)`"]
        
        LintWorkflow --> SetupPython312["`setup-python@v4 (3.12)`"]
        SetupPython312 --> InstallLintTools["`pip install autoflake black`"]
        InstallLintTools --> AutoflakeCheck["`autoflake -c -r .`"]
        InstallLintTools --> BlackCheck["`black --check .`"]
        
        TestWorkflow --> TestMatrix["`Python Matrix: 3.9, 3.10, 3.11, 3.12`"]
        TestMatrix --> InstallPytest["`pip install pytest`"]
        InstallPytest --> InstallRequirements["`pip install -r requirements.txt`"]
        InstallRequirements --> RunTests["`pytest tests/test_image_crops.py -v`"]
        
        AutoflakeCheck --> LintSuccess["`Lint Success`"]
        BlackCheck --> LintSuccess
        RunTests --> TestSuccess["`Test Success`"]
        
        LintSuccess --> ReadyForMerge["`Ready for Review/Merge`"]
        TestSuccess --> ReadyForMerge
    end
```

### CI Workflows

**1. Lint Workflow (`pylint.yml`)**
- **Trigger**: Push and PR events on main branch
- **Python Version**: 3.12 only (optimized for speed)
- **Checks**: Code formatting and unused imports
- **Permissions**: Read-only access to repository contents

**2. Test Workflow (`test.yml`)**  
- **Trigger**: Push and PR events on main branch
- **Python Matrix**: 3.9, 3.10, 3.11, 3.12 (comprehensive compatibility)
- **Test Target**: `tests/test_image_crops.py` (core image processing functionality)
- **Dependencies**: Full `requirements.txt` installation

| Workflow | Runtime | Purpose | Python Versions |
|----------|---------|---------|-----------------|
| `pylint.yml` | Fast | Code quality | 3.12 |
| `test.yml` | Comprehensive | Functionality | 3.9-3.12 |

Both workflows must pass for pull requests to be merged, ensuring code quality and functionality across supported Python versions.

Sources: [.github/workflows/pylint.yml:1-35](), [.github/workflows/test.yml:1-29]()
</old_str>

<old_str>
## Contribution Process

Contributing to Moondream follows a standard GitHub workflow with specific requirements for code quality and testing.

**Contribution Workflow:**

```mermaid
graph TD
    subgraph "Moondream Contribution Flow"
        Fork["`Fork Repository`"] --> Clone["`Clone Your Fork`"]
        Clone --> Branch["`Create Feature Branch`"]
        Branch --> Develop["`Make Code Changes`"]
        
        Develop --> LocalTest["`Run Local Tests`"]
        LocalTest --> LocalLint["`Run Linting Tools`"]
        
        LocalTest --> TestImageCrops["`pytest tests/test_image_crops.py -v`"]
        LocalLint --> AutoflakeLocal["`autoflake -c -r .`"]
        LocalLint --> BlackLocal["`black --check .`"]
        
        TestImageCrops --> PR["`Create Pull Request`"]
        AutoflakeLocal --> PR
        BlackLocal --> PR
        
        PR --> CILint["`CI: Lint Workflow`"]
        PR --> CITest["`CI: Test Matrix (Py 3.9-3.12)`"]
        
        CILint --> AllCheckPass{"`All CI Checks Pass?`"}
        CITest --> AllCheckPass
        
        AllCheckPass -->|No| FixIssues["`Fix Issues`"]
        FixIssues --> Develop
        AllCheckPass -->|Yes| Review["`Maintainer Review`"]
        
        Review -->|"Changes Requested"| Develop
        Review -->|"Approved"| Merge["`PR Merged`"]
    end
```

### PR Requirements

**All pull requests must:**

| Requirement | Validation Method | Workflow |
|-------------|-------------------|----------|
| Code formatting | `black --check .` | `pylint.yml` |
| No unused imports | `autoflake -c -r .` | `pylint.yml` |
| Tests pass | `pytest tests/test_image_crops.py -v` | `test.yml` |
| Python compatibility | Matrix testing on 3.9-3.12 | `test.yml` |

**Pre-submission Checklist:**
```bash
# 1. Run tests locally
python -m pytest tests/test_image_crops.py -v

# 2. Check code style
autoflake -c -r .
black --check .

# 3. Fix formatting if needed
black .

# 4. Verify dependencies
pip install -r requirements.txt
```

The automated CI will run the same checks, ensuring consistency between local development and the integration pipeline.

Sources: [.github/workflows/pylint.yml:3-8](), [.github/workflows/test.yml:3-8](), [tests/test_image_crops.py:1-58]()
</old_str>
<new_str>
## Development Utilities and Tools

Moondream includes specialized image processing utilities that are essential for development and testing of the vision components.

### Image Processing Utilities

**Core Image Processing Pipeline:**

```mermaid
graph TD
    subgraph "Image Processing Utilities (moondream/torch/image_crops.py)"
        InputImage["`Input Image (H,W,C)`"] --> SelectTiling["`select_tiling()`"]
        InputImage --> OverlapCrop["`overlap_crop_image()`"]
        
        SelectTiling --> TilingParams["`Calculate h_tiles, w_tiles`"]
        TilingParams --> CropParams["`crop_size, max_crops, overlap_margin`"]
        
        OverlapCrop --> ImageBackend{"`Image Backend Available?`"}
        ImageBackend -->|Yes| PyVips["`pyvips Processing`"]
        ImageBackend -->|No| PillowFallback["`PIL Fallback`"]
        
        PyVips --> CreateCrops["`Generate overlapping crops`"]
        PillowFallback --> CreateCrops
        
        CreateCrops --> CropOutput["`OverlapCropOutput`"]
        CropOutput --> CropsArray["`crops: np.ndarray`"]
        CropOutput --> TilingInfo["`tiling: tuple[int, int]`"]
        
        CropsArray --> Reconstruct["`reconstruct_from_crops()`"]
        TilingInfo --> Reconstruct
        Reconstruct --> ReconstructedImage["`Seamless reconstructed image`"]
    end
```

**Key Utility Functions:**

| Function | Purpose | Input/Output |
|----------|---------|--------------|
| `select_tiling()` | Optimize tile layout | `(height, width, crop_size, max_crops)` → `(h_tiles, w_tiles)` |
| `overlap_crop_image()` | Create overlapping crops | `image, overlap_margin, max_crops` → `OverlapCropOutput` |
| `reconstruct_from_crops()` | Stitch crops back together | `crops, tiling, overlap_margin` → `reconstructed_image` |

**Image Backend Support:**
- **Primary**: `pyvips` for high-performance image processing (`HAS_VIPS = True`)
- **Fallback**: `PIL.Image` when pyvips is unavailable (`HAS_VIPS = False`)

The utilities handle:
- Aspect ratio preservation during tiling
- Seamless overlap management with configurable margins
- Memory-efficient crop generation with pre-allocation
- Cross-platform image processing backend selection

### Dependencies and Backend Selection

**Image Processing Backend Logic:**

```mermaid
graph TD
    subgraph "Backend Selection (image_crops.py:7-14)"
        TryImport["`try: import pyvips`"] --> VipsAvailable{"`Import successful?`"}
        VipsAvailable -->|Yes| SetVipsTrue["`HAS_VIPS = True`"]
        VipsAvailable -->|No| ImportPIL["`from PIL import Image`"]
        ImportPIL --> SetVipsFalse["`HAS_VIPS = False`"]
        
        SetVipsTrue --> VipsResize["`pyvips.Image.resize()`"]
        SetVipsFalse --> PILResize["`Image.resize()`"]
    end
```

This dual-backend approach ensures compatibility across different deployment environments while providing optimal performance when `pyvips` is available.

Sources: [moondream/torch/image_crops.py:1-232](), [requirements.txt:3-5]()

## Contribution Process

Contributing to Moondream follows a standard GitHub workflow. The process is designed to maintain code quality while making it accessible for contributors to participate.

```mermaid
graph TD
    subgraph "Moondream Contribution Flow"
        Fork["Fork Repository"] --> Clone["Clone Your Fork"]
        Clone --> Branch["Create Feature Branch"]
        Branch --> Develop["Make Code Changes"]
        Develop --> Test["Run Local Tests"]
        Test --> Lint["Run Linting Tools"]
        Lint --> PR["Create Pull Request"]
        PR --> CI["Automated CI Checks Run"]
        CI --> Review["Maintainer Review"]
        Review -->|"Changes Requested"| Develop
        Review -->|"Approved"| Merge["PR Merged"]
        Merge --> Release["Included in Next Release"]
    end
```

### Key Steps for Contributors

1. **Fork and Clone**: Fork the Moondream repository and clone it locally
2. **Create Branch**: Create a feature branch for your changes
3. **Develop**: Make your code changes, following project standards
4. **Test Locally**: Run tests to ensure your changes work correctly
5. **Create PR**: Submit a pull request to the main repository
6. **Address Feedback**: Respond to review comments and make requested changes
7. **Merge**: Once approved, your changes will be merged

### PR Requirements

All pull requests must:
- Pass all CI checks
- Include appropriate tests for new functionality
- Follow code style guidelines
- Include clear descriptions of the changes made

Sources: [.github/workflows/pylint.yml:3-7](), [.github/workflows/python-client-tests.yml:3-8](), [.github/workflows/node-client-tests.yml:3-8]()

## Repository Structure

Understanding the repository structure helps developers contribute effectively to the right components.

```mermaid
graph TD
    subgraph "Moondream Repository Structure"
        Root["moondream/"] --> Core["Core Model Files"]
        Root --> Clients["clients/"]
        Root --> Evals["evaluation/"]
        Root --> Demos["demos/"]
        Root --> CI[".github/workflows/"]
        
        Clients --> PyClient["python/"]
        Clients --> NodeClient["node/"]
        
        PyClient --> PySource["moondream/"]
        PyClient --> PyTests["tests/"]
        
        NodeClient --> NodeSource["src/"]
        NodeClient --> NodeTests["src/__tests__/"]
        
        CI --> Lint["pylint.yml"]
        CI --> PyTest["python-client-tests.yml"]
        CI --> NodeTest["node-client-tests.yml"]
    end
```

This structure separates the core model implementation from client libraries and evaluation scripts, allowing for focused development in specific areas.

Sources: [README.md:1-98]()

## Versioning and Release Process

Moondream follows semantic versioning principles for its releases. The release process is managed through the official GitHub repository and distributed through package managers like pip and npm for the client libraries.

### Release Channels

- **Model Releases**: Published on Hugging Face Hub
- **Python Client**: Released via PyPI
- **Node.js Client**: Released via npm

Current releases are documented in the main README, which shows the stable versions available for use.

Sources: [README.md:25-32]()

## Development Resources

- **GitHub Repository**: [https://github.com/vikhyat/moondream](https://github.com/vikhyat/moondream)
- **Website**: [https://moondream.ai/](https://moondream.ai/)
- **Demo**: [https://moondream.ai/playground](https://moondream.ai/playground)

For questions about development, open issues on the GitHub repository or contribute to existing discussions.

Sources: [README.md:1-9]()

---

