<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page UserVideoControl · fetched 2026-11-25 -->

# UserVideoControl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/DeviceDropDown.mdx](docs/content/docs/components/DeviceDropDown.mdx)
- [docs/content/docs/components/DeviceSelect.mdx](docs/content/docs/components/DeviceSelect.mdx)
- [docs/content/docs/components/UserAudioOutputControl.mdx](docs/content/docs/components/UserAudioOutputControl.mdx)
- [docs/content/docs/components/UserVideoControl.mdx](docs/content/docs/components/UserVideoControl.mdx)
- [package/src/components/elements/DeviceDropDown.tsx](package/src/components/elements/DeviceDropDown.tsx)
- [package/src/components/elements/DeviceSelect.stories.tsx](package/src/components/elements/DeviceSelect.stories.tsx)
- [package/src/components/elements/DeviceSelect.tsx](package/src/components/elements/DeviceSelect.tsx)
- [package/src/components/elements/UserAudioOutputControl.tsx](package/src/components/elements/UserAudioOutputControl.tsx)
- [package/src/components/elements/UserScreenControl.tsx](package/src/components/elements/UserScreenControl.tsx)
- [package/src/components/elements/UserVideoControl.stories.tsx](package/src/components/elements/UserVideoControl.stories.tsx)
- [package/src/components/elements/UserVideoControl.tsx](package/src/components/elements/UserVideoControl.tsx)
- [package/src/components/panels/InfoPanel.tsx](package/src/components/panels/InfoPanel.tsx)
- [package/src/templates/Console/index.tsx](package/src/templates/Console/index.tsx)

</details>



The `UserVideoControl` component provides camera management functionality, including camera toggle, device selection, and optional video preview display. It exists in two forms: a connected variant that integrates with the Pipecat Client SDK, and a headless variant for framework-agnostic usage.

For audio device management, see [UserAudioControl](#4.3.1). For screen sharing functionality, see [UserScreenControl](#4.3.3). For device selection UI patterns, see [Device Selection Components](#4.3.4).

## Component Variants

The UserVideoControl system consists of two components that share the same UI structure but differ in state management:

```mermaid
graph TB
    subgraph "Connected Variant"
        UVC[UserVideoControl]
        UVC --> Hooks["usePipecatClientMediaDevices()<br/>usePipecatClientTransportState()"]
        UVC --> Toggle["PipecatClientCamToggle<br/>(Render Prop)"]
    end
    
    subgraph "Headless Variant"
        UVCC[UserVideoComponent]
        UVCC --> Props["Props:<br/>isCamEnabled<br/>availableCams<br/>selectedCam<br/>updateCam<br/>onClick"]
    end
    
    Toggle --> UVCC
    Hooks --> Toggle
    
    subgraph "Shared UI Structure"
        UVCC --> Container["Container Div"]
        Container --> Video["PipecatClientVideo<br/>(Video Preview)"]
        Container --> ButtonGroup["ButtonGroup"]
        ButtonGroup --> ToggleBtn["Toggle Button"]
        ButtonGroup --> Dropdown["DeviceDropDownComponent"]
    end
    
    subgraph "External SDK"
        SDK["@pipecat-ai/client-react"]
        SDK --> Hooks
        SDK --> Toggle
    end
    
    style UVC fill:#f9f9f9
    style UVCC fill:#f9f9f9
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:1-335]()

### UserVideoControl (Connected)

The connected variant automatically integrates with the Pipecat Client SDK and must be used within a `PipecatClientProvider` context. It retrieves camera state, available devices, and provides toggle functionality through SDK hooks.

```mermaid
graph LR
    UVC[UserVideoControl] --> UPCMD["usePipecatClientMediaDevices()"]
    UVC --> UPCST["usePipecatClientTransportState()"]
    UVC --> PCCT["PipecatClientCamToggle"]
    
    UPCMD --> DeviceData["availableCams<br/>selectedCam<br/>updateCam"]
    UPCST --> LoadingState["transportState"]
    PCCT --> CamControl["isCamEnabled<br/>onClick"]
    
    DeviceData --> UVCC[UserVideoComponent]
    LoadingState --> UVCC
    CamControl --> UVCC
    
    PCCT -.->|"wraps"| UVCC
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:303-333]()

