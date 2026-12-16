<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/pulseview · page 8 User Interface Components · fetched 2026-11-16 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/binding/binding.cpp](pv/binding/binding.cpp)
- [pv/binding/binding.hpp](pv/binding/binding.hpp)
- [pv/binding/decoder.cpp](pv/binding/decoder.cpp)
- [pv/binding/decoder.hpp](pv/binding/decoder.hpp)
- [pv/binding/device.cpp](pv/binding/device.cpp)
- [pv/binding/device.hpp](pv/binding/device.hpp)
- [pv/binding/inputoutput.cpp](pv/binding/inputoutput.cpp)
- [pv/binding/inputoutput.hpp](pv/binding/inputoutput.hpp)
- [pv/mainwindow.cpp](pv/mainwindow.cpp)
- [pv/mainwindow.hpp](pv/mainwindow.hpp)
- [pv/popups/channels.cpp](pv/popups/channels.cpp)
- [pv/popups/channels.hpp](pv/popups/channels.hpp)
- [pv/popups/deviceoptions.hpp](pv/popups/deviceoptions.hpp)
- [pv/session.cpp](pv/session.cpp)
- [pv/session.hpp](pv/session.hpp)
- [pv/storesession.cpp](pv/storesession.cpp)
- [pv/toolbars/mainbar.cpp](pv/toolbars/mainbar.cpp)
- [pv/toolbars/mainbar.hpp](pv/toolbars/mainbar.hpp)
- [test/data/analogsegment.cpp](test/data/analogsegment.cpp)
- [test/data/logicsegment.cpp](test/data/logicsegment.cpp)

</details>



## Purpose and Scope

This document describes the various user interface elements in PulseView, including toolbars, dialogs, popups, and interactive controls. It covers the main window structure, toolbar components, configuration dialogs, and the property binding system that connects UI widgets to backend configuration options.

For information about the main window's session management capabilities, see [MainWindow and Session Management](#4.1). For details about view components like TraceView and DecodeTrace, see [Visualization System](#7).

## UI Architecture Overview

PulseView's UI follows a hierarchical structure where the `MainWindow` contains multiple sessions in tabs, each with its own toolbar and dockable views. The following diagram shows the component hierarchy:

**Overall UI Component Hierarchy**

```mermaid
graph TD
    MW["MainWindow<br/>(QMainWindow)"]
    TabWidget["session_selector_<br/>(QTabWidget)"]
    StaticWidgets["Static Widgets"]
    NewSessionBtn["new_session_button_"]
    RunStopBtn["run_stop_button_"]
    SettingsBtn["settings_button_"]
    
    SessionWindow["Session QMainWindow<br/>(per session)"]
    MainBarWidget["MainBar Toolbar"]
    ViewDock["View Dock<br/>(QDockWidget)"]
    SubWindowDock["Sub-Window Dock<br/>(QDockWidget)"]
    
    TraceViewContent["TraceView<br/>(ViewBase)"]
    DecoderSelectorContent["DecoderSelector<br/>(SubWindowBase)"]
    
    DeviceSelector["device_selector_<br/>(DeviceToolButton)"]
    ConfigureBtn["configure_button_<br/>(PopupToolButton)"]
    ChannelsBtn["channels_button_<br/>(PopupToolButton)"]
    SampleWidgets["Sample Rate/Count<br/>Widgets"]
    
    DeviceOptionsPopup["DeviceOptions Popup"]
    ChannelsPopup["Channels Popup"]
    
    MW --> TabWidget
    MW --> StaticWidgets
    StaticWidgets --> NewSessionBtn
    StaticWidgets --> RunStopBtn
    StaticWidgets --> SettingsBtn
    
    TabWidget --> SessionWindow
    SessionWindow --> MainBarWidget
    SessionWindow --> ViewDock
    SessionWindow --> SubWindowDock
    
    ViewDock --> TraceViewContent
    SubWindowDock --> DecoderSelectorContent
    
    MainBarWidget --> DeviceSelector
    MainBarWidget --> ConfigureBtn
    MainBarWidget --> ChannelsBtn
    MainBarWidget --> SampleWidgets
    
    ConfigureBtn -.-> DeviceOptionsPopup
    ChannelsBtn -.-> ChannelsPopup
```

