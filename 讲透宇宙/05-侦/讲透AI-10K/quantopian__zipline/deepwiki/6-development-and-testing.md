<!-- source: DeepWiki mcp.deepwiki.com · repo quantopian/zipline · page 6 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.travis.yml](.travis.yml)
- [ci/appveyor/install.ps1](ci/appveyor/install.ps1)
- [ci/appveyor/run_with_env.cmd](ci/appveyor/run_with_env.cmd)
- [ci/make_conda_packages.py](ci/make_conda_packages.py)
- [ci/travis/overwrite_requirements.sh](ci/travis/overwrite_requirements.sh)
- [etc/conda_build_matrix.py](etc/conda_build_matrix.py)
- [etc/dev-install](etc/dev-install)
- [tests/data/test_dispatch_bar_reader.py](tests/data/test_dispatch_bar_reader.py)
- [tests/test_api_shim.py](tests/test_api_shim.py)
- [tests/test_bar_data.py](tests/test_bar_data.py)
- [tests/test_data_portal.py](tests/test_data_portal.py)
- [tests/test_history.py](tests/test_history.py)
- [zipline/_protocol.pyx](zipline/_protocol.pyx)
- [zipline/data/data_portal.py](zipline/data/data_portal.py)
- [zipline/testing/__init__.py](zipline/testing/__init__.py)
- [zipline/testing/core.py](zipline/testing/core.py)
- [zipline/testing/fixtures.py](zipline/testing/fixtures.py)

</details>



This page provides a comprehensive guide to developing and testing code within the Zipline codebase. It covers setting up a development environment, understanding the testing framework, running tests, and working with the continuous integration systems. For information about specific API components, see [Core Architecture](#2).

## Setting Up a Development Environment

Zipline uses a carefully managed dependency setup to ensure consistent behavior across environments. The development installation process is streamlined through a dedicated script.

### Development Installation

To set up a development environment, use the `etc/dev-install` script. This script:

1. Installs a specific version of pip and setuptools
2. Installs any external requirements specified in `EXTERNAL_REQUIREMENTS` environment variable
3. Installs build requirements from `etc/requirements_build.in` constrained by `etc/requirements_locked.txt`
4. Installs Zipline in development mode with all dependencies

```bash
./etc/dev-install
```

For specialized environments or CI systems, additional arguments can be passed to pip through this script:

```bash
./etc/dev-install --cache-dir=/path/to/cache
```

Sources: [etc/dev-install]()

### Dependency Management

Zipline manages dependencies using pinned requirement files:

- `etc/requirements_locked.txt` - Core dependencies with exact versions
- `etc/requirements_build.in` - Build dependencies
- `etc/requirements_blaze.in` - Additional requirements for Blaze integration

Dependency conflicts are carefully managed to ensure reproducible builds, with some packages requiring specific compilation flags:

```
# bcolz has to be compiled against our specific version of numpy:
# by default, it uses an incompatible pre-compiled binary.
python -m pip install --no-binary=bcolz -e .[all] -r etc/requirements_blaze.in -c etc/requirements_locked.txt $@
```

Sources: [etc/dev-install]()

## Testing Framework Architecture

Zipline has a sophisticated testing framework that extends Python's unittest framework with specialized fixtures for testing financial algorithms and data handling.

```mermaid
classDiagram
    class TestCase {
        +setUp()
        +tearDown()
    }
    class ZiplineTestCase {
        -_class_teardown_stack
        -_instance_teardown_stack
        +init_class_fixtures()
        +init_instance_fixtures()
        +enter_class_context()
        +enter_instance_context()
        +add_class_callback()
        +add_instance_callback()
    }
    class WithAssetFinder {
        +ASSET_FINDER_EQUITY_SIDS
        +ASSET_FINDER_EQUITY_SYMBOLS
        +asset_finder
        +make_equity_info()
        +make_futures_info()
    }
    class WithDataPortal {
        +data_portal
    }
    class WithTradingCalendars {
        +TRADING_CALENDAR_STRS
        +trading_calendar
        +trading_calendars
    }
    class WithTmpDir {
        +TMP_DIR_PATH
        +tmpdir
    }
    class WithBenchmarkReturns {
        +BENCHMARK_RETURNS
    }
    class CustomTestCase {
        +test_specific_behavior()
    }

    TestCase <|-- ZiplineTestCase
    ZiplineTestCase <|-- WithAssetFinder
    ZiplineTestCase <|-- WithTradingCalendars
    ZiplineTestCase <|-- WithTmpDir
    WithAssetFinder <|-- WithDataPortal
    WithTradingCalendars <|-- WithBenchmarkReturns
    ZiplineTestCase <|-- CustomTestCase
```

Sources: [zipline/testing/fixtures.py:102-256]()

### Base Test Case

The `ZiplineTestCase` class extends Python's unittest framework to provide robust setup and teardown of test fixtures, ensuring proper resource management even when exceptions occur.

Key features:
- Resource cleanup using `ExitStack` to ensure proper cleanup even during failures
- Separate class-level and instance-level fixtures
- Hooks for test classes to initialize their own fixtures
- Automatic attribute cleanup between tests

```python
# No need to override setUp or tearDown. Instead, implement these methods:
def init_class_fixtures(self):
    # Initialize class-level resources
    super(MyTestCase, self).init_class_fixtures()
    # Your class fixture initialization code

def init_instance_fixtures(self):
    # Initialize per-test resources
    super(MyTestCase, self).init_instance_fixtures()
    # Your instance fixture initialization code
```

Sources: [zipline/testing/fixtures.py:102-256](), [zipline/testing/fixtures.py:715-758]()

### Fixture Mixins

Zipline provides a rich set of mixin classes that can be combined to create test environments with specific capabilities:

```mermaid
graph TD
    subgraph "Core Test Infrastructure"
        ZTC["ZiplineTestCase"]
        WDD["WithDefaultDateBounds"]
        WL["WithLogger"]
    end

    subgraph "Asset System Fixtures"
        WAF["WithAssetFinder"]
        WTC["WithTradingCalendars"]
        WBR["WithBenchmarkReturns"]
        WSP["WithSimParams"]
        WTS["WithTradingSessions"]
    end

    subgraph "Data Fixtures"
        WEDBD["WithEquityDailyBarData"]
        WFDBD["WithFutureDailyBarData"]
        WBEDBS["WithBcolzEquityDailyBarReader"]
        WBEDBS["WithBcolzEquityDailyBarWriter"]
        WDP["WithDataPortal"]
    end

    subgraph "Storage Fixtures"
        WTD["WithTmpDir"]
        WITD["WithInstanceTmpDir"]
    end

    ZTC --> WDD
    ZTC --> WL
    WDD --> WAF
    WDD --> WTC
    WTC --> WBR
    WDD --> WSP
    WDD --> WTS
    WAF --> WEDBD
    WAF --> WFDBD
    WEDBD --> WBEDBS
    WTD --> WBEDBS
    WDP -.-> WBEDBS
    WDP -.-> WEDBD
    WDP -.-> WFDBD
```

Sources: [zipline/testing/fixtures.py:293-989]()

Key fixture mixins include:

1. **WithAssetFinder** - Provides an asset finder with equity and future data
2. **WithTradingCalendars** - Sets up trading calendars for different assets
3. **WithDataPortal** - Creates a data portal for accessing market data
4. **WithTmpDir** - Creates temporary directories for test data
5. **WithBenchmarkReturns** - Provides benchmark return data for performance testing

These mixins can be combined to create specialized test cases:

```python
class MyAlgorithmTestCase(WithDataPortal, WithBenchmarkReturns, ZiplineTestCase):
    # Your tests that need data access and benchmark returns
```

Sources: [zipline/testing/fixtures.py:339-466](), [zipline/testing/fixtures.py:500-557](), [zipline/testing/fixtures.py:715-758]()

### Data Utilities for Testing

Zipline provides helper functions for creating realistic test data:

| Function | Description |
|----------|-------------|
| `create_minute_bar_data` | Generate minute bar data for assets |
| `create_daily_bar_data` | Generate daily bar data for assets |
| `create_minute_df_for_asset` | Create DataFrame of minute data for a single asset |
| `create_daily_df_for_asset` | Create DataFrame of daily data for a single asset |
| `make_simple_equity_info` | Create basic equity metadata |
| `write_minute_data` | Write minute bar data to disk |
| `write_daily_data` | Write daily bar data to disk |

Sources: [zipline/testing/core.py:423-525](), [zipline/testing/core.py:527-599]()

## Writing Tests

### Test Case Lifecycle

The Zipline test framework follows a structured lifecycle for setting up and tearing down test fixtures:

```mermaid
sequenceDiagram
    participant TestRunner
    participant ZiplineTestCase
    participant Mixins
    participant TestCase

    TestRunner->>ZiplineTestCase: setUpClass()
    ZiplineTestCase->>Mixins: init_class_fixtures()
    Mixins->>ZiplineTestCase: enter_class_context()
    Note over ZiplineTestCase,Mixins: Class-level fixtures initialized
    
    loop For each test method
        TestRunner->>ZiplineTestCase: setUp()
        ZiplineTestCase->>Mixins: init_instance_fixtures()
        Mixins->>ZiplineTestCase: enter_instance_context()
        Note over ZiplineTestCase,Mixins: Instance-level fixtures initialized
        
        ZiplineTestCase->>TestCase: test_method()
        Note over TestCase: Test runs
        
        TestRunner->>ZiplineTestCase: tearDown()
        ZiplineTestCase->>ZiplineTestCase: _instance_teardown_stack.close()
        Note over ZiplineTestCase: Instance-level fixtures cleaned up
    end
    
    TestRunner->>ZiplineTestCase: tearDownClass()
    ZiplineTestCase->>ZiplineTestCase: _class_teardown_stack.close()
    Note over ZiplineTestCase: Class-level fixtures cleaned up
```

Sources: [zipline/testing/fixtures.py:122-171](), [zipline/testing/fixtures.py:203-232]()

### Example Test Case

Here's an example of a typical test case in Zipline:

```python
class TestMinuteBarData(WithCreateBarData,
                        WithBarDataChecks,
                        WithDataPortal,
                        ZiplineTestCase):
    START_DATE = pd.Timestamp('2016-01-05', tz='UTC')
    END_DATE = pd.Timestamp('2016-01-07', tz='UTC')
    ASSET_FINDER_EQUITY_SIDS = 1, 2, 3, 4, 5

    @classmethod
    def make_equity_minute_bar_data(cls):
        # Create test data
        for sid in (1, cls.SPLIT_ASSET_SID):
            yield sid, create_minute_df_for_asset(...)

    def test_current_session(self):
        # Get minutes for testing
        minutes = self.trading_calendar.minutes_for_session(self.START_DATE)
        
        # Test behavior
        for minute in minutes:
            bar_data = self.create_bardata(lambda: minute)
            self.assertEqual(
                self.trading_calendar.minute_to_session_label(minute),
                bar_data.current_session
            )
```

Sources: [tests/test_bar_data.py:108-160](), [tests/test_bar_data.py:209-247]()

### Testing Patterns

#### 1. Data Generation and Verification

Many tests verify data access and transformation by:
1. Creating realistic test data with helper functions
2. Accessing the data through the API under test
3. Verifying the returned values against expected results

```python
def test_history_in_initialize(self):
    algo_text = dedent(
        """\
        from zipline.api import history

        def initialize(context):
            history([1], 10, '1d', 'price')

        def handle_data(context, data):
            pass
        """
    )
    algo = self.make_algo(script=algo_text)
    with self.assertRaises(HistoryInInitialize):
        algo.run()
```

Sources: [tests/test_history.py:610-624]()

#### 2. Parameter Space Testing

For testing components with many configuration options, Zipline uses parameter space testing:

```python
@parameter_space(
    dtype_name=['float64', 'datetime64[ns]'],
    seed=[1, 2],
    domain=[GENERIC, US_EQUITIES]
)
def test_randomized_loader(self, dtype_name, seed, domain):
    dtype = np.dtype(dtype_name)
    loader = make_seeded_random_loader(
        constants={},
        seed=seed,
        domain=domain,
        columns=[TestingDataSet.column],
        dtype=dtype,
    )
    # Test with parameters
```

Sources: [zipline/testing/core.py:32-37]()

#### 3. Pipeline Tests

Testing the Pipeline API often involves creating a custom pipeline, running it, and verifying results:

```python
class SomeFactor(CustomFactor):
    inputs = [USEquityPricing.close]
    window_length = 10

def test_pipeline_factor(self):
    pipeline = Pipeline({
        'factor': SomeFactor(),
    }, domain=US_EQUITIES)
    
    result = self.run_pipeline(pipeline, start_date, end_date)
    expected = # ... calculate expected result
    assert_frame_equal(result, expected)
```

Sources: [zipline/testing/fixtures.py]()

## Continuous Integration

Zipline uses multiple CI systems to ensure quality across different platforms and Python versions.

### Travis CI (Linux/macOS)

Travis CI runs tests on Linux with multiple Python and Pandas versions:

```mermaid
flowchart TD
    push["Push to GitHub"] --> travis["Travis CI Triggered"]
    travis --> setup["Setup Environment:
    - Install Miniconda
    - Create test environment
    - Install dependencies"]
    setup --> build["Build conda packages"]
    build --> test["Run Tests:
    - Flake8 style checks
    - Nosetests with coverage"]
    test --> cov["Upload coverage to Coveralls"]
    test --> |Master branch only| upload["Upload to Anaconda.org"]
```

Travis tests multiple configurations:
- Python 2.7 with pandas 0.18.1
- Python 3.5 with pandas 0.18.1
- Python 3.5 with pandas 0.22.0
- Python 3.6 with pandas 0.22.0

Sources: [.travis.yml]()

### AppVeyor (Windows)

AppVeyor ensures compatibility with Windows environments:

```mermaid
flowchart TD
    push["Push to GitHub"] --> appveyor["AppVeyor CI Triggered"]
    appveyor --> setup["Setup Environment:
    - Install Miniconda
    - Create test environment
    - Install dependencies"]
    setup --> build["Build conda packages"]
    build --> test["Run Tests:
    - Flake8 style checks
    - Nosetests (subset)"]
    test --> |Master branch only| upload["Upload to Anaconda.org"]
```

AppVeyor tests similar configurations to Travis CI, but on Windows platforms.

Sources: [.appveyor.yml](), [ci/appveyor/install.ps1]()

### Conda Package Building

Both CI systems build conda packages for distribution:

```mermaid
flowchart TD
    subgraph "CI System"
        start["CI Script"] --> build["Build base dependencies"]
        build --> pkg["Build zipline package"]
        pkg --> test["Test installability"]
        test --> |Master branch only| upload["Upload to Anaconda.org"]
    end
    
    subgraph "Matrix Configurations"
        py27["Python 2.7 + pandas 0.18.1"]
        py35old["Python 3.5 + pandas 0.18.1"]
        py35new["Python 3.5 + pandas 0.22.0"]
        py36["Python 3.6 + pandas 0.22.0"]
    end
    
    start --> py27 & py35old & py35new & py36
```

The package building process:
1. Builds dependency packages with `conda build`
2. Builds the Zipline package
3. Tests installing the package in a new environment
4. Uploads to Anaconda.org (for master branch)

Sources: [.travis.yml:53-104](), [ci/make_conda_packages.py](), [.appveyor.yml:90-104]()

## Running Tests Locally

To run the test suite locally:

### Using Nose

```bash
# Run all tests
nosetests

# Run specific test file
nosetests tests/test_history.py

# Run specific test
nosetests tests/test_history.py:TestMinuteEquityHistoryTestCase.test_history_in_initialize
```

### Style Checks

```bash
# Run flake8 style checks
flake8 zipline tests
```

Sources: [.travis.yml:92-93]()

## Common Issues and Troubleshooting

### Test Isolation

Zipline tests are designed for isolation. Each test should clean up after itself, but failures can sometimes leave artifacts in the test environment. If you encounter unexplained test failures, try:

1. Removing any temporary directories created by tests
2. Ensuring that you're using the exact versions of dependencies specified in requirements files
3. Running tests in isolation with `nosetests path/to/test.py`

### Environment Inconsistencies

When working with multiple Python environments, ensure you're using the correct environment for both development and testing. Common issues include:

1. Using system packages instead of the environment-specific ones
2. Mixing pip and conda packages
3. Missing compiled extensions due to platform differences

### CI Failures

If CI fails but tests pass locally:

1. Check for platform-specific issues (Windows vs. Linux)
2. Verify dependency versions match CI configuration
3. Look for race conditions or timing-dependent tests

---

