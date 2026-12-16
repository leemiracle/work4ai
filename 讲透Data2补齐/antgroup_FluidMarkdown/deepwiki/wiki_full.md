# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/build.gradle](Android/AntFluid/app-sample/build.gradle)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java)

</details>



## Purpose and Scope

This document describes the core architectural design of the FluidMarkdown system, focusing on the module structure, component relationships, and integration patterns that enable markdown rendering on Android. It covers the separation between the `fluid-markdown` core library and the `app-sample` demo application, the initialization sequence, and the key abstractions that enable customization.

For specific details on framework initialization, see [AFM Framework Integration](#2.1). For information on the markdown rendering pipeline, see [Markdown Rendering System](#2.2). For image handling implementation details, see [Image Handling](#2.3).

---

## Module Architecture

FluidMarkdown is organized into two distinct Android modules with a clear dependency hierarchy:

| Module | Path | Type | Purpose |
|--------|------|------|---------|
| `fluid-markdown` | `Android/AntFluid/fluid-markdown` | Library | Core markdown parsing and rendering engine |
| `app-sample` | `Android/AntFluid/app-sample` | Application | Demo application showcasing library features |

The demo application depends on the core library through an `api` configuration, which exposes the library's public API to consumers:

```
api project(':fluid-markdown')
```

This dependency declaration allows the demo app to access all public classes and interfaces from the core library, including `PrinterMarkDownTextView`, `MarkdownStyles`, `AFMInitializer`, and various callback interfaces.

**Sources:** [Android/AntFluid/app-sample/build.gradle:46]()

---

## Component Architecture

The FluidMarkdown system consists of several interconnected components that collaborate to parse, style, and render markdown content:

```mermaid
graph TB
    subgraph "Application Layer"
        MainActivity["MainActivity<br/>(app entry point)"]
        PrinterActivity["PrinterActivity<br/>(animated demo)"]
        ListActivity["ListActivity<br/>(list demo)"]
    end
    
    subgraph "Widget Layer"
        PrinterMarkDownTextView["PrinterMarkDownTextView<br/>(core rendering widget)"]
        ElementClickEventCallback["ElementClickEventCallback<br/>(interaction interface)"]
    end
    
    subgraph "Core Library (fluid-markdown)"
        AFMInitializer["AFMInitializer<br/>(framework setup)"]
        MarkdownStyles["MarkdownStyles<br/>(visual configuration)"]
        TitleStyle["TitleStyle"]
        LinkStyle["LinkStyle"]
        MarkdownParser["MarkdownParser<br/>(text parsing)"]
    end
    
    subgraph "Handler Layer"
        ImageHandler["ImageHandler<br/>(interface)"]
        MyImageHandler["MyImageHandler<br/>(Glide implementation)"]
    end
    
    subgraph "External Dependencies"
        Glide["Glide 5.0.4"]
        AndroidX["AndroidX Libraries"]
    end
    
    MainActivity --> AFMInitializer
    MainActivity --> PrinterMarkDownTextView
    MainActivity --> ElementClickEventCallback
    
    PrinterActivity --> PrinterMarkDownTextView
    ListActivity --> PrinterMarkDownTextView
    
    PrinterMarkDownTextView --> MarkdownParser
    PrinterMarkDownTextView --> MarkdownStyles
    PrinterMarkDownTextView --> ImageHandler
    
    AFMInitializer --> ImageHandler
    MyImageHandler --> ImageHandler
    MyImageHandler --> Glide
    
    MarkdownStyles --> TitleStyle
    MarkdownStyles --> LinkStyle
    
    PrinterMarkDownTextView --> AndroidX
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:1-96](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:1-131]()

---

## Initialization Pattern

FluidMarkdown employs a one-time initialization pattern through the `AFMInitializer` class. Applications must call `AFMInitializer.init()` once before using any markdown rendering features:

```mermaid
sequenceDiagram
    participant App as "Application<br/>(MainActivity)"
    participant AFMInit as "AFMInitializer"
    participant ImgHandler as "MyImageHandler"
    participant StyleFactory as "MarkdownStyles"
    participant Widget as "PrinterMarkDownTextView"
    
    App->>App: "Check if initialized"
    
    alt "Not initialized"
        App->>AFMInit: "init(context, null, imageHandler, null)"
        AFMInit->>ImgHandler: "Register handler"
        App->>App: "Set initialized flag"
    end
    
    App->>StyleFactory: "getDefaultStyles()"
    StyleFactory-->>App: "MarkdownStyles instance"
    
    App->>App: "Configure styles<br/>(icons, sizes, etc.)"
    
    App->>Widget: "init(styles, callback)"
    Widget-->>App: "Widget ready"
    
    App->>Widget: "setMarkdownText(content)"
    Widget->>Widget: "Parse and render"
```

The initialization sequence is controlled by a static flag to ensure it occurs exactly once per application lifecycle:

```kotlin
companion object {
    @JvmStatic
    var initialed = false
}

if (!initialed) {
    initialed = true
    AFMInitializer.init(this, null, MyImageHandler(), null)
}
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:23-37]()

---

## Style Configuration System

The styling system provides a fluent API for configuring the visual appearance of markdown elements. `MarkdownStyles` serves as the central configuration object:

```mermaid
graph LR
    MarkdownStyles["MarkdownStyles"]
    
    MarkdownStyles --> LinkStyle["linkStyle()<br/>(links appearance)"]
    MarkdownStyles --> TitleStyle0["setTitleStyle(0)<br/>(H1 headers)"]
    MarkdownStyles --> TitleStyle1["setTitleStyle(1)<br/>(H2 headers)"]
    MarkdownStyles --> TitleStyleN["setTitleStyle(n)<br/>(other headers)"]
    
    LinkStyle --> IconConfig["icon('local://mipmap/link')"]
    TitleStyle0 --> SizeConfig["TitleStyle.create(1.5f)"]
    SizeConfig --> TitleIcon["icon('local://mipmap/title')"]
```

Applications retrieve default styles and customize them before passing to the widget:

```kotlin
val styles = MarkdownStyles.getDefaultStyles()
styles.linkStyle().icon("local://mipmap/link")
styles.setTitleStyle(0, TitleStyle.create(1.5f).icon("local://mipmap/title"))
markdownTextView.init(styles, callback)
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:38-41]()

---

## Interaction Model

User interactions with markdown content are handled through the `ElementClickEventCallback` interface, which defines handlers for various clickable elements:

| Callback Method | Triggered By | Parameters | Return Type |
|----------------|--------------|------------|-------------|
| `onLinkClicked` | Markdown links | `Map<String?, Any?>` containing URL | `Boolean` (handled) |
| `onFootnoteClicked` | Footnote references | `String` index | `void` |
| `onImageClicked` | Markdown images | `String` url, `String` description | `void` |
| `onTextClickableSpanClicked` | Custom clickable spans | `View`, `String` link, `String` entityID, `ClickableTextType` | `Boolean` (handled) |
| `exposureSpmBehavior` | Element exposure events | `List<EventModel>` | `void` |

The callback interface enables applications to implement custom behaviors for user interactions:

```kotlin
markdownTextView.init(styles, object : ElementClickEventCallback {
    override fun onLinkClicked(params: Map<String?, Any?>?): Boolean {
        val url = params?.get(ElementClickEventCallback.PARAM_KEY_LINK) as String?
        if(url.equals("open://printer")) {
            startActivity(Intent(this@MainActivity, PrinterActivity::class.java))
            return true
        }
        return false
    }
    
    override fun onImageClicked(url: String?, description: String?) {
        // Handle image clicks
    }
    // ... other callbacks
})
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:41-78]()

---

## Handler Abstraction

The system uses handler interfaces to enable pluggable implementations for cross-cutting concerns. The primary example is image loading:

```mermaid
classDiagram
    class ImageHandler {
        <<interface>>
        +loadImage(context, url, callback)
        +loadImage(context, url, width, height, callback)
        +loadImageSync(context, url) Drawable
        +loadImageSync(context, url, width, height) Drawable
    }
    
    class MyImageHandler {
        -loadDrawableResource(context, url, width, height) Drawable
        -getResourceIdByName(packageName, className, name) int
        +loadImage(context, url, callback)
        +loadImage(context, url, width, height, callback)
        +loadImageSync(context, url) Drawable
        +loadImageSync(context, url, width, height) Drawable
    }
    
    class Glide {
        <<external library>>
        +with(context)
        +load(url)
        +into(target)
    }
    
    ImageHandler <|.. MyImageHandler
    MyImageHandler --> Glide : "uses for remote images"
```

`MyImageHandler` provides a concrete implementation that supports both local resources (via `local://` scheme) and remote images (via Glide):

```java
@Override
public void loadImage(Context context, String url, Callback<Drawable> callback) {
    if (url.startsWith("local://")) {
        Drawable drawable = loadDrawableResource(context, url, 0, 0);
        if (drawable != null) {
            callback.onSuccess(drawable);
        }
        return;
    }
    // Use Glide for remote images
    Glide.with(context).load(url).apply(new RequestOptions().override(defaultW))
        .into(new SimpleTarget<Drawable>() { ... });
}
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:23-104]()

---

## Dependency Management

The build system declares dependencies using Gradle's version catalog approach, ensuring consistent versions across modules:

| Dependency Category | Libraries | Version/Source |
|--------------------|-----------|----------------|
| **Android Core** | `androidx.core.ktx`, `androidx.appcompat` | `libs.androidx.*` |
| **Lifecycle** | `androidx.lifecycle.runtime.ktx` | `libs.androidx.lifecycle.runtime.ktx` |
| **Compose** | `androidx.compose.bom`, `androidx.ui`, `androidx.material3` | Platform BOM |
| **Image Loading** | Glide | `5.0.4` |
| **Material Design** | `material` | `libs.material` |
| **Testing** | JUnit, Espresso, Compose Test | Various `libs.*` |

The core library dependency is exposed using the `api` configuration rather than `implementation`, making it part of the demo app's public API surface:

```gradle
api project(':fluid-markdown')
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:36-58]()

---

## Build Configuration

The Android application targets a broad range of devices through its SDK configuration:

| Configuration | Value | Description |
|--------------|-------|-------------|
| `namespace` | `com.fluid.afm` | Application package namespace |
| `compileSdk` | `35` | SDK version used for compilation |
| `minSdk` | `21` | Minimum supported Android version (Lollipop) |
| `targetSdk` | `35` | Target Android version |
| `sourceCompatibility` | `Java 11` | Java language level |
| `jvmTarget` | `11` | Kotlin JVM target |

ProGuard minification is disabled in the build configuration (`minifyEnabled false`), prioritizing debuggability over binary size optimization.

**Sources:** [Android/AntFluid/app-sample/build.gradle:7-33]()

---

## Thread Safety and Lifecycle

The initialization pattern uses a static flag to ensure single initialization, but relies on application-level lifecycle management:

```kotlin
companion object {
    @JvmStatic
    var initialed = false
}
```

This approach assumes that:
1. `MainActivity` is the entry point and will be created before other activities
2. The static flag persists across activity lifecycle events
3. The `AFMInitializer.init()` call registers global handlers that persist for the application lifetime

Applications using multiple entry points or complex initialization sequences should ensure `AFMInitializer.init()` is called from the `Application` class rather than individual activities.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:23-37]()

---

# Page: AFM Framework Integration

# AFM Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java)

</details>



## Purpose and Scope

This document describes how the AFM (AntFluid Markdown) framework is initialized and configured within the FluidMarkdown application. It covers the one-time initialization pattern, image handler registration, and the configuration parameters required before markdown rendering can be performed. For details on how markdown content is rendered after initialization, see [Markdown Rendering System](#2.2). For specifics on image loading implementation, see [Image Handling](#2.3).

## Overview

The AFM framework requires explicit initialization before any markdown rendering operations can be performed. This initialization is typically done once per application lifecycle, using the `AFMInitializer` class to register framework components such as image handlers. The demo application implements a one-time initialization pattern using a static flag to ensure initialization occurs only once, even if the main activity is recreated.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:34-37]()

## Initialization Architecture

The following diagram illustrates the relationship between the initialization components and their code entities:

```mermaid
graph TB
    MainActivity["MainActivity"]
    AFMInitializer["AFMInitializer"]
    ImageHandlerInterface["ImageHandler<br/>(Interface)"]
    MyImageHandler["MyImageHandler<br/>(Implementation)"]
    PrinterMarkDownTextView["PrinterMarkDownTextView"]
    
    MainActivity -->|"calls init()"| AFMInitializer
    MainActivity -->|"creates instance"| MyImageHandler
    MainActivity -->|"uses after init"| PrinterMarkDownTextView
    
    AFMInitializer -->|"registers"| ImageHandlerInterface
    MyImageHandler -.->|"implements"| ImageHandlerInterface
    PrinterMarkDownTextView -->|"retrieves handler from"| AFMInitializer
    
    subgraph "One-Time Pattern"
        InitFlag["static initialed flag"]
        MainActivity -->|"checks/sets"| InitFlag
    end
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:23-37]()

## Initialization Process

The AFM framework initialization follows a strict sequence that must be completed before any markdown widgets are configured or used.

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant Activity as MainActivity
    participant InitFlag as "static initialed"
    participant AFMInit as AFMInitializer
    participant Handler as MyImageHandler
    participant Widget as PrinterMarkDownTextView
    
    Activity->>InitFlag: Check initialed flag
    
    alt First initialization
        InitFlag-->>Activity: false
        Activity->>InitFlag: Set initialed = true
        Activity->>Handler: Create new instance
        Activity->>AFMInit: init(context, null, handler, null)
        AFMInit->>AFMInit: Register ImageHandler globally
        AFMInit-->>Activity: Initialization complete
    else Already initialized
        InitFlag-->>Activity: true
        Activity->>Activity: Skip initialization
    end
    
    Activity->>Widget: findViewById()
    Activity->>Widget: init(styles, callback)
    Activity->>Widget: setMarkdownText(markdown)
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:28-37](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:38-80]()

### Initialization Code Pattern

The initialization is performed in `MainActivity.onCreate()` using a static flag to ensure it occurs only once:

| Component | Purpose |
|-----------|---------|
| `MainActivity.initialed` | Static boolean flag tracking initialization state |
| `AFMInitializer.init()` | Static method performing framework initialization |
| `this` (Context) | Application context for framework operations |
| `MyImageHandler()` | Custom implementation of `ImageHandler` interface |

The initialization call at [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:36]() takes four parameters:

```
AFMInitializer.init(this, null, MyImageHandler(), null)
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:34-37]()

## AFMInitializer Parameters

The `AFMInitializer.init()` method accepts four parameters, though the demo application only utilizes two:

| Parameter Position | Type | Demo Value | Purpose |
|-------------------|------|------------|---------|
| 1 | `Context` | `this` | Application or activity context for framework operations |
| 2 | Unknown | `null` | Reserved parameter (not used in demo) |
| 3 | `ImageHandler` | `MyImageHandler()` | Custom image loading implementation |
| 4 | Unknown | `null` | Reserved parameter (not used in demo) |

The most critical parameter is the third one: the `ImageHandler` implementation. This handler is registered globally and used by all `PrinterMarkDownTextView` instances to load images referenced in markdown content.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:36]()

## ImageHandler Registration

The `ImageHandler` interface defines the contract for loading images within markdown content. The framework expects an implementation that can handle both asynchronous and synchronous image loading operations.

### ImageHandler Interface Methods

```mermaid
classDiagram
    class ImageHandler {
        <<interface>>
        +loadImage(Context, String, Callback~Drawable~)
        +loadImage(Context, String, int, int, Callback~Drawable~)
        +loadImageSync(Context, String) Drawable
        +loadImageSync(Context, String, int, int) Drawable
    }
    
    class MyImageHandler {
        +loadImage(Context, String, Callback~Drawable~)
        +loadImage(Context, String, int, int, Callback~Drawable~)
        +loadImageSync(Context, String) Drawable
        +loadImageSync(Context, String, int, int) Drawable
        -loadDrawableResource(Context, String, int, int) Drawable
        -getResourceIdByName(String, String, String) int
    }
    
    class AFMInitializer {
        +init(Context, Object, ImageHandler, Object)$ void
    }
    
    ImageHandler <|.. MyImageHandler : implements
    AFMInitializer ..> ImageHandler : registers
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:23-130]()

### Handler Capabilities

The registered `MyImageHandler` implementation provides:

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `loadImage` | `Context`, `String`, `Callback<Drawable>` | void | Async load with default sizing |
| `loadImage` | `Context`, `String`, `int`, `int`, `Callback<Drawable>` | void | Async load with explicit dimensions |
| `loadImageSync` | `Context`, `String` | `Drawable` | Synchronous load with default sizing |
| `loadImageSync` | `Context`, `String`, `int`, `int` | `Drawable` | Synchronous load with explicit dimensions |

The handler supports both remote URLs (loaded via Glide) and local resources (identified by `local://` prefix).

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:24-40](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:89-104](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:106-129]()

## One-Time Initialization Pattern

The application implements a singleton-style initialization pattern using a static flag to prevent redundant initialization when activities are recreated.

### Implementation Details

The pattern uses a companion object in Kotlin to maintain state across activity instances:

```mermaid
stateDiagram-v2
    [*] --> NotInitialized: App Launch
    
    state "Check initialed flag" as Check
    state "Perform Initialization" as Init
    state "Skip Initialization" as Skip
    state "Use Framework" as Use
    
    NotInitialized --> Check: Activity onCreate()
    
    Check --> Init: initialed == false
    Check --> Skip: initialed == true
    
    Init --> SetFlag: Execute AFMInitializer.init()
    SetFlag --> Use: Set initialed = true
    
    Skip --> Use
    
    Use --> Check: Activity Recreated
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:23-37]()

### Static Flag Declaration

The flag is declared in the `MainActivity` companion object:

| Declaration | Location | Scope |
|-------------|----------|-------|
| `var initialed = false` | `MainActivity` companion object | Static across all `MainActivity` instances |

At [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:23-26](), the companion object defines:

```
companion object {
    @JvmStatic
    var initialed = false
}
```

The `@JvmStatic` annotation ensures the field is accessible from Java code and behaves as a true static field.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:23-26]()

## Initialization Timing

The initialization must occur before any markdown widgets are configured. The typical sequence in `MainActivity.onCreate()` is:

| Order | Operation | Code Reference |
|-------|-----------|----------------|
| 1 | Set content view | [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:30]() |
| 2 | Load markdown content string | [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:31]() |
| 3 | Find `PrinterMarkDownTextView` widget | [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:33]() |
| 4 | **Perform AFM initialization** | [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:34-37]() |
| 5 | Get default styles | [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:38]() |
| 6 | Configure styles | [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:39-40]() |
| 7 | Initialize widget with styles and callback | [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:41-78]() |
| 8 | Set markdown text for rendering | [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:80]() |

The initialization at step 4 must complete before step 7 (widget initialization), as the widget may immediately request image loading services during its `init()` call.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:28-80]()

## Integration Flow

The complete integration flow from application launch to markdown rendering:

```mermaid
flowchart TD
    Start["Application Launch"] --> OnCreate["MainActivity.onCreate()"]
    OnCreate --> CheckFlag{"Check static<br/>initialed flag"}
    
    CheckFlag -->|"false"| SetFlag["Set initialed = true"]
    CheckFlag -->|"true"| LoadContent
    
    SetFlag --> CallInit["AFMInitializer.init()<br/>parameters: context, null,<br/>MyImageHandler(), null"]
    CallInit --> RegisterHandler["Register MyImageHandler<br/>globally in AFM framework"]
    RegisterHandler --> LoadContent
    
    LoadContent["Load markdown string<br/>from resources"]
    LoadContent --> FindWidget["findViewById<br/>PrinterMarkDownTextView"]
    FindWidget --> CreateStyles["MarkdownStyles.getDefaultStyles()"]
    CreateStyles --> ConfigStyles["Configure LinkStyle,<br/>TitleStyle with icons"]
    ConfigStyles --> InitWidget["widget.init(styles, callback)"]
    InitWidget --> SetContent["widget.setMarkdownText(markdown)"]
    SetContent --> Render["Widget requests images<br/>via registered ImageHandler"]
    Render --> Display["Display rendered markdown"]
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:28-80]()

## Local Resource Loading Support

The registered `MyImageHandler` provides special handling for local resources using the `local://` URL scheme. This allows markdown content to reference application resources (drawables, mipmaps) directly.

### Local Resource URL Format

| URL Format | Example | Resolves To |
|------------|---------|-------------|
| `local://mipmap/{name}` | `local://mipmap/link` | Resource ID in `R.mipmap` class |
| `local://drawable/{name}` | `local://drawable/icon` | Resource ID in `R.drawable` class |

The handler parses the URI at [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:42-46]() using:

- `uri.getHost()` to extract resource type (e.g., "mipmap", "drawable")
- `uri.getPathSegments().get(0)` to extract resource name
- `getResourceIdByName()` to resolve to Android resource ID

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:26-32](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:42-67](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:91-96]()

## Summary

The AFM framework integration requires:

1. **One-time initialization** using `AFMInitializer.init()` before any markdown rendering
2. **ImageHandler registration** providing a custom implementation for image loading
3. **Static flag pattern** to prevent redundant initialization across activity lifecycle
4. **Proper sequencing** ensuring initialization occurs before widget configuration

The initialization establishes global framework state, particularly the registered `ImageHandler` instance, which is then used by all `PrinterMarkDownTextView` widgets throughout the application to load images referenced in markdown content.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:23-37](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:23-130]()

---

# Page: Markdown Rendering System

# Markdown Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java)

</details>



## Purpose and Scope

The Markdown Rendering System forms the core rendering engine of the FluidMarkdown framework, responsible for converting markdown text into formatted Android UI components. This system centers around the `PrinterMarkDownTextView` widget, which provides both static markdown display and animated typewriter-style rendering capabilities.

