<!-- source: DeepWiki mcp.deepwiki.com · repo hiddify/hiddify-app · page 6 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bootstrap.dart](lib/bootstrap.dart)
- [lib/core/preferences/preferences_migration.dart](lib/core/preferences/preferences_migration.dart)
- [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart](lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart)
- [lib/features/app/widget/app.dart](lib/features/app/widget/app.dart)
- [lib/features/deep_link/notifier/deep_link_notifier.dart](lib/features/deep_link/notifier/deep_link_notifier.dart)
- [lib/features/settings/data/config_option_repository.dart](lib/features/settings/data/config_option_repository.dart)
- [lib/features/settings/overview/sections/dns_options_page.dart](lib/features/settings/overview/sections/dns_options_page.dart)
- [lib/features/settings/overview/sections/general_page.dart](lib/features/settings/overview/sections/general_page.dart)
- [lib/features/settings/overview/sections/inbound_options_page.dart](lib/features/settings/overview/sections/inbound_options_page.dart)
- [lib/features/settings/overview/sections/route_options_page.dart](lib/features/settings/overview/sections/route_options_page.dart)
- [lib/features/settings/overview/sections/tls_tricks_page.dart](lib/features/settings/overview/sections/tls_tricks_page.dart)
- [lib/features/settings/overview/sections/warp_options_page.dart](lib/features/settings/overview/sections/warp_options_page.dart)
- [lib/features/settings/overview/settings_page.dart](lib/features/settings/overview/settings_page.dart)
- [lib/features/settings/widget/preference_tile.dart](lib/features/settings/widget/preference_tile.dart)
- [lib/features/system_tray/notifier/system_tray_notifier.dart](lib/features/system_tray/notifier/system_tray_notifier.dart)
- [lib/features/system_tray/widget/system_tray_wrapper.dart](lib/features/system_tray/widget/system_tray_wrapper.dart)
- [lib/features/window/notifier/window_notifier.dart](lib/features/window/notifier/window_notifier.dart)
- [lib/features/window/widget/window_wrapper.dart](lib/features/window/widget/window_wrapper.dart)

</details>



