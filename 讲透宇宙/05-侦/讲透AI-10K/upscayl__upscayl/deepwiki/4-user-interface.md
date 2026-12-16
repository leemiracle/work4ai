<!-- source: DeepWiki mcp.deepwiki.com · repo upscayl/upscayl · page 4 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/index.ts](electron/index.ts)
- [renderer/components/main-content/index.tsx](renderer/components/main-content/index.tsx)
- [renderer/components/main-content/instructions-card.tsx](renderer/components/main-content/instructions-card.tsx)
- [renderer/components/main-content/lens-view.tsx](renderer/components/main-content/lens-view.tsx)
- [renderer/pages/index.tsx](renderer/pages/index.tsx)

</details>



## Purpose and Scope

This document provides a technical overview of Upscayl's user interface system. It covers the UI architecture, component structure, styling approach, and interaction patterns. For information about the underlying application architecture, see [Application Architecture](#2), and for details on image upscaling functionality, see [Core Functionality](#3).

## UI Architecture Overview

Upscayl's user interface is built using React within an Electron framework. The UI is implemented as a Next.js application running in the Electron renderer process, providing an intuitive interface for image upscaling while offering advanced configuration options.

### UI Component Hierarchy

```mermaid
graph TD
    subgraph "Main UI Components"
        Home["Home Component (index.tsx)"]
        Sidebar["Sidebar Component"]
        MainContent["MainContent Component"]
        OnboardingDialog["OnboardingDialog Component"]
    end

    subgraph "UI Supporting Systems"
        StateManagement["Jotai Atoms (user-settings-atom, models-list-atom)"]
        Styling["Tailwind + DaisyUI"]
        ToastSystem["Toast Notification System"]
        Internationalization["translationAtom"]
    end

    subgraph "Communication Layer"
        IPCBridge["Electron IPC Bridge (ELECTRON_COMMANDS)"]
    end
    
    Home --> Sidebar
    Home --> MainContent
    Home --> OnboardingDialog
    
    Sidebar <--> StateManagement
    MainContent <--> StateManagement
    OnboardingDialog <--> StateManagement
    
    Home <--> ToastSystem
    Home <--> Internationalization
    
    Home <--> IPCBridge
    
    Styling --> Home
    Styling --> Sidebar
    Styling --> MainContent
```

Sources: [renderer/pages/index.tsx:18-26](), [renderer/pages/index.tsx:327-354](), [electron/index.ts:4-7]()

## Main UI Structure

The Upscayl UI consists of a main layout with a sidebar and content area. This structure allows users to configure settings in the sidebar while viewing and comparing images in the main content area.

### Component Relationships and Props

```mermaid
classDiagram
    class "Home Component" {
        -useState() localState
        -useAtomValue() jotaiAtoms
        -useSetAtom() setters
        +selectImageHandler()
        +selectFolderHandler()
        +resetImagePaths()
        +validateImagePath()
    }
    
    class "Sidebar Component" {
        +imagePath: string
        +dimensions: {width, height}
        +batchFolderPath: string
        +setUpscaledImagePath()
        +setUpscaledBatchFolderPath()
        +selectImageHandler()
        +selectFolderHandler()
    }
    
    class "MainContent Component" {
        +imagePath: string
        +upscaledImagePath: string
        +batchFolderPath: string
        +upscaledBatchFolderPath: string
        +resetImagePaths()
        +validateImagePath()
        +setImagePath()
        +setDimensions()
        +doubleUpscaylCounter: number
    }
    
    class "OnboardingDialog" {
        +First-time tutorial dialog
    }
    
    "Home Component" --> "Sidebar Component" : renders with props
    "Home Component" --> "MainContent Component" : renders with props
    "Home Component" --> "OnboardingDialog" : renders
```

The main UI layout is defined in the `Home` component (`index.tsx`), which serves as the root component and orchestrates interactions between all UI elements. The component structure follows a parent-child relationship where the `Home` component manages state and passes it down to child components as props.

Sources: [renderer/pages/index.tsx:27-357](), [renderer/pages/index.tsx:332-354]()

## Component Breakdown

### Home Component

The `Home` component (`index.tsx`) is the main container that:
- Initializes application state using React's `useState` and Jotai atoms
- Sets up event listeners for Electron IPC commands
- Handles image/folder selection via `selectImageHandler` and `selectFolderHandler`
- Manages upscaling process state and error handling
- Renders the sidebar, main content, and onboarding dialog

The root layout structure is defined as:

```
<div className="flex h-screen w-screen flex-row overflow-hidden bg-base-300">
  <Sidebar {...sidebarProps} />
  <MainContent {...mainContentProps} />
  <OnboardingDialog />
</div>
```

Key state elements managed by the Home component include:
- `imagePath` and `upscaledImagePath` - Paths to original and processed images
- `batchFolderPath` and `upscaledBatchFolderPath` - Paths for batch processing
- `dimensions` - Image dimensions for display
- `progress` - Current processing progress (via `progressAtom`)
- `doubleUpscaylCounter` - Counter for double upscaling process

Sources: [renderer/pages/index.tsx:27-357](), [renderer/pages/index.tsx:35-50](), [renderer/pages/index.tsx:327-354]()

### Sidebar Component

The `Sidebar` component contains:
- Model selection controls
- Processing settings (scale, format options)
- Batch mode toggle
- Action buttons for starting the upscaling process
- Configuration options for output paths

The Sidebar receives props from the Home component including:
- `imagePath` - Path to the selected image
- `dimensions` - Image dimensions
- `batchFolderPath` - Path for batch processing
- Handler functions for image/folder selection

Sources: [renderer/pages/index.tsx:332-340]()

### Main Content Area

The `MainContent` component displays:
- Original image preview
- Upscaled image preview
- Comparison tools (slider or lens view)
- Drag and drop area for files
- Progress indicators during processing
- Instructions card when no image is selected

The component receives props including image paths, folder paths, and handler functions for image manipulation.

Sources: [renderer/pages/index.tsx:341-353]()

## User Interaction Flow

### Image Processing Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as "React UI (Home Component)"
    participant Electron as "Electron Main Process"
    participant Backend as "upscayl-bin Process"
    
    User->>UI: Select image or folder
    UI->>Electron: window.electron.invoke(ELECTRON_COMMANDS.SELECT_FILE/FOLDER)
    Electron-->>UI: Return selected path
    UI->>UI: setImagePath(path) or setBatchFolderPath(path)
    UI->>UI: validateImagePath(path)
    UI->>UI: Display image preview
    
    User->>UI: Configure upscaling settings
    User->>UI: Click "Upscayl" button
    
    UI->>Electron: window.electron.invoke(ELECTRON_COMMANDS.UPSCAYL)
    Electron->>Backend: Spawn upscayl-bin process
    
    Backend-->>Electron: Progress updates
    Electron-->>UI: ELECTRON_COMMANDS.UPSCAYL_PROGRESS events
    UI->>UI: setProgress(data)
    UI->>UI: Update progress display
    
    Backend-->>Electron: Processing complete
    Electron-->>UI: ELECTRON_COMMANDS.UPSCAYL_DONE event with result path
    UI->>UI: setUpscaledImagePath(data)
    UI->>UI: Display upscaled image
