<!-- source: DeepWiki mcp.deepwiki.com · repo secure-software-engineering/FlowDroid · page 5 Android Analysis · fetched 2026-11-16 -->

# Android Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [soot-infoflow-android/AndroidCallbacks.txt](soot-infoflow-android/AndroidCallbacks.txt)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/SetupApplication.java](soot-infoflow-android/src/soot/jimple/infoflow/android/SetupApplication.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/AbstractCallbackAnalyzer.java](soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/AbstractCallbackAnalyzer.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/DefaultCallbackAnalyzer.java](soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/DefaultCallbackAnalyzer.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/filters/AbstractCallbackFilter.java](soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/filters/AbstractCallbackFilter.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/filters/ICallbackFilter.java](soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/filters/ICallbackFilter.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/manifest/ProcessManifest.java](soot-infoflow-android/src/soot/jimple/infoflow/android/manifest/ProcessManifest.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/source/AndroidSourceSinkManager.java](soot-infoflow-android/src/soot/jimple/infoflow/android/source/AndroidSourceSinkManager.java)
- [soot-infoflow-android/test/soot/jimple/infoflow/android/test/manifest/ProcessManifestTest.java](soot-infoflow-android/test/soot/jimple/infoflow/android/test/manifest/ProcessManifestTest.java)
- [soot-infoflow-android/testAPKs/FlowDroidAliasActivity.apk](soot-infoflow-android/testAPKs/FlowDroidAliasActivity.apk)
- [soot-infoflow/src/soot/jimple/infoflow/util/ReusableExecutor.java](soot-infoflow/src/soot/jimple/infoflow/util/ReusableExecutor.java)

</details>



This page describes how FlowDroid analyzes Android applications by handling their specific structure and execution model. It covers the process of analyzing APK files, discovering entry points and callbacks, and preparing the application for taint analysis.

For details about how the core taint analysis works after the Android-specific setup, see [Core Framework](#2).

## Overview

The Android Analysis component of FlowDroid is responsible for preparing Android applications for data flow analysis. Due to the event-driven nature of Android applications, standard Java program analysis techniques are insufficient. This component addresses Android-specific challenges such as:

1. Identifying and handling Android component lifecycles
2. Discovering UI callbacks and event handlers
3. Parsing Android resources (manifest, layouts, etc.)
4. Creating artificial entry points to model the app's execution

```mermaid
flowchart TB
    subgraph "Android Analysis Pipeline"
        Start([APK Input]) --> ParseResources["Parse App Resources"]
        ParseResources --> DiscoverEntryPoints["Discover Entry Points"]
        DiscoverEntryPoints --> AnalyzeCallbacks["Analyze Callbacks"]
        AnalyzeCallbacks --> CreateEntryPoint["Create Dummy Main Method"]
        CreateEntryPoint --> ConfigureSources["Configure Sources & Sinks"]
        ConfigureSources --> Core["Core Data Flow Analysis"]
        Core --> Results([Analysis Results])
    end
```

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/SetupApplication.java:471-592]()

## Key Components

The Android analysis is built around several key components:

### SetupApplication

The main class that coordinates the Android application analysis. It serves as the entry point for setting up Android-specific analyses and passes control to the core FlowDroid engine.

```mermaid
classDiagram
    class SetupApplication {
        -InfoflowAndroidConfiguration config
        -ISourceSinkDefinitionProvider sourceSinkProvider
        -MultiMap callbackMethods
        -Set entrypoints
        -IManifestHandler manifest
        -ARSCFileParser resources
        +calculateCallbacks()
        +parseAppResources()
        +runInfoflow()
    }
    
    SetupApplication --|> ITaintWrapperDataFlowAnalysis
    SetupApplication --> AndroidEntryPointCreator: creates
    SetupApplication --> ISourceSinkManager: creates
    SetupApplication --> AbstractCallbackAnalyzer: uses
```

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/SetupApplication.java:121-146]()

### Callback Analysis

Responsible for discovering callbacks registered in the app's source code that might be invoked by the Android framework.

