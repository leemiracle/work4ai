<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/FluidMarkdown · page 6 Development Setup · fetched 2026-11-22 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Android/AntFluid/.gitignore](Android/AntFluid/.gitignore)
- [Android/AntFluid/app-sample/.gitignore](Android/AntFluid/app-sample/.gitignore)
- [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt](Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt)

</details>



This document provides guidance for developers working on the FluidMarkdown Android project, covering project structure, version control configuration, and testing infrastructure. For information about build configuration and dependencies, see [Build System and Configuration](#5). For details about the Android application architecture, see [Android Application Structure](#3).

## Project Structure Overview

The FluidMarkdown repository follows a multi-platform structure with the Android implementation located in the `Android/AntFluid` directory. The project uses Android Gradle Plugin with multiple modules to separate concerns between the core markdown library and the sample application.

### Directory Structure

```mermaid
graph TD
    Root["FluidMarkdown Repository Root"]
    Android["Android/"]
    AntFluid["AntFluid/"]
    AppSample["app-sample/"]
    SrcMain["src/main/"]
    SrcTest["src/androidTest/"]
    JavaDir["java/com/fluid/markdown/"]
    TestFile["ExampleInstrumentedTest.kt"]
    
    Root --> Android
    Android --> AntFluid
    AntFluid --> AppSample
    AppSample --> SrcMain
    AppSample --> SrcTest
    SrcTest --> JavaDir
    JavaDir --> TestFile
    
    Root --> GitIgnoreRoot[".gitignore"]
    AntFluid --> GitIgnoreAndroid[".gitignore"]
    AppSample --> GitIgnoreApp[".gitignore"]
```

**Project Directory Mapping**
- Root directory contains cross-platform configuration
- `Android/AntFluid/` contains the Android project workspace
- `Android/AntFluid/app-sample/` contains the sample application module
- Test files are organized under standard Android test source sets

**Sources:** [.gitignore:1-14](), [Android/AntFluid/.gitignore:1-17](), [Android/AntFluid/app-sample/.gitignore:1]()

## Version Control Configuration

The project implements a hierarchical `.gitignore` strategy with three levels of ignore rules to ensure clean version control across different development environments and platforms.

### Git Ignore Hierarchy

```mermaid
graph LR
    RootGitIgnore[".gitignore<br/>Root Level"]
    AndroidGitIgnore["Android/AntFluid/.gitignore<br/>Project Level"]
    AppGitIgnore["app-sample/.gitignore<br/>Module Level"]
    
    RootGitIgnore --> AndroidGitIgnore
    AndroidGitIgnore --> AppGitIgnore
    
    subgraph "Ignored Categories"
        iOS["iOS/macOS Files<br/>Pods/, DerivedData/"]
        System["System Files<br/>.DS_Store"]
        NodeJS["Node.js<br/>node_modules"]
        Android["Android Build<br/>.gradle, /build"]
        IDE["IDE Files<br/>/.idea/*, *.iml"]
        Native["Native Build<br/>.cxx, .externalNativeBuild"]
    end
    
    RootGitIgnore --> iOS
    RootGitIgnore --> System
    RootGitIgnore --> NodeJS
    AndroidGitIgnore --> Android
    AndroidGitIgnore --> IDE
    AndroidGitIgnore --> Native
    AppGitIgnore --> Android
```

### Ignore Rules by Category

| Category | Root Level | Android Project Level | Module Level |
|----------|------------|----------------------|--------------|
| **iOS/macOS** | `Pods/`, `DerivedData/`, `Products/`, `Podfile.lock` | - | - |
| **System Files** | `.DS_S*`, `.DS_Store` | `.DS_Store` | - |
| **Node.js** | `node_modules` | - | - |
| **Android Build** | `out/` | `.gradle`, `/build`, `/captures` | `/build` |
| **IDE Files** | `xcuserdata/`, `*.xcscmblueprint` | `/.idea/*`, `*.iml` | - |
| **Android Native** | - | `.externalNativeBuild`, `.cxx` | - |
| **Local Config** | - | `/local.properties`, `local.properties` | - |

**Sources:** [.gitignore:1-14](), [Android/AntFluid/.gitignore:1-17](), [Android/AntFluid/app-sample/.gitignore:1]()

## Testing Infrastructure

The project implements Android instrumented testing using AndroidX Test framework with JUnit4 as the test runner. The testing setup follows standard Android testing patterns for UI and integration testing.

### Test Configuration Architecture

```mermaid
graph TD
    TestInfra["Testing Infrastructure"]
    AndroidTest["androidTest Source Set"]
    PackageStruct["com.fluid.markdown Package"]
    TestClass["ExampleInstrumentedTest"]
    
    TestMethods["Test Methods"]
    UseAppContext["useAppContext()"]
    
    Dependencies["Test Dependencies"]
    AndroidXTest["AndroidX Test"]
    JUnit4["JUnit4 Runner"]
    Instrumentation["InstrumentationRegistry"]
    
    TestInfra --> AndroidTest
    AndroidTest --> PackageStruct
    PackageStruct --> TestClass
    TestClass --> TestMethods
    TestMethods --> UseAppContext
    
    TestClass --> Dependencies
    Dependencies --> AndroidXTest
    Dependencies --> JUnit4
    Dependencies --> Instrumentation
    
    subgraph "Test Execution Flow"
        GetContext["getInstrumentation().targetContext"]
        AssertPackage["assertEquals(\"com.fluid.afm\", packageName)"]
        
        UseAppContext --> GetContext
        GetContext --> AssertPackage
    end
```

### Test Implementation Details

The `ExampleInstrumentedTest` class demonstrates the basic testing patterns used in the project:

**Test Class Structure:**
- Located at [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt:1-22]()
- Uses `@RunWith(AndroidJUnit4::class)` annotation for test runner configuration
- Implements instrumented tests that execute on Android devices or emulators

**Key Testing Components:**
- `InstrumentationRegistry.getInstrumentation().targetContext` for accessing application context
- Package name validation ensuring correct application identity (`com.fluid.afm`)
- JUnit assertions for test verification using `assertEquals()`

**Testing Framework Integration:**
| Component | Purpose | Usage |
|-----------|---------|--------|
| `AndroidJUnit4` | Test runner for Android instrumented tests | Class-level annotation |
| `InstrumentationRegistry` | Access to instrumentation context | Runtime context access |
| `Assert.assertEquals` | Assertion framework | Test verification |

**Sources:** [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt:1-22]()

## Developer Workflow Setup

For developers setting up the FluidMarkdown project, follow these key steps:

1. **Clone Repository:** Ensure all `.gitignore` rules are properly applied
2. **Android Studio:** Open `Android/AntFluid` as the project root
3. **Build Verification:** Run the `ExampleInstrumentedTest` to validate setup
4. **Module Dependencies:** The `app-sample` module provides the testing and demonstration environment

The hierarchical ignore structure ensures that temporary files, build artifacts, and IDE-specific configurations remain excluded from version control while maintaining compatibility across different development platforms and environments.

**Sources:** [.gitignore:1-14](), [Android/AntFluid/.gitignore:1-17](), [Android/AntFluid/app-sample/.gitignore:1](), [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt:1-22]()

---

