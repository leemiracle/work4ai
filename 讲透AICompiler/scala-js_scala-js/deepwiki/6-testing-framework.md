<!-- source: DeepWiki mcp.deepwiki.com · repo scala-js/scala-js · page 6 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TESTING.md](TESTING.md)
- [ir/shared/src/main/scala/org/scalajs/ir/UTF8String.scala](ir/shared/src/main/scala/org/scalajs/ir/UTF8String.scala)
- [junit-plugin/src/main/resources/scalac-plugin.xml](junit-plugin/src/main/resources/scalac-plugin.xml)
- [junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala](junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/Ansi.scala](junit-runtime/src/main/scala/org/scalajs/junit/Ansi.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala](junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/JUnitEvent.scala](junit-runtime/src/main/scala/org/scalajs/junit/JUnitEvent.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala](junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala](junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala](junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala)
- [junit-runtime/src/main/scala/org/scalajs/junit/RunSettings.scala](junit-runtime/src/main/scala/org/scalajs/junit/RunSettings.scala)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [project/NodeJSEnvForcePolyfills.scala](project/NodeJSEnvForcePolyfills.scala)
- [scripts/test-html.js](scripts/test-html.js)
- [test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala](test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala)
- [test-adapter/src/test/scala/org/scalajs/testing/adapter/HTMLRunnerBuilderTest.scala](test-adapter/src/test/scala/org/scalajs/testing/adapter/HTMLRunnerBuilderTest.scala)
- [test-suite/js/src/test/scala/org/scalajs/testsuite/utils/JSUtils.scala](test-suite/js/src/test/scala/org/scalajs/testsuite/utils/JSUtils.scala)

</details>



The Scala.js Testing Framework provides infrastructure for executing tests written in Scala across different JavaScript environments. This page documents the architecture and components of the testing system that allows Scala.js code to be tested in Node.js, browsers, or JSDOM environments.

## Overview

Scala.js includes a comprehensive testing infrastructure that supports multiple testing libraries (JUnit, TestNG, Specs2, ScalaTest) and various JavaScript environments. The framework handles test discovery, execution, and reporting, allowing developers to write tests in familiar Scala testing libraries while running them in JavaScript environments.

### Testing Framework Architecture

```mermaid
flowchart TD
    subgraph "Test Frameworks"
        junitFramework["JUnitFramework"]
        testNGFramework["TestNGFramework"]
        specs2Framework["Specs2Framework"]
        scalaTestFramework["ScalaTestFramework"]
    end
    
    subgraph "Test Execution"
        testAdapter["TestAdapter"]
        junitRunner["JUnitRunner"]
        junitTask["JUnitTask"]
        bootstrapper["Bootstrapper"]
        reporter["Reporter"]
    end
    
    subgraph "JavaScript Environments"
        jsEnv["JavaScript Environment"]
        nodeJSEnv["NodeJSEnv"]
        jsdomEnv["JSDOMEnv"]
        nodeJSEnvForcePolyfills["NodeJSEnvForcePolyfills"]
    end
    
    subgraph "HTML Runner"
        htmlRunnerBuilder["HTMLRunnerBuilder"]
        htmlTestRunner["HTML Test Runner"]
    end
    
    junitFramework --> junitRunner
    junitRunner --> junitTask
    junitTask --> bootstrapper
    junitTask --> reporter
    
    testAdapter --> htmlRunnerBuilder
    htmlRunnerBuilder --> htmlTestRunner
    
    junitTask --> jsEnv
    jsEnv --> nodeJSEnv
    jsEnv --> jsdomEnv
    nodeJSEnv --> nodeJSEnvForcePolyfills
```

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala](), [project/NodeJSEnvForcePolyfills.scala](), [test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala]()

## JUnit Support

Scala.js provides full support for JUnit tests through a custom implementation that integrates with sbt's testing interface. The main components involved in JUnit testing are:

### JUnit Test Execution Flow

```mermaid
sequenceDiagram
    participant SBT as "SBT/Test Runner"
    participant Framework as "JUnitFramework"
    participant Runner as "JUnitRunner"
    participant Task as "JUnitTask"
    participant Bootstrapper as "Bootstrapper"
    participant Reporter as "Reporter"
    
    SBT->>Framework: Create runner
    Framework->>Runner: Create
    SBT->>Runner: tasks(taskDefs)
    Runner->>Task: Create for each taskDef
    SBT->>Task: execute
    Task->>Bootstrapper: loadBootstrapper
    Task->>Reporter: Create
    Task->>Reporter: reportRunStarted
    Task->>Bootstrapper: beforeClass
    Task->>Bootstrapper: tests
    loop For each test
        Task->>Reporter: reportTestStarted
        Task->>Bootstrapper: newInstance
        Task->>Bootstrapper: before
        Task->>Bootstrapper: invokeTest
        Task->>Bootstrapper: after
        Task->>Reporter: reportTestFinished
    end
    Task->>Bootstrapper: afterClass
    Task->>Reporter: reportRunFinished
```

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala](), [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala](), [junit-runtime/src/main/scala/com/novocode/junit/JUnitFramework.scala]()

### Key Components

1. **JUnitFramework**: Implements sbt's `Framework` interface for JUnit tests
   - Located in `com.novocode.junit.JUnitFramework` (forwards to `org.scalajs.junit.JUnitFramework`)
   - Handles test discovery through fingerprinting

2. **JUnitRunner**: Implements sbt's `Runner` interface
   - Creates tasks for each test class
   - Provides methods for task serialization and deserialization

3. **JUnitTask**: The core class responsible for executing JUnit tests
   - Loads a bootstrapper for the test class
   - Orchestrates the test lifecycle (beforeClass, before, test execution, after, afterClass)
   - Handles exceptions and test reporting

4. **Bootstrapper**: Generated for each test class by the Scala.js JUnit compiler plugin
   - Provides methods to instantiate the test class
   - Accesses test methods and handles test lifecycle methods
   - Marked with `@EnableReflectiveInstantiation` annotation to allow runtime reflection

5. **Reporter**: Reports test results
   - Formats test results with appropriate colors
   - Handles output to loggers
   - Creates events for the sbt test framework

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/JUnitTask.scala:37-245](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitRunner.scala:17-34](), [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala:19-246](), [junit-runtime/src/main/scala/org/scalajs/junit/Bootstrapper.scala:28-51](), [junit-plugin/src/main/resources/scalac-plugin.xml]()

## JavaScript Test Environments

Tests can be executed in various JavaScript environments, each with different capabilities and tradeoffs:

### Available Environments

1. **NodeJSEnv**: Executes tests in Node.js
   - Fast execution time
   - No browser-specific APIs by default

2. **JSDOMEnv**: Uses jsdom to simulate a browser environment in Node.js
   - Provides DOM APIs for tests
   - Useful for testing UI components without a browser

3. **NodeJSEnvForcePolyfills**: A special Node.js environment that forces the use of polyfills
   - Disables native implementations of modern JavaScript features
   - Useful for testing compatibility with older JavaScript environments

```mermaid
flowchart TD
    jsEnv["JSEnv (Interface)"]
    nodeJSEnv["NodeJSEnv"]
    jsdomEnv["JSDOMEnv"]
    nodeJSEnvForcePolyfills["NodeJSEnvForcePolyfills"]
    
    jsEnv --> nodeJSEnv
    jsEnv --> jsdomEnv
    nodeJSEnv --> nodeJSEnvForcePolyfills
    
    subgraph "Execution Modes"
        startMode["start()"]
        comMode["startWithCom()"]
    end
    
    jsEnv --> startMode
    jsEnv --> comMode
```

