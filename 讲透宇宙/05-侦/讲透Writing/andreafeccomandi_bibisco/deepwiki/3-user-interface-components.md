<!-- source: DeepWiki mcp.deepwiki.com · repo andreafeccomandi/bibisco · page 3 User Interface Components · fetched 2026-11-12 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/common/uielements/detail-content/detail-content.html
- bibisco/app/components/common/uielements/detail-content/detail-content.js
- bibisco/app/components/common/uielements/detail-header/detail-header.html
- bibisco/app/components/common/uielements/detail-header/detail-header.js
- bibisco/app/components/common/uielements/page-header/page-header.html
- bibisco/app/components/common/uielements/page-header/page-header.js
- bibisco/app/components/common/uielements/task-status/task-status-selector.html
- bibisco/app/components/common/uielements/task-status/task-status-selector.js

</details>



## Purpose and Scope

This document describes the key user interface components used in bibisco, their architecture, interaction patterns, and implementation details. These components form the foundation of the application's user interface and are reused throughout the codebase. For information about specific novel management features built using these components, see [Novel Management Features](#4). For details on the application's core architecture, see [Core Architecture](#2).

## UI Component Architecture

The bibisco application follows a component-based architecture using AngularJS. UI components are organized hierarchically, with higher-level components composing and configuring lower-level ones.

### UI Component Hierarchy

```mermaid
graph TD
    A["Application Pages"] --> B["detailheader"]
    A --> C["detailcontent"]
    B --> D["pageheader"]
    B --> E["breadcrumb"]
    D --> F["taskstatusselector"]
    D --> G["wordscharacterscounter"]
    D --> H["wordsgoalcounter"]
    D --> I["groupfilter"]
    C --> J["richtextviewer"]
    C --> K["richtexteditor"]
    C --> L["jumbotronbutton"]
    C --> M["projectexplorer"]

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.html:1-22]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-48]()
- [bibisco/app/components/common/uielements/page-header/page-header.html:1-54]()

### Component Communication Pattern

```mermaid
graph LR
    A["Parent Component"] -->|"Property Binding"| B["Child Component"]
    B -->|"Function Binding"| A
    A -->|"& function()"| B
    B -->|"< input property"| A

    style A stroke-width:2px
    style B stroke-width:2px
```

Sources:
- [bibisco/app/components/common/uielements/detail-content/detail-content.js:16-39]()
- [bibisco/app/components/common/uielements/page-header/page-header.js:15-42]()

## Core UI Components

The application's UI is built from several key components that are used throughout the various pages.

### Detail Header Component

The `detailheader` component serves as a container for page headers, combining breadcrumb navigation and page title information. It provides a consistent header structure across different pages of the application.

```mermaid
classDiagram
    class detailheader {
        +breadcrumbitems: array
        +headertitle: string
        +headersubtitle: string
        +image: string
        +imageenabled: boolean
        +tags: array
        +taskstatus: string
        +words: number
        +characters: number
        +dblclickfunction(): void
        +groupseditfunction(): void
        +imageaddfunction(): void
        +imageseditfunction(): void
        +taskstatuschangefunction(): void
    }
```

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.js:15-50]()
- [bibisco/app/components/common/uielements/detail-header/detail-header.html:1-22]()

### Page Header Component

The `pageheader` component implements the actual header presentation, displaying the title, subtitle, task status, word counts, and other metadata.

```mermaid
classDiagram
    class pageheader {
        +headertitle: string
        +headersubtitle: string
        +image: string
        +imageenabled: boolean
        +imageaddenabled: boolean
        +noimageicon: string
        +tags: array
        +taskstatus: string
        +taskstatusreadonly: boolean
        +words: number
        +characters: number
        +showgroupfilter: boolean
        +showwordsgoalcounter: boolean
        +dblclickfunction(): void
        +groupseditfunction(): void
        +imageaddfunction(): void
        +imageseditfunction(): void
        +taskstatuschangefunction(): void
        +changegroupfilterfunction(): void
        -calculateStatusAndButtonsSpace(): number
        -calculateTagsCluster(): string
        -executeimageaddfunction(): void
        -executeimageseditfunction(): void
    }
```

The `pageheader` component provides a flexible layout that adapts based on the content it needs to display:

1. It can show a profile image or a placeholder with an icon
2. It displays tags associated with the content using color coding
3. It provides task status indicators and selectors
4. It shows word and character counts when relevant

Sources:
- [bibisco/app/components/common/uielements/page-header/page-header.js:15-123]()
- [bibisco/app/components/common/uielements/page-header/page-header.html:1-54]()

### Detail Content Component

The `detailcontent` component is responsible for displaying the main content area on detail pages. It supports both viewing and editing modes through integration with rich text viewer and editor components.

```mermaid
classDiagram
    class detailcontent {
        +content: string
        +autosaveenabled: boolean
        +characters: number
        +disableemptymessage: boolean
        +editfunction(): void
        +editmode: boolean
        +headersubtitle: string
        +nextelementlabel: string
        +nextelementlink: object
        +nextelementtooltip: string
        +previouselementlabel: string
        +previouselementlink: object
        +previouselementtooltip: string
        +showprojectexplorer: boolean
        +todaywords: number
        +totalwords: number
        +words: number
        -emptyContent: boolean
        +dblclickontext(event): void
    }
```

Key features of the `detailcontent` component:

1. Toggles between viewing and editing modes
2. Provides keyboard shortcuts for scrolling when in viewing mode
3. Shows a project explorer sidebar when enabled
4. Displays a jumbotron message when content is empty
5. Handles navigation between elements through previous/next links

Sources:
- [bibisco/app/components/common/uielements/detail-content/detail-content.js:15-77]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-48]()

### Task Status Selector Component

The `taskstatusselector` provides a UI for setting and displaying task status, with three possible states: "done", "tocomplete", and "todo".

```mermaid
classDiagram
    class taskstatusselector {
        +status: string
        +readonly: boolean
        +changefunction(): void
        -disableselection: boolean
    }
```

The component displays task status in two modes:
1. **Interactive Mode**: A button group allowing status selection
2. **Read-Only Mode**: A colored label displaying the current status

Sources:
- [bibisco/app/components/common/uielements/task-status/task-status-selector.js:15-38]()
- [bibisco/app/components/common/uielements/task-status/task-status-selector.html:1-54]()

## Component Composition Patterns

The UI components in bibisco follow consistent composition patterns to create complete UI experiences.

### Page Layout Pattern

```mermaid
graph TD
    A["Application Page"] --> B["detailheader"]
    A --> C["detailcontent"]
    A --> D["Footer Controls"]

    B --> B1["breadcrumb"]
    B --> B2["pageheader"]
    
    C --> C1["richtextviewer/richtexteditor"]
    C --> C2["projectexplorer (conditional)"]
    C --> C3["jumbotronbutton (if empty)"]

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.html:1-22]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-48]()