This document covers the rendering pipeline, widget configuration, and integration patterns. For AFM framework initialization, see [AFM Framework Integration](#2.1). For image loading implementation details, see [Image Handling](#2.3). For specific usage examples in activities, see [MainActivity](#3.1) and [Demo Activities](#3.2).

## Core Components Architecture

The markdown rendering system consists of several key components that work together to process and display markdown content:

### System Component Diagram

```mermaid
graph TB
    subgraph "Input Layer"
        MarkdownText["Markdown Text String"]
        MarkdownData["MarkdownData Model"]
    end
    
    subgraph "Configuration Layer"  
        MarkdownStyles["MarkdownStyles"]
        TitleStyle["TitleStyle"]
        LinkStyle["LinkStyle"] 
        ElementClickEventCallback["ElementClickEventCallback"]
    end
    
    subgraph "Core Rendering Engine"
        PrinterMarkDownTextView["PrinterMarkDownTextView"]
        MarkdownParserFactory["MarkdownParserFactory"]
        MarkdownParser["MarkdownParser"]
    end
    
    subgraph "Display Integration"
        RecyclerViewHolder["MarkdownHolder (RecyclerView.ViewHolder)"]
        NestedScrollView["NestedScrollView Container"]
    end
    
    MarkdownText --> PrinterMarkDownTextView
    MarkdownData --> PrinterMarkDownTextView
    MarkdownStyles --> PrinterMarkDownTextView
    TitleStyle --> MarkdownStyles
    LinkStyle --> MarkdownStyles
    ElementClickEventCallback --> PrinterMarkDownTextView
    MarkdownParserFactory --> MarkdownParser
    MarkdownParser --> PrinterMarkDownTextView
    PrinterMarkDownTextView --> RecyclerViewHolder
    PrinterMarkDownTextView --> NestedScrollView
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:15-16](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java:9-14](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:14-17]()

## Rendering Pipeline

The markdown rendering process follows a structured pipeline from raw text input to formatted display output:

### Rendering Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PMTV as "PrinterMarkDownTextView"
    participant MS as "MarkdownStyles"
    participant MPF as "MarkdownParserFactory" 
    participant MP as "MarkdownParser"
    participant CB as "ElementClickEventCallback"
    
    App->>MS: "getDefaultStyles()"
    MS-->>App: "Configured styles"
    App->>MS: "linkStyle().icon()"
    App->>MS: "setTitleStyle()"
    
    App->>PMTV: "init(styles, callback)"
    PMTV->>MPF: "Create parser"
    MPF-->>MP: "Parser instance"
    
    App->>PMTV: "setMarkdownText(content)"
    PMTV->>MP: "Parse markdown"
    MP-->>PMTV: "Parsed elements"
    PMTV->>PMTV: "Apply styles"
    PMTV->>PMTV: "Render to TextView"
    
    alt "Interactive elements clicked"
        PMTV->>CB: "onLinkClicked(params)"
        PMTV->>CB: "onImageClicked(url, desc)"
        PMTV->>CB: "onFootnoteClicked(index)"
    end
    
    alt "Typewriter mode"
        App->>PMTV: "startPrinting(content)"
        PMTV->>PMTV: "Animate character by character"
        App->>PMTV: "pause() / resume() / stop()"
    end
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:38-80](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:53-87]()

## Widget Configuration

The `PrinterMarkDownTextView` requires initialization with styles and callback configuration before use:

### Basic Configuration Pattern

| Configuration Step | Method | Purpose |
|-------------------|---------|---------|
| Style Creation | `MarkdownStyles.getDefaultStyles()` | Initialize base styling configuration |
| Icon Configuration | `styles.linkStyle().icon("local://mipmap/link")` | Set link indicator icons |
| Title Styling | `styles.setTitleStyle(0, TitleStyle.create(1.5f))` | Configure heading appearance |
| Widget Initialization | `markdownTextView.init(styles, callback)` | Apply styles and event handlers |
| Content Setting | `markdownTextView.setMarkdownText(markdown)` | Render markdown content |

### Advanced Configuration Options

For typewriter-style rendering, additional parameters control animation behavior:

```kotlin
markDownTextView.setPrintParams(25, 1)  // Speed and delay parameters
markDownTextView.startPrinting(content)  // Begin animated rendering
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:38-41](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:53-54](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java:19-21]()

## Usage Patterns

The rendering system supports three primary usage patterns:

### Static Display Pattern

Used in `MainActivity` for immediate markdown rendering:

```kotlin
markdownTextView.init(styles, callback)
markdownTextView.setMarkdownText(markdown)
```

### Typewriter Animation Pattern  

Used in `PrinterActivity` for character-by-character animated display:

```kotlin
markDownTextView.startPrinting(content)
markDownTextView.appendPrinting(content, isAppend)
markDownTextView.pause() / resume() / stopPrinting(message)
```

### RecyclerView Integration Pattern

Used in `MarkdownHolder` for list-based markdown display with state management:

```java
if (!markdownData.printData.hasBoundView) {
    mMarkdownTextView.setPrintData(markdownData.printData);
    mMarkdownTextView.startPrinting(markdownData.content);
} else {
    mMarkdownTextView.restore(markdownData.printData);
}
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:80](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:59-70](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java:24-31]()

## Event Handling System

The `ElementClickEventCallback` interface provides comprehensive interaction handling for markdown elements:

### Supported Event Types

| Event Method | Trigger | Parameters |
|-------------|---------|------------|
| `onLinkClicked` | Link tap/click | `params` map with link URL |
| `onImageClicked` | Image tap/click | `url`, `description` strings |
| `onFootnoteClicked` | Footnote reference tap | `index` string |
| `onTextClickableSpanClicked` | Custom clickable span tap | `widget`, `link`, `entityID`, `type` |
| `exposureSpmBehavior` | Scroll-based exposure tracking | `models` list for analytics |

### Event Integration with Scroll Tracking

The system integrates with `NestedScrollView` for exposure tracking:

```kotlin
scroller.setOnScrollChangeListener { _, _, _, _, _ ->
    markdownTextView.handleExposureSpm()
}
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:41-77](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:83-94]()

---

# Page: Image Handling

# Image Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java)

</details>



## Purpose and Scope

This document details the image loading architecture in FluidMarkdown's Android implementation. It covers the `MyImageHandler` class, which implements the AFM framework's `ImageHandler` interface to provide flexible image loading from both local Android resources and remote URLs using Glide. This system enables markdown images to be displayed efficiently with automatic sizing and caching.

For information about how the image handler is registered with the AFM framework, see [AFM Framework Integration](#2.1). For details on how images are rendered within markdown content, see [Markdown Rendering System](#2.2).

---

## Image Loading Architecture

FluidMarkdown uses a pluggable image loading architecture where the core library defines an `ImageHandler` interface, and the application provides a concrete implementation. This design allows applications to choose their preferred image loading library.

**Architecture Overview**

```mermaid
graph TB
    subgraph "AFM Framework"
        IH["ImageHandler<br/>(interface)"]
        AFMInit["AFMInitializer"]
    end
    
    subgraph "Application Implementation"
        MIH["MyImageHandler<br/>(implements ImageHandler)"]
    end
    
    subgraph "Image Loading Paths"
        LocalPath["Local Resource Path<br/>local://type/name"]
        RemotePath["Remote URL Path<br/>http(s)://..."]
    end
    
    subgraph "Loading Mechanisms"
        ReflectionLoader["Reflection-based<br/>Resource Loader"]
        GlideLoader["Glide Library<br/>Image Loader"]
    end
    
    subgraph "Rendering System"
        PMTV["PrinterMarkDownTextView"]
        Parser["MarkdownParser"]
    end
    
    AFMInit -->|"registers"| MIH
    MIH -->|"implements"| IH
    
    PMTV -->|"requests images via"| IH
    Parser -->|"detects image syntax"| PMTV
    
    MIH -->|"routes to"| LocalPath
    MIH -->|"routes to"| RemotePath
    
    LocalPath -->|"uses"| ReflectionLoader
    RemotePath -->|"uses"| GlideLoader
    
    ReflectionLoader -->|"returns Drawable"| MIH
    GlideLoader -->|"returns Drawable"| MIH
    MIH -->|"delivers via Callback"| PMTV
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:1-130]()

---

## ImageHandler Interface Contract

The `MyImageHandler` class implements four methods defined by the `ImageHandler` interface, providing both synchronous and asynchronous loading with optional dimension constraints.

| Method Signature | Purpose | Return Type |
|-----------------|---------|-------------|
| `loadImage(Context, String, Callback<Drawable>)` | Asynchronous load without specific dimensions | void |
| `loadImage(Context, String, int, int, Callback<Drawable>)` | Asynchronous load with width/height constraints | void |
| `loadImageSync(Context, String)` | Synchronous load without specific dimensions | Drawable |
| `loadImageSync(Context, String, int, int)` | Synchronous load with width/height constraints | Drawable |

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:24-129]()

---

## MyImageHandler Implementation

### URL Routing Logic

`MyImageHandler` distinguishes between local and remote images by examining the URL scheme. All methods follow the same routing pattern:

```mermaid
flowchart TD
    Start["loadImage() called<br/>with URL string"]
    CheckURL{"URL starts with<br/>'local://'?"}
    LocalHandler["loadDrawableResource()"]
    GlideHandler["Glide.with(context).load(url)"]
    Success["callback.onSuccess(drawable)"]
    
    Start --> CheckURL
    CheckURL -->|"Yes"| LocalHandler
    CheckURL -->|"No"| GlideHandler
    LocalHandler --> Success
    GlideHandler --> Success
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:26-39](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:91-103]()

---

### Local Resource Protocol

The `local://` protocol enables loading images from Android's resource system using a URI-based syntax.

**Protocol Format**

```
local://resource_type/resource_name
```

Where:
- `resource_type`: Android resource class (e.g., "drawable", "mipmap")
- `resource_name`: Resource identifier without extension

**Example:**
```
local://drawable/my_image
```

**Resource Loading Flow**

```mermaid
sequenceDiagram
    participant MIH as MyImageHandler
    participant URI as Uri.parse()
    participant Reflection as getResourceIdByName()
    participant Resources as ResourcesCompat
    participant Bitmap as Bitmap Scaling
    
    MIH->>URI: Parse "local://drawable/icon"
    URI-->>MIH: host="drawable", path="icon"
    
    MIH->>Reflection: getResourceIdByName(pkg, "drawable", "icon")
    Reflection->>Reflection: Class.forName("pkg.R")
    Reflection->>Reflection: Find R$drawable class
    Reflection->>Reflection: Get field "icon"
    Reflection-->>MIH: resourceId (int)
    
    MIH->>Resources: getDrawable(resourceId)
    Resources-->>MIH: Drawable instance
    
    alt width and height specified
        MIH->>Bitmap: Scale and crop bitmap
        Bitmap-->>MIH: Scaled BitmapDrawable
    end
    
    MIH-->>MIH: Return drawable
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:42-67](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:68-87]()

---

### Resource ID Resolution

The `getResourceIdByName()` method uses reflection to dynamically resolve resource identifiers at runtime, avoiding hardcoded resource IDs.

**Reflection-Based Resolution Process:**

```mermaid
graph LR
    A["packageName + '.R'"] --> B["Class.forName()"]
    B --> C["Get inner classes"]
    C --> D["Find matching class<br/>(e.g., R$drawable)"]
    D --> E["getField(name)"]
    E --> F["Return int resource ID"]
```

The method handles the following structure:
- **Input:** Package name, class name (resource type), field name (resource name)
- **Process:** Reflects on `R` class to find `R$<className>.<fieldName>`
- **Output:** Integer resource ID or 0 if not found

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:68-87]()

---

### Bitmap Scaling and Cropping

When loading local resources with specific dimensions, `MyImageHandler` performs intelligent scaling and cropping to match the requested size.

**Scaling Algorithm:**

```mermaid
flowchart TD
    Start["BitmapDrawable with<br/>width, height params"]
    Check{"Current size<br/>matches requested?"}
    Return["Return as-is"]
    CalcScale["Calculate scale:<br/>max(height/imgHeight, width/imgWidth)"]
    Scale["Scale bitmap to new dimensions"]
    Crop["Center crop to exact dimensions"]
    Wrap["Wrap in new BitmapDrawable"]
    
    Start --> Check
    Check -->|"Yes"| Return
    Check -->|"No"| CalcScale
    CalcScale --> Scale
    Scale --> Crop
    Crop --> Wrap
```

The algorithm ensures images fill the requested dimensions without distortion:
1. **Scale Up:** Uses the larger scale factor to ensure both dimensions are met or exceeded
2. **Center Crop:** Removes excess pixels from center to achieve exact dimensions

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:49-64]()

---

### Remote Image Loading with Glide

For remote URLs (HTTP/HTTPS), `MyImageHandler` delegates to the Glide library, which provides caching, memory management, and request lifecycle management.

**Glide Integration Details**

| Aspect | Implementation |
|--------|----------------|
| **Library Version** | Glide 5.0.4 |
| **Request Options** | `RequestOptions().override(width, height)` |
| **Default Width** | Screen width minus 24dp (for padding) |
| **Target Type** | `SimpleTarget<Drawable>` for async, `.into(width, height).get()` for sync |
| **Lifecycle** | Managed by `Glide.with(context)` |

**Asynchronous Loading Pattern:**

```mermaid
sequenceDiagram
    participant MIH as MyImageHandler
    participant Glide as Glide Library
    participant Cache as Memory/Disk Cache
    participant Network as Network Request
    participant Target as SimpleTarget
    participant Callback as Callback<Drawable>
    
    MIH->>Glide: with(context).load(url)
    MIH->>Glide: apply(RequestOptions.override())
    MIH->>Glide: into(SimpleTarget)
    
    Glide->>Cache: Check cache
    
    alt Cache Hit
        Cache-->>Glide: Cached drawable
    else Cache Miss
        Glide->>Network: Download image
        Network-->>Glide: Image bytes
        Glide->>Cache: Store in cache
    end
    
    Glide->>Target: onResourceReady(drawable)
    Target->>Callback: onSuccess(drawable)
    Callback-->>MIH: Complete
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:34-39](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:98-103]()

---

## Dimension Handling

`MyImageHandler` provides two loading modes based on whether dimensions are specified.

### Default Sizing (No Dimensions)

When dimensions are not specified:
- **Local resources:** Loaded at their intrinsic size
- **Remote images:** Constrained to screen width minus 24dp

The default width calculation:
```java
int defaultW = context.getResources().getDisplayMetrics().widthPixels - Utils.dpToPx(context, 24);
```

This ensures images fit within the screen with comfortable padding.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:33](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:111]()

### Constrained Sizing (With Dimensions)

When width and height are specified:
- **Local resources:** Scaled and center-cropped to exact dimensions
- **Remote images:** Glide applies `.override(width, height)` to request specific size

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:90-104](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:120-129]()

---

## Synchronous vs Asynchronous Loading

### Asynchronous Loading (Recommended)

The asynchronous methods use callbacks to deliver results, preventing UI thread blocking:

```java
public void loadImage(Context context, String url, Callback<Drawable> callback)
```

**Benefits:**
- Non-blocking UI thread
- Suitable for RecyclerView and dynamic content
- Handles loading failures gracefully

**Callback Interface:**
```java
Callback<Drawable> {
    void onSuccess(Drawable drawable);
}
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:24-40](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:90-104]()

### Synchronous Loading (Special Cases)

The synchronous methods block until the image is loaded:

```java
public Drawable loadImageSync(Context context, String url)
```

**Use Cases:**
- When called from background threads
- Pre-loading scenarios
- Specific rendering requirements

**Error Handling:**
- Returns `null` if loading fails
- Catches all `Throwable` exceptions from Glide

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:107-129]()

---

## Error Handling and Edge Cases

### Exception Management

```mermaid
graph TD
    LoadAttempt["Image Load Attempt"]
    
    subgraph "Local Resource Loading"
        LocalTry["Try resource lookup"]
        LocalCatch["Catch reflection exceptions:<br/>ClassNotFoundException,<br/>IllegalAccessException,<br/>NoSuchFieldException"]
        LocalReturn["Return null or 0"]
    end
    
    subgraph "Remote Loading (Sync)"
        GlideTry["Try Glide.get()"]
        GlideCatch["Catch Throwable"]
        GlideReturn["Return null"]
    end
    
    LoadAttempt --> LocalTry
    LoadAttempt --> GlideTry
    
    LocalTry --> LocalCatch
    GlideTry --> GlideCatch
    
    LocalCatch --> LocalReturn
    GlideCatch --> GlideReturn
```

**Handled Exceptions:**
- **Reflection errors:** Caught during resource ID lookup [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:83-85]()
- **Glide errors:** Caught during synchronous loading [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:114-115](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:126-127]()

### Null Safety

The implementation handles missing resources by:
- Returning `null` from sync methods when resources cannot be found
- Checking for `null` before invoking callbacks
- Validating resource ID is non-zero before attempting to load

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:27-31](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:47]()

---

## Integration Points

### Registration with AFM Framework

`MyImageHandler` must be registered during application initialization via `AFMInitializer`. See [AFM Framework Integration](#2.1) for details on the registration process.

### Usage in Markdown Rendering

The `PrinterMarkDownTextView` widget automatically requests images through the registered `ImageHandler` when parsing markdown image syntax (`![alt](url)`). The rendering system:

1. Parses image markdown syntax
2. Extracts image URL
3. Calls appropriate `ImageHandler` method
4. Receives `Drawable` via callback
5. Inserts image into rendered text

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:1-130]()

---

## Dependencies

### External Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| Glide | 5.0.4 | Remote image loading and caching |
| AndroidX Core | - | Resource compatibility utilities |

### AFM Framework Dependencies

| Component | Package | Purpose |
|-----------|---------|---------|
| `ImageHandler` | com.fluid.afm.handler | Interface contract |
| `ContextHolder` | com.fluid.afm | Application context access |
| `Utils` | com.fluid.afm.utils | DP to pixel conversion |
| `Callback<T>` | com.fluid.afm.func | Callback functional interface |

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MyImageHandler.java:1-21]()

---

# Page: Android Application Structure

# Android Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/AndroidManifest.xml](Android/AntFluid/app-sample/src/main/AndroidManifest.xml)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java)

</details>



This document provides an overview of the sample Android application structure within the FluidMarkdown repository, covering the activity hierarchy, navigation patterns, and resource organization. This page focuses on the high-level application architecture and entry points, while detailed implementation of individual activities is covered in subsequent sections. For core AFM framework integration details, see [AFM Framework Integration](#2.1). For UI layout specifications, see [Layout Files](#4.1).

## Application Manifest Structure

The Android application is defined in the manifest with a standard structure containing three main activities. The `com.fluid.markdown.MainActivity` serves as the launcher activity and primary entry point, while two demonstration activities showcase different rendering capabilities.

```mermaid
graph TD
    Manifest["AndroidManifest.xml"] --> App["Application com.fluid.afm"]
    App --> MA["MainActivity"]
    App --> PA["PrinterActivity"] 
    App --> LA["ListActivity"]
    
    MA --> Theme["@style/Theme.AntFluidMarkdown"]
    MA --> Intent["MAIN/LAUNCHER Intent Filter"]
    PA --> ThemeP["@style/Theme.AntFluidMarkdown"]
    LA --> Export["android:exported=false"]
    
    App --> Icon["@mipmap/ic_launcher"]
    App --> Label["@string/app_name"]
    App --> BackupRules["@xml/backup_rules"]
```

The application configuration includes standard Android settings with backup rules, app icons, and RTL support enabled for internationalization.

**Sources:** [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:1-34]()

## Activity Architecture

The application follows a hub-and-spoke navigation pattern with `MainActivity` as the central hub launching two specialized demonstration activities.

```mermaid
graph LR
    User[User] --> MainActivity["MainActivity<br/>com.fluid.markdown.MainActivity"]
    
    MainActivity --> PrinterDemo["open://printer link"]
    MainActivity --> ListDemo["open://list_printer link"]
    
    PrinterDemo --> PrinterActivity["PrinterActivity<br/>com.fluid.markdown.demos.PrinterActivity"]
    ListDemo --> ListActivity["ListActivity<br/>com.fluid.markdown.demos.ListActivity"]
    
    MainActivity --> PMTView["PrinterMarkDownTextView<br/>R.id.textView"]
    MainActivity --> ScrollView["NestedScrollView<br/>R.id.scrollView"]
    
    PrinterActivity --> RecyclerView["RecyclerView<br/>R.id.recyclerView"]
    PrinterActivity --> EditText["EditText<br/>R.id.editor"]
    
    ListActivity --> ListRecyclerView["RecyclerView<br/>R.id.recycler"]
    ListActivity --> AddButton["Button<br/>R.id.add"]
```

Each activity serves a distinct purpose: `MainActivity` demonstrates basic markdown rendering with clickable links, `PrinterActivity` provides an interactive typewriter-style rendering interface, and `ListActivity` shows dynamic list-based markdown display.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:22-96](), [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:15-31]()

## Navigation Flow and Link Handling

The application implements custom URL scheme handling for internal navigation through the `ElementClickEventCallback` interface in `MainActivity`.

```mermaid
sequenceDiagram
    participant User
    participant MainActivity
    participant ElementClickEventCallback
    participant PrinterActivity
    participant ListActivity
    
    User->>MainActivity: "Launch App"
    MainActivity->>MainActivity: "setContentView(R.layout.layout_main)"
    MainActivity->>MainActivity: "findViewById<PrinterMarkDownTextView>(R.id.textView)"
    
    User->>MainActivity: "Click markdown link"
    MainActivity->>ElementClickEventCallback: "onLinkClicked(params)"
    ElementClickEventCallback->>ElementClickEventCallback: "Check URL scheme"
    
    alt URL == "open://printer"
        ElementClickEventCallback->>PrinterActivity: "startActivity(Intent)"
    else URL == "open://list_printer"  
        ElementClickEventCallback->>ListActivity: "startActivity(Intent)"
    else External URL
        ElementClickEventCallback->>User: "Toast message"
    end
```

The navigation system uses custom URL schemes (`open://printer`, `open://list_printer`) embedded in markdown content to trigger activity transitions, providing a seamless integration between markdown content and application navigation.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:41-53]()

## UI Component Hierarchy

The application uses standard Android UI components organized in a hierarchical structure optimized for markdown display.

| Activity | Root Layout | Primary Components | Key UI Elements |
|----------|-------------|-------------------|-----------------|
| `MainActivity` | `R.layout.layout_main` | `NestedScrollView`, `PrinterMarkDownTextView` | Scrollable markdown content |
| `PrinterActivity` | `R.layout.activity_printer` | `RecyclerView`, `EditText`, Control buttons | Interactive markdown editor |
| `ListActivity` | `R.layout.activity_list` | `RecyclerView`, `LinearLayoutManager` | Dynamic list display |

The `NestedScrollView` in `MainActivity` provides scroll event handling for exposure tracking through the `handleExposureSpm()` method, enabling analytics integration for markdown element visibility.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:30-31,81-94](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:25-27](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:17-19]()

## Application Initialization Pattern

The application uses a singleton initialization pattern for the AFM framework to ensure single-time setup across activity lifecycles.

```mermaid
graph TD
    AppStart["App Launch"] --> MainActivity["MainActivity.onCreate()"]
    MainActivity --> InitCheck["Check initialed flag"]
    
    InitCheck -->|false| AFMInit["AFMInitializer.init(context, null, MyImageHandler(), null)"]
    InitCheck -->|true| StyleSetup["MarkdownStyles.getDefaultStyles()"]
    
    AFMInit --> SetFlag["initialed = true"]
    SetFlag --> StyleSetup
    
    StyleSetup --> LinkStyle["styles.linkStyle().icon('local://mipmap/link')"]
    LinkStyle --> TitleStyle["styles.setTitleStyle(0, TitleStyle.create(1.5f))"]
    TitleStyle --> WidgetInit["markdownTextView.init(styles, callback)"]
```

The static `initialed` boolean flag prevents multiple framework initializations, while the `MyImageHandler` provides custom image loading capabilities for markdown content rendering.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:23-40]()

---

# Page: MainActivity

# MainActivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/AndroidManifest.xml](Android/AntFluid/app-sample/src/main/AndroidManifest.xml)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt)
- [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml](Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml)

</details>



## Purpose and Scope

This document covers the `MainActivity` class, which serves as the primary entry point for the FluidMarkdown sample application. It demonstrates the basic setup and usage of the AFM (AntFluid Markdown) framework, including initialization, markdown rendering, and interactive event handling.

For information about the demonstration activities launched from MainActivity, see [Demo Activities](#3.2). For details about the core markdown rendering system, see [Markdown Rendering System](#2.2).

## Overview

The `MainActivity` class is located at [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:22]() and extends `AppCompatActivity`. It serves as the main demonstration hub for the FluidMarkdown framework, providing a scrollable interface that displays formatted markdown content with interactive elements and navigation links to other demo activities.

```mermaid
graph TD
    Start["App Launch"] --> MainActivity["MainActivity.onCreate()"]
    MainActivity --> Init["AFM Framework Initialization"]
    Init --> Styles["Configure Markdown Styles"]
    Styles --> Setup["Setup PrinterMarkDownTextView"]
    Setup --> Content["Load Sample Markdown Content"]
    Content --> Events["Register Event Callbacks"]
    Events --> Display["Display Rendered Content"]
    
    Display --> UserInteraction["User Interactions"]
    UserInteraction --> LinkClick["Link Click Events"]
    UserInteraction --> ImageClick["Image Click Events"]
    UserInteraction --> Scroll["Scroll Events"]
    
    LinkClick --> PrinterDemo["Launch PrinterActivity"]
    LinkClick --> ListDemo["Launch ListActivity"]
    LinkClick --> Toast["Show Toast Message"]
    
    Scroll --> ExposureTrack["Handle Exposure Tracking"]
```

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:28-96]()

