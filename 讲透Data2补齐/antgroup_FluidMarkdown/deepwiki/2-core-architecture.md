<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/FluidMarkdown · page 2 Core Architecture · fetched 2026-11-22 -->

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

