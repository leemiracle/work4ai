<!-- source: DeepWiki mcp.deepwiki.com · repo ramjke/Translumo · page 4 User Interface Components · fetched 2026-11-17 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml](src/Translumo/MVVM/Views/AppearanceSettingsView.xaml)
- [src/Translumo/MVVM/Views/ChatWindowView.xaml](src/Translumo/MVVM/Views/ChatWindowView.xaml)
- [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml](src/Translumo/MVVM/Views/LanguagesSettingsView.xaml)
- [src/Translumo/OverlayWindow.xaml](src/Translumo/OverlayWindow.xaml)

</details>



This document provides detailed documentation of the individual UI components, windows, and user interaction elements that comprise the Translumo user interface. It covers the XAML structure, data binding patterns, and interaction behaviors of the core UI components.

For information about the overall UI architecture and MVVM pattern, see [User Interface Architecture](#2.3). For specific implementation details of individual windows, see [Chat Window and Translation Display](#4.1), [Settings and Configuration UI](#4.2), and [Selection Area Window](#4.3).

## Component Architecture Overview

Translumo's UI is built using WPF with a clear separation between view components (XAML) and their corresponding ViewModels. The main UI components are organized as either Windows or UserControls, each serving specific functional roles in the application.

```mermaid
graph TB
    subgraph "Main Application Windows"
        CWV["ChatWindowView.xaml<br/>Main Translation Display"]
        OW["OverlayWindow.xaml<br/>Transparent Selection Overlay"]
        MW["MainWindow<br/>Hidden Application Shell"]
    end
    
    subgraph "Settings UserControls"
        LSV["LanguagesSettingsView.xaml<br/>Language & Translation Config"]
        ASV["AppearanceSettingsView.xaml<br/>Visual Customization"]
        OSV["Other Settings Views<br/>Additional Configurations"]
    end
    
    subgraph "Custom Controls"
        TC["TrayControl<br/>System Tray Integration"]
        PEL["ProxyEditList<br/>Proxy Management"]
        CSC["ColorSelectionControl<br/>Color Picker"]
    end
    
    subgraph "ViewModels"
        CWVM["ChatWindowViewModel"]
        LSVM["LanguagesSettingsViewModel"]
        ASVM["AppearanceSettingsViewModel"]
    end
    
    CWV --> CWVM
    LSV --> LSVM
    ASV --> ASVM
    
    CWV --> TC
    LSV --> PEL
    ASV --> CSC
    
    MW --> CWV
    MW --> OW
```

Sources: [src/Translumo/MVVM/Views/ChatWindowView.xaml:1-74](), [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:1-140](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:1-192](), [src/Translumo/OverlayWindow.xaml:1-15]()

## Settings Components

### LanguagesSettingsView

The `LanguagesSettingsView` is a UserControl that provides comprehensive language and translation configuration options. It uses a two-column layout with the main settings on the left and conditional proxy settings on the right.

#### Data Binding Structure

```mermaid
graph LR
    subgraph "ViewModel Properties"
        AL["AvailableLanguages"]
        ATL["AvailableTranslationLanguages"]
        TFL["TranslateFromLang"]
        TTL["TranslateToLang"]
        TS["TtsSystem"]
        PC["ProxyCollection"]
    end
    
    subgraph "XAML Controls"
        CB1["Source Language ComboBox"]
        CB2["Target Language ComboBox"]
        CB3["Translator ComboBox"]
        CB4["TTS System ComboBox"]
        PEL["ProxyEditList Control"]
    end
    
    AL --> CB1
    ATL --> CB2
    TFL --> CB1
    TTL --> CB2
    TS --> CB4
    PC --> PEL
```

The view includes several key functional areas:

- **Language Selection**: Source and target language ComboBoxes bound to `AvailableLanguages` and `AvailableTranslationLanguages` collections [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:48-72]()
- **Service Configuration**: Translator and TTS system selection using ObjectDataProvider for enum binding [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:75-98]()
- **Proxy Management**: Expandable proxy settings with custom ProxyEditList control [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:122-138]()

### AppearanceSettingsView

The `AppearanceSettingsView` provides visual customization options using a grid-based layout with dynamic color previews and real-time configuration updates.

#### Component Layout Structure

```mermaid
graph TB
    subgraph "Color Controls"
        BWC["Background Color Button<br/>colorBrushWindow"]
        FCC["Font Color Button<br/>colorBrushFont"]
        CSC["ColorSelectionControl<br/>Color Picker Panel"]
    end
    
    subgraph "Typography Controls"
        FSS["FontSize OversizedNumberSpinner"]
        LSS["LineSpacing OversizedNumberSpinner"]
        TAC["TextAlignment ComboBox"]
        BTB["Bold ToggleButton"]
    end
    
    subgraph "Behavior Controls"
        ACT["AutoClearTexts ToggleButton"]
        EFC["ExcludeFromCapture ToggleButton"]
        KFT["KeepFormatting ToggleButton"]
        BOS["BackgroundOpacity Slider"]
    end
    
    BWC --> CSC
    FCC --> CSC
    ACT --> LSS
```

Key features include:

- **Dynamic Color Binding**: Color buttons use SolidColorBrush resources bound to ViewModel color properties [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:17-18]()
- **Conditional Visibility**: Auto-clear timing controls appear only when auto-clear is enabled [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:162-174]()
- **Real-time Preview**: Test button allows immediate preview of appearance changes [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:139-144]()

Sources: [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:14-140](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:16-192]()

## Main Display Components

### ChatWindowView

The `ChatWindowView` is the primary application window that displays translation results and provides system tray integration. It uses a transparent, borderless window design with dynamic styling.

#### Window Configuration

```mermaid
graph TB
    subgraph "Window Properties"
        AT["AllowsTransparency=True"]
        WS["WindowStyle=None"]
        ST["ShowInTaskbar=False"]
        RM["ResizeMode=CanResizeWithGrip"]
    end
    
    subgraph "Content Structure"
        TC["TrayControl<br/>System Tray Integration"]
        RTB["RichTextBox<br/>Translation Display"]
        TB["TextBlock<br/>Font Style Templates"]
    end
    
    subgraph "Dynamic Styling"
        BC["Background Color Binding"]
        BO["Background Opacity Binding"]
        FC["Font Color Binding"]
        FS["Font Size Binding"]
    end
    
    AT --> TC
    AT --> RTB
    BC --> RTB
    BO --> RTB
    FC --> TB
    FS --> TB
```

The window implements several sophisticated features:

- **Transparency and Overlay**: Fully transparent window with dynamic opacity control [src/Translumo/MVVM/Views/ChatWindowView.xaml:17-32]()
- **Font Template System**: Hidden TextBlock containing styled Run elements for font inheritance [src/Translumo/MVVM/Views/ChatWindowView.xaml:53-72]()
- **Event-driven Visibility**: Window visibility controlled through ViewModel binding with activation/deactivation events [src/Translumo/MVVM/Views/ChatWindowView.xaml:16-24]()

### OverlayWindow

The `OverlayWindow` provides a minimal transparent overlay for screen area selection operations.

```mermaid
graph LR
    subgraph "OverlayWindow Properties"
        BG["Background=Transparent"]
        AT["AllowsTransparency=True"]
        WS["WindowStyle=None"]
        ST["ShowInTaskbar=False"]
    end
    
    subgraph "Functionality"
        SA["Screen Area Selection"]
        UI["User Interaction Capture"]
        TR["Transparent Rendering"]
    end
    
    BG --> TR
    AT --> TR
    WS --> SA
    ST --> UI
```

This window serves as a foundation for selection area functionality with minimal overhead [src/Translumo/OverlayWindow.xaml:1-15]().

Sources: [src/Translumo/MVVM/Views/ChatWindowView.xaml:1-74](), [src/Translumo/OverlayWindow.xaml:1-15]()

## Data Binding Patterns

### Resource and Converter Usage

Translumo's UI components use several common patterns for data binding and resource management:

| Component | Converter Type | Purpose |
|-----------|---------------|---------|
| ChatWindowView | `BoldFontConverter` | Convert boolean to FontWeight |
| AppearanceSettingsView | `SliderPercentValueConverter` | Convert opacity values for slider |
| All Views | `BooleanToVisibilityConverter` | Control element visibility |

### Dynamic Resource Binding

```mermaid
graph LR
    subgraph "Resource Binding Pattern"
        VM["ViewModel Property"]
        SB["SolidColorBrush Resource"]
        UI["UI Element"]
        UPD["UI Updates"]
    end
    
    VM --> SB
    SB --> UI
    VM --> UPD
    UPD --> UI
    
    subgraph "Example: Color Binding"
        BGC["Model.BackgroundColor"]
        CBW["colorBrushWindow"]
        BTN["Color Button Background"]
    end
    
    BGC --> CBW
    CBW --> BTN
```

The color binding system demonstrates this pattern where ViewModel color properties are bound to SolidColorBrush resources, which then style UI elements [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:17-18]().

### Command Binding Architecture

```mermaid
graph TB
    subgraph "Command Patterns"
        CC["Color Change Commands"]
        PC["Proxy Commands"]
        TC["Test Commands"]
        SC["Settings Commands"]
    end
    
    subgraph "UI Triggers"
        CB["Color Buttons"]
        PB["Proxy Buttons"]
        TB["Test Button"]
        SB["Settings Buttons"]
    end
    
    subgraph "ViewModel Handlers"
        CCH["ChangeBackColorClickedCommand"]
        PAC["ProxyItemAddCommand"]
        STC["SendTestTextCommand"]
        PSC["ProxySettingsClickedCommand"]
    end
    
    CB --> CCH
    PB --> PAC
    TB --> STC
    SB --> PSC
```

Commands are bound directly to UI elements with parameter passing for context-sensitive operations [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:57-73]().

Sources: [src/Translumo/MVVM/Views/ChatWindowView.xaml:27-36](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:17-21](), [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:113-118]()

## Component Interaction Patterns

### Conditional UI Display

The UI components implement sophisticated conditional visibility patterns based on ViewModel state:

```mermaid
stateDiagram-v2
    [*] --> Collapsed
    Collapsed --> Visible : Property=True
    Visible --> Collapsed : Property=False
    
    state Visible {
        [*] --> FullPanel
        FullPanel --> ConditionalElements : SubProperty=True
        ConditionalElements --> FullPanel : SubProperty=False
    }
```

Examples include:
- Proxy settings panel visibility based on `ProxySettingsIsOpened` [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:125-126]()
- Auto-clear timing controls based on `AutoClearTexts` setting [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:166]()
- Color picker panel based on `ColorPickerIsOpened` [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:180]()

### Event Handling Integration

The UI components integrate multiple event handling patterns:

```mermaid
graph TB
    subgraph "Event Sources"
        WE["Window Events<br/>Activated/Deactivated"]
        BE["Button Events<br/>Click Handlers"]
        IE["Interaction Events<br/>Mouse/Focus"]
    end
    
    subgraph "Event Handlers"
        WEH["Window Event Handlers"]
        CEH["Command Event Handlers"]
        BEH["Behavior Event Handlers"]
    end
    
    subgraph "Response Actions"
        VC["Visibility Changes"]
        SC["State Changes"]
        UC["UI Updates"]
    end
    
    WE --> WEH
    BE --> CEH
    IE --> BEH
    
    WEH --> VC
    CEH --> SC
    BEH --> UC
```

The ChatWindowView demonstrates this with window activation events, mouse events, and command bindings working together [src/Translumo/MVVM/Views/ChatWindowView.xaml:16-50]().

Sources: [src/Translumo/MVVM/Views/ChatWindowView.xaml:34-50](), [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:125-138](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:176-190]()

---