## AFM Framework Initialization

The MainActivity handles one-time initialization of the AFM framework using a static flag to ensure initialization occurs only once across the application lifecycle.

| Component | Description | Implementation |
|-----------|-------------|----------------|
| `initialed` | Static flag preventing duplicate initialization | [MainActivity.kt:25]() |
| `AFMInitializer.init()` | Framework initialization call | [MainActivity.kt:36]() |
| `MyImageHandler` | Custom image handler for loading images | [MainActivity.kt:36]() |

The initialization process follows this pattern:

```mermaid
flowchart LR
    Check["Check initialed flag"] --> IsInit{"initialed == true?"}
    IsInit -->|No| SetFlag["initialed = true"]
    SetFlag --> CallInit["AFMInitializer.init(context, null, MyImageHandler(), null)"]
    CallInit --> Complete["Initialization Complete"]
    IsInit -->|Yes| Skip["Skip Initialization"]
    Skip --> Complete
```

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:34-37]()

## UI Structure and Layout

The MainActivity uses a simple vertical layout structure defined in `layout_main.xml`:

```mermaid
graph TD
    Root["LinearLayout (Root)"] --> Header["LinearLayout (Header)"]
    Root --> ScrollContainer["NestedScrollView"]
    
    Header --> Title["TextView (Demo Title)"]
    Header --> Divider["View (Divider Line)"]
    
    ScrollContainer --> MarkdownView["PrinterMarkDownTextView"]
    
    subgraph "Key Properties"
        RootProps["orientation: vertical<br/>fitsSystemWindows: true"]
        HeaderProps["height: 50dp<br/>background: colorPrimary"]
        ScrollProps["layout_weight: 1<br/>background: white"]
        MarkdownProps["margin: 12dp<br/>width: match_parent"]
    end
```

The layout components are:

| Element | ID | Purpose |
|---------|----|---------| 
| `NestedScrollView` | `scrollView` | Provides scrollable container for markdown content |
| `PrinterMarkDownTextView` | `textView` | Core widget for rendering markdown content |
| Header `LinearLayout` | N/A | Contains title and visual separator |

Sources: [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:1-46]()

## Markdown Style Configuration

MainActivity configures custom markdown styles before initializing the `PrinterMarkDownTextView`:

```mermaid
graph LR
    GetDefault["MarkdownStyles.getDefaultStyles()"] --> LinkIcon["Configure Link Icon"]
    LinkIcon --> TitleStyle["Configure Title Style"]
    TitleStyle --> Initialize["markdownTextView.init(styles, callbacks)"]
    
    subgraph "Style Details"
        LinkDetails["linkStyle().icon('local://mipmap/link')"]
        TitleDetails["TitleStyle.create(1.5f).icon('local://mipmap/title')"]
    end
```

The style configuration includes:
- **Link Style**: Adds a custom link icon from local mipmap resources
- **Title Style**: Sets font size multiplier to 1.5x and adds title icon for level 0 headings

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:38-40]()

## Event Handling System

MainActivity implements a comprehensive `ElementClickEventCallback` to handle various user interactions with markdown elements:

```mermaid
graph TD
    ElementClick["Element Click Event"] --> EventType{"Event Type"}
    
    EventType --> LinkClick["onLinkClicked()"]
    EventType --> FootnoteClick["onFootnoteClicked()"]
    EventType --> ImageClick["onImageClicked()"]
    EventType --> SpanClick["onTextClickableSpanClicked()"]
    EventType --> Exposure["exposureSpmBehavior()"]
    
    LinkClick --> SpecialUrl{"Special URL?"}
    SpecialUrl -->|"open://printer"| LaunchPrinter["Start PrinterActivity"]
    SpecialUrl -->|"open://list_printer"| LaunchList["Start ListActivity"]
    SpecialUrl -->|Other| ShowToast["Show URL Toast"]
    
    FootnoteClick --> FootnoteToast["Show Footnote Toast"]
    ImageClick --> ImageToast["Show Image Description Toast"]
    SpanClick --> SpanToast["Show Span Details Toast"]
    Exposure --> LogModels["Log EventModel List"]
```

### Event Callback Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `onLinkClicked()` | Handles markdown link clicks, with special routing for demo activities | `Boolean` |
| `onFootnoteClicked()` | Processes footnote reference clicks | `void` |
| `onImageClicked()` | Manages image click events | `void` |
| `onTextClickableSpanClicked()` | Handles clickable text span interactions | `Boolean` |
| `exposureSpmBehavior()` | Processes exposure tracking events | `void` |

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:41-77]()

## Content Loading and Display

The MainActivity loads sample markdown content from string resources and displays it through the configured `PrinterMarkDownTextView`:

```mermaid
sequenceDiagram
    participant MainActivity
    participant Resources
    participant PrinterMarkDownTextView
    participant AFMFramework
    
    MainActivity->>Resources: getString(R.string.toPrinter)
    MainActivity->>Resources: getString(R.string.toList)
    MainActivity->>Resources: getString(R.string.sample)
    Resources-->>MainActivity: Markdown content strings
    
    MainActivity->>MainActivity: Concatenate markdown strings
    MainActivity->>PrinterMarkDownTextView: setMarkdownText(markdown)
    PrinterMarkDownTextView->>AFMFramework: Process and render markdown
    AFMFramework-->>PrinterMarkDownTextView: Rendered content
```

The content loading process:
1. Retrieves three string resources containing markdown content
2. Concatenates them into a single markdown string
3. Passes the combined content to `PrinterMarkDownTextView` for rendering

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:31](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:80]()

## Scroll Handling and Exposure Tracking

MainActivity implements scroll change detection to support exposure tracking functionality:

```mermaid
graph LR
    ScrollEvent["NestedScrollView.OnScrollChangeListener"] --> ScrollChange["onScrollChange()"]
    ScrollChange --> Parameters["scrollX, scrollY, oldScrollX, oldScrollY"]
    Parameters --> HandleExposure["markdownTextView.handleExposureSpm()"]
    HandleExposure --> TrackingData["Update Exposure Tracking"]
```

The scroll handling mechanism:
- Registers an `OnScrollChangeListener` on the `NestedScrollView`
- Triggers exposure tracking updates on every scroll change
- Enables the framework to monitor which markdown elements are currently visible to the user

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:81-94]()

## Navigation to Demo Activities

MainActivity serves as a navigation hub, using special URL schemes in markdown links to launch demonstration activities:

| URL Scheme | Target Activity | Purpose |
|------------|----------------|---------|
| `open://printer` | `PrinterActivity` | Demonstrates typewriter-style markdown rendering |
| `open://list_printer` | `ListActivity` | Shows markdown rendering in RecyclerView lists |

The navigation implementation uses Intent-based activity launching when these special URLs are detected in link click events.

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/MainActivity.kt:44-49]()

---

# Page: Demo Activities

# Demo Activities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/AndroidManifest.xml](Android/AntFluid/app-sample/src/main/AndroidManifest.xml)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java)

</details>



## Purpose and Scope

This document provides an overview of the demonstration activities in the FluidMarkdown Android application. These activities showcase different markdown rendering capabilities and use cases beyond the basic display demonstrated in MainActivity. The app-sample module includes two specialized demo activities: `PrinterActivity` and `ListActivity`.

For information about the main entry point and basic markdown display, see [MainActivity](#3.1). For detailed documentation of individual demo activities, see [PrinterActivity](#3.2.1) and [ListActivity](#3.2.2).

## Activity Overview

The application declares three activities in its manifest, each serving a distinct demonstration purpose:

| Activity | Purpose | Export Status | Key Feature Demonstrated |
|----------|---------|---------------|-------------------------|
| `MainActivity` | Main entry point | Exported (launcher) | Basic markdown rendering with user interaction callbacks |
| `PrinterActivity` | Animated printing demo | Not exported | Typewriter-style animated markdown rendering with playback controls |
| `ListActivity` | List display demo | Not exported | Efficient rendering of multiple markdown items in RecyclerView |

Sources: [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:15-31]()

## Activity Declaration and Manifest Configuration

```mermaid
graph TB
    subgraph "AndroidManifest.xml"
        APP["Application<br/>theme: Theme.AntFluidMarkdown"]
        
        MAIN["MainActivity<br/>android:exported='true'<br/>android:label='@string/app_name'"]
        PRINTER["PrinterActivity<br/>android:exported='false'<br/>theme: Theme.AntFluidMarkdown"]
        LIST["ListActivity<br/>android:exported='false'"]
        
        INTENT["Intent Filter<br/>ACTION_MAIN<br/>CATEGORY_LAUNCHER"]
    end
    
    APP --> MAIN
    APP --> PRINTER
    APP --> LIST
    MAIN --> INTENT
    
    MAIN -.->|"Link navigation<br/>open://printer"| PRINTER
    MAIN -.->|"Link navigation<br/>open://list_printer"| LIST
```

**Diagram: Activity Declaration Structure**

The `MainActivity` is the only exported activity with a launcher intent filter, making it the application's entry point. The demo activities (`PrinterActivity` and `ListActivity`) are launched via custom URL schemes handled by `MainActivity`'s link click callback mechanism.

Sources: [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:5-32]()

## Component Usage Comparison

```mermaid
graph TB
    subgraph "PrinterActivity"
        PA_CLASS["PrinterActivity<br/>extends AppCompatActivity"]
        PA_PMTV["PrinterMarkDownTextView<br/>Created programmatically"]
        PA_RV["RecyclerView<br/>Single-item adapter"]
        PA_EDIT["EditText<br/>Content input"]
        PA_BTNS["Control Buttons<br/>start, stop, pause, resume, append"]
        PA_SWITCH["SwitchCompat<br/>Append mode toggle"]
        
        PA_CLASS --> PA_RV
        PA_RV --> PA_PMTV
        PA_CLASS --> PA_EDIT
        PA_CLASS --> PA_BTNS
        PA_CLASS --> PA_SWITCH
    end
    
    subgraph "ListActivity"
        LA_CLASS["ListActivity<br/>extends AppCompatActivity"]
        LA_ADAPTER["MarkwonListAdapter<br/>Custom RecyclerView.Adapter"]
        LA_RV["RecyclerView<br/>LinearLayoutManager"]
        LA_BTN_ADD["Add Button<br/>Adds items dynamically"]
        LA_DATA["MarkdownData<br/>Model for list items"]
        
        LA_CLASS --> LA_RV
        LA_RV --> LA_ADAPTER
        LA_CLASS --> LA_BTN_ADD
        LA_BTN_ADD --> LA_DATA
        LA_ADAPTER --> LA_DATA
    end
    
    subgraph "Shared Components"
        PMTV_WIDGET["PrinterMarkDownTextView"]
        MD_STYLES["MarkdownStyles"]
        MD_PARSER["MarkdownParser"]
    end
    
    PA_PMTV -.->|uses| PMTV_WIDGET
    LA_ADAPTER -.->|"ViewHolder contains"| PMTV_WIDGET
    PMTV_WIDGET -.->|"configured by"| MD_STYLES
    PMTV_WIDGET -.->|"parses via"| MD_PARSER
```

**Diagram: Component Relationships in Demo Activities**

Both demo activities utilize `PrinterMarkDownTextView` but in different contexts. `PrinterActivity` creates a single instance programmatically and wraps it in a `RecyclerView` for scroll behavior, while `ListActivity` uses a custom adapter that creates multiple instances for efficient list rendering.

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:1-90](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:1-33]()

## PrinterActivity Overview

`PrinterActivity` demonstrates animated markdown rendering with a typewriter effect. The activity creates a `PrinterMarkDownTextView` instance and configures it with print parameters controlling the animation speed.

### Key Implementation Details

The activity is implemented in [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:19-90]() and includes:

- **Single TextView Setup**: Creates `PrinterMarkDownTextView` programmatically and wraps it in a single-item RecyclerView adapter [PrinterActivity.java:33-51]()
- **Print Configuration**: Calls `setPrintParams(25, 1)` to configure animation timing [PrinterActivity.java:54]()
- **Playback Controls**: Implements start, stop, pause, resume, and append operations [PrinterActivity.java:56-87]()
- **Input Handling**: Uses `EditText` for content input and a `SwitchCompat` for append mode toggle [PrinterActivity.java:29-66]()

For detailed documentation of printing controls and parameters, see [PrinterActivity](#3.2.1).

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:19-90]()

## ListActivity Overview

`ListActivity` demonstrates efficient rendering of multiple markdown items in a scrollable list using RecyclerView's view recycling mechanism.

### Key Implementation Details

The activity is implemented in [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:13-32]() and includes:

- **RecyclerView Setup**: Configures `RecyclerView` with `LinearLayoutManager` in vertical orientation [ListActivity.java:28-30]()
- **Custom Adapter**: Uses `MarkwonListAdapter` for managing markdown items [ListActivity.java:21]()
- **Dynamic Content**: Implements an "Add" button that appends new markdown items to the list [ListActivity.java:22-24]()
- **Stack Behavior**: Configures layout manager with `setStackFromEnd(true)` to anchor items at the bottom [ListActivity.java:29]()

For detailed documentation of the adapter implementation and view recycling, see [ListActivity](#3.2.2) and [Data Models and Adapters](#3.3).

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:13-32]()

## Navigation Flow

```mermaid
stateDiagram-v2
    [*] --> MainActivity: "App Launch"
    
    MainActivity --> PrinterActivity: "ElementClickEventCallback<br/>onLinkClicked('open://printer')"
    MainActivity --> ListActivity: "ElementClickEventCallback<br/>onLinkClicked('open://list_printer')"
    
    PrinterActivity --> MainActivity: "onBackPressed()"
    ListActivity --> MainActivity: "onBackPressed()"
    
    state PrinterActivity {
        [*] --> EditContent
        EditContent --> Printing: "findViewById(R.id.start).onClick"
        Printing --> Paused: "findViewById(R.id.pause).onClick"
        Paused --> Printing: "findViewById(R.id.resume).onClick"
        Printing --> Stopped: "findViewById(R.id.stop).onClick"
        EditContent --> Appending: "findViewById(R.id.append).onClick"
    }
    
    state ListActivity {
        [*] --> ViewingList
        ViewingList --> AddingItem: "findViewById(R.id.add).onClick"
        AddingItem --> ViewingList: "adapter.addData(MarkdownData)"
    }
```

**Diagram: Navigation and State Flow**

Navigation to demo activities is handled through `MainActivity`'s `ElementClickEventCallback.onLinkClicked()` implementation, which interprets custom URL schemes. Both demo activities provide back navigation via `onBackPressed()` [PrinterActivity.java:28](), [ListActivity.java:26]().

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:28](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:25-27]()

## Feature Comparison

The following table summarizes the distinct capabilities demonstrated by each activity:

| Feature | PrinterActivity | ListActivity | MainActivity |
|---------|----------------|--------------|--------------|
| **Primary Use Case** | Animated markdown rendering | Multiple items in list | Basic display with interactions |
| **Rendering Mode** | Typewriter animation | Static display | Static display |
| **Content Source** | User-editable `EditText` | Predefined string resource | Hardcoded markdown string |
| **RecyclerView Usage** | Single-item wrapper | Multi-item list | Not used |
| **User Controls** | Start, Stop, Pause, Resume, Append | Add items, Back | Link/image/footnote clicks |
| **State Management** | Print state (`MarkDownPrintData`) | Adapter dataset | Not applicable |
| **Initialization** | `init()` + `setPrintParams()` | `init()` only | `init()` only |

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:53-87](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:20-30]()

## Summary

The demo activities serve as concrete examples of integrating `PrinterMarkDownTextView` in different scenarios:

- **PrinterActivity** demonstrates advanced animation capabilities with fine-grained playback control, showcasing the widget's printing API methods (`startPrinting()`, `stopPrinting()`, `pause()`, `resume()`, `appendPrinting()`)
- **ListActivity** demonstrates efficient multi-item rendering using RecyclerView's view recycling pattern with the custom `MarkwonListAdapter`

Both activities are accessible via custom URL schemes (`open://printer`, `open://list_printer`) from links in `MainActivity`'s markdown content, providing a cohesive demonstration experience.

---

# Page: PrinterActivity

# PrinterActivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java)
- [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml](Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml)

</details>



## Purpose and Scope

The `PrinterActivity` provides an interactive demonstration of the typewriter-style markdown rendering capabilities within the FluidMarkdown framework. This activity showcases animated text printing effects where markdown content appears character by character, simulating a typewriter or printer output. Users can control the printing process through start, stop, pause, resume, and append operations.

For information about the main application entry point, see [MainActivity](#3.1). For details about list-based markdown display, see [ListActivity](#3.2.2).

## Activity Overview

`PrinterActivity` is a demonstration activity that combines user input with real-time animated markdown rendering. The activity centers around a single `PrinterMarkDownTextView` widget embedded within a `RecyclerView`, allowing users to input markdown text and observe the typewriter animation effect as it renders.

```mermaid
graph TB
    subgraph "PrinterActivity Structure"
        PA["PrinterActivity<br/>(AppCompatActivity)"]
        ET["EditText<br/>(mEditText)"]
        RV["RecyclerView<br/>(recyclerView)"]
        PMTV["PrinterMarkDownTextView<br/>(markDownTextView)"]
        
        subgraph "Control Buttons"
            START["start button"]
            STOP["stop button"] 
            PAUSE["pause button"]
            RESUME["resume button"]
            APPEND["append button"]
            CLEAR["clear button"]
        end
        
        subgraph "Configuration"
            AS["appendSwitch<br/>(SwitchCompat)"]
            IA["isAppend<br/>(boolean flag)"]
        end
    end
    
    PA --> ET
    PA --> RV
    RV --> PMTV
    PA --> START
    PA --> STOP
    PA --> PAUSE
    PA --> RESUME
    PA --> APPEND
    PA --> CLEAR
    PA --> AS
    AS --> IA
```

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:19-90]()

## UI Structure and Layout

The activity layout follows a vertical linear structure with three main sections: a custom toolbar, input controls area, and the markdown display area.

### Layout Hierarchy

| Component | Purpose | Layout Properties |
|-----------|---------|-------------------|
| `LinearLayout` (root) | Main container | Vertical orientation, match_parent |
| Custom Toolbar | Navigation and title | 50dp height, primary color background |
| `ConstraintLayout` | Input controls container | Wraps content, contains all interactive elements |
| `RecyclerView` | Markdown display area | Single-item list containing PrinterMarkDownTextView |

```mermaid
graph TD
    subgraph "UI Layout Structure"
        ROOT["LinearLayout<br/>(root container)"]
        
        subgraph "Header Section"
            TOOLBAR["LinearLayout<br/>(toolbar)"]
            BACK["ImageView<br/>(back button)"]
            TITLE["TextView<br/>(printer title)"]
        end
        
        subgraph "Input Section"
            CONSTRAINT["ConstraintLayout<br/>(main)"]
            SCROLL["ScrollView<br/>(editorContainer)"]
            EDITOR["EditText<br/>(editor)"]
            CLEAR_BTN["Button<br/>(clear)"]
        end
        
        subgraph "Control Section"
            START_BTN["TextView<br/>(start)"]
            STOP_BTN["TextView<br/>(stop)"]
            APPEND_BTN["TextView<br/>(append)"]
            SWITCH["SwitchCompat<br/>(appendSwitch)"]
            PAUSE_BTN["TextView<br/>(pause)"]
            RESUME_BTN["TextView<br/>(resume)"]
        end
        
        subgraph "Display Section"
            RV_DISPLAY["RecyclerView<br/>(recyclerView)"]
        end
    end
    
    ROOT --> TOOLBAR
    ROOT --> CONSTRAINT
    ROOT --> RV_DISPLAY
    TOOLBAR --> BACK
    TOOLBAR --> TITLE
    CONSTRAINT --> SCROLL
    CONSTRAINT --> CLEAR_BTN
    CONSTRAINT --> START_BTN
    CONSTRAINT --> STOP_BTN
    CONSTRAINT --> APPEND_BTN
    CONSTRAINT --> SWITCH
    CONSTRAINT --> PAUSE_BTN
    CONSTRAINT --> RESUME_BTN
    SCROLL --> EDITOR
```

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:1-170]()

## Control Flow and User Interactions

The activity implements a comprehensive set of controls for managing the typewriter animation effect. Each control button triggers specific methods on the `PrinterMarkDownTextView` instance.

### Interaction Sequence

```mermaid
sequenceDiagram
    participant User
    participant EditText as "EditText<br/>(mEditText)"
    participant StartBtn as "start button"
    participant PrinterView as "PrinterMarkDownTextView<br/>(markDownTextView)"
    participant StopBtn as "stop button"
    participant PauseBtn as "pause button"
    participant ResumeBtn as "resume button"
    participant AppendBtn as "append button"
    
    User->>EditText: "Input markdown text"
    User->>StartBtn: "Click start"
    StartBtn->>PrinterView: "startPrinting(content)"
    PrinterView-->>User: "Begin typewriter animation"
    
    alt User wants to pause
        User->>PauseBtn: "Click pause"
        PauseBtn->>PrinterView: "pause()"
        PrinterView-->>User: "Animation paused"
    end
    
    alt User wants to resume
        User->>ResumeBtn: "Click resume" 
        ResumeBtn->>PrinterView: "resume()"
        PrinterView-->>User: "Animation resumed"
    end
    
    alt User wants to stop
        User->>StopBtn: "Click stop"
        StopBtn->>PrinterView: "stopPrinting('stopped')"
        PrinterView-->>User: "Animation stopped with message"
    end
    
    alt User wants to append
        User->>AppendBtn: "Click append"
        AppendBtn->>PrinterView: "appendPrinting(content, isAppend)"
        PrinterView-->>User: "Additional content animated"
    end
```

### Control Button Implementation

| Button | Method Called | Line Reference | Functionality |
|--------|---------------|----------------|---------------|
| Start | `startPrinting(content)` | [56-61]() | Begins typewriter animation with EditText content |
| Stop | `stopPrinting(getString(R.string.stopped))` | [74-76]() | Halts animation and displays stop message |
| Pause | `pause()` | [81-83]() | Temporarily suspends animation |
| Resume | `resume()` | [85-87]() | Continues paused animation |
| Append | `appendPrinting(content, isAppend)` | [67-72]() | Adds content to existing animation |
| Clear | `setText("")` | [77-79]() | Clears EditText input field |

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:56-87]()

## Integration with AFM Framework

The activity integrates with the AFM (AntFluid Markdown) framework through the `PrinterMarkDownTextView` widget, which provides the core typewriter animation functionality.

### Framework Integration Points

```mermaid
graph LR
    subgraph "PrinterActivity Integration"
        PA["PrinterActivity"]
        PMTV["PrinterMarkDownTextView"]
        
        subgraph "AFM Framework Components"
            MS["MarkdownStyles<br/>.getDefaultStyles()"]
            PP["setPrintParams<br/>(25, 1)"]
        end
        
        subgraph "RecyclerView Setup"
            RV["RecyclerView"]
            ADAPTER["Anonymous Adapter"]
            VH["ViewHolder"]
            LM["LinearLayoutManager"]
        end
    end
    
    PA --> PMTV
    PMTV --> MS
    PMTV --> PP
    PA --> RV
    RV --> ADAPTER
    RV --> LM
    ADAPTER --> VH
    VH --> PMTV
```

### Technical Configuration

The `PrinterMarkDownTextView` is configured with specific parameters for optimal typewriter effect:

- **Styling**: Initialized with `MarkdownStyles.getDefaultStyles()` 
- **Print Parameters**: Set to `setPrintParams(25, 1)` for character delay and timing
- **Container**: Embedded as single item in RecyclerView with `LinearLayoutManager`
- **Layout Behavior**: RecyclerView configured with `setStackFromEnd(true)` for bottom-up display

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:30-54]()

## Technical Implementation Details

### RecyclerView Adapter Implementation

The activity uses an anonymous `RecyclerView.Adapter` with minimal implementation to wrap the single `PrinterMarkDownTextView`:

```mermaid
graph TB
    subgraph "Adapter Implementation"
        ADAPTER["RecyclerView.Adapter<br/>(Anonymous)"]
        
        subgraph "Overridden Methods"
            OCVH["onCreateViewHolder()<br/>returns ViewHolder with PMTV"]
            OBVH["onBindViewHolder()<br/>(empty implementation)"]
            GIC["getItemCount()<br/>returns 1"]
        end
        
        subgraph "ViewHolder Structure" 
            VH["RecyclerView.ViewHolder"]
            PMTV_REF["PrinterMarkDownTextView<br/>(itemView)"]
        end
    end
    
    ADAPTER --> OCVH
    ADAPTER --> OBVH  
    ADAPTER --> GIC
    OCVH --> VH
    VH --> PMTV_REF
```

### Append Functionality

The append feature includes a toggle switch (`SwitchCompat`) that controls the append behavior through the `isAppend` boolean flag:

- **Switch State Tracking**: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:62-66]()
- **Append Method Call**: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:67-72]()

The `appendPrinting(content, isAppend)` method allows users to add additional content to the existing animation, with the boolean parameter controlling how the append operation behaves.

**Sources:** [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/PrinterActivity.java:35-51](), [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:123-131]()

---

# Page: ListActivity

# ListActivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java)
- [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml](Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml)

</details>



## Purpose and Scope

`ListActivity` demonstrates efficient rendering of multiple markdown items in a scrollable `RecyclerView`. The activity showcases dynamic list management, allowing users to add new `MarkdownData` entries on demand while maintaining proper view recycling and state management through `MarkwonListAdapter`.

Related pages: [PrinterActivity](#3.2.1) for animated markdown rendering, [Data Models and Adapters](#3.3) for `MarkwonListAdapter` and `MarkdownHolder` implementation details, [Layout Files](#4.1) for `activity_list.xml` and `list_item.xml` structure.

## Activity Structure

`ListActivity` extends `AppCompatActivity` and implements the list demonstration entry point at [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:13]().

#### Class Initialization Flow

```mermaid
graph TB
    LA["ListActivity"]
    onCreate["onCreate(Bundle)"]
    setContentView["setContentView(R.layout.activity_list)"]
    getSample["getString(R.string.sample)"]
    createAdapter["new MarkwonListAdapter()"]
    addListener["findViewById(R.id.add).setOnClickListener()"]
    backListener["findViewById(R.id.back).setOnClickListener()"]
    findRecycler["findViewById(R.id.recycler)"]
    setLayoutMgr["setLayoutManager(LinearLayoutManager)"]
    setAdapter["setAdapter(adapter)"]
    
    LA --> onCreate
    onCreate --> setContentView
    onCreate --> getSample
    onCreate --> createAdapter
    onCreate --> addListener
    onCreate --> backListener
    onCreate --> findRecycler
    findRecycler --> setLayoutMgr
    findRecycler --> setAdapter
    
    addListener -.->|"triggers"| addData["adapter.addData(new MarkdownData(sampleString))"]
    backListener -.->|"triggers"| backPressed["onBackPressed()"]
```

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:13-32]()
</thinking>

The `onCreate()` method performs the following initialization sequence:

| Step | Method Call | Line Reference | Purpose |
|------|-------------|----------------|---------|
| 1 | `setContentView(R.layout.activity_list)` | [ListActivity.java:19]() | Inflates activity layout |
| 2 | `getString(R.string.sample)` | [ListActivity.java:20]() | Loads markdown sample text |
| 3 | `new MarkwonListAdapter()` | [ListActivity.java:21]() | Creates adapter instance |
| 4 | `findViewById(R.id.add).setOnClickListener()` | [ListActivity.java:22-24]() | Configures add button handler |
| 5 | `findViewById(R.id.back).setOnClickListener()` | [ListActivity.java:25-27]() | Configures back button handler |
| 6 | `recyclerView.setLayoutManager()` | [ListActivity.java:29]() | Sets `LinearLayoutManager` with `setStackFromEnd(true)` |
| 7 | `recyclerView.setAdapter(adapter)` | [ListActivity.java:30]() | Binds adapter to RecyclerView |

The activity initialization occurs in the `onCreate` method, which performs several key setup operations:

| Operation | Code Reference | Purpose |
|-----------|----------------|---------|
| Layout Inflation | `setContentView(R.layout.activity_list)` | Loads the activity's UI layout |
| Sample Data Loading | `getString(R.string.sample)` | Retrieves markdown sample content |
| Adapter Creation | `new MarkwonListAdapter()` | Instantiates the RecyclerView adapter |
| Button Listeners | `findViewById().setOnClickListener()` | Sets up user interaction handlers |
| RecyclerView Setup | `recyclerView.setLayoutManager()` | Configures list display properties |

## RecyclerView Integration

The `ListActivity` integrates with Android's RecyclerView system through the `MarkwonListAdapter` class, which manages the display of `MarkdownData` objects in list format.

```mermaid
graph LR
    subgraph "RecyclerView System"
        RV["RecyclerView"]
        LM["LinearLayoutManager"]
        A["MarkwonListAdapter"]
        MH["MarkdownHolder"]
    end
    
    subgraph "Data Layer"
        MD["MarkdownData"]
        SS["Sample String Resource"]
        MDL["List<MarkdownData>"]
    end
    
    subgraph "Layout Layer"  
        LI["list_item.xml"]
        PMT["PrinterMarkDownTextView"]
    end
    
    RV --> LM
    RV --> A
    A --> MH
    A --> MDL
    MDL --> MD
    
    MH --> LI
    LI --> PMT
    
    SS --> MD
```

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:21-30](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkwonListAdapter.java:15-41]()

The RecyclerView configuration includes specific setup parameters:

- **Layout Manager**: `LinearLayoutManager` with vertical orientation and `setStackFromEnd(true)` to display newest items at the bottom
- **Adapter**: `MarkwonListAdapter` that manages `MarkdownData` objects
- **View Holder**: `MarkdownHolder` instances created for each list item
- **Layout Resource**: `R.layout.list_item` used for individual item display

## Data Flow and User Interaction

The activity supports two primary user interactions: adding new markdown content and navigating back to the previous screen.

```mermaid
sequenceDiagram
    participant U as "User"
    participant LA as "ListActivity"
    participant A as "MarkwonListAdapter" 
    participant RV as "RecyclerView"
    participant MH as "MarkdownHolder"
    
    U->>LA: "Launch Activity"
    LA->>LA: "onCreate()"
    LA->>A: "new MarkwonListAdapter()"
    LA->>RV: "setAdapter(adapter)"
    
    U->>LA: "Click Add Button"
    LA->>LA: "getString(R.string.sample)"
    LA->>A: "addData(new MarkdownData(sampleString))"
    A->>A: "mData.add(markdownData)"
    A->>RV: "notifyItemInserted(position)"
    RV->>MH: "onCreateViewHolder() / onBindViewHolder()"
    MH-->>U: "Rendered Markdown Item"
    
    U->>LA: "Click Back Button"  
    LA->>LA: "onBackPressed()"
```

Sources: [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/ListActivity.java:22-27](), [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkwonListAdapter.java:36-40]()

The data flow follows this execution pattern:

1. **Initialization**: `onCreate()` instantiates `MarkwonListAdapter` and configures `RecyclerView` with `LinearLayoutManager`
2. **Add Operation**: Add button click → `getString(R.string.sample)` retrieves text → `new MarkdownData(sampleString)` creates model → `adapter.addData()` appends to list → `notifyItemInserted()` triggers view update
3. **Rendering**: `RecyclerView` invokes `onCreateViewHolder()` and `onBindViewHolder()` → `MarkdownHolder` binds `MarkdownData` → `PrinterMarkDownTextView` renders markdown
4. **Navigation**: Back button invokes `onBackPressed()` for activity stack navigation

## UI Components

The activity's user interface is defined in `activity_list.xml` and consists of three main sections arranged vertically.

```mermaid
graph TB
    subgraph "Activity Layout Structure"
        LL["LinearLayout (Root)"]
        
        subgraph "Header Section"
            HeaderLL["LinearLayout (Header)"]
            BackBtn["ImageView (Back Button)"]
            TitleTV["TextView (List Title)"]
        end
        
        subgraph "Action Section"
            AddBtn["Button (Add)"]
        end
        
        subgraph "Content Section" 
            RV["RecyclerView (List Content)"]
        end
    end
    
    LL --> HeaderLL
    LL --> AddBtn
    LL --> RV
    
    HeaderLL --> BackBtn
    HeaderLL --> TitleTV
```

Sources: [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml:1-52]()

The UI component specifications include:

| Component | ID | Properties | Function |
|-----------|----|-----------:|----------|
| Root LinearLayout | `@+id/main` | Vertical orientation, gray background | Container for all elements |
| Header LinearLayout | N/A | Horizontal orientation, primary color background | Title bar with navigation |
| Back Button | `@+id/back` | Arrow icon, click listener | Returns to previous screen |
| Title TextView | N/A | "List" text, white color, bold styling | Displays activity title |
| Add Button | `@+id/add` | Blue background, "Add" text | Triggers addition of new markdown item |
| RecyclerView | `@+id/recycler` | Bottom stacking, padding, clip disabled | Displays dynamic markdown list |

The RecyclerView is configured with `android:stackFromBottom="true"` and the LinearLayoutManager uses `setStackFromEnd(true)`, ensuring that new items appear at the bottom of the list and the view automatically scrolls to show the latest additions.

---

# Page: Data Models and Adapters

# Data Models and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownData.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownData.java)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java)
- [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkwonListAdapter.java](Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkwonListAdapter.java)
- [Android/AntFluid/app-sample/src/main/res/layout/list_item.xml](Android/AntFluid/app-sample/src/main/res/layout/list_item.xml)

</details>



This document covers the data structures and RecyclerView components used for displaying markdown content in scrollable lists within the FluidMarkdown Android application. These components enable the dynamic list demonstration functionality described in [ListActivity](#3.2.2).

For information about the core markdown rendering system, see [Markdown Rendering System](#2.2). For details about the user interface layouts, see [Layout Files](#4.1).

## MarkdownData Model

The `MarkdownData` class serves as the primary data model for representing markdown content that can be displayed in RecyclerView lists. This lightweight model encapsulates both the raw markdown content and the associated printing state.

| Field | Type | Purpose |
|-------|------|---------|
| `content` | `String` | Raw markdown text to be rendered |
| `printData` | `PrinterMarkDownTextView.MarkDownPrintData` | State data for typewriter-style printing animation |

The model follows a simple constructor pattern where the markdown content is provided during instantiation, and the `printData` field is automatically initialized with a new `MarkDownPrintData` instance [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownData.java:9-12](). This design ensures that each markdown item maintains its own printing state, enabling proper animation management in scrollable lists.

**Sources:** Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownData.java

## MarkdownHolder ViewHolder

The `MarkdownHolder` class implements the ViewHolder pattern for RecyclerView, managing individual markdown items within the list. Each ViewHolder contains a `PrinterMarkDownTextView` widget configured with default markdown styles and link icons.

### Initialization Process

```mermaid
graph TD
    constructor["MarkdownHolder(itemView)"] --> findViewById["findViewById(R.id.markdown)"]
    findViewById --> getStyles["MarkdownStyles.getDefaultStyles()"]
    getStyles --> setIcon["styles.linkStyle().icon('local://mipmap/link')"]
    setIcon --> init["mMarkdownTextView.init(styles, null)"]
    
    style constructor fill:#f9f9f9
    style init fill:#f9f9f9
```

During construction [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java:16-22](), the ViewHolder:

1. Locates the `PrinterMarkDownTextView` within the item layout
2. Retrieves default markdown styles
3. Configures link styling with a custom icon reference
4. Initializes the text view with the configured styles

### Data Binding Logic

The `bind` method implements intelligent state management for markdown rendering [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java:24-31]():

```mermaid
graph TD
    bind["bind(MarkdownData)"] --> checkBound{"printData.hasBoundView?"}
    checkBound -->|false| setPrintData["setPrintData(markdownData.printData)"]
    setPrintData --> startPrinting["startPrinting(markdownData.content)"]
    checkBound -->|true| restore["restore(markdownData.printData)"]
    
    style bind fill:#e8f5e8
    style startPrinting fill:#fff3e0
    style restore fill:#fff3e0
```

This conditional logic ensures that:
- **New items** trigger fresh markdown parsing and typewriter animation
- **Previously bound items** restore their existing state, maintaining scroll position and animation progress

**Sources:** Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java

## MarkwonListAdapter Implementation

The `MarkwonListAdapter` extends `RecyclerView.Adapter<MarkdownHolder>` to manage the collection of markdown items. The adapter maintains an internal `ArrayList<MarkdownData>` and provides methods for dynamic content addition.

### Core Adapter Methods

| Method | Purpose | Implementation Details |
|--------|---------|----------------------|
| `onCreateViewHolder` | Creates new ViewHolder instances | Inflates `list_item` layout and wraps in `MarkdownHolder` |
| `onBindViewHolder` | Binds data to existing ViewHolder | Delegates to `MarkdownHolder.bind()` method |
| `getItemCount` | Returns total item count | Returns size of internal data list |
| `addData` | Adds new markdown content | Appends to list and triggers adapter notifications |

### Dynamic Content Addition

The `addData` method [Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkwonListAdapter.java:36-40]() implements proper RecyclerView update notifications:

```mermaid
sequenceDiagram
    participant Client
    participant MarkwonListAdapter
    participant RecyclerView
    
    Client->>MarkwonListAdapter: addData(markdownData)
    MarkwonListAdapter->>MarkwonListAdapter: mData.add(markdownData)
    MarkwonListAdapter->>RecyclerView: notifyItemInserted(position)
    MarkwonListAdapter->>RecyclerView: notifyItemChanged(position, size)
    RecyclerView->>MarkwonListAdapter: onCreateViewHolder() or onBindViewHolder()
```

This approach triggers efficient RecyclerView updates with proper animations when new content is added dynamically.

**Sources:** Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkwonListAdapter.java

## Data Flow Architecture

The complete data flow from model creation to UI rendering follows this pattern:

```mermaid
graph LR
    subgraph "Data Layer"
        MarkdownData["MarkdownData<br/>content + printData"]
    end
    
    subgraph "Adapter Layer" 
        MarkwonListAdapter["MarkwonListAdapter<br/>List&lt;MarkdownData&gt; management"]
    end
    
    subgraph "View Layer"
        MarkdownHolder["MarkdownHolder<br/>ViewHolder + bind logic"]
        PrinterMarkDownTextView["PrinterMarkDownTextView<br/>Markdown rendering widget"]
    end
    
    subgraph "RecyclerView Framework"
        RecyclerView["RecyclerView<br/>Scroll container"]
        LayoutManager["LinearLayoutManager<br/>Item positioning"]
    end
    
    MarkdownData --> MarkwonListAdapter
    MarkwonListAdapter --> MarkdownHolder
    MarkdownHolder --> PrinterMarkDownTextView
    RecyclerView --> MarkwonListAdapter
    RecyclerView --> LayoutManager
    LayoutManager --> MarkdownHolder
```

This architecture separates concerns between data management, view recycling, and markdown rendering, enabling efficient display of large markdown document collections.

**Sources:** Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownData.java, Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java, Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkwonListAdapter.java

## Class Relationship Diagram

```mermaid
classDiagram
    class MarkdownData {
        +String content
        +MarkDownPrintData printData
        +MarkdownData(String content)
    }
    
    class MarkwonListAdapter {
        -List~MarkdownData~ mData
        +onCreateViewHolder(ViewGroup, int) MarkdownHolder
        +onBindViewHolder(MarkdownHolder, int)
        +getItemCount() int
        +addData(MarkdownData)
    }
    
    class MarkdownHolder {
        -PrinterMarkDownTextView mMarkdownTextView
        +MarkdownHolder(View)
        +bind(MarkdownData)
    }
    
    class RecyclerView_Adapter~MarkdownHolder~ {
        <<abstract>>
    }
    
    class RecyclerView_ViewHolder {
        <<abstract>>
    }
    
    class PrinterMarkDownTextView {
        +init(MarkdownStyles, callbacks)
        +setPrintData(MarkDownPrintData)
        +startPrinting(String)
        +restore(MarkDownPrintData)
    }
    
    MarkwonListAdapter --|> RecyclerView_Adapter~MarkdownHolder~
    MarkdownHolder --|> RecyclerView_ViewHolder
    MarkwonListAdapter "1" --> "*" MarkdownData : manages
    MarkdownHolder "1" --> "1" MarkdownData : binds
    MarkdownHolder "1" --> "1" PrinterMarkDownTextView : contains
```

This diagram illustrates the inheritance relationships and composition patterns between the data model, adapter, and ViewHolder components, showing how they integrate with the Android RecyclerView framework and the FluidMarkdown rendering system.

**Sources:** Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownData.java, Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkdownHolder.java, Android/AntFluid/app-sample/src/main/java/com/fluid/markdown/demos/MarkwonListAdapter.java

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml](Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml)
- [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml](Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml)
- [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml](Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml)
- [Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher.xml](Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher.xml)

</details>



This document covers the user interface resources used in the FluidMarkdown Android demo application, including XML layouts, drawable resources, and application icons. These resources define the visual structure and appearance of the three main activities: MainActivity, PrinterActivity, and ListActivity.

For information about how these UI components are used programmatically by activities, see [Android Application Structure](#3). For details about the build configuration that packages these resources, see [Build System and Configuration](#5).

## Overview of UI Resource Architecture

The FluidMarkdown demo application organizes UI resources following standard Android conventions. The resource structure supports the three demonstration activities while maintaining a consistent visual design using shared colors, drawables, and layout patterns.

```mermaid
graph TB
    subgraph "UI Resource Structure"
        LAYOUTS["layout/<br/>Activity Layouts"]
        DRAWABLES["drawable/<br/>Backgrounds & Icons"]
        MIPMAPS["mipmap-*/<br/>Launcher Icons"]
        VALUES["values/<br/>Strings & Colors"]
    end
    
    subgraph "Activity Layouts"
        MAIN["layout_main.xml<br/>MainActivity Layout"]
        PRINTER["activity_printer.xml<br/>PrinterActivity Layout"]
        LIST["activity_list.xml<br/>ListActivity Layout"]
        LISTITEM["list_item.xml<br/>RecyclerView Item"]
    end
    
    subgraph "Shared Resources"
        COLORPRIMARY["@color/colorPrimary<br/>Toolbar Background"]
        EDITORBG["@drawable/editor_bg<br/>Input Background"]
        CIRCLE["@drawable/circle<br/>Button Shape"]
        ARROW["@drawable/baseline_arrow_back_24<br/>Back Button"]
    end
    
    LAYOUTS --> MAIN
    LAYOUTS --> PRINTER
    LAYOUTS --> LIST
    LAYOUTS --> LISTITEM
    
    MAIN --> COLORPRIMARY
    PRINTER --> COLORPRIMARY
    LIST --> COLORPRIMARY
    
    PRINTER --> EDITORBG
    PRINTER --> CIRCLE
    
    PRINTER --> ARROW
    LIST --> ARROW
    
    DRAWABLES --> EDITORBG
    DRAWABLES --> CIRCLE
    DRAWABLES --> ARROW
```

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml](), [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml](), [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml]()

## Layout Component Hierarchy

The application employs three primary layout files, each serving a specific demonstration purpose. All layouts share a common toolbar pattern with the `@color/colorPrimary` background.

### MainActivity Layout Structure

The `layout_main.xml` file defines the simplest layout, consisting of a custom toolbar and a scrollable markdown display area.

```mermaid
graph TB
    ROOT["LinearLayout<br/>Root Container<br/>orientation=vertical"]
    TOOLBAR["LinearLayout<br/>50dp height<br/>@color/colorPrimary"]
    TITLE["TextView<br/>@string/demo<br/>20sp bold"]
    DIVIDER["View<br/>1dp separator<br/>#ccc"]
    SCROLL["NestedScrollView<br/>id=scrollView<br/>layout_weight=1"]
    PMTV["PrinterMarkDownTextView<br/>id=textView<br/>12dp margin"]
    
    ROOT --> TOOLBAR
    ROOT --> SCROLL
    TOOLBAR --> TITLE
    TOOLBAR --> DIVIDER
    SCROLL --> PMTV
```

Key components in [layout_main.xml:1-46]():

| Component | ID | Type | Purpose |
|-----------|-----|------|---------|
| Root Container | - | `LinearLayout` | Vertical layout with `fitsSystemWindows="true"` |
| Toolbar | - | `LinearLayout` | 50dp fixed height with `@color/colorPrimary` background |
| Title | - | `TextView` | Displays `@string/demo` in white, 20sp bold |
| Scroll Container | `scrollView` | `NestedScrollView` | Scrollable container with `layout_weight="1"` |
| Markdown View | `textView` | `PrinterMarkDownTextView` | Custom markdown rendering widget from core library |

The [PrinterMarkDownTextView:38-42]() is the central UI component, integrated directly from the `fluid-markdown` core library using the fully qualified class name `com.fluid.afm.markdown.widget.PrinterMarkDownTextView`.

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:1-46]()

### PrinterActivity Layout Structure

The `activity_printer.xml` file presents a more complex layout with an editor area, control buttons, and a results display.

```mermaid
graph TB
    ROOT["LinearLayout<br/>Root Container<br/>orientation=vertical"]
    TOOLBAR["LinearLayout<br/>50dp toolbar"]
    BACK["ImageView<br/>id=back<br/>@drawable/baseline_arrow_back_24"]
    TITLE["TextView<br/>@string/printer"]
    
    CONSTRAINT["ConstraintLayout<br/>id=main<br/>Control Panel"]
    EDITORSCROLL["ScrollView<br/>id=editorContainer<br/>150dp height"]
    EDITOR["EditText<br/>id=editor<br/>Input Area"]
    CLEAR["Button<br/>id=clear<br/>25dp circle"]
    
    START["TextView<br/>id=start<br/>@string/start"]
    STOP["TextView<br/>id=stop<br/>@string/stop"]
    APPEND["TextView<br/>id=append<br/>@string/appendText"]
    SWITCH["SwitchCompat<br/>id=appendSwitch<br/>@string/append"]
    PAUSE["TextView<br/>id=pause<br/>@string/pause"]
    RESUME["TextView<br/>id=resume<br/>@string/resume"]
    
    RECYCLER["RecyclerView<br/>id=recyclerView<br/>Results Display"]
    
    ROOT --> TOOLBAR
    ROOT --> CONSTRAINT
    ROOT --> RECYCLER
    
    TOOLBAR --> BACK
    TOOLBAR --> TITLE
    
    CONSTRAINT --> EDITORSCROLL
    CONSTRAINT --> CLEAR
    CONSTRAINT --> START
    CONSTRAINT --> STOP
    CONSTRAINT --> APPEND
    CONSTRAINT --> SWITCH
    CONSTRAINT --> PAUSE
    CONSTRAINT --> RESUME
    
    EDITORSCROLL --> EDITOR
```

Control button layout from [activity_printer.xml:83-158]():

