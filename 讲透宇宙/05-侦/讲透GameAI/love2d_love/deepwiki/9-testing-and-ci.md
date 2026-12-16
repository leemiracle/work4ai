<!-- source: DeepWiki mcp.deepwiki.com · repo love2d/love · page 9 Testing and CI · fetched 2026-11-12 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml
- testing/classes/TestMethod.lua
- testing/classes/TestModule.lua
- testing/classes/TestSuite.lua
- testing/conf.lua
- testing/examples/lovetest_runAllTests.html
- testing/examples/lovetest_runAllTests.md
- testing/examples/lovetest_runAllTests.xml
- testing/main.lua
- testing/readme.md
- testing/tests/audio.lua
- testing/tests/data.lua
- testing/tests/filesystem.lua
- testing/tests/graphics.lua
- testing/tests/image.lua
- testing/tests/physics.lua
- testing/tests/sound.lua
- testing/tests/system.lua
- testing/tests/timer.lua
- testing/tests/window.lua
- testing/todo.md

</details>



This document outlines the testing and continuous integration (CI) frameworks used in the LÖVE engine. It explains how tests are structured, how they can be run locally, and how automated testing is implemented across different platforms through GitHub Actions.

## Overview

LÖVE includes a comprehensive testing suite that validates functionality across all engine modules. The tests are written in Lua and run within the LÖVE engine itself. Continuous integration automatically runs these tests on multiple platforms whenever changes are pushed to the repository.

## Testing Framework Architecture

The LÖVE testing system consists of three main components:

1. **TestSuite** - The top-level container that manages all test modules and overall execution
2. **TestModule** - Represents a LÖVE module (like `graphics`, `audio`, etc.) to be tested
3. **TestMethod** - Individual test for a specific function/object within a module

```mermaid
classDiagram
    class TestSuite {
        +modules[]
        +totals[]
        +time
        +runSuite()
        +printResult()
    }
    
    class TestModule {
        +module
        +time
        +passed
        +failed
        +skipped
        +runTests()
        +printResult()
    }
    
    class TestMethod {
        +testmodule
        +method
        +asserts[]
        +waitFrames()
        +waitSeconds()
        +evaluateTest()
        +printResult()
    }
    
    TestSuite "1" o-- "*" TestModule : contains
    TestModule "1" o-- "*" TestMethod : runs
```

Sources: [testing/classes/TestSuite.lua](), [testing/classes/TestModule.lua](), [testing/classes/TestMethod.lua]()

Tests are organized in a hierarchical structure mirroring the LÖVE API itself. Each LÖVE module (e.g., `love.graphics`, `love.audio`) has a corresponding test module that contains tests for all its functions and objects.

### Test Flow Execution

```mermaid
flowchart TD
    A["Test Initialization
    love.test = TestSuite:new()"]
    --> B["Load Modules
    require('tests.module')"]
    --> C["Parse Arguments
    --all, --modules, --method"]
    --> D["Create TestModule objects"]
    --> E["Start TestModule:runTests()"]
    --> F["Create TestMethod
    for each method"]
    --> G["Run test method
    in coroutine"]
    --> H["Evaluate test results
    evaluateTest()"]
    --> I["Update counters
    passed/failed/skipped"]
    --> J["Print results
    to console"]
    --> K["Generate reports
    XML, HTML, Markdown"]
```

Sources: [testing/main.lua](), [testing/classes/TestSuite.lua:61-145]()

## Running Tests Locally

The test suite can be run directly using the LÖVE executable:

- Windows: `& 'c:\Program Files\LOVE\love.exe' PATH_TO_TESTING_FOLDER/main.lua --console`
- macOS: `/Applications/love.app/Contents/MacOS/love PATH_TO_TESTING_FOLDER/main.lua`
- Linux: `./love.AppImage PATH_TO_TESTING_FOLDER/main.lua`

By default, all tests are run for all modules. Specific tests can be targeted using command-line arguments:

- `--modules filesystem,audio` - Run tests for specific modules
- `--method filesystem write` - Run a specific test method

Sources: [testing/readme.md:45-59]()

## Test Assertion Methods

The TestMethod class provides several assertion methods for validating expected behavior:

| Method | Purpose |
| --- | --- |
| `assertEquals(expected, actual, label)` | Verify two values are equal |
| `assertTrue(value, label)` | Verify a value is true |
| `assertFalse(value, label)` | Verify a value is false |
| `assertNotEquals(expected, actual, label)` | Verify two values are not equal |
| `assertRange(actual, min, max, label)` | Verify a value is within a range |
| `assertMatch(list, actual, label)` | Verify a value matches one in a list |
| `assertGreaterEqual(target, actual, label)` | Verify actual ≥ target |
| `assertLessEqual(target, actual, label)` | Verify actual ≤ target |
| `assertObject(obj)` | Verify an object is valid |
| `compareImg(imgdata)` | Compare image output to expected result |

