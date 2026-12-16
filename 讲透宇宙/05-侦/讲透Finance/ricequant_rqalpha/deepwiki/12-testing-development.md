<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 12 Testing & Development · fetched 2026-11-12 -->

# Testing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [rqalpha/utils/arg_checker.py](rqalpha/utils/arg_checker.py)
- [setup.py](setup.py)

</details>



This document covers the testing infrastructure, CI/CD pipeline, argument validation system, and development practices for the RQAlpha codebase. It includes information on running tests, managing dependencies, and understanding the argument checking framework that validates API calls throughout the system.

For information about creating custom mods and extending functionality, see [Creating Custom Mods](#10.2). For details on the Trading API that uses the argument validation system, see [Trading API](#5).

---

## CI/CD Pipeline

RQAlpha uses GitHub Actions for continuous integration, testing across multiple Python versions (3.7-3.13) on each push and pull request. The legacy Travis CI configuration is maintained for reference but no longer actively used.

### GitHub Actions Workflow

The primary test workflow is defined in [.github/workflows/test.yml:1-84]() and executes the following pipeline:

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        Trigger["Trigger: push/pull_request"]
        Matrix["Python Version Matrix<br/>3.7, 3.8, 3.9, 3.10, 3.11, 3.12, 3.13"]
        
        subgraph "Setup Phase"
            Checkout["actions/checkout@v4<br/>Clone repository"]
            SetupPython["actions/setup-python@v5<br/>Install Python version"]
            Cache["actions/cache@v4<br/>Cache: pip, .local, ta-lib"]
        end
        
        subgraph "Dependency Installation"
            InstallPip["pip install -U pip<br/>pip install build"]
            NumpyCheck{"Python < 3.12?"}
            NumpyOld["pip install 'numpy<2.0.0'<br/>pip install TA-Lib==0.4.38"]
            NumpyNew["pip install 'numpy>=2.0.0'<br/>pip install 'TA-Lib>=0.6.5'"]
            TestDeps["pip install pytest<br/>pip install coveralls<br/>pip install setuptools<br/>pip install ipython==5.3.0"]
            InstallPkg["pip install --prefer-binary ."]
            DownloadBundle["rqalpha download-bundle"]
        end
        
        subgraph "Test Execution"
            RunTests["python -m pytest"]
            CheckBundle["ls -al ~/.rqalpha/<br/>ls -al ~/.rqalpha/bundle/"]
        end
        
        subgraph "Coverage Reporting"
            UploadCov["coveralls --service=github<br/>COVERALLS_FLAG_NAME<br/>COVERALLS_PARALLEL=true"]
            FinishCov["coveralls --finish<br/>After all matrix jobs complete"]
        end
    end
    
    Trigger --> Matrix
    Matrix --> Checkout
    Checkout --> SetupPython
    SetupPython --> Cache
    Cache --> InstallPip
    InstallPip --> NumpyCheck
    NumpyCheck -->|Yes| NumpyOld
    NumpyCheck -->|No| NumpyNew
    NumpyOld --> TestDeps
    NumpyNew --> TestDeps
    TestDeps --> InstallPkg
    InstallPkg --> DownloadBundle
    DownloadBundle --> RunTests
    RunTests --> CheckBundle
    CheckBundle --> UploadCov
    UploadCov --> FinishCov
    
    style Matrix fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RunTests fill:#e1f5ff,stroke:#333,stroke-width:2px
    style UploadCov fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Key Features:**

| Feature | Implementation | Location |
|---------|---------------|----------|
| **Python Version Matrix** | Tests run on Python 3.7-3.13 | [.github/workflows/test.yml:9]() |
| **Dependency Caching** | Caches `~/.cache/pip`, `~/.local`, `/usr/local/lib/ta-lib` | [.github/workflows/test.yml:19-26]() |
| **Numpy Version Logic** | `<2.0.0` for Python ≤3.11, `≥2.0.0` for Python ≥3.12 | [.github/workflows/test.yml:41-46]() |
| **TA-Lib Versions** | 0.4.38 for old numpy, ≥0.6.5 for new numpy | [.github/workflows/test.yml:43-46]() |
| **Bundle Management** | Downloads bundle before tests, cached between runs | [.github/workflows/test.yml:55]() |
| **Coverage Tracking** | Parallel coverage upload with final aggregation | [.github/workflows/test.yml:61-83]() |

**Sources:** [.github/workflows/test.yml:1-84]()

### Legacy Travis CI Configuration

The Travis CI configuration is maintained in [.travis.yml:1-47]() but is no longer the primary CI system. It demonstrates the previous approach:

- Tested Python 3.6, 3.7, 3.8 on Ubuntu Trusty/Xenial
- Manual TA-Lib compilation from source ([.travis.yml:18-26]())
- Bundle caching in `$HOME/.rqalpha/bundle` ([.travis.yml:42-44]())
- Coverage reporting to coveralls.io ([.travis.yml:45-46]())

The key difference from GitHub Actions is that Travis CI compiled TA-Lib from source, while GitHub Actions uses pre-built wheels from a private PyPI repository.

**Sources:** [.travis.yml:1-47]()

---

## Test Execution

### Running Tests Locally

To run tests in a local development environment:

```bash
# Install dependencies
pip install -U pip
pip install pytest coveralls

# Install RQAlpha in editable mode
pip install -e .

# Download the data bundle (required for tests)
rqalpha download-bundle

# Run all tests
python -m pytest

# Run with coverage
coverage run --source=rqalpha -m pytest
coverage report
```

### Test Infrastructure

The test infrastructure relies on:

1. **Data Bundle Requirement**: Tests require a valid data bundle in `~/.rqalpha/bundle/`. The GitHub Actions workflow downloads this automatically ([.github/workflows/test.yml:55]()).

2. **Bundle Caching**: The bundle directory is cached across CI runs to avoid repeated downloads ([.github/workflows/test.yml:22-25]()).

3. **Test Discovery**: Tests are discovered and executed by pytest. The repository contains test files (referenced in historical test execution but not shown in provided files).

4. **Coverage Reporting**: Coverage data is collected and reported to coveralls.io with parallel aggregation across multiple Python versions ([.github/workflows/test.yml:61-69]()).

**Sources:** [.github/workflows/test.yml:54-60](), [.travis.yml:37-46]()

---

## Dependency Management

### Runtime Dependencies

Core dependencies are defined in [setup.py:18-38]() and [requirements.txt:1-19]():

| Category | Packages | Purpose |
|----------|----------|---------|
| **Numerical** | numpy, pandas, h5py | Data processing, storage |
| **Date/Time** | python-dateutil, six | Date handling, Python 2/3 compatibility |
| **CLI** | click ≥7.0, tabulate | Command-line interface |
| **Serialization** | jsonpickle, simplejson, PyYAML | Configuration and state persistence |
| **Logging** | logbook | Structured logging |
| **Analysis** | rqrisk ≥1.0.6, matplotlib ≥3.1.0 | Performance metrics, plotting |
| **Excel** | openpyxl | Report generation |
| **Utilities** | methodtools, filelock, typing-extensions | Caching, concurrency, type hints |

**Sources:** [setup.py:18-38](), [requirements.txt:1-19]()

### Python Version-Specific Dependencies

RQAlpha handles version-specific dependencies through conditional installation:

```mermaid
graph TB
    subgraph "Python Version Decision Tree"
        Version{"Python Version"}
        
        subgraph "Python ≤ 3.11"
            Numpy1["numpy < 2.0.0"]
            TALib1["TA-Lib == 0.4.38"]
        end
        
        subgraph "Python ≥ 3.12"
            Numpy2["numpy >= 2.0.0"]
            TALib2["TA-Lib >= 0.6.5"]
        end
        
        subgraph "Python ≤ 3.7"
            TypingExt["typing-extensions < 4.8.0"]
        end
        
        subgraph "Python 2.7 (Legacy)"
            Enum34["enum34"]
            FastCache["fastcache"]
            FuncSigs["funcsigs"]
            BackportsTF["backports.tempfile"]
        end
    end
    
    Version -->|"≤ 3.11"| Numpy1
    Version -->|"≥ 3.12"| Numpy2
    Numpy1 --> TALib1
    Numpy2 --> TALib2
    Version -->|"≤ 3.7"| TypingExt
    Version -->|"2.7"| Enum34
    Enum34 --> FastCache
    FastCache --> FuncSigs
    FuncSigs --> BackportsTF
    
    style Version fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Numpy1 fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Numpy2 fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Numpy Version Handling:**

The setup.py file uses environment markers to install the correct numpy version ([setup.py:20-21]()):

```python
'numpy < 2.0.0 ; python_version <= "3.11"',
'numpy >=2.0.0 ; python_version >= "3.12"',
```

This is necessary because numpy 2.0 dropped support for Python <3.9 and changed its API, while Python 3.12+ requires numpy 2.0 for proper compatibility.

**Sources:** [setup.py:18-46](), [.github/workflows/test.yml:39-47]()

### TA-Lib Installation

TA-Lib (Technical Analysis Library) is an optional dependency that requires special handling:

**In setup.py** ([setup.py:67-69]()):
```python
extras_require={
    'profiler': ["line_profiler"],
},
```

TA-Lib is not listed as a required dependency because it requires a native C library installation and is used primarily for technical indicators, which may not be needed by all users.

**In CI/CD:**

1. **GitHub Actions**: Uses pre-built wheels from a private PyPI repository:
   - Python ≤3.11: `pip install TA-Lib==0.4.38 -i https://rquser:Ricequant8@pypi2.ricequant.com/simple/`
   - Python ≥3.12: `pip install "TA-Lib>=0.6.5" -i https://rquser:Ricequant8@pypi2.ricequant.com/simple/`

2. **Legacy Travis CI**: Compiled from source:
   ```bash
   wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
   tar -xzvf ta-lib-0.4.0-src.tar.gz
   cd ta-lib
   ./configure --prefix=/usr
   make
   sudo make install
   ```

**Sources:** [.github/workflows/test.yml:29-46](), [.travis.yml:18-26](), [setup.py:67-69]()

---

## Argument Validation System

RQAlpha implements a comprehensive argument validation framework in [rqalpha/utils/arg_checker.py:1-456]() that validates function arguments before and after execution, providing clear error messages for invalid inputs.

### Architecture Overview

```mermaid
graph TB
    subgraph "API Function Layer"
        API["Trading API Function<br/>e.g., order_shares, history_bars"]
        Decorator["@apply_rules decorator"]
    end
    
    subgraph "Validation Framework"
        ApiChecker["ApiArgumentsChecker<br/>Orchestrates validation"]
        PreCheck["Pre-Check Rules<br/>Validate before execution"]
        PostCheck["Post-Check Rules<br/>Validate on exception"]
        
        subgraph "Rule Definitions"
            ArgChecker["ArgumentChecker<br/>Defines validation rules"]
            Rules["Validation Rules:<br/>- is_instance_of<br/>- is_valid_instrument<br/>- is_number<br/>- is_in<br/>- is_greater_than<br/>- are_valid_fields"]
        end
    end
    
    subgraph "Execution Flow"
        CallArgs["inspect.getcallargs<br/>Extract function arguments"]
        PreExec["Execute pre-check rules"]
        FuncExec["Execute function"]
        Exception{"Exception<br/>raised?"}
        PostExec["Execute post-check rules"]
        Return["Return result"]
        RaiseError["Raise RQInvalidArgument"]
    end
    
    API --> Decorator
    Decorator --> ApiChecker
    ApiChecker --> PreCheck
    ApiChecker --> PostCheck
    PreCheck --> ArgChecker
    PostCheck --> ArgChecker
    ArgChecker --> Rules
    
    ApiChecker --> CallArgs
    CallArgs --> PreExec
    PreExec --> FuncExec
    FuncExec --> Exception
    Exception -->|No| Return
    Exception -->|Yes| PostExec
    PostExec --> RaiseError
    
    style ApiChecker fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ArgChecker fill:#e1f5ff,stroke:#333,stroke-width:2px
    style RaiseError fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/utils/arg_checker.py:41-456]()

### ArgumentChecker Class

The `ArgumentChecker` class ([rqalpha/utils/arg_checker.py:41-375]()) provides a fluent interface for building validation rules:

```mermaid
classDiagram
    class ArgumentChecker {
        -_arg_name: str
        -_pre_check: bool
        -_rules: list
        +is_instance_of(types)
        +is_valid_instrument(valid_types)
        +is_listed_instrument()
        +is_valid_stock()
        +is_valid_future()
        +is_number()
        +is_in(valid_values)
        +are_valid_fields(valid_fields)
        +is_valid_date()
        +is_greater_than(low)
        +is_less_than(high)
        +is_valid_interval()
        +is_valid_frequency()
        +verify(func_name, call_args)
    }
    
    class ApiArgumentsChecker {
        -_rules: OrderedDict
        +pre_check_rules
        +post_check_rules
        +check(func, args, kwargs)
    }
    
    class RQInvalidArgument {
        <<exception>>
    }
    
    ArgumentChecker --> RQInvalidArgument : raises
    ApiArgumentsChecker --> ArgumentChecker : contains
```

**Key Methods:**

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `is_instance_of(types)` | Check type matches | `.is_instance_of((int, float))` |
| `is_valid_instrument(types)` | Validate instrument or order_book_id | `.is_valid_instrument([INSTRUMENT_TYPE.CS])` |
| `is_number()` | Ensure numeric value | `.is_number()` |
| `is_in(values)` | Check value in set | `.is_in(['DAY', 'LIMIT'])` |
| `is_greater_than(low)` | Validate range | `.is_greater_than(0)` |
| `are_valid_fields(fields)` | Validate field names | `.are_valid_fields(['open', 'close'])` |
| `deprecated(hint)` | Warn on deprecated params | `.deprecated("use new_param instead")` |

**Sources:** [rqalpha/utils/arg_checker.py:41-375]()

### Validation Rules Catalog

The following validation rules are implemented:

| Rule Method | Validation Logic | Error Type |
|-------------|-----------------|------------|
| `is_instance_of(types)` | `isinstance(value, types)` | RQInvalidArgument |
| `is_valid_instrument()` | Check if string/Instrument exists in Environment | RQInvalidArgument |
| `is_listed_instrument()` | Check `instrument.listed == True` | RQInvalidArgument |
| `is_valid_stock()` | Check `instrument.type in INST_TYPE_IN_STOCK_ACCOUNT` | RQInvalidArgument |
| `is_valid_future()` | Check `instrument.type == INSTRUMENT_TYPE.FUTURE` | RQInvalidArgument |
| `is_number()` | `float(value)` succeeds | RQInvalidArgument |
| `is_in(valid_values)` | `value in valid_values` | RQInvalidArgument |
| `are_valid_fields(fields)` | Check field names against valid set | RQInvalidArgument |
| `is_valid_date()` | Parse as date/datetime | RQInvalidArgument |
| `is_greater_than(low)` | `value > low` | RQInvalidArgument |
| `is_less_than(high)` | `value < high` | RQInvalidArgument |
| `is_greater_or_equal_than(low)` | `value >= low` | RQInvalidArgument |
| `is_less_or_equal_than(high)` | `value <= high` | RQInvalidArgument |
| `is_valid_interval()` | Format: '1d', '3m', '4q', '2y' | RQInvalidArgument |
| `is_valid_frequency()` | Format: '1m', '5m', '1d', '1w' | RQInvalidArgument |
| `is_valid_quarter()` | Format: '2012q3' | RQInvalidArgument |

**Sources:** [rqalpha/utils/arg_checker.py:47-360]()

### Integration with API Functions

The `apply_rules` decorator ([rqalpha/utils/arg_checker.py:442-456]()) integrates validation with API functions:

```python
@apply_rules(
    verify_that('order_book_id').is_valid_instrument(),
    verify_that('amount').is_number().is_greater_than(0),
    verify_that('style').is_instance_of((MarketOrder, LimitOrder))
)
def order_shares(order_book_id, amount, price=None, style=None):
    # Function implementation
    pass
```

**Validation Flow:**

```mermaid
sequenceDiagram
    participant User as "User Strategy"
    participant Wrapper as "@apply_rules wrapper"
    participant ApiChecker as "ApiArgumentsChecker"
    participant PreCheck as "Pre-Check Rules"
    participant Func as "API Function"
    participant PostCheck as "Post-Check Rules"
    
    User->>Wrapper: order_shares('000001.XSHE', 100)
    Wrapper->>ApiChecker: check(func, args, kwargs)
    ApiChecker->>ApiChecker: get_call_args() via inspect
    
    ApiChecker->>PreCheck: Verify each pre_check rule
    PreCheck->>PreCheck: is_valid_instrument('000001.XSHE')
    PreCheck->>PreCheck: is_number(100)
    
    alt Pre-check fails
        PreCheck-->>User: Raise RQInvalidArgument
    end
    
    PreCheck->>Func: Execute function
    
    alt Function raises exception
        Func->>PostCheck: Verify post_check rules
        PostCheck->>PostCheck: Attempt validation
        alt Post-check identifies invalid arg
            PostCheck-->>User: Raise RQInvalidArgument with tb
        else System error
            PostCheck-->>User: Raise original exception
        end
    else Success
        Func-->>User: Return result
    end
```

**Pre-Check vs Post-Check:**

- **Pre-Check Rules** (`pre_check=True`): Validated before function execution, providing fast-fail behavior for obviously invalid arguments.
- **Post-Check Rules** (`pre_check=False`, default): Only validated if the function raises an exception, helping diagnose whether the error was due to invalid arguments or a system issue.

**Sources:** [rqalpha/utils/arg_checker.py:377-456]()

### Error Message Generation

The validation system generates detailed, localized error messages:

```python
# Example from is_valid_instrument
raise RQInvalidArgument(
    _(u"function {}: invalid {} argument, expected a {}, got {} (type: {})")
    .format(func_name, self._arg_name, instrument_info, value, type(value))
)
```

Error messages include:
- Function name where validation failed
- Argument name being validated
- Expected type/value
- Actual value provided
- Actual type of the value

The `_()` function provides internationalization support for error messages ([rqalpha/utils/arg_checker.py:32]()).

**Sources:** [rqalpha/utils/arg_checker.py:48-74]()

### Example Usage in Trading APIs

Example validation from stock trading API:

```python
verify_that('order_book_id').is_valid_stock()
verify_that('amount').is_number().is_greater_than(0)
verify_that('price').is_number().is_greater_than(0)
```

Example validation from data query API:

```python
verify_that('order_book_ids').are_valid_instruments()
verify_that('fields').are_valid_fields(['open', 'close', 'high', 'low', 'volume'])
verify_that('frequency').is_valid_frequency()
```

This system ensures that invalid arguments are caught early with clear error messages, improving the developer experience and reducing debugging time.

**Sources:** [rqalpha/utils/arg_checker.py:86-220]()

---

## Development Setup

### Package Configuration

RQAlpha uses setuptools for package management with the following structure:

**Entry Point** ([setup.py:71-75]()):
```python
entry_points={
    "console_scripts": [
        "rqalpha = rqalpha.__main__:entry_point"
    ]
}
```

This creates the `rqalpha` command-line tool that invokes the `entry_point` function in `rqalpha/__main__.py`.

**Package Data** ([setup.py:58-64]()):
```python
package_data={
    'rqalpha': ['*.yml',
                'examples/*.*', 'examples/data_source/*.*', 'examples/extend_api/*.*',
                'resource/*.*', 'utils/translations/zh_Hans_CN/LC_MESSAGES/*',
                "mod/rqalpha_mod_sys_analyser/report/templates/*.xlsx",
                ],
}
```

Included non-Python files:
- Configuration templates (`*.yml`)
- Example strategies and mods
- Translation files for i18n
- Excel templates for report generation

**Sources:** [setup.py:48-89]()

### Python Version Support

RQAlpha supports Python 3.6-3.13 ([setup.py:76-89]()):

```python
classifiers=[
    'Programming Language :: Python',
    'Operating System :: OS Independent',
    'Programming Language :: Python :: 3.6',
    'Programming Language :: Python :: 3.7',
    'Programming Language :: Python :: 3.8',
    'Programming Language :: Python :: 3.9',
    'Programming Language :: Python :: 3.10',
    'Programming Language :: Python :: 3.11',
    'Programming Language :: Python :: 3.12',
    'Programming Language :: Python :: 3.13',
],
python_requires=">=3.6"
```

**Sources:** [setup.py:76-89]()

### Version Management

RQAlpha uses `versioneer` for automatic version management from git tags ([setup.py:16-51]()):

```python
import versioneer

setup(
    name='rqalpha',
    version=versioneer.get_version(),
    cmdclass=versioneer.get_cmdclass(),
    ...
)
```

This eliminates the need to manually update version numbers in the codebase.

**Sources:** [setup.py:16-51]()

### Development Artifacts

The `.gitignore` file excludes development artifacts ([.gitignore:1-25]()):

| Pattern | Purpose |
|---------|---------|
| `/*.egg-info`, `dist/`, `build/` | Build artifacts |
| `.cache/`, `__pycache__`, `*.pyc` | Python cache files |
| `*.c`, `*.so` | Compiled extensions |
| `*.pk`, `*.h5`, `*.bcolz` | Data files |
| `bundle/`, `persist/` | Runtime data directories |
| `.coverage`, `rqalpha_test_coverage_report/` | Test coverage data |
| `.tox`, `.env` | Testing/virtual environment |
| `.idea`, `.vscode` | IDE configuration |

**Sources:** [.gitignore:1-25]()

---

## Best Practices

### For Contributors

1. **Test Before Submitting**: Run the full test suite locally with `python -m pytest` before submitting pull requests.

2. **Check Python Version Compatibility**: If adding dependencies, ensure they work across Python 3.7-3.13 and add appropriate version constraints.

3. **Use Argument Validation**: When adding new API functions, apply `@apply_rules` decorators with appropriate validation rules from `ArgumentChecker`.

4. **Maintain Bundle Compatibility**: If modifying data structures, ensure backward compatibility with existing bundles or provide migration tools.

5. **Update Tests**: Add test coverage for new features and ensure existing tests pass.

### For Mod Developers

1. **Validate Arguments**: Use the `apply_rules` decorator when exposing APIs through mods (see [Creating Custom Mods](#10.2)).

2. **Test with Multiple Python Versions**: If distributing mods, test with at least Python 3.7 and 3.11/3.12 to ensure numpy 1.x and 2.x compatibility.

3. **Document Dependencies**: Clearly specify any additional dependencies required by your mod.

### For Strategy Developers

1. **Understand Error Messages**: The argument validation system provides detailed error messages. Read them carefully to identify issues with API calls.

2. **Check Instrument Validity**: Many validation errors occur from invalid order_book_ids. Use the instruments API to verify symbols exist.

3. **Review API Documentation**: Refer to the Trading API sections ([Stock Trading API](#5.1), [Futures Trading API](#5.2)) for valid argument types and ranges.