<!-- source: DeepWiki mcp.deepwiki.com · repo libgdx/libgdx · page 8 Testing Infrastructure · fetched 2026-11-12 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-robovm/build-objectal.sh
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSDevice.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/custom/HWMachine.java
- tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java
- tests/gdx-tests-iosrobovm/Info.plist.xml
- tests/gdx-tests-iosrobovm/robovm.xml
- tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java
- tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/FullscreenTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/math/CollisionPlaygroundTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java

</details>



The LibGDX framework includes a comprehensive testing infrastructure to ensure its stability and correctness across various platforms. This system is built around a central registry of tests, `GdxTests`, and provides platform-specific runners for execution on desktop, mobile, and web, as well as for automated continuous integration.

This page provides a high-level overview of the LibGDX testing infrastructure. For detailed information on specific components and their usage, please refer to the linked child pages.

## Test Suite Structure

The core of the LibGDX test suite is the `GdxTests` class [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:110-110](), which acts as a registry for all individual test cases. Each test case is a class that extends `GdxTest` [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:107-109](). This centralized approach allows for easy management and execution of tests across different environments.

The registry contains a static list named `tests` [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:111-111]() that includes a wide variety of functional and regression tests, ranging from `AccelerometerTest` [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:114-114]() to complex 3D scenarios like `ShadowMappingTest` [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:72-72]().

### Registry Relationship Diagram

```mermaid
graph TD
    subgraph "Registry Layer"
        GdxTests["GdxTests"]
    end

    subgraph "Base Definitions"
        GdxTest["GdxTest (Base Class)"]
    end

    subgraph "Concrete Test Implementations"
        FullscreenTest["FullscreenTest"]
        CollisionPlaygroundTest["CollisionPlaygroundTest"]
        BulletTestCollection["BulletTestCollection"]
        Animation3DTest["Animation3DTest"]
    end

    GdxTests -- "contains List<Class<? extends GdxTest>>" --> GdxTest
    FullscreenTest -- "extends" --> GdxTest
    CollisionPlaygroundTest -- "extends" --> GdxTest
    BulletTestCollection -- "extends" --> GdxTest
    Animation3DTest -- "extends" --> GdxTest
```
Sources: [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:107-111](), [tests/gdx-tests/src/com/badlogic/gdx/tests/FullscreenTest.java:28-28](), [tests/gdx-tests/src/com/badlogic/gdx/tests/math/CollisionPlaygroundTest.java:51-51]()

For details on how these tests are registered and executed on different platforms, see [Test Suite and Runners](#8.1).

## Platform-Specific Test Runners

LibGDX provides dedicated test runners for different target platforms, enabling developers to execute the `GdxTests` suite in various environments. These runners handle the platform-specific setup and execution of the `GdxTest` instances.

*   **Desktop Testing:** The `LwjglDebugStarter` [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:24-24]() is used for running tests on desktop platforms using the LWJGL backend. It initializes an `LwjglApplication` [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:42-42]() with a specific `GdxTest` instance.
*   **Web Testing:** For web applications, the `GwtTestWrapper` [tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java:121-121]() facilitates running tests within a GWT environment. It uses an `Instancer` array [tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java:123-124]() to provide instances of tests compatible with the browser environment.
*   **iOS Testing:** The `IOSRobovmTests` [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:25-25]() class acts as the entry point for iOS, utilizing `IOSApplication` [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:31-31]() and `IosTestWrapper`.

### Runner Architecture Diagram

```mermaid
graph TD
    subgraph "Core Test Registry"
        Registry["GdxTests.tests"]
    end

    subgraph "Platform Runners"
        LWJGL["LwjglDebugStarter"]
        GWT["GwtTestWrapper"]
        iOS["IOSRobovmTests"]
    end

    subgraph "Backend Implementations"
        LwjglApp["LwjglApplication"]
        GwtApp["GWT Application Context"]
        IOSApp["IOSApplication"]
    end

    Registry -- "Selects Test" --> LWJGL
    Registry -- "Selects Test" --> GWT
    Registry -- "Selects Test" --> iOS

    LWJGL -- "Instantiates" --> LwjglApp
    GWT -- "Uses Instancer for" --> GwtApp
    iOS -- "Instantiates" --> IOSApp
```
Sources: [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:24-42](), [tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java:121-126](), [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:25-32]()

For a deeper dive into the specifics of each test runner and how they integrate with the `GdxTests` registry, see [Test Suite and Runners](#8.1).

## CI/CD Integration

The LibGDX project leverages GitHub Actions for its Continuous Integration and Continuous Deployment (CI/CD) pipeline. This ensures that code changes are automatically built, tested, and validated across all supported platforms.

Key aspects of the pipeline include:
*   **Native Library Builds:** Automated scripts for compiling platform-specific natives, such as `build-objectal.sh` [backends/gdx-backend-robovm/build-objectal.sh:1-27]() for iOS audio.
*   **Headless Testing:** Automated tests run in a headless environment to validate core logic without requiring a GPU or display.
*   **Cross-Platform Validation:** Ensuring that `robovm.xml` [tests/gdx-tests-iosrobovm/robovm.xml:1-59]() and `Info.plist.xml` [tests/gdx-tests-iosrobovm/Info.plist.xml:1-55]() configurations remain valid for mobile deployment.

For more information on the specific GitHub Actions workflows and their roles in the build process, see [CI/CD and Build Pipeline](#8.2).

---