| Button ID | Text Resource | Position | Purpose |
|-----------|---------------|----------|---------|
| `start` | `@string/start` | Top row, left | Initiates markdown printing animation |
| `stop` | `@string/stop` | Top row, center | Stops printing animation |
| `append` | `@string/appendText` | Top row, right | Appends new content |
| `appendSwitch` | `@string/append` | Top row, far right | Toggle append mode |
| `pause` | `@string/pause` | Bottom row, left | Pauses animation |
| `resume` | `@string/resume` | Bottom row, center | Resumes animation |

The editor area is defined in [activity_printer.xml:56-80]() with a `ScrollView` containing an `EditText` styled with a custom background `@drawable/editor_bg` and placeholder text `@string/input_markdown_text`.

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:1-170]()

### ListActivity Layout Structure

The `activity_list.xml` file provides a simple layout for displaying markdown items in a scrollable list.

```mermaid
graph TB
    ROOT["LinearLayout<br/>Root Container<br/>orientation=vertical<br/>#F5F5F5 background"]
    TOOLBAR["LinearLayout<br/>50dp toolbar<br/>@color/colorPrimary"]
    BACK["ImageView<br/>id=back<br/>Back button"]
    TITLE["TextView<br/>@string/list"]
    ADD["Button<br/>id=add<br/>@string/add<br/>#1677FF"]
    RECYCLER["RecyclerView<br/>id=recycler<br/>12dp padding"]
    
    ROOT --> TOOLBAR
    ROOT --> ADD
    ROOT --> RECYCLER
    
    TOOLBAR --> BACK
    TOOLBAR --> TITLE
```

Components from [activity_list.xml:1-52]():

| Component | ID | Styling | Configuration |
|-----------|-----|---------|---------------|
| Background | - | `#F5F5F5` | Light gray background for entire activity |
| Back Button | `back` | `@drawable/baseline_arrow_back_24` | Navigation to previous screen |
| Add Button | `add` | `#1677FF` background, 2dp margin | Adds new markdown items to list |
| RecyclerView | `recycler` | `clipToPadding="false"` | Displays markdown items with `stackFromBottom="true"` |

The `RecyclerView` at [activity_list.xml:44-50]() uses `android:stackFromBottom="true"` to build the list from bottom to top, supporting a chat-like interface pattern.

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml:1-52]()

## Common UI Patterns

All three activity layouts share consistent design patterns that create a unified user experience across the demonstration application.

### Toolbar Pattern

Each activity implements a standardized toolbar using a `LinearLayout` with fixed 50dp height and `@color/colorPrimary` background:

```mermaid
graph LR
    TOOLBAR["LinearLayout<br/>50dp height<br/>colorPrimary bg<br/>center_vertical gravity"]
    BACK["ImageView<br/>baseline_arrow_back_24<br/>12dp marginStart"]
    TITLE["TextView<br/>20sp bold<br/>white color<br/>12dp marginStart"]
    
    TOOLBAR --> BACK
    TOOLBAR --> TITLE
```

Implementation pattern seen in:
- [layout_main.xml:8-29]() - Title only, no back button
- [activity_printer.xml:10-35]() - Back button + title
- [activity_list.xml:10-34]() - Back button + title

### Button Styling

The application uses `TextView` components styled as buttons with consistent appearance:

| Style Property | Value | Purpose |
|---------------|-------|---------|
| Background | `#1677FF` | Primary blue color for all action buttons |
| Text Color | `@color/white` | White text for contrast |
| Padding | `12dp` | Consistent touch target sizing |
| Min Width | `70dp` | Ensures buttons are not too narrow |

Examples in [activity_printer.xml:83-158]() where `TextView` elements serve as clickable buttons with `android:background="#1677FF"` and `android:textColor="@color/white"`.

### Scroll Container Configuration

Scrollable content areas consistently use specific attributes:

```mermaid
graph TB
    SCROLL["Scroll Container<br/>NestedScrollView or RecyclerView"]
    PADDING["android:padding='12dp'<br/>Consistent spacing"]
    CLIP["android:clipToPadding='false'<br/>Smooth edge scrolling"]
    STACK["android:stackFromBottom='true'<br/>RecyclerView only"]
    
    SCROLL --> PADDING
    SCROLL --> CLIP
    SCROLL --> STACK
```

- [layout_main.xml:31-44]() uses `NestedScrollView` with `layout_weight="1"` for flexible height
- [activity_printer.xml:163-169]() uses `RecyclerView` with `clipToPadding="false"` and `padding="12dp"`
- [activity_list.xml:44-50]() uses `RecyclerView` with `stackFromBottom="true"` for bottom-up list building

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml](), [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml](), [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml]()

## Adaptive Icon Configuration

The application launcher icon uses Android's adaptive icon system, defined in [ic_launcher.xml:1-6]():

```mermaid
graph TB
    ADAPTIVE["adaptive-icon<br/>Root Element"]
    BG["background layer<br/>@drawable/ic_launcher_background"]
    FG["foreground layer<br/>@drawable/ic_launcher_foreground"]
    MONO["monochrome layer<br/>@drawable/ic_launcher_foreground"]
    
    ADAPTIVE --> BG
    ADAPTIVE --> FG
    ADAPTIVE --> MONO
```

The adaptive icon structure from [mipmap-anydpi-v26/ic_launcher.xml:1-6]():

| Layer | Drawable Resource | Purpose |
|-------|------------------|---------|
| `background` | `@drawable/ic_launcher_background` | Background layer for adaptive icon |
| `foreground` | `@drawable/ic_launcher_foreground` | Foreground layer with main icon graphic |
| `monochrome` | `@drawable/ic_launcher_foreground` | Monochrome version for themed icons (Android 13+) |

This configuration applies to API level 26 and above (indicated by the `-anydpi-v26` qualifier in the directory name). The monochrome layer enables the icon to support Android 13's themed icons feature, where the system can apply dynamic color theming to the launcher icon.

**Sources:** [Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher.xml:1-6]()

## Resource Reference Patterns

The layouts extensively reference external resources for maintainability and localization support.

### String Resources

All user-visible text uses string resource references:

| Resource ID | Used In | Purpose |
|-------------|---------|---------|
| `@string/demo` | layout_main.xml | Main activity title |
| `@string/printer` | activity_printer.xml | Printer activity title |
| `@string/list` | activity_list.xml | List activity title |
| `@string/add` | activity_list.xml | Add button text |
| `@string/start` | activity_printer.xml | Start printing button |
| `@string/stop` | activity_printer.xml | Stop printing button |
| `@string/pause` | activity_printer.xml | Pause printing button |
| `@string/resume` | activity_printer.xml | Resume printing button |
| `@string/appendText` | activity_printer.xml | Append content button |
| `@string/append` | activity_printer.xml | Append mode switch label |
| `@string/delete` | activity_printer.xml | Clear button text |
| `@string/input_markdown_text` | activity_printer.xml | Editor placeholder hint |

### Color Resources

Consistent color scheme using color resources:

| Resource ID | Hex Value (Typical) | Usage |
|-------------|---------------------|-------|
| `@color/colorPrimary` | - | Toolbar backgrounds across all activities |
| `@color/white` | - | Text color on colored backgrounds |

Hard-coded colors in layouts:
- `#F5F5F5` - Light gray background in [activity_list.xml:8]()
- `#1677FF` - Primary blue for action buttons
- `#ccc` - Toolbar divider in [layout_main.xml:28]()
- `#bbb` - Editor hint color in [activity_printer.xml:78]()
- `#0000` - Transparent editor background in [activity_printer.xml:74]()

### Drawable Resources

Referenced drawable resources for UI elements:

| Resource ID | Type | Usage |
|-------------|------|-------|
| `@drawable/baseline_arrow_back_24` | Vector/Bitmap | Back button icon in toolbars |
| `@drawable/editor_bg` | Shape/9-patch | Background for markdown input area |
| `@drawable/circle` | Shape | Circular background for clear button |
| `@drawable/ic_launcher_background` | Vector | Launcher icon background layer |
| `@drawable/ic_launcher_foreground` | Vector | Launcher icon foreground layer |

The clear button in [activity_printer.xml:44-54]() uses a circular drawable (`@drawable/circle`) with constrained dimensions of 25dp × 25dp, positioned at the bottom-right corner of the editor container using `ConstraintLayout` positioning.

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml](), [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml](), [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml]()

## ConstraintLayout Usage

The PrinterActivity layout demonstrates advanced `ConstraintLayout` usage for precise component positioning. The control buttons are arranged using constraint-based positioning rather than traditional linear layouts.

Button constraint chain from [activity_printer.xml:83-158]():

```mermaid
graph LR
    START["start<br/>TextView<br/>minWidth=70dp"]
    STOP["stop<br/>TextView<br/>minWidth=70dp"]
    APPEND["append<br/>TextView"]
    SWITCH["appendSwitch<br/>SwitchCompat"]
    PAUSE["pause<br/>TextView<br/>marginTop=12dp"]
    RESUME["resume<br/>TextView"]
    
    START -->|constraintEnd_toStartOf| STOP
    STOP -->|constraintStart_toEndOf| START
    STOP -->|constraintEnd_toStartOf| APPEND
    APPEND -->|constraintStart_toEndOf| STOP
    APPEND -->|constraintEnd_toStartOf| SWITCH
    SWITCH -->|constraintStart_toEndOf| APPEND
    
    PAUSE -.->|below| START
    RESUME -.->|below| STOP
```

Key constraint relationships:
- [activity_printer.xml:93-95]() - `start` button constrains to parent start and to `stop` button end
- [activity_printer.xml:106-108]() - `stop` button between `start` and `append`
- [activity_printer.xml:119-121]() - `append` button between `stop` and `appendSwitch`
- [activity_printer.xml:124-131]() - `appendSwitch` positioned at end, aligned with `append`
- [activity_printer.xml:144-145]() - `pause` button below `start` with 12dp top margin
- [activity_printer.xml:157-158]() - `resume` button aligned with `stop` position

The editor's clear button uses bottom-right corner positioning with [activity_printer.xml:53-54]():
```
app:layout_constraintBottom_toBottomOf="@+id/editorContainer"
app:layout_constraintEnd_toEndOf="@+id/editorContainer"
```

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:37-161]()

## Integration with Core Library Widget

All three layouts integrate the `PrinterMarkDownTextView` widget from the core `fluid-markdown` library, though with different embedding strategies:

| Activity | Container | Configuration |
|----------|-----------|---------------|
| MainActivity | Direct in `NestedScrollView` | Single instance at [layout_main.xml:38-42]() |
| PrinterActivity | Inside `RecyclerView` items | Multiple instances via adapter |
| ListActivity | Inside `RecyclerView` items | Multiple instances via adapter |

The MainActivity layout directly embeds the widget using its fully qualified class name:
```xml
<com.fluid.afm.markdown.widget.PrinterMarkDownTextView
    android:id="@+id/textView"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_margin="12dp" />
```

For RecyclerView-based layouts (PrinterActivity and ListActivity), the `PrinterMarkDownTextView` is instantiated programmatically within the adapter's ViewHolder rather than declared in the activity layout XML. This enables efficient view recycling for scrollable lists of markdown content.

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:38-42]()

## Accessibility Considerations

The layouts implement basic accessibility patterns:

- [activity_list.xml:23]() and [activity_printer.xml:23]() mark decorative back button icons with `android:importantForAccessibility="no"` to prevent redundant screen reader announcements
- All interactive buttons use `TextView` elements with text labels rather than relying on icons alone
- The `EditText` in [activity_printer.xml:76]() includes a hint text (`@string/input_markdown_text`) to guide users

The consistent use of string resources throughout enables localization, and the standard Android widget types ensure compatibility with accessibility services like TalkBack.

**Sources:** [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:23](), [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml:23]()

---

# Page: Layout Files

# Layout Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml](Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml)
- [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml](Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml)
- [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml](Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml)
- [Android/AntFluid/app-sample/src/main/res/layout/list_item.xml](Android/AntFluid/app-sample/src/main/res/layout/list_item.xml)

</details>



This document covers the XML layout files that define the user interface structure for the FluidMarkdown Android sample application. These layouts provide the visual framework for displaying markdown content through the `PrinterMarkDownTextView` widget across different demonstration scenarios.

