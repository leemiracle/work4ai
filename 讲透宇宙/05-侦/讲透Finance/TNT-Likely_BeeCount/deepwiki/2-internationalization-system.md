<!-- source: DeepWiki mcp.deepwiki.com · repo TNT-Likely/BeeCount · page 2 Internationalization System · fetched 2026-11-12 -->

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/l10n/app_en.arb](lib/l10n/app_en.arb)
- [lib/l10n/app_localizations.dart](lib/l10n/app_localizations.dart)
- [lib/l10n/app_localizations_en.dart](lib/l10n/app_localizations_en.dart)
- [lib/l10n/app_localizations_zh.dart](lib/l10n/app_localizations_zh.dart)
- [lib/l10n/app_zh.arb](lib/l10n/app_zh.arb)
- [lib/l10n/app_zh_TW.arb](lib/l10n/app_zh_TW.arb)

</details>



## Purpose and Scope

This document describes BeeCount's internationalization (i18n) system, which provides comprehensive multi-language support for 3 languages (English, Simplified Chinese, Traditional Chinese) with 400+ translation keys. The system uses Flutter's `intl` package and ARB (Application Resource Bundle) files for code generation and runtime locale resolution. This page covers the architecture, translation file structure, code generation pipeline, and usage patterns across all features including transactions, analytics, AI features, cloud sync, and settings.

---

## System Architecture

The i18n system follows Flutter's standard localization pattern with ARB (Application Resource Bundle) files as the source of truth. The `intl` package generates type-safe Dart code from these files, creating an abstract base class and concrete implementations for each supported locale.

### Core Components Diagram

```mermaid
graph TB
    subgraph "ARB Source Files"
        ARB_EN["app_en.arb<br/>English<br/>400+ keys"]
        ARB_ZH["app_zh.arb<br/>简体中文<br/>400+ keys"]
        ARB_ZH_TW["app_zh_TW.arb<br/>繁體中文<br/>400+ keys"]
    end
    
    subgraph "Code Generation"
        IntlGen["flutter gen-l10n<br/>intl package<br/>Generates from ARB"]
    end
    
    subgraph "Generated Dart Classes"
        BaseClass["AppLocalizations<br/>abstract class<br/>400+ getter methods"]
        ImplEN["AppLocalizationsEn<br/>extends AppLocalizations"]
        ImplZH["AppLocalizationsZh<br/>extends AppLocalizations"]
        ImplZH_TW["AppLocalizationsZhTw<br/>extends AppLocalizations"]
    end
    
    subgraph "Runtime Resolution"
        Delegate["_AppLocalizationsDelegate<br/>LocalizationsDelegate<AppLocalizations>"]
        MaterialApp["MaterialApp<br/>localizationsDelegates<br/>supportedLocales"]
        ContextLookup["AppLocalizations.of(context)<br/>Returns locale-specific instance"]
    end
    
    ARB_EN --> IntlGen
    ARB_ZH --> IntlGen
    ARB_ZH_TW --> IntlGen
    
    IntlGen --> BaseClass
    BaseClass --> ImplEN
    BaseClass --> ImplZH
    BaseClass --> ImplZH_TW
    
    BaseClass --> Delegate
    Delegate --> MaterialApp
    MaterialApp --> ContextLookup
```

**Sources**: [lib/l10n/app_localizations.dart:64-97](), [lib/l10n/app_localizations_zh.dart:1-10](), [lib/l10n/app_localizations_en.dart:1-10](), [lib/l10n/app_zh.arb:1-10](), [lib/l10n/app_en.arb:1-10]()

---

## Code Generation Pipeline

The code generation process is configured via `l10n.yaml` (implicit) and runs as part of `flutter pub get` or manually via `flutter gen-l10n`.

### Generated File Structure

| File | Purpose | Generated From |
|------|---------|----------------|
| `app_localizations.dart` | Abstract base class with 400+ getter declarations and static delegate | N/A (framework) |
| `app_localizations_en.dart` | English implementation extending `AppLocalizations` | `app_en.arb` |
| `app_localizations_zh.dart` | Simplified Chinese implementation | `app_zh.arb` |
| `app_localizations_zh_TW.dart` | Traditional Chinese implementation | `app_zh_TW.arb` |

### Base Class Structure

