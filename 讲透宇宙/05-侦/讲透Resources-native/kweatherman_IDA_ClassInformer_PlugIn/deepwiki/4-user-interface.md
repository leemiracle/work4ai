<!-- source: DeepWiki mcp.deepwiki.com · repo kweatherman/IDA_ClassInformer_PlugIn · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MainDialog.cpp](MainDialog.cpp)
- [dialog.ui](dialog.ui)
- [res/dialog.png](res/dialog.png)
- [res/view.png](res/view.png)

</details>



This document covers the Qt-based user interface components of the IDA ClassInformer Plugin, including the main configuration dialog, results display windows, styling system, and user interaction patterns. For information about the underlying RTTI analysis logic, see [Core Architecture](#3). For build configuration and Qt dependencies, see [Build System and Dependencies](#5.1).

## Overview

The ClassInformer plugin uses Qt 5.15.2 to provide a modern, styled user interface within the IDA Pro environment. The UI system consists of two main components: a configuration dialog for setting analysis options, and a results chooser window for displaying and navigating discovered RTTI structures.

```mermaid
graph TD
    IDA[IDA Pro Environment] --> PLUGIN[Plugin Entry Point]
    PLUGIN --> MAINDIALOG[MainDialog]
    MAINDIALOG --> UI[dialog.ui]
    MAINDIALOG --> STYLE[style.qss]
    MAINDIALOG --> SEGSELECT[SegSelect::select]
    
    PLUGIN --> RESULTSUI[Results Chooser Window]
    RESULTSUI --> NAVIGATION[IDA Navigation]
    
    STYLE --> MATERIAL[Material Design Elements]
    
    subgraph "Special Edition"
        MAINDIALOG --> ANIMBANNER[AnimBannerWidget]
        ANIMBANNER --> MUSIC[XMP Music Player]
    end
    
    subgraph "Configuration Options"
        UI --> CB1[checkBox1 - Place Structures]
        UI --> CB2[checkBox2 - Process Static]
        UI --> CB3[checkBox3 - Audio on Done]
        UI --> SEGBTN[pushButton1 - Select Segments]
    end
```

Sources: [MainDialog.cpp:1-86](), [dialog.ui:1-263]()

## Main Configuration Dialog Architecture

The `MainDialog` class serves as the primary user interface entry point, built using Qt's Designer framework with the UI definition stored in `dialog.ui`.

```mermaid
graph LR
    subgraph "MainDialog Implementation"
        MAINDIALOG[MainDialog] --> SETUPUI[setupUi]
        SETUPUI --> CHECKBOXES["checkBox1, checkBox2, checkBox3"]
        SETUPUI --> BUTTONBOX[buttonBox]
        SETUPUI --> SEGBUTTON[pushButton1]
        
        MAINDIALOG --> BANNER[Banner Widget Area]
        BANNER --> STATICBANNER[QLabel with banner.png]
        BANNER --> ANIMBANNER[AnimBannerWidget]
        
        MAINDIALOG --> STYLESHEET[Style Sheet Loading]
        STYLESHEET --> STYLEQSS[style.qss]
    end
    
    subgraph "User Actions"
        CHECKBOXES --> OPTIONS[Configuration Options]
        SEGBUTTON --> SEGSELECT[SegSelect::select]
        BUTTONBOX --> CONTINUE[Continue Processing]
        BUTTONBOX --> CANCEL[Cancel Dialog]
    end
```

The dialog has a fixed size of 292×311 pixels and includes:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `checkBox1` | Enable/disable structure placement | [dialog.ui:63-84]() |
| `checkBox2` | Process static initializers and terminators | [dialog.ui:85-106]() |
| `checkBox3` | Enable audio notification on completion | [dialog.ui:107-128]() |
| `pushButton1` | Open segment selection dialog | [dialog.ui:179-203]() |
| `buttonBox` | Continue/Cancel actions | [dialog.ui:44-62]() |

Sources: [MainDialog.cpp:12-62](), [dialog.ui:4-43]()

## Dialog Configuration and State Management

The `MainDialog` constructor takes configuration parameters by reference and initializes the UI state accordingly:

```mermaid
flowchart TD
    CONSTRUCTOR[MainDialog Constructor] --> SETUPUI[setupUi this]
    SETUPUI --> WINDOWFLAGS[Remove Help Button]
    WINDOWFLAGS --> BUTTONS[Add CONTINUE/CANCEL buttons]
    BUTTONS --> INITSTATE[Initialize checkbox states]
    
    INITSTATE --> CB1STATE[checkBox1 from optionPlaceStructs]
    INITSTATE --> CB2STATE[checkBox2 from optionProcessStatic] 
    INITSTATE --> CB3STATE[checkBox3 from optionAudioOnDone]
    
    INITSTATE --> LOADSTYLE[Load style.qss]
    LOADSTYLE --> SETTITLE[Set window title with version]
    SETTITLE --> CREATEBANNER[Create banner widget]
    
    CREATEBANNER --> SPECIALCHECK{SPECIAL_EDITION?}
    SPECIALCHECK -->|Yes| ANIMCHECK{animSwitch != 2?}
    SPECIALCHECK -->|No| STATICBANNER[Create QLabel with banner.png]
    ANIMCHECK -->|Yes| ANIMBANNER[Create AnimBannerWidget]
    ANIMCHECK -->|No| STATICBANNER
```

The `INITSTATE` macro efficiently maps boolean configuration values to Qt checkbox states:

```cpp
#define INITSTATE(obj,state) obj->setCheckState((state == TRUE) ? Qt::Checked : Qt::Unchecked);
```

Sources: [MainDialog.cpp:12-62]()

## Segment Selection Integration

The dialog integrates with the `SegSelect` system to allow users to choose which binary segments to analyze:

The `segmentSelect()` method is connected to `pushButton1` and opens a segment selection dialog with data and read-only data segments pre-selected as hints.

Sources: [MainDialog.cpp:65-68](), [dialog.ui:242-257]()

## Results Display System

While the main results display implementation is handled by IDA's chooser system (documented in [Results Display and Navigation](#4.2)), the UI infrastructure provides the foundation for user interaction with analysis results.

## Visual Design and Styling

The dialog applies a custom Qt stylesheet loaded from `style.qss` to achieve a consistent visual design:

```mermaid
graph TD
    STYLELOAD[QFile style.qss] --> FILEOPEN[Open ReadOnly | Text]
    FILEOPEN --> READALL[QTextStream readAll]
    READALL --> APPLYSTYLE[setStyleSheet]
    
    APPLYSTYLE --> MATERIAL[Material Design Elements]
    MATERIAL --> COLORS[Custom Color Scheme]
    MATERIAL --> FONTS[Noto Sans Font Family]
    MATERIAL --> ANIMATIONS[Transition Effects]
```

The UI uses the Noto Sans font family at 10pt size for consistency across all text elements.

Sources: [MainDialog.cpp:25-28](), [dialog.ui:72-76]()

## Special Edition Features

The `SPECIAL_EDITION` build configuration enables enhanced UI features including animated banner widgets and integrated music playback:

```mermaid
graph LR
    SPECIALBUILD[SPECIAL_EDITION Build] --> ANIMSWITCH{animSwitch Value}
    ANIMSWITCH -->|0| ANIMBANNEROFF[AnimBannerWidget no music]
    ANIMSWITCH -->|1| ANIMBANNERON[AnimBannerWidget with music] 
    ANIMSWITCH -->|2| STATICBANNER[Static QLabel banner]
    
    ANIMBANNERON --> XMPPLAYER[XMP Music Player Integration]
    ANIMBANNEROFF --> VISUALANIM[Visual Animation Only]
```

When special edition features are disabled, the system falls back to a static banner image loaded from the Qt resource system.

Sources: [MainDialog.cpp:40-61]()

## Dialog Lifecycle and Return Values

The `doMainDialog` function manages the complete dialog lifecycle and returns configuration state:

```mermaid
flowchart TD
    DOMAINSTART[doMainDialog] --> CREATEDLG[new MainDialog]
    CREATEDLG --> EXECRESULT{dlg->exec}
    EXECRESULT -->|Accepted| SAVEOPTIONS[Save checkbox states]
    EXECRESULT -->|Rejected| CLEANUP[delete dlg]
    
    SAVEOPTIONS --> CHECKSTATE1[optionPlaceStructs = checkBox1]
    SAVEOPTIONS --> CHECKSTATE2[optionProcessStatic = checkBox2] 
    SAVEOPTIONS --> CHECKSTATE3[optionAudioOnDone = checkBox3]
    CHECKSTATE3 --> RETURNFALSE[return FALSE - continue]
    
    CLEANUP --> RETURNTRUE[return TRUE - canceled]
```

The function returns `TRUE` if the user canceled the dialog, `FALSE` if they chose to continue with analysis.

Sources: [MainDialog.cpp:71-86]()

---

