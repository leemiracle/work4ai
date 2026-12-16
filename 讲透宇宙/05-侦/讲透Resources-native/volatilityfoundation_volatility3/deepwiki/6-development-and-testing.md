<!-- source: DeepWiki mcp.deepwiki.com · repo volatilityfoundation/volatility3 · page 6 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/build-pypi.yml](.github/workflows/build-pypi.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/install.yml](.github/workflows/install.yml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.readthedocs.yml](.readthedocs.yml)
- [MANIFEST.in](MANIFEST.in)
- [test/README.md](test/README.md)
- [test/conftest.py](test/conftest.py)
- [test/known_files.json](test/known_files.json)
- [test/plugins/linux/__init__.py](test/plugins/linux/__init__.py)
- [test/plugins/linux/linux.py](test/plugins/linux/linux.py)
- [test/plugins/windows/windows.py](test/plugins/windows/windows.py)
- [test/test_volatility.py](test/test_volatility.py)
- [volatility3/framework/plugins/windows/joblinks.py](volatility3/framework/plugins/windows/joblinks.py)

</details>



This page provides guidance for developers contributing to Volatility3, including setting up a development environment, working with the testing framework, and understanding the continuous integration processes. For information about using Volatility3 as an end user, see [Command Line Interface](#5).

## 1. Development Environment Setup

Setting up a proper development environment is the first step to contributing to Volatility3.

### 1.1 Prerequisites

- Python 3.8-3.11 (the framework is tested across these versions)
- Git for version control
- Pip for package management

### 1.2 Installation for Development

To install Volatility3 in development mode:

```bash
# Clone the repository
git clone https://github.com/volatilityfoundation/volatility3.git
cd volatility3

# Install in development mode with test dependencies
pip install -e .[test]
```

This installs Volatility3 in "editable" mode, allowing you to make changes to the code without reinstalling.

Sources: [.github/workflows/install.yml:23-27]()

## 2. Testing Framework

Volatility3 uses pytest for testing. The tests are organized by operating system and plugin type, with helper functions to simplify test creation.

```mermaid
graph TD
    subgraph "Test Framework Structure"
        TestRoot["test/ directory"]
        TestUtilities["test_volatility.py<br>Main Test Utilities"]
        ConfTest["conftest.py<br>pytest Configuration"]
        
        TestWindows["plugins/windows/<br>Windows Tests"]
        TestLinux["plugins/linux/<br>Linux Tests"]
        TestMac["Mac Tests<br>(Future)"]
        
        KnownFiles["known_files.json<br>Test Data"]
    end
    
    TestRoot --> TestUtilities
    TestRoot --> ConfTest
    TestRoot --> TestWindows
    TestRoot --> TestLinux
    TestRoot --> TestMac
    TestRoot --> KnownFiles
    
    TestUtilities --> |"imports"| runvol["runvol()<br>Run vol.py"]
    TestUtilities --> |"imports"| runvol_plugin["runvol_plugin()<br>Run specific plugin"]
    TestUtilities --> |"imports"| basic_volshell_test["basic_volshell_test()<br>Test volshell"]
    TestUtilities --> |"imports"| match_output_row["match_output_row()<br>Verify output"]
    
    TestWindows --> WindowsClasses["Test Classes:<br>TestWindowsPslist<br>TestWindowsDlllist<br>etc."]
    TestLinux --> LinuxClasses["Test Classes:<br>TestLinuxPslist<br>TestLinuxLsof<br>etc."]
```

Sources: [test/test_volatility.py:23-45](), [test/conftest.py:1-82]()

### 2.1 Helper Functions

The testing framework provides several helper functions for running Volatility commands and validating their output:

- `runvol()`: Runs the vol.py script with given arguments
- `runvol_plugin()`: Runs a specific plugin against an image
- `runvolshell()`: Tests the volshell interactive environment
- `match_output_row()`: Validates plugin output against expected results

Sources: [test/test_volatility.py:28-178]()

### 2.2 Test Organization

Tests are organized by operating system and plugin:

```mermaid
graph TD
    subgraph "Test Organization"
        Windows["Windows Tests<br>(windows.py)"]
        Linux["Linux Tests<br>(linux.py)"]
        
        WindowsTests["TestWindowsVolshell<br>TestWindowsPslist<br>TestWindowsPSScan<br>TestWindowsDlllist<br>...]
        LinuxTests["TestLinuxVolshell<br>TestLinuxPslist<br>TestLinuxCheckIdt<br>TestLinuxLsmod<br>...]
    end
    
    Windows --> WindowsTests
    Linux --> LinuxTests
    
    WindowsTests --> TestMethods["test_windows_volshell()<br>test_windows_generic_pslist()<br>test_windows_specific_pslist()<br>..."]
    LinuxTests --> LinuxMethods["test_linux_volshell()<br>test_linux_generic_pslist()<br>test_linux_specific_check_syscall()<br>..."]
```

Each test class focuses on a specific plugin or feature, with methods that test different aspects or scenarios.

Sources: [test/plugins/windows/windows.py:10-997](), [test/plugins/linux/linux.py:8-616]()

### 2.3 Running Tests

To run tests, use pytest with the appropriate parameters:

```bash
# Run all Windows tests
pytest ./test/plugins/windows/windows.py --volatility=vol.py --image=path/to/windows.dmp

# Run all Linux tests
pytest ./test/plugins/linux/linux.py --volatility=vol.py --image-dir=./test_images

# Run specific test(s)
pytest ./test/plugins/windows/windows.py -k "test_windows_volshell" --volatility=volshell.py --image=path/to/windows.dmp
```

The framework requires test memory images. Some samples are available from the Volatility Foundation website.

Sources: [.github/workflows/test.yaml:26-55](), [test/README.md:1-29]()

## 3. Test Images and Data

### 3.1 Test Images

The testing process relies on memory images for different operating systems:

```
- Windows images (e.g., win-xp-laptop-2005-06-25.img, win-10_19041-2025_03.dmp)
- Linux images (e.g., linux-sample-1.bin)
- Mac images (coming soon)
```

These can be downloaded from the Volatility Foundation website.

Sources: [.github/workflows/test.yaml:26-36]()

### 3.2 Symbol Tables

Symbol tables are also required for testing:

```
- Windows symbols
- Linux symbols
- Mac symbols (coming soon)
```

The CI pipeline downloads and extracts these automatically.

Sources: [.github/workflows/test.yaml:38-45]()

## 4. Continuous Integration

Volatility3 uses GitHub Actions for continuous integration and code quality assurance.

```mermaid
graph LR
    subgraph "CI/CD Pipeline"
        Push["Git Push/PR"]
        
        subgraph "Quality Checks"
            Black["Black Formatter<br>Check code style"]
            CodeQL["CodeQL Analysis<br>Security scanning"]
        end
        
        subgraph "Functional Tests"
            TestWorkflow["Test Workflow<br>Run all tests"]
            InstallTest["Installation Test<br>Test pip install"]
        end
        
        subgraph "Packaging"
            BuildPyPI["Build PyPI<br>Create distribution"]
        end
    end
    
    Push --> Black
    Push --> CodeQL
    Push --> TestWorkflow
    Push --> InstallTest
    Push --> BuildPyPI
    
    TestWorkflow --> WindowsTests["Windows Tests<br>Pslist, DllList, etc."]
    TestWorkflow --> LinuxTests["Linux Tests<br>Pslist, Lsmod, etc."]
    TestWorkflow --> VolshellTests["Volshell Tests"]
```

### 4.1 GitHub Actions Workflows

Volatility3 uses several GitHub Actions workflows:

- **Test Workflow**: Runs tests on Windows and Linux memory images
- **Installation Test**: Ensures Volatility3 can be installed and run on different Python versions
- **Build PyPI**: Creates PyPI distribution packages
- **Black Formatter**: Checks code style compliance
- **CodeQL Analysis**: Performs security and quality scanning

Sources: [.github/workflows/test.yaml:1-64](), [.github/workflows/install.yml:1-28](), [.github/workflows/build-pypi.yml:1-44](), [.github/workflows/black.yml:1-16](), [.github/workflows/codeql.yml:1-74]()

### 4.2 Workflow Configuration

The test workflow installs dependencies, downloads test images and symbols, and runs tests for both volshell and the main vol.py script.

```yaml
# Test sequence
- Install dependencies (pip install .[test])
- Download test images
- Extract symbol tables
- Run volshell tests
- Run vol.py plugin tests
- Clean up
```

Sources: [.github/workflows/test.yaml:17-63]()

## 5. Code Style and Quality

### 5.1 Black Formatter

Volatility3 uses the Black formatter to maintain consistent code style. All code should pass Black formatting checks.

```bash
# Format code with Black
black ./volatility3

# Check if code passes formatting (used in CI)
black --check --diff --verbose ./volatility3
```

Sources: [.github/workflows/black.yml:9-15]()

### 5.2 Security Analysis

The codebase is analyzed using GitHub's CodeQL, which checks for security vulnerabilities and code quality issues.

Sources: [.github/workflows/codeql.yml:12-74]()

## 6. Creating Tests

When developing new features or plugins, it's important to create corresponding tests. Here's a template for creating a new plugin test:

```python
class TestMyPlugin:
    def test_my_plugin_functionality(self, volatility, python, image):
        # Run the plugin
        rc, out, _err = test_volatility.runvol_plugin(
            "namespace.myplugin.MyPlugin", 
            image, 
            volatility, 
            python,
            # Optional arguments for the plugin
            pluginargs=("--option", "value")
        )
        
        # Verify the result
        assert rc == 0  # Command should succeed
        assert out.find(b"expected_output") != -1  # Output should contain expected string
        assert out.count(b"\n") > 10  # Output should have reasonable number of lines
```

For more complex plugins, additional assertions or more sophisticated output matching might be needed:

```python
# For JSON output testing
def test_my_json_plugin(self, volatility, python, image):
    rc, out, _err = test_volatility.runvol_plugin(
        "namespace.myplugin.MyPlugin", 
        image, 
        volatility, 
        python,
        globalargs=("-r", "json")  # Request JSON output
    )
    
    json_out = json.loads(out)
    expected_row = {
        "Column1": "ExpectedValue1",
        "Column2": "ExpectedValue2"
    }
    
    assert test_volatility.match_output_row(expected_row, json_out)
```

Sources: [test/plugins/windows/windows.py:18-60](), [test/plugins/linux/linux.py:16-27](), [test/test_volatility.py:116-178]()

## 7. Building and Documentation

### 7.1 Building Packages

To build distribution packages for PyPI:

```bash
python -m pip install --upgrade pip build
python -m build
```

This generates both source distributions and wheel files in the `dist/` directory.

Sources: [.github/workflows/build-pypi.yml:29-36]()

### 7.2 Documentation

Documentation is built using Sphinx and Read the Docs:

```bash
# Install documentation dependencies
pip install .[docs]

# Build documentation
cd doc
make html
```

The documentation configuration is in `doc/source/conf.py`.

Sources: [.readthedocs.yml:1-27](), [MANIFEST.in:1-7]()

## 8. Common Development Tasks

Here are some common development tasks and how to approach them:

1. **Adding a new plugin**:
   - Create the plugin file in the appropriate module
   - Add test class in the relevant test file
   - Run tests to verify functionality

2. **Fixing a bug**:
   - Identify the issue
   - Create a test case that demonstrates the bug
   - Fix the code
   - Verify the test passes

3. **Adding support for a new OS or version**:
   - Add symbol tables if needed
   - Extend existing plugins or create new ones
   - Add test images and test cases

Sources: [test/test_volatility.py:1-384](), [volatility3/framework/plugins/windows/joblinks.py:1-135]()