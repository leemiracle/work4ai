<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · extra page UserScreenControl · fetched 2026-11-25 -->

# UserScreenControl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/DeviceDropDown.mdx](docs/content/docs/components/DeviceDropDown.mdx)
- [docs/content/docs/components/DeviceSelect.mdx](docs/content/docs/components/DeviceSelect.mdx)
- [docs/content/docs/components/UserAudioOutputControl.mdx](docs/content/docs/components/UserAudioOutputControl.mdx)
- [docs/content/docs/components/UserVideoControl.mdx](docs/content/docs/components/UserVideoControl.mdx)
- [package/src/components/elements/UserScreenControl.tsx](package/src/components/elements/UserScreenControl.tsx)
- [package/src/components/elements/UserVideoControl.tsx](package/src/components/elements/UserVideoControl.tsx)
- [package/src/components/panels/InfoPanel.tsx](package/src/components/panels/InfoPanel.tsx)
- [package/src/templates/Console/index.tsx](package/src/templates/Console/index.tsx)

</details>



The `UserScreenControl` component provides screen sharing functionality for voice AI applications. It manages screen capture state, displays optional screen share previews, and integrates with the Pipecat Client SDK to control screen sharing in real-time conversations. The component is available in both a connected variant (automatic SDK integration) and a headless variant (manual state management).

For audio device control, see [UserAudioControl](#4.3.1). For camera control, see [UserVideoControl](#4.3.2).

**Sources:** [package/src/components/elements/UserScreenControl.tsx:1-256]()

---

## Component Architecture

The `UserScreenControl` system consists of two primary components that follow the connected/headless pattern used throughout the Voice UI Kit:

```mermaid
graph TB
    subgraph "Connected Component"
        USC["UserScreenControl"]
        Hook1["usePipecatConnectionState"]
        Hook2["PipecatClientScreenShareToggle"]
    end
    
    subgraph "Headless Component"
        USCC["UserScreenComponent"]
    end
    
    subgraph "UI Elements"
        Button["Button<br/>(Toggle)"]
        Video["PipecatClientVideo<br/>(Screen Preview)"]
        Loader["LoaderCircle<br/>(Loading State)"]
    end
    
    subgraph "External SDK"
        SDK["@pipecat-ai/client-react"]
    end
    
    USC --> Hook1
    USC --> Hook2
    Hook2 --> SDK
    Hook1 --> SDK
    
    USC --> USCC
    
    USCC --> Button
    USCC --> Video
    USCC --> Loader
    
    Hook2 -.->|"isScreenShareEnabled<br/>onClick"| USCC
    Hook1 -.->|"isConnected"| USCC
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:215-254]()

### Component Variants

| Variant | Use Case | Provider Required | State Management |
|---------|----------|-------------------|------------------|
| `UserScreenControl` | Standard integration with Pipecat SDK | Yes (`PipecatClientProvider`) | Automatic via hooks |
| `UserScreenComponent` | Custom integrations, non-React frameworks | No | Manual via props |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:83-213, 215-254]()

---

## Props and Configuration

### UserScreenControlBaseProps

Base props interface shared by both component variants:

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `variant` | `ButtonVariant` | `"secondary"` | Visual style variant for the button |
| `size` | `ButtonSize` | `"md"` | Size of the control button |
| `state` | `ButtonState` | Auto-calculated | Button state (default, active, inactive) |
| `buttonProps` | `Partial<ButtonProps>` | `{}` | Additional props for the main button |
| `classNames` | `Object` | `{}` | Custom CSS classes for component parts |
| `noScreen` | `boolean` | `false` | Hide the screen preview element |
| `screenProps` | `Partial<PipecatClientVideoProps>` | `{}` | Props for the screen video element |
| `noScreenText` | `string \| null` | `"Screen sharing disabled"` | Text when screen sharing is disabled |
| `noIcon` | `boolean` | `false` | Hide the monitor icon in button |
| `activeText` | `string` | `undefined` | Text displayed when screen sharing is active |
| `inactiveText` | `string` | `undefined` | Text displayed when screen sharing is inactive |
| `children` | `React.ReactNode` | `undefined` | Custom content inside the button |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:18-64]()

### UserScreenComponentProps

Extended props for the headless component variant:

| Additional Prop | Type | Description |
|----------------|------|-------------|
| `onClick` | `() => void` | Callback when toggle button is clicked |
| `isScreenEnabled` | `boolean` | Whether screen sharing is currently enabled |
| `availableScreens` | `MediaDeviceInfo[]` | Available screen sources (currently unused) |
| `selectedScreen` | `OptionalMediaDeviceInfo` | Currently selected screen (currently unused) |
| `updateScreen` | `(deviceId: string) => void` | Callback for screen selection (currently unused) |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:66-81]()

### ClassNames Object Structure

The `classNames` prop allows granular styling control:

```typescript
classNames?: {
  container?: string;       // Main container wrapper
  screen?: string;          // Screen preview video element
  buttongroup?: string;     // Button group wrapper
  button?: string;          // Main toggle button
  screenOffContainer?: string;  // Container when screen is off
  screenOffText?: string;   // Text when screen is off
  activeText?: string;      // Text styling when active
  inactiveText?: string;    // Text styling when inactive
}
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:31-49]()