Sources: [pv/mainwindow.hpp:67-180](), [pv/mainwindow.cpp:72-84](), [pv/mainwindow.cpp:491-580](), [pv/toolbars/mainbar.hpp:66-191](), [pv/toolbars/mainbar.cpp:91-296]()

## Main Window Structure

The `MainWindow` class serves as the top-level application window and manages multiple sessions through a tab-based interface.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `session_selector_` | `QTabWidget` | Tab widget containing all open sessions |
| `session_windows_` | `map<shared_ptr<Session>, QMainWindow*>` | Maps each session to its window |
| `view_docks_` | `map<QDockWidget*, shared_ptr<ViewBase>>` | Maps dock widgets to their views |
| `sub_windows_` | `map<QDockWidget*, shared_ptr<SubWindowBase>>` | Maps dock widgets to sub-windows |
| `new_session_button_` | `QToolButton*` | Button to create new sessions |
| `run_stop_button_` | `QToolButton*` | Button to start/stop acquisition |
| `settings_button_` | `QToolButton*` | Button to open settings dialog |

Sources: [pv/mainwindow.hpp:154-171](), [pv/mainwindow.cpp:72-84]()

### Static Tab Widget

The static tab widget sits in the corner of the tab bar and contains global controls that affect all sessions:

**Static Tab Widget Layout**

```mermaid
graph LR
    StaticWidget["static_tab_widget_<br/>(QWidget)"]
    Layout["QHBoxLayout"]
    NewSession["new_session_button_<br/>Create New Session"]
    Sep1["QFrame Separator"]
    RunStop["run_stop_button_<br/>Start/Stop Acquisition"]
    Sep2["QFrame Separator"]
    Settings["settings_button_<br/>Open Settings"]
    
    StaticWidget --> Layout
    Layout --> NewSession
    Layout --> Sep1
    Layout --> RunStop
    Layout --> Sep2
    Layout --> Settings
```

Sources: [pv/mainwindow.cpp:516-552]()

### Global Keyboard Shortcuts

The main window defines several global keyboard shortcuts that affect the active view:

| Shortcut | Action | Handler Method |
|----------|--------|----------------|
| `S` | Toggle sticky scrolling | `on_view_sticky_scrolling_shortcut()` |
| `.` (period) | Toggle sampling points display | `on_view_show_sampling_points_shortcut()` |
| `G` | Toggle analog minor grid | `on_view_show_analog_minor_grid_shortcut()` |
| `B` | Toggle colored background | `on_view_colored_bg_shortcut()` |
| `Space` | Start/stop acquisition | Triggers `run_stop_button_` click |
| `Ctrl+Q` | Close application | `close()` |
| `Ctrl+W` | Close current tab | `on_close_current_tab()` |

Sources: [pv/mainwindow.cpp:503-562]()

### Run/Stop Button State Management

The `run_stop_button_` changes its appearance based on the current capture state:

**Capture State and Button State**

```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> AwaitingTrigger: start_capture()
    Stopped --> Running: start_capture() (file device)
    AwaitingTrigger --> Running: trigger received
    AwaitingTrigger --> Stopped: stop_capture()
    Running --> Stopped: stop_capture()
    
    note right of Stopped
        Icon: icon_grey_
        Text: "Run" or "Reload"
        (file devices)
    end note
    
    note right of AwaitingTrigger
        Icon: icon_red_
        Text: "Stop"
    end note
    
    note right of Running
        Icon: icon_green_
        Text: "Stop"
    end note
```

Sources: [pv/mainwindow.cpp:582-599](), [pv/mainwindow.hpp:169-171]()

## MainBar Toolbar

