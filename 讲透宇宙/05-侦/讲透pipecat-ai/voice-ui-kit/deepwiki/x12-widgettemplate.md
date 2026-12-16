<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page WidgetTemplate · fetched 2026-11-25 -->

# WidgetTemplate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/components/LiveComponent.tsx](docs/components/LiveComponent.tsx)
- [docs/content/docs/hooks/PipecatAppBase.mdx](docs/content/docs/hooks/PipecatAppBase.mdx)
- [docs/content/docs/primitives/banner.mdx](docs/content/docs/primitives/banner.mdx)
- [package/package.json](package/package.json)
- [package/src/components/ui/buttonVariants.ts](package/src/components/ui/buttonVariants.ts)
- [package/src/hooks/usePipecatConnectionState.ts](package/src/hooks/usePipecatConnectionState.ts)
- [package/src/templates/Widget/index.tsx](package/src/templates/Widget/index.tsx)

</details>



The `WidgetTemplate` component provides a compact, embeddable voice UI implementation designed for integration into existing applications. It offers a collapsible widget interface with basic conversation controls, making it suitable for scenarios where a lightweight, unobtrusive voice interface is needed.

For a full-featured UI with comprehensive panels and controls, see [ConsoleTemplate](#4.1.1).

**Sources**: [package/src/templates/Widget/index.tsx:1-170]()

---

## Purpose and Scope

The `WidgetTemplate` is a pre-configured React component that combines:

- A collapsible toggle button for showing/hiding the widget
- Text input with debounced send functionality
- User audio control for microphone management
- Automatic connection initialization on mount
- Compact card-based layout optimized for corner placement

It handles the complete lifecycle of a Pipecat client session, from initialization through connection management to cleanup, while providing a minimal footprint UI.

**Sources**: [package/src/templates/Widget/index.tsx:21-46]()

---

## Component Architecture

```mermaid
graph TB
    WT["WidgetTemplate"]
    Toggle["Toggle Button<br/>(Card + Button)"]
    PAB["PipecatAppBase<br/>(when open)"]
    WP["WidgetPanel"]
    TI["TextInput"]
    UAC["UserAudioControl"]
    
    WT --> Toggle
    WT --> PAB
    PAB --> WP
    WP --> TI
    WP --> UAC
    
    WT -->|"useState(isOpen)"| Toggle
    PAB -->|"connectOnMount=true"| Connection["Auto-connect on mount"]
    PAB -->|"noThemeProvider=true"| NoTheme["No nested theme provider"]
    PAB -->|"transportType='smallwebrtc'"| Transport["SmallWebRTC Transport"]
    
    TI -->|"debounceTime"| Debounce["Debounced message sending"]
    TI -->|"usePipecatConnectionState"| State["Connection state monitoring"]
    
    style WT fill:#e1f5ff
    style PAB fill:#ffe1e1
    style WP fill:#e1ffe1
```

**Sources**: [package/src/templates/Widget/index.tsx:1-170]()

---

## Component Structure

### File Organization

The template is defined in a single file with three main components:

| Component | Lines | Purpose |
|-----------|-------|---------|
| `TextInput` | [48-95]() | Internal text input with debounced sending |
| `WidgetPanel` | [97-116]() | Card container with input and audio controls |
| `WidgetTemplate` | [118-169]() | Main exported component with toggle logic |

**Sources**: [package/src/templates/Widget/index.tsx:1-170]()

---

## Props Interface

```mermaid
graph LR
    Props["WidgetTemplateProps"]
    
    Props --> serverUrl["serverUrl?: string<br/>Pipecat server URL"]
    Props --> debounceTime["debounceTime?: number<br/>Default: 300ms"]
    Props --> toggleButtonLabel["toggleButtonLabel?: string<br/>Default: 'Open'"]
    Props --> classNames["classNames?: object<br/>Style overrides"]
    Props --> connectParams["connectParams?: TransportConnectionParams<br/>Connection parameters"]
    
    classNames --> container["container?: string"]
    classNames --> toggleContainer["toggleContainer?: string"]
    classNames --> toggleButton["toggleButton?: string"]
    classNames --> widgetContainer["widgetContainer?: string"]
```

### Props Reference Table

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `serverUrl` | `string` | No | - | URL of the Pipecat server to connect to |
| `debounceTime` | `number` | No | `300` | Debounce delay in milliseconds for text input |
| `toggleButtonLabel` | `string` | No | `"Open"` | Label displayed on the closed toggle button |
| `connectParams` | `TransportConnectionParams` | No | `{}` | Connection parameters passed to PipecatAppBase |
| `classNames.container` | `string` | No | - | CSS classes for the outer container |
| `classNames.toggleContainer` | `string` | No | - | CSS classes for the toggle button container |
| `classNames.toggleButton` | `string` | No | - | CSS classes for the toggle button |
| `classNames.widgetContainer` | `string` | No | - | CSS classes for the widget panel |

**Sources**: [package/src/templates/Widget/index.tsx:21-46]()

---

## State Flow

```mermaid
sequenceDiagram
    participant User
    participant WT as WidgetTemplate
    participant Toggle as Toggle Button
    participant PAB as PipecatAppBase
    participant Client as PipecatClient
    participant TI as TextInput
    
    User->>Toggle: Click toggle button
    Toggle->>WT: setIsOpen(true)
    WT->>PAB: Mount with connectOnMount=true
    PAB->>Client: Create and initialize
    PAB->>Client: initDevices()
    PAB->>Client: connect()
    Client-->>PAB: Connection established
    PAB->>WT: Render children with client
    WT->>TI: Render with connection state
    
    User->>TI: Type message
    TI->>TI: Start debounce timer
    Note over TI: Wait debounceTime (300ms)
    TI->>TI: handleSend()
    
    User->>Toggle: Click toggle button
    Toggle->>WT: setIsOpen(false)
    WT->>PAB: Unmount
    PAB->>Client: disconnect() & dispose()
```

**Sources**: [package/src/templates/Widget/index.tsx:118-169](), [package/src/hooks/usePipecatConnectionState.ts:1-97]()

---

## Usage Examples

### Basic Usage

```tsx
import { WidgetTemplate } from "@pipecat-ai/voice-ui-kit";

function App() {
  return (
    <div className="fixed bottom-4 right-4">
      <WidgetTemplate
        connectParams={{
          webrtcUrl: "/api/offer"
        }}
      />
    </div>
  );
}
```

### With Custom Styling

```tsx
import { WidgetTemplate } from "@pipecat-ai/voice-ui-kit";

function App() {
  return (
    <WidgetTemplate
      toggleButtonLabel="Chat"
      debounceTime={500}
      classNames={{
        container: "fixed bottom-8 right-8",
        widgetContainer: "max-w-lg",
        toggleButton: "bg-blue-500 hover:bg-blue-600"
      }}
      connectParams={{
        webrtcUrl: "/api/offer"
      }}
    />
  );
}
```

### With Transport Options

```tsx
import { WidgetTemplate } from "@pipecat-ai/voice-ui-kit";

function App() {
  return (
    <WidgetTemplate
      connectParams={{
        webrtcUrl: process.env.NEXT_PUBLIC_PIPECAT_URL,
        headers: {
          "Authorization": `Bearer ${token}`
        }
      }}
    />
  );
}
```

**Sources**: [package/src/templates/Widget/index.tsx:118-169]()

---

## Internal Components

### TextInput Component

The internal `TextInput` component [package/src/templates/Widget/index.tsx:48-95]() provides:

- Input field with placeholder "Type message..."
- Send button with loading state
- Debounced message handling
- Connection state awareness (disabled when not connected)
- Auto-clear after sending

**Key Implementation Details:**

| Feature | Implementation |
|---------|---------------|
| Debouncing | `useEffect` with `setTimeout` clearing on message changes |
| State Management | `useState` for `message` and `isSending` |
| Connection State | `usePipecatConnectionState` hook for enabled/disabled logic |
| Send Handler | `useCallback` to prevent re-renders |

```mermaid
graph LR
    TI["TextInput"]
    Input["Input field"]
    Button["Send Button"]
    
    TI --> Input
    TI --> Button
    
    Input -->|onChange| SetMessage["setMessage(value)"]
    SetMessage -->|triggers| Debounce["useEffect debounce"]
    Debounce -->|after debounceTime| HandleSend["handleSend()"]
    Button -->|onClick| HandleSend
    
    HandleSend -->|"setIsSending(true)"| Send["Send message"]
    Send -->|"setMessage('')"| Clear["Clear input"]
    Send -->|"setIsSending(false)"| Done["Complete"]
    
    State["usePipecatConnectionState()"]
    State -->|state !== 'connected'| Disabled["Disable input & button"]
```

**Sources**: [package/src/templates/Widget/index.tsx:48-95](), [package/src/hooks/usePipecatConnectionState.ts:76-96]()

---

### WidgetPanel Component

The `WidgetPanel` component [package/src/templates/Widget/index.tsx:97-116]() renders:

- A `Card` with gradient border and shadow
- `CardContent` containing:
  - `TextInput` with configurable debounce
  - `Divider` separator
  - `UserAudioControl` for microphone management

**Styling Features:**

| Property | Value | Purpose |
|----------|-------|---------|
| `withGradientBorder` | `true` | Adds visual emphasis |
| `shadow` | `"xlong"` | Creates depth separation |
| `size` | `"lg"` | Larger padding for comfort |
| `rounded` | `"xl"` | Rounded corners for modern look |
| Animation | `animate-in fade-in-0 slide-in-from-bottom-2` | Smooth entrance |

**Sources**: [package/src/templates/Widget/index.tsx:97-116]()

---

## PipecatAppBase Integration

The template uses `PipecatAppBase` with specific configuration:

```mermaid
graph TB
    WT["WidgetTemplate"]
    PAB["PipecatAppBase"]
    
    PAB -->|connectParams| CP["connectParams || {}"]
    PAB -->|transportType| TT["'smallwebrtc'"]
    PAB -->|noThemeProvider| NTP["true"]
    PAB -->|connectOnMount| COM["true"]
    
    PAB -->|render prop| Children["({ client, error }) => JSX"]
    
    Children -->|!client| Loader["SpinLoader"]
    Children -->|error| ErrorCard["ErrorCard"]
    Children -->|success| WP["WidgetPanel"]
    
    style WT fill:#e1f5ff
    style PAB fill:#ffe1e1
```

**Configuration Rationale:**

| Setting | Value | Reason |
|---------|-------|--------|
| `noThemeProvider` | `true` | Assumes parent app manages theming |
| `connectOnMount` | `true` | Automatically connects when widget opens |
| `transportType` | `"smallwebrtc"` | Lightweight WebRTC transport |
| Render Pattern | Function children | Provides loading/error state handling |

**Sources**: [package/src/templates/Widget/index.tsx:123-139](), [docs/content/docs/hooks/PipecatAppBase.mdx:1-315]()

---

## Toggle Mechanism

The widget uses a controlled `isOpen` state to manage visibility:

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open: User clicks toggle
    Open --> Closed: User clicks toggle
    
    Closed: Display "Open" button<br/>Shadow: xlong<br/>No widget rendered
    Open: Display chevron icon<br/>Shadow: xshort<br/>Widget rendered with PipecatAppBase
    
    note right of Open
        Widget mounts with<br/>
        PipecatAppBase<br/>
        Auto-connects on mount
    end note
    
    note right of Closed
        Widget unmounts<br/>
        Client disconnects<br/>
        Resources cleaned up
    end note
```

**Toggle Button Styling:**

| State | Button Content | Shadow | Container |
|-------|---------------|--------|-----------|
| Closed | `toggleButtonLabel` text | `shadow-xlong` | Larger presence |
| Open | `<ChevronDownIcon />` | `shadow-xshort` | Subtle presence |

The toggle button is wrapped in a `Card` component that transitions smoothly between states using `transition-all duration-300`.

**Sources**: [package/src/templates/Widget/index.tsx:141-167]()

---

## Styling and Layout

### Default Layout Classes

The widget container uses:
- `relative flex flex-col gap-4` - Vertical stacking with spacing
- Widget panel: `w-full self-end justify-self-end max-w-md z-20` - Right-aligned, max width
- Toggle: `justify-self-end self-end z-20` - Right-aligned with same z-index

### Animation Classes

| Component | Animation |
|-----------|-----------|
| Widget Panel | `animate-in fade-in-0 slide-in-from-bottom-2 duration-300` |
| Toggle Button | `transition-discrete transition-all duration-300` |

### Customization Points

All major elements accept custom classes through the `classNames` prop:

```tsx
<WidgetTemplate
  classNames={{
    container: "custom-container-styles",
    toggleContainer: "custom-toggle-wrapper",
    toggleButton: "custom-button-styles",
    widgetContainer: "custom-widget-styles"
  }}
/>
```

**Sources**: [package/src/templates/Widget/index.tsx:97-169]()

---

## Comparison with ConsoleTemplate

| Feature | WidgetTemplate | ConsoleTemplate |
|---------|----------------|-----------------|
| **Layout** | Compact, single card | Multi-panel with resizable sections |
| **Visibility** | Collapsible with toggle | Always visible |
| **Components** | Text input + audio control | Full conversation history, media panels, info panel |
| **Use Case** | Embedded in existing UI | Standalone application |
| **Theme Provider** | Disabled (`noThemeProvider=true`) | Enabled by default |
| **Screen Space** | Minimal (bottom corner) | Full viewport |
| **Auto-connect** | Yes (`connectOnMount=true`) | Optional |
| **Conversation Display** | Not included | Full conversation component |
| **Visualizers** | Not included | Voice and plasma visualizers |

**Sources**: [package/src/templates/Widget/index.tsx:1-170](), CHANGELOG.md

---

## Implementation Notes

### Performance Optimizations

- Component is wrapped in `React.memo` [package/src/templates/Widget/index.tsx:118]()
- `handleSend` uses `useCallback` to prevent re-renders [package/src/templates/Widget/index.tsx:53]()
- Widget only mounts `PipecatAppBase` when `isOpen` is true [package/src/templates/Widget/index.tsx:145]()

### Lifecycle Management

1. **Mount**: Toggle button rendered
2. **Open**: `PipecatAppBase` mounts, auto-connects, initializes devices
3. **Active**: Widget panel displays with live connection
4. **Close**: `PipecatAppBase` unmounts, disconnects, cleans up resources

### Error Handling

The template uses the render prop pattern to handle error states:
- Shows `SpinLoader` while client initializes
- Shows `ErrorCard` if connection fails
- Delegates error management to `PipecatAppBase`

**Sources**: [package/src/templates/Widget/index.tsx:129-137]()

---

## Related Components

- [ConsoleTemplate](#4.1.1) - Full-featured template alternative
- [PipecatAppBase](#4.2) - Underlying client lifecycle manager
- [UserAudioControl](#4.3.1) - Audio device management component used in the widget
- [TextInput](#4.4.2) - Standalone text input component (different from internal implementation)

**Sources**: [package/src/templates/Widget/index.tsx:1-19]()

---