```

The diagram shows the complete flow from user interaction to image processing and result display. The Home component orchestrates this flow by handling user input, communicating with the Electron main process, and updating the UI based on processing events.

Sources: [renderer/pages/index.tsx:52-101](), [renderer/pages/index.tsx:172-207](), [renderer/pages/index.tsx:236-250]()

## State Management

Upscayl uses Jotai for state management. The UI components interact with various atoms to maintain and synchronize state across the application.

### State Architecture

```mermaid
graph TD
    subgraph "UI Components"
        Home["Home Component (index.tsx)"]
        Sidebar["Sidebar Component"]
        MainContent["MainContent Component"]
    end
    
    subgraph "Local Component State"
        LocalState["React useState"]
        ImagePath["imagePath"]
        UpscaledPath["upscaledImagePath"]
        BatchFolder["batchFolderPath"]
        UpscaledBatch["upscaledBatchFolderPath"]
        Dimensions["dimensions"]
        DoubleCounter["doubleUpscaylCounter"]
    end
    
    subgraph "Jotai Atoms"
        BatchMode["batchModeAtom"]
        Progress["progressAtom"]
        Models["customModelIdsAtom"]
        OutputPath["savedOutputPathAtom"]
        RememberOutput["rememberOutputFolderAtom"]
        UserStats["userStatsAtom"]
        Translation["translationAtom"]
    end
    
    Home --> LocalState
    LocalState --> ImagePath
    LocalState --> UpscaledPath
    LocalState --> BatchFolder
    LocalState --> UpscaledBatch
    LocalState --> Dimensions
    LocalState --> DoubleCounter
    
    Home --> BatchMode
    Home --> Progress
    Home --> Models
    Home --> OutputPath
    Home --> RememberOutput
    Home --> UserStats
    Home --> Translation
    
    Sidebar --> BatchMode
    Sidebar --> Models
    Sidebar --> OutputPath
    Sidebar --> Translation
    
    MainContent --> ImagePath
    MainContent --> UpscaledPath
    MainContent --> BatchFolder
    MainContent --> UpscaledBatch
    MainContent --> Progress
    MainContent --> Translation
```

The state management system combines React's local component state (using `useState`) for UI-specific state and Jotai atoms for application-wide state that needs to be shared across components.

Key Jotai atoms include:
- `batchModeAtom` - Controls whether batch processing is enabled
- `progressAtom` - Tracks current processing progress
- `customModelIdsAtom` - Stores available AI models
- `savedOutputPathAtom` - Remembers the output directory
- `rememberOutputFolderAtom` - Toggle for remembering output folder
- `translationAtom` - Handles internationalization
- `userStatsAtom` - Tracks usage statistics

Sources: [renderer/pages/index.tsx:4-17](), [renderer/pages/index.tsx:35-50](), [renderer/pages/index.tsx:236-284]()

## Error Handling and Notifications

The UI uses a toast notification system to display errors and important messages to users. Error handling is implemented through event listeners that catch errors from the backend processing and display appropriate messages.

### Error Handling Flow

```mermaid
flowchart TD
    subgraph "Error Sources"
        Backend["Backend Process Errors"]
        Validation["Image Validation Errors"]
        System["System Compatibility Errors"]
    end
    
    subgraph "Error Handlers"
        EventListeners["IPC Event Listeners"]
        ValidateFunc["validateImagePath() Function"]
        HandleErrors["handleErrors() Function"]
    end
    
    subgraph "UI Feedback"
        Toast["Toast Notification System"]
        ResetUI["resetImagePaths() Function"]
    end
    
    Backend --> EventListeners
    Validation --> ValidateFunc
    System --> EventListeners
    
    EventListeners --> HandleErrors
    HandleErrors --> Toast
    HandleErrors --> ResetUI
    ValidateFunc --> Toast
    ValidateFunc --> ResetUI