The `MainBar` class extends `StandardBar` and provides the primary toolbar for each session. It contains controls for device selection, file operations, configuration, and data acquisition.

### MainBar Component Layout

**MainBar Toolbar Organization**

```mermaid
graph LR
    subgraph "File Operations"
        NewView["new_view_button_"]
        Open["open_button_"]
        Save["save_button_"]
    end
    
    subgraph "Device Controls"
        DevSel["device_selector_<br/>(DeviceToolButton)"]
        Configure["configure_button_<br/>(PopupToolButton)"]
        Channels["channels_button_<br/>(PopupToolButton)"]
    end
    
    subgraph "Acquisition Controls"
        SampleCount["sample_count_<br/>(SweepTimingWidget)"]
        SampleRate["sample_rate_<br/>(SweepTimingWidget)"]
    end
    
    subgraph "Signal Operations"
        AddDecoder["add_decoder_button_"]
        AddMath["add_math_signal_button_"]
    end
```

Sources: [pv/toolbars/mainbar.hpp:159-191](), [pv/toolbars/mainbar.cpp:91-296]()

### Device Selector

The `device_selector_` is a `DeviceToolButton` that provides a dropdown menu for device selection:

- Displays the current device's name
- Lists all available devices from the `DeviceManager`
- Includes "Connect to Device..." option for manual connections
- Updates via `update_device_list()` when devices are added/removed
- Emits `device_selected()` signal when user selects a device

Sources: [pv/toolbars/mainbar.cpp:104](), [pv/toolbars/mainbar.cpp:244-245](), [pv/toolbars/mainbar.cpp:298-311]()

### Sample Rate and Count Controls

Both controls use `SweepTimingWidget` which provides flexible value input with units:

**Sample Rate Widget** (`sample_rate_`):
- Shows available sample rates from device capabilities
- Supports 1-2-5 series listing (e.g., 1 Hz, 2 Hz, 5 Hz, 10 Hz...)
- Can show continuous range with min/max/step
- Allows user-entered values when external clock is enabled
- Unit suffix: "Hz"
- Updated via `update_sample_rate_selector()`

**Sample Count Widget** (`sample_count_`):
- Shows limit samples if device supports `SR_CONF_LIMIT_SAMPLES`
- Typically displays 1-2-5 series (e.g., 1k, 2k, 5k, 10k samples)
- Unit suffix: "samples"
- Can display "No Limit" for continuous acquisition (value 0)
- Updated via `update_sample_count_selector()`

Sources: [pv/toolbars/mainbar.cpp:109-110](), [pv/toolbars/mainbar.cpp:354-438](), [pv/toolbars/mainbar.cpp:462-526]()

### Buttons with Dropdown Menus

Several toolbar buttons use `QToolButton::MenuButtonPopup` mode, providing both a default action and a dropdown menu:

**Button Menu Structure**

```mermaid
graph TD
    NewViewBtn["new_view_button_"]
    NewViewMenu["Menu: View Types"]
    TraceView["Trace View"]
    DecoderBinary["Decoder Binary View"]
    TabularDecoder["Tabular Decoder View"]
    
    OpenBtn["open_button_"]
    OpenMenu["Menu: Open Options"]
    OpenFile["Open File..."]
    RestoreSetup["Restore Setup..."]
    ImportFormats["Import Format X..."]
    
    SaveBtn["save_button_"]
    SaveMenu["Menu: Save Options"]
    Save["Save..."]
    SaveAs["Save As..."]
    SaveSelection["Save Selection..."]
    SaveSetup["Save Setup..."]
    ExportFormats["Export Format Y..."]
    
    NewViewBtn --> NewViewMenu
    NewViewMenu --> TraceView
    NewViewMenu --> DecoderBinary
    NewViewMenu --> TabularDecoder
    
    OpenBtn --> OpenMenu
    OpenMenu --> OpenFile
    OpenMenu --> RestoreSetup
    OpenMenu --> ImportFormats
    
    SaveBtn --> SaveMenu
    SaveMenu --> Save
    SaveMenu --> SaveAs
    SaveMenu --> SaveSelection
    SaveMenu --> SaveSetup
    SaveMenu --> ExportFormats
```

