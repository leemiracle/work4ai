<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page Device Selection Components · fetched 2026-11-25 -->

# Device Selection Components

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
- [package/src/components/elements/UserVideoControl.stories.tsx](package/src/components/elements/UserVideoControl.stories.tsx)

</details>



This page documents the primitive device selection UI components used to build device selection interfaces for media devices (microphones, speakers, cameras). These components provide the base UI patterns that are integrated into higher-level media control components.

For complete media control components that include device selection, see [UserAudioControl](#4.3.1), [UserVideoControl](#4.3.2), and [UserScreenControl](#4.3.3). This page focuses specifically on the standalone device selection components that can be used independently or composed into custom interfaces.

---

## Component Overview

The Voice UI Kit provides three device selection components, each following the connected/headless pattern:

| Component | Purpose | UI Pattern | Primary Use Case |
|-----------|---------|------------|------------------|
| `DeviceDropDown` | Microphone device selection | Dropdown menu with checkbox items | Compact device picker integrated into buttons |
| `DeviceSelect` | Microphone device selection | Select input with dropdown | Form-style device selection |
| `UserAudioOutputControl` | Speaker device selection | Select input with label | Audio output device configuration |

Each component exists in two variants:
- **Connected variant**: Automatically integrates with Pipecat Client SDK via hooks
- **Headless variant** (suffixed with `Component`): Accepts all state and callbacks as props for framework-agnostic usage

**Sources:** [docs/content/docs/components/DeviceDropDown.mdx:1-271](), [docs/content/docs/components/DeviceSelect.mdx:1-259](), [docs/content/docs/components/UserAudioOutputControl.mdx:1-248]()

---

## Architecture

### Component Hierarchy

```mermaid
graph TB
    subgraph "Parent Components"
        UAC["UserAudioControl"]
        UVC["UserVideoControl"]
    end
    
    subgraph "Device Selection Components"
        subgraph "DeviceDropDown Pattern"
            DDD["DeviceDropDown<br/>(Connected)"]
            DDDC["DeviceDropDownComponent<br/>(Headless)"]
        end
        
        subgraph "DeviceSelect Pattern"
            DS["DeviceSelect<br/>(Connected)"]
            DSC["DeviceSelectComponent<br/>(Headless)"]
        end
        
        subgraph "Audio Output Pattern"
            UAOC["UserAudioOutputControl<br/>(Connected)"]
            UAOCC["UserAudioOutputControlComponent<br/>(Headless)"]
        end
    end
    
    subgraph "Pipecat SDK Integration"
        Hook["usePipecatClientMediaDevices"]
        PCP["PipecatClientProvider"]
    end
    
    subgraph "Shadcn UI Primitives"
        DropdownMenu["DropdownMenu"]
        Select["Select"]
    end
    
    UAC -->|uses| DDD
    UVC -->|uses| DDD
    
    DDD -->|wraps| DDDC
    DS -->|wraps| DSC
    UAOC -->|wraps| UAOCC
    
    DDD -->|uses| Hook
    DS -->|uses| Hook
    UAOC -->|uses| Hook
    
    Hook -->|requires| PCP
    
    DDDC -->|uses| DropdownMenu
    DSC -->|uses| Select
    UAOCC -->|uses| Select
```

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:1-149](), [package/src/components/elements/DeviceSelect.tsx:1-97](), [package/src/components/elements/UserAudioOutputControl.tsx:1-162]()

---

### Data Flow for Connected Variants

```mermaid
sequenceDiagram
    participant App as Application
    participant PCP as PipecatClientProvider
    participant Comp as DeviceDropDown/DeviceSelect
    participant Hook as usePipecatClientMediaDevices
    participant Client as PipecatClient
    participant Browser as Browser MediaDevices API
    
    App->>PCP: Wrap with provider
    App->>Comp: Render component
    Comp->>Hook: Request device data
    Hook->>Client: Get media devices
    Client->>Browser: enumerateDevices()
    Browser-->>Client: Device list
    Client-->>Hook: availableMics, selectedMic
    Hook-->>Comp: Pass device data
    Comp->>Comp: Render UI with devices
    
    Note over App,Comp: User selects device
    Comp->>Hook: updateMic(deviceId)
    Hook->>Client: Update configuration
    Client->>Browser: Update device constraints
```

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:113-146](), [package/src/components/elements/DeviceSelect.tsx:82-94]()

---

## DeviceDropDown

The `DeviceDropDown` component provides a dropdown menu interface for device selection, typically used as a secondary control attached to a button. It uses Shadcn's `DropdownMenu` component with checkbox items to show the selected device.