```

Error categories handled by the UI include:
- GPU compatibility errors (`Invalid GPU` messages)
- File read/write errors (permissions issues)
- Image format validation errors (unsupported formats)
- Tile size errors (image processing limitations)
- Uncaught exceptions from the processing engine

The error handling system uses the `useToast` hook from the UI component library to display user-friendly error messages with appropriate actions, such as copying error details or opening documentation.

Sources: [renderer/pages/index.tsx:86-101](), [renderer/pages/index.tsx:104-166](), [renderer/pages/index.tsx:186-192]()

## Styling System

### Tailwind CSS and DaisyUI Integration

Upscayl uses Tailwind CSS with the DaisyUI plugin for component styling. This provides a consistent design system across the application with utility-first CSS classes.

```mermaid
graph TD
    subgraph "Styling Architecture"
        TailwindConfig["tailwind.config.js"]
        GlobalsCSS["globals.css"]
        DaisyUI["DaisyUI Component Library"]
        TailwindClasses["Tailwind Utility Classes"]
    end
    
    subgraph "UI Components"
        HomeComponent["Home Component"]
        SidebarComponent["Sidebar Component"]
        MainContentComponent["MainContent Component"]
        LensView["LensViewer Component"]
        InstructionsCard["InstructionsCard Component"]
    end
    
    TailwindConfig --> TailwindClasses
    GlobalsCSS --> TailwindClasses
    DaisyUI --> TailwindClasses
    
    TailwindClasses --> HomeComponent
    TailwindClasses --> SidebarComponent
    TailwindClasses --> MainContentComponent
    TailwindClasses --> LensView
    TailwindClasses --> InstructionsCard
```

The application uses a custom theme called "upscayl" with a dark color scheme based on slate colors. The styling is applied directly in component JSX using Tailwind's utility classes.

### Component Styling Examples

The Home component uses Tailwind classes for layout:
```
<div className="flex h-screen w-screen flex-row overflow-hidden bg-base-300">
  <Sidebar {...sidebarProps} />
  <MainContent {...mainContentProps} />
  <OnboardingDialog />
</div>
```

The LensViewer component uses Tailwind for positioning and styling the comparison lens:
```
<div
  className="pointer-events-none absolute hidden cursor-cell border border-primary bg-black/10 group-hover:block"
  style={{
    left: `${hoverPosition.relativeMouseX}px`,
    top: `${hoverPosition.mouseY}px`,
    transform: "translate(-50%, -50%)",
    height: `48px`,
    width: `48px`,
  }}
/>
```

The InstructionsCard component uses DaisyUI components with Tailwind classes:
```
<div className="flex flex-col items-center gap-4 rounded-btn bg-base-200 p-4">
  <p className="text-lg font-semibold">
    {batchMode
      ? t("APP.RIGHT_PANE_INFO.SELECT_FOLDER")
      : t("APP.RIGHT_PANE_INFO.SELECT_IMAGE")}
  </p>
  {/* Additional content */}
  <p className="badge badge-primary text-sm">Upscayl v{version}</p>
</div>
```

Sources: [renderer/pages/index.tsx:327-354](), [renderer/components/main-content/lens-view.tsx:102-166](), [renderer/components/main-content/instructions-card.tsx:8-27]()

## Specialized UI Components

### Image Comparison Tools

Upscayl provides specialized UI components for comparing original and upscaled images:

#### LensViewer Component

The `LensViewer` component implements a magnifying lens that shows both the original and upscaled versions of the image side by side as the user hovers over the image. This allows for detailed comparison of the upscaling results.

```mermaid
flowchart TD
    subgraph "LensViewer Component"
        OriginalImage["Original Image Container"]
        LensElement["Lens Element"]
        ComparisonViews["Side-by-Side Comparison Views"]
        MouseTracking["Mouse Position Tracking"]
    end
    
    subgraph "State and Calculations"
        HoverPosition["hoverPosition State"]
        MouseMove["handleMouseMove() Function"]
        RelativePosition["Position Calculations"]
        ZoomLevel["zoomLevel Constant"]
    end
    
    MouseTracking --> MouseMove
    MouseMove --> RelativePosition
    RelativePosition --> HoverPosition
    
    HoverPosition --> LensElement
    HoverPosition --> ComparisonViews
    ZoomLevel --> ComparisonViews
    
    OriginalImage --> MouseTracking
```

The LensViewer component:
- Tracks mouse position over the original image
- Calculates relative positions for the lens display
- Renders a lens element that follows the cursor
- Shows magnified views of both original and upscaled images
- Applies zoom level to the comparison views

Sources: [renderer/components/main-content/lens-view.tsx:3-170]()

### Instructional UI Elements

The `InstructionsCard` component provides contextual guidance to users based on the current application state:

```
<div className="flex flex-col items-center gap-4 rounded-btn bg-base-200 p-4">
  <p className="text-lg font-semibold">
    {batchMode
      ? t("APP.RIGHT_PANE_INFO.SELECT_FOLDER")
      : t("APP.RIGHT_PANE_INFO.SELECT_IMAGE")}
  </p>
  {/* Conditional instructions based on mode */}
  <p className="badge badge-primary text-sm">Upscayl v{version}</p>