Sources: [pv/toolbars/mainbar.cpp:193-241]()

### Capture State Management

When capture state changes, the toolbar enables/disables controls accordingly:

```cpp
// In set_capture_state():
bool ui_enabled = (state == pv::Session::Stopped) ? true : false;

device_selector_.setEnabled(ui_enabled);
configure_button_.setEnabled(ui_enabled);
channels_button_.setEnabled(ui_enabled);
sample_count_.setEnabled(ui_enabled);
sample_rate_.setEnabled(ui_enabled);
```

This prevents users from changing device configuration during active acquisition.

Sources: [pv/toolbars/mainbar.cpp:313-322]()

## Popups and Dialogs

PulseView uses popup widgets that appear below toolbar buttons to provide configuration interfaces without modal dialogs interrupting workflow.

### Channels Popup

The `Channels` class extends `pv::widgets::Popup` and provides a comprehensive interface for enabling/disabling channels. It organizes channels by device-defined channel groups and provides bulk enable/disable operations.

**Channels Popup Layout**

```mermaid
graph TD
    ChannelsPopup["Channels Popup"]
    FilterBar["Filter Buttons Bar<br/>(QGridLayout)"]
    DisableRow["Disable Row"]
    EnableRow["Enable Row"]
    
    DisableAll["All"]
    DisableLogic["Logic"]
    DisableAnalog["Analog"]
    DisableUnnamed["Unnamed"]
    DisableNonChanging["Non-changing"]
    
    EnableAll["All"]
    EnableLogic["Logic"]
    EnableAnalog["Analog"]
    EnableNamed["Named"]
    EnableChanging["Changing"]
    
    ChannelGroups["Channel Groups<br/>(One per device group)"]
    GroupTitle["Group Title (if applicable)"]
    ChannelGrid["Channel Grid<br/>(8 columns)"]
    Checkboxes["Channel Checkboxes"]
    RowButtons["Row All/None Buttons"]
    GroupButtons["Group All/None Buttons"]
    
    ChannelsPopup --> FilterBar
    FilterBar --> DisableRow
    FilterBar --> EnableRow
    
    DisableRow --> DisableAll
    DisableRow --> DisableLogic
    DisableRow --> DisableAnalog
    DisableRow --> DisableUnnamed
    DisableRow --> DisableNonChanging
    
    EnableRow --> EnableAll
    EnableRow --> EnableLogic
    EnableRow --> EnableAnalog
    EnableRow --> EnableNamed
    EnableRow --> EnableChanging
    
    ChannelsPopup --> ChannelGroups
    ChannelGroups --> GroupTitle
    ChannelGroups --> ChannelGrid
    ChannelGrid --> Checkboxes
    ChannelGrid --> RowButtons
    ChannelGroups --> GroupButtons
```

Sources: [pv/popups/channels.cpp:58-168](), [pv/popups/channels.cpp:224-328]()

### Channels Popup Features

**1. Bulk Enable/Disable Operations:**

The filter buttons allow enabling or disabling channels based on various criteria:

| Button | Criteria |
|--------|----------|
| All | All channels |
| Logic | Channels of type `SignalBase::LogicChannel` |
| Analog | Channels of type `SignalBase::AnalogChannel` |
| Named | Channels where `name() != internal_name()` |
| Unnamed | Channels where `name() == internal_name()` |
| Changing | Logic channels with edges detected in segments |
| Non-changing | Logic channels without edges in segments |

The "Changing" detection works by calling `LogicSegment::get_subsampled_edges()` on all segments and checking if more than 2 edges are found.

Sources: [pv/popups/channels.cpp:128-155](), [pv/popups/channels.cpp:431-495]()

**2. Channel Organization:**

