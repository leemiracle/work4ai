<!-- source: DeepWiki mcp.deepwiki.com · repo TNT-Likely/BeeCount · page 3 Application Architecture · fetched 2026-11-12 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/app/src/main/AndroidManifest.xml](android/app/src/main/AndroidManifest.xml)
- [ios/Podfile.lock](ios/Podfile.lock)
- [lib/app.dart](lib/app.dart)
- [lib/main.dart](lib/main.dart)
- [lib/utils/lru_cache.dart](lib/utils/lru_cache.dart)
- [lib/widgets/biz/account_selector.dart](lib/widgets/biz/account_selector.dart)
- [lib/widgets/biz/amount_editor_sheet.dart](lib/widgets/biz/amount_editor_sheet.dart)
- [lib/widgets/biz/note_picker_dialog.dart](lib/widgets/biz/note_picker_dialog.dart)
- [pubspec.lock](pubspec.lock)
- [pubspec.yaml](pubspec.yaml)

</details>



This document describes the overall application architecture of BeeCount, including the entry point and initialization sequence, state management approach using Riverpod, and the theme system. For information about specific UI pages and widgets, see [User Interface](#5). For data persistence and repository patterns, see [Data Layer](#4).

---

## Entry Point and Bootstrap Sequence

### Main Entry Point

The application bootstraps through `main()` in [lib/main.dart:30-111](), which follows a strict initialization order to ensure all platform services are ready before the UI loads:

```mermaid
graph TB
    Start["main()"]
    Start --> Init1["WidgetsFlutterBinding.ensureInitialized()"]
    Init1 --> Init2["LoggerService initialization"]
    Init2 --> Init3["NotificationFactory.initializeTimeZone()"]
    Init3 --> Init4["HomeWidget.setAppGroupId() - iOS only"]
    Init4 --> Init5["NotificationFactory.getInstance().initialize()"]
    Init5 --> Init6["_restoreUserReminder()"]
    Init6 --> Init7["ReminderMonitorService().startMonitoring()"]
    Init7 --> Init8["ProviderContainer creation"]
    Init8 --> Init9["_initializeAppMode()"]
    Init9 --> Init10["_autoMigrateToV2()"]
    Init10 --> Init11["_autoMigrateTransferTransactions()"]
    Init11 --> Init12["WidgetManager.registerCallback()"]
    Init12 --> Init13["_restoreScreenshotMonitor() - Android only"]
    Init13 --> Init14["_setupImageShareHandler() - Android only"]
    Init14 --> Init15["_setupUrlListener()"]
    Init15 --> RunApp["runApp(ProviderScope)"]
    
    style Init8 fill:#f9f9f9
    style RunApp fill:#f9f9f9
```

**Sources:** [lib/main.dart:30-111]()

### Service Initialization Order

The initialization follows a dependency chain where each service relies on previously initialized components:

| Order | Service | Purpose | Platform |
|-------|---------|---------|----------|
| 1 | `WidgetsFlutterBinding` | Flutter framework initialization | All |
| 2 | `LoggerService` | Native logging bridge | All |
| 3 | `NotificationFactory` | Timezone + notification system | All |
| 4 | `HomeWidget` | App Group for widget data sharing | iOS |
| 5 | `_restoreUserReminder()` | Restore daily billing reminders | All |
| 6 | `ReminderMonitorService` | Monitor app lifecycle for reminders | All |
| 7 | `ProviderContainer` | Riverpod dependency injection | All |
| 8 | `_initializeAppMode()` | Load local/cloud mode from prefs | All |
| 9 | `AccountMigrationService` | Execute v1.15.0 schema migration | All |
| 10 | `SeedService` | Migrate transfer transactions (v2.7.1) | All |
| 11 | `WidgetManager` | Register widget interaction callbacks | All |
| 12 | `ScreenshotMonitorService` | Restore auto-billing from screenshots | Android |
| 13 | `ImageShareHandlerService` | Handle image sharing intent | Android |
| 14 | `AppLinkService` | URL scheme listener (beecount://) | All |

**Sources:** [lib/main.dart:30-111](), [lib/main.dart:155-218]()

### AppMode Initialization

The app supports dual-mode data access (local SQLite or cloud Supabase). Mode selection must occur before any repository access:

```mermaid
graph LR
    A["_initializeAppMode()"] --> B["SharedPreferences.getInstance()"]
    B --> C["prefs.getString('app_mode')"]
    C --> D{"Mode String?"}
    D -->|"'local'"| E["AppMode.local"]
    D -->|"'cloud'"| F["AppMode.cloud"]
    D -->|null| E
    E --> G["appModeProvider.notifier.switchMode()"]
    F --> G
    G --> H["repositoryProvider ready"]
```

**Sources:** [lib/main.dart:220-243](), [lib/providers/cloud_mode_providers.dart]()

### Migration Execution

The app automatically executes database migrations at startup using an idempotent approach:

**v1.15.0 Account Migration** - Separates accounts from ledgers:
```mermaid
graph TB
    A["_autoMigrateToV2()"] --> B["BeeDatabase()"]
    B --> C["AccountMigrationService(db)"]
    C --> D["needsMigration()"]
    D -->|true| E["migrateToV2()"]
    D -->|false| F["Skip migration"]
    E --> G["Close database"]
    F --> G
```

**v2.7.1 Transfer Migration** - Creates virtual transfer category:
```mermaid
graph TB
    A["_autoMigrateTransferTransactions()"] --> B["BeeDatabase()"]
    B --> C["SeedService.migrateTransferTransactions()"]
    C --> D["Check for unmigrated transfers"]
    D -->|found| E["Create transfer category"]
    E --> F["Update transaction.categoryId"]
    D -->|none| G["Skip"]
    F --> H["Close database"]
    G --> H
```

**Sources:** [lib/main.dart:245-294](), [lib/services/data/migration_service.dart](), [lib/services/data/seed_service.dart]()

### Platform-Specific Setup

#### Android Screenshot Monitoring

Restores the auto-billing service that monitors the screenshot directory:

```mermaid
graph LR
    A["_restoreScreenshotMonitor()"] --> B["ScreenshotMonitorService(container)"]
    B --> C["isEnabled()"]
    C -->|true| D["enable()"]
    D --> E["Start FileObserver"]
    E --> F["Monitor DCIM/Screenshots"]
    F --> G["Auto-extract bill info"]
```

**Sources:** [lib/main.dart:190-218](), [lib/services/platform/screenshot_monitor_service.dart]()

#### iOS App Group Configuration

Enables data sharing between main app and home widget:

```dart
// Required for widget data updates
if (Platform.isIOS) {
  await HomeWidget.setAppGroupId('group.com.tntlikely.beecount');
}
```

**Sources:** [lib/main.dart:44-51]()

### URL Scheme Listener

The app registers a global listener for `beecount://` URLs to support quick actions and shortcuts:

```mermaid
graph TB
    A["_setupUrlListener()"] --> B["AppLinks()"]
    B --> C["AppLinkService(container)"]
    C --> D["Set onNavigate callback"]
    D --> E["Listen to uriLinkStream"]
    E --> F{"URL received"}
    F -->|"beecount://voice"| G["Voice billing"]
    F -->|"beecount://image"| H["Image billing"]
    F -->|"beecount://camera"| I["Camera billing"]
    F -->|"beecount://ai-chat"| J["AI Chat"]
    F -->|"beecount://add?..."| K["Auto billing with params"]
```

**Sources:** [lib/main.dart:314-354](), [lib/services/platform/app_link_service.dart]()

---

## BeeApp Widget Structure

### Main Widget Hierarchy

The `BeeApp` widget in [lib/app.dart:27-545]() serves as the root application widget after initialization completes:

```mermaid
graph TB
    MainApp["MainApp - MaterialApp"] --> Init{"appInitStateProvider"}
    Init -->|splash| Splash["SplashPage"]
    Init -->|ready| BeeApp["BeeApp"]
    
    BeeApp --> Stack["Stack"]
    Stack --> Scaffold["Scaffold"]
    Stack --> CenterBtn["_buildCenterButton()"]
    Stack --> DevBtn["Dev theme switcher - kDebugMode"]
    
    Scaffold --> IndexedStack["IndexedStack"]
    Scaffold --> BottomBar["_BeeBottomBar"]
    
    IndexedStack --> Home["HomePage - index 0"]
    IndexedStack --> Analytics["AnalyticsPage - index 1"]
    IndexedStack --> Discover["DiscoverPage - index 2"]
    IndexedStack --> Mine["MinePage - index 3"]
    
    CenterBtn --> FAB["Floating Action Button"]
    FAB -->|tap| TransEditor["TransactionEditorPage"]
    FAB -->|long press| SpeedDial["_SpeedDialOverlay"]
    
    SpeedDial --> Camera["ImageBillingHelper.openCamera"]
    SpeedDial --> Gallery["ImageBillingHelper.pickImage"]
    SpeedDial --> Voice["VoiceBillingHelper.start"]
```

**Sources:** [lib/app.dart:27-545]()

### Navigation System

Bottom tab navigation is managed through the `bottomTabIndexProvider`:

```mermaid
graph LR
    A["_BeeBottomBar"] --> B["User taps tab"]
    B --> C["onTabTap(index)"]
    C --> D{"Double tap?"}
    D -->|yes, index==0| E["homeScrollToTopProvider++"]
    D -->|no| F["bottomTabIndexProvider.state = index"]
    F --> G["IndexedStack rebuilds"]
    G --> H["Display page at index"]
```

**Double-tap detection logic:**
- Last tap time tracked in `_lastTapTime` 
- Last tap index tracked in `_lastTappedIndex`
- Timeout: 300ms between taps
- Only triggers scroll-to-top on home page (index 0)

**Sources:** [lib/app.dart:489-509](), [lib/providers/ui_state_providers.dart]()

### FAB Speed Dial Interaction

The center floating action button supports two interaction modes:

**Tap Mode:**
```dart
onTap: () {
  Navigator.push(
    context,
    MaterialPageRoute(
      builder: (_) => TransactionEditorPage(
        initialKind: 'expense',
        quickAdd: true,
      ),
    ),
  );
}
```

**Long Press Mode:**
```mermaid
graph TB
    A["onLongPressStart"] --> B["_isOpen = true"]
    B --> C["_expandController.forward()"]
    C --> D["_showOverlay()"]
    D --> E["Display _SpeedDialOverlay"]
    E --> F["User moves finger"]
    F --> G["onLongPressMoveUpdate"]
    G --> H["_updateHoveredIndex()"]
    H --> I{"Finger over action?"}
    I -->|yes| J["Highlight action"]
    I -->|no| K["No highlight"]
    J --> L["onLongPressEnd"]
    K --> L
    L --> M{"hoveredIndex != null?"}
    M -->|yes| N["Execute action.onTap()"]
    M -->|no| O["Cancel"]
    N --> P["Close overlay"]
    O --> P
```

The overlay uses polar coordinates to position three actions at 210°, 270°, and 330° around the center button at 85px distance.

**Sources:** [lib/app.dart:214-374](), [lib/app.dart:845-969]()

### App Lifecycle Management

The `BeeApp` widget implements `WidgetsBindingObserver` to respond to lifecycle events:

```mermaid
graph LR
    A["AppLifecycleState.resumed"] --> B["didChangeAppLifecycleState()"]
    B --> C["_updateWidget()"]
    C --> D["Read repositoryProvider"]
    D --> E["Read currentLedgerIdProvider"]
    E --> F["Read primaryColorProvider"]
    F --> G["WidgetManager.updateWidget()"]
    G --> H["Update home widget data"]
```

**Sources:** [lib/app.dart:376-397]()

### AppLink Action Handling

The app listens to the `pendingAppLinkActionProvider` to handle deep links:

```mermaid
graph TB
    A["App receives beecount:// URL"] --> B["AppLinkService.handleUrl()"]
    B --> C["pendingAppLinkActionProvider.state = action"]
    C --> D["BeeApp._setupAppLinkListener()"]
    D --> E{"mounted?"}
    E -->|yes| F["_handleAppLinkAction()"]
    E -->|no| G["Skip"]
    F --> H{"Action type?"}
    H -->|voice| I["VoiceBillingHelper.startVoiceBilling()"]
    H -->|image| J["ImageBillingHelper.pickImageForBilling()"]
    H -->|camera| K["ImageBillingHelper.openCameraForBilling()"]
    H -->|aiChat| L["Navigate to AIChatPage"]
    I --> M["Clear pendingAppLinkActionProvider"]
    J --> M
    K --> M
    L --> M
```

**Debouncing:** Actions are debounced with a 1-second cooldown using `_isHandlingAppLink` static flag and `_lastAppLinkHandleTime` timestamp to prevent duplicate execution.

**Sources:** [lib/app.dart:107-185]()

---

## State Management with Riverpod

### Provider Architecture

BeeCount uses Riverpod 2.5.1 for declarative state management. Providers are organized into several categories:

```mermaid
graph TB
    subgraph "Provider Categories"
        UI["UI State Providers<br/>ui_state_providers.dart"]
        Theme["Theme Providers<br/>theme_providers.dart"]
        DB["Database Providers<br/>database_providers.dart"]
        Cloud["Cloud Mode Providers<br/>cloud_mode_providers.dart"]
        Font["Font Scale Provider<br/>font_scale_provider.dart"]
    end
    
    subgraph "Core Services"
        Repo["repositoryProvider<br/>BaseRepository"]
        AppMode["appModeProvider<br/>AppModeNotifier"]
        Ledger["currentLedgerIdProvider<br/>int"]
    end
    
    UI --> Repo
    DB --> Repo
    Cloud --> Repo
    Repo --> AppMode
    DB --> Ledger
    
    subgraph "UI Consumption"
        Watch["ref.watch() - Rebuilds on change"]
        Read["ref.read() - One-time read"]
        Listen["ref.listen() - Side effects"]
    end
    
    UI -.-> Watch
    Theme -.-> Watch
    DB -.-> Watch
```

**Sources:** [lib/providers.dart](), [lib/providers/ui_state_providers.dart](), [lib/providers/theme_providers.dart]()

### Provider Types and Usage Patterns

#### StateProvider - Simple Mutable State

Used for UI flags, counters, and simple state:

```dart
// Definition
final bottomTabIndexProvider = StateProvider<int>((ref) => 0);

// Usage - Watching (rebuilds widget)
final idx = ref.watch(bottomTabIndexProvider);

// Usage - Mutation
ref.read(bottomTabIndexProvider.notifier).state = 2;
```

**Examples:**
- `bottomTabIndexProvider` - Current tab index
- `homeScrollToTopProvider` - Trigger for scroll-to-top
- `ledgerListRefreshProvider` - Counter to force ledger list refresh

**Sources:** [lib/providers/ui_state_providers.dart]()

#### FutureProvider - Async Data Loading

Used for one-time async operations:

```dart
// Definition
final accountFeatureEnabledProvider = FutureProvider<bool>((ref) async {
  final prefs = await SharedPreferences.getInstance();
  return prefs.getBool('account_feature_enabled') ?? false;
});

// Usage with AsyncValue
final accountFeatureAsync = ref.watch(accountFeatureEnabledProvider);
return accountFeatureAsync.when(
  data: (enabled) => enabled ? Widget1() : Widget2(),
  loading: () => CircularProgressIndicator(),
  error: (e, st) => ErrorWidget(e),
);
```

**Examples:**
- `ledgerByIdProvider(int id)` - Fetch single ledger
- `accountFeatureEnabledProvider` - Check feature flag

**Sources:** [lib/providers.dart](), [lib/widgets/biz/amount_editor_sheet.dart:426-450]()

#### StreamProvider - Reactive Data Streams

Used for real-time data updates from Drift database:

```dart
// Definition
final allTagsProvider = StreamProvider<List<Tag>>((ref) {
  final repo = ref.watch(repositoryProvider);
  return repo.watchAllTags();
});

// Usage with valueOrNull
final allTagsAsync = ref.watch(allTagsProvider);
final allTags = allTagsAsync.valueOrNull ?? [];
```

**Key pattern:** Using `valueOrNull` prevents UI flicker during loading states by retaining the last known value.

**Examples:**
- `allTagsProvider` - Watch all tags
- `transactionAttachmentsProvider(int id)` - Watch transaction attachments

**Sources:** [lib/widgets/biz/amount_editor_sheet.dart:667-684]()

#### StateNotifierProvider - Complex State Logic

Used for state with complex business logic:

```dart
// Definition
class AppModeNotifier extends StateNotifier<AppMode> {
  AppModeNotifier() : super(AppMode.local);
  
  Future<void> switchMode(AppMode mode) async {
    state = mode;
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('app_mode', mode.toString());
    // Notify listeners
  }
}

final appModeProvider = StateNotifierProvider<AppModeNotifier, AppMode>(
  (ref) => AppModeNotifier(),
);
```

**Sources:** [lib/providers/cloud_mode_providers.dart]()

### Provider Dependency Chains

Providers can depend on other providers, creating reactive update chains:

```mermaid
graph TB
    A["appModeProvider<br/>StateNotifier<AppMode>"] --> B["repositoryProvider<br/>BaseRepository"]
    B --> C{"AppMode?"}
    C -->|local| D["LocalRepository<br/>Drift/SQLite"]
    C -->|cloud| E["CloudRepository<br/>Supabase API"]
    
    F["currentLedgerIdProvider<br/>StateProvider<int>"] --> G["Transaction queries"]
    B --> G
    G --> H["UI widgets"]
    
    I["primaryColorProvider<br/>StateProvider<Color>"] --> J["Theme.copyWith()"]
    J --> H
    
    K["themeModeProvider<br/>StateProvider<ThemeMode>"] --> J
```

**Sources:** [lib/providers.dart](), [lib/providers/cloud_mode_providers.dart]()

### Common Consumption Patterns

#### Pattern 1: Watch with Rebuild

```dart
@override
Widget build(BuildContext context, WidgetRef ref) {
  final idx = ref.watch(bottomTabIndexProvider);
  return IndexedStack(index: idx, children: _pages);
}
```

**Sources:** [lib/app.dart:458-486]()

#### Pattern 2: Read without Rebuild

```dart
onTap: () {
  ref.read(bottomTabIndexProvider.notifier).state = index;
}
```

**Sources:** [lib/app.dart:507]()

#### Pattern 3: Listen for Side Effects

```dart
ref.listenManual<AppLinkAction?>(
  pendingAppLinkActionProvider,
  (previous, next) {
    if (next != null && mounted) {
      _handleAppLinkAction(context, next);
    }
  },
  fireImmediately: true,
);
```

**Sources:** [lib/app.dart:110-123]()

#### Pattern 4: Provider Overrides (Testing)

```dart
final container = ProviderContainer(
  overrides: [
    repositoryProvider.overrideWithValue(mockRepository),
  ],
);
```

**Sources:** [lib/main.dart:72]()

### ProviderObserver for Widget Updates

The app uses a custom `ProviderObserver` to trigger home widget updates when the current ledger changes:

```dart
class _WidgetUpdateObserver extends ProviderObserver {
  @override
  void didUpdateProvider(
    ProviderBase provider,
    Object? previousValue,
    Object? newValue,
    ProviderContainer container,
  ) {
    if (provider == currentLedgerIdProvider && newValue != null) {
      _updateWidgetOnStart(container);
    }
  }
}
```

**Sources:** [lib/main.dart:113-143]()

---

## Theme System and Design Tokens

### BeeTheme Structure

The app defines separate light and dark themes using `ThemeData` in `lib/theme.dart`. Both themes are created through factory methods that adapt to the current platform:

```mermaid
graph TB
    A["BeeTheme"] --> B["lightTheme(platform)"]
    A --> C["darkTheme(platform)"]
    
    B --> D{"Platform?"}
    D -->|iOS| E["CupertinoThemeData"]
    D -->|Android| F["Material3 ThemeData"]
    
    C --> G{"Platform?"}
    G -->|iOS| H["CupertinoThemeData - dark"]
    G -->|Android| I["Material3 ThemeData - dark"]
    
    B --> J["TextTheme with platform fonts"]
    C --> J
    J --> K{"Platform?"}
    K -->|iOS| L["San Francisco"]
    K -->|Android| M["Roboto"]
```

**Sources:** [lib/theme.dart]()

### Dynamic Primary Color

The app supports runtime theme color changes through `primaryColorProvider`:

```dart
// Load saved color
final primaryColorProvider = StateProvider<Color>((ref) {
  // Default color loaded from SharedPreferences
  return Color(0xFF6366F1); // Indigo by default
});

// Apply to theme
final theme = base.copyWith(
  colorScheme: base.colorScheme.copyWith(primary: primary),
  primaryColor: primary,
  floatingActionButtonTheme: base.floatingActionButtonTheme.copyWith(
    backgroundColor: primary,
  ),
  // ... other components
);
```

**Sources:** [lib/main.dart:400-453](), [lib/providers/theme_providers.dart]()

### BeeTokens Design System

`BeeTokens` provides semantic color tokens that adapt to light/dark mode:

```mermaid
graph LR
    subgraph "BeeTokens API"
        A["BeeTokens.textPrimary(context)"] --> B{"isDark?"}
        B -->|true| C["Color(0xFFE5E7EB)"]
        B -->|false| D["Color(0xFF111827)"]
        
        E["BeeTokens.surfaceKey(context)"] --> F{"isDark?"}
        F -->|true| G["Color(0xFF2C2C2E)"]
        F -->|false| H["Color(0xFFF5F5F5)"]
    end
```

**Token Categories:**

| Category | Purpose | Light Example | Dark Example |
|----------|---------|---------------|--------------|
| `textPrimary` | Primary text | `#111827` | `#E5E7EB` |
| `textSecondary` | Secondary text | `#6B7280` | `#9CA3AF` |
| `textTertiary` | Disabled/placeholder | `#D1D5DB` | `#4B5563` |
| `surfaceKey` | Keyboard keys | `#F5F5F5` | `#2C2C2E` |
| `surfaceKeySecondary` | Operator keys | `#E5E7EB` | `#3A3A3C` |
| `surfaceInput` | Input backgrounds | `#F3F4F6` | `#2C2C2E` |
| `surfaceChip` | Chip backgrounds | `#F3F4F6` | `#2C2C2E` |
| `surfaceElevated` | Elevated surfaces | `#FFFFFF` | `#1C1C1E` |
| `surfaceDisabled` | Disabled states | `#D1D5DB` | `#3A3A3C` |
| `border` | Borders | `#E5E7EB` | `#3A3A3C` |
| `iconSecondary` | Secondary icons | `#9CA3AF` | `#6B7280` |

**Usage in widgets:**

```dart
TextField(
  style: TextStyle(color: BeeTokens.textPrimary(context)),
  decoration: InputDecoration(
    filled: true,
    fillColor: BeeTokens.surfaceInput(context),
    hintStyle: TextStyle(color: BeeTokens.textTertiary(context)),
  ),
)
```

**Sources:** [lib/styles/tokens.dart](), [lib/widgets/biz/amount_editor_sheet.dart:252-270]()

### ThemeMode Management

Users can toggle between light, dark, and system-default modes:

```dart
final themeModeProvider = StateProvider<ThemeMode>((ref) {
  // Load from SharedPreferences
  // Options: ThemeMode.light, ThemeMode.dark, ThemeMode.system
  return ThemeMode.system;
});

// Usage in MaterialApp
MaterialApp(
  theme: lightTheme,
  darkTheme: darkTheme,
  themeMode: ref.watch(themeModeProvider),
  // ...
)
```

**Debug mode shortcut:** In debug builds, a floating action button in the bottom-right allows quick theme toggling.

**Sources:** [lib/main.dart:514-540](), [lib/providers/theme_providers.dart]()

### Font Scaling System

The app implements custom font scaling with system font scale clamping:

```mermaid
graph LR
    A["System TextScaler"] --> B["Clamp(0.85, 1.15)"]
    B --> C["User Custom Scale<br/>fontScaleProvider"]
    C --> D["Combined Scale = clamped * custom"]
    D --> E["TextScaler.linear(combined)"]
    E --> F["MediaQuery.copyWith(textScaler)"]
```

**Purpose:** Prevents UI overflow on devices with large system font sizes (>1.15) while still respecting user preference.

**Persistence:** User's custom scale factor is persisted via `fontScaleInitProvider`:

```dart
final fontScaleInitProvider = FutureProvider<void>((ref) async {
  final prefs = await SharedPreferences.getInstance();
  final saved = prefs.getDouble('font_scale') ?? 1.0;
  ref.read(fontScaleProvider.notifier).state = saved;
});
```

**Sources:** [lib/main.dart:454-464](), [lib/providers/font_scale_provider.dart]()

### Localization Integration

Theme text styles work with the localization system:

```dart
onGenerateTitle: (context) => AppLocalizations.of(context).appTitle,
localizationsDelegates: const [
  AppLocalizations.delegate,
  GlobalMaterialLocalizations.delegate,
  GlobalWidgetsLocalizations.delegate,
  GlobalCupertinoLocalizations.delegate,
],
supportedLocales: const [
  Locale('en'),
  Locale('zh'),
  Locale('zh', 'TW'),
],
```

For details on the localization system, see [Internationalization System](#2).

**Sources:** [lib/main.dart:467-488]()

---

## Cross-Platform Considerations

### Platform Detection Patterns

```dart
import 'dart:io';

// Feature gating
if (Platform.isIOS) {
  await HomeWidget.setAppGroupId('group.com.tntlikely.beecount');
}

if (Platform.isAndroid) {
  _setupImageShareHandler(container);
}
```

**Sources:** [lib/main.dart:46](), [lib/main.dart:99]()

### Android-Specific Features

- **Screenshot monitoring** - Auto-billing from DCIM/Screenshots
- **Image sharing intent** - Handle `android.intent.action.SEND` for images
- **APK in-app updates** - Direct download and install mechanism
- **Home widget** - Native Android AppWidget
- **Permission handling** - Runtime permissions for storage, camera, microphone

**Manifest configuration:** [android/app/src/main/AndroidManifest.xml:1-155]()

### iOS-Specific Features

- **App Group** - `group.com.tntlikely.beecount` for widget data sharing
- **iCloud Drive sync** - Zero-config cloud storage
- **StoreKit integration** - In-app purchases
- **Home widget** - WidgetKit integration
- **Quick Actions** - 3D Touch / Haptic Touch shortcuts

**Podfile dependencies:** [ios/Podfile.lock:1-361]()

### Shared Platform APIs

Both platforms support:
- URL schemes (`beecount://`)
- Deep linking (`app_links` package)
- Local notifications (`flutter_local_notifications`)
- File picker and image picker
- OCR via Google MLKit
- Voice recording

---

## Key Architectural Patterns

### Pattern: Layered Architecture

```mermaid
graph TB
    UI["UI Layer<br/>Pages, Widgets"] --> State["State Layer<br/>Riverpod Providers"]
    State --> Service["Service Layer<br/>Business Logic"]
    Service --> Data["Data Layer<br/>Repository Pattern"]
    Data --> Storage["Storage Layer<br/>Drift/Supabase"]
```

### Pattern: Repository Abstraction

```dart
final repositoryProvider = Provider<BaseRepository>((ref) {
  final mode = ref.watch(appModeProvider);
  return mode == AppMode.local 
    ? LocalRepository(db) 
    : CloudRepository(supabase);
});
```

See [Data Layer](#4) for complete repository documentation.

### Pattern: Service Locator via ProviderContainer

```dart
// Global container in main.dart
final container = ProviderContainer();

// Pass to platform services
_setupImageShareHandler(container);

// Services can access providers
final repo = container.read(repositoryProvider);
```

**Sources:** [lib/main.dart:72]()

### Pattern: Observer for Side Effects

```dart
runApp(ProviderScope(
  parent: container,
  observers: const [_WidgetUpdateObserver()],
  child: const MainApp(),
));
```

**Sources:** [lib/main.dart:106-110]()

---

## Summary

BeeCount's architecture follows these principles:

1. **Strict initialization order** - Platform services, migrations, and data providers are initialized before UI
2. **Reactive state management** - Riverpod providers create declarative data flows from persistence to UI
3. **Platform-aware design** - iOS and Android features are gracefully gated with appropriate fallbacks
4. **Separation of concerns** - Clear boundaries between UI, state, services, and data layers
5. **Design token system** - Semantic color tokens (`BeeTokens`) ensure consistent theming across light/dark modes

The entry point establishes all platform services, executes migrations, and creates the provider container. The `BeeApp` widget provides bottom tab navigation with a custom FAB speed dial. Riverpod connects UI to data through providers that adapt based on `AppMode` (local/cloud). The theme system supports dynamic primary colors and font scaling while respecting platform conventions.

---