For information about the drawable resources and visual assets used within these layouts, see [Drawable Resources](#4.2). For details about the activities that use these layouts, see [Demo Activities](#3.2).

## Overview

The FluidMarkdown sample application contains four primary layout files that define the UI structure for different demonstration scenarios. Each layout is designed to showcase specific capabilities of the AFM markdown rendering system through different interaction patterns.

### Layout File Structure

```mermaid
graph TD
    subgraph "Activity Layouts"
        MainLayout["layout_main.xml<br/>MainActivity Layout"]
        PrinterLayout["activity_printer.xml<br/>PrinterActivity Layout"]
        ListLayout["activity_list.xml<br/>ListActivity Layout"]
    end
    
    subgraph "Component Layouts"
        ItemLayout["list_item.xml<br/>RecyclerView Item Layout"]
    end
    
    subgraph "Core Widgets"
        PMTView["PrinterMarkDownTextView<br/>AFM Markdown Widget"]
        RecyclerView["RecyclerView<br/>List Container"]
        EditText["EditText<br/>Input Field"]
    end
    
    MainLayout --> PMTView
    PrinterLayout --> PMTView
    PrinterLayout --> RecyclerView
    PrinterLayout --> EditText
    ListLayout --> RecyclerView
    ItemLayout --> PMTView
    RecyclerView --> ItemLayout
```

Sources: [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:1-46](), [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:1-170](), [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml:1-52](), [Android/AntFluid/app-sample/src/main/res/layout/list_item.xml:1-14]()

## Main Activity Layout

The `layout_main.xml` file defines the primary interface for the MainActivity, providing a simple demonstration of markdown rendering capabilities.

### UI Component Hierarchy

```mermaid
graph TD
    LinearLayout["LinearLayout<br/>Root Container<br/>android:orientation='vertical'"]
    Header["LinearLayout<br/>Header Section<br/>android:height='50dp'"]
    Title["TextView<br/>Demo Title<br/>@string/demo"]
    Divider["View<br/>Bottom Border<br/>android:background='#ccc'"]
    ScrollView["NestedScrollView<br/>Content Container<br/>android:id='@+id/scrollView'"]
    MarkdownView["PrinterMarkDownTextView<br/>Markdown Renderer<br/>android:id='@+id/textView'"]
    
    LinearLayout --> Header
    LinearLayout --> ScrollView
    Header --> Title
    Header --> Divider
    ScrollView --> MarkdownView
```

The layout uses a vertical `LinearLayout` as the root container with `android:fitsSystemWindows="true"` to handle system UI insets [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:5-6](). The header section maintains a fixed height of 50dp with the primary color background [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:8-12]().

The core content area uses `androidx.core.widget.NestedScrollView` to provide scrollable markdown content display [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:31-36](). The `PrinterMarkDownTextView` widget is positioned with 12dp margins for consistent spacing [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:38-42]().

Sources: [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:1-46]()

## Printer Activity Layout

The `activity_printer.xml` file implements a comprehensive interface for the typewriter-style markdown demonstration, featuring input controls and real-time rendering capabilities.

### Control Interface Structure

| Component | ID | Purpose | Layout Constraints |
|-----------|----|---------| ------------------|
| EditText | `@+id/editor` | Markdown input field | Within ScrollView container |
| Button | `@+id/clear` | Clear input content | Positioned at editor bottom-right |
| TextView | `@+id/start` | Start printing animation | Left-aligned control row |
| TextView | `@+id/stop` | Stop printing animation | Center control row |
| TextView | `@+id/append` | Append text action | Right control row |
| SwitchCompat | `@+id/appendSwitch` | Toggle append mode | Far-right control row |
| TextView | `@+id/pause` | Pause animation | Second row left |
| TextView | `@+id/resume` | Resume animation | Second row center |

The editor section uses a `ScrollView` container with rounded background styling [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:56-68](). The `EditText` field provides transparent background with hint text for user guidance [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:70-79]().

### Control Button Layout

```mermaid
graph TD
    ConstraintLayout["ConstraintLayout<br/>Control Container"]
    EditorContainer["ScrollView<br/>Editor Container<br/>android:id='@+id/editorContainer'"]
    
    subgraph "First Control Row"
        StartBtn["TextView<br/>Start Button<br/>android:id='@+id/start'"]
        StopBtn["TextView<br/>Stop Button<br/>android:id='@+id/stop'"]
        AppendBtn["TextView<br/>Append Button<br/>android:id='@+id/append'"]
        AppendSwitch["SwitchCompat<br/>Append Toggle<br/>android:id='@+id/appendSwitch'"]
    end
    
    subgraph "Second Control Row"
        PauseBtn["TextView<br/>Pause Button<br/>android:id='@+id/pause'"]
        ResumeBtn["TextView<br/>Resume Button<br/>android:id='@+id/resume'"]
    end
    
    RecyclerView["RecyclerView<br/>Output Display<br/>android:id='@+id/recyclerView'"]
    
    ConstraintLayout --> EditorContainer
    ConstraintLayout --> StartBtn
    ConstraintLayout --> StopBtn
    ConstraintLayout --> AppendBtn
    ConstraintLayout --> AppendSwitch
    ConstraintLayout --> PauseBtn
    ConstraintLayout --> ResumeBtn
    ConstraintLayout --> RecyclerView
```

The control buttons use uniform styling with blue background (`#1677FF`) and white text, maintaining consistent 12dp padding [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:87-90](). ConstraintLayout positioning ensures proper alignment and spacing between interactive elements [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:93-95]().

Sources: [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:1-170]()

## List Activity Layout

The `activity_list.xml` file provides the interface for demonstrating dynamic markdown content in a list format using RecyclerView.

### List Interface Components

The layout follows a simple vertical structure with header, control, and content sections. The header maintains consistency with other activities using the same styling pattern [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml:10-14]().

The add button provides user interaction for dynamically adding new markdown content to the list [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml:36-43](). The `RecyclerView` component uses specific configurations for optimal display:

- `android:clipToPadding="false"` allows content to draw into padding area
- `android:stackFromBottom="true"` positions new items at the bottom
- 12dp padding provides consistent spacing around list items

[Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml:44-50]()

Sources: [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml:1-52]()

## List Item Layout

The `list_item.xml` file defines the structure for individual items displayed within RecyclerView containers across different activities.

### Item Container Structure

```mermaid
graph TD
    FrameLayout["FrameLayout<br/>Item Container<br/>android:background='@drawable/item_bg'"]
    MarkdownWidget["PrinterMarkDownTextView<br/>Content Renderer<br/>android:id='@+id/markdown'"]
    
    FrameLayout --> MarkdownWidget
```

The item layout uses a `FrameLayout` as the root container with rounded background styling through the `@drawable/item_bg` resource [Android/AntFluid/app-sample/src/main/res/layout/list_item.xml:2-7](). The 12dp padding provides consistent spacing within each item, while the bottom margin creates separation between list items.

The `PrinterMarkDownTextView` widget fills the available width and adjusts height based on content [Android/AntFluid/app-sample/src/main/res/layout/list_item.xml:9-12](). This layout pattern enables consistent markdown rendering across different list contexts.

Sources: [Android/AntFluid/app-sample/src/main/res/layout/list_item.xml:1-14]()

## Layout Resource Integration

All layout files integrate with the broader resource system through references to drawable resources, color values, and string resources. The layouts reference several key resource types:

### Resource Reference Patterns

| Resource Type | Example Usage | Purpose |
|---------------|---------------|---------|
| Colors | `@color/colorPrimary` | Header backgrounds |
| Drawables | `@drawable/baseline_arrow_back_24` | Navigation icons |
| Strings | `@string/demo` | Localized text content |
| Backgrounds | `@drawable/item_bg` | Component styling |

The consistent use of resource references enables theme customization and localization support across all layout files. The `PrinterMarkDownTextView` widget appears as the central component across multiple layouts, demonstrating its role as the primary markdown rendering interface.

Sources: [Android/AntFluid/app-sample/src/main/res/layout/layout_main.xml:11](), [Android/AntFluid/app-sample/src/main/res/layout/activity_printer.xml:22](), [Android/AntFluid/app-sample/src/main/res/layout/activity_list.xml:22](), [Android/AntFluid/app-sample/src/main/res/layout/list_item.xml:5]()

---

# Page: Drawable Resources

# Drawable Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/res/drawable/baseline_arrow_back_24.xml](Android/AntFluid/app-sample/src/main/res/drawable/baseline_arrow_back_24.xml)
- [Android/AntFluid/app-sample/src/main/res/drawable/circle.xml](Android/AntFluid/app-sample/src/main/res/drawable/circle.xml)
- [Android/AntFluid/app-sample/src/main/res/drawable/editor_bg.xml](Android/AntFluid/app-sample/src/main/res/drawable/editor_bg.xml)
- [Android/AntFluid/app-sample/src/main/res/drawable/item_bg.xml](Android/AntFluid/app-sample/src/main/res/drawable/item_bg.xml)

</details>



This page documents the drawable resources in the `app-sample` module's `res/drawable/` directory. These include vector graphics for navigation icons and XML shape drawables for UI component backgrounds.

Related pages: [Application Icons](#4.3) for launcher icon resources, [Layout Files](#4.1) for how layouts reference these drawables.

## Resource Inventory

The `app-sample` module contains four drawable resources organized into two categories: vector graphics and shape drawables.

### Vector Graphics

The application includes one vector drawable for navigation:

| File | Type | Dimensions | Tint | Auto-Mirror | Usage |
|------|------|------------|------|-------------|-------|
| `baseline_arrow_back_24.xml` | VectorDrawable | 24dp × 24dp | #FFFFFF | true | Back button icon |

The vector uses Material Design path data and includes RTL layout support via `android:autoMirrored="true"`.

Sources: [Android/AntFluid/app-sample/src/main/res/drawable/baseline_arrow_back_24.xml:1-5]()

### Shape Drawables

Three XML shape drawables define backgrounds for UI components:

| File | Shape | Fill Color | Stroke Width | Stroke Color | Corner Radius | Component Type |
|------|-------|------------|--------------|--------------|---------------|----------------|
| `circle.xml` | oval | #1677FF | - | - | N/A | Status indicators |
| `editor_bg.xml` | rectangle | Transparent | 1dp | #CCC | 18dp | Input field borders |
| `item_bg.xml` | rectangle | #FFFFFF | 2dp | #E0E0E0 | 10dp | List item cards |

Sources: [Android/AntFluid/app-sample/src/main/res/drawable/circle.xml:1-5](), [Android/AntFluid/app-sample/src/main/res/drawable/editor_bg.xml:1-8](), [Android/AntFluid/app-sample/src/main/res/drawable/item_bg.xml:1-9]()

## Drawable Organization

**Diagram: Drawable Resource Structure**

```mermaid
graph TB
    subgraph res_drawable["res/drawable/"]
        baseline_arrow_back_24["baseline_arrow_back_24.xml<br/>VectorDrawable"]
        circle_xml["circle.xml<br/>Shape: oval"]
        editor_bg_xml["editor_bg.xml<br/>Shape: rectangle"]
        item_bg_xml["item_bg.xml<br/>Shape: rectangle"]
    end
    
    subgraph UI_Components["UI Components"]
        Toolbar["Toolbar<br/>Back Button"]
        InputFields["EditText<br/>Input Fields"]
        ListItems["RecyclerView Items"]
        Indicators["Status/Loading<br/>Indicators"]
    end
    
    baseline_arrow_back_24 --> Toolbar
    editor_bg_xml --> InputFields
    item_bg_xml --> ListItems
    circle_xml --> Indicators
```

Sources: [Android/AntFluid/app-sample/src/main/res/drawable/baseline_arrow_back_24.xml:1-5](), [Android/AntFluid/app-sample/src/main/res/drawable/circle.xml:1-5](), [Android/AntFluid/app-sample/src/main/res/drawable/editor_bg.xml:1-8](), [Android/AntFluid/app-sample/src/main/res/drawable/item_bg.xml:1-9]()

## Resource Specifications

### baseline_arrow_back_24.xml

Vector drawable implementing Material Design back navigation icon:

- **Attributes**: `android:autoMirrored="true"` for RTL support, `android:tint="#FFFFFF"`, dimensions 24dp × 24dp
- **Viewport**: 24 × 24 coordinate system
- **Path**: Single `<path>` element with `android:fillColor="@android:color/white"` and Material Design arrow path data

Sources: [Android/AntFluid/app-sample/src/main/res/drawable/baseline_arrow_back_24.xml:1-4]()

### circle.xml

Oval shape drawable for circular UI indicators:

- **Shape type**: `android:shape="oval"`
- **Fill**: `<solid android:color="#1677FF"/>`
- **Dimensions**: Adapts to container size

Sources: [Android/AntFluid/app-sample/src/main/res/drawable/circle.xml:2-3]()

### editor_bg.xml

Rectangle shape with stroke for input field borders:

- **Shape type**: `android:shape="rectangle"` (implicit default)
- **Stroke**: 1dp width, color `#CCC`
- **Corners**: `android:radius="18dp"`
- **Fill**: Transparent (no `<solid>` element)

Sources: [Android/AntFluid/app-sample/src/main/res/drawable/editor_bg.xml:2-6]()

### item_bg.xml

Rectangle shape for list item containers:

- **Shape type**: `android:shape="rectangle"` (implicit default)
- **Fill**: `<solid android:color="#FFFFFF"/>`
- **Stroke**: 2dp width, color `#E0E0E0`
- **Corners**: `android:radius="10dp"`

Sources: [Android/AntFluid/app-sample/src/main/res/drawable/item_bg.xml:2-8]()

## Resource Usage Integration

```mermaid
graph LR
    subgraph "layout_files" ["Layout Files"]
        activity_main["activity_main.xml"]
        activity_printer["activity_printer.xml"]  
        list_item["list_item.xml"]
    end
    
    subgraph "drawable_resources" ["Drawable Resources"]
        baseline_arrow["baseline_arrow_back_24"]
        circle_shape["circle"]
        editor_background["editor_bg"]
        item_background["item_bg"]
    end
    
    subgraph "ui_elements" ["Rendered UI Elements"]
        toolbar_back["Toolbar Back Button"]
        input_editor["Markdown Input Editor"]
        list_container["List Item Container"]
        status_indicator["Status Indicator"]
    end
    
    activity_main --> baseline_arrow
    activity_printer --> editor_background
    list_item --> item_background
    
    baseline_arrow --> toolbar_back
    editor_background --> input_editor
    item_background --> list_container
    circle_shape --> status_indicator
```

Sources: [Android/AntFluid/app-sample/src/main/res/drawable/baseline_arrow_back_24.xml:1-5](), [Android/AntFluid/app-sample/src/main/res/drawable/circle.xml:1-5](), [Android/AntFluid/app-sample/src/main/res/drawable/editor_bg.xml:1-8](), [Android/AntFluid/app-sample/src/main/res/drawable/item_bg.xml:1-9]()

---

# Page: Application Icons

# Application Icons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/res/drawable-v24/ic_launcher_foreground.xml](Android/AntFluid/app-sample/src/main/res/drawable-v24/ic_launcher_foreground.xml)
- [Android/AntFluid/app-sample/src/main/res/drawable/ic_launcher_background.xml](Android/AntFluid/app-sample/src/main/res/drawable/ic_launcher_background.xml)
- [Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher.xml](Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher.xml)
- [Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml](Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml)

</details>



This document covers the application launcher icons implementation in the FluidMarkdown Android sample application. It details the adaptive icon system, icon layers, and resource file organization used to provide appropriate icons across different Android versions and device configurations.

For information about other drawable resources used throughout the UI, see [Drawable Resources](#4.2).

## Adaptive Icon System

The application implements Android's adaptive icon system introduced in API level 26 (Android 8.0). This system provides flexible icon rendering that adapts to different device themes and icon shapes while maintaining visual consistency across the platform.

The adaptive icon architecture consists of three primary components:

```mermaid
graph TB
    subgraph "Adaptive Icon Structure"
        AI["adaptive-icon"]
        BG["background layer"]
        FG["foreground layer"] 
        MC["monochrome layer"]
    end
    
    subgraph "Resource Files"
        ICBG["ic_launcher_background.xml"]
        ICFG["ic_launcher_foreground.xml"]
        ICL["ic_launcher.xml"]
        ICLR["ic_launcher_round.xml"]
    end
    
    AI --> BG
    AI --> FG
    AI --> MC
    
    BG --> ICBG
    FG --> ICFG
    FG --> MC
    
    ICL --> AI
    ICLR --> AI
```

**Adaptive Icon Component Structure**

Sources: [Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher.xml:1-6](), [Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml:1-6]()

## Icon Layers Configuration

### Background Layer

The `ic_launcher_background` drawable defines a green background with a grid pattern overlay. The background uses Android's standard green color `#3DDC84` and includes a geometric grid pattern created with multiple path elements.

| Property | Value |
|----------|-------|
| Base Color | `#3DDC84` |
| Dimensions | 108dp × 108dp |
| Viewport | 108 × 108 |
| Pattern | Grid overlay with semi-transparent white lines |

The grid pattern consists of vertical and horizontal lines at 10dp intervals with `#33FFFFFF` stroke color and 0.8dp stroke width.

Sources: [Android/AntFluid/app-sample/src/main/res/drawable/ic_launcher_background.xml:1-171]()

### Foreground Layer

The `ic_launcher_foreground` contains the Android robot mascot as the primary icon element. The design includes:

```mermaid
graph LR
    subgraph "Foreground Elements"
        Shadow["Gradient Shadow"]
        Robot["Android Robot"]
        Eyes["Robot Eyes"]
    end
    
    subgraph "Visual Properties"
        Grad["Linear Gradient<br/>#44000000 to #00000000"]
        Fill["White Fill<br/>#FFFFFF"]
        Stroke["Transparent Stroke"]
    end
    
    Shadow --> Grad
    Robot --> Fill
    Robot --> Stroke
    Eyes --> Fill
```

**Foreground Layer Components**

The robot design includes two circular eyes and the characteristic Android robot silhouette rendered in white against the background.

Sources: [Android/AntFluid/app-sample/src/main/res/drawable-v24/ic_launcher_foreground.xml:1-30]()

## Adaptive Icon Configuration Files

### Standard and Round Icon Definitions

Both `ic_launcher.xml` and `ic_launcher_round.xml` files contain identical adaptive icon configurations:

```xml
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
    <monochrome android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
```

The configuration references:
- **Background**: `@drawable/ic_launcher_background` for the base layer
- **Foreground**: `@drawable/ic_launcher_foreground` for the primary visual element  
- **Monochrome**: `@drawable/ic_launcher_foreground` reused for themed icon support

### Resource Directory Structure

```mermaid
graph TD
    subgraph "Icon Resource Organization"
        ResDir["res/"]
        DrawableV24["drawable-v24/"]
        Drawable["drawable/"] 
        MipmapV26["mipmap-anydpi-v26/"]
    end
    
    subgraph "Icon Files"
        ICFG["ic_launcher_foreground.xml"]
        ICBG["ic_launcher_background.xml"]
        ICL["ic_launcher.xml"]
        ICLR["ic_launcher_round.xml"]
    end
    
    ResDir --> DrawableV24
    ResDir --> Drawable
    ResDir --> MipmapV26
    
    DrawableV24 --> ICFG
    Drawable --> ICBG
    MipmapV26 --> ICL
    MipmapV26 --> ICLR
```

**Icon Resource File Organization**

The organization follows Android resource directory conventions:
- `drawable-v24/` contains API 24+ specific resources (foreground with gradient support)
- `drawable/` contains general drawable resources (background)
- `mipmap-anydpi-v26/` contains adaptive icon configurations for API 26+

Sources: [Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher.xml:1-6](), [Android/AntFluid/app-sample/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml:1-6]()

## Icon Rendering Behavior

The adaptive icon system enables the Android system to:

1. **Shape Adaptation**: Automatically crop icons to device-specific shapes (circle, square, rounded rectangle)
2. **Theme Integration**: Apply system-wide theming using the monochrome layer
3. **Animation Support**: Provide parallax and reveal effects during transitions
4. **Accessibility**: Ensure consistent icon sizing across different launcher implementations

The 108dp canvas provides a safe zone where the central 72dp area remains visible regardless of system-applied masking, ensuring the Android robot remains recognizable across all supported icon shapes.

Sources: [Android/AntFluid/app-sample/src/main/res/drawable-v24/ic_launcher_foreground.xml:1-30](), [Android/AntFluid/app-sample/src/main/res/drawable/ic_launcher_background.xml:1-171]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/build.gradle](Android/AntFluid/app-sample/build.gradle)
- [Android/AntFluid/app-sample/proguard-rules.pro](Android/AntFluid/app-sample/proguard-rules.pro)
- [Android/AntFluid/app-sample/src/main/AndroidManifest.xml](Android/AntFluid/app-sample/src/main/AndroidManifest.xml)

</details>



## Purpose and Scope

This document describes the build system configuration for the FluidMarkdown Android application. It covers the Gradle build setup, SDK targeting, dependency management, and Android application manifest configuration for the `app-sample` module. This page provides an overview of how the Android application is compiled, packaged, and configured for deployment.

For detailed information about specific configuration aspects, see:
- Gradle build scripts and dependencies: [5.1](#5.1)
- Android Manifest configuration: [5.2](#5.2)
- ProGuard optimization rules: [5.3](#5.3)

---

## Build System Overview

The FluidMarkdown Android application uses the **Gradle build system** with Kotlin DSL for build configuration. The build system is based on the Android Gradle Plugin and supports Kotlin and Jetpack Compose through version catalog-based plugin management.

### Build Configuration Architecture

```mermaid
graph TB
    subgraph "Build System Entry Points"
        BUILDGRADLE["build.gradle<br/>(app-sample module)"]
        MANIFEST["AndroidManifest.xml"]
        PROGUARD["proguard-rules.pro"]
    end
    
    subgraph "Plugin Configuration"
        ANDROIDPLUGIN["android.application plugin"]
        KOTLINPLUGIN["kotlin.android plugin"]
        COMPOSEPLUGIN["kotlin.compose plugin"]
    end
    
    subgraph "Build Outputs"
        DEBUG["Debug APK<br/>(minifyEnabled: false)"]
        RELEASE["Release APK<br/>(minifyEnabled: false)"]
    end
    
    subgraph "External Dependencies"
        ANDROIDX["AndroidX Libraries"]
        COMPOSE["Compose BOM"]
        GLIDE["Glide 5.0.4"]
        FLUIDMD["fluid-markdown module"]
    end
    
    BUILDGRADLE -->|"applies"| ANDROIDPLUGIN
    BUILDGRADLE -->|"applies"| KOTLINPLUGIN
    BUILDGRADLE -->|"applies"| COMPOSEPLUGIN
    BUILDGRADLE -->|"references"| PROGUARD
    BUILDGRADLE -->|"declares"| ANDROIDX
    BUILDGRADLE -->|"declares"| COMPOSE
    BUILDGRADLE -->|"declares"| GLIDE
    BUILDGRADLE -->|"api dependency"| FLUIDMD
    
    MANIFEST -->|"configures"| DEBUG
    MANIFEST -->|"configures"| RELEASE
    
    ANDROIDPLUGIN -->|"produces"| DEBUG
    ANDROIDPLUGIN -->|"produces"| RELEASE
    
    PROGUARD -.->|"(not active)"| RELEASE
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:1-59](), [Android/AntFluid/app-sample/proguard-rules.pro:1-21](), [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:1-34]()

The build system uses three Gradle plugins applied via version catalog aliases:
- `libs.plugins.android.application` - Enables Android application module functionality
- `libs.plugins.kotlin.android` - Adds Kotlin language support
- `libs.plugins.kotlin.compose` - Enables Jetpack Compose compiler integration

---

## SDK Configuration and Version Targets

The application is configured to support a wide range of Android devices through appropriate SDK version targeting:

| Configuration | Value | Description |
|--------------|-------|-------------|
| **namespace** | `com.fluid.afm` | Application package namespace |
| **compileSdk** | `35` | Android 15 (API level 35) - compilation target |
| **minSdk** | `21` | Android 5.0 Lollipop (API level 21) - minimum supported |
| **targetSdk** | `35` | Android 15 (API level 35) - target platform version |
| **versionCode** | `1` | Internal version number for Play Store |
| **versionName** | `"1.0"` | User-visible version string |

**Sources:** [Android/AntFluid/app-sample/build.gradle:8-16]()

### Java Version Compatibility

The build system is configured to use Java 11 as the compilation and runtime target:

| Setting | Value |
|---------|-------|
| **sourceCompatibility** | `JavaVersion.VERSION_11` |
| **targetCompatibility** | `JavaVersion.VERSION_11` |
| **jvmTarget** | `'11'` (Kotlin) |

This configuration ensures compatibility with modern Java language features while maintaining support for devices running Android 5.0 and above.

**Sources:** [Android/AntFluid/app-sample/build.gradle:27-33]()

---

## Dependency Management

The application uses Gradle version catalogs (referenced through the `libs` accessor) for centralized dependency management. Dependencies are organized into functional categories:

### Dependency Graph

```mermaid
graph LR
    subgraph "app-sample Module"
        APP["app-sample"]
    end
    
    subgraph "Core Library"
        FLUIDMD["fluid-markdown<br/>(api dependency)"]
    end
    
    subgraph "AndroidX Core"
        APPCOMPAT["androidx.appcompat"]
        COREKTX["androidx.core.ktx"]
        LIFECYCLE["androidx.lifecycle.runtime.ktx"]
        ACTIVITY["androidx.activity"]
        ACTIVITYCOMPOSE["androidx.activity.compose"]
        CONSTRAINT["androidx.constraintlayout"]
    end
    
    subgraph "Jetpack Compose"
        COMPOSEBOM["androidx.compose.bom<br/>(platform)"]
        UI["androidx.ui"]
        UIGRAPHICS["androidx.ui.graphics"]
        UITOOLING["androidx.ui.tooling.preview"]
        MATERIAL3["androidx.material3"]
    end
    
    subgraph "Material Design"
        MATERIAL["material"]
    end
    
    subgraph "Image Loading"
        GLIDE["Glide 5.0.4"]
    end
    
    subgraph "Testing"
        JUNIT["junit"]
        ANDROIDXJUNIT["androidx.junit"]
        ESPRESSO["androidx.espresso.core"]
        UITEST["androidx.ui.test.junit4"]
    end
    
    APP -->|"api"| FLUIDMD
    APP -->|"implementation"| APPCOMPAT
    APP -->|"implementation"| COREKTX
    APP -->|"implementation"| LIFECYCLE
    APP -->|"implementation"| ACTIVITY
    APP -->|"implementation"| ACTIVITYCOMPOSE
    APP -->|"implementation"| CONSTRAINT
    APP -->|"implementation"| MATERIAL
    APP -->|"implementation"| GLIDE
    
    APP -->|"implementation platform"| COMPOSEBOM
    COMPOSEBOM -.->|"provides versions for"| UI
    COMPOSEBOM -.->|"provides versions for"| UIGRAPHICS
    COMPOSEBOM -.->|"provides versions for"| UITOOLING
    COMPOSEBOM -.->|"provides versions for"| MATERIAL3
    
    APP -->|"implementation"| UI
    APP -->|"implementation"| UIGRAPHICS
    APP -->|"implementation"| UITOOLING
    APP -->|"implementation"| MATERIAL3
    
    APP -->|"testImplementation"| JUNIT
    APP -->|"androidTestImplementation"| ANDROIDXJUNIT
    APP -->|"androidTestImplementation"| ESPRESSO
    APP -->|"androidTestImplementation"| UITEST
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:36-59]()

### Key Dependencies

| Dependency | Configuration | Purpose |
|-----------|---------------|---------|
| `project(':fluid-markdown')` | `api` | Core markdown rendering library (exposed to consumers) |
| `androidx.appcompat` | `implementation` | Backward-compatible Android UI components |
| `androidx.core.ktx` | `implementation` | Kotlin extensions for Android APIs |
| `androidx.lifecycle.runtime.ktx` | `implementation` | Lifecycle-aware components |
| `androidx.compose.bom` | `implementation platform` | Bill of Materials for Compose version alignment |
| `androidx.material3` | `implementation` | Material Design 3 components |
| `com.github.bumptech.glide:glide:5.0.4` | `implementation` | Image loading and caching library |
| `junit` | `testImplementation` | Unit testing framework |
| `androidx.espresso.core` | `androidTestImplementation` | UI testing framework |

**Important:** The `fluid-markdown` dependency uses the `api` configuration, which means it is exposed to any module that depends on `app-sample`. This allows activities and components in the sample app to directly use types from the core markdown library.

**Sources:** [Android/AntFluid/app-sample/build.gradle:36-59]()

---

## Build Configuration Files

### File Structure and Relationships

```mermaid
graph TB
    subgraph "Configuration Files"
        BUILDGRADLE["build.gradle<br/>Line 1-59"]
        MANIFEST["AndroidManifest.xml<br/>Line 1-34"]
        PROGUARD["proguard-rules.pro<br/>Line 1-21"]
    end
    
    subgraph "Application Components"
        MAINACTIVITY["MainActivity<br/>(launcher activity)"]
        PRINTERACTIVITY["PrinterActivity"]
        LISTACTIVITY["ListActivity"]
    end
    
    subgraph "Build Process"
        COMPILE["Compilation<br/>(compileSdk 35)"]
        PACKAGE["Packaging<br/>(namespace com.fluid.afm)"]
        SIGN["Signing<br/>(debug/release)"]
    end
    
    subgraph "Application Metadata"
        APPNAME["app_name"]
        APPICON["ic_launcher"]
        THEME["Theme.AntFluidMarkdown"]
    end
    
    BUILDGRADLE -->|"configures"| COMPILE
    BUILDGRADLE -->|"references"| PROGUARD
    BUILDGRADLE -->|"defines namespace"| PACKAGE
    
    MANIFEST -->|"declares"| MAINACTIVITY
    MANIFEST -->|"declares"| PRINTERACTIVITY
    MANIFEST -->|"declares"| LISTACTIVITY
    MANIFEST -->|"specifies"| APPNAME
    MANIFEST -->|"specifies"| APPICON
    MANIFEST -->|"specifies"| THEME
    
    COMPILE -->|"produces"| PACKAGE
    PACKAGE -->|"includes"| MAINACTIVITY
    PACKAGE -->|"includes"| PRINTERACTIVITY
    PACKAGE -->|"includes"| LISTACTIVITY
    PACKAGE -->|"proceeds to"| SIGN
    
    PROGUARD -.->|"not active<br/>(minifyEnabled: false)"| PACKAGE
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:1-59](), [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:1-34](), [Android/AntFluid/app-sample/proguard-rules.pro:1-21]()

### build.gradle

The primary build configuration file located at [Android/AntFluid/app-sample/build.gradle:1-59](). This file:
- Applies Android and Kotlin plugins via version catalog
- Configures SDK targets and version information
- Declares all project dependencies
- Defines build types (debug and release)
- Sets Java/Kotlin compilation options

### AndroidManifest.xml

The Android application manifest located at [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:1-34](). This file:
- Declares the application package and namespace
- Configures application-level settings (icon, theme, backup rules)
- Declares all activities with their properties
- Specifies the launcher activity via intent filters
- Configures activity export status for security

### proguard-rules.pro

ProGuard configuration file located at [Android/AntFluid/app-sample/proguard-rules.pro:1-21](). Contains commented-out rules for:
- WebView JavaScript interface preservation
- Line number information for debugging
- Source file name obfuscation

**Note:** ProGuard is currently not active in the build configuration (`minifyEnabled false` in [Android/AntFluid/app-sample/build.gradle:23]()).

---

## Application Manifest Configuration

The `AndroidManifest.xml` declares three activities with specific configurations:

| Activity | Package | Export Status | Special Configuration |
|----------|---------|---------------|----------------------|
| `MainActivity` | `com.fluid.markdown.MainActivity` | `exported="true"` | Launcher activity with MAIN/LAUNCHER intent filter |
| `PrinterActivity` | `com.fluid.markdown.demos.PrinterActivity` | Not specified (defaults to false) | Uses theme `Theme.AntFluidMarkdown` |
| `ListActivity` | `com.fluid.markdown.demos.ListActivity` | `exported="false"` | Internal activity only |

**Sources:** [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:15-31]()

### Application-Level Settings

The application element [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:5-14]() configures:

| Setting | Value | Purpose |
|---------|-------|---------|
| `allowBackup` | `true` | Enable automatic data backup |
| `dataExtractionRules` | `@xml/data_extraction_rules` | Android 12+ backup configuration |
| `fullBackupContent` | `@xml/backup_rules` | Legacy backup configuration |
| `icon` | `@mipmap/ic_launcher` | Application icon |
| `roundIcon` | `@mipmap/ic_launcher_round` | Round application icon for supported launchers |
| `supportsRtl` | `true` | Enable right-to-left layout support |
| `theme` | `@style/Theme.AntFluidMarkdown` | Application-wide theme |

---

## Build Types and Optimization

The build configuration defines two build types in [Android/AntFluid/app-sample/build.gradle:21-26]():

### Release Build Type

```
buildTypes {
    release {
        minifyEnabled false
        proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
    }
}
```

**Configuration:**
- **Code minification:** Disabled (`minifyEnabled false`)
- **ProGuard files:** Referenced but not applied due to disabled minification
- **Purpose:** Currently configured for development-friendly release builds without code obfuscation

### Debug Build Type

The debug build type uses default settings (not explicitly declared in the configuration), which include:
- Debug symbols enabled
- No code minification
- Debuggable flag set to true
- Debug signing configuration

**Note:** The absence of active code minification suggests the project prioritizes debuggability and development convenience over APK size optimization. ProGuard rules are prepared in [Android/AntFluid/app-sample/proguard-rules.pro:1-21]() but remain inactive until `minifyEnabled` is set to `true`.

**Sources:** [Android/AntFluid/app-sample/build.gradle:21-26](), [Android/AntFluid/app-sample/proguard-rules.pro:1-21]()

---

## Test Configuration

The build configuration includes support for both unit tests and instrumented Android tests:

### Test Infrastructure

| Test Type | Runner/Framework | Dependencies |
|-----------|-----------------|--------------|
| **Unit Tests** | JUnit | `libs.junit` (testImplementation) |
| **Instrumented Tests** | AndroidJUnitRunner | `libs.androidx.junit`, `libs.androidx.espresso.core` (androidTestImplementation) |
| **Compose UI Tests** | Compose Test Framework | `libs.androidx.ui.test.junit4` (androidTestImplementation) |

The test instrumentation runner is configured at [Android/AntFluid/app-sample/build.gradle:18]():
```
testInstrumentationRunner "androidx.test.runner.AndroidJUnitRunner"
```

This runner enables instrumented tests to execute on Android devices or emulators, with support for Espresso UI testing and Compose test assertions.

**Sources:** [Android/AntFluid/app-sample/build.gradle:18](), [Android/AntFluid/app-sample/build.gradle:50-56]()

---

## Module Relationships

The `app-sample` module depends on the `fluid-markdown` module using the `api` configuration:

```
dependencies {
    api project(':fluid-markdown')
    ...
}
```

**Dependency Type:** `api` (as opposed to `implementation`)

**Implications:**
- The `fluid-markdown` module and its transitive dependencies are exposed to any code that depends on `app-sample`
- Activities like `MainActivity`, `PrinterActivity`, and `ListActivity` can directly import and use classes from the `fluid-markdown` module
- Types from `fluid-markdown` (such as `PrinterMarkDownTextView`, `MarkdownStyles`, `MarkdownParser`) are part of the public API surface of `app-sample`

**Sources:** [Android/AntFluid/app-sample/build.gradle:46]()

---

# Page: Gradle Build Configuration

# Gradle Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/build.gradle](Android/AntFluid/app-sample/build.gradle)

</details>



## Purpose and Scope

This document covers the Gradle build configuration for the FluidMarkdown Android sample application, including plugin setup, Android SDK configuration, dependency management, and build optimization settings. The configuration defines how the sample application is compiled, packaged, and optimized for different build variants.

For information about the AndroidManifest.xml configuration, see [Android Manifest](#5.2). For details about ProGuard optimization rules, see [Code Optimization](#5.3).

## Build Configuration Overview

The FluidMarkdown sample application uses a modern Android Gradle build configuration with Kotlin support and Jetpack Compose integration. The build script leverages Gradle's version catalog feature for centralized dependency management.

### Build Configuration Structure

```mermaid
graph TD
    subgraph "Build Script Structure"
        BG["build.gradle"]
        
        subgraph "Plugin Configuration"
            AAP["android.application"]
            KAP["kotlin.android"] 
            KCP["kotlin.compose"]
        end
        
        subgraph "Android Block"
            NS["namespace: 'com.fluid.afm'"]
            CS["compileSdk: 35"]
            DC["defaultConfig"]
            BT["buildTypes"]
            CO["compileOptions"]
            KO["kotlinOptions"]
        end
        
        subgraph "Dependencies Block"
            AX["AndroidX Libraries"]
            CB["Compose BOM"]
            FM["fluid-markdown Module"]
            GL["Glide 5.0.4"]
            TL["Testing Libraries"]
        end
    end
    
    BG --> AAP
    BG --> KAP
    BG --> KCP
    BG --> NS
    BG --> CS
    BG --> DC
    BG --> BT
    BG --> CO
    BG --> KO
    BG --> AX
    BG --> CB
    BG --> FM
    BG --> GL
    BG --> TL
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:1-59]()

## Plugin Configuration

The build script applies three essential plugins using Gradle's version catalog aliases:

| Plugin | Purpose | Version Catalog Reference |
|--------|---------|---------------------------|
| `android.application` | Enables Android application build capabilities | `libs.plugins.android.application` |
| `kotlin.android` | Adds Kotlin language support for Android | `libs.plugins.kotlin.android` |
| `kotlin.compose` | Enables Jetpack Compose compiler integration | `libs.plugins.kotlin.compose` |

The plugins are configured using the modern `plugins` block with version catalog aliases, providing centralized version management and improved build performance.

**Sources:** [Android/AntFluid/app-sample/build.gradle:1-5]()

## Android Configuration Block

### Basic Application Settings

The `android` configuration block defines core application parameters:

```mermaid
graph LR
    subgraph "Android Configuration"
        subgraph "App Identity"
            NS["namespace<br/>'com.fluid.afm'"]
            AID["applicationId<br/>'com.fluid.afm'"]
        end
        
        subgraph "SDK Versions"
            CS["compileSdk: 35"]
            MS["minSdk: 21"]
            TS["targetSdk: 35"]
        end
        
        subgraph "Version Info"
            VC["versionCode: 1"]
            VN["versionName: '1.0'"]
        end
        
        subgraph "Testing"
            TIR["testInstrumentationRunner<br/>'androidx.test.runner.AndroidJUnitRunner'"]
        end
    end
    
    NS --> AID
    CS --> MS
    MS --> TS
    VC --> VN
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:7-19]()

### SDK Configuration Details

- **Compile SDK 35**: Uses the latest Android API level for compilation, enabling access to newest platform features
- **Min SDK 21**: Targets Android 5.0 (API level 21) as minimum supported version, providing broad device compatibility
- **Target SDK 35**: Optimizes for latest Android version, ensuring modern platform behavior and security features

## Build Types and Variants

The configuration defines a single `release` build type with the following characteristics:

```mermaid
graph TD
    subgraph "Build Types Configuration"
        RT["release BuildType"]
        
        subgraph "Optimization Settings"
            ME["minifyEnabled: false"]
            PF["proguardFiles"]
            PDF["proguard-android-optimize.txt"]
            PRF["proguard-rules.pro"]
        end
    end
    
    RT --> ME
    RT --> PF
    PF --> PDF
    PF --> PRF
```

The release build type is configured with:
- **Code minification disabled**: `minifyEnabled false` keeps the sample application in debug-friendly state
- **ProGuard files specified**: References both default Android optimization rules and custom project rules
- **Default ProGuard file**: Uses `proguard-android-optimize.txt` for standard Android optimizations
- **Custom ProGuard rules**: Includes `proguard-rules.pro` for project-specific optimization rules

**Sources:** [Android/AntFluid/app-sample/build.gradle:21-26]()

## Compilation Settings

### Java and Kotlin Compatibility

The build configuration specifies language compatibility settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `sourceCompatibility` | `JavaVersion.VERSION_11` | Java source code compatibility level |
| `targetCompatibility` | `JavaVersion.VERSION_11` | Java bytecode target version |
| `jvmTarget` | `'11'` | Kotlin JVM bytecode target version |

These settings ensure consistent Java 11 compatibility across both Java and Kotlin code, enabling modern language features while maintaining compatibility with Android runtime requirements.

**Sources:** [Android/AntFluid/app-sample/build.gradle:27-33]()

## Dependency Management

### Core Dependencies Structure

```mermaid
graph TD
    subgraph "Dependency Categories"
        subgraph "AndroidX Core"
            AC["androidx.core.ktx"]
            AA["androidx.appcompat"]
            ALR["androidx.lifecycle.runtime.ktx"]
            AAC["androidx.activity.compose"]
            AM["androidx.activity"]
            ACL["androidx.constraintlayout"]
        end
        
        subgraph "Compose Dependencies"
            CB["androidx.compose.bom"]
            UI["androidx.ui"]
            UIG["androidx.ui.graphics"]
            UTP["androidx.ui.tooling.preview"]
            M3["androidx.material3"]
        end
        
        subgraph "FluidMarkdown Module"
            FM["project(':fluid-markdown')"]
        end
        
        subgraph "External Libraries"
            MAT["material"]
            GL["glide:5.0.4"]
        end
        
        subgraph "Testing Framework"
            JU["junit"]
            AJU["androidx.junit"]
            AEC["androidx.espresso.core"]
            UITJ["androidx.ui.test.junit4"]
        end
        
        subgraph "Debug Tools"
            UIT["androidx.ui.tooling"]
            UITM["androidx.ui.test.manifest"]
        end
    end
    
    CB --> UI
    CB --> UIG
    CB --> UTP
    CB --> M3
    CB --> UITJ
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:36-59]()

### Key Dependencies Analysis

#### Core FluidMarkdown Integration
- **`project(':fluid-markdown')`**: The core FluidMarkdown module dependency using `api` configuration, making it transitively available to consumers

#### Jetpack Compose Stack
- **Compose BOM**: Provides version alignment for all Compose libraries using `platform(libs.androidx.compose.bom)`
- **Core Compose UI**: Essential UI components for modern Android interface development
- **Material Design 3**: Latest Material Design components for consistent UI patterns

#### Image Loading
- **Glide 5.0.4**: External image loading library for handling both local and remote images in markdown content

#### Testing Infrastructure
- **Unit Testing**: JUnit for standard unit test execution
- **Instrumented Testing**: AndroidX testing libraries for on-device testing
- **Compose Testing**: Specialized testing tools for Compose UI components
- **Debug Support**: Development-time tools for UI inspection and testing

### Dependency Configuration Types

| Configuration | Purpose | Dependencies |
|---------------|---------|--------------|
| `implementation` | Runtime dependencies | Most AndroidX and external libraries |
| `api` | Transitive dependencies | `fluid-markdown` module |
| `testImplementation` | Unit test dependencies | JUnit |
| `androidTestImplementation` | Instrumented test dependencies | Espresso, AndroidX testing |
| `debugImplementation` | Debug build dependencies | UI tooling and test manifest |

**Sources:** [Android/AntFluid/app-sample/build.gradle:36-59]()

---

# Page: Android Manifest

# Android Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/src/main/AndroidManifest.xml](Android/AntFluid/app-sample/src/main/AndroidManifest.xml)

</details>



This document covers the AndroidManifest.xml file configuration for the FluidMarkdown sample application, including application-level settings, activity declarations, and intent filter configurations that define how the app integrates with the Android system.

For information about the Gradle build configuration and dependencies, see [Gradle Build Configuration](#5.1). For details about ProGuard optimization rules, see [Code Optimization](#5.3).

## Application Configuration

The AndroidManifest.xml file defines the core application metadata and system integration settings for the FluidMarkdown sample app. The application element contains essential configuration properties that control app behavior, backup policies, and visual presentation.

### Application Metadata

The application configuration specifies several key attributes that define how the Android system handles the app:

| Attribute | Value | Purpose |
|-----------|--------|---------|
| `android:allowBackup` | `true` | Enables automatic backup of app data |
| `android:dataExtractionRules` | `@xml/data_extraction_rules` | Defines data extraction policies for Android 12+ |
| `android:fullBackupContent` | `@xml/backup_rules` | Specifies backup rules for full backup |
| `android:icon` | `@mipmap/ic_launcher` | Standard app launcher icon |
| `android:roundIcon` | `@mipmap/ic_launcher_round` | Round launcher icon for supported devices |
| `android:label` | `@string/app_name` | App name displayed to users |
| `android:supportsRtl` | `true` | Enables right-to-left layout support |
| `android:theme` | `@style/Theme.AntFluidMarkdown` | Default app theme |

**Application Configuration Structure**
```mermaid
graph TD
    subgraph "ApplicationElement" ["<application> Configuration"]
        Backup["android:allowBackup=true<br/>android:dataExtractionRules<br/>android:fullBackupContent"]
        Visual["android:icon=@mipmap/ic_launcher<br/>android:roundIcon=@mipmap/ic_launcher_round<br/>android:label=@string/app_name"]
        Behavior["android:supportsRtl=true<br/>android:theme=@style/Theme.AntFluidMarkdown"]
        Target["tools:targetApi=31"]
    end
    
    subgraph "ResourceReferences" ["Referenced Resources"]
        DataRules["@xml/data_extraction_rules"]
        BackupRules["@xml/backup_rules"]
        IconLauncher["@mipmap/ic_launcher"]
        IconRound["@mipmap/ic_launcher_round"]
        AppName["@string/app_name"]
        AppTheme["@style/Theme.AntFluidMarkdown"]
    end
    
    Backup --> DataRules
    Backup --> BackupRules
    Visual --> IconLauncher
    Visual --> IconRound
    Visual --> AppName
    Behavior --> AppTheme
```

Sources: [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:5-14]()

## Activity Declarations

The manifest declares three activities that implement different demonstration capabilities for the FluidMarkdown framework. Each activity has specific configuration settings that control its behavior within the Android system.

### MainActivity - Application Entry Point

`MainActivity` serves as the primary entry point and is configured as the launcher activity:

- **Package**: `com.fluid.markdown.MainActivity`
- **Exported**: `true` (accessible to external intents)
- **Theme**: `@style/Theme.AntFluidMarkdown`
- **Intent Filter**: Responds to `MAIN` action with `LAUNCHER` category

### PrinterActivity - Typewriter Demo

`PrinterActivity` demonstrates the typewriter-style markdown rendering functionality:

- **Package**: `com.fluid.markdown.demos.PrinterActivity` 
- **Exported**: `false` (internal app navigation only)
- **Theme**: `@style/Theme.AntFluidMarkdown`

### ListActivity - Dynamic List Demo

`ListActivity` showcases markdown content in RecyclerView format:

- **Package**: `com.fluid.markdown.demos.ListActivity`
- **Exported**: `false` (internal app navigation only)
- **No explicit theme** (inherits application default)

**Activity Declaration Hierarchy**
```mermaid
graph TB
    subgraph "ActivityDeclarations" ["Activity Declarations in Manifest"]
        MA["MainActivity<br/>com.fluid.markdown.MainActivity<br/>exported=true<br/>LAUNCHER intent-filter"]
        PA["PrinterActivity<br/>com.fluid.markdown.demos.PrinterActivity<br/>exported=false<br/>explicit theme"]
        LA["ListActivity<br/>com.fluid.markdown.demos.ListActivity<br/>exported=false<br/>inherits theme"]
    end
    
    subgraph "NavigationFlow" ["App Navigation Flow"]
        Launch["Android Launcher"]
        MainScreen["Main Demo Screen"]
        PrinterDemo["Typewriter Demo"]
        ListDemo["Dynamic List Demo"]
    end
    
    Launch --> MA
    MA --> MainScreen
    MainScreen --> PA
    MainScreen --> LA
    PA --> PrinterDemo
    LA --> ListDemo
```

Sources: [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:15-31]()

## Intent Filters and System Integration

The manifest configures how the application integrates with the Android system through intent filters and activity export settings.

### Launcher Intent Filter

`MainActivity` includes the standard launcher intent filter that makes it the app's entry point:

```xml
<intent-filter>
    <action android:name="android.intent.action.MAIN" />
    <category android:name="android.intent.category.LAUNCHER" />
</intent-filter>
```

This configuration:
- Registers the activity with the `MAIN` action
- Assigns the `LAUNCHER` category for home screen visibility
- Makes the activity the primary entry point when users tap the app icon

### Activity Export Configuration

The export settings control external access to activities:

| Activity | Exported | Access Level |
|----------|----------|--------------|
| `MainActivity` | `true` | System and external apps can launch |
| `PrinterActivity` | `false` | Internal navigation only |
| `ListActivity` | `false` | Internal navigation only |

**System Integration Flow**
```mermaid
sequenceDiagram
    participant AndroidSystem as "Android System"
    participant Launcher as "Home Screen Launcher"
    participant MainActivity as "com.fluid.markdown.MainActivity"
    participant PrinterActivity as "com.fluid.markdown.demos.PrinterActivity"
    participant ListActivity as "com.fluid.markdown.demos.ListActivity"
    
    AndroidSystem->>Launcher: Register LAUNCHER activities
    Launcher->>MainActivity: Launch (MAIN/LAUNCHER intent)
    MainActivity->>MainActivity: Initialize AFM framework
    
    alt User selects printer demo
        MainActivity->>PrinterActivity: Internal navigation
        PrinterActivity->>PrinterActivity: Setup typewriter demo
    else User selects list demo  
        MainActivity->>ListActivity: Internal navigation
        ListActivity->>ListActivity: Setup RecyclerView demo
    end
```

Sources: [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:22-31]()

## Manifest Structure and Build Integration

The AndroidManifest.xml follows the standard Android manifest schema and integrates with the build system through namespace declarations and tool attributes.

### Namespace Declarations

The manifest declares two XML namespaces:
- `xmlns:android="http://schemas.android.com/apk/res/android"` - Standard Android attributes
- `xmlns:tools="http://schemas.android.com/tools"` - Build tools integration

### Build Tools Integration

The `tools:targetApi="31"` attribute indicates the manifest targets Android API level 31, enabling build-time validation and optimization for that API level.

**Complete Manifest Structure**
```mermaid
graph TD
    subgraph "ManifestFile" ["AndroidManifest.xml Structure"]
        Root["manifest root<br/>xmlns:android<br/>xmlns:tools"]
        App["application element<br/>backup rules<br/>icons & theme<br/>tools:targetApi=31"]
        Activities["activity declarations"]
    end
    
    subgraph "ActivityElements" ["Activity Elements"]
        MainActivity["MainActivity<br/>exported=true<br/>intent-filter MAIN/LAUNCHER"]
        PrinterActivity["PrinterActivity<br/>exported=false<br/>explicit theme"]  
        ListActivity["ListActivity<br/>exported=false<br/>default theme"]
    end
    
    Root --> App
    App --> Activities
    Activities --> MainActivity
    Activities --> PrinterActivity
    Activities --> ListActivity
```

Sources: [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:1-34]()

---

# Page: Code Optimization

# Code Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/build.gradle](Android/AntFluid/app-sample/build.gradle)
- [Android/AntFluid/app-sample/proguard-rules.pro](Android/AntFluid/app-sample/proguard-rules.pro)

</details>



## Purpose and Scope

This document explains the ProGuard configuration for code obfuscation and optimization in the FluidMarkdown Android application. It covers the current minification settings, available ProGuard rules, and guidelines for enabling optimization when needed.

For information about the overall build configuration and dependencies, see [Gradle Build Configuration](#5.1). For application-level settings, see [Android Manifest](#5.2).

---

## ProGuard Configuration Overview

ProGuard is a code shrinker, optimizer, and obfuscator for Android applications. The FluidMarkdown app-sample module has ProGuard configured but **currently disabled** in all build types. This configuration prioritizes debuggability and build speed during development over APK size optimization.

### Current Configuration State

The ProGuard configuration is defined in the `release` build type within the Gradle build file:

| Property | Value | Description |
|----------|-------|-------------|
| `minifyEnabled` | `false` | Code shrinking and obfuscation disabled |
| `proguardFiles` | Default + custom | References optimization rules |
| Default ProGuard File | `proguard-android-optimize.txt` | Android-provided optimization rules |
| Custom Rules File | `proguard-rules.pro` | Project-specific ProGuard rules |

**Sources:** [Android/AntFluid/app-sample/build.gradle:21-26]()

---

## Build Type and ProGuard Integration

```mermaid
graph TB
    subgraph "Build Configuration"
        GRADLE["build.gradle<br/>Build Script"]
        BUILDTYPES["buildTypes Block"]
        RELEASE["release Build Type"]
    end
    
    subgraph "ProGuard Configuration"
        MINIFY["minifyEnabled = false<br/>Optimization Disabled"]
        PROGUARDFILES["proguardFiles Configuration"]
        DEFAULT["proguard-android-optimize.txt<br/>Android Default Rules"]
        CUSTOM["proguard-rules.pro<br/>Project-Specific Rules"]
    end
    
    subgraph "Build Output"
        APK["Release APK<br/>No Optimization Applied"]
    end
    
    GRADLE -->|"contains"| BUILDTYPES
    BUILDTYPES -->|"defines"| RELEASE
    RELEASE -->|"configures"| MINIFY
    RELEASE -->|"references"| PROGUARDFILES
    
    PROGUARDFILES -->|"includes"| DEFAULT
    PROGUARDFILES -->|"includes"| CUSTOM
    
    MINIFY -.->|"disabled, rules not applied"| APK
    DEFAULT -.->|"not applied"| APK
    CUSTOM -.->|"not applied"| APK
```

**Diagram: ProGuard Configuration Flow**

The diagram shows how ProGuard is configured in the build system but not actively applied to the release build due to the `minifyEnabled = false` setting.

**Sources:** [Android/AntFluid/app-sample/build.gradle:21-26]()

---

## ProGuard Rules File Structure

The `proguard-rules.pro` file contains template rules for common optimization scenarios. All rules are currently commented out, providing a starting point for when optimization is enabled.

### File Organization

```mermaid
graph TD
    PROGUARD["proguard-rules.pro"]
    
    subgraph "Header Section"
        COMMENTS["Project-specific rules header<br/>Lines 1-6"]
    end
    
    subgraph "WebView JavaScript Interface Rules"
        WEBVIEW_COMMENT["Usage instructions<br/>Lines 8-9"]
        WEBVIEW_RULE["Keep JavaScript interface classes<br/>Lines 11-13<br/>COMMENTED OUT"]
    end
    
    subgraph "Debugging Support Rules"
        DEBUG_COMMENT["Line number preservation comment<br/>Lines 15-16"]
        DEBUG_RULE["keepattributes SourceFile,LineNumberTable<br/>Line 17<br/>COMMENTED OUT"]
    end
    
    subgraph "Source File Obfuscation"
        RENAME_COMMENT["Source file hiding comment<br/>Lines 19-20"]
        RENAME_RULE["renamesourcefileattribute SourceFile<br/>Line 21<br/>COMMENTED OUT"]
    end
    
    PROGUARD --> COMMENTS
    PROGUARD --> WEBVIEW_COMMENT
    PROGUARD --> DEBUG_COMMENT
    PROGUARD --> RENAME_COMMENT
    
    WEBVIEW_COMMENT --> WEBVIEW_RULE
    DEBUG_COMMENT --> DEBUG_RULE
    RENAME_COMMENT --> RENAME_RULE
```

**Diagram: ProGuard Rules File Structure**

**Sources:** [Android/AntFluid/app-sample/proguard-rules.pro:1-21]()

---

## Available ProGuard Rules

### WebView JavaScript Interface Preservation

The file includes commented guidance for preserving classes that interact with WebView JavaScript interfaces. When enabled, this rule prevents ProGuard from obfuscating or removing methods exposed to JavaScript:

```
#-keepclassmembers class fqcn.of.javascript.interface.for.webview {
#   public *;
#}
```

**Purpose:** Ensures JavaScript bridge methods remain accessible after obfuscation.  
**Location:** [Android/AntFluid/app-sample/proguard-rules.pro:11-13]()  
**Status:** Commented out (not applicable to current implementation)

### Debugging Information Preservation

Line number preservation rules maintain stack trace readability in production builds:

```
#-keepattributes SourceFile,LineNumberTable
```

**Purpose:** Retains source file names and line numbers in stack traces for crash analysis.  
**Location:** [Android/AntFluid/app-sample/proguard-rules.pro:17]()  
**Status:** Commented out  
**Recommendation:** Enable when `minifyEnabled = true` to facilitate production debugging

### Source File Name Obfuscation

Source file renaming obscures the original class structure:

```
#-renamesourcefileattribute SourceFile
```

**Purpose:** Replaces actual source file names with a generic "SourceFile" in stack traces.  
**Location:** [Android/AntFluid/app-sample/proguard-rules.pro:21]()  
**Status:** Commented out  
**Note:** Should only be enabled after `-keepattributes SourceFile,LineNumberTable` is configured

**Sources:** [Android/AntFluid/app-sample/proguard-rules.pro:8-21]()

---

## ProGuard Configuration Mapping

```mermaid
graph LR
    subgraph "Gradle Properties"
        MINIFY["minifyEnabled<br/>Line 23"]
        PROGUARD_METHOD["proguardFiles()<br/>Line 24"]
    end
    
    subgraph "ProGuard File References"
        DEFAULT_METHOD["getDefaultProguardFile()<br/>Line 24"]
        DEFAULT_ARG["'proguard-android-optimize.txt'<br/>Android SDK provided"]
        CUSTOM_ARG["'proguard-rules.pro'<br/>Project file"]
    end
    
    subgraph "Actual Files"
        SDK_FILE["Android SDK/.../proguard-android-optimize.txt<br/>System-wide rules"]
        PROJECT_FILE["app-sample/proguard-rules.pro<br/>Custom rules"]
    end
    
    MINIFY -->|"Controls whether rules apply"| PROGUARD_METHOD
    PROGUARD_METHOD -->|"References"| DEFAULT_METHOD
    PROGUARD_METHOD -->|"References"| CUSTOM_ARG
    
    DEFAULT_METHOD -->|"Argument"| DEFAULT_ARG
    DEFAULT_ARG -->|"Resolves to"| SDK_FILE
    CUSTOM_ARG -->|"Resolves to"| PROJECT_FILE
```

**Diagram: Build Configuration to ProGuard Files Mapping**

This diagram maps the Gradle DSL elements to their corresponding ProGuard rule files, showing how `proguardFiles` references both system-provided and project-specific rules.

**Sources:** [Android/AntFluid/app-sample/build.gradle:23-24](), [Android/AntFluid/app-sample/proguard-rules.pro:1-21]()

---

## Enabling Code Optimization

To enable ProGuard optimization for the FluidMarkdown application, modify the `release` build type configuration:

### Configuration Changes Required

| Step | File | Change | Line Reference |
|------|------|--------|----------------|
| 1 | `build.gradle` | Set `minifyEnabled true` | [Line 23]() |
| 2 | `proguard-rules.pro` | Uncomment debugging rules | [Line 17]() |
| 3 | `proguard-rules.pro` | Add library-specific rules | N/A |

### Recommended ProGuard Rules for FluidMarkdown

When enabling optimization, add the following rules to `proguard-rules.pro`:

#### Core Library Preservation

```
# Preserve fluid-markdown library classes
-keep class com.antgroup.** { *; }
```

#### Image Handler Preservation

```
# Keep Glide integration
-keep class com.fluid.afm.MyImageHandler { *; }
```

#### Element Callback Interface

```
# Keep callback interfaces
-keep interface com.antgroup.**.ElementClickEventCallback { *; }
```

### Optimization File Selection

The current configuration uses `proguard-android-optimize.txt`, which includes aggressive optimization rules. Alternative options:

| File | Optimization Level | Use Case |
|------|-------------------|----------|
| `proguard-android.txt` | Basic shrinking only | Conservative approach |
| `proguard-android-optimize.txt` | Full optimization | Production builds (current) |

**Sources:** [Android/AntFluid/app-sample/build.gradle:23-24]()

---

## Build System Integration Summary

```mermaid
graph TB
    subgraph "Build Process"
        COMPILE["Compile Kotlin/Java<br/>sourceCompatibility: VERSION_11<br/>targetCompatibility: VERSION_11"]
        RELEASE_TYPE["Release Build Type<br/>minifyEnabled = false"]
    end
    
    subgraph "ProGuard Pipeline - Currently Bypassed"
        PROGUARD["ProGuard Processing<br/>NOT EXECUTED"]
        SHRINK["Code Shrinking"]
        OPTIMIZE["Bytecode Optimization"]
        OBFUSCATE["Name Obfuscation"]
    end
    
    subgraph "Output"
        APK["Unoptimized APK<br/>Full symbols retained<br/>Larger size<br/>Easy to debug"]
    end
    
    COMPILE -->|"minifyEnabled = false"| RELEASE_TYPE
    RELEASE_TYPE -.->|"Skips ProGuard"| PROGUARD
    RELEASE_TYPE -->|"Direct output"| APK
    
    PROGUARD -.-> SHRINK
    SHRINK -.-> OPTIMIZE
    OPTIMIZE -.-> OBFUSCATE
```

**Diagram: Build Process with ProGuard Disabled**

The diagram illustrates the current build flow where ProGuard processing is bypassed due to `minifyEnabled = false`, resulting in unoptimized but debuggable APKs.

**Sources:** [Android/AntFluid/app-sample/build.gradle:21-33]()

---

## Summary

The FluidMarkdown app-sample module has ProGuard configured but intentionally disabled across all build types. This configuration choice prioritizes:

- **Development speed:** Faster build times without optimization overhead
- **Debuggability:** Full symbol information preserved in builds
- **Simplicity:** No need for library-specific keep rules during development

The `proguard-rules.pro` file provides template rules for common scenarios (WebView interfaces, debugging support, source obfuscation) that can be enabled when optimization is required. To enable ProGuard, set `minifyEnabled = true` in the release build type and uncomment appropriate rules based on application requirements.

**Sources:** [Android/AntFluid/app-sample/build.gradle:21-26](), [Android/AntFluid/app-sample/proguard-rules.pro:1-21]()

---

# Page: Development Setup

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

# Page: Project Structure and Version Control

# Project Structure and Version Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Android/AntFluid/.gitignore](Android/AntFluid/.gitignore)
- [Android/AntFluid/app-sample/.gitignore](Android/AntFluid/app-sample/.gitignore)

</details>



This document explains the directory organization and version control configuration of the FluidMarkdown repository. It covers the project's hierarchical structure, module organization, and Git ignore patterns that ensure clean version control practices.

For information about the build system configuration within the Android modules, see [Gradle Build Configuration](#5.1). For details about testing organization, see [Testing Infrastructure](#6.2).

## Project Directory Structure

The FluidMarkdown repository follows a multi-platform architecture with clearly separated Android and iOS components at the root level.

### Repository Layout

```mermaid
graph TD
    Root["FluidMarkdown Repository Root"]
    
    subgraph "Platform Directories"
        Android["Android/"]
        iOS["iOS Platform Files"]
        NodeModules["node_modules/"]
    end
    
    subgraph "Android Project Structure"
        AntFluid["Android/AntFluid/"]
        AppSample["Android/AntFluid/app-sample/"]
        FluidCore["Android/AntFluid/fluid-markdown/"]
    end
    
    subgraph "Configuration Files"
        RootGitignore[".gitignore"]
        AndroidGitignore["Android/AntFluid/.gitignore"]
        SampleGitignore["Android/AntFluid/app-sample/.gitignore"]
    end
    
    Root --> Android
    Root --> iOS
    Root --> NodeModules
    Root --> RootGitignore
    
    Android --> AntFluid
    AntFluid --> AppSample
    AntFluid --> FluidCore
    AntFluid --> AndroidGitignore
    AppSample --> SampleGitignore
```

**Project Directory Hierarchy**

The repository uses a platform-first organization approach where each major platform (Android, iOS) has its own top-level directory. The Android implementation is located within `Android/AntFluid/`, which contains the main project structure.

Sources: [.gitignore:1-14](), [Android/AntFluid/.gitignore:1-17](), [Android/AntFluid/app-sample/.gitignore:1-1]()

### Android Module Structure

```mermaid
graph TB
    AntFluid["Android/AntFluid/"]
    
    subgraph "Application Modules"
        AppSample["app-sample/"]
        AppSampleBuild["app-sample/build/"]
        AppSampleSrc["app-sample/src/"]
    end
    
    subgraph "Core Library"
        FluidMarkdown["fluid-markdown/"]
        FluidSrc["fluid-markdown/src/"]
        FluidBuild["fluid-markdown/build/"]
    end
    
    subgraph "Project Configuration"
        GradleWrapper["gradlew"]
        GradleProperties["gradle.properties"]
        SettingsGradle["settings.gradle"]
        BuildGradle["build.gradle"]
    end
    
    subgraph "IDE and Build Artifacts"
        IdeaDir[".idea/"]
        BuildDir["build/"]
        GradleDir[".gradle/"]
    end
    
    AntFluid --> AppSample
    AntFluid --> FluidMarkdown
    AntFluid --> GradleWrapper
    AntFluid --> GradleProperties
    AntFluid --> SettingsGradle
    AntFluid --> BuildGradle
    
    AppSample --> AppSampleBuild
    AppSample --> AppSampleSrc
    FluidMarkdown --> FluidSrc
    FluidMarkdown --> FluidBuild
    
    AntFluid -.-> IdeaDir
    AntFluid -.-> BuildDir
    AntFluid -.-> GradleDir
```

**Module Dependencies and Organization**

The Android project follows standard Gradle multi-module architecture where `app-sample` depends on the `fluid-markdown` core library. Build artifacts and IDE-specific files are generated at appropriate levels and excluded from version control.

Sources: [Android/AntFluid/.gitignore:10-16](), [Android/AntFluid/app-sample/.gitignore:1-1]()

## Version Control Configuration

The repository uses a hierarchical `.gitignore` strategy with platform-specific and module-specific ignore patterns to maintain clean version control.

### Git Ignore Hierarchy

| Level | File Path | Purpose | Key Patterns |
|-------|-----------|---------|--------------|
| Root | `.gitignore` | Cross-platform artifacts | `Pods/`, `node_modules`, `.DS_Store` |
| Android Project | `Android/AntFluid/.gitignore` | Android/Gradle artifacts | `*.iml`, `.gradle`, `.idea/*`, `/build` |
| Sample Module | `Android/AntFluid/app-sample/.gitignore` | Module-specific builds | `/build` |

### Root Level Ignore Patterns

```mermaid
graph LR
    RootGitignore[".gitignore"]
    
    subgraph "iOS Development Artifacts"
        Pods["Pods/"]
        DerivedData["DerivedData/"]
        Products["Products/"]
        PodfileLock["Podfile.lock"]
        XcodeFiles["xcuserdata/, xcshareddata/"]
    end
    
    subgraph "Cross-Platform Artifacts"
        DSStore[".DS_Store, .DS_S*"]
        NodeModules["node_modules/"]
        OutDir["out/"]
    end
    
    RootGitignore --> Pods
    RootGitignore --> DerivedData
    RootGitignore --> Products
    RootGitignore --> PodfileLock
    RootGitignore --> XcodeFiles
    RootGitignore --> DSStore
    RootGitignore --> NodeModules
    RootGitignore --> OutDir
```

**Root Level Exclusions**

The root `.gitignore` handles platform-agnostic development artifacts including iOS CocoaPods dependencies [`Pods/`, `Podfile.lock`], Xcode build products [`DerivedData/`, `Products/`], macOS system files [`.DS_Store`], and Node.js dependencies [`node_modules`].

Sources: [.gitignore:1-14]()

### Android Project Ignore Patterns

```mermaid
graph LR
    AndroidGitignore["Android/AntFluid/.gitignore"]
    
    subgraph "Gradle Build System"
        GradleCache[".gradle/"]
        BuildDirs["/build"]
        LocalProps["local.properties"]
        ExternalNative[".externalNativeBuild, .cxx"]
    end
    
    subgraph "Android Studio IDE"
        IdeaFolders[".idea/caches, .idea/libraries"]
        IdeaWorkspace[".idea/workspace.xml"]
        IdeaModules[".idea/modules.xml"]
        IdeaNavEditor[".idea/navEditor.xml"]
        IdeaAssetWizard[".idea/assetWizardSettings.xml"]
        IdeaWildcard[".idea/*"]
    end
    
    subgraph "Android Project Files"
        ImlFiles["*.iml"]
        CapturesDir["/captures"]
        DSStoreFiles[".DS_Store"]
    end
    
    AndroidGitignore --> GradleCache
    AndroidGitignore --> BuildDirs
    AndroidGitignore --> LocalProps
    AndroidGitignore --> ExternalNative
    AndroidGitignore --> IdeaFolders
    AndroidGitignore --> IdeaWorkspace
    AndroidGitignore --> IdeaModules
    AndroidGitignore --> IdeaNavEditor
    AndroidGitignore --> IdeaAssetWizard
    AndroidGitignore --> IdeaWildcard
    AndroidGitignore --> ImlFiles
    AndroidGitignore --> CapturesDir
    AndroidGitignore --> DSStoreFiles
```

**Android-Specific Exclusions**

The Android project `.gitignore` excludes Gradle build artifacts [`.gradle`, `/build`], Android Studio IDE configuration files [`.idea/*`], IntelliJ module files [`*.iml`], local development properties [`local.properties`], and Android-specific build outputs [`/captures`, `.externalNativeBuild`].

Sources: [Android/AntFluid/.gitignore:1-17]()

## Module-Level Version Control

Each module within the Android project maintains its own specific ignore patterns to handle module-scoped build artifacts and temporary files.

### Sample Application Module

The `app-sample` module uses a minimal `.gitignore` configuration that focuses solely on excluding the module's build directory [`/build`]. This follows the principle of minimal necessary exclusions since the parent project already handles most common artifacts.

Sources: [Android/AntFluid/app-sample/.gitignore:1-1]()

### Core Library Module

The `fluid-markdown` core library module follows the same pattern as the sample application, excluding only its build artifacts while relying on the parent project's `.gitignore` for broader exclusions.

## Development Workflow Implications

The hierarchical `.gitignore` structure supports clean development workflows by:

1. **Platform Separation**: Root-level patterns handle cross-platform artifacts without interfering with platform-specific needs
2. **Build Artifact Management**: Gradle and Android Studio generated files are consistently excluded across all modules
3. **Local Configuration Protection**: Developer-specific files like `local.properties` are excluded while preserving shared configuration
4. **Minimal Module Overhead**: Individual modules only specify their unique exclusion needs

This configuration ensures that the repository maintains a clean state regardless of the development environment, IDE choice, or build configuration while preserving all necessary source code and shared configuration files.

Sources: [.gitignore:1-14](), [Android/AntFluid/.gitignore:1-17](), [Android/AntFluid/app-sample/.gitignore:1-1]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/build.gradle](Android/AntFluid/app-sample/build.gradle)
- [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt](Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt)

</details>



## Purpose and Scope

This document describes the testing infrastructure for the FluidMarkdown Android application, including the configuration of test runners, instrumented tests, and test dependencies. The testing setup validates core application functionality through automated tests that execute on Android devices or emulators.

For build configuration details including dependency management, see [Gradle Build Configuration](#5.1). For project structure and version control setup, see [Project Structure and Version Control](#6.1).

---

## Testing Architecture Overview

The FluidMarkdown Android application uses Android's standard testing framework with instrumented tests that run on physical devices or emulators. The testing architecture is minimal but functional, focusing on application context validation as a foundation for future test expansion.

### Test Infrastructure Components

```mermaid
graph TB
    subgraph "Build Configuration"
        GRADLE["build.gradle<br/>Test Dependencies"]
        RUNNER["AndroidJUnitRunner<br/>testInstrumentationRunner"]
    end
    
    subgraph "Test Dependencies"
        JUNIT["JUnit<br/>Testing Framework"]
        ANDROIDX_JUNIT["AndroidX JUnit<br/>androidx.test.ext.junit"]
        ESPRESSO["Espresso Core<br/>androidx.test.espresso"]
        COMPOSE_TEST["Compose UI Test<br/>androidx.compose.ui.test"]
    end
    
    subgraph "Instrumented Tests"
        TEST_FILE["ExampleInstrumentedTest.kt<br/>androidTest/java/"]
        TEST_CLASS["ExampleInstrumentedTest<br/>@RunWith(AndroidJUnit4::class)"]
        TEST_METHOD["useAppContext()<br/>@Test"]
    end
    
    subgraph "Test Execution"
        INSTRUMENTATION["InstrumentationRegistry<br/>Test Environment"]
        TARGET_CONTEXT["targetContext<br/>Application Context"]
    end
    
    GRADLE -->|configures| RUNNER
    GRADLE -->|declares| JUNIT
    GRADLE -->|declares| ANDROIDX_JUNIT
    GRADLE -->|declares| ESPRESSO
    GRADLE -->|declares| COMPOSE_TEST
    
    RUNNER -->|executes| TEST_CLASS
    TEST_CLASS -->|contains| TEST_METHOD
    TEST_METHOD -->|accesses| INSTRUMENTATION
    INSTRUMENTATION -->|provides| TARGET_CONTEXT
    
    ANDROIDX_JUNIT -->|enables| TEST_CLASS
    JUNIT -->|provides annotations for| TEST_METHOD
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:18](), [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt:1-22]()

---

## Test Runner Configuration

The application uses the `AndroidJUnitRunner` as its test instrumentation runner, configured in the Gradle build file. This runner provides integration between JUnit tests and the Android testing framework, enabling tests to access Android framework APIs and application context.

### Configuration Details

| Configuration Key | Value | Location |
|------------------|-------|----------|
| Test Instrumentation Runner | `androidx.test.runner.AndroidJUnitRunner` | [build.gradle:18]() |
| Namespace | `com.fluid.afm` | [build.gradle:8]() |
| Min SDK | 21 | [build.gradle:13]() |
| Target SDK | 35 | [build.gradle:14]() |

The runner configuration is declared in the `defaultConfig` block:

[Android/AntFluid/app-sample/build.gradle:11-19]()

**Sources:** [Android/AntFluid/app-sample/build.gradle:11-19]()

---

## Test Dependencies

The project includes multiple testing libraries to support different testing scenarios, though currently only basic instrumented testing is implemented.

### Dependency Configuration

```mermaid
graph LR
    subgraph "Unit Testing"
        JUNIT_DEP["junit<br/>testImplementation"]
    end
    
    subgraph "Instrumented Testing"
        ANDROIDX_JUNIT_DEP["androidx.junit<br/>androidTestImplementation"]
        ESPRESSO_DEP["espresso.core<br/>androidTestImplementation"]
    end
    
    subgraph "Compose Testing"
        COMPOSE_BOM["compose.bom<br/>androidTestImplementation platform"]
        COMPOSE_UI_TEST["ui.test.junit4<br/>androidTestImplementation"]
    end
    
    subgraph "Debug Tools"
        UI_TOOLING["ui.tooling<br/>debugImplementation"]
        UI_TEST_MANIFEST["ui.test.manifest<br/>debugImplementation"]
    end
    
    COMPOSE_BOM -->|version alignment| COMPOSE_UI_TEST
```

### Test Dependency Table

| Dependency | Scope | Purpose | Configuration Line |
|-----------|-------|---------|-------------------|
| `junit` | `testImplementation` | Unit testing framework for local JVM tests | [build.gradle:50]() |
| `androidx.junit` | `androidTestImplementation` | AndroidX JUnit extensions for instrumented tests | [build.gradle:51]() |
| `androidx.espresso.core` | `androidTestImplementation` | UI testing framework (not currently used) | [build.gradle:52]() |
| `androidx.compose.bom` | `androidTestImplementation platform` | Version alignment for Compose testing libraries | [build.gradle:53]() |
| `androidx.ui.test.junit4` | `androidTestImplementation` | Compose UI testing support (not currently used) | [build.gradle:54]() |
| `androidx.ui.tooling` | `debugImplementation` | Compose tooling for debug builds | [build.gradle:55]() |
| `androidx.ui.test.manifest` | `debugImplementation` | Test manifest generation for debug builds | [build.gradle:56]() |

**Sources:** [Android/AntFluid/app-sample/build.gradle:50-56]()

---

## Instrumented Test Implementation

The application includes a single instrumented test class, `ExampleInstrumentedTest`, which validates the application context. This test serves as a template for future test development and ensures the testing infrastructure is properly configured.

### Test Class Structure

```mermaid
graph TB
    subgraph "ExampleInstrumentedTest.kt"
        PKG["package com.fluid.markdown"]
        
        subgraph "Imports"
            RUNNER_IMPORT["AndroidJUnit4<br/>androidx.test.ext.junit.runners"]
            INSTRUMENTATION_IMPORT["InstrumentationRegistry<br/>androidx.test.platform.app"]
            ASSERT_IMPORT["assertEquals<br/>org.junit.Assert"]
            TEST_IMPORT["Test, RunWith<br/>org.junit"]
        end
        
        subgraph "Test Class"
            CLASS["ExampleInstrumentedTest<br/>@RunWith(AndroidJUnit4::class)"]
            METHOD["useAppContext()<br/>@Test"]
            
            subgraph "Test Logic"
                GET_CONTEXT["appContext = getInstrumentation()<br/>.targetContext"]
                ASSERT["assertEquals<br/>('com.fluid.afm', packageName)"]
            end
        end
    end
    
    PKG -->|contains| CLASS
    CLASS -->|annotated with| RUNNER_IMPORT
    CLASS -->|contains| METHOD
    METHOD -->|uses| INSTRUMENTATION_IMPORT
    METHOD -->|uses| ASSERT_IMPORT
    METHOD -->|executes| GET_CONTEXT
    GET_CONTEXT -->|validates with| ASSERT
```

### Test Implementation Details

The test class is located at [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt:1-22]() and implements the following:

**Test Annotations:**
- `@RunWith(AndroidJUnit4::class)` - Specifies the test runner [line 14]()
- `@Test` - Marks the test method [line 17]()

**Test Method (`useAppContext`):**
1. Retrieves the application context using `InstrumentationRegistry.getInstrumentation().targetContext` [line 19]()
2. Validates the package name matches `"com.fluid.afm"` using JUnit's `assertEquals` [line 20]()

**Sources:** [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt:1-22]()

---

## Test Execution Flow

The following diagram illustrates the runtime execution flow when running instrumented tests:

```mermaid
sequenceDiagram
    participant Developer
    participant Gradle
    participant AndroidJUnitRunner
    participant ExampleInstrumentedTest
    participant InstrumentationRegistry
    participant AppContext
    
    Developer->>Gradle: Execute androidTest task
    Gradle->>AndroidJUnitRunner: Initialize test runner
    AndroidJUnitRunner->>ExampleInstrumentedTest: Instantiate test class
    AndroidJUnitRunner->>ExampleInstrumentedTest: Call useAppContext()
    
    ExampleInstrumentedTest->>InstrumentationRegistry: getInstrumentation()
    InstrumentationRegistry-->>ExampleInstrumentedTest: Instrumentation instance
    
    ExampleInstrumentedTest->>InstrumentationRegistry: targetContext
    InstrumentationRegistry->>AppContext: Retrieve application context
    AppContext-->>InstrumentationRegistry: Context instance
    InstrumentationRegistry-->>ExampleInstrumentedTest: appContext
    
    ExampleInstrumentedTest->>ExampleInstrumentedTest: assertEquals("com.fluid.afm", packageName)
    
    alt Package name matches
        ExampleInstrumentedTest-->>AndroidJUnitRunner: Test passed
        AndroidJUnitRunner-->>Gradle: Success
        Gradle-->>Developer: Test results: PASSED
    else Package name mismatch
        ExampleInstrumentedTest-->>AndroidJUnitRunner: Test failed (AssertionError)
        AndroidJUnitRunner-->>Gradle: Failure
        Gradle-->>Developer: Test results: FAILED
    end
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:18](), [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt:15-21]()

---

## Running Tests

### Command Line Execution

Instrumented tests can be executed using Gradle commands:

```bash
# Run all instrumented tests
./gradlew connectedAndroidTest

# Run tests for specific build variant
./gradlew connectedDebugAndroidTest
```

### IDE Execution

Tests can also be executed directly from Android Studio:
1. Open `ExampleInstrumentedTest.kt`
2. Right-click on the test class or method
3. Select "Run 'ExampleInstrumentedTest'" or "Run 'useAppContext()'"

### Requirements

- A connected Android device or running emulator
- Device/emulator must run API level 21 or higher (as specified by `minSdk`)
- USB debugging enabled for physical devices

---

## Test Coverage and Expansion Points

Currently, the testing infrastructure includes only basic context validation. The configured dependencies support expansion into several testing areas:

| Testing Area | Current Status | Required Dependencies | Potential Use Cases |
|--------------|----------------|----------------------|-------------------|
| Unit Tests | Not implemented | `junit` (configured) | MarkdownParser logic, style calculation |
| UI Instrumented Tests | Basic context only | `espresso.core` (configured) | PrinterMarkDownTextView interactions |
| Compose UI Tests | Not implemented | `ui.test.junit4` (configured) | Compose-based UI components if added |
| List Testing | Not implemented | `espresso.core` + RecyclerView | MarkwonListAdapter, MarkdownHolder recycling |
| Image Loading | Not implemented | `espresso.idling` | Glide async loading validation |

**Sources:** [Android/AntFluid/app-sample/build.gradle:50-56]()

---

## Summary

The FluidMarkdown testing infrastructure provides a foundation for automated testing with:
- **AndroidJUnitRunner** configured as the test instrumentation runner
- **Comprehensive test dependencies** including JUnit, AndroidX testing libraries, Espresso, and Compose testing support
- **Basic instrumented test** validating application context
- **Support for future expansion** into UI testing, Compose testing, and unit testing

The current implementation validates the core application setup through context verification. The configured dependencies enable expansion into comprehensive testing of markdown rendering, list adapters, image loading, and user interactions as the application evolves.

**Sources:** [Android/AntFluid/app-sample/build.gradle:1-59](), [Android/AntFluid/app-sample/src/androidTest/java/com/fluid/markdown/ExampleInstrumentedTest.kt:1-22]()