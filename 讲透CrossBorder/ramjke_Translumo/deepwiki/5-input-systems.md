<!-- source: DeepWiki mcp.deepwiki.com · repo ramjke/Translumo · page 5 Input Systems · fetched 2026-11-17 -->

# Input Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/AssemblyInfo.cs](src/Translumo/AssemblyInfo.cs)
- [src/Translumo/HotKeys/HotKey.cs](src/Translumo/HotKeys/HotKey.cs)
- [src/Translumo/HotKeys/HotKeysConfiguration.cs](src/Translumo/HotKeys/HotKeysConfiguration.cs)
- [src/Translumo/HotKeys/HotKeysServiceManager.cs](src/Translumo/HotKeys/HotKeysServiceManager.cs)
- [src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs](src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs)
- [src/Translumo/MVVM/Views/ChatWindowView.xaml.cs](src/Translumo/MVVM/Views/ChatWindowView.xaml.cs)
- [src/Translumo/Utils/UIElementExtensions.cs](src/Translumo/Utils/UIElementExtensions.cs)

</details>



This document covers Translumo's comprehensive input handling system, which provides multiple ways for users to control the application through keyboard shortcuts, gamepad inputs, and mouse interactions. The input system enables global hotkeys for translation control, gamepad support for accessibility, and mouse-based window management.

For information about UI components that display input configurations, see [Settings and Configuration UI](#4.2). For details about the hotkey-specific settings interface, see [Hotkey System](#5.1).

## System Overview

Translumo's input system consists of three primary components working together to provide flexible user control:

```mermaid
graph TB
    subgraph "Input Sources"
        KB["Keyboard Input<br/>Global Hotkeys"]
        GP["Gamepad Input<br/>XInput Controllers"]
        MS["Mouse Input<br/>Window Interactions"]
    end
    
    subgraph "Input Management"
        HKSM["HotKeysServiceManager<br/>Central Coordinator"]
        CIP["IControllerInputProvider<br/>Gamepad Abstraction"]
        UIExt["UIElementExtensions<br/>Controller Integration"]
    end
    
    subgraph "Configuration"
        HKC["HotKeysConfiguration<br/>Key Mappings"]
        HKSVM["HotkeysSettingsViewModel<br/>UI Management"]
    end
    
    subgraph "Application Actions"
        CW["Chat Window<br/>Show/Hide/Drag"]
        SA["Selection Area<br/>Define/Show"]
        TS["Translation State<br/>Start/Stop"]
        SET["Settings<br/>Open/Close"]
        WS["Window Style<br/>Change"]
    end
    
    KB --> HKSM
    GP --> CIP
    CIP --> HKSM
    MS --> CW
    
    HKSM --> HKC
    HKSM --> CW
    HKSM --> SA
    HKSM --> TS
    HKSM --> SET
    HKSM --> WS
    
    HKC --> HKSVM
    CIP --> UIExt
    
    style HKSM fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style HKC fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:11-252](), [src/Translumo/HotKeys/HotKeysConfiguration.cs:7-172](), [src/Translumo/Utils/UIElementExtensions.cs:13-87]()

## Hotkey System Architecture

The hotkey system provides global keyboard shortcuts that work system-wide, even when Translumo is not the active application. It uses Windows API functions to register global hotkeys and handle their events.

```mermaid
graph TB
    subgraph "Hotkey Registration"
        HK["HotKey Class<br/>Individual Hotkey"]
        RegAPI["Windows API<br/>RegisterHotKey"]
        UnregAPI["Windows API<br/>UnregisterHotKey"]
        CD["ComponentDispatcher<br/>Message Handler"]
    end
    
    subgraph "Hotkey Management"
        HKSM["HotKeysServiceManager<br/>Coordinator"]
        RegHK["_registeredHotKeys<br/>Dictionary<string, HotKey>"]
        RegGHK["_registeredGamepadHotKeys<br/>Dictionary<string, GamepadHotKey>"]
    end
    
    subgraph "Event Handling"
        EVT1["SelectAreaKeyPressed"]
        EVT2["ChatVisibilityKeyPressed"]
        EVT3["TranslationStateKeyPressed"]
        EVT4["SettingVisibilityKeyPressed"]
        EVT5["ShowSelectionAreaKeyPressed"]
        EVT6["OnceTranslateKeyPressed"]
        EVT7["WindowStyleChangeKeyPressed"]
    end
    
    subgraph "Action Callbacks"
        CB1["OnSelectAreaPressed"]
        CB2["OnChatVisibilityPressed"]
        CB3["OnTranslationStatePressed"]
        CB4["OnSettingVisibilityPressed"]
        CB5["OnShowSelectionAreaPressed"]
        CB6["OnOnceTranslatePressed"]
        CB7["OnWindowStyleChangePressed"]
    end
    
    HKSM --> RegHK
    HKSM --> RegGHK
    RegHK --> HK
    HK --> RegAPI
    HK --> CD
    
    CD --> CB1
    CD --> CB2
    CD --> CB3
    CD --> CB4
    CD --> CB5
    CD --> CB6
    CD --> CB7
    
    CB1 --> EVT1
    CB2 --> EVT2
    CB3 --> EVT3
    CB4 --> EVT4
    CB5 --> EVT5
    CB6 --> EVT6
    CB7 --> EVT7
    
    style HKSM fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style HK fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
```

**Sources:** [src/Translumo/HotKeys/HotKey.cs:10-179](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:203-250]()

### Key Hotkey Actions

The system supports seven primary hotkey actions, each mapped to both keyboard and gamepad inputs:

| Action | Default Keyboard | Purpose |
|--------|------------------|---------|
| `SelectAreaKey` | Alt+Q | Select screen area for translation |
| `ChatVisibilityKey` | Alt+T | Toggle chat window visibility |
| `TranslationStateKey` | ~ (Tilde) | Start/stop translation mode |
| `SettingVisibilityKey` | Alt+G | Open/close settings window |
| `ShowSelectionAreaKey` | Alt+Y | Highlight current selection area |
| `OnceTranslateKey` | Shift+F | Perform single translation |
| `WindowStyleChangeKey` | Ctrl+T | Change chat window style |

**Sources:** [src/Translumo/HotKeys/HotKeysConfiguration.cs:9-26]()

## Gamepad Support

Translumo includes comprehensive gamepad support through XInput, allowing users to control the application using Xbox-compatible controllers. This system runs parallel to keyboard hotkeys and provides the same functionality.

```mermaid
graph TB
    subgraph "Gamepad Input Layer"
        XInput["XInput API<br/>Controller Detection"]
        CIP["IControllerInputProvider<br/>Input Abstraction"]
        CS["IControllerService<br/>State Management"]
    end
    
    subgraph "Gamepad Hotkey System"
        GHK["GamepadHotKey<br/>Individual Mapping"]
        GHKI["GamepadHotKeyInfo<br/>Configuration Data"]
        GKC["GamepadKeyCode<br/>Button Enumeration"]
    end
    
    subgraph "Integration with Keyboard"
        HKSM["HotKeysServiceManager<br/>Unified Management"]
        Assoc["Key Association<br/>Keyboard ↔ Gamepad"]
        Suspend["Suspension Logic<br/>Prevent Conflicts"]
    end
    
    subgraph "UI Integration"
        UIExt["UIElementExtensions<br/>Controller Events"]
        Sub["SubscribeControllerKeyDown"]
        Unsub["UnsubscribeControllerKeyDown"]
    end
    
    XInput --> CIP
    CIP --> CS
    CIP --> GHK
    GHK --> GHKI
    GHKI --> GKC
    
    CIP --> HKSM
    HKSM --> Assoc
    Assoc --> Suspend
    
    CIP --> UIExt
    UIExt --> Sub
    UIExt --> Unsub
    
    style CIP fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style HKSM fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:24-55](), [src/Translumo/Utils/UIElementExtensions.cs:24-86]()

### Gamepad-Keyboard Coordination

The system implements intelligent coordination between gamepad and keyboard inputs to prevent conflicts:

- When a gamepad button is assigned to an action, the corresponding keyboard hotkey is automatically suspended
- Each keyboard action has an associated gamepad action through the `_keyNamesLink` mapping
- The `SuspendAssociativeHotKey` method [src/Translumo/HotKeys/HotKeysServiceManager.cs:142-154]() ensures only one input method is active per action

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:36-45](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:156-166]()

## Mouse Interactions

Mouse input primarily handles window management and UI interactions within Translumo's interface.

### Window Dragging

The chat window supports mouse-based dragging functionality:

```csharp
private void rtbChat_MouseDown(object sender, MouseButtonEventArgs e)
{
    if (e.ChangedButton == MouseButton.Left)
    {
        this.DragMove();
    }
}
```

This allows users to reposition the chat window by clicking and dragging anywhere on the text area.

**Sources:** [src/Translumo/MVVM/Views/ChatWindowView.xaml.cs:65-71]()

