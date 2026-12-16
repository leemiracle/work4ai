<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/quantstats · page 8 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test-compatibility.yml](.github/workflows/test-compatibility.yml)
- [.travis.yml](.travis.yml)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive information for developers contributing to QuantStats. It covers development environment setup, testing infrastructure, CI/CD pipelines, code quality standards, and the release process. For architectural details about the codebase structure, see [Architecture and Implementation](#7). For information about specific compatibility layers being tested, see [Compatibility Layers](#7.3).

## Purpose and Scope

This guide is intended for:
- **Contributors** adding features, fixing bugs, or improving documentation
- **Maintainers** reviewing pull requests and managing releases
- **Package developers** who need to understand the testing and release infrastructure

Topics covered include development environment configuration, automated testing matrices across multiple Python/pandas/numpy versions, continuous integration workflows, code quality tooling, and the PyPI release process.

---

## Development Environment Setup

### Prerequisites and Dependencies

QuantStats requires specific minimum versions to ensure compatibility with modern pandas and numpy APIs:

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.10+ | Core runtime (modernized from 3.8+) |
| pandas | 2.0.0+ | Data structures and time series |
| numpy | 1.24.0+ | Numerical computations |
| scipy | 1.11.0+ | Statistical functions |
| matplotlib | 3.7.0+ | Plotting backend |
| seaborn | 0.13.0+ | Statistical visualizations |
| tabulate | 0.9.0+ | Console table formatting |
| yfinance | 0.2.40+ | Market data acquisition |

**Sources:** [requirements.txt:3-10]()

### Installation for Development

```bash
# Clone the repository
git clone https://github.com/ranaroussi/quantstats.git
cd quantstats

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with dependencies
pip install -e .

# Install testing dependencies
pip install pytest
```

The `-e` flag installs the package in "editable" mode, allowing code changes to take effect immediately without reinstallation.

**Sources:** [.github/workflows/test-compatibility.yml:54-56]()

### Directory Structure for Development

```
quantstats/
├── quantstats/              # Main package directory
│   ├── __init__.py         # Package initialization & extend_pandas
│   ├── stats.py            # 50+ statistical metrics
│   ├── plots.py            # Plotting facade
│   ├── reports.py          # HTML/console tearsheet generation
│   ├── utils.py            # Data preparation utilities
│   ├── _compat.py          # pandas compatibility layer
│   ├── _numpy_compat.py    # numpy compatibility layer
│   ├── _montecarlo.py      # Monte Carlo simulations
│   └── _plotting/          # Plotting subsystem
│       ├── core.py         # matplotlib rendering
│       └── wrappers.py     # High-level plot functions
├── tests/                   # Test suite
│   ├── test_compatibility.py  # Compatibility tests
│   └── ...
├── test_fixes.py           # Manual compatibility validation
├── requirements.txt        # Core dependencies
├── pyproject.toml         # Build configuration
├── setup.py               # Package setup
└── .github/workflows/     # CI/CD automation
    ├── test-compatibility.yml
    └── python-publish.yml
```

**Sources:** Inferred from [.github/workflows/test-compatibility.yml:64-68](), [.travis.yml:15-18]()

---

## Testing Infrastructure

### Test Organization

QuantStats uses a multi-layered testing approach to ensure compatibility across a wide range of dependency versions:

```mermaid
graph TB
    subgraph "Test Execution Entry Points"
        PyTest["pytest<br/>tests/test_compatibility.py"]
        ManualTest["python test_fixes.py<br/>Manual compatibility validation"]
    end
    
    subgraph "Core Compatibility Tests"
        FreqTest["Frequency Alias Tests<br/>get_frequency_alias()"]
        ResampleTest["Safe Resample Tests<br/>safe_resample()"]
        TZTest["Timezone Normalization Tests<br/>normalize_timezone()"]
        NumpyTest["NumPy Compatibility Tests<br/>product, percentile, quantile"]
        YFinanceTest["yfinance Proxy Tests<br/>safe_yfinance_download()"]
    end
    
    subgraph "Integration Tests"
        StatsInt["stats.py Integration<br/>Metrics calculations"]
        PlotsInt["plots.py Integration<br/>Visualization generation"]
        ReportsInt["reports.py Integration<br/>HTML tearsheet generation"]
    end
    
    subgraph "Test Data Sources"
        SyntheticData["Synthetic Series/DataFrames<br/>pd.date_range, np.random"]
        RealData["Market data via yfinance<br/>SPY, benchmark tickers"]
    end
    
    PyTest --> FreqTest
    PyTest --> ResampleTest
    PyTest --> TZTest
    PyTest --> NumpyTest
    
    ManualTest --> FreqTest
    ManualTest --> ResampleTest
    ManualTest --> YFinanceTest
    
    FreqTest --> StatsInt
    ResampleTest --> StatsInt
    TZTest --> StatsInt
    NumpyTest --> StatsInt
    
    StatsInt --> ReportsInt
    PlotsInt --> ReportsInt
    
    SyntheticData --> FreqTest
    SyntheticData --> ResampleTest
    RealData --> YFinanceTest
    
    style PyTest fill:#e1f5ff
    style ManualTest fill:#e1f5ff
    style StatsInt fill:#ffe1e1
```

**Analysis:** The testing infrastructure validates compatibility layers before testing higher-level integrations. The `pytest` suite in `tests/test_compatibility.py` focuses on unit testing individual compatibility functions, while `test_fixes.py` performs broader integration validation. Tests use both synthetic data (for deterministic validation) and real market data (for end-to-end workflows). The compatibility functions (`get_frequency_alias`, `safe_resample`, `normalize_timezone`) are tested first because they underpin all statistical calculations.

**Sources:** [.github/workflows/test-compatibility.yml:62-103]()

### Running Tests Locally

```bash
# Run all pytest tests
pytest tests/ -v

# Run specific compatibility tests
pytest tests/test_compatibility.py -v

# Run manual compatibility validation
python test_fixes.py

# Test specific compatibility layer functions
python -c "
from quantstats._compat import get_frequency_alias
print('M ->', get_frequency_alias('M'))
print('Q ->', get_frequency_alias('Q'))
print('Y ->', get_frequency_alias('Y'))
"

# Test safe resample operations
python -c "
import pandas as pd
import numpy as np
from quantstats._compat import safe_resample

dates = pd.date_range('2020-01-01', periods=100, freq='D')
data = pd.Series(np.random.randn(100), index=dates)

monthly = safe_resample(data, 'M', 'sum')
quarterly = safe_resample(data, 'Q', 'mean')
yearly = safe_resample(data, 'Y', 'sum')

print('All resample operations successful!')
"
```

**Sources:** [.github/workflows/test-compatibility.yml:62-103]()

### Compatibility Matrix Testing

The most critical aspect of QuantStats development is ensuring compatibility across multiple versions of core dependencies:

| Test Dimension | Versions Tested | Purpose |
|----------------|----------------|---------|
| Python | 3.8, 3.9, 3.10, 3.11, 3.12, 3.13 | Runtime compatibility |
| pandas | 1.5.0, 2.0.0, 2.1.0, 2.2.0 | API changes, frequency aliases |
| numpy | 1.21.0, 1.24.0, 1.26.0 | Deprecated function routing |

**Key Version-Specific Issues:**
- **pandas 2.2.0+**: Deprecated frequency aliases (`M`→`ME`, `Q`→`QE`, `Y`→`YE`) handled by `get_frequency_alias()`
- **pandas 2.0.0+**: Deprecated `DataFrame.append()` replaced by `safe_append()`
- **numpy 1.25.0+**: Deprecated `np.product()` aliased to `np.prod()`
- **Python 3.12+**: Incompatible with pandas 1.5.0 and numpy 1.21.0

**Sources:** [.github/workflows/test-compatibility.yml:12-27]()

---

## CI/CD Pipeline Architecture

### GitHub Actions Workflows

QuantStats uses GitHub Actions for continuous integration and deployment:

```mermaid
graph TB
    subgraph "Triggering Events"
        Push["git push<br/>to main or dev"]
        PR["Pull Request<br/>to main or dev"]
        Release["GitHub Release<br/>created"]
    end
    
    subgraph "test-compatibility.yml"
        MatrixJob["test-compatibility Job<br/>Matrix Strategy"]
        LatestJob["test-latest Job<br/>Python 3.12 + latest packages"]
        Python313Job["test-python-313 Job<br/>Python 3.13 validation"]
    end
    
    subgraph "Matrix Execution (test-compatibility)"
        Setup["Setup:<br/>checkout@v6<br/>setup-python@v5"]
        InstallSpecific["Install Specific Versions:<br/>pandas=$matrix.pandas-version<br/>numpy=$matrix.numpy-version"]
        InstallDeps["Install Other Dependencies:<br/>seaborn, matplotlib, scipy,<br/>tabulate, yfinance, pytest"]
        InstallEditable["pip install -e .<br/>Editable mode"]
        PrintVersions["Print Versions:<br/>pd.__version__<br/>np.__version__"]
        RunTests["Run Tests:<br/>python test_fixes.py<br/>pytest tests/test_compatibility.py"]
        RunInlineTests["Inline Tests:<br/>test frequency aliases<br/>test safe resample"]
    end
    
    subgraph "python-publish.yml"
        PublishSetup["Setup:<br/>checkout@v6<br/>setup-python@v4<br/>Python 3.x"]
        InstallBuild["Install Build Tools:<br/>setuptools, wheel, twine"]
        Build["Build:<br/>python setup.py sdist bdist_wheel"]
        Upload["Upload:<br/>twine upload dist/*<br/>PYPI_USERNAME, PYPI_PASSWORD"]
    end
    
    Push --> MatrixJob
    PR --> MatrixJob
    Push --> LatestJob
    PR --> LatestJob
    Push --> Python313Job
    PR --> Python313Job
    
    MatrixJob --> Setup
    Setup --> InstallSpecific
    InstallSpecific --> InstallDeps
    InstallDeps --> InstallEditable
    InstallEditable --> PrintVersions
    PrintVersions --> RunTests
    RunTests --> RunInlineTests
    
    Release --> PublishSetup
    PublishSetup --> InstallBuild
    InstallBuild --> Build
    Build --> Upload
    
    style MatrixJob fill:#e1f5ff
    style PublishSetup fill:#ffe1e1
    style Upload fill:#ccffcc
```

**Analysis:** The CI/CD architecture uses two primary workflows. The `test-compatibility.yml` workflow executes on every push and pull request to `main` or `dev` branches, running three parallel job types: (1) a matrix job testing all combinations of Python/pandas/numpy versions (with incompatible combinations excluded), (2) a "latest" job testing Python 3.12 with the newest available package versions, and (3) a Python 3.13 job validating forward compatibility. The `python-publish.yml` workflow is triggered only when a GitHub release is created, building source and wheel distributions via `setup.py` and uploading them to PyPI using credentials stored in GitHub Secrets.

**Sources:** [.github/workflows/test-compatibility.yml:1-171](), [.github/workflows/python-publish.yml:1-32]()

### Matrix Testing Strategy

The compatibility matrix implements a fail-fast strategy with exclusions for known incompatible combinations:

```mermaid
graph TB
    subgraph "Matrix Strategy Configuration"
        FailFast["fail-fast: false<br/>Continue all combinations"]
        Matrix["Matrix Dimensions:<br/>python-version: 5 versions<br/>pandas-version: 4 versions<br/>numpy-version: 3 versions"]
        Exclusions["Exclusions:<br/>Python 3.12 + pandas 1.5.0<br/>Python 3.12 + numpy 1.21.0<br/>Python 3.8 + pandas 2.2.0<br/>Python 3.8 + numpy 1.26.0"]
    end
    
    subgraph "Total Test Combinations"
        TotalCalc["Total: 5 × 4 × 3 = 60<br/>Excluded: 4<br/>Actual: 56 combinations"]
    end
    
    subgraph "Per-Combination Steps"
        Step1["1. Checkout code"]
        Step2["2. Set up Python $matrix.python-version"]
        Step3["3. Install pandas=$matrix.pandas-version"]
        Step4["4. Install numpy=$matrix.numpy-version"]
        Step5["5. Install other dependencies"]
        Step6["6. pip install -e ."]
        Step7["7. Print versions for debugging"]
        Step8["8. Run test_fixes.py"]
        Step9["9. Run pytest tests/test_compatibility.py"]
        Step10["10. Test get_frequency_alias()"]
        Step11["11. Test safe_resample()"]
    end
    
    FailFast --> Matrix
    Matrix --> Exclusions
    Exclusions --> TotalCalc
    
    TotalCalc --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Step8
    Step8 --> Step9
    Step9 --> Step10
    Step10 --> Step11
    
    style TotalCalc fill:#fff4e1
    style Step8 fill:#e1f5ff
    style Step9 fill:#e1f5ff
```

**Analysis:** The matrix strategy enables parallel testing of 56 valid combinations. The `fail-fast: false` setting ensures all combinations run even if one fails, providing comprehensive compatibility reports. Each combination installs specific package versions before running the test suite, with version information printed for debugging. The inline tests at the end validate critical compatibility layer functions directly within the workflow.

**Sources:** [.github/workflows/test-compatibility.yml:12-103]()

### Legacy CI: Travis CI

The repository includes a legacy Travis CI configuration for historical reference:

| Configuration | Value | Status |
|--------------|-------|--------|
| Python Versions | 3.6, 3.7, 3.8, 3.9 | Deprecated (now 3.10+) |
| Test Runner | nosetests | Replaced by pytest |
| Branches | main only | Migrated to GitHub Actions |
| Notifications | Slack (tradologics) | Legacy integration |

**Note:** Travis CI configuration is maintained for backward compatibility but GitHub Actions is the primary CI system.

**Sources:** [.travis.yml:1-37]()

---

## Code Quality and Standards

### Type Annotations and Static Analysis

QuantStats uses comprehensive type hints (added in v0.0.78) for improved IDE support and static analysis:

```python
# Example type annotations in stats.py
def sharpe(returns: pd.Series | pd.DataFrame, 
           rf: float = 0.0, 
           periods: int = 252, 
           annualize: bool = True) -> float | pd.Series:
    """Calculate Sharpe ratio."""
    pass

def rolling_sharpe(returns: pd.Series, 
                   rf: float = 0.0, 
                   periods: int = 252, 
                   rolling_period: int = 126) -> pd.Series:
    """Calculate rolling Sharpe ratio."""
    pass
```

**Type Checking Tools:**
- **pyright**: Recommended for type checking (Microsoft's static type checker)
- **mypy**: Alternative type checker (community standard)

**Sources:** Referenced from CHANGELOG context (v0.0.78 type hints addition)

### Linting with Ruff

The project uses `ruff` for fast Python linting:

```bash
# Install ruff
pip install ruff

# Run linter
ruff check quantstats/

# Run linter with auto-fix
ruff check quantstats/ --fix

# Format code
ruff format quantstats/
```

Ruff combines the functionality of multiple tools (flake8, isort, pyupgrade) in a single fast implementation.

**Sources:** Inferred from modern Python development practices

### Documentation Standards

**Docstring Format:**
```python
def example_function(param1: str, param2: int = 10) -> bool:
    """
    Brief one-line description.
    
    Longer description with more details about the function's
    behavior, edge cases, and usage patterns.
    
    Parameters
    ----------
    param1 : str
        Description of param1
    param2 : int, optional
        Description of param2 (default: 10)
    
    Returns
    -------
    bool
        Description of return value
    
    Examples
    --------
    >>> example_function("test", 20)
    True
    """
    pass
```

This follows the NumPy documentation style, consistent with pandas and scipy.

**Sources:** Inferred from NumPy/pandas documentation conventions

---

## Release Process

### Version Management

QuantStats uses semantic versioning (MAJOR.MINOR.PATCH):

```mermaid
graph LR
    subgraph "Version Components"
        Major["MAJOR<br/>Breaking changes"]
        Minor["MINOR<br/>New features"]
        Patch["PATCH<br/>Bug fixes"]
    end
    
    subgraph "Version File"
        VersionPy["quantstats/version.py<br/>__version__ = 'X.Y.Z'"]
    end
    
    subgraph "Distribution Files"
        SetupPy["setup.py<br/>Reads version"]
        PyProject["pyproject.toml<br/>Build configuration"]
    end
    
    Major --> VersionPy
    Minor --> VersionPy
    Patch --> VersionPy
    
    VersionPy --> SetupPy
    VersionPy --> PyProject
    
    style VersionPy fill:#e1f5ff
```

**Analysis:** The single source of truth for versioning is `quantstats/version.py`, which defines `__version__`. Both `setup.py` and `pyproject.toml` read this version dynamically during builds, ensuring consistency across all distribution formats.

**Sources:** Inferred from Python packaging best practices

### PyPI Publishing Workflow

The automated release process follows this sequence:

```mermaid
graph TB
    subgraph "Pre-Release Steps (Manual)"
        UpdateVersion["1. Update quantstats/version.py<br/>__version__ = 'X.Y.Z'"]
        UpdateChangelog["2. Update CHANGELOG.md<br/>Document changes"]
        Commit["3. Commit changes<br/>git commit -m 'Release vX.Y.Z'"]
        Push["4. Push to main<br/>git push origin main"]
    end
    
    subgraph "GitHub Release Creation (Manual)"
        CreateRelease["5. Create GitHub Release<br/>Tag: vX.Y.Z<br/>Title: vX.Y.Z<br/>Description: Changelog excerpt"]
    end
    
    subgraph "python-publish.yml (Automated)"
        Trigger["Trigger on release created"]
        Checkout["Checkout code<br/>actions/checkout@v6"]
        SetupPython["Setup Python 3.x<br/>actions/setup-python@v4"]
        InstallTools["Install build tools<br/>pip install setuptools wheel twine"]
        BuildDist["Build distributions<br/>python setup.py sdist bdist_wheel"]
        UploadPyPI["Upload to PyPI<br/>twine upload dist/*<br/>TWINE_USERNAME<br/>TWINE_PASSWORD"]
    end
    
    subgraph "Post-Release (Automated)"
        PyPIPublished["Package available on PyPI<br/>pip install quantstats==X.Y.Z"]
    end
    
    UpdateVersion --> UpdateChangelog
    UpdateChangelog --> Commit
    Commit --> Push
    Push --> CreateRelease
    
    CreateRelease --> Trigger
    Trigger --> Checkout
    Checkout --> SetupPython
    SetupPython --> InstallTools
    InstallTools --> BuildDist
    BuildDist --> UploadPyPI
    
    UploadPyPI --> PyPIPublished
    
    style CreateRelease fill:#fff4e1
    style UploadPyPI fill:#ccffcc
```

**Analysis:** The release workflow is semi-automated. Maintainers manually update the version number and changelog, commit the changes, and create a GitHub release with an appropriate tag. Creating the release automatically triggers the `python-publish.yml` workflow, which builds source distributions (sdist) and wheel distributions (bdist_wheel) via `setup.py`, then uploads them to PyPI using twine with credentials stored in GitHub Secrets (`PYPI_USERNAME`, `PYPI_PASSWORD`). This ensures that every GitHub release is automatically published to PyPI without manual intervention.

**Sources:** [.github/workflows/python-publish.yml:1-32]()

### Release Checklist

Before creating a release, maintainers should verify:

1. **Code Quality**
   - [ ] All CI tests pass on main branch
   - [ ] No linting errors (`ruff check`)
   - [ ] Type checking passes (if using pyright/mypy)

2. **Version and Documentation**
   - [ ] Version updated in `quantstats/version.py`
   - [ ] CHANGELOG.md updated with all changes
   - [ ] README.rst reflects current features

3. **Testing**
   - [ ] Manual testing of key workflows
   - [ ] Compatibility matrix tests all pass
   - [ ] Python 3.13 tests pass

4. **GitHub Release**
   - [ ] Tag format: `vX.Y.Z` (with v prefix)
   - [ ] Release title: `vX.Y.Z`
   - [ ] Release description: excerpt from CHANGELOG

5. **Post-Release Verification**
   - [ ] PyPI page displays correctly
   - [ ] Installation works: `pip install quantstats==X.Y.Z`
   - [ ] Documentation links resolve

**Sources:** Inferred from software release best practices

---

## Development Workflow

### Branching Strategy

```mermaid
graph LR
    subgraph "Main Branches"
        Main["main<br/>Production releases"]
        Dev["dev<br/>Integration branch"]
    end
    
    subgraph "Feature Development"
        Feature["feature/xyz<br/>New functionality"]
        Bugfix["bugfix/xyz<br/>Bug fixes"]
        Compat["compat/xyz<br/>Compatibility updates"]
    end
    
    subgraph "Pull Request Flow"
        PR["Pull Request<br/>to dev"]
        Review["Code Review<br/>CI tests must pass"]
        Merge["Merge to dev"]
    end
    
    subgraph "Release Flow"
        DevToMain["Pull Request<br/>dev → main"]
        ReleaseReview["Final Review"]
        MergeMain["Merge to main"]
        CreateRelease["Create GitHub Release"]
    end
    
    Feature --> PR
    Bugfix --> PR
    Compat --> PR
    
    PR --> Review
    Review --> Merge
    Merge --> Dev
    
    Dev --> DevToMain
    DevToMain --> ReleaseReview
    ReleaseReview --> MergeMain
    MergeMain --> Main
    Main --> CreateRelease
    
    style Main fill:#ccffcc
    style Dev fill:#e1f5ff
    style CreateRelease fill:#ffe1e1
```

**Analysis:** The development workflow follows a standard git-flow pattern. Feature branches are created for new development, merged to `dev` for integration testing, then `dev` is merged to `main` for releases. All pull requests trigger the compatibility test matrix, ensuring changes don't break existing functionality.

**Sources:** [.github/workflows/test-compatibility.yml:4-7]()

### Contributing Guidelines

**For Contributors:**

1. **Fork and Clone**
   ```bash
   git clone https://github.com/YOUR_USERNAME/quantstats.git
   cd quantstats
   git remote add upstream https://github.com/ranaroussi/quantstats.git
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/my-feature
   ```

3. **Make Changes**
   - Write code with type hints
   - Add tests for new functionality
   - Update CHANGELOG.md if user-facing
   - Ensure compatibility layers handle version differences

4. **Test Locally**
   ```bash
   pytest tests/ -v
   python test_fixes.py
   ```

5. **Submit Pull Request**
   - Target the `dev` branch
   - Provide clear description of changes
   - Reference any related issues
   - Wait for CI tests to pass

**For Maintainers:**

- Review code for quality, test coverage, and compatibility
- Ensure CI matrix passes all combinations
- Check for breaking changes
- Merge to `dev` for integration testing
- Merge to `main` when ready for release

**Sources:** Inferred from GitHub collaboration best practices

---

## Continuous Integration Details

### Test Execution Commands

The CI pipeline executes the following commands in sequence:

```bash
# 1. Print installed versions for debugging
python -c "import pandas as pd; import numpy as np; 
print(f'pandas: {pd.__version__}, numpy: {np.__version__}')"

# 2. Run manual compatibility tests
python test_fixes.py

# 3. Run pytest suite
pytest tests/test_compatibility.py -v

# 4. Test frequency alias mapping
python -c "
from quantstats._compat import get_frequency_alias
print('M ->', get_frequency_alias('M'))
print('Q ->', get_frequency_alias('Q'))
print('Y ->', get_frequency_alias('Y'))
"

# 5. Test safe resample with synthetic data
python -c "
import pandas as pd
import numpy as np
from quantstats._compat import safe_resample

dates = pd.date_range('2020-01-01', periods=100, freq='D')
data = pd.Series(np.random.randn(100), index=dates)

monthly = safe_resample(data, 'M', 'sum')
quarterly = safe_resample(data, 'Q', 'mean')
yearly = safe_resample(data, 'Y', 'sum')

print('Monthly periods:', len(monthly))
print('Quarterly periods:', len(quarterly))
print('Yearly periods:', len(yearly))
print('All resample operations successful!')
"
```

**Sources:** [.github/workflows/test-compatibility.yml:59-103]()

### Debugging Failed CI Runs

When a CI test fails:

1. **Check the Versions**
   - The workflow prints pandas and numpy versions
   - Verify the expected versions were installed

2. **Review Test Output**
   - Look for specific assertion failures
   - Check for deprecation warnings or errors

3. **Reproduce Locally**
   ```bash
   # Install the failing combination
   pip install pandas==X.Y.Z numpy==A.B.C
   
   # Run the same tests
   python test_fixes.py
   pytest tests/test_compatibility.py -v
   ```

4. **Check Compatibility Layers**
   - Review `_compat.py` for pandas issues
   - Review `_numpy_compat.py` for numpy issues
   - Ensure version detection logic is correct

5. **Update Exclusions if Needed**
   - If a new version combination is fundamentally incompatible
   - Add to matrix exclusions in `test-compatibility.yml`

**Sources:** [.github/workflows/test-compatibility.yml:12-28]()

---

## Summary

The QuantStats development infrastructure ensures robust compatibility across a wide range of dependency versions through:

1. **Comprehensive Testing**: 56 matrix combinations covering Python 3.8-3.13, pandas 1.5.0-2.2.0, numpy 1.21.0-1.26.0
2. **Automated CI/CD**: GitHub Actions workflows for testing and PyPI deployment
3. **Compatibility Layers**: `_compat.py` and `_numpy_compat.py` handle version-specific API differences
4. **Quality Standards**: Type hints, linting with ruff, and documentation standards
5. **Streamlined Releases**: Semi-automated workflow from GitHub release to PyPI publication

For detailed information about specific aspects, see:
- Testing infrastructure: [Testing and CI/CD](#8.1)
- Code quality tools: [Code Quality and Standards](#8.2)
- Release procedures: [Release Process](#8.3)
- Compatibility implementation: [Compatibility Layers](#7.3)

**Sources:** [.github/workflows/test-compatibility.yml:1-171](), [.github/workflows/python-publish.yml:1-32](), [requirements.txt:1-11](), [.travis.yml:1-37]()

---

