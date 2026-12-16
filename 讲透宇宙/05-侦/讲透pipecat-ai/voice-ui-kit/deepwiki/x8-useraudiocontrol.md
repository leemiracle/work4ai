<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page UserAudioControl · fetched 2026-11-25 -->

# UserAudioControl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/DeviceDropDown.mdx](docs/content/docs/components/DeviceDropDown.mdx)
- [docs/content/docs/components/DeviceSelect.mdx](docs/content/docs/components/DeviceSelect.mdx)
- [docs/content/docs/components/UserAudioControl.mdx](docs/content/docs/components/UserAudioControl.mdx)
- [docs/content/docs/components/UserAudioOutputControl.mdx](docs/content/docs/components/UserAudioOutputControl.mdx)
- [docs/content/docs/components/UserVideoControl.mdx](docs/content/docs/components/UserVideoControl.mdx)
- [package/src/components/elements/UserAudioControl.stories.tsx](package/src/components/elements/UserAudioControl.stories.tsx)
- [package/src/components/elements/UserAudioControl.tsx](package/src/components/elements/UserAudioControl.tsx)

</details>



The `UserAudioControl` component provides a comprehensive interface for managing microphone and speaker devices in voice applications. It combines microphone toggle functionality, device selection dropdowns, and optional audio visualization in a single unified control. The component is available in two variants: a connected variant that automatically integrates with the Pipecat Client SDK, and a headless variant that accepts all state and callbacks as props for maximum flexibility.