This page provides an overview of the Hiddify application's user interface architecture, including the root widget structure, navigation system, theming, desktop-specific features, and the settings interface. For details on specific UI subsections, see:
- Application initialization and window setup: [Application Lifecycle](#6.1)
- Initial user setup flow: [Onboarding Experience](#6.2)
- Profile management screens: [Profile Interface](#6.3)
- Configuration screens: [Settings and Configuration UI](#6.4)
- Main dashboard display: [Proxy Status Display](#6.5)

## Application Root Architecture

The Hiddify UI is built using Flutter with Material Design and follows a layered wrapper pattern for cross-cutting concerns.

### Root Widget Structure

The `App` widget at [lib/features/app/widget/app.dart]() serves as the application root. It wraps the `MaterialApp.router` in several nested wrapper widgets:

```mermaid
graph TB
    App["App (HookConsumerWidget)"]
    WindowWrapper["WindowWrapper"]
    ShortcutWrapper["ShortcutWrapper"]
    ToastificationWrapper["ToastificationWrapper"]
    ConnectionWrapper["ConnectionWrapper"]
    DynamicColorBuilder["DynamicColorBuilder"]
    MaterialAppRouter["MaterialApp.router"]
    
    App --> WindowWrapper
    WindowWrapper --> ShortcutWrapper
    ShortcutWrapper --> ToastificationWrapper
    ToastificationWrapper --> ConnectionWrapper
    ConnectionWrapper --> DynamicColorBuilder
    DynamicColorBuilder --> MaterialAppRouter
    
    MaterialAppRouter --> Router["GoRouter Navigation"]
```

**Sources:** [lib/features/app/widget/app.dart:78-121]()

Each wrapper provides specific functionality:

| Wrapper | Purpose | Platform |
|---------|---------|----------|
| `WindowWrapper` | Manages desktop window lifecycle, handles close events | Desktop only |
| `ShortcutWrapper` | Registers keyboard shortcuts | All platforms |
| `ToastificationWrapper` | Provides toast notification infrastructure | All platforms |
| `ConnectionWrapper` | Monitors VPN connection state | All platforms |
| `DynamicColorBuilder` | Applies Material You dynamic colors | All platforms |

### Application Lifecycle Management

The `App` widget implements lifecycle observers through `useAppLifecycleState()` to manage core service states:

```mermaid
stateDiagram-v2
    [*] --> Active
    Active --> Inactive: onInactive()
    Active --> Paused: onPause()
    Inactive --> Active: onResume()
    Paused --> Active: onResume()
    
    Inactive: Calls closeFront() on mobile
    Paused: Calls closeFront() on mobile
    Active: Calls init() on core service
```

On mobile platforms, the app closes the front-end core interface when paused/inactive and reinitializes when resumed. Desktop platforms skip this optimization.

**Sources:** [lib/features/app/widget/app.dart:34-55](), [lib/features/app/widget/app.dart:186-201]()

## Navigation System

Navigation is handled by GoRouter through `goRouterNotiferProvider`. The router configuration is watched as a Riverpod provider and includes:

- Named routes for all major screens
- Platform-aware breakpoint management via `activeBreakpointNotifierProvider`
- Dialog overlays through `SentryUserInteractionWidget`
- Upgrade alerts via `UpgradeAlert` widget

The active breakpoint notifier tracks screen size categories (mobile, tablet, desktop) and updates routing behavior accordingly.

**Sources:** [lib/features/app/widget/app.dart:60-74]()

## Theme and Localization

### Theme Management

The application uses `AppTheme` class which generates both light and dark themes:

```mermaid
graph LR
    ThemePreferences["themePreferencesProvider"]
    LocalePreferences["localePreferencesProvider"]
    AppTheme["AppTheme(themeMode, fontFamily)"]
    DynamicColors["DynamicColorBuilder"]
    MaterialTheme["Material Theme"]
    
    ThemePreferences --> AppTheme
    LocalePreferences --> AppTheme
    AppTheme --> MaterialTheme
    DynamicColors --> MaterialTheme
    
    MaterialTheme --> LightTheme["lightTheme()"]
    MaterialTheme --> DarkTheme["darkTheme()"]
```

The theme mode and preferred font family are stored in preferences and watched via Riverpod providers. Dynamic colors from `DynamicColorBuilder` are integrated into both theme variants.

**Sources:** [lib/features/app/widget/app.dart:62-63](), [lib/features/app/widget/app.dart:82-116]()

### Localization

Localization uses the `translationsProvider` with `AppLocaleUtils.supportedLocales`. The selected locale is persisted via `localePreferencesProvider` and applied to `MaterialApp.router`:

- Supported locales list from generated translations
- `GlobalMaterialLocalizations.delegates` for Material widgets
- Locale-specific font family preferences

**Sources:** [lib/features/app/widget/app.dart:86-88]()

### System UI Customization

The app customizes system UI chrome through `AnnotatedRegion<SystemUiOverlayStyle>`:

```dart
SystemUiOverlayStyle(
  statusBarColor: theme.scaffoldBackgroundColor,
  systemNavigationBarColor: theme.scaffoldBackgroundColor,
  systemNavigationBarIconBrightness: theme.brightness == Brightness.dark 
    ? Brightness.light 
    : Brightness.dark,
)
```

**Sources:** [lib/features/app/widget/app.dart:104-113]()

## Desktop-Specific UI

### Window Management

Desktop platforms use `WindowWrapper` to handle window lifecycle events through the `WindowListener` interface:

```mermaid
stateDiagram-v2
    [*] --> Initialized
    Initialized --> Visible: show()
    Visible --> Hidden: hide()
    Hidden --> Visible: show()
    Visible --> Closing: onWindowClose()
    Closing --> Hidden: ActionsAtClosing.hide
    Closing --> Exited: ActionsAtClosing.exit
    Closing --> AskDialog: ActionsAtClosing.ask
    AskDialog --> Hidden
    AskDialog --> Exited
    
    note right of Closing
        Consults Preferences.actionAtClose
    end note
```

The window wrapper listens for:
- `onWindowClose()` - Handles close button according to user preference
- `onWindowResized()`, `onWindowMoved()` - Persists window state
- `onWindowMaximize()`, `onWindowUnmaximize()` - Tracks maximize state
- `onWindowFocus()` - Triggers UI refresh

Window state persistence includes:
- `Preferences.windowSize` - Last known size
- `Preferences.windowPosition` - Last known position  
- `Preferences.windowMaximized` - Maximize state

**Sources:** [lib/features/window/widget/window_wrapper.dart](), [lib/features/window/notifier/window_notifier.dart:33-76]()

### System Tray

Desktop platforms display a system tray icon that reflects connection status:

```mermaid
graph TB
    SystemTrayNotifier["SystemTrayNotifier (TrayListener)"]
    ConnectionStatus["connectionNotifierProvider"]
    ActiveProxy["activeProxyNotifierProvider"]
    
    SystemTrayNotifier --> SetIcon["setIcon(status)"]
    SystemTrayNotifier --> SetTooltip["setToolTip(status, delay)"]
    SystemTrayNotifier --> SetMenu["setContextMenu()"]
    
    ConnectionStatus --> SystemTrayNotifier
    ActiveProxy --> SystemTrayNotifier
    
    SetMenu --> MenuConnect["Connect/Disconnect"]
    SetMenu --> MenuServiceMode["Service Mode Submenu"]
    SetMenu --> MenuQuit["Quit"]
    
    Click["User Click Events"]
    Click --> LeftClick["onTrayIconMouseDown()"]
    Click --> RightClick["onTrayIconRightMouseDown()"]
    
    LeftClick --> ShowHide["showOrHide() window"]
    RightClick --> ShowMenu["popUpContextMenu()"]
```

The system tray icon changes based on connection status:
- **Connected**: `tray-icon-connected` (green)
- **Connecting/Disconnecting**: `tray-icon-disconnected` (yellow)
- **Disconnected**: `tray-icon` (dark mode aware)

The context menu provides quick access to:
- Toggle connection state
- Switch service mode (VPN/System Proxy/Proxy)
- Exit application

**Sources:** [lib/features/system_tray/notifier/system_tray_notifier.dart:22-158]()

## Settings Interface Structure

The settings system uses a hierarchical navigation structure with a main settings page linking to specialized configuration pages.

### Settings Page Hierarchy

```mermaid
graph TD
    SettingsPage["SettingsPage"]
    
    SettingsPage --> General["GeneralPage"]
    SettingsPage --> Route["RouteOptionsPage"]
    SettingsPage --> DNS["DnsOptionsPage"]
    SettingsPage --> Inbound["InboundOptionsPage"]
    SettingsPage --> TLS["TlsTricksPage"]
    SettingsPage --> WARP["WarpOptionsPage"]
    
    General --> Locale["Locale Selection"]
    General --> Theme["Theme Mode"]
    General --> AutoStart["Auto Start (Desktop)"]
    General --> LogLevel["Log Level"]
    
    Route --> Region["Region Selection"]
    Route --> BlockAds["Block Ads"]
    Route --> PerAppProxy["Per-App Proxy (Android)"]
    
    DNS --> RemoteDNS["Remote DNS"]
    DNS --> DirectDNS["Direct DNS"]
    DNS --> FakeDNS["Fake DNS"]
    
    Inbound --> ServiceMode["Service Mode"]
    Inbound --> Ports["Port Configuration"]
    Inbound --> LAN["LAN Connections"]
    
    TLS --> Fragment["TLS Fragment"]
    TLS --> Padding["TLS Padding"]
    TLS --> MixedSNI["Mixed SNI Case"]
    
    WARP --> Generate["Generate Config"]
    WARP --> License["License Key"]
    WARP --> DetourMode["Detour Mode"]
```

**Sources:** [lib/features/settings/overview/settings_page.dart:141-196]()

Each settings section is implemented as a separate page that can be navigated to via named routes. The main settings page displays a list of `SettingsSection` widgets that link to these pages.

### Settings Import/Export

The settings page includes a menu for configuration management:

| Action | Description |
|--------|-------------|
| Import from Clipboard | Load settings JSON from clipboard with confirmation |
| Import from File | Load settings JSON from file picker with confirmation |
| Export (Anonymous) to Clipboard | Copy settings JSON excluding private keys |
| Export (Anonymous) to File | Save settings JSON excluding private keys |
| Export (All) to Clipboard | Copy all settings including private keys |
| Export (All) to File | Save all settings including private keys |
| Reset | Restore all settings to defaults |

Private preference keys (WARP licenses, access tokens, account IDs, WireGuard configs) are excluded from anonymous exports per `ConfigOptions.privatePreferencesKeys`.

**Sources:** [lib/features/settings/overview/settings_page.dart:60-126](), [lib/features/settings/data/config_option_repository.dart:281-290]()

## Reusable UI Components

### Preference Widgets

The settings system uses standardized preference widgets defined in `preference_tile.dart`:

#### ValuePreferenceWidget

Generic widget for editing preference values:

```dart
ValuePreferenceWidget<T>(
  value: currentValue,
  preferences: preferencesNotifier,
  title: "Setting Name",
  icon: Icons.icon_name,
  presentValue: (value) => value.toString(),
  formatInputValue: (value) => value.format(),
  validateInput: (input) => isValid(input),
  inputToValue: (input) => parse(input),
)
```

Displays current value as subtitle and opens a dialog for editing. Supports validation, formatting, and type conversion.

**Sources:** [lib/features/settings/widget/preference_tile.dart:8-64]()

#### ChoicePreferenceWidget

Widget for selecting from a list of choices:

```dart
ChoicePreferenceWidget<T>(
  selected: currentChoice,
  preferences: preferencesNotifier,
  choices: [option1, option2, option3],
  title: "Setting Name",
  icon: Icons.icon_name,
  presentChoice: (choice) => choice.displayName,
)
```

Opens a picker dialog showing all available choices with the current selection highlighted.

**Sources:** [lib/features/settings/widget/preference_tile.dart:66-113]()

### Quick Settings Modal

A bottom sheet for rapid configuration changes accessed from the home screen:

```mermaid
graph TB
    QuickSettings["QuickSettingsModal"]
    
    QuickSettings --> ServiceModeSegment["SegmentedButton<ServiceMode>"]
    QuickSettings --> WARPToggle["WARP Enable Toggle"]
    
    ServiceModeSegment --> VPN["VPN"]
    ServiceModeSegment --> SystemProxy["System Proxy"]
    ServiceModeSegment --> Proxy["Proxy"]
    
    WARPToggle --> LongPress["Long Press: Navigate to WARP Options"]
    WARPToggle --> Tap["Tap: Toggle WARP"]
```

The quick settings modal provides:
- Service mode selection via segmented button
- WARP enable/disable toggle with long-press navigation to full settings

**Sources:** [lib/core/router/bottom_sheets/widgets/quick_settings_modal.dart]()

## State Management Integration

All UI components integrate with Riverpod for state management:

### Provider Watching Pattern

```mermaid
graph LR
    Widget["HookConsumerWidget"]
    Provider["Riverpod Provider"]
    Notifier["StateNotifier"]
    Repository["Repository/Service"]
    
    Widget -->|"ref.watch()"| Provider
    Provider -->|state| Widget
    Widget -->|"ref.read().update()"| Notifier
    Notifier --> Repository
    Repository --> Notifier
```

Common patterns:
- `ref.watch(provider)` - Subscribe to state changes for UI updates
- `ref.read(provider.notifier).update(value)` - Modify state
- `ref.listen(provider, callback)` - Side effects without rebuilding
- `ref.invalidate(provider)` - Force refresh

### Preference Notifiers

Configuration options use `PreferencesNotifier` which provides:
- Automatic persistence to `SharedPreferences`
- Type-safe value mapping (storage type ↔ runtime type)
- Validation before updates
- Reset to default values
- Optional value lists for pickers

All `ConfigOptions` static fields are `PreferencesNotifier` instances that automatically sync with persistent storage.

**Sources:** [lib/features/settings/data/config_option_repository.dart:18-350]()

### Async State Handling

UI widgets handle async provider states using `.when()`:

```dart
asyncProvider.when(
  data: (value) => DataWidget(value),
  loading: () => LoadingIndicator(),
  error: (error, stack) => ErrorWidget(error),
)
```

This pattern is used throughout the UI for features like:
- Loading profile lists
- Fetching active proxy information
- Checking battery optimization status
- Generating WARP configurations

**Sources:** [lib/features/settings/overview/sections/warp_options_page.dart:36-44]()

## Platform-Specific Adaptations

The UI adapts to platform capabilities:

| Feature | Android | iOS | Desktop |
|---------|---------|-----|---------|
| System Tray | ❌ | ❌ | ✅ |
| Window Management | ❌ | ❌ | ✅ |
| Auto Start | ❌ | ❌ | ✅ |
| Silent Start | ❌ | ❌ | ✅ |
| Per-App Proxy | ✅ | ❌ | ❌ |
| Dynamic Notification | ✅ | ❌ | ❌ |
| Haptic Feedback | ✅ | Limited | ❌ |
| Battery Optimization | ✅ | ❌ | ❌ |
| High Refresh Rate | ✅ | Auto | Auto |

Platform checks use `PlatformUtils.isDesktop`, `PlatformUtils.isAndroid`, `PlatformUtils.isIOS` throughout the UI code to conditionally render features.

**Sources:** [lib/features/app/widget/app.dart:42-55](), [lib/features/settings/overview/sections/general_page.dart:29-66]()

---