The component determines loading state based on transport state and passes it to the button:

| Transport State | Loading | Button State |
|----------------|---------|--------------|
| `disconnected` | `true` | `default` |
| `initializing` | `true` | `default` |
| `connected` | `false` | Camera-based |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:310-323]()

### UserVideoComponent (Headless)

The headless variant accepts all device data and callbacks as props, enabling usage without the Pipecat SDK. This variant is useful for custom state management or non-React contexts.

**Required props for full functionality:**
- `isCamEnabled` - Current camera state
- `onClick` - Toggle callback
- `availableCams` - Device list for dropdown
- `selectedCam` - Currently selected device
- `updateCam` - Device selection callback

**Sources:** [package/src/components/elements/UserVideoControl.tsx:125-285]()

## UI Structure and Layout

The component renders different layouts depending on the `noVideo` prop:

```mermaid
graph TB
    Root[Container Div]
    
    Root --> WithVideo{noVideo = false?}
    Root --> WithoutVideo{noVideo = true?}
    
    WithVideo --> VideoContainer["aspect-video container<br/>bg-primary rounded-md"]
    VideoContainer --> VideoEl["PipecatClientVideo<br/>(local participant)"]
    VideoContainer --> LoadingSpinner["LoaderCircle<br/>(if isLoading)"]
    VideoContainer --> ButtonWrapper["Absolute positioned<br/>bottom-2 left-2"]
    
    WithoutVideo --> DirectButton["Full-width ButtonGroup"]
    
    ButtonWrapper --> BtnGroup[ButtonGroup]
    DirectButton --> BtnGroup
    
    BtnGroup --> ToggleButton["Button<br/>(VideoIcon/VideoOffIcon)"]
    BtnGroup --> DeviceBtn["DeviceDropDownComponent<br/>(optional)"]
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:183-284]()

The video element positioning adapts based on mode:

| Mode | Container | Button Position | Video Element |
|------|-----------|----------------|---------------|
| With Video | `relative aspect-video` | `absolute bottom-2 left-2` | Visible when enabled |
| Without Video | Default flow | Default flow | Hidden (`noVideo={true}`) |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:184-222]()

## Props Interface

### UserVideoControlBaseProps

Base props shared by both variants:

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `variant` | `ButtonVariant` | `"secondary"` | Button visual style |
| `size` | `ButtonSize` | `"md"` | Button size |
| `state` | `ButtonState` | Computed | Button state override |
| `buttonProps` | `Partial<ButtonProps>` | `{}` | Additional button props |
| `classNames` | Object | `{}` | CSS class overrides |
| `dropdownButtonProps` | `Partial<ButtonProps>` | `{}` | Dropdown button props |
| `deviceDropDownProps` | `Partial<DeviceDropDownComponentProps>` | `{}` | Dropdown config |
| `noDevicePicker` | `boolean` | `false` | Hide device dropdown |
| `noVideo` | `boolean` | `false` | Hide video element |
| `videoProps` | `Partial<PipecatClientVideoProps>` | `{}` | Video element props |
| `noVideoText` | `string \| null` | `"Video disabled"` | Disabled state text |
| `noIcon` | `boolean` | `false` | Hide button icon |
| `activeText` | `string` | `undefined` | Text when active |
| `inactiveText` | `string` | `undefined` | Text when inactive |
| `children` | `React.ReactNode` | `undefined` | Custom button content |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:33-89]()

### UserVideoComponentProps

Additional props for the headless variant:

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `onClick` | `() => void` | `undefined` | Toggle callback |
| `isCamEnabled` | `boolean` | `false` | Camera enabled state |
| `availableCams` | `MediaDeviceInfo[]` | `[]` | Available cameras |
| `selectedCam` | `OptionalMediaDeviceInfo` | `undefined` | Selected camera |
| `updateCam` | `(deviceId: string) => void` | `undefined` | Device change callback |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:95-106]()

### ClassNames Structure

The `classNames` prop accepts CSS class overrides for component parts:

```typescript
classNames?: {
  container?: string;              // Main wrapper div
  video?: string;                  // PipecatClientVideo element
  buttongroup?: string;            // ButtonGroup wrapper
  button?: string;                 // Toggle button
  dropdownMenuTrigger?: string;    // Dropdown trigger button
  dropdownMenuContent?: string;    // Dropdown content
  dropdownMenuCheckboxItem?: string; // Dropdown items
  videoOffContainer?: string;      // Video off state container
  videoOffText?: string;           // Video off text
  activeText?: string;             // Active state text
  inactiveText?: string;           // Inactive state text
  buttongroupWrapper?: string;     // Button group container
}
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:43-68]()