Channels are organized into groups based on `sigrok::ChannelGroup` definitions from the device:
- Channels in device-defined groups appear together with a group title
- Ungrouped channels appear in separate logic and analog sections
- Each channel becomes a `QCheckBox` in a grid layout (8 columns per row)

Sources: [pv/popups/channels.cpp:90-126](), [pv/popups/channels.cpp:224-328]()

**3. Dynamic Updates:**

The popup updates channel names and enable states when shown via `showEvent()`:

```cpp
// Updates checkboxes to reflect current signal state
for (auto& entry : check_box_signal_map_) {
    QCheckBox *cb = entry.first;
    const shared_ptr<SignalBase> sig = entry.second;
    cb->setChecked(sig->enabled());
    cb->setText(sig->display_name());
}
```

Sources: [pv/popups/channels.cpp:330-360]()

**4. Data Structures:**

| Member | Type | Purpose |
|--------|------|---------|
| `check_box_signal_map_` | `map<QCheckBox*, shared_ptr<SignalBase>>` | Maps checkboxes to their signals |
| `group_label_map_` | `map<shared_ptr<ChannelGroup>, QLabel*>` | Maps channel groups to title labels |
| `group_bindings_` | `vector<shared_ptr<binding::Device>>` | Property bindings for group options |
| `updating_channels_` | `bool` | Prevents recursive updates during bulk operations |

Sources: [pv/popups/channels.hpp:102-120]()

### DeviceOptions Popup

The `DeviceOptions` class provides a property form for device-specific configuration options. It uses the property binding system to automatically generate appropriate UI controls.

**DeviceOptions Structure**

```mermaid
graph TD
    DeviceOptions["DeviceOptions Popup<br/>(pv::widgets::Popup)"]
    Layout["layout_<br/>(QVBoxLayout)"]
    Binding["binding_<br/>(pv::binding::Device)"]
    PropertyForm["Property Form<br/>(QFormLayout)"]
    Properties["Device Properties"]
    
    DeviceOptions --> Layout
    Layout --> Binding
    Binding --> PropertyForm
    PropertyForm --> Properties
    
    Properties --> CaptureRatio["Capture Ratio<br/>(Int 0-100%)"]
    Properties --> TriggerSource["Trigger Source<br/>(Enum)"]
    Properties --> Coupling["Coupling<br/>(Enum)"]
    Properties --> Timebase["Timebase<br/>(Enum with formatting)"]
    Properties --> VDiv["Voltage Division<br/>(Enum with formatting)"]
    Properties --> Filter["Filter<br/>(Bool)"]
    Properties --> Others["... other options"]
```

The popup uses `binding_.add_properties_to_form(&layout_, true)` to automatically generate the UI with auto-commit enabled, so changes take effect immediately.

Sources: [pv/popups/deviceoptions.hpp:38-55](), [pv/binding/device.cpp:54-160]()

## Property Binding System

The property binding system provides a generic mechanism to connect backend configuration options to UI widgets. It abstracts the process of creating appropriate Qt widgets for different data types and handling value synchronization.

### Binding Architecture

**Property Binding Class Hierarchy**

```mermaid
graph TD
    BindingBase["Binding<br/>(base class)<br/>pv/binding/binding.hpp"]
    
    DeviceBinding["Device<br/>pv/binding/device.hpp"]
    DecoderBinding["Decoder<br/>pv/binding/decoder.hpp"]
    InputOutputBinding["InputOutput<br/>pv/binding/inputoutput.hpp"]
    
    Properties["properties_<br/>vector of shared_ptr Property"]
    
    PropertyTypes["Property Types<br/>pv/prop/"]
    BoolProp["Bool"]
    IntProp["Int"]
    DoubleProp["Double"]
    EnumProp["Enum"]
    StringProp["String"]
    
    Widgets["Qt Widgets"]
    QCheckBox["QCheckBox"]
    QSpinBox["QSpinBox"]
    QDoubleSpinBox["QDoubleSpinBox"]
    QComboBox["QComboBox"]
    QLineEdit["QLineEdit"]
    
    BindingBase --> DeviceBinding
    BindingBase --> DecoderBinding
    BindingBase --> InputOutputBinding
    
    BindingBase --> Properties
    Properties --> PropertyTypes
    
    PropertyTypes --> BoolProp
    PropertyTypes --> IntProp
    PropertyTypes --> DoubleProp
    PropertyTypes --> EnumProp
    PropertyTypes --> StringProp
    
    BoolProp -.->|creates| QCheckBox
    IntProp -.->|creates| QSpinBox
    DoubleProp -.->|creates| QDoubleSpinBox
    EnumProp -.->|creates| QComboBox
    StringProp -.->|creates| QLineEdit
```

