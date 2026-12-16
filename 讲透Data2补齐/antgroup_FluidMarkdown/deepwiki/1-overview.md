<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/FluidMarkdown · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/build.gradle](Android/AntFluid/app-sample/build.gradle)
- [Android/AntFluid/app-sample/src/main/AndroidManifest.xml](Android/AntFluid/app-sample/src/main/AndroidManifest.xml)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the FluidMarkdown repository, a cross-platform markdown rendering library with implementations for Android and iOS. The repository contains the `fluid-markdown` core library and an Android `app-sample` demo application that demonstrates the AFM (AntFluid Markdown) framework capabilities including static display, animated typewriter-style printing, and dynamic list-based content presentation.

This overview covers the high-level architecture, key components, and platform implementations. For detailed information about specific demo activities, see page 3.2. For build system configuration details, see page 5.

## What is FluidMarkdown

FluidMarkdown is a cross-platform markdown rendering library that provides native implementations for Android and iOS platforms. The repository structure consists of:

**Core Library (`fluid-markdown` module)**
- Android markdown parsing and rendering engine
- Customizable styling system
- Image loading abstraction layer
- Interactive element handling (links, footnotes, clickable spans)

**Demo Application (`app-sample` module)**
- Android sample app showcasing library features
- Three demonstration activities: `MainActivity`, `PrinterActivity`, `ListActivity`
- Integration examples with Glide for image loading
- Custom styling and theming demonstrations

**iOS Implementation**
- CocoaPods-based distribution
- Native iOS markdown rendering

The Android demo application provides complete integration examples showing how to use the library for rendering markdown content with support for:

- Static markdown rendering with custom styling
- Animated typewriter-style text printing via `PrinterMarkDownTextView`
- Image loading and display (local and remote resources)
- Interactive elements through `ElementClickEventCallback` interface
- RecyclerView-based markdown content display
- Configurable styles via `MarkdownStyles` and `TitleStyle`

## Repository Structure

The FluidMarkdown repository is organized as a cross-platform project with distinct implementations for Android and iOS:

```mermaid
graph TB
    subgraph "FluidMarkdown Repository"
        subgraph "Android Platform"
            APP["app-sample Module<br/>com.fluid.afm<br/>Demo Application"]
            LIB["fluid-markdown Module<br/>Core Library"]
        end
        
        subgraph "iOS Platform"
            IOS["iOS Implementation<br/>CocoaPods Distribution"]
        end
        
        subgraph "Build Configuration"
            GRADLE["build.gradle<br/>SDK 35, minSDK 21"]
            MANIFEST["AndroidManifest.xml<br/>Activity Declarations"]
            GITIGNORE[".gitignore Files<br/>Android, iOS, Node"]
        end
    end
    
    subgraph "External Dependencies"
        ANDROIDX["AndroidX Libraries<br/>appcompat, core-ktx"]
        COMPOSE["Jetpack Compose<br/>UI, Material3"]
        GLIDE["Glide 5.0.4<br/>Image Loading"]
        COCOAPODS["CocoaPods<br/>iOS Dependencies"]
    end
    
    APP -->|"api dependency"| LIB
    APP -->|"implementation"| ANDROIDX
    APP -->|"implementation"| COMPOSE
    APP -->|"implementation"| GLIDE
    
    IOS -->|"uses"| COCOAPODS
    
    GRADLE -.->|"configures"| APP
    MANIFEST -.->|"declares activities in"| APP
    GITIGNORE -.->|"version control for"| APP
    GITIGNORE -.->|"version control for"| IOS
```

**Repository Module Structure**

This diagram shows the separation between the core `fluid-markdown` library and the `app-sample` demo application, along with platform-specific implementations and external dependencies.

Sources: [Android/AntFluid/app-sample/build.gradle:1-59](), [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:1-34]()

## Android Demo Application Architecture

The following diagram illustrates the architecture of the Android demo application and its integration with the core library:

```mermaid
graph TB
    subgraph "app-sample Demo Activities"
        MainActivity["MainActivity<br/>com.fluid.markdown.MainActivity"]
        PrinterActivity["PrinterActivity<br/>com.fluid.markdown.demos.PrinterActivity"]
        ListActivity["ListActivity<br/>com.fluid.markdown.demos.ListActivity"]
    end
    
    subgraph "fluid-markdown Core Library"
        AFMInitializer["AFMInitializer<br/>Framework Initialization"]
        PrinterMarkDownTextView["PrinterMarkDownTextView<br/>Core Widget"]
        MarkdownStyles["MarkdownStyles<br/>Styling System"]
        ElementClickEventCallback["ElementClickEventCallback<br/>Interaction Interface"]
    end
    
    subgraph "app-sample Image Integration"
        MyImageHandler["MyImageHandler<br/>Glide Integration"]
    end
    
    subgraph "app-sample Data Layer"
        MarkdownData["MarkdownData<br/>Content Model"]
        MarkdownHolder["MarkdownHolder<br/>ViewHolder"]
        MarkwonListAdapter["MarkwonListAdapter<br/>RecyclerView Adapter"]
    end
    
    MainActivity -->|"AFMInitializer.init()"| AFMInitializer
    MainActivity -->|"findViewById(R.id.textView)"| PrinterMarkDownTextView
    MainActivity -->|"MarkdownStyles.getDefaultStyles()"| MarkdownStyles
    
    PrinterActivity -->|"uses"| PrinterMarkDownTextView
    ListActivity -->|"uses"| MarkwonListAdapter
    
    AFMInitializer -->|"registers"| MyImageHandler
    PrinterMarkDownTextView -->|"loads images via"| MyImageHandler
    PrinterMarkDownTextView -->|"styled by"| MarkdownStyles
    PrinterMarkDownTextView -->|"callbacks via"| ElementClickEventCallback
    
    MarkwonListAdapter -->|"creates"| MarkdownHolder
    MarkdownHolder -->|"contains"| PrinterMarkDownTextView
    MarkdownHolder -->|"binds"| MarkdownData
```

**Android Demo Application Architecture**

This diagram shows how the demo application activities integrate with the core library components, with `MainActivity` serving as the initialization point and each activity demonstrating different rendering capabilities.

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:1-96](), [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:15-31]()

## Core Component Integration

The following diagram maps code entities in the initialization and rendering flow:

```mermaid
sequenceDiagram
    participant MainActivity
    participant AFMInitializer
    participant MyImageHandler
    participant PrinterMarkDownTextView
    participant MarkdownStyles
    participant ElementClickEventCallback
    
    MainActivity->>MainActivity: "onCreate(savedInstanceState)"
    MainActivity->>AFMInitializer: "AFMInitializer.init(this, null, MyImageHandler(), null)"
    AFMInitializer->>MyImageHandler: "register image handler"
    
    MainActivity->>MarkdownStyles: "MarkdownStyles.getDefaultStyles()"
    MarkdownStyles-->>MainActivity: "styles object"
    MainActivity->>MarkdownStyles: "styles.linkStyle().icon(\"local://mipmap/link\")"
    MainActivity->>MarkdownStyles: "styles.setTitleStyle(0, TitleStyle.create(1.5f))"
    
    MainActivity->>PrinterMarkDownTextView: "findViewById(R.id.textView)"
    MainActivity->>PrinterMarkDownTextView: "init(styles, ElementClickEventCallback)"
    MainActivity->>PrinterMarkDownTextView: "setMarkdownText(markdown)"
    
    Note over PrinterMarkDownTextView,ElementClickEventCallback: "User interactions trigger callbacks"
    PrinterMarkDownTextView->>ElementClickEventCallback: "onLinkClicked(params)"
    PrinterMarkDownTextView->>ElementClickEventCallback: "onImageClicked(url, description)"
    PrinterMarkDownTextView->>ElementClickEventCallback: "onFootnoteClicked(index)"
    PrinterMarkDownTextView->>ElementClickEventCallback: "onTextClickableSpanClicked(...)"
```

**MainActivity Initialization Sequence**

This sequence diagram shows the exact method calls and code entities involved in setting up the markdown rendering system, from framework initialization through widget configuration to user interaction handling.

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:28-96]()