### Component Structure

```mermaid
graph LR
    subgraph "DeviceDropDown"
        Trigger["DropdownMenuTrigger<br/>(children prop)"]
        Content["DropdownMenuContent"]
        Label["DropdownMenuLabel<br/>(menuLabel prop)"]
        Separator["DropdownMenuSeparator"]
        Items["DropdownMenuCheckboxItem[]<br/>(one per device)"]
    end
    
    Trigger --> Content
    Content --> Label
    Label --> Separator
    Separator --> Items
```

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:75-111]()

### Connected Variant

The `DeviceDropDown` component automatically retrieves device data from the Pipecat Client SDK. It must be used within a `PipecatClientProvider` context.

**Implementation:** [package/src/components/elements/DeviceDropDown.tsx:134-146]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `children` | `React.ReactNode` | Required | Trigger element that opens the dropdown |
| `menuLabel` | `string` | `"Device select"` | Label text at top of menu |
| `noMenuLabel` | `boolean` | `false` | Hide the menu label |
| `noMenuSeparator` | `boolean` | `false` | Hide separator below label |
| `classNames` | `object` | `undefined` | Custom classes for dropdown parts |

The connected variant uses `usePipecatClientMediaDevices` hook to automatically populate:
- `availableMics`: List of available microphone devices
- `selectedMic`: Currently selected microphone
- `updateMic`: Function to change selected microphone

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:50-53](), [package/src/components/elements/DeviceDropDown.tsx:134-146](), [docs/content/docs/components/DeviceDropDown.mdx:32-80]()

### Headless Variant

The `DeviceDropDownComponent` accepts all device data and callbacks as props, making it suitable for use with any state management solution.

**Implementation:** [package/src/components/elements/DeviceDropDown.tsx:75-111]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `children` | `React.ReactNode` | Required | Trigger element |
| `availableDevices` | `MediaDeviceInfo[]` | `undefined` | Array of available devices |
| `selectedDevice` | `OptionalMediaDeviceInfo` | `undefined` | Currently selected device |
| `updateDevice` | `(deviceId: string) => void` | `undefined` | Callback when device selected |
| `menuLabel` | `string` | `"Device select"` | Menu label text |
| `noMenuLabel` | `boolean` | `false` | Hide menu label |
| `noMenuSeparator` | `boolean` | `false` | Hide separator |
| `classNames` | `object` | `undefined` | Custom classes |

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:20-44](), [docs/content/docs/components/DeviceDropDown.mdx:82-165]()

### Usage in Parent Components

`DeviceDropDown` is used by `UserAudioControl` and `UserVideoControl` to provide device selection functionality. The parent components pass device-specific props through `deviceDropDownProps`:

**Example from UserVideoControl:** [docs/content/docs/components/UserVideoControl.mdx:85-89]()

```tsx
<UserVideoControl
  deviceDropDownProps={{
    menuLabel: "Select Camera",
    placeholder: "Choose a camera...",
  }}
/>
```

**Sources:** [docs/content/docs/components/UserVideoControl.mdx:434-449]()

---

## DeviceSelect

The `DeviceSelect` component provides a select input interface for device selection, suitable for form-style layouts or settings panels. It uses Shadcn's `Select` component.

### Component Structure

```mermaid
graph LR
    subgraph "DeviceSelect"
        Select1["Select<br/>(value, onValueChange)"]
        Trigger1["SelectTrigger"]
        Guide["SelectGuide<br/>(optional icon/label)"]
        Value["SelectValue<br/>(placeholder)"]
        Content1["SelectContent"]
        Items1["SelectItem[]<br/>(one per device)"]
    end
    
    Select1 --> Trigger1
    Trigger1 --> Guide
    Trigger1 --> Value
    Select1 --> Content1
    Content1 --> Items1
```

**Sources:** [package/src/components/elements/DeviceSelect.tsx:37-79]()

### Connected Variant

The `DeviceSelect` component automatically retrieves microphone devices from the Pipecat Client SDK.

**Implementation:** [package/src/components/elements/DeviceSelect.tsx:82-94]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `placeholder` | `string` | `"Device select"` | Placeholder text when no device selected |
| `guide` | `React.ReactNode` | `undefined` | Optional guide content (icon/label) in trigger |
| `classNames` | `object` | `undefined` | Custom classes for select parts |
| `selectProps` | `SelectProps` | `undefined` | Props passed to Select component |
| `contentProps` | `SelectContentProps` | `undefined` | Props passed to SelectContent |

**Sources:** [package/src/components/elements/DeviceSelect.tsx:18-29](), [docs/content/docs/components/DeviceSelect.mdx:42-82]()