### Window Activation Behavior

The chat window implements always-on-top behavior with specific activation handling:

```csharp
private void Window_Activated(object sender, EventArgs e)
{
    this.Topmost = true;
}

private void Window_Deactivated(object sender, EventArgs e)
{
    this.Topmost = true;
    this.Activate();
}
```

**Sources:** [src/Translumo/MVVM/Views/ChatWindowView.xaml.cs:73-82]()

## Configuration Management

The input configuration system provides persistent storage and runtime management of all input mappings through a centralized configuration model.

```mermaid
graph TB
    subgraph "Configuration Data Model"
        HKC["HotKeysConfiguration<br/>Main Config Class"]
        HKI["HotKeyInfo<br/>Keyboard Mapping"]
        GHKI["GamepadHotKeyInfo<br/>Gamepad Mapping"]
        KM["KeyModifier<br/>Modifier Flags"]
        GKC["GamepadKeyCode<br/>Button Enumeration"]
    end
    
    subgraph "Default Values"
        Def["HotKeysConfiguration.Default<br/>Factory Method"]
        DefKB["Default Keyboard<br/>Mappings"]
        DefGP["Default Gamepad<br/>None Assignments"]
    end
    
    subgraph "Runtime Management"
        HKSVM["HotkeysSettingsViewModel<br/>UI Controller"]
        HKM["HotKeyModel<br/>UI Data Model"]
        PropChange["PropertyChanged<br/>Event Handling"]
    end
    
    subgraph "Persistence"
        Save["Configuration Save"]
        Load["Configuration Load"]
        Bind["Property Binding"]
    end
    
    HKC --> HKI
    HKC --> GHKI
    HKI --> KM
    GHKI --> GKC
    
    Def --> DefKB
    Def --> DefGP
    
    HKSVM --> HKM
    HKM --> PropChange
    PropChange --> HKC
    
    HKC --> Save
    Load --> HKC
    HKC --> Bind
    
    style HKC fill:#f3e5f5,stroke:#4a148c,stroke-width:3px
    style HKSVM fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

**Sources:** [src/Translumo/HotKeys/HotKeysConfiguration.cs:7-172](), [src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs:15-135]()

### Configuration Structure

The `HotKeysConfiguration` class maintains parallel sets of properties for keyboard and gamepad inputs:

| Keyboard Property | Gamepad Property | Function |
|------------------|------------------|----------|
| `ChatVisibilityKey` | `ChatVisibilityGamepadKey` | Toggle chat window |
| `SelectAreaKey` | `SelectAreaGamepadKey` | Select translation area |
| `TranslationStateKey` | `TranslationStateGamepadKey` | Start/stop translation |
| `SettingVisibilityKey` | `SettingVisibilityGamepadKey` | Open settings |
| `ShowSelectionAreaKey` | `ShowSelectionAreaGamepadKey` | Show selection area |
| `OnceTranslateKey` | `OnceTranslateGamepadKey` | Single translation |
| `WindowStyleChangeKey` | `WindowStyleChangeGamepadKey` | Change window style |

**Sources:** [src/Translumo/HotKeys/HotKeysConfiguration.cs:28-154]()

## Input Event Flow

The complete flow from input detection to application action follows this pattern:

```mermaid
sequenceDiagram
    participant U as "User Input"
    participant API as "Windows API"
    participant HK as "HotKey Class"
    participant CD as "ComponentDispatcher"
    participant HKSM as "HotKeysServiceManager"
    participant App as "Application"
    
    U->>API: Press Global Hotkey
    API->>CD: WM_HOTKEY Message
    CD->>HK: ComponentDispatcherThreadFilterMessage
    HK->>HK: Lookup Action by ID
    HK->>HKSM: Execute Callback
    HKSM->>HKSM: Fire Specific Event
    HKSM->>App: Event Handler Invoked
    App->>App: Perform Action
```

**Sources:** [src/Translumo/HotKeys/HotKey.cs:105-123](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:168-201]()

The system ensures reliable input handling through:

1. **Global Registration**: Hotkeys work system-wide using Windows API
2. **Event Delegation**: Message handling through `ComponentDispatcher`
3. **Action Mapping**: Direct callback invocation for each hotkey
4. **Conflict Resolution**: Automatic suspension of conflicting inputs
5. **Configuration Persistence**: Settings survive application restarts

**Sources:** [src/Translumo/HotKeys/HotKey.cs:53-81](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:119-140]()

---

