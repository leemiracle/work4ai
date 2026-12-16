<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/FluidMarkdown · extra page PrinterActivity · fetched 2026-11-22 -->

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