### Headless Variant

The `DeviceSelectComponent` accepts device data and callbacks as props.

**Implementation:** [package/src/components/elements/DeviceSelect.tsx:37-79]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `availableDevices` | `MediaDeviceInfo[]` | `undefined` | Array of available devices |
| `selectedDevice` | `OptionalMediaDeviceInfo` | `undefined` | Currently selected device |
| `updateDevice` | `(deviceId: string) => void` | `undefined` | Callback when device selected |
| `placeholder` | `string` | `"Device select"` | Placeholder text |
| `guide` | `React.ReactNode` | `undefined` | Guide content |
| `classNames` | `object` | `undefined` | Custom classes |

**Sources:** [package/src/components/elements/DeviceSelect.tsx:31-35](), [docs/content/docs/components/DeviceSelect.mdx:84-170]()

### Device Label Formatting

Both `DeviceDropDown` and `DeviceSelect` format device labels consistently:

**DeviceDropDown:** [package/src/components/elements/DeviceDropDown.tsx:105]()
```tsx
{device.label || `Device ${device.deviceId.slice(0, 5)}`}
```

**DeviceSelect:** [package/src/components/elements/DeviceSelect.tsx:74]()
```tsx
{device.label || `Device ${device.deviceId.slice(0, 5)}`}
```

If a device lacks a label (common when permissions haven't been granted), the component displays `"Device"` followed by the first 5 characters of the device ID.

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:105](), [package/src/components/elements/DeviceSelect.tsx:74]()

---

## UserAudioOutputControl

The `UserAudioOutputControl` component provides speaker/audio output device selection. Unlike the microphone-focused components, this component is specifically designed for audio output devices and includes a label for form-style presentation.

### Component Structure

```mermaid
graph TB
    subgraph "UserAudioOutputControl"
        Container["Container div<br/>(flex items-center)"]
        Label1["label<br/>(htmlFor id)"]
        Select2["Select<br/>(value, onValueChange)"]
        Trigger2["SelectTrigger<br/>(variant: ghost)"]
        Guide2["SelectGuide<br/>(optional)"]
        Value2["SelectValue<br/>(placeholder)"]
        Content2["SelectContent<br/>(align: end)"]
        Items2["SelectItem[]<br/>(speakers)"]
    end
    
    Container --> Label1
    Container --> Select2
    Select2 --> Trigger2
    Trigger2 --> Guide2
    Trigger2 --> Value2
    Select2 --> Content2
    Content2 --> Items2
```

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:74-129]()

### Connected Variant

The `UserAudioOutputControl` component retrieves speaker devices from the Pipecat Client SDK.

**Implementation:** [package/src/components/elements/UserAudioOutputControl.tsx:145-159]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `label` | `string` | `"Audio Output"` | Label text displayed next to select |
| `placeholder` | `string` | `"Select a speaker"` | Placeholder text |
| `guide` | `React.ReactNode` | `undefined` | Optional guide content |
| `classNames` | `object` | `undefined` | Custom classes |
| `selectProps` | `SelectProps` | `undefined` | Props for Select component |
| `contentProps` | `SelectContentProps` | `undefined` | Props for SelectContent |

The connected variant uses `usePipecatClientMediaDevices` to access:
- `availableSpeakers`: List of audio output devices
- `selectedSpeaker`: Currently selected speaker
- `updateSpeaker`: Function to change speaker

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:23-44](), [package/src/components/elements/UserAudioOutputControl.tsx:145-159](), [docs/content/docs/components/UserAudioOutputControl.mdx:42-88]()

### Headless Variant

The `UserAudioOutputControlComponent` accepts device data as props.

**Implementation:** [package/src/components/elements/UserAudioOutputControl.tsx:74-130]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `availableDevices` | `MediaDeviceInfo[]` | `undefined` | Array of speaker devices |
| `selectedDevice` | `OptionalMediaDeviceInfo` | `undefined` | Currently selected speaker |
| `updateDevice` | `(deviceId: string) => void` | `undefined` | Callback when speaker selected |
| `label` | `string` | `"Audio Output"` | Label text |
| `placeholder` | `string` | `"Select a speaker"` | Placeholder text |
| `guide` | `React.ReactNode` | `undefined` | Guide content |
| `classNames` | `object` | `undefined` | Custom classes |

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:50-58](), [docs/content/docs/components/UserAudioOutputControl.mdx:90-181]()

### Speaker Label Formatting

Similar to microphone components, speaker labels are formatted as:

[package/src/components/elements/UserAudioOutputControl.tsx:123]()
```tsx
{device.label || `Speaker ${device.deviceId.slice(0, 5)}`}
```

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:123]()

---

## Styling and Customization

All device selection components support customization through the `classNames` prop, which accepts an object with keys for different component parts.

### DeviceDropDown Styling

```tsx
<DeviceDropDown
  classNames={{
    dropdownMenuContent: "w-64 border-2",
    dropdownMenuCheckboxItem: "text-xs uppercase",
    dropdownMenuLabel: "font-bold tracking-widest",
  }}
/>
```

**Available class targets:**
- `dropdownMenuContent`: The dropdown container
- `dropdownMenuCheckboxItem`: Individual device items
- `dropdownMenuLabel`: The menu label text

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:36-42](), [docs/content/docs/components/DeviceDropDown.mdx:220-239]()

### DeviceSelect Styling

```tsx
<DeviceSelect
  classNames={{
    selectTrigger: "border-2 border-primary",
    selectContent: "shadow-xlong",
    selectItem: "font-mono text-xs",
  }}
/>
```

**Available class targets:**
- `selectTrigger`: The select trigger button
- `selectContent`: The dropdown content container
- `selectItem`: Individual device items

**Sources:** [package/src/components/elements/DeviceSelect.tsx:22-26](), [docs/content/docs/components/DeviceSelect.mdx:216-231]()

### UserAudioOutputControl Styling

```tsx
<UserAudioOutputControl
  classNames={{
    selectTrigger: "border-2",
    selectContent: "shadow-xlong",
    selectItem: "focus:bg-black focus:text-white",
  }}
/>
```

**Available class targets:**
- `selectTrigger`: The select trigger button
- `selectContent`: The dropdown content container
- `selectItem`: Individual speaker items

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:32-39](), [docs/content/docs/components/UserAudioOutputControl.mdx:228-247]()

---

## Integration Pattern

### Using with PipecatClientProvider

Connected variants require wrapping in `PipecatClientProvider`:

```tsx
import { PipecatClient } from "@pipecat-ai/client-js";
import { PipecatClientProvider } from "@pipecat-ai/client-react";
import { DeviceSelect } from "@pipecat-ai/voice-ui-kit";

const client = new PipecatClient({ transport });
await client.initDevices();

<PipecatClientProvider client={client}>
  <DeviceSelect placeholder="Choose microphone" />
</PipecatClientProvider>
```

**Sources:** [package/src/components/elements/DeviceSelect.stories.tsx:71-102]()

### Using Headless Variants

Headless variants work with any state management:

```tsx
import { DeviceSelectComponent } from "@pipecat-ai/voice-ui-kit";

const [devices, setDevices] = useState([]);
const [selected, setSelected] = useState(null);

<DeviceSelectComponent
  availableDevices={devices}
  selectedDevice={selected}
  updateDevice={(id) => {
    const device = devices.find(d => d.deviceId === id);
    setSelected(device);
  }}
/>
```

**Sources:** [docs/content/docs/components/DeviceSelect.mdx:88-110]()

---

## Type Definitions

### MediaDeviceInfo

All components work with the browser's native `MediaDeviceInfo` interface:

```typescript
interface MediaDeviceInfo {
  deviceId: string;
  groupId: string;
  kind: "audioinput" | "audiooutput" | "videoinput";
  label: string;
  toJSON(): MediaDeviceInfo;
}
```

**Sources:** [package/src/components/elements/DeviceSelect.stories.tsx:10-38]()

### OptionalMediaDeviceInfo

Used for selected device state, allowing `null` or `undefined` when no device is selected:

```typescript
type OptionalMediaDeviceInfo = MediaDeviceInfo | null | undefined;
```

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:12-14]()

---

## Accessibility

All device selection components include proper accessibility features:

- **ARIA labels**: Select and dropdown components use proper ARIA attributes
- **Keyboard navigation**: Full keyboard support for dropdown and select interactions
- **Focus management**: Proper focus trapping within dropdowns
- **Screen reader support**: Device labels are announced correctly

The components derive from Shadcn UI primitives, which provide comprehensive accessibility features:
- DeviceDropDown uses [DropdownMenu](https://ui.shadcn.com/docs/components/dropdown-menu) (based on Radix UI)
- DeviceSelect uses [Select](https://ui.shadcn.com/docs/components/select) (based on Radix UI)

**Sources:** [docs/content/docs/components/DeviceDropDown.mdx:9](), [package/src/components/elements/DeviceDropDown.tsx:2-8](), [package/src/components/elements/DeviceSelect.tsx:1-11]()

---