</div>
```

This component adapts its content based on whether the user is in batch mode or single image mode, providing appropriate instructions for each workflow.

Sources: [renderer/components/main-content/instructions-card.tsx:5-30]()

## UI-Electron Communication

The UI communicates with the Electron backend through an IPC (Inter-Process Communication) bridge. This allows the UI to trigger file operations, start processing, and receive updates from the main process.

### IPC Communication Architecture

```mermaid
sequenceDiagram
    participant UI as "React UI (Home Component)"
    participant IPC as "window.electron Interface"
    participant Main as "Electron Main Process"
    participant Commands as "ELECTRON_COMMANDS"
    
    Note over Commands: Shared constants between<br/>renderer and main process
    
    UI->>IPC: window.electron.invoke(ELECTRON_COMMANDS.SELECT_FILE)
    IPC->>Main: ipcMain.handle(ELECTRON_COMMANDS.SELECT_FILE, selectFile)
    Main->>Main: Execute selectFile handler
    Main-->>IPC: Return selected file path
    IPC-->>UI: Path returned to component
    UI->>UI: setImagePath(path)
    
    UI->>IPC: window.electron.invoke(ELECTRON_COMMANDS.UPSCAYL, args)
    IPC->>Main: ipcMain.on(ELECTRON_COMMANDS.UPSCAYL, imageUpscayl)
    Main->>Main: Execute imageUpscayl handler
    
    Main-->>IPC: emit(ELECTRON_COMMANDS.UPSCAYL_PROGRESS, data)
    IPC-->>UI: window.electron.on(ELECTRON_COMMANDS.UPSCAYL_PROGRESS, callback)
    UI->>UI: setProgress(data)
    
    Main-->>IPC: emit(ELECTRON_COMMANDS.UPSCAYL_DONE, resultPath)
    IPC-->>UI: window.electron.on(ELECTRON_COMMANDS.UPSCAYL_DONE, callback)
    UI->>UI: setUpscaledImagePath(resultPath)
```

### Key IPC Commands

The communication between the UI and Electron main process is structured around a set of predefined commands defined in the `ELECTRON_COMMANDS` constant:

| Command | Direction | Purpose |
|---------|-----------|---------|
| `SELECT_FILE` | UI → Main | Open file selection dialog |
| `SELECT_FOLDER` | UI → Main | Open folder selection dialog |
| `UPSCAYL` | UI → Main | Process single image |
| `FOLDER_UPSCAYL` | UI → Main | Process batch of images |
| `DOUBLE_UPSCAYL` | UI → Main | Process image twice |
| `UPSCAYL_PROGRESS` | Main → UI | Send processing progress updates |
| `UPSCAYL_DONE` | Main → UI | Notify when processing is complete |
| `UPSCAYL_ERROR` | Main → UI | Send error notifications |
| `UPSCAYL_WARNING` | Main → UI | Send warning notifications |
| `PASTE_IMAGE` | UI → Main | Handle pasted image data |
| `LOG` | Main → UI | Send log messages to UI |

The Home component sets up event listeners for these commands in a `useEffect` hook, ensuring that the UI can respond to events from the main process throughout the application lifecycle.

Sources: [renderer/pages/index.tsx:104-295](), [electron/index.ts:84-105](), [common/electron-commands.ts]()

## Conclusion

Upscayl's user interface is designed to provide an intuitive yet powerful interface for AI image upscaling. The UI is built with React and styled with Tailwind CSS, communicating with the Electron backend through IPC. This architecture allows for a responsive and native-feeling experience across different platforms while maintaining a consistent design language.

---