Sources: [pv/binding/binding.hpp:52-75](), [pv/binding/device.hpp:45-76](), [pv/binding/decoder.hpp:42-60](), [pv/binding/inputoutput.hpp:43-79]()

### Binding Workflow

The property binding system follows this workflow:

1. **Construction**: A binding subclass is constructed with a configurable object (device, decoder, input/output format)
2. **Property Discovery**: The binding queries available configuration options from the backend
3. **Widget Creation**: For each option, the binding creates an appropriate `Property` subclass that generates Qt widgets
4. **Form Generation**: `add_properties_to_form(QFormLayout*, bool auto_commit)` adds all widgets to a form layout
5. **Value Synchronization**: Property getter/setter lambdas handle reading and writing values
6. **Change Notification**: Bindings emit signals when configuration changes

Sources: [pv/binding/binding.cpp:52-109]()

### Device Binding Details

The `Device` binding connects to sigrok device configuration via the `sigrok::Configurable` interface:

**Device Binding Property Creation Flow**

```mermaid
sequenceDiagram
    participant Binding as Device Binding
    participant Configurable as sigrok::Configurable
    participant Property as Property Object
    participant Widget as Qt Widget
    
    Note over Binding: Constructor
    Binding->>Configurable: config_keys()
    Configurable-->>Binding: vector of ConfigKey
    
    loop For each ConfigKey
        Binding->>Configurable: config_capabilities(key)
        Configurable-->>Binding: set of Capability
        
        alt Has GET and SET capabilities
            Note over Binding: Create getter/setter lambdas
            Binding->>Binding: Create Property with lambdas
            Note over Property: Getter calls config_get(key)<br/>Setter calls config_set(key, value)
        else Missing GET or SET
            Note over Binding: Skip this key<br/>(may log warning)
        end
    end
    
    Note over Binding: Later: add_properties_to_form()
    Binding->>Property: get_widget(parent, auto_commit)
    Property->>Widget: Create QWidget
    Widget-->>Binding: Widget pointer
```

Sources: [pv/binding/device.cpp:54-160]()

### Supported Device Properties

The `Device` binding handles various sigrok configuration keys with appropriate widgets and formatting:

| Config Key | Widget Type | Special Handling |
|------------|-------------|------------------|
| `SR_CONF_SAMPLERATE` | (not bound) | Shown in MainBar's `sample_rate_` widget |
| `SR_CONF_CAPTURE_RATIO` | Int (0-100) | Suffix: "%", Range: 0-100 |
| `SR_CONF_LIMIT_FRAMES` | Int | Special value "No Limit" for 0 |
| `SR_CONF_PATTERN_MODE` | Enum | Lists available test patterns |
| `SR_CONF_TRIGGER_SOURCE` | Enum | Lists trigger sources |
| `SR_CONF_TRIGGER_SLOPE` | Enum | Edge/level trigger options |
| `SR_CONF_COUPLING` | Enum | AC/DC coupling modes |
| `SR_CONF_TIMEBASE` | Enum | Formatted with `sr_period_string()` |
| `SR_CONF_VDIV` | Enum | Formatted with `sr_voltage_string()` |
| `SR_CONF_VOLTAGE_THRESHOLD` | Enum | Custom format: "L<1.4V H>3.3V" |
| `SR_CONF_PROBE_FACTOR` | Int or Enum | Probe attenuation (1x, 10x, etc.) |
| `SR_CONF_FILTER` | Bool | Enable/disable filter |
| `SR_CONF_EXTERNAL_CLOCK` | Bool | External clock source |
| `SR_CONF_RLE` | Bool | Run-length encoding |
| `SR_CONF_AVERAGING` | Bool | Sample averaging |