## Button State Logic

The component determines button state through a computed value:

```mermaid
graph TD
    Start[getButtonContent] --> CheckLoading{buttonProps.isLoading?}
    
    CheckLoading -->|Yes| LoadingContent["Return loading content<br/>(empty or noVideoText)"]
    
    CheckLoading -->|No| CheckState{buttonState?}
    
    CheckState --> Icon["Show VideoIcon or VideoOffIcon<br/>(unless noIcon=true)"]
    
    Icon --> CheckInactive{buttonState === 'inactive'<br/>AND inactiveText?}
    CheckInactive -->|Yes| ShowInactive["Show inactiveText"]
    CheckInactive -->|No| CheckActive{buttonState !== 'inactive'<br/>AND activeText?}
    
    CheckActive -->|Yes| ShowActive["Show activeText"]
    CheckActive -->|No| ShowChildren["Show children"]
    
    ShowInactive --> ShowChildren
    ShowActive --> ShowChildren
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:150-181]()

Button state computation:

```typescript
const buttonState = state || (isCamEnabled ? "active" : "inactive");
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:147]()

## Video Element Configuration

The `PipecatClientVideo` component renders the local camera feed:

| Prop | Value | Purpose |
|------|-------|---------|
| `participant` | `"local"` | Show local participant video |
| `className` | Computed | Responsive sizing and visibility |
| Hidden condition | `!isCamEnabled` | Hide when camera off |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:195-205]()

Video element CSS classes:
- `rounded-md` - Rounded corners
- `w-full h-full` - Fill container
- `object-cover` - Maintain aspect ratio
- `aspect-video` - 16:9 aspect ratio
- `hidden` - Applied when `!isCamEnabled`

**Sources:** [package/src/components/elements/UserVideoControl.tsx:196-202]()

## Device Selection Integration

Device selection uses the `DeviceDropDownComponent` when `noDevicePicker={false}`:

```mermaid
graph LR
    UVC[UserVideoControl] --> DeviceData["availableCams<br/>selectedCam<br/>updateCam"]
    
    DeviceData --> DDDC[DeviceDropDownComponent]
    
    DDDC --> Trigger["Button with ChevronDownIcon"]
    DDDC --> Content["Dropdown Menu"]
    
    Content --> Items["DropdownMenuCheckboxItem<br/>for each camera"]
    
    Items --> UpdateCam["updateCam(deviceId)<br/>on selection"]
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:250-280]()

The dropdown button is styled differently based on video visibility:

| Context | Button Classes | Behavior |
|---------|---------------|----------|
| With Video | `hover:opacity-100! hover:bg-primary hover:text-primary-foreground` | Overlay styling |
| Without Video | `flex-none z-0 rounded-s-none border-l-0` | Attached to toggle |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:263-268]()

## Usage in ConsoleTemplate

The ConsoleTemplate conditionally renders UserVideoControl based on configuration:

```mermaid
graph TB
    CT[ConsoleTemplate] --> Config{noUserVideo?}
    
    Config -->|false| InfoPanel[InfoPanel]
    Config -->|false| MediaPopover[Popover in collapsed state]
    
    InfoPanel --> Render1["UserVideoControl<br/>noVideo={!isCamEnabled}"]
    MediaPopover --> Render2["UserVideoControl<br/>noVideo={!isCamEnabled}"]
    
    Render1 --> CamCheck{isCamEnabled?}
    Render2 --> CamCheck
    
    CamCheck -->|true| ShowVideo["Show video preview"]
    CamCheck -->|false| HideVideo["Hide video element"]
```

**Sources:** [package/src/templates/Console/index.tsx:467-469](), [package/src/templates/Console/index.tsx:547-549]()

The template uses `usePipecatClientCamControl` to determine video visibility:

```typescript
const { isCamEnabled } = usePipecatClientCamControl();