### Component Data Flow

```mermaid
sequenceDiagram
    participant P as "Parent Component"
    participant DH as "detailheader"
    participant PH as "pageheader"
    participant DC as "detailcontent"
    participant RT as "richtextviewer/richtexteditor"
    participant TS as "taskstatusselector"
    
    P->>DH: Configure with properties
    P->>DC: Configure with properties
    
    DH->>PH: Forward properties
    PH->>TS: Configure task status
    
    DC->>RT: Provide content and editing mode
    
    RT-->>DC: Update content/word counts
    TS-->>PH: Status change event
    PH-->>DH: Event propagation
    DH-->>P: Event handling
    
    DC-->>P: Content updates
```

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.js:15-50]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.js:15-77]()
- [bibisco/app/components/common/uielements/page-header/page-header.js:15-123]()

## Common UI Elements and Properties

The components share many common properties and patterns that provide consistency throughout the application.

### Shared Component Properties

| Property Category | Common Properties | Used By Components |
|-------------------|-------------------|-------------------|
| Navigation | `nextelementlink`, `nextelementlabel`, `previouselementlink`, `previouselementlabel` | `detailcontent`, `richtextviewer`, `richtexteditor` |
| Content | `content`, `words`, `characters`, `headertitle`, `headersubtitle` | `detailcontent`, `pageheader`, `detailheader` |
| Images | `image`, `imageenabled`, `imageaddfunction`, `imageseditfunction` | `pageheader`, `detailheader` |
| Task Status | `taskstatus`, `taskstatusreadonly`, `taskstatuschangefunction` | `pageheader`, `detailheader`, `taskstatusselector` |
| User Interaction | `dblclickfunction`, `editfunction`, `editmode` | `detailcontent`, `pageheader`, `detailheader` |

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.js:20-46]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.js:20-38]()
- [bibisco/app/components/common/uielements/page-header/page-header.js:20-41]()

### Layout Patterns

The components use several common layout patterns:

1. **Scrollable Box Pattern** - Used in detail content to provide scrollable content areas with fixed headers and footers
   ```
   'scrollable-box-full-height-page-with-breadcrumb-header-subtitle-footer'
   'scrollable-box-full-height-page-with-breadcrumb-header-footer'
   ```

2. **Full Height Pattern** - Used to ensure components fill available vertical space
   ```
   'full-height'
   'detail-content full-height'
   ```

3. **Offset Pattern** - Used to adjust layout when the project explorer is shown
   ```
   'detail-content-offset'
   'jumbotron-offset'
   ```

Sources:
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-10]()

## Responsive Design Considerations

The UI components adapt to different screen sizes and content through several techniques:

1. **Dynamic Space Calculation** - The `pageheader` component calculates the space needed for status and buttons
   ```javascript
   calculateStatusAndButtonsSpace()
   ```

2. **Tag Clustering** - Tags are grouped into clusters based on quantity to optimize display
   ```javascript
   calculateTagsCluster()
   ```

3. **Conditional Display** - Components like `projectexplorer` and empty content messages are conditionally shown based on state

Sources:
- [bibisco/app/components/common/uielements/page-header/page-header.js:75-102]()
- [bibisco/app/components/common/uielements/page-header/page-header.js:65-74]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:4-47]()

## UI Component Internationalization

The UI components support internationalization through Angular's translate service. Text elements use the `translate` filter to display localized content:

```html
<span>{{$ctrl.headertitle | translate}}</span>
<jumbotronbutton text="{{'common_empty_section' | translate}}"></jumbotronbutton>
```

Sources:
- [bibisco/app/components/common/uielements/page-header/page-header.html:28]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:38]()

---