The `AppLocalizations` abstract class ([lib/l10n/app_localizations.dart:64-97]()) provides:
- Static `delegate` property returning `_AppLocalizationsDelegate` ([lib/l10n/app_localizations.dart:73]())
- Static `localizationsDelegates` list including `GlobalMaterialLocalizations.delegate`, `GlobalCupertinoLocalizations.delegate`, and `GlobalWidgetsLocalizations.delegate` ([lib/l10n/app_localizations.dart:85-90]())
- Static `supportedLocales` list of 3 `Locale` objects ([lib/l10n/app_localizations.dart:93-97]())
- Static `of(BuildContext context)` method for accessing translations ([lib/l10n/app_localizations.dart:69-71]())
- Abstract getter methods for each translation key (400+)

```dart
// Example getters from AppLocalizations
String get appTitle;                           // Simple string
String get homeIncome;                         // Simple string
String get homeExpense;                        // Simple string
String homeYear(int year);                     // Parameterized with int
String analyticsSwitchTo(String type);         // Parameterized with String
String voiceRecordingDuration(int duration);   // Parameterized
String searchBatchModeWithCount(Object selected, Object total); // Multiple params
```

**Sources**: [lib/l10n/app_localizations.dart:64-97](), [lib/l10n/app_localizations.dart:99-650]()

---

## Locale Resolution and Delegation

```mermaid
graph TB
    MaterialApp["MaterialApp<br/>localizationsDelegates<br/>supportedLocales"]
    
    DeviceLocale["Device Locale<br/>(from OS)"]
    
    Delegate["_AppLocalizationsDelegate<br/>isSupported()<br/>load()"]
    
    LoadMethod["load(Locale locale)"]
    
    Check{{"Locale Resolution"}}
    
    ZH_TW["locale == 'zh_TW'"]
    ZH["locale.languageCode == 'zh'"]
    OtherLang["other language codes"]
    
    ImplZH_TW["AppLocalizationsZhTw('zh_TW')"]
    ImplZH["AppLocalizationsZh('zh')"]
    ImplOther["AppLocalizations{Lang}(locale)"]
    
    CanonicalizeLookup["intl.Intl.canonicalizedLocale<br/>(normalizes locale string)"]
    
    MaterialApp --> Delegate
    DeviceLocale --> Delegate
    Delegate --> LoadMethod
    LoadMethod --> Check
    
    Check --> ZH_TW
    Check --> ZH
    Check --> OtherLang
    
    ZH_TW --> ImplZH_TW
    ZH --> ImplZH
    OtherLang --> ImplOther
    
    ImplZH_TW --> CanonicalizeLookup
    ImplZH --> CanonicalizeLookup
    ImplOther --> CanonicalizeLookup
```

### Supported Locales

The system declares 3 supported locales in [lib/l10n/app_localizations.dart:93-97]():

```dart
static const List<Locale> supportedLocales = <Locale>[
  Locale('en'),      // English
  Locale('zh'),      // 简体中文 (Simplified Chinese)
  Locale('zh', 'TW') // 繁體中文 (Traditional Chinese)
];
```

### Locale Resolution Pattern

The `_AppLocalizationsDelegate` performs locale resolution through its `load()` method:

1. **Device locale is checked** against `supportedLocales`
2. **Language code matching**:
   - `Locale('en')` → loads `AppLocalizationsEn`
   - `Locale('zh')` or `Locale('zh', 'CN')` → loads `AppLocalizationsZh`
   - `Locale('zh', 'TW')` → loads `AppLocalizationsZhTw`
3. **Fallback behavior**: If device locale is unsupported (e.g., `ja`, `ko`, `fr`), Flutter falls back to the first supported locale (English)

Each implementation provides its own complete translation set of 400+ strings. The Traditional Chinese variant is not an extension of Simplified Chinese; both are independent complete implementations.

**Sources**: [lib/l10n/app_localizations.dart:93-97](), [lib/l10n/app_localizations.dart:1-10](), [lib/l10n/app_localizations_zh.dart:6-7]()

---

## Translation Key Organization

Translation keys are organized by functional area. The ARB files contain 800+ keys structured as follows:

### Key Prefix Conventions

Translation keys are organized by feature area using consistent prefixes:

| Prefix | Purpose | Example Keys | Approx. Count |
|--------|---------|--------------|---------------|
| `app*` | Application-level | `appTitle` | 1 |
| `tab*` | Bottom navigation tabs | `tabHome`, `tabAnalytics`, `tabMine`, `tabAdd` | 4 |
| `common*` | Reusable UI strings | `commonCancel`, `commonConfirm`, `commonSave`, `commonDelete`, `commonWeekdayMonday` | 30 |
| `fab*` | Floating action button | `fabActionCamera`, `fabActionGallery`, `fabActionVoice` | 4 |
| `voiceRecording*` | Voice billing feature | `voiceRecordingTitle`, `voiceRecordingPreparing`, `voiceRecordingSuccess` | 15 |
| `home*` | Home page / transaction list | `homeIncome`, `homeExpense`, `homeBalance`, `homeYear`, `homeMonth` | 15 |
| `widget*` | Home screen widgets | `widgetTodayExpense`, `widgetTodayIncome`, `widgetMonthExpense` | 5 |
| `search*` | Search and batch operations | `searchTitle`, `searchBatchMode`, `searchBatchDeleteSuccess` | 40 |
| `analytics*` | Analytics/charts page | `analyticsMonth`, `analyticsYear`, `analyticsCategoryRanking` | 15 |
| `splash*` | Splash/welcome screen | `splashAppName`, `splashSlogan`, `splashSecurityTitle` | 6 |
| `ledgers*` | Ledger management | `ledgersTitle`, `ledgersNew`, `ledgersDelete`, `ledgersClear` | 40 |
| `category*` | Category management | `categoryTitle`, `categoryExpense`, `categoryIncome`, `categoryEditTitle` | 50 |
| `icon*` | Icon picker | `iconPickerTitle`, `iconCategoryTransport`, `iconCategoryShopping` | 12 |
| `import*` | CSV/data import | `importTitle`, `importFieldDate`, `importProgress`, `importCompleted` | 30 |
| `export*` | Data export | `exportTitle`, `exportCsvHeaderType`, `exportSuccessMessage` | 20 |
| `mine*` | Settings/profile page | `mineTitle`, `mineCloud`, `mineSyncTitle`, `mineUploadTitle` | 50 |
| `cloud*` | Cloud service configuration | `cloudSupabaseUrlLabel`, `cloudWebdavUrlLabel`, `cloudTestSuccess` | 35 |
| `auth*` | Authentication | `authLogin`, `authSignup`, `authPassword`, `authErrorInvalidCredentials` | 25 |
| `language*` | Language settings | `languageTitle`, `languageChinese`, `languageEnglish`, `languageSystemDefault` | 4 |
| `deleteConfirm*` | Deletion confirmations | `deleteConfirmTitle`, `deleteConfirmMessage` | 2 |
| `annualReport*` | Annual report feature | `annualReportTitle`, `annualReportTotalDays`, `annualReportPage1Title` | 25 |
| `sharePoster*` | Share poster generation | `sharePosterAppName`, `sharePosterSlogan`, `sharePosterSave` | 30 |
| `userProfile*` | User profile posters | `userProfileJourneyYears`, `userProfileDailyAverage` | 10 |
| `personalize*` | Theme/appearance | `personalizeTitle`, `personalizeThemeHoney`, `personalizeCustomColor` | 30 |
| `appearance*` | Display settings | `appearanceThemeMode`, `appearanceAmountFormat`, `appearanceColorScheme` | 15 |
| `fontSettings*` | Font/scale settings | `fontSettingsCurrentScale`, `fontSettingsPreview` | 25 |
| `reminder*` | Notification reminders | `reminderTitle`, `reminderDailyTitle`, `reminderTestNotification` | 30 |
| `categoryDetail*` | Category detail page | `categoryDetailSummaryTitle`, `categoryDetailTotalCount` | 10 |
| `categoryMigration*` | Category migration | `categoryMigrationTitle`, `categoryMigrationConfirmMessage` | 12 |

**Total**: 400+ translation keys covering all application features.

**Sources**: [lib/l10n/app_zh.arb:1-1265](), [lib/l10n/app_en.arb:1-1100]()

### Parameterized Strings

Translation keys can include parameters using `{paramName}` placeholder syntax. The ARB file defines the parameter types using `@` metadata:

```dart
// In app_en.arb
"homeYear": "{year}",
"@homeYear": {
  "placeholders": {
    "year": {"type": "int"}
  }
},
"voiceRecordingDuration": "Duration: {duration}s",
"@voiceRecordingDuration": {
  "placeholders": {
    "duration": {"type": "int"}
  }
},
"searchBatchModeWithCount": "Batch Operations ({selected}/{total})",
"importPreviewLimit": "Showing first {shown} of {total} records"

// Generated method signatures in AppLocalizations
String homeYear(int year);
String voiceRecordingDuration(int duration);
String searchBatchModeWithCount(Object selected, Object total);
String importPreviewLimit(Object shown, Object total);
```

The code generator creates strongly-typed method parameters based on the placeholder type definitions. Common parameter types include:
- `int` for counts and years
- `String` for names, categories, and error messages
- `Object` for flexible formatting (dates, amounts, mixed types)

**Sources**: [lib/l10n/app_en.arb:35-42](), [lib/l10n/app_en.arb:108-123](), [lib/l10n/app_localizations.dart:273-277](), [lib/l10n/app_localizations.dart:501-511]()

---

## Usage in Application Code

### Accessing Translations

The standard Flutter pattern is used throughout the codebase:

```dart
// In any Widget with BuildContext
final l10n = AppLocalizations.of(context);

// Simple strings
Text(l10n.homeIncome)
Text(l10n.homeExpense)
Text(l10n.commonCancel)

// Parameterized strings
Text(l10n.homeYear(2024))
Text(l10n.analyticsSwitchTo(l10n.homeExpense))
Text(l10n.ledgersRecordsDeleted(42))
```

### Integration with MaterialApp

The app's `MaterialApp` widget (typically in `main.dart`) must include:

```dart
MaterialApp(
  localizationsDelegates: AppLocalizations.localizationsDelegates,
  supportedLocales: AppLocalizations.supportedLocales,
  // ... other properties
)
```

This enables:
- Automatic locale detection from device settings
- Fallback to default locale (English) if device locale is unsupported
- Integration with Material, Cupertino, and Widgets localizations

**Sources**: [lib/l10n/app_localizations.dart:22-33](), [lib/l10n/app_localizations.dart:74-76]()

---

## Feature-Specific String Categories

### Voice Recording Localization

The voice billing feature demonstrates comprehensive localization with state-specific messages:

```mermaid
graph TB
    VoiceDialog["Voice Recording Dialog"]
    
    States["Recording States"]
    Preparing["voiceRecordingPreparing<br/>准备录音..."]
    InProgress["voiceRecordingInProgress<br/>正在录音..."]
    Processing["voiceRecordingProcessing<br/>正在识别..."]
    Duration["voiceRecordingDuration(int)<br/>录音时长: X秒"]
    
    Results["Result Messages"]
    Success["voiceRecordingSuccess<br/>语音记账成功"]
    NoInfo["voiceRecordingNoInfo<br/>未识别到记账信息"]
    NoLedger["voiceRecordingNoLedger<br/>未找到当前账本"]
    
    Errors["Error Messages"]
    PermDenied["voiceRecordingPermissionDenied<br/>需要麦克风权限才能录音"]
    StartFailed["voiceRecordingStartFailed(error)<br/>启动录音失败: {error}"]
    RecordFailed["voiceRecordingFailed(error)<br/>录音失败: {error}"]
    
    VoiceDialog --> States
    VoiceDialog --> Results
    VoiceDialog --> Errors
    
    States --> Preparing
    States --> InProgress
    States --> Processing
    States --> Duration
    
    Results --> Success
    Results --> NoInfo
    Results --> NoLedger
    
    Errors --> PermDenied
    Errors --> StartFailed
    Errors --> RecordFailed
```

**Sources**: [lib/l10n/app_zh.arb:24-78](), [lib/l10n/app_en.arb:27-81](), [lib/l10n/app_localizations.dart:249-343]()

### Search and Batch Operations

Batch operations use parameterized strings for dynamic counts:

| Key | English | Chinese | Parameters |
|-----|---------|---------|------------|
| `searchBatchModeWithCount` | "Batch Operations ({selected}/{total})" | "批量操作 ({selected}/{total})" | selected, total |
| `searchBatchDeleteConfirmMessage` | "Delete {count} transactions?" | "确定要删除选中的 {count} 笔记账吗?" | count |
| `searchBatchDeleteSuccess` | "Successfully deleted {count} transactions" | "成功删除 {count} 笔记账" | count |
| `searchBatchSetNoteSuccess` | "Set note for {count} transactions" | "成功为 {count} 笔记账设置备注" | count |

**Sources**: [lib/l10n/app_zh.arb:131-222](), [lib/l10n/app_en.arb:148-178]()

### Cloud Sync Status Messages

The cloud sync system uses 8 distinct status strings to describe synchronization state:

| Status Key | English | Chinese | When Displayed |
|------------|---------|---------|----------------|
| `mineSyncNotLoggedIn` | "Not logged in" | "未登录" | No auth credentials |
| `mineSyncNotConfigured` | "Cloud not configured" | "未配置云端" | No service selected |
| `mineSyncNoRemote` | "No cloud backup" | "云端暂无备份" | Cloud empty |
| `mineSyncInSync` | "Synced (local {count} records)" | "已同步 (本地{count}条)" | Data matches |
| `mineSyncLocalNewer` | "Local newer (upload recommended)" | "本地较新 (建议上传)" | Local has changes |
| `mineSyncCloudNewer` | "Cloud newer (download recommended)" | "云端较新 (建议下载)" | Cloud has changes |
| `mineSyncDifferent` | "Local and cloud differ" | "本地与云端不同步" | Conflict state |
| `mineSyncError` | "Failed to get status" | "状态获取失败" | Network/API error |

**Sources**: [lib/l10n/app_zh.arb:509-527](), [lib/l10n/app_en.arb:564-582](), [lib/l10n/app_localizations.dart:1221-1258]()

### Annual Report Localization

The annual report feature uses parameterized strings for year-specific content:

```dart
// Report page titles with year parameter
annualReportSubtitle(2024)      // "回顾你的2024年财务足迹"
annualReportPage1Subtitle(2024) // "2024年记账之旅"
annualReportNoData(2024)        // "暂无2024年数据"

// Achievement descriptions with count parameters
annualReportAchievementConsistentDesc(365) // "连续记账超过365天"
annualReportAchievementDetailDesc(500)     // "记账笔数超过500笔"
```

**Sources**: [lib/l10n/app_zh.arb:349-414](), [lib/l10n/app_en.arb:404-471]()

---

## Adding New Translations

To add a new translation key or language:

### Adding a New Key

1. **Add to English ARB** (source of truth): Edit `lib/l10n/app_en.arb`
   ```json
   "myNewKey": "My English Translation",
   "@myNewKey": {
     "description": "Optional description for translators"
   }
   ```

2. **Add to All Language ARBs**: Edit `app_zh.arb`, `app_ja.arb`, `app_ko.arb`, etc.
   ```json
   "myNewKey": "我的中文翻译"
   ```

3. **Run Code Generation**: Execute `flutter pub get` or `flutter gen-l10n`

4. **Use in Code**: Access via `AppLocalizations.of(context).myNewKey`

### Adding a Parameterized Key

```json
// In app_en.arb
"myParameterizedKey": "Hello {name}, you have {count} items",
"@myParameterizedKey": {
  "placeholders": {
    "name": {
      "type": "String"
    },
    "count": {
      "type": "int"
    }
  }
}
```

This generates: `String myParameterizedKey(String name, int count)`

### Adding a New Language

To add support for a new language (e.g., Japanese):

1. **Create New ARB File**: Create `lib/l10n/app_ja.arb` with all 400+ keys translated
   ```json
   {
     "@@locale": "ja",
     "appTitle": "蜂の記帳",
     "homeIncome": "収入",
     "homeExpense": "支出",
     ...
   }
   ```

2. **Run Code Generation**: Execute `flutter gen-l10n` or `flutter pub get`
   - Generates `lib/l10n/app_localizations_ja.dart`
   - Extends `AppLocalizations` abstract class
   - Automatically added to `supportedLocales` list

3. **Verify Generation**: Check that `AppLocalizations.supportedLocales` now includes `Locale('ja')`

4. **Test Locale Switching**: Change device language to Japanese or set locale programmatically

The system automatically updates `MaterialApp.localizationsDelegates` and `supportedLocales` based on detected ARB files.

**Sources**: [lib/l10n/app_en.arb:1-10](), [lib/l10n/app_zh.arb:1-10](), [lib/l10n/app_localizations.dart:85-97]()

---

## Translation Coverage and Statistics

### Language Coverage

| Language | File | Locale Code | Translation Keys | Status |
|----------|------|-------------|------------------|--------|
| English | `app_en.arb` | `en` | 400+ | Complete (Base) |
| Simplified Chinese | `app_zh.arb` | `zh` | 400+ | Complete |
| Traditional Chinese | `app_zh_TW.arb` | `zh_TW` | 400+ | Complete |

