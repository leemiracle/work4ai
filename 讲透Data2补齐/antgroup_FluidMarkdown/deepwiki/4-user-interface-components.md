<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/FluidMarkdown · page 4 User Interface Components · fetched 2026-11-22 -->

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