For camera device management, see [UserVideoControl](#4.3.2). For screen sharing controls, see [UserScreenControl](#4.3.3). For standalone device selection components, see [DeviceDropDown](#4.3.4) and [DeviceSelect](#4.3.4).

---

## Component Architecture

The `UserAudioControl` component is structured as two separate but related components that share a common UI implementation but differ in how they obtain and manage state.

```mermaid
graph TB
    subgraph "UserAudioControl (Connected)"
        UAC[UserAudioControl]
        PipecatHooks[Pipecat SDK Hooks]
        MicToggle[PipecatClientMicToggle]
        
        UAC -->|uses| PipecatHooks
        UAC -->|wraps with| MicToggle
    end
    
    subgraph "UserAudioComponent (Headless)"
        UACC[UserAudioComponent]
        PropState[Props: isMicEnabled, onClick, devices]
    end
    
    subgraph "Shared UI Implementation"
        ButtonComp[Button with Icon]
        Visualizer[VoiceVisualizer]
        DropdownMenu[DropdownMenu]
        DeviceList[Device List Items]
        
        ButtonComp --> Visualizer
        DropdownMenu --> DeviceList
    end
    
    UAC -->|renders| UACC
    UACC -->|renders| ButtonComp
    UACC -->|renders| DropdownMenu
    
    PipecatHooks -->|provides data| UACC
    MicToggle -->|provides toggle| UACC
    PropState -->|provides data| UACC
    
    subgraph "External Components"
        Button["Button (UI Primitive)"]
        ButtonGroup["ButtonGroup"]
        DDM["DropdownMenu Components"]
        VV["VoiceVisualizer"]
    end
    
    ButtonComp -.->|uses| Button
    ButtonComp -.->|wrapped in| ButtonGroup
    DropdownMenu -.->|uses| DDM
    Visualizer -.->|uses| VV
```

**Sources:** [package/src/components/elements/UserAudioControl.tsx:1-388]()

---

## Component Variants

### Connected Variant: UserAudioControl

The `UserAudioControl` component automatically integrates with the Pipecat Client SDK through React hooks and context providers. It must be used within a `PipecatClientProvider` context.

```mermaid
graph LR
    PCP["PipecatClientProvider"]
    UAC["UserAudioControl"]
    Hooks["usePipecatClientMediaDevices<br/>usePipecatClientTransportState"]
    Toggle["PipecatClientMicToggle"]
    UACC["UserAudioComponent"]
    
    PCP -->|provides context| UAC
    UAC -->|calls| Hooks
    UAC -->|wraps with| Toggle
    Hooks -->|device data| UACC
    Toggle -->|toggle callback| UACC
    UAC -->|renders| UACC
```

The connected variant implementation is defined at [package/src/components/elements/UserAudioControl.tsx:346-385](). It:

- Calls `usePipecatClientMediaDevices()` to get microphone and speaker device lists and selection functions
- Calls `usePipecatClientTransportState()` to determine loading state
- Wraps the component in `PipecatClientMicToggle` to get microphone toggle functionality
- Passes all state to `UserAudioComponent` for rendering

**Sources:** [package/src/components/elements/UserAudioControl.tsx:330-385]()

### Headless Variant: UserAudioComponent

The `UserAudioComponent` is a pure React component that accepts all state and callbacks as props. This variant enables usage outside the Pipecat ecosystem or with custom state management solutions.

The headless variant is defined at [package/src/components/elements/UserAudioControl.tsx:138-328](). It accepts device data, selection callbacks, and toggle functionality through the `ComponentProps` interface defined at [package/src/components/elements/UserAudioControl.tsx:100-117]().

**Sources:** [package/src/components/elements/UserAudioControl.tsx:96-328]()

---

## Props Interface

### Base Props (Props Interface)

The `Props` interface ([package/src/components/elements/UserAudioControl.tsx:38-94]()) defines configuration options shared by both variants:

| Prop Category | Props | Description |
|---------------|-------|-------------|
| **Button Styling** | `variant`, `size`, `state` | Control button appearance using button variant system |
| **Custom Classes** | `classNames.button`, `classNames.buttongroup`, `classNames.dropdownMenuTrigger`, etc. | CSS classes for specific component parts |
| **Device Picker** | `noDevicePicker`, `dropdownMenuLabel`, `noMicrophones`, `noSpeakers` | Control device dropdown visibility and content |
| **Device Labels** | `microphoneLabel`, `speakerLabel` | Customize section labels in dropdown |
| **Visualizer** | `noVisualizer`, `visualizerProps` | Control audio visualization display and configuration |
| **Disabled State** | `noAudio`, `noAudioText` | Handle disabled/unavailable audio state |
| **Text Display** | `activeText`, `inactiveText`, `noIcon` | Customize button text and icon display |
| **Pass-through Props** | `buttonProps`, `dropdownButtonProps` | Forward additional props to underlying components |

### Component Props (ComponentProps Interface)

The `ComponentProps` interface ([package/src/components/elements/UserAudioControl.tsx:100-117]()) extends `Props` with state and callback props for the headless variant:

| Prop | Type | Description |
|------|------|-------------|
| `onClick` | `() => void` | Callback invoked when microphone toggle button is clicked |
| `isMicEnabled` | `boolean` | Current microphone enabled state |
| `availableMics` | `MediaDeviceInfo[]` | Array of available microphone devices |
| `selectedMic` | `OptionalMediaDeviceInfo` | Currently selected microphone |
| `updateMic` | `(deviceId: string) => void` | Callback to update selected microphone |
| `availableSpeakers` | `MediaDeviceInfo[]` | Array of available speaker devices |
| `selectedSpeaker` | `OptionalMediaDeviceInfo` | Currently selected speaker |
| `updateSpeaker` | `(deviceId: string) => void` | Callback to update selected speaker |

**Sources:** [package/src/components/elements/UserAudioControl.tsx:38-117]()

---

## Integration with Pipecat Client SDK

The connected `UserAudioControl` variant integrates with three Pipecat Client React SDK constructs:

```mermaid
sequenceDiagram
    participant App as Application
    participant UAC as UserAudioControl
    participant MDHook as usePipecatClientMediaDevices
    participant TSHook as usePipecatClientTransportState
    participant Toggle as PipecatClientMicToggle
    participant UACC as UserAudioComponent
    participant Client as PipecatClient
    
    App->>UAC: Render <UserAudioControl />
    UAC->>MDHook: Call hook
    MDHook->>Client: Get media devices
    Client-->>MDHook: Device arrays + callbacks
    MDHook-->>UAC: availableMics, selectedMic, updateMic,<br/>availableSpeakers, selectedSpeaker, updateSpeaker
    
    UAC->>TSHook: Call hook
    TSHook->>Client: Get transport state
    Client-->>TSHook: "connected" | "disconnected" | etc.
    TSHook-->>UAC: transportState
    
    UAC->>Toggle: Render with children function
    Toggle->>Client: Access mic state
    Client-->>Toggle: isMicEnabled, onClick
    Toggle-->>UAC: Render props
    
    UAC->>UACC: Render with all props
    UACC-->>App: UI rendered
    
    Note over App,Client: User clicks microphone button
    App->>UACC: User interaction
    UACC->>Toggle: onClick()
    Toggle->>Client: Toggle microphone
    Client-->>Toggle: State updated
    Toggle-->>UACC: Re-render with new state
```

The integration points are:

1. **`usePipecatClientMediaDevices`** ([package/src/components/elements/UserAudioControl.tsx:350-357]()): Provides device enumeration and selection
2. **`usePipecatClientTransportState`** ([package/src/components/elements/UserAudioControl.tsx:359-361]()): Determines loading state based on connection status
3. **`PipecatClientMicToggle`** ([package/src/components/elements/UserAudioControl.tsx:364-383]()): Provides render props pattern for microphone toggle functionality

**Sources:** [package/src/components/elements/UserAudioControl.tsx:346-385]()

---

## Component UI Structure

The rendered component consists of a `ButtonGroup` containing a main control button and an optional device picker dropdown:

```mermaid
graph TB
    subgraph "UserAudioComponent Render Output"
        BG["ButtonGroup<br/>(gap-[1px] unless outline variant)"]
        
        subgraph "Main Control Button"
            Btn["Button<br/>(variant, size, state props)"]
            Icon["MicIcon / MicOffIcon<br/>(unless noIcon=true)"]
            Text["activeText / inactiveText<br/>(conditional display)"]
            Viz["VoiceVisualizer<br/>(unless noVisualizer=true)"]
            Children["children prop content"]
            
            Btn --> Icon
            Btn --> Text
            Btn --> Viz
            Btn --> Children
        end
        
        subgraph "Device Picker Dropdown"
            DDM["DropdownMenu<br/>(unless noDevicePicker=true or no devices)"]
            Trigger["DropdownMenuTrigger<br/>(ChevronDownIcon button)"]
            Content["DropdownMenuContent"]
            
            subgraph "Dropdown Content Structure"
                Label["DropdownMenuLabel<br/>(dropdownMenuLabel prop)"]
                Sep1["DropdownMenuSeparator"]
                MicSection["Microphone Section<br/>(unless noMicrophones=true)"]
                MicLabel["DropdownMenuLabel<br/>(microphoneLabel prop)"]
                MicItems["DropdownMenuCheckboxItem<br/>(for each availableMics)"]
                Sep2["DropdownMenuSeparator"]
                SpeakerSection["Speaker Section<br/>(unless noSpeakers=true)"]
                SpeakerLabel["DropdownMenuLabel<br/>(speakerLabel prop)"]
                SpeakerItems["DropdownMenuCheckboxItem<br/>(for each availableSpeakers)"]
            end
            
            DDM --> Trigger
            DDM --> Content
            Content --> Label
            Content --> Sep1
            Content --> MicSection
            MicSection --> MicLabel
            MicSection --> MicItems
            Content --> Sep2
            Content --> SpeakerSection
            SpeakerSection --> SpeakerLabel
            SpeakerSection --> SpeakerItems
        end
        
        BG --> Btn
        BG --> DDM
    end
```

The rendering logic handles three distinct states:

1. **No Audio / Loading State** ([package/src/components/elements/UserAudioControl.tsx:173-194]()): Renders disabled button with `noAudioText` or loading spinner
2. **Audio Enabled State** ([package/src/components/elements/UserAudioControl.tsx:196-320]()): Renders interactive button with optional visualizer and device picker
3. **Dropdown Hidden State**: When `noDevicePicker=true` or both `noMicrophones` and `noSpeakers` are true, dropdown is not rendered

**Sources:** [package/src/components/elements/UserAudioControl.tsx:138-328]()

---

## Device Management

The component supports selection of both microphone and speaker devices through a unified dropdown interface.

### Device Dropdown Structure

The dropdown is conditionally rendered based on multiple factors ([package/src/components/elements/UserAudioControl.tsx:170-248]()):

```mermaid
flowchart TD
    Start["Render UserAudioComponent"]
    CheckNoDevice{"noDevicePicker prop?"}
    CheckDeviceTypes{"noMicrophones AND<br/>noSpeakers?"}
    NoDropdown["noDropdown = true<br/>Skip dropdown render"]
    CheckMics{"availableMics.length > 0<br/>AND !noMicrophones?"}
    CheckSpeakers{"availableSpeakers.length > 0<br/>AND !noSpeakers?"}
    RenderDropdown["Render DropdownMenu"]
    
    Start --> CheckNoDevice
    CheckNoDevice -->|true| NoDropdown
    CheckNoDevice -->|false| CheckDeviceTypes
    CheckDeviceTypes -->|true| NoDropdown
    CheckDeviceTypes -->|false| CheckMics
    CheckMics -->|true| RenderDropdown
    CheckMics -->|false| CheckSpeakers
    CheckSpeakers -->|true| RenderDropdown
    CheckSpeakers -->|false| NoDropdown
```

### Microphone Section

When microphones are available and not disabled ([package/src/components/elements/UserAudioControl.tsx:276-294]()):

- Displays `microphoneLabel` (default: "Microphones") with microphone icon
- Renders `DropdownMenuCheckboxItem` for each device in `availableMics`
- Marks item as checked when `selectedMic.deviceId` matches
- Calls `updateMic(device.deviceId)` on selection
- Shows device label or fallback format: `Microphone ${deviceId.slice(0, 5)}`

### Speaker Section

When speakers are available and not disabled ([package/src/components/elements/UserAudioControl.tsx:298-314]()):

- Displays `speakerLabel` (default: "Speakers") with speaker icon
- Renders `DropdownMenuCheckboxItem` for each device in `availableSpeakers`
- Marks item as checked when `selectedSpeaker.deviceId` matches
- Calls `updateSpeaker(device.deviceId)` on selection
- Shows device label or fallback format: `Speaker ${deviceId.slice(0, 5)}`

**Sources:** [package/src/components/elements/UserAudioControl.tsx:170-320]()

---

## Visual States

The component displays different visual states based on microphone status and configuration:

### State Determination

```mermaid
flowchart TD
    Start["Determine Button State"]
    CheckNoAudio{"noAudio=true OR<br/>buttonProps.isLoading?"}
    Disabled["Render Disabled Button<br/>MicOffIcon, noAudioText"]
    CheckState{"state prop provided?"}
    UseStateProp["Use state prop"]
    CheckMicEnabled{"isMicEnabled?"}
    DefaultState["state = 'default'"]
    InactiveState["state = 'inactive'"]
    
    RenderButton["Render Button with:<br/>- Icon (Mic/MicOff)<br/>- Text (active/inactive)<br/>- Visualizer (if enabled)"]
    
    Start --> CheckNoAudio
    CheckNoAudio -->|true| Disabled
    CheckNoAudio -->|false| CheckState
    CheckState -->|yes| UseStateProp
    CheckState -->|no| CheckMicEnabled
    CheckMicEnabled -->|true| DefaultState
    CheckMicEnabled -->|false| InactiveState
    UseStateProp --> RenderButton
    DefaultState --> RenderButton
    InactiveState --> RenderButton
```

### State-Specific Rendering

| State | Icon | Text Display | Visualizer | Button Styling |
|-------|------|--------------|------------|----------------|
| **Disabled/Loading** | `MicOffIcon` | `noAudioText` (default: "Audio disabled") | Hidden | `disabled` prop set |
| **Active (default)** | `MicIcon` | `activeText` if provided | Shown (unless `noVisualizer`) | Default styling |
| **Inactive** | `MicOffIcon` | `inactiveText` if provided | Hidden | `state="inactive"` styling |

The connected variant automatically sets loading state when `transportState` is "disconnected" or "initializing" ([package/src/components/elements/UserAudioControl.tsx:359-361]()).

**Sources:** [package/src/components/elements/UserAudioControl.tsx:173-247](), [package/src/components/elements/UserAudioControl.tsx:359-379]()

---

## VoiceVisualizer Integration

The component includes optional audio visualization capabilities through the `VoiceVisualizer` component.

### Visualizer Rendering Logic

The visualizer is rendered when ([package/src/components/elements/UserAudioControl.tsx:230-246]()):

1. `noVisualizer` prop is false (default)
2. Audio is not disabled
3. Component is not in loading state

### Visualizer Configuration

Default visualizer props ([package/src/components/elements/UserAudioControl.tsx:232-245]()):

| Prop | Value | Description |
|------|-------|-------------|
| `participantType` | `"local"` | Visualizes local user audio |
| `backgroundColor` | `"transparent"` | Transparent background |
| `barCount` | `10` | Number of frequency bars |
| `barGap` | `2` | Space between bars (px) |
| `barMaxHeight` | Size-dependent: `lg=24`, `xl=36`, default=`20` | Maximum bar height (px) |
| `barOrigin` | `"center"` | Bars grow from center |
| `barWidth` | `3` | Width of each bar (px) |
| `barColor` | `"currentColor"` | Inherits button text color |
| `className` | Button accent color class | Applies variant-specific color |

Additional configuration can be passed via `visualizerProps` prop.

**Sources:** [package/src/components/elements/UserAudioControl.tsx:230-246]()

---

## Customization System

The component provides multiple layers of customization through props:

### CSS Class Customization

The `classNames` prop ([package/src/components/elements/UserAudioControl.tsx:48-63]()) accepts an object with keys for different component parts:

```mermaid
graph TB
    CN["classNames prop"]
    
    subgraph "Button Customization"
        BtnCls["button: Main button classes"]
        BGCls["buttongroup: ButtonGroup wrapper"]
        ATCls["activeText: Active state text"]
        ITCls["inactiveText: Inactive state text"]
    end
    
    subgraph "Dropdown Customization"
        TriggerCls["dropdownMenuTrigger: Dropdown button"]
        ContentCls["dropdownMenuContent: Menu container"]
        ItemCls["dropdownMenuCheckboxItem: Menu items"]
    end
    
    CN --> BtnCls
    CN --> BGCls
    CN --> ATCls
    CN --> ITCls
    CN --> TriggerCls
    CN --> ContentCls
    CN --> ItemCls
```

### Prop Forwarding

Additional props can be forwarded to underlying components:

- **`buttonProps`** ([package/src/components/elements/UserAudioControl.tsx:46]()): Passed to main `Button` component
- **`dropdownButtonProps`** ([package/src/components/elements/UserAudioControl.tsx:65]()): Passed to dropdown trigger `Button`
- **`visualizerProps`** ([package/src/components/elements/UserAudioControl.tsx:81]()): Passed to `VoiceVisualizer` component

### Feature Flags

Boolean props control major component features:

| Flag | Effect | Default |
|------|--------|---------|
| `noDevicePicker` | Hides device selection dropdown | `false` |
| `noMicrophones` | Hides microphone section from dropdown | `false` |
| `noSpeakers` | Hides speaker section from dropdown | `false` |
| `noVisualizer` | Hides audio visualizer | `false` |
| `noAudio` | Shows disabled state | `false` |
| `noIcon` | Hides microphone icon | `false` |

**Sources:** [package/src/components/elements/UserAudioControl.tsx:38-94]()

---

## Usage Patterns

### Pattern 1: Connected Component with Defaults

The simplest usage pattern relies on automatic SDK integration:

```tsx
<PipecatClientProvider client={pipecatClient}>
  <UserAudioControl />
</PipecatClientProvider>
```

This pattern requires:
- `PipecatClientProvider` wrapping the component
- `client.initDevices()` called before rendering

**Sources:** [docs/content/docs/components/UserAudioControl.mdx:32-44]()

### Pattern 2: Connected Component with Customization

Add styling and behavior customization while maintaining SDK integration:

```tsx
<UserAudioControl
  variant="primary"
  size="lg"
  activeText="Recording..."
  inactiveText="Click to record"
  noSpeakers={true}
  visualizerProps={{
    barCount: 15,
    barMaxHeight: 30
  }}
/>
```

**Sources:** [docs/content/docs/components/UserAudioControl.mdx:397-577]()

### Pattern 3: Headless Component with Custom State

Use the headless variant for complete control over state management:

```tsx
const [micEnabled, setMicEnabled] = useState(false);
const [selectedMic, setSelectedMic] = useState<MediaDeviceInfo | null>(null);
const [mics, setMics] = useState<MediaDeviceInfo[]>([]);

<UserAudioComponent
  isMicEnabled={micEnabled}
  onClick={() => setMicEnabled(!micEnabled)}
  availableMics={mics}
  selectedMic={selectedMic}
  updateMic={(deviceId) => {
    const mic = mics.find(m => m.deviceId === deviceId);
    if (mic) setSelectedMic(mic);
  }}
/>
```

This pattern enables:
- Integration with custom state management (Redux, Zustand, etc.)
- Use outside Pipecat ecosystem
- Custom device enumeration logic

**Sources:** [docs/content/docs/components/UserAudioControl.mdx:182-214](), [package/src/components/elements/UserAudioControl.tsx:96-117]()

### Pattern 4: Minimal Microphone Toggle

Hide all extra features for a simple toggle button:

```tsx
<UserAudioControl
  noDevicePicker={true}
  noVisualizer={true}
  activeText="Mic On"
  inactiveText="Mic Off"
/>
```

**Sources:** [docs/content/docs/components/UserAudioControl.mdx:442-452]()

---

## Testing and Stories

The component includes comprehensive Storybook stories at [package/src/components/elements/UserAudioControl.stories.tsx:1-328]() demonstrating:

1. **No Audio Story** ([package/src/components/elements/UserAudioControl.stories.tsx:68-92]()): Disabled state with various sizes and variants
2. **Default Story** ([package/src/components/elements/UserAudioControl.stories.tsx:97-216]()): All button variants with different states
3. **Text Only Story** ([package/src/components/elements/UserAudioControl.stories.tsx:221-258]()): Icon-less variants with state-based text
4. **Connected Story** ([package/src/components/elements/UserAudioControl.stories.tsx:263-327]()): Full SDK integration with device initialization

The stories use Ladle decorators to set up `PipecatClientProvider` context and initialize devices for testing.

**Sources:** [package/src/components/elements/UserAudioControl.stories.tsx:1-328]()

---