---

## Component State Flow

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connected: Connect to Pipecat
    Connected --> ScreenSharing: Click toggle
    ScreenSharing --> Connected: Click toggle / Stop sharing
    Connected --> Disconnected: Disconnect
    
    state Disconnected {
        [*] --> ButtonDisabled
        ButtonDisabled: Button disabled\nIcon: MonitorOffIcon\nScreen preview hidden
    }
    
    state Connected {
        [*] --> Inactive
        Inactive: Button enabled\nIcon: MonitorOffIcon\nScreen preview hidden\nState: inactive
    }
    
    state ScreenSharing {
        [*] --> Active
        Active: Button enabled\nIcon: MonitorIcon\nScreen preview visible\nState: active
    }
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:231-254]()

---

## Integration with Pipecat SDK

The connected `UserScreenControl` component integrates with two key SDK hooks:

### Hook Integration Pattern

```mermaid
graph LR
    USC["UserScreenControl"] --> Hook1["usePipecatConnectionState"]
    USC --> Hook2["PipecatClientScreenShareToggle"]
    
    Hook1 --> State1["isConnected"]
    
    Hook2 --> State2["isScreenShareEnabled"]
    Hook2 --> CB["onClick callback"]
    
    State1 -.->|"controls button<br/>disabled state"| Button["Button Component"]
    State2 -.->|"controls visual<br/>state"| Button
    CB -.->|"toggles screen<br/>sharing"| Button
    
    Hook2 --> Client["PipecatClient"]
    Client --> WebRTC["WebRTC Transport"]
    WebRTC --> Backend["Pipecat Backend"]
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:231-254]()

### SDK Hook Details

| Hook | Source | Purpose | Returns |
|------|--------|---------|---------|
| `usePipecatConnectionState` | `@/hooks` | Check connection status | `{ isConnected: boolean }` |
| `PipecatClientScreenShareToggle` | `@pipecat-ai/client-react` | Manage screen sharing state | Render props: `{ isScreenShareEnabled, onClick }` |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:9, 13-14, 231-254]()

### Screen Video Display

The component uses `PipecatClientVideo` to display the screen share preview:

```typescript
<PipecatClientVideo
  className="rounded-md w-full h-full object-cover aspect-video"
  participant="local"
  trackType="screenVideo"
  {...screenProps}
/>
```

Key configuration:
- `participant="local"` - Displays the local user's screen
- `trackType="screenVideo"` - Specifies screen sharing track (vs. camera)
- Conditional rendering based on `isScreenEnabled`

**Sources:** [package/src/components/elements/UserScreenControl.tsx:164-175]()

---

## Usage in Templates

### ConsoleTemplate Integration

The component is used in the `ConsoleTemplate` with conditional rendering:

```mermaid
graph TB
    CT["ConsoleTemplate"] --> Props["noScreenControl prop"]
    Props --> Condition{noScreenControl?}
    
    Condition -->|false| InfoPanel["InfoPanel Component"]
    Condition -->|true| Skip["Component not rendered"]
    
    InfoPanel --> Collapsed{Panel Collapsed?}
    
    Collapsed -->|yes| Popover["Popover Menu"]
    Collapsed -->|no| Panel["Panel Content"]
    
    Popover --> USC1["UserScreenControl"]
    Panel --> USC2["UserScreenControl"]
```

**Template Props:**
- `noScreenControl?: boolean` - Disables screen control entirely (line 69-70)

**Usage Locations:**
1. Collapsed info panel popover - [package/src/templates/Console/index.tsx:470]()
2. Expanded info panel section - [package/src/templates/Console/index.tsx:496, 549-550, 560]()

**Sources:** [package/src/templates/Console/index.tsx:57, 69-70, 234, 291, 470, 496, 549-550, 560]()

### InfoPanel Integration

The `InfoPanel` component aggregates screen control with other device controls:

```typescript
{!noScreenControl && <UserScreenControl />}
```

Rendered in the "Devices" section alongside:
- `UserAudioControl` (if not disabled)
- `UserVideoControl` (if not disabled)

**Sources:** [package/src/components/panels/InfoPanel.tsx:4, 19, 29, 33, 60]()

---

## Visual States and Behavior

### Button Content Logic

The component determines button content based on multiple factors:

```mermaid
graph TD
    Start["Render Button Content"] --> Loading{isLoading?}
    
    Loading -->|yes| ShowLoader["Show LoaderCircle"]
    Loading -->|no| CheckEnabled{isScreenEnabled?}
    
    CheckEnabled -->|yes| ShowActive["Icon: MonitorIcon<br/>State: active<br/>Text: activeText (if set)"]
    CheckEnabled -->|no| ShowInactive["Icon: MonitorOffIcon<br/>State: inactive<br/>Text: inactiveText (if set)"]
    
    ShowActive --> AddChildren["+ children prop"]
    ShowInactive --> AddChildren
    ShowLoader --> End
    AddChildren --> End
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:118-150]()

### Container Layout

The component uses conditional layout based on the `noScreen` prop:

| Condition | Layout | Button Position |
|-----------|--------|-----------------|
| `noScreen=false` | Aspect ratio container with preview | Absolute positioned (bottom-left) |
| `noScreen=true` | Inline container | Relative positioned (full width) |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:153-211]()

### Button States

| State | Visual | Condition |
|-------|--------|-----------|
| `disabled` | Grayed out | `!isConnected` (SDK not connected) |
| `inactive` | MonitorOffIcon | Screen sharing disabled |
| `active` | MonitorIcon, active styling | Screen sharing enabled |
| `loading` | LoaderCircle animation | Transport initializing |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:116-117, 191-207, 245-248]()

---

## Comparison with UserVideoControl

Both components share similar architecture but differ in key aspects:

| Feature | UserScreenControl | UserVideoControl |
|---------|------------------|------------------|
| Device picker | ❌ No (browser handles selection) | ✅ Yes (dropdown for camera selection) |
| Preview display | `PipecatClientVideo` with `trackType="screenVideo"` | `PipecatClientVideo` with default track |
| SDK hook | `PipecatClientScreenShareToggle` | `PipecatClientCamToggle` |
| Device list | Not applicable | `usePipecatClientMediaDevices` |
| Button group | Single button | Button + dropdown (when device picker enabled) |

**Sources:** 
- [package/src/components/elements/UserScreenControl.tsx:1-256]()
- [package/src/components/elements/UserVideoControl.tsx:1-335]()

---

## Headless Component Example

The `UserScreenComponent` enables custom state management:

```typescript
// External state management example
const [isSharing, setIsSharing] = useState(false);

<UserScreenComponent
  isScreenEnabled={isSharing}
  onClick={() => setIsSharing(!isSharing)}
  variant="outline"
  size="lg"
  activeText="Screen sharing active"
  inactiveText="Start sharing"
  noScreen={false}
/>
```

This pattern allows:
- Integration with non-React state systems
- Custom business logic before toggling
- Fine-grained control over component behavior
- Use outside of `PipecatClientProvider` context

**Sources:** [package/src/components/elements/UserScreenControl.tsx:83-213]()

---

## Component Dependencies

```mermaid
graph TB
    USC["UserScreenControl.tsx"] --> Button["@/components/ui/button"]
    USC --> Variants["@/components/ui/buttonVariants"]
    USC --> Hook1["@/hooks<br/>usePipecatConnectionState"]
    USC --> Utils["@/lib/utils<br/>cn()"]
    USC --> SDK1["@pipecat-ai/client-react<br/>PipecatClientScreenShareToggle"]
    USC --> SDK2["@pipecat-ai/client-react<br/>PipecatClientVideo"]
    USC --> SDK3["@pipecat-ai/client-react<br/>OptionalMediaDeviceInfo"]
    USC --> Icons["lucide-react<br/>MonitorIcon, MonitorOffIcon,<br/>LoaderCircle"]
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:1-16]()

---