Sources: [project/NodeJSEnvForcePolyfills.scala:13-129](), [test-suite/js/src/test/scala/org/scalajs/testsuite/utils/JSUtils.scala]()

## HTML Test Runners

HTML Test Runners allow tests to be executed directly in a web browser, which is essential for:
- Testing browser-specific features
- Testing ES modules (which require browser support)
- Debugging tests using browser developer tools
- Testing WebAssembly functionality

### HTML Runner Generation

```mermaid
flowchart TD
    frameworkImpl["Framework Implementation Classes"]
    taskDefs["TaskDef definitions"]
    inputs["JavaScript Inputs"]
    
    htmlRunnerBuilder["HTMLRunnerBuilder"]
    isolatedTestSet["IsolatedTestSet"]
    testBridgeMode["TestBridgeMode.HTMLRunner"]
    
    htmlFile["Generated HTML File"]
    cssFile["test-runner.css"]
    jsFiles["JavaScript Files"]
    
    frameworkImpl --> htmlRunnerBuilder
    taskDefs --> htmlRunnerBuilder
    inputs --> htmlRunnerBuilder
    
    htmlRunnerBuilder --> isolatedTestSet
    isolatedTestSet --> testBridgeMode
    
    htmlRunnerBuilder --> htmlFile
    htmlRunnerBuilder --> cssFile
    htmlRunnerBuilder --> jsFiles
```

The `HTMLRunnerBuilder` is responsible for generating an HTML file that:
1. Loads necessary JavaScript files (compiled tests and dependencies)
2. Sets up the test bridge mode
3. Provides a UI for viewing test results

HTML runners can be generated using the `testHtml` task in sbt.

Sources: [test-adapter/src/main/scala/org/scalajs/testing/adapter/HTMLRunnerBuilder.scala:28-158](), [scripts/test-html.js:1-84](), [TESTING.md:1-67]()

### Special Considerations

#### ES Modules Testing

ES Modules require:
- A web server (direct file URLs don't work with modules)
- Browser support for ES modules
- Configuration in build settings:
  ```scala
  scalaJSLinkerConfig ~= (_.withModuleKind(ModuleKind.ESModule))
  ```

#### WebAssembly Testing

WebAssembly requires:
- ES module support
- Special browser flags for experimental features
- Configuration in build settings:
  ```scala
  set Global/enableWasmEverywhere := true
  ```

Sources: [TESTING.md:10-45]()

## Running Tests

### Using sbt

Tests can be run using standard sbt commands:

```
> test                       # Run all tests
> testOnly org.example.Test  # Run specific test
> testHtml                   # Generate HTML test runner
```

### Using Node.js with JSDOM

The framework includes a script (`scripts/test-html.js`) that uses Node.js with JSDOM to execute HTML test runners programmatically:

1. Starts a local Express server
2. Loads the HTML test runner in JSDOM
3. Waits for test completion
4. Reports test results

This approach is used internally for testing ES modules and other browser-specific features.

Sources: [scripts/test-html.js:1-84]()

## Handling Test Results

Test results are reported through:

1. **Console output**: Formatted with colors when supported
2. **SBT test events**: For integration with build tools
3. **HTML interface**: For tests run in browsers

The `Reporter` class is responsible for formatting and displaying test results with appropriate coloring, indentation, and error details.

Sources: [junit-runtime/src/main/scala/org/scalajs/junit/Reporter.scala:19-246](), [junit-runtime/src/main/scala/org/scalajs/junit/JUnitEvent.scala:17-26](), [junit-runtime/src/main/scala/org/scalajs/junit/Ansi.scala:15-50]()

## Conclusion

The Scala.js Testing Framework provides a robust system for testing Scala.js applications across different JavaScript environments. It integrates with common testing libraries and supports both headless and browser-based testing. The architecture is designed to be extensible, allowing support for different test frameworks and JavaScript environments.

For information about the build system that drives the test execution, see [Build System](#5).

---