The binding automatically determines the widget type based on:
- ConfigKey capabilities (LIST capability → Enum)
- GVariant type (`"b"` → Bool, `"i"/"t"/"u"` → Int, `"d"` → Double, `"s"` → String)

Sources: [pv/binding/device.cpp:94-158]()

### Property Widget with Help Button

When a property has a description, the binding adds a help button with a toggle-able help label:

**Property Help System**

```mermaid
graph TD
    FormLayout["QFormLayout"]
    PropertyRow["Property Row"]
    HBoxLayout["QHBoxLayout"]
    Widget["Input Widget<br/>(e.g., QComboBox)"]
    HelpBtn["Help Button<br/>(QPushButton)"]
    HelpLabel["Help Label<br/>(QLabel, hidden by default)"]
    
    FormLayout --> PropertyRow
    PropertyRow --> HBoxLayout
    HBoxLayout --> Widget
    HBoxLayout --> HelpBtn
    FormLayout --> HelpLabel
    
    HelpBtn -.->|clicked()| HelpLabel
    
    Note right of HelpBtn: Icon: help-browser.png<br/>Flat style<br/>Tooltip shows description
    Note right of HelpLabel: Word wrap enabled<br/>Size policy: MinimumExpanding<br/>Toggled by help button
```

Sources: [pv/binding/binding.cpp:64-87]()

### Decoder Binding

The `Decoder` binding provides UI for protocol decoder options defined in `srd_decoder_option` structures:

```cpp
// For each option in dec->options:
const Property::Getter get = [&, opt]() {
    return getter(opt->id); };
const Property::Setter set = [&, opt](Glib::VariantBase value) {
    setter(opt->id, value); };
```

The setter calls `decoder_->set_option()` and triggers `decode_signal_->begin_decode()` to restart decoding with new options.

Sources: [pv/binding/decoder.cpp:49-140]()

### InputOutput Binding

The `InputOutput` binding handles options for input and output file formats:

- Used by import/export dialogs (`dialogs::InputOutputOptions`)
- Stores option values in `options_` map (`map<string, Glib::VariantBase>`)
- Determines property types automatically from variant types
- Options are passed to `InputFormat::create_input()` or `OutputFormat::create_output()`

Sources: [pv/binding/inputoutput.cpp:59-116]()

## Widget Interaction Flows

### Device Configuration Update Flow

When a user changes device configuration (e.g., sample rate), the following sequence occurs:

**Sample Rate Change Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Widget as sample_rate_<br/>(SweepTimingWidget)
    participant MainBar
    participant Device as sigrok::Device
    
    User->>Widget: Edit value
    Widget->>MainBar: value_changed() signal
    MainBar->>MainBar: on_sample_rate_changed()
    
    alt Not currently updating
        MainBar->>MainBar: commit_sample_rate()
        MainBar->>Device: config_set(SAMPLERATE, value)
        Device-->>MainBar: Success
        
        Note over MainBar: Device may impose constraints
        MainBar->>MainBar: update_sample_rate_selector()
        Note over MainBar: Update display if device changed value
        
        MainBar->>MainBar: update_sample_count_selector()
        Note over MainBar: Some devices limit sample count<br/>based on sample rate
    end
