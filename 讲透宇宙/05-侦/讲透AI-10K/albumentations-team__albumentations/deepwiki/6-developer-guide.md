<!-- source: DeepWiki mcp.deepwiki.com · repo albumentations-team/albumentations · page 6 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [tools/check_albucore_version.py](tools/check_albucore_version.py)
- [tools/check_defaults.py](tools/check_defaults.py)
- [tools/check_docstrings.py](tools/check_docstrings.py)
- [tools/check_naming_conflicts.py](tools/check_naming_conflicts.py)
- [tools/make_transforms_docs.py](tools/make_transforms_docs.py)

</details>



This guide provides essential information for developers contributing to Albumentations. It covers development environment setup, testing practices, code quality enforcement tools, and release processes. The guide assumes familiarity with Python development and Git workflows.

For user documentation, refer to [Introduction to Albumentations](#1). For transform implementation details, see [Transforms](#3). For core architecture concepts, see [Core Architecture](#2).

## Development Setup

### Prerequisites

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.9 | Core runtime |
| Git | Any recent | Version control |
| pip | 20.0+ | Package management |

### Installation Steps

1. **Fork and clone the repository**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/albumentations.git
   cd albumentations
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install package in editable mode**:
   ```bash
   pip install -e .
   ```

4. **Install development dependencies**:
   ```bash
   pip install -r requirements-dev.txt
   ```

The development dependencies include:
- `pytest>=8.3.3`: Test framework
- `pytest_cov>=5.0.0`: Coverage reporting
- `pytest_mock>=3.14.0`: Mocking utilities
- `pre_commit>=3.5.0`: Git hook framework
- `torch>=2.3.1`, `torchvision>=0.18.1`: PyTorch integration testing
- `scikit-image`, `scikit-learn`: Additional testing utilities
- `deepdiff>=8.0.1`: Deep comparison for tests
- Type checking tools: `types-PyYAML`, `types-setuptools`

Sources: [requirements-dev.txt:1-16]()

### Pre-commit Hook Configuration

Pre-commit hooks enforce code quality standards before commits. Install them with:

```bash
pre-commit install
```

The hooks run automatically on `git commit`. To run manually on all files:

```bash
pre-commit run --all-files
```

**Pre-commit Hook Stages**:

```mermaid
graph TB
    subgraph "File Checks"
        A["check-added-large-files"]
        B["check-ast"]
        C["check-json/toml/xml"]
        D["detect-private-key"]
        E["trailing-whitespace"]
        F["end-of-file-fixer"]
    end
    
    subgraph "Code Quality"
        G["ruff (lint & format)"]
        H["mypy (type check)"]
        I["codespell"]
        J["markdownlint"]
    end
    
    subgraph "Custom Validators"
        K["check-docstrings"]
        L["check-naming-conflicts"]
        M["check-albucore-version"]
        N["check-example-docstrings"]
        O["check-no-defaults-in-schemas"]
    end
    
    P["Git Commit"] --> A & B & C & D & E & F
    P --> G & H & I & J
    P --> K & L & M & N & O
    
    A & B & C & D & E & F --> Q["Commit Allowed"]
    G & H & I & J --> Q
    K & L & M & N & O --> Q
```

Sources: [.pre-commit-config.yaml:13-114]()

### Tool Configuration in pyproject.toml

The [pyproject.toml:1-302]() file centralizes tool configurations:

**Ruff Configuration** (lines 151-235):
- Line length: 120 characters
- Target: Python 3.9+
- Linting: Select ALL rules, ignore specific codes (see file for list)
- Formatting: Double quotes, space indentation, auto line endings

**Mypy Configuration** (lines 247-261):
- Python version: 3.9
- Pydantic plugin enabled for schema validation
- Strict mode: `disallow_untyped_defs = true`
- Type checking for all function definitions

**Pydocstyle Configuration** (lines 263-273):
- Convention: Google style
- Magic methods ignored
- Explicit preview rules enabled

**Build System** (lines 1-4):
- Backend: `setuptools.build_meta`
- Requires: `setuptools>=45`, `wheel`

Sources: [pyproject.toml:1-302]()

### CI/CD Pipeline

GitHub Actions runs three parallel job streams on every pull request:

```mermaid
graph TB
    PR["Pull Request"]
    
    subgraph "test_and_lint"
        T1["Ubuntu Python 3.9/3.10/3.11/3.12/3.13"]
        T2["macOS Python 3.11"]
        T3["Windows Python 3.11"]
        T1 & T2 & T3 --> T4["pytest execution"]
        T4 --> T5["Coverage report"]
    end
    
    subgraph "check_code_formatting_types"
        F1["pre-commit run --all-files"]
        F2["custom tool checks"]
    end
    
    subgraph "check_transforms_docs"
        D1["make_transforms_docs.py check"]
        D2["Verify README sync"]
    end
    
    PR --> T1 & T2 & T3
    PR --> F1 & F2
    PR --> D1 & D2
    
    T5 & F2 & D2 --> MERGE["Ready for Merge"]
```

**Matrix Testing Strategy**:
- Linux: All Python versions (3.9-3.13)
- macOS/Windows: Python 3.11 only (for CI time optimization)
- PyTorch: Installed conditionally (CPU version on Linux/Windows)

The CI configuration is defined in [.github/workflows/ci.yml]() and validates:
1. All tests pass across platforms
2. Code formatting meets standards
3. Type hints are correct
4. Documentation is synchronized

Sources: [.pre-commit-config.yaml:1-115](), [pyproject.toml:1-302]()

### Dependency Management and OpenCV Selection

The `setup.py` file implements intelligent OpenCV package selection to avoid version conflicts. When installing Albumentations, it automatically detects existing OpenCV installations and selects compatible packages.

**OpenCV Selection Logic**:
1. Checks if `opencv-python`, `opencv-contrib-python`, `opencv-python-headless`, or `opencv-contrib-python-headless` is already installed
2. If found, skips OpenCV in requirements (assumes user's version is compatible)
3. If not found, installs `opencv-python-headless>=4.9.0` by default

**Core Dependencies** (from `setup.py`):
```python
INSTALL_REQUIRES = [
    "numpy>=1.24.4",
    "scipy>=1.10.0", 
    "PyYAML",
    "typing-extensions>=4.9.0; python_version<'3.10'",
    "pydantic>=2.9.2",
    "albucore==0.0.24",  # Pinned to exact version
    "eval-type-backport; python_version<'3.10'",
]
```

The `albucore` dependency is pinned to an exact version (`==0.0.24`) to ensure compatibility with core functional implementations. This is enforced by [tools/check_albucore_version.py:1-28](), which validates the exact version syntax in CI.

Sources: [pyproject.toml:127-131](), [tools/check_albucore_version.py:1-28]()

## Testing Framework

### Test Suite Organization

The test suite is organized into focused modules, each validating specific aspects of the library:

| Test Module | Purpose | Key Areas |
|------------|---------|-----------|
| `test_transforms.py` | Transform behavior validation | Shape preservation, target consistency, probability handling |
| `test_functional.py` | Functional layer correctness | Low-level operations, edge cases, dtype compatibility |
| `test_augmentations.py` | High-level augmentation patterns | Pipeline composition, multi-target scenarios |
| `test_serialization.py` | Serialization system | `to_dict`/`from_dict`, `save`/`load`, replay functionality |
| `test_targets.py` | Target system validation | `_targets` declarations, docstring consistency |
| `test_bbox.py` | Bounding box processing | Format conversions, filtering, normalization |

**Test Execution**:
```bash
# Run all tests
pytest

# Run specific module
pytest tests/test_transforms.py

# Run with coverage
pytest --cov=albumentations --cov-report=html

# Run specific test
pytest tests/test_transforms.py::test_transform_name
```

Sources: [requirements-dev.txt:4-6]()

### Parametrized Testing Patterns

Albumentations uses pytest's parametrization extensively to test transforms across multiple configurations:

```mermaid
graph TB
    subgraph "Test Parameters"
        A["@pytest.mark.parametrize"]
        A --> B["Input dtypes<br/>(uint8, float32, float64)"]
        A --> C["Image shapes<br/>(H, W, C) combinations"]
        A --> D["Target types<br/>(image, mask, bbox, keypoint)"]
        A --> E["Transform parameters<br/>(ranges, modes, flags)"]
    end
    
    subgraph "Validation Layers"
        B & C & D & E --> F["Output dtype validation"]
        B & C & D & E --> G["Output shape validation"]
        B & C & D & E --> H["Value range validation"]
        B & C & D & E --> I["Target consistency validation"]
    end
    
    F & G & H & I --> J["Test Pass/Fail"]
```

**Example Parametrization Pattern**:
```python
@pytest.mark.parametrize("dtype", [np.uint8, np.float32])
@pytest.mark.parametrize("image_shape", [(100, 100, 3), (50, 50, 1)])
def test_transform(dtype, image_shape):
    image = np.random.randint(0, 256, image_shape).astype(dtype)
    transform = A.SomeTransform(p=1.0)
    result = transform(image=image)
    
    assert result["image"].dtype == dtype
    assert result["image"].shape == image_shape
```

### Test Fixtures

Common test fixtures provide reusable test data and utilities:

**Data Type Fixtures**:
- `UINT8_IMAGES`: Standard uint8 test images (various shapes, channel counts)
- `FLOAT_IMAGES`: Float32/float64 test images (normalized [0,1] range)
- `SQUARE_FLOAT_IMAGE`: Standard square float image for geometric tests

**Shape Fixtures**:
- Single-channel images: `(H, W, 1)`
- RGB images: `(H, W, 3)`
- Multi-channel images: `(H, W, N)` where N > 3
- 3D volumes: `(D, H, W, C)`

**Target Fixtures**:
- `bboxes`: Normalized bounding boxes in various formats
- `keypoints`: Keypoint arrays with different attribute counts
- `masks`: Binary and multi-class segmentation masks

### Dtype and Shape Validation Strategy

Every transform test must validate:

1. **Dtype Preservation**: Output dtype matches input dtype unless explicitly documented
   ```python
   assert output_image.dtype == input_image.dtype
   ```

2. **Shape Consistency**: 
   - ImageOnlyTransform: `output_shape == input_shape` (for non-geometric transforms)
   - DualTransform: Geometric transforms may change shape, but consistency across targets
   ```python
   assert output_image.shape == expected_shape
   assert output_mask.shape[:2] == output_image.shape[:2]  # Spatial dims match
   ```

3. **Value Range Validation**:
   - uint8: `[0, 255]`
   - float32/float64: Typically `[0, 1]` (unless transform explicitly modifies range)
   ```python
   if dtype == np.uint8:
       assert output.min() >= 0 and output.max() <= 255
   elif dtype in (np.float32, np.float64):
       assert output.min() >= 0 and output.max() <= 1
   ```

4. **Target Coordination**: For DualTransform, verify geometric consistency
   ```python
   # After transform, bboxes should still correspond to objects in image/mask
   for bbox in output_bboxes:
       x_min, y_min, x_max, y_max = bbox[:4]
       # Validate bbox is within image bounds
       assert 0 <= x_min < x_max <= 1
       assert 0 <= y_min < y_max <= 1
   ```

### Coverage Requirements

Code coverage is tracked via `pytest-cov`. Key metrics:

- **Minimum Coverage**: Target 90%+ for new code
- **Critical Paths**: 100% coverage for core composition and target processing
- **Edge Cases**: Explicit tests for boundary conditions (empty inputs, extreme values)

**Generate Coverage Report**:
```bash
pytest --cov=albumentations --cov-report=html --cov-report=term
# Open htmlcov/index.html to view detailed coverage
```

Sources: [requirements-dev.txt:4-6]()

## Code Quality and Tools

### Automated Documentation Generation

The `make_transforms_docs.py` tool generates synchronized documentation for all transforms in the library.

**Tool Architecture**:

```mermaid
graph TB
    subgraph "Source Analysis"
        A["inspect.getmembers(albumentations)"]
        A --> B["Filter ImageOnlyTransform"]
        A --> C["Filter DualTransform"]
        A --> D["Filter Transform3D"]
        B --> E["get_image_only_transforms_info()"]
        C --> F["get_dual_transforms_info()"]
        D --> G["get_3d_transforms_info()"]
    end
    
    subgraph "Documentation Generation"
        E --> H["make_transforms_targets_links()"]
        F --> I["make_transforms_targets_table()"]
        G --> J["make_transforms_targets_table()"]
        H --> K["Pixel-level transforms list"]
        I --> L["Spatial-level transforms table"]
        J --> M["3D transforms table"]
    end
    
    subgraph "Validation"
        N["README.md sections"]
        K & L & M --> O["check_docs()"]
        N --> O
        O --> P["Validate sync"]
        P --> Q["CI Pass/Fail"]
    end
```

**Usage**:
```bash
# Generate new documentation tables
python -m tools.make_transforms_docs make

# Check if README is synchronized (used in CI)
python -m tools.make_transforms_docs check README.md
```

**Key Functions**:
- `get_image_only_transforms_info()` [tools/make_transforms_docs.py:55-68](): Extracts all `ImageOnlyTransform` subclasses
- `get_dual_transforms_info()` [tools/make_transforms_docs.py:71-85](): Extracts all `DualTransform` subclasses with target info
- `get_3d_transforms_info()` [tools/make_transforms_docs.py:88-102](): Extracts all `Transform3D` subclasses
- `is_deprecated()` [tools/make_transforms_docs.py:41-52](): Filters out deprecated transforms
- `check_docs()` [tools/make_transforms_docs.py:136-216](): Validates README sections match generated docs

The tool ignores base classes (`BasicTransform`, `DualTransform`, `ImageOnlyTransform`, `Transform3D`) and deprecated transforms (those with "deprecated" in their main docstring section before "Args:").

Sources: [tools/make_transforms_docs.py:1-264]()

### Dependency Version Validation

The `check_albucore_version.py` tool enforces exact version pinning for the critical `albucore` dependency.

**Validation Logic**:
```mermaid
graph LR
    A["setup.py"] --> B["Read file content"]
    B --> C["Search for albucore in INSTALL_REQUIRES"]
    C --> D{"Found?"}
    D -->|No| E["Error: albucore not found"]
    D -->|Yes| F["Extract version string"]
    F --> G{"Exact version (==)?"}
    G -->|No| H["Error: Must use == operator"]
    G -->|Yes| I["Success"]
```

**Implementation** [tools/check_albucore_version.py:8-23]():
```python
def check_albucore_version(filename: str) -> int:
    # Search for albucore requirement
    match = re.search(r'("albucore[^"]*")', content)
    
    # Validate exact version syntax: "albucore==X.Y.Z"
    if not re.match(r'"albucore==\d+\.\d+\.\d+"', albucore_req):
        return 1  # Error
    return 0  # Success
```

This ensures `albucore` (the low-level functional operations library) is pinned to prevent breaking changes from affecting Albumentations.

Sources: [tools/check_albucore_version.py:1-28]()

### Apply Method Validation

The `check_defaults.py` tool prevents default arguments in `apply*` methods, which could cause inconsistent behavior.

**Validation Process**:
```mermaid
graph TB
    A["Scan all classes in albumentations"]
    A --> B["Filter BasicTransform subclasses"]
    B --> C["For each class"]
    C --> D["Inspect all methods"]
    D --> E{"Method name starts with 'apply'?"}
    E -->|No| D
    E -->|Yes| F["Check parameters"]
    F --> G{"Has default arguments?"}
    G -->|Yes| H["Record issue"]
    G -->|No| D
    H --> I["All classes checked?"]
    I -->|No| C
    I -->|Yes| J{"Any issues found?"}
    J -->|Yes| K["Exit with error"]
    J -->|No| L["Success"]
```

**Checked Methods**:
- `apply()`
- `apply_to_mask()`
- `apply_to_bboxes()`
- `apply_to_keypoints()`
- `apply_to_volume()`
- `apply_to_mask3d()`

**Why This Matters**: Default arguments in apply methods could lead to parameters not being explicitly passed through the pipeline, causing transforms to behave differently than their declared parameters suggest.

Sources: [tools/check_defaults.py:1-44]()

### Docstring Validation

The `check_docstrings.py` tool enforces Google-style docstring conventions.

**Validation Rule** [tools/check_docstrings.py:8-18]():
- Scans all docstrings (triple-quoted strings) in Python files
- Detects sequences of 3+ dashes (`---`, `----`, etc.)
- These sequences are forbidden in Google-style docstrings
- Google style uses section headers like "Args:", "Returns:", "Raises:" without underlines

**Example**:
```python
# ❌ Incorrect (uses dashes to underline sections)
"""
Args:
----
param1: Description
"""

# ✅ Correct (Google style)
"""
Args:
    param1: Description
"""
```

The tool prevents documentation format inconsistencies that could confuse documentation parsers.

Sources: [tools/check_docstrings.py:1-36]()

### Naming Conflict Detection

The `check_naming_conflicts.py` tool detects conflicts between module names and exported function/class names that could break tools like Hydra.

**Conflict Detection Strategy**:

```mermaid
graph TB
    subgraph "Module Analysis"
        A["Walk directory tree"]
        A --> B["Find directories with __init__.py"]
        B --> C["Extract module names"]
    end
    
    subgraph "Name Analysis"
        D["Parse all .py files with AST"]
        D --> E["Extract top-level class names"]
        D --> F["Extract top-level function names"]
        D --> G["Extract top-level variable names"]
        E & F & G --> H["Filter non-private names<br/>(not starting with _)"]
    end
    
    subgraph "Conflict Check"
        C --> I["Set intersection"]
        H --> I
        I --> J{"Conflicts exist?"}
        J -->|Yes| K["Report conflicts"]
        J -->|No| L["Success"]
    end
```

**Why This Matters**: Frameworks like Hydra use module paths to access classes/functions. If a module named `foo` exists alongside a class named `foo` in the parent module, the class shadows the module, making the module's contents inaccessible via `parent.foo`.

**Example Conflict**:
```python
# In albumentations/
# - transforms/ directory (module named "transforms")
# - __init__.py contains: class transforms: ...  # Name conflict!

# Hydra would fail to access: albumentations.transforms.SomeTransform
```

Sources: [tools/check_naming_conflicts.py:1-130]()

### Pre-commit Hook Integration

All custom tools are integrated into the pre-commit pipeline [.pre-commit-config.yaml:38-64]():

**Local Hooks** (custom validators):
```yaml
- repo: local
  hooks:
    - id: check-docstrings
      entry: python tools/check_docstrings.py
      language: python
      types: [python]
      
    - id: check-naming-conflicts
      entry: python -m tools.check_naming_conflicts
      language: python
      pass_filenames: false
      
    - id: check-example-docstrings
      entry: python tools/check_example_docstrings.py
      language: python
      types: [python]
      
    - id: check-no-defaults-in-schemas
      entry: python tools/check_no_defaults_in_schemas.py
      language: python
      types: [python]
```

**Dependency Validation**:
```yaml
- id: check-albucore-version
  entry: python ./tools/check_albucore_version.py
  language: system
  files: setup.py
```

These hooks run on every commit (or on `pre-commit run --all-files`) and fail the commit if any issues are detected, ensuring code quality before changes reach CI.

Sources: [.pre-commit-config.yaml:38-71]()

### Ruff Configuration

Ruff is the primary linting and formatting tool, configured in [pyproject.toml:151-235]():

**Key Settings**:
- **Line Length**: 120 characters
- **Target Python Version**: 3.9
- **Linting**: `select = ["ALL"]` (all rules enabled by default)
- **Ignored Rules**: 50+ specific rules disabled (see file for complete list)
- **Per-file Ignores**: Tools directory has relaxed rules (prints allowed, less strict docstring requirements)

**Common Ignored Rules**:
- `ANN001`: Type annotation for function arguments (not enforced everywhere)
- `D104-D107`: Docstring requirements for modules, classes, methods
- `PLR0913`: Too many function arguments
- `FBT001-003`: Boolean trap warnings

**Formatting Style**:
- Double quotes for strings
- Space indentation (4 spaces)
- Auto-detect line endings
- Respect magic trailing commas

Sources: [pyproject.toml:151-235]()

### Mypy Type Checking

Mypy configuration enforces strict type checking [pyproject.toml:247-261]():

**Strict Mode Settings**:
- `disallow_untyped_defs = true`: All functions must have type annotations
- `check_untyped_defs = true`: Type-check bodies of untyped functions
- `disallow_any_generics = true`: Generic types must specify type parameters
- `warn_redundant_casts = true`: Warn about unnecessary type casts
- `warn_unused_ignores = true`: Warn about unnecessary `# type: ignore` comments

**Pydantic Integration**:
- Plugin: `pydantic.mypy`
- Settings: `init_forbid_extra = true`, `init_typed = true`, `warn_required_dynamic_aliases = true`
- Enables type checking for Pydantic schema classes used in transform parameter validation

Sources: [pyproject.toml:247-286]()

## Common Development Tasks

### Adding a New Transform

1. **Identify the Transform Type**: Determine whether it's an `ImageOnlyTransform` or `DualTransform`.
2. **Create a Class**: Implement the transform in the appropriate module.
3. **Define Parameters**: Create an `InitSchema` class for parameter validation.
4. **Implement Methods**:
   - `__init__`: Initialize parameters
   - `get_params`: Define parameter sampling
   - `apply`: Implement the core transformation
   - `apply_to_mask`/`apply_to_bboxes`/`apply_to_keypoints`: For dual transforms
5. **Write Tests**: Add comprehensive tests for the transform.
6. **Update Documentation**: Run the documentation generator to update the transforms list.

### Updating Documentation

When adding or modifying transforms, you need to update the documentation:

```bash
python -m tools.make_transforms_docs make
```

This will generate documentation for all transforms which should be updated in the README.

Sources: [docs/contributing/coding_guidelines.md](), [.github/workflows/ci.yml]()

## Release Process

The release process for Albumentations involves several steps to ensure quality and consistency.

### Version Management

Albumentations follows semantic versioning (MAJOR.MINOR.PATCH):
- MAJOR: Incompatible API changes
- MINOR: Backwards-compatible functionality
- PATCH: Backwards-compatible bug fixes

Version information is stored in the package metadata and can be accessed via:

```python
import albumentations
print(albumentations.__version__)
```

Sources: [albumentations/__init__.py](), [setup.py]()

### Dependencies Management

Dependencies are managed in `setup.py`. Key dependencies include:

```python
INSTALL_REQUIRES = [
    "numpy>=1.24.4",
    "scipy>=1.10.0",
    "PyYAML",
    "typing-extensions>=4.9.0; python_version<'3.10'",
    "pydantic>=2.9.2",
    "albucore==0.0.24",
    "eval-type-backport; python_version<'3.10'",
]
```

The OpenCV dependency is handled dynamically based on what's already installed.

Sources: [setup.py]()

## Getting Help

### Community Resources

- **Discord**: Join the [Albumentations Discord community](https://discord.gg/e6zHCXTvaN) for direct help.
- **GitHub Issues**: Report bugs or ask questions through [GitHub issues](https://github.com/albumentations-team/albumentations/issues).
- **Pull Requests**: Ask specific code-related questions in your pull request.

### Common Issues

- **Pre-commit Hook Failures**: Run hooks manually to see detailed error messages.
- **Import Errors**: Verify that you're using the correct virtual environment.
- **Test Failures**: Check if your changes break existing functionality.
- **Documentation Errors**: Ensure docstrings follow the Google style format.

Sources: [CONTRIBUTING.md](), [docs/contributing/environment_setup.md](), [docs/contributing/coding_guidelines.md]()

## License Information

Albumentations is released under the MIT License, which allows for free use, modification, and distribution, provided the copyright notice and permission notice are preserved.

```
MIT License

Copyright (c) 2017 Vladimir Iglovikov, Alexander Buslaev, Alexander Parinov
```

All contributions to the project must be compatible with this license.

Sources: [LICENSE]()

---