<UserVideoControl noVideo={!isCamEnabled} />
```

**Sources:** [package/src/templates/Console/index.tsx:282](), [package/src/templates/Console/index.tsx:468]()

## Usage in InfoPanel

InfoPanel integrates UserVideoControl with conditional rendering:

```mermaid
graph TB
    IP[InfoPanel] --> DevicesCheck{!noDevices?}
    
    DevicesCheck -->|true| PanelSection["PanelHeader + PanelContent"]
    
    PanelSection --> AudioCheck{!noUserAudio?}
    PanelSection --> VideoCheck{!noUserVideo?}
    PanelSection --> ScreenCheck{!noScreenControl?}
    
    VideoCheck -->|true| UVC["UserVideoControl<br/>noVideo={!isCamEnabled}"]
    
    UVC --> CamState["usePipecatClientCamControl()"]
```

**Sources:** [package/src/components/panels/InfoPanel.tsx:52-62]()

The panel retrieves camera state to control video visibility:

```typescript
const { isCamEnabled } = usePipecatClientCamControl();

{!noUserVideo && <UserVideoControl noVideo={!isCamEnabled} />}
```

**Sources:** [package/src/components/panels/InfoPanel.tsx:36](), [package/src/components/panels/InfoPanel.tsx:59]()

## Visual State Matrix

The component displays different visual states based on camera and loading status:

| Camera State | Loading | Icon | Button State | Video Element |
|-------------|---------|------|--------------|---------------|
| Disabled | No | `VideoOffIcon` | `inactive` | Hidden |
| Disabled | Yes | `LoaderCircle` | `default` | Hidden, shows spinner |
| Enabled | No | `VideoIcon` | `active` | Visible |
| Enabled | Yes | `LoaderCircle` | `default` | Hidden, shows spinner |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:147-181](), [package/src/components/elements/UserVideoControl.tsx:207-211]()

## Integration Flow

The complete integration flow from SDK to UI:

```mermaid
sequenceDiagram
    participant App as Application
    participant UVC as UserVideoControl
    participant Hooks as SDK Hooks
    participant Toggle as PipecatClientCamToggle
    participant UVCC as UserVideoComponent
    participant SDK as PipecatClient
    
    App->>UVC: Mount component
    UVC->>Hooks: usePipecatClientMediaDevices()
    Hooks->>SDK: Get camera devices
    SDK-->>Hooks: availableCams, selectedCam, updateCam
    
    UVC->>Hooks: usePipecatClientTransportState()
    Hooks-->>UVC: transportState
    
    UVC->>Toggle: Render PipecatClientCamToggle
    Toggle->>SDK: Get camera state
    SDK-->>Toggle: isCamEnabled, onClick
    
    Toggle->>UVCC: Render with all props
    UVCC-->>App: Display UI
    
    App->>UVCC: User clicks toggle
    UVCC->>Toggle: onClick()
    Toggle->>SDK: Toggle camera
    SDK-->>Hooks: State update
    Hooks-->>UVCC: Re-render with new state
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:303-333]()

## Styling Customization

Component styling can be customized at multiple levels:

### Button Styling

Button appearance controlled through props:

```typescript
<UserVideoControl
  variant="primary"      // Button variant
  size="lg"             // Button size
  state="active"        // Override state
  buttonProps={{
    className: "custom-class",
    disabled: false
  }}
/>
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:229-247]()

### Container Styling

Container adapts styling based on video visibility:

```typescript
className={cn(
  "relative",
  {
    "aspect-video bg-primary rounded-md": !noVideo,
  },
  classNames.container,
)}
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:184-191]()

### Button Group Positioning

Button group positioning changes based on video mode:

```typescript
className={cn(
  {
    "absolute bottom-2 left-2": !noVideo,
  },
  classNames.buttongroupWrapper,
)}
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:216-221]()

**Sources:** [package/src/components/elements/UserVideoControl.tsx:1-335](), [package/src/templates/Console/index.tsx:1-581](), [package/src/components/panels/InfoPanel.tsx:1-79](), [docs/content/docs/components/UserVideoControl.mdx:1-527]()

---

