<!-- source: DeepWiki mcp.deepwiki.com · repo mgechev/ngrev · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/app.component.html](src/app/app.component.html)
- [src/app/app.component.ts](src/app/app.component.ts)
- [src/app/components/visualizer/visualizer.component.ts](src/app/components/visualizer/visualizer.component.ts)
- [src/app/shared/spinner/spinner.component.html](src/app/shared/spinner/spinner.component.html)
- [src/app/shared/spinner/spinner.component.scss](src/app/shared/spinner/spinner.component.scss)
- [src/app/shared/spinner/spinner.component.ts](src/app/shared/spinner/spinner.component.ts)
- [src/main.ts](src/main.ts)

</details>



The User Interface section covers the Angular-based frontend architecture of ngrev, including the main components responsible for project loading, graph visualization, navigation, and user interactions. The UI is built as an Electron renderer process that communicates with the main process via IPC messaging.

For detailed information about specific UI subsystems, see [Application Shell](#4.1), [Project Loading Interface](#4.2), [Visualization Components](#4.3), and [Navigation and Search](#4.4). For details about the underlying data structures that drive the UI, see [Core Data Structures](#3).

## Frontend Architecture Overview

The ngrev UI follows a hierarchical Angular component architecture with `AppComponent` serving as the root orchestrator. The application uses reactive patterns with RxJS observables for state management and change detection optimization with `OnPush` strategy throughout.

### Component Hierarchy

```mermaid
graph TD
    AppComponent["AppComponent<br/>Main orchestrator"] --> HomeComponent["HomeComponent<br/>Project selection"]
    AppComponent --> VisualizerComponent["VisualizerComponent<br/>Graph container"]
    AppComponent --> QuickAccessComponent["QuickAccessComponent<br/>Symbol search"]
    AppComponent --> StateNavigationComponent["StateNavigationComponent<br/>History navigation"]
    AppComponent --> SpinnerComponent["SpinnerComponent<br/>Loading indicator"]
    
    VisualizerComponent --> NetworkComponent["NetworkComponent<br/>vis.js integration"]
    VisualizerComponent --> MetadataComponent["MetadataComponent<br/>Symbol details"]
    VisualizerComponent --> ColorLegendComponent["ColorLegendComponent<br/>Type legend"]
    
    AppComponent --> StateManager["StateManager<br/>State coordination"]
    AppComponent --> ProjectProxy["ProjectProxy<br/>Data interface"]
    AppComponent --> IPCBus["IPCBus<br/>Process communication"]
    AppComponent --> Configuration["Configuration<br/>Settings management"]
```

Sources: [src/app/app.component.ts:1-179](), [src/app/app.component.html:1-36](), [src/app/components/visualizer/visualizer.component.ts:1-215]()

### UI State Management

The UI operates in distinct modes based on application state, with conditional rendering controlled by reactive properties:

| State | Condition | Components Rendered |
|-------|-----------|-------------------|
| Initial | `!projectSet` | `HomeComponent` |
| Loading | `projectSet && loading` | `SpinnerComponent` |
| Visualization | `initialized` | `VisualizerComponent`, `QuickAccessComponent`, `StateNavigationComponent` |
| Navigation | `manager.getHistory().length > 1` | Back button, `StateNavigationComponent` |

### Data Flow Architecture

```mermaid
graph LR
    User["User Action"] --> AppComponent["AppComponent<br/>Event coordination"]
    AppComponent --> StateManager["StateManager<br/>State transitions"]
    AppComponent --> ProjectProxy["ProjectProxy<br/>Data fetching"]
    
    ProjectProxy --> IPCBus["IPCBus<br/>IPC messaging"]
    IPCBus --> BackgroundProcess["Background Process<br/>Angular analysis"]
    
    BackgroundProcess --> VisualizationConfig["VisualizationConfig<br/>Graph data"]
    VisualizationConfig --> VisualizerComponent["VisualizerComponent<br/>Data processing"]
    VisualizerComponent --> NetworkComponent["NetworkComponent<br/>vis.js rendering"]
    
    StateManager --> Memento["Memento<br/>State snapshots"]
    StateManager --> StateNavigationComponent["StateNavigationComponent<br/>History display"]
    
    Configuration["Configuration<br/>Theme management"] --> Theme["Theme<br/>Color schemes"]
    Theme --> VisualizerComponent
    Theme --> HomeComponent["HomeComponent"]
```

Sources: [src/app/app.component.ts:56-86](), [src/app/app.component.ts:117-135](), [src/app/components/visualizer/visualizer.component.ts:53-151]()

## Theme System Integration

The UI implements a comprehensive theme system that cascades through all components. Theme management is centralized in the `Configuration` service and propagated via input properties:

```mermaid
graph TD
    Configuration["Configuration<br/>Theme management"] --> AppComponent["AppComponent<br/>theme: Theme"]
    AppComponent --> VisualizerComponent["VisualizerComponent<br/>@Input() theme"]
    AppComponent --> HomeComponent["HomeComponent<br/>@Input() theme"]
    AppComponent --> QuickAccessComponent["QuickAccessComponent<br/>@Input() theme"]
    AppComponent --> StateNavigationComponent["StateNavigationComponent<br/>@Input() theme"]
    AppComponent --> SpinnerComponent["SpinnerComponent<br/>@Input() theme"]
    
    VisualizerComponent --> ColorMapping["Color mapping<br/>SymbolTypes → BoxTheme"]
    VisualizerComponent --> ArrowStyling["Arrow styling<br/>theme.arrow"]
```

Sources: [src/app/app.component.ts:64-70](), [src/app/app.component.ts:89-94](), [src/app/components/visualizer/visualizer.component.ts:58-87]()

## Change Detection Strategy

The UI uses `OnPush` change detection strategy throughout to optimize performance. Manual change detection triggering is implemented via `ChangeDetectorRef.markForCheck()` calls in response to asynchronous operations:

- State transitions [src/app/app.component.ts:167-169]()
- Theme changes [src/app/app.component.ts:91-93]()
- Metadata loading [src/app/components/visualizer/visualizer.component.ts:166-169]()
- IPC message handling [src/app/app.component.ts:96-101]()

## Event Handling Patterns

The UI implements several event handling patterns for user interactions:

### Symbol Selection Flow
1. User selects symbol in `QuickAccessComponent`
2. `AppComponent.selectSymbol()` extracts symbol ID [src/app/app.component.ts:151-155]()
3. `AppComponent.tryChangeState()` initiates state transition [src/app/app.component.ts:137-149]()
4. `StateManager` processes the transition
5. UI updates via change detection

### Keyboard Navigation
Global keyboard event handling for navigation:
- Backspace key triggers `prevState()` when quick access is hidden [src/app/app.component.ts:77-85]()
- History navigation through `StateNavigationComponent`

### IPC Integration
The UI responds to IPC messages from the main process:
- Theme changes via `Message.ChangeTheme` [src/app/app.component.ts:89-94]()
- Menu actions for toggling libraries/modules [src/app/app.component.ts:95-110]()

Sources: [src/app/app.component.ts:77-111](), [src/app/app.component.ts:151-178]()

---