All three languages have complete, independent translation sets. English serves as the base language for code generation.

### Feature Area Coverage

Translation keys provide comprehensive coverage across all application features:

| Feature Area | Key Prefixes | Approx. Keys | Coverage Examples |
|--------------|--------------|--------------|-------------------|
| **Core Navigation** | `app*`, `tab*` | 5 | App title, tab labels |
| **Common UI** | `common*` | 30 | Buttons, dialogs, weekdays, confirmation actions |
| **Transaction Input** | `fab*`, `voiceRecording*` | 19 | Camera, gallery, voice input, recording states |
| **Home/Transactions** | `home*`, `widget*` | 20 | Income/expense display, year/month selectors, widgets |
| **Search & Batch** | `search*` | 40 | Search UI, batch operations, filters, count messages |
| **Analytics** | `analytics*` | 15 | Chart periods, rankings, swipe hints |
| **Ledger Management** | `ledgers*` | 40 | Create/delete/switch ledgers, cloud sync indicators |
| **Categories** | `category*`, `icon*` | 62 | CRUD operations, subcategories, migration, icon picker |
| **Data Import/Export** | `import*`, `export*` | 50 | Field mapping, progress tracking, CSV headers |
| **Cloud Sync** | `cloud*`, `mine*` (sync) | 85 | Service configuration, sync status (8 states), auth |
| **Authentication** | `auth*` | 25 | Login/signup forms, error messages, validation |
| **Reports & Sharing** | `annualReport*`, `sharePoster*`, `userProfile*` | 65 | Report pages, poster generation, statistics |
| **Appearance** | `personalize*`, `appearance*`, `fontSettings*` | 70 | Theme colors, display modes, font scaling |
| **Reminders** | `reminder*` | 30 | Notification setup, permissions, platform-specific guidance |
| **Settings** | `language*`, `deleteConfirm*` | 6 | Language picker, system settings |

**Total**: 400+ keys providing full internationalization across all features

**Sources**: [lib/l10n/app_zh.arb:1-1265](), [lib/l10n/app_en.arb:1-1100](), [lib/l10n/app_localizations.dart:93-97]()

---

## Technical Implementation Details

### Code Generation Configuration

While not explicitly shown in the files, Flutter's l10n code generation is typically configured via:
- `flutter.yaml` → `generate: true`
- `l10n.yaml` (optional) for custom settings
- Default output directory: `lib/l10n/`
- Template ARB file: `app_en.arb`

### Generated Delegate Implementation

The `_AppLocalizationsDelegate` class (private implementation in `app_localizations.dart`) implements:
- `isSupported(Locale locale)`: Checks if locale is in `supportedLocales`
- `load(Locale locale)`: Returns appropriate `AppLocalizations` subclass
- `shouldReload(...)`: Returns false (translations don't change at runtime)

### Type Safety Benefits

The generated code provides compile-time safety:
- Typos in translation keys → compiler error
- Missing parameters → compiler error
- Wrong parameter types → compiler error
- Unused translations → can be detected via static analysis

### Performance Characteristics

- **Load time**: O(1) constant time lookup via generated classes
- **Memory**: Single instance per locale loaded on-demand
- **Hot reload**: Translation changes require code regeneration (not hot-reloadable)
- **Build time**: ~2-5 seconds for full regeneration of 800+ keys

**Sources**: [lib/l10n/app_localizations.dart:69-108](), [lib/l10n/app_localizations.dart:1-20]()

---

## Integration Points with Other Systems

### Category System
Default categories retrieve localized names via `l10n.categoryName{Type}` patterns, allowing virtual categories to display correctly before database persistence. See [Category Management](#3.5).

### Cloud Sync UI
Extensive use of parameterized strings for sync status display (`mineSyncInSync`, `mineSyncLocalNewer`) with dynamic counts and timestamps. See [Cloud Synchronization](#5).

### Import/Export
Column headers, field mappings, and progress messages are fully localized to support international CSV formats. See [Data Import](#3).

### Reminder System
Platform-specific instructions and status messages adapt to user's language for better notification setup guidance. See [Notification and Reminder System](#6.2).

**Sources**: [lib/l10n/app_en.arb:292-348](), [lib/l10n/app_en.arb:206-248](), [lib/l10n/app_en.arb:417-469]()

---