```

The `updating_sample_rate_` flag prevents recursive updates when `commit_sample_rate()` calls `update_sample_rate_selector()`, which would otherwise trigger `value_changed()` again.

Sources: [pv/toolbars/mainbar.cpp:800-804](), [pv/toolbars/mainbar.cpp:572-625]()

### Channel Enable/Disable Flow

When a user toggles a channel checkbox in the Channels popup:

**Channel Toggle Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Checkbox as QCheckBox
    participant Channels as Channels Popup
    participant SignalBase
    participant Session
    participant Views as All Views
    
    User->>Checkbox: Click checkbox
    Checkbox->>Channels: toggled(bool) signal
    Channels->>Channels: check_box_mapper_.map()
    Channels->>Channels: on_channel_checked(QWidget*)
    
    alt Not batch updating (updating_channels_ == false)
        Channels->>Channels: Find signal in check_box_signal_map_
        Channels->>SignalBase: set_enabled(state)
        
        Note over SignalBase: Signal propagates to views
        SignalBase->>Session: enabled_changed signal (implicit)
        Session->>Views: Update channel visibility
        
        Note over Views: Views show/hide trace<br/>based on enabled state
    end
```

The `updating_channels_` flag is set to `true` during bulk operations (e.g., "Enable All Logic") to prevent individual signal updates from triggering view updates until all channels are processed.

Sources: [pv/popups/channels.cpp:256-273](), [pv/popups/channels.cpp:362-383](), [pv/popups/channels.cpp:170-184]()

### Capture State UI Update Flow

When capture state changes, multiple UI components are updated:

**Capture State Change Propagation**

```mermaid
sequenceDiagram
    participant Session
    participant MainWindow
    participant MainBar
    participant Widgets as UI Widgets
    
    Session->>Session: set_capture_state(Running)
    Session->>Session: Q_EMIT capture_state_changed(Running)
    
    par MainBar update
        Session->>MainBar: capture_state_changed(Running) signal
        MainBar->>MainBar: on_capture_state_changed(Running)
        MainBar->>MainBar: set_capture_state(Running)
        MainBar->>Widgets: setEnabled(false)
        Note over Widgets: Disables:<br/>- device_selector_<br/>- configure_button_<br/>- channels_button_<br/>- sample_count_<br/>- sample_rate_
    and MainWindow update
        Session->>MainWindow: capture_state_changed(Running) signal
        MainWindow->>MainWindow: on_session_capture_state_changed(Running)
        MainWindow->>MainWindow: update_acq_button(session)
        Note over MainWindow: Updates run_stop_button_:<br/>- Icon: icon_green_<br/>- Text: "Stop"
    end
```

When capture stops, widgets are re-enabled:
```cpp
bool ui_enabled = (state == pv::Session::Stopped) ? true : false;
```

Sources: [pv/session.cpp:1061-1077](), [pv/toolbars/mainbar.cpp:313-322](), [pv/mainwindow.cpp:582-599](), [pv/mainwindow.cpp:816-829]()

## Summary

PulseView's user interface components follow a modular, hierarchical architecture:

**Key Architectural Patterns:**

1. **Separation of Concerns**: `MainWindow` manages sessions and global UI, `MainBar` handles per-session controls, popups provide focused configuration
2. **Property Binding System**: Generic framework automatically generates UI widgets from backend metadata, eliminating need for custom code per device/decoder
3. **Signal/Slot Communication**: Qt signals connect components loosely, allowing UI updates without tight coupling
4. **State Management**: UI widgets enable/disable based on capture state to prevent invalid operations
5. **Non-Modal Popups**: Configuration popups allow users to adjust settings without blocking the main window

**Component Responsibilities:**

| Component | Responsibility |
|-----------|----------------|
| `MainWindow` | Session lifecycle, tab management, global shortcuts |
| `MainBar` | Device selection, acquisition controls, file operations |
| `Channels` popup | Channel enable/disable, bulk operations |
| `DeviceOptions` popup | Device-specific configuration |
| `Binding` classes | Generic property-to-widget mapping |

This design allows PulseView to support a wide variety of devices, decoders, and file formats without requiring custom UI code for each one.

Sources: [pv/mainwindow.cpp:1-991](), [pv/toolbars/mainbar.cpp:1-890](), [pv/binding/binding.cpp:1-145](), [pv/binding/device.cpp:1-244]()

---

