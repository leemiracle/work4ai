<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/FluidMarkdown · page 3 Android Application Structure · fetched 2026-11-22 -->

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