```mermaid
classDiagram
    class AbstractCallbackAnalyzer {
        #Set~SootClass~ entryPointClasses
        #MultiMap callbackMethods
        #MultiMap fragmentClasses
        +collectCallbackMethods()
        #analyzeMethodForCallbackRegistrations()
        #analyzeMethodForFragmentTransaction()
    }
    
    class DefaultCallbackAnalyzer {
        -ComponentReachableMethods rm
        +collectCallbackMethods()
        -analyzeReachableMethods()
    }
    
    class ICallbackFilter {
        +accepts(SootClass, SootClass)
        +accepts(SootClass, SootMethod)
        +reset()
    }
    
    AbstractCallbackAnalyzer <|-- DefaultCallbackAnalyzer
    AbstractCallbackAnalyzer --> ICallbackFilter: uses
```

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/AbstractCallbackAnalyzer.java:86-198](), [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/DefaultCallbackAnalyzer.java:44-76]()

## Android APK Analysis Process

The analysis of an Android APK follows these steps:

### 1. Resource Parsing

First, FlowDroid parses the Android application's resources, including:

- **Android Manifest**: Extracts information about components, permissions, and intent filters
- **Layout XML Files**: Identifies UI elements that might register callbacks
- **Resource Files**: Parses string resources and other resources

```java
// Simplified representation of resource parsing
this.resources = new ARSCFileParser();
this.resources.parse(targetAPK);
this.manifest = createManifestParser(targetAPK);
```

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/SetupApplication.java:473-496]()

### 2. Entry Point Discovery

Android applications don't have a traditional main method. Instead, they have multiple components (Activities, Services, etc.) with lifecycle methods that serve as entry points.

```mermaid
flowchart TB
    subgraph "Entry Point Discovery"
        APK([APK File]) --> Manifest["Parse Manifest"]
        Manifest --> Components["Extract Component Classes"]
        Components --> Lifecycle["Identify Lifecycle Methods"]
        Lifecycle --> EntryPoints(["Entry Point Collection"])
    end
```

The `AndroidEntryPointUtils` class identifies component types:

| Component Type | Base Class | Lifecycle Methods |
|----------------|------------|-------------------|
| Activity | android.app.Activity | onCreate, onStart, onResume, etc. |
| Service | android.app.Service | onCreate, onStartCommand, onBind, etc. |
| BroadcastReceiver | android.content.BroadcastReceiver | onReceive |
| ContentProvider | android.content.ContentProvider | onCreate, query, insert, etc. |
| Fragment | android.app.Fragment | onAttach, onCreate, onCreateView, etc. |

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/entryPointCreators/AndroidEntryPointUtils.java:52-56](), [soot-infoflow-android/src/soot/jimple/infoflow/android/entryPointCreators/AndroidEntryPointConstants.java:130-239]()

### 3. Callback Analysis

After identifying the entry points, FlowDroid analyzes the application to discover callback methods that might be invoked by the Android framework.

```mermaid
flowchart TB
    subgraph "Callback Discovery Pipeline"
        Start([Start]) --> LoadCallbackDefs["Load Callback Definitions"]
        LoadCallbackDefs --> AnalyzeCode["Analyze Code for Callback Registrations"]
        AnalyzeCode --> DiscoverLayouts["Analyze Layout Files"]
        DiscoverLayouts --> IterativeDiscovery{"More Callbacks?"}
        IterativeDiscovery -->|Yes| ReconstructCallgraph["Reconstruct Callgraph"]
        ReconstructCallgraph --> AnalyzeCode
        IterativeDiscovery -->|No| FilterCallbacks["Filter Callbacks"]
        FilterCallbacks --> End([End])
    end
```

The callback analysis process involves:

1. **Callback Definition Loading**: Load predefined Android callback interfaces from `AndroidCallbacks.txt`
2. **Code Analysis**: Analyze the app code for callback registrations
3. **Layout Analysis**: Parse layout XML files to discover callbacks defined in the UI
4. **Iterative Discovery**: Repeat the process until no new callbacks are found
5. **Filtering**: Apply filters to remove irrelevant callbacks

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/AbstractCallbackAnalyzer.java:200-271](), [soot-infoflow-android/src/soot/jimple/infoflow/android/SetupApplication.java:712-910]()

#### Types of Callbacks Detected

FlowDroid identifies several types of callbacks:

1. **Direct Method Callbacks**: Methods directly registered as callbacks (e.g., `setOnClickListener`)
2. **Layout-Defined Callbacks**: Callbacks defined in XML layouts (e.g., `android:onClick`)
3. **Fragment Transactions**: Fragment-related callbacks
4. **Dynamic Broadcast Receivers**: Dynamically registered broadcast receivers
5. **Service Connections**: Service connection callbacks
6. **JavaScript Interfaces**: Methods exposed to WebView JavaScript

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/AbstractCallbackAnalyzer.java:290-458]()