## Component Organization

The FluidMarkdown codebase is organized into distinct layers separating library functionality from demo application code:

| Layer | Module | Key Components | Location |
|-------|--------|----------------|----------|
| **Core Library** | `fluid-markdown` | `PrinterMarkDownTextView`, `MarkdownStyles`, `AFMInitializer`, `ElementClickEventCallback` | Referenced as `:fluid-markdown` dependency |
| **Demo Activities** | `app-sample` | `MainActivity`, `PrinterActivity`, `ListActivity` | `com.fluid.markdown` package |
| **Demo Adapters** | `app-sample` | `MarkwonListAdapter`, `MarkdownHolder`, `MarkdownData` | `com.fluid.markdown.demos` package |
| **Image Integration** | `app-sample` | `MyImageHandler` (Glide implementation) | `com.fluid.markdown` package |
| **Platform (iOS)** | iOS module | CocoaPods distribution | iOS directory |

The Android implementation follows standard architectural patterns with clear separation between the reusable library components and application-specific demo code. The `app-sample` module depends on `fluid-markdown` via the `api` configuration, exposing the library's public APIs.

Sources: [Android/AntFluid/app-sample/build.gradle:36-58](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:1-21]()

## Dependency Graph

The Android implementation uses modern Android libraries and establishes a clear dependency relationship between modules:

```mermaid
graph TD
    subgraph "app-sample Module<br/>namespace: com.fluid.afm"
        MainActivity["MainActivity<br/>com.fluid.markdown.MainActivity"]
        PrinterActivity["PrinterActivity<br/>com.fluid.markdown.demos.PrinterActivity"]
        ListActivity["ListActivity<br/>com.fluid.markdown.demos.ListActivity"]
        MyImageHandler["MyImageHandler<br/>Image Loading Implementation"]
    end
    
    subgraph "fluid-markdown Library Module"
        AFMInitializer_lib["AFMInitializer"]
        PrinterMarkDownTextView_lib["PrinterMarkDownTextView"]
        MarkdownStyles_lib["MarkdownStyles"]
        ElementClickEventCallback_lib["ElementClickEventCallback"]
    end
    
    subgraph "External Dependencies"
        androidx["AndroidX<br/>appcompat, core-ktx, lifecycle-runtime-ktx"]
        compose["Jetpack Compose<br/>activity-compose, ui, material3"]
        glide["Glide 5.0.4<br/>com.github.bumptech.glide:glide"]
        material["Material<br/>com.google.android.material"]
    end
    
    MainActivity -->|"api project(':fluid-markdown')"| AFMInitializer_lib
    MainActivity -->|"uses"| PrinterMarkDownTextView_lib
    PrinterActivity -->|"uses"| PrinterMarkDownTextView_lib
    ListActivity -->|"uses"| PrinterMarkDownTextView_lib
    
    MyImageHandler -->|"implementation"| glide
    
    MainActivity -->|"implementation"| androidx
    MainActivity -->|"implementation"| compose
    MainActivity -->|"implementation"| material
```

**Android Module Dependency Graph**

This diagram shows the dependency relationship where `app-sample` depends on the core `fluid-markdown` library via `api` configuration, allowing the demo to expose and demonstrate the library's public APIs. Image loading is implemented using Glide 5.0.4 in the demo layer.

Sources: [Android/AntFluid/app-sample/build.gradle:36-58]()

## Key Configuration Details

The application is configured with the following specifications:

- **Target SDK**: Android 35 (latest)
- **Minimum SDK**: Android 21 (Android 5.0)
- **Application ID**: `com.fluid.afm`
- **Java Version**: 11
- **Main Activity**: `com.fluid.markdown.MainActivity` with `LAUNCHER` intent filter

The build configuration includes dependencies for modern Android development including AndroidX libraries, Jetpack Compose support, and Glide for image loading. The application uses the AFM framework through the `:fluid-markdown` module dependency.

Sources: [Android/AntFluid/app-sample/build.gradle:7-59](), [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:5-31]()

---