Sources: [testing/classes/TestMethod.lua:56-354]()

## Writing Tests

Each test is a Lua function under the `love.test.[module].[method]` namespace. Tests receive a `test` object for making assertions:

```lua
-- Example test for love.filesystem.read
love.test.filesystem.read = function(test)
  local content, size = love.filesystem.read('resources/test.txt')
  test:assertNotNil(content)
  test:assertEquals('helloworld', content, 'check content match')
  test:assertEquals(10, size, 'check size match')
end
```

Sources: [testing/readme.md:87-102]()

## Graphics Testing

The framework includes special support for testing graphical output by comparing rendered images against expected results:

```mermaid
flowchart TD
    A["Render to canvas"] --> B["Read pixels
    with readbackTexture()"]
    B --> C["Compare with expected image
    compareImg()"]
    C --> D{Match?}
    D -->|Yes| E["Test passes"]
    D -->|No| F["Generate difference image"]
    F --> G["Report failure"]
```

Sources: [testing/classes/TestMethod.lua:266-354](), [testing/tests/graphics.lua]()

## Continuous Integration

LÖVE uses GitHub Actions for continuous integration to automatically build and test the engine on multiple platforms. The workflow is defined in `.github/workflows/main.yml`.

### CI Workflow Overview

```mermaid
flowchart TD
    subgraph "CI Process"
        A["Push to GitHub"] --> B["GitHub Actions triggered"]
        B --> C["Parallel Jobs"]
        C --> D["Linux Build & Test"]
        C --> E["Windows Build & Test"]
        C --> F["macOS Build & Test"]
        C --> G["iOS Simulator Build"]
        C --> H["Android Build"]
        
        D --> I["Generate Test Reports"]
        E --> I
        F --> I
        
        D --> J["Artifact Upload"]
        E --> J
        F --> J
        H --> J
    end
```

Sources: [.github/workflows/main.yml:1-31]()

### Platform-Specific Testing

The CI workflow runs tests on three main platforms with multiple configurations:

| Platform | Configurations | Renderers Tested |
| --- | --- | --- |
| Linux | Ubuntu 22.04, ARM64 | OpenGL, OpenGL ES, Vulkan |
| Windows | x64, ARM64 | OpenGL, OpenGL ES |
| macOS | x64 | OpenGL, Metal |

Each platform job:
1. Sets up the environment
2. Installs dependencies
3. Builds LÖVE
4. Runs tests with each supported renderer
5. Generates test reports
6. Uploads artifacts (binaries, test results)

Sources: [.github/workflows/main.yml:5-154](), [.github/workflows/main.yml:162-384](), [.github/workflows/main.yml:424-513]()

### Test Reporting

For each test run, the framework generates several outputs:

1. Console output with pass/fail status for each test
2. XML report in JUnit format
3. HTML report with visual results for graphics tests
4. Markdown report compatible with GitHub Actions

The CI system uses the `ellraiser/love-test-report` action to publish test results as checks on pull requests.

```mermaid
flowchart TD
    A["Test completion"] --> B["generate XML report"]
    A --> C["generate HTML report"]
    A --> D["generate Markdown report"]
    
    B --> E["Upload as artifact"]
    C --> E
    D --> F["Post to Pull Request"]
    
    subgraph "HTML Report"
        G["Summary statistics"]
        H["Module-level results"]
        I["Method-level results"]
        J["Visual comparisons for graphics tests"]
    end
```

Sources: [testing/classes/TestSuite.lua:142-246](), [.github/workflows/main.yml:77-84]()

## Test Coverage

The test suite covers all LÖVE modules:

| Module | Tests | | Module | Tests |
| --- | --- | --- | --- | --- |
| audio | 31 | | mouse | 18 |
| data | 12 | | physics | 26 |
| event | 4 | | sensor | 1 |
| filesystem | 33 | | sound | 4 |
| font | 7 | | system | 7 |
| graphics | 105 | | thread | 5 |
| image | 5 | | timer | 6 |
| joystick | 6 | | touch | 3 |
| keyboard | 10 | | video | 2 |
| love | 6 | | window | 34 |
| math | 20 | | | |

Some hardware-dependent tests (like joystick input or audio recording) are automatically skipped when run in CI environments.

Sources: [testing/readme.md:24-42](), [testing/tests/audio.lua:13-17]()

## Adding New Tests

To add a new test:

1. Locate the appropriate module file in `testing/tests/`
2. Add a new function under the `love.test.[module].[method]` namespace
3. Use the test object to make assertions
4. For graphics tests, use `compareImg()` to validate visual output

The test will be automatically discovered and run when the test suite is executed.

Sources: [testing/todo.md](), [testing/readme.md:113-114]()

---