#### Callback Filtering

The discovered callbacks are filtered to remove irrelevant ones:

1. **AlienHostComponentFilter**: Ensures callbacks aren't registered with unrelated components
2. **ApplicationCallbackFilter**: Filters callbacks specific to Application
3. **AlienFragmentFilter**: Ensures fragment callbacks are only associated with their host activities
4. **UnreachableConstructorFilter**: Removes callbacks with unreachable constructors

```mermaid
flowchart TB
    subgraph "Callback Filtering Process"
        AllCallbacks([All Discovered Callbacks]) --> AlienHost["AlienHostComponentFilter"]
        AlienHost --> AppFilter["ApplicationCallbackFilter"]
        AppFilter --> FragmentFilter["AlienFragmentFilter"]
        FragmentFilter --> UnreachableFilter["UnreachableConstructorFilter"]
        UnreachableFilter --> ValidCallbacks([Valid Callbacks])
    end
```

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/filters/AlienHostComponentFilter.java](), [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/filters/ApplicationCallbackFilter.java](), [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/filters/AlienFragmentFilter.java]()

### 4. Creation of Dummy Main Method

Since Android applications have multiple entry points, FlowDroid creates a dummy main method that simulates the Android execution model:

1. Instantiates all application components
2. Calls lifecycle methods in the expected order
3. Invokes discovered callbacks at appropriate points

```mermaid
sequenceDiagram
    participant Main as "Dummy Main"
    participant App as "Application"
    participant Activity as "Activity"
    participant Service as "Service"
    participant Fragment as "Fragment"
    
    Main->>App: onCreate()
    Main->>Activity: onCreate()
    Main->>Activity: onStart()
    Main->>Activity: onResume()
    Main->>Fragment: onAttach()
    Main->>Fragment: onCreate()
    Main->>Fragment: onCreateView()
    Main->>Service: onCreate()
    Main->>Service: onStartCommand()
    Note over Main,Service: UI Callbacks Called
    Main->>Service: onDestroy()
    Main->>Fragment: onDestroy()
    Main->>Activity: onPause()
    Main->>Activity: onStop()
    Main->>Activity: onDestroy()
    Main->>App: onTerminate()
```

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/SetupApplication.java:768-769]()

### 5. Source/Sink Manager Setup

The final step in the Android analysis setup is creating a source/sink manager specific to Android:

```java
// Example source/sink manager creation
sourceSinkManager = new AccessPathBasedSourceSinkManager(
    this.sourceSinkProvider.getSources(), 
    this.sourceSinkProvider.getSinks(),
    callbacks, config, userControlsByID);
```

This manager:
- Recognizes Android-specific sources (e.g., `getDeviceId()`, location APIs)
- Recognizes Android-specific sinks (e.g., network APIs, SMS, logging)
- Associates callbacks with their components

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/SetupApplication.java:632-639]()

## Advanced Features

### Threading Analysis

FlowDroid can handle Android's threading mechanisms, including:

- AsyncTask
- Java Threads
- Executors
- Handlers and Loopers
- TimerTasks

This allows tracking data flows across different threads, which is common in Android applications to avoid blocking the UI thread.

Sources: [soot-infoflow-android/test/soot/jimple/infoflow/android/test/droidBench/ThreadingTest.java]()

### Fragment Analysis

FlowDroid analyzes fragment transactions to track:

- Which fragments are used in which activities
- Fragment lifecycle methods
- Data flows between activities and fragments

```mermaid
flowchart TB
    subgraph "Fragment Analysis"
        Code([App Code]) --> FragmentManager["Find Fragment Manager Usage"]
        FragmentManager --> Transaction["Detect Fragment Transactions"]
        Transaction --> Extract["Extract Fragment Classes"]
        Extract --> Associate["Associate with Activity"]
        Associate --> LifecycleMethods["Add Fragment Lifecycle Methods"]
    end
```

Sources: [soot-infoflow-android/src/soot/jimple/infoflow/android/callbacks/AbstractCallbackAnalyzer.java:514-593]()

## Conclusion

The Android Analysis component of FlowDroid handles the complexities of Android applications to enable accurate data flow analysis. By discovering entry points, callbacks, and component relationships, it creates a model of the application that can be analyzed by the core FlowDroid engine.

For details on analyzing Android component lifecycles specifically, see [Android Component Lifecycles](#4.1).

For information on how callbacks are analyzed in depth, see [Callback Analysis](#4.2).

---

