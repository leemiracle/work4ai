<!-- source: DeepWiki mcp.deepwiki.com · repo trelby/trelby · page 7 Testing and Development · fetched 2026-11-12 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml
- README.dev
- debian/links
- doc/refentry.xml
- t.bat
- tests/fixtures/custom-font/Jost-400-Book.ttf
- tests/fixtures/custom-font/LICENSE.md
- tests/test_renderscreenplay.py
- tests/u.py

</details>



This page documents the test framework, development workflow, and continuous integration processes for the Trelby codebase. It provides guidelines for developers who want to contribute to Trelby by explaining how to set up a development environment, run and write tests, and understand the testing infrastructure.

For information about the build system and packaging, see [Build and Packaging](#6).

## Test Utilities

Trelby includes a comprehensive set of test utilities in the `tests/u.py` module that simplify the creation of test cases for the application. These utilities provide functions for initializing test environments, creating screenplay objects, and loading test fixtures.

```mermaid
graph TD
    subgraph "Test Utilities (tests/u.py)"
        init["init()"]
        new["new()"]
        fixturePath["fixtureFilePath()"]
        load["load()"]
        loadString["loadString()"]
    end
    
    subgraph "Core Components"
        screenplay["trelby.screenplay.Screenplay"]
        config["trelby.config.ConfigGlobal"]
        misc["trelby.misc"]
        util["trelby.util"]
    end
    
    init --> misc
    init --> util
    new --> init
    new --> screenplay
    new --> config
    load --> init
    load --> fixturePath
    load --> screenplay
    load --> config
    loadString --> init
    loadString --> screenplay
    loadString --> config
```

The key test utility functions include:

- `init()`: Initializes the miscellaneous and utility modules for testing
- `new()`: Creates a new, empty Screenplay object
- `fixtureFilePath()`: Returns the absolute path to a test fixture file
- `load()`: Loads a script from a test fixture file
- `loadString()`: Loads a script from a string

These utilities streamline test creation by handling the initialization and setup of screenplay objects, allowing tests to focus on the functionality being tested.

Sources: [tests/u.py:1-49]()

## Running Tests

Trelby uses pytest as its testing framework. Tests can be run both locally during development and automatically through continuous integration.

### Local Testing

To run the tests locally:

```
pytest
```

For Windows users, there is a simple batch file `t.bat` that runs Trelby in test mode with a sample screenplay:

```
python3 trelby.py --test trelby/sample.trelby
```

### Test Mode

The `--test` command-line argument runs Trelby in test mode, which has several differences from normal operation:

1. No splash window is displayed on startup
2. Configuration and state files are stored in `.trelby` in the current directory instead of global locations
3. Special characters activate debugging functions:
   - "§": Load "sample.trelby"
   - "½": Call function MyCtrl.cmdTest
   - "°": Run speed tests

Test mode is intended for development and debugging purposes, making it easier to test changes without affecting the normal user experience.

Sources: [README.dev:71-105](), [t.bat:1-2]()

## Writing Tests

Tests for Trelby are located in the `tests` directory and follow the pytest convention. Here's an example of how tests are structured:

```python
# Example test from tests/test_renderscreenplay.py
import tests.u as u
import trelby.util as util

def testRenderScreenplay() -> None:
    sp = u.load()
    data = sp.generatePDF(True)

    assert len(data) > 200
    assert data[:8] == util.toLatin1("%PDF-1.5")
```

When writing tests:

1. Import the test utilities module with `import tests.u as u`
2. Use the utilities to set up test conditions (e.g., `u.load()` to load a test screenplay)
3. Call the functions you want to test
4. Use assertion statements to verify the expected behavior

Custom fixtures, such as fonts for testing PDF generation, are stored in the `tests/fixtures` directory and can be accessed using the `u.fixtureFilePath()` function.

Sources: [tests/test_renderscreenplay.py:1-24]()

## Development Setup

To run Trelby from source code for development purposes, you'll need to set up a development environment.

```mermaid
flowchart TD
    subgraph "Development Setup"
        install["Install Dependencies"]
        prepare["Prepare Data Files"]
        run["Run in Test Mode"]
        modify["Modify Code"]
        test["Run Tests"]
    end
    
    install --> prepare
    prepare --> run
    run --> modify
    modify --> test
    test --> modify
```

### Requirements

Trelby development requires:

- Python 3.x
- wxWidgets (3.x) with Python bindings (wxPython)
- lxml Python library
- mock Python library
- xsltproc (for building the manual)

### Preparing Data Files

Before running Trelby from source, you need to prepare several data files:

1. Name list:
   ```
   make names.txt.gz
   ```

2. Dictionary:
   ```
   make dict_en.dat.gz
   ```

3. Manual:
   ```
   make manual.html
   ```

4. Manpage:
   ```
   make trelby.1.gz
   ```

You can prepare all files at once with:
```
make dist
```

This command also generates a Linux distribution package, which you can ignore for development purposes.

Sources: [README.dev:1-38]()

## Continuous Integration

Trelby uses GitHub Actions for continuous integration to automatically test code changes across multiple Python versions.

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        push["Push to main or PR"]
        setup["Setup Python Matrix"]
        installDeps["Install Dependencies"]
        cache["Cache Dependencies"]
        runTests["Run pytest"]
    end
    
    push --> setup
    setup --> installDeps
    installDeps --> cache
    cache --> runTests
```

The workflow defined in `.github/workflows/main.yml`:

1. Triggers on pushes to the main branch and pull requests
2. Runs tests on multiple Python versions (3.9, 3.10, 3.11, 3.12, 3.13)
3. Sets up the appropriate Python version
4. Installs Linux dependencies (libgtk-3-dev, libsdl2-2.0, libwxgtk3.2-dev)
5. Installs Python dependencies from requirements.txt
6. Runs pytest to execute all tests

The CI pipeline helps maintain code quality by ensuring that changes don't break functionality across different Python versions and environments.

Sources: [.github/workflows/main.yml:1-54]()

### Python Version Support

Trelby supports multiple Python versions, as defined in the CI configuration:

| Python Version | Status |
|----------------|--------|
| 3.9            | Tested |
| 3.10           | Tested |
| 3.11           | Tested |
| 3.12           | Tested |
| 3.13           | Tested |

This ensures that Trelby remains compatible with a range of Python versions, making it more accessible to users and developers.

Sources: [.github/workflows/main.yml:14-15]()

## Test Structure

The test framework follows a hierarchical structure with utilities, test cases, and fixtures.

```mermaid
graph TD
    subgraph "Test Framework Structure"
        pytest["pytest"]
        testUtils["tests/u.py"]
        testCases["Test Cases (tests/*.py)"]
        fixtures["Test Fixtures (tests/fixtures/*)"]
        conftest["conftest.py (if present)"]
    end
    
    pytest --> testCases
    testCases --> testUtils
    testUtils --> fixtures
    pytest --> conftest
```

### Test Fixtures

Fixtures are predefined test data used to create consistent test environments. Trelby test fixtures include:

1. Sample screenplays (e.g., `test.trelby`)
2. Custom fonts for testing PDF generation
3. Other resources needed for tests

These fixtures are stored in the `tests/fixtures` directory and can be accessed using the `u.fixtureFilePath()` function in the test utilities.

Sources: [tests/u.py:29-32](), [tests/fixtures/custom-font/LICENSE.md:1-80]()

## Best Practices for Development

When developing features or fixing bugs for Trelby, consider these best practices:

1. **Run in test mode**: Use the `--test` flag to develop and debug without affecting your normal configuration
2. **Write tests**: Create tests for new features and bug fixes to ensure they work as expected
3. **Verify multiple Python versions**: If possible, test with multiple Python versions locally before submitting changes
4. **Prepare data files**: Always run the appropriate `make` commands when working with changes that affect the name list, dictionary, manual, or manpage
5. **Check CI results**: After pushing changes, verify that the GitHub Actions workflow passes for all Python versions

Following these practices helps maintain code quality and ensures that Trelby continues to work reliably across different environments.

Sources: [README.dev:71-105]()

## Debugging

When debugging Trelby, the test mode provides several special functions that can be helpful:

1. Loading a sample screenplay quickly with the "§" key
2. Running test commands with the "½" key
3. Performing speed tests with the "°" key

Additionally, you can examine how the screenplay model represents and formats content by using the utilities in `tests/u.py` to load and manipulate screenplays programmatically.

Sources: [README.dev:95-105]()

## Documentation

Trelby's documentation is built from XML sources using DocBook. The manual is available in HTML format and is linked to the application's help system.

Development-related documentation includes:

1. `README.dev` - Instructions for developers
2. DocBook XML files in the `doc` directory
3. Man page (generated from XML)

When making changes that affect user-facing functionality, be sure to update the relevant documentation to reflect the changes.

Sources: [doc/refentry.xml:1-130](), [debian/links:1-2]()

---

