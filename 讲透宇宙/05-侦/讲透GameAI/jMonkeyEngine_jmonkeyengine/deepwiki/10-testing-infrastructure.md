<!-- source: DeepWiki mcp.deepwiki.com · repo jMonkeyEngine/jmonkeyengine · page 10 Testing Infrastructure · fetched 2026-11-12 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- config/jacoco/jacoco-custom.css
- config/jacoco/prettify-custom.css
- gradle/jacoco.gradle
- jme3-core/src/test/groovy/com/jme3/app/state/AppStateManagerTest.groovy
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/App.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportExtension.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportLogCapture.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/OffScreenshotAppState.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/PixelSamenessDegree.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScenarioScreenshotRecorder.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestResolution.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestType.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/effects/TestExplosionEffect.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/effects/TestIssue1773.java
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.effects.TestIssue1773.testIssue1773_worldSpace_f45.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.material.TestSimpleBumps.testSimpleBumps_f10.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.material.TestSimpleBumps.testSimpleBumps_f60.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.model.shape.TestBillboard.testBillboard_fromAbove_f1.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.model.shape.TestBillboard.testBillboard_fromFront_f1.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.model.shape.TestBillboard.testBillboard_fromRight_f1.png

</details>



The jMonkeyEngine testing infrastructure is designed to ensure engine stability across multiple platforms and hardware configurations. It combines standard unit testing with a specialized visual regression framework and a centralized test data module.

## Overview of Testing Approach

The engine utilizes a multi-layered testing strategy:
1.  **Unit Tests**: Standard JUnit and Spock tests for core logic, math, and utility classes.
2.  **Visual Regression (Screenshot Tests)**: A custom framework that renders scenes to off-screen buffers and compares them against "gold standard" images to detect rendering regressions.
3.  **Integration Examples**: The `jme3-examples` module serves as both a learning resource and a manual integration test suite.
4.  **Automated CI Reporting**: Aggregated JaCoCo code coverage and ExtentReports for visual diffs are generated during the build process [README.md:141-155]().

### Testing Architecture
The following diagram illustrates the relationship between the test framework components and the core engine.

"Testing System Architecture"
```mermaid
graph TD
    subgraph "Test Execution Space"
        A["ScreenshotTest"] -- "configures" --> B["TestDriver"]
        B -- "attaches" --> C["OffScreenshotAppState"]
        B -- "manages" --> D["App (SimpleApplication)"]
    end

    subgraph "Verification Space"
        B -- "uses" --> E["ScenarioScreenshotRecorder"]
        E -- "compares" --> F["Gold Standard Images (.png)"]
        B -- "reports to" --> G["ExtentReportExtension"]
    end

    subgraph "Code Entities"
        D -- "inherits" --> H["com.jme3.app.SimpleApplication"]
        C -- "overrides" --> I["com.jme3.renderer.Renderer"]
    end
```
Sources: [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:46-130](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:81-171](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/App.java:45-64]()

## Visual Regression Framework

The screenshot testing framework allows developers to verify that changes to the rendering pipeline (shaders, light calculations, post-processing) do not introduce visual artifacts.

*   **TestDriver**: The central controller that injects screenshot logic into the application lifecycle. It pauses the test thread, captures frames, and performs comparisons [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:74-81]().
*   **OffScreenshotAppState**: Manages the off-screen rendering process by overriding the main `FrameBuffer` with a `renderTexture` [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:152-171]().
*   **PixelSamenessDegree**: Defines tolerance levels for image comparison, ranging from `SAME` to `EXTREMELY_DIFFERENT`, allowing for minor variations across different GPU architectures [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/PixelSamenessDegree.java:39-48]().
*   **ExtentReport Integration**: Generates a visual HTML report (`ScreenshotDiffReport.html`) that captures console logs and displays side-by-side comparisons of expected vs. actual results [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportExtension.java:51-67]().

For details, see [Screenshot Test Framework](#10.1).

## Test Data and Examples

The engine maintains a dedicated module for assets used in testing to keep the core library lightweight.

*   **jme3-testdata**: Contains models (GLTF, OBJ), textures, and sounds specifically curated for unit and screenshot tests.
*   **jme3-examples**: A collection of over 200 functional examples. These can be run via Gradle using `./gradlew runExamples` or targeted individually with the `-Pexample` property [README.md:114-127]().
*   **TestChooser**: A GUI utility that allows developers to browse and launch examples across various categories like `jme3test.light`, `jme3test.material`, and `jme3test.post` [README.md:122-123]().

For details, see [Test Data and Examples](#10.2).

## Code Entities and Their Roles

| Class/Entity | Role | Source |
| :--- | :--- | :--- |
| `App` | Extends `SimpleApplication` with fixed-step `IsoTimer(60)` for deterministic testing. | [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/App.java:45-57]() |
| `ScreenshotTest` | Fluent API for configuring resolution, frames to capture, and test types. | [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:46-92]() |
| `ExtentReportLogCapture` | Redirects `System.out` and `System.err` to the test report. | [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportLogCapture.java:45-62]() |
| `jacoco.gradle` | Configures the aggregation of coverage data across all submodules. | [gradle/jacoco.gradle:1-10]() |

"Testing Lifecycle"
```mermaid
sequenceDiagram
    participant JUnit as JUnit Engine
    participant ST as ScreenshotTest
    participant TD as TestDriver
    participant App as App (SimpleApplication)
    participant Rep as ExtentReportExtension

    JUnit->>ST: run()
    ST->>TD: bootAppForTest()
    TD->>App: start()
    App->>TD: initialize()
    TD->>App: attach(OffScreenshotAppState)
    loop Every Tick
        App->>TD: update()
        alt Tick matches framesToTakeScreenshotsOn
            TD->>App: takeScreenshot()
        end
    end
    TD->>App: stop()
    TD->>Rep: testSuccessful/testFailed
```
Sources: [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:103-114](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:124-144](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportExtension.java:82-89]()

---

