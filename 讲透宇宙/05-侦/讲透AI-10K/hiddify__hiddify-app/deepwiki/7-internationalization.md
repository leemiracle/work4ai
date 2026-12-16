<!-- source: DeepWiki mcp.deepwiki.com · repo hiddify/hiddify-app · page 7 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/analytics/analytics_controller.dart](lib/core/analytics/analytics_controller.dart)
- [lib/core/analytics/analytics_filter.dart](lib/core/analytics/analytics_filter.dart)
- [lib/core/localization/locale_extensions.dart](lib/core/localization/locale_extensions.dart)
- [lib/core/localization/locale_preferences.dart](lib/core/localization/locale_preferences.dart)
- [lib/core/model/constants.dart](lib/core/model/constants.dart)
- [lib/core/preferences/general_preferences.dart](lib/core/preferences/general_preferences.dart)
- [lib/features/common/general_pref_tiles.dart](lib/features/common/general_pref_tiles.dart)
- [lib/features/intro/widget/intro_page.dart](lib/features/intro/widget/intro_page.dart)
- [project.inlang/settings.json](project.inlang/settings.json)

</details>



This document describes the internationalization (i18n) system in Hiddify, which enables the application to support multiple languages and locales. The system uses the inlang/slang framework to manage translations and provides automatic locale detection, manual locale selection, and locale-specific customizations such as fonts.

For information about region-specific configuration (routing, DNS), see Configuration System ([#4.1](#4.1)).

---

## Translation System Architecture

Hiddify uses the **inlang** framework with the **i18next** plugin to manage translations. The system is built around a code generation approach where translation files in JSON format are processed to generate type-safe Dart code.

### Configuration

The inlang configuration is defined in [project.inlang/settings.json:1-33](). Key settings include:

| Setting | Value | Description |
|---------|-------|-------------|
| `sourceLanguageTag` | `"en"` | English is the source language |
| `pathPattern` | `./assets/translations/strings_{languageTag}.i18n.json` | Translation file naming pattern |
| `variableReferencePattern` | `["@:"]` | Pattern for referencing other translation keys |

The system includes several lint rules to maintain translation quality:
- Empty pattern detection
- Identical pattern detection
- Missing source detection
- Missing translation detection

**Sources:** [project.inlang/settings.json:1-33]()

### Translation Workflow

```mermaid
graph LR
    SourceFile["Source Translations<br/>(strings_en.i18n.json)"]
    OtherFiles["Localized Files<br/>(strings_{locale}.i18n.json)"]
    InlangPlugin["inlang i18next Plugin"]
    CodeGen["Code Generator<br/>(slang)"]
    DartCode["Generated Dart Code<br/>(translations.g.dart)"]
    App["Flutter Application"]
    
    SourceFile --> InlangPlugin
    OtherFiles --> InlangPlugin
    InlangPlugin --> CodeGen
    CodeGen --> DartCode
    DartCode --> App
    
    style InlangPlugin fill:#f9f9f9
    style CodeGen fill:#f9f9f9
```

**Translation File Structure:**
- Translation files are stored in `assets/translations/`
- Each language has a file named `strings_{languageTag}.i18n.json`
- Files contain nested JSON structures with translation keys and values
- The `@:` pattern allows referencing other translation keys for reusability

**Sources:** [project.inlang/settings.json:1-33]()

---

## Supported Languages

Hiddify supports 13 languages with the following language tags:

| Language Tag | Language Name | Display Name |
|--------------|---------------|--------------|
| `en` | English | English |
| `ar` | Arabic | العربية |
| `ckb-KUR` | Central Kurdish | - |
| `es` | Spanish | Spanish |
| `fa` | Persian | فارسی |
| `fr` | French | Français |
| `id` | Indonesian | Indonesian |
| `pt-BR` | Portuguese (Brazil) | Portuguese (Brazil) |
| `ru` | Russian | Русский |
| `tr` | Turkish | Türkçe |
| `zh-CN` | Chinese (Simplified) | 中文 (中国) |
| `zh-TW` | Chinese (Traditional) | 中文 (台湾) |
| `hi` | Hindi | - |

The display names are provided by the `localeName` extension in [lib/core/localization/locale_extensions.dart:11-24]().

**Sources:** [project.inlang/settings.json:4-18](), [lib/core/localization/locale_extensions.dart:11-24]()

---

## Locale Management

### LocalePreferences Provider

The `LocalePreferences` provider manages the application's current locale. It is implemented as a Riverpod provider with persistence to `SharedPreferences`.

```mermaid
graph TB
    AppStart["Application Start"]
    LocalePref["LocalePreferences Provider"]
    SharedPrefs["SharedPreferences<br/>(key: 'locale')"]
    DeviceLocale["AppLocaleUtils.findDeviceLocale()"]
    AppLocale["AppLocale Enum"]
    
    AppStart --> LocalePref
    LocalePref -->|read| SharedPrefs
    SharedPrefs -->|no value| DeviceLocale
    SharedPrefs -->|has value| AppLocale
    DeviceLocale --> AppLocale
    
    style LocalePref fill:#f9f9f9
    style SharedPrefs fill:#f9f9f9
```

**Key Implementation Details:**

1. **Initialization** [lib/core/localization/locale_preferences.dart:11-24]():
   - Checks `SharedPreferences` for persisted locale
   - Falls back to device locale if no preference is stored
   - Provides backward compatibility for Chinese locale migration (`zh` → `zh-CN`)

2. **Locale Persistence** [lib/core/localization/locale_preferences.dart:26-29]():
   - The `changeLocale` method updates both the provider state and `SharedPreferences`
   - Persists the locale name (e.g., "en", "fa", "zhCn")

**Sources:** [lib/core/localization/locale_preferences.dart:1-30]()

### Automatic Locale Detection

During the onboarding process, Hiddify attempts to automatically detect the user's locale and region. The detection algorithm uses two methods:

```mermaid
graph TD
    AutoDetect["autoSelectRegion()"]
    Method1["Method 1: Timezone"]
    Method2["Method 2: GeoIP API"]
    TZ["TimeZoneToCountry.getLocalCountryCode()"]
    GeoAPI["api.ip.sb/geoip/"]
    CountryCode["Country Code"]
    RegionLocale["RegionLocale Mapping"]
    UpdatePrefs["Update Preferences"]
    
    AutoDetect --> Method1
    Method1 --> TZ
    TZ -->|success| CountryCode
    TZ -->|failure| Method2
    Method2 --> GeoAPI
    GeoAPI --> CountryCode
    CountryCode --> RegionLocale
    RegionLocale --> UpdatePrefs
    
    style AutoDetect fill:#f9f9f9
    style RegionLocale fill:#f9f9f9
```

**Detection Process** [lib/features/intro/widget/intro_page.dart:183-217]():

1. **Timezone-based detection**: Uses the device's timezone to determine country code
2. **GeoIP fallback**: If timezone detection fails, queries `api.ip.sb/geoip/` for country information
3. **Country-to-Locale mapping**: Maps country codes to appropriate locale and region combinations

**Country-to-Locale Mapping** [lib/features/intro/widget/intro_page.dart:219-236]():

| Country Code | Region | Locale |
|--------------|--------|--------|
| IR | `Region.ir` | `AppLocale.fa` |
| CN | `Region.cn` | `AppLocale.zhCn` |
| RU | `Region.ru` | `AppLocale.ru` |
| AF | `Region.af` | `AppLocale.fa` |
| BR | `Region.other` | `AppLocale.ptBr` |
| TR | `Region.other` | `AppLocale.tr` |
| (default) | `Region.other` | `AppLocale.en` |

**Sources:** [lib/features/intro/widget/intro_page.dart:183-236]()

---

## Accessing Translations in Code

### TranslationsProvider

The `translationsProvider` is the primary mechanism for accessing translations throughout the application. It provides a reactive way to access localized strings that automatically updates when the locale changes.

**Usage Pattern:**

```dart
// In a ConsumerWidget or HookConsumerWidget
final t = ref.watch(translationsProvider).requireValue;

// Access translations
Text(t.intro.banner)
Text(t.pages.settings.general.locale)
```

**Common Access Patterns** [lib/features/intro/widget/intro_page.dart:38](), [lib/features/common/general_pref_tiles.dart:18]():

1. **Simple strings**: `t.intro.banner`, `t.common.start`
2. **Nested paths**: `t.pages.settings.general.locale`
3. **Parameterized strings**: `t.intro.info(tap_source: (text) => ...)`
4. **Rich text with spans**: Translations can return `InlineSpan` objects for formatted text

**Example with Rich Text** [lib/features/intro/widget/intro_page.dart:104-114]():

```dart
Text.rich(
  t.intro.termsAndPolicyCaution(
    tap: (text) => TextSpan(
      text: text,
      style: TextStyle(color: Colors.blue),
      recognizer: TapGestureRecognizer()
        ..onTap = () async {
          await UriUtils.tryLaunch(Uri.parse(Constants.termsAndConditionsUrl));
        },
    ),
  ),
)
```

**Sources:** [lib/features/intro/widget/intro_page.dart:38](), [lib/features/common/general_pref_tiles.dart:18]()

### Translation Integration Points

```mermaid
graph TB
    TransProvider["translationsProvider"]
    LocalePref["LocalePreferences"]
    IntroPage["IntroPage"]
    SettingsPage["Settings Pages"]
    ProfileUI["Profile Interface"]
    Dialogs["Dialogs & Notifications"]
    CommonWidgets["Common Widgets"]
    
    LocalePref -->|watches| TransProvider
    TransProvider --> IntroPage
    TransProvider --> SettingsPage
    TransProvider --> ProfileUI
    TransProvider --> Dialogs
    TransProvider --> CommonWidgets
    
    style TransProvider fill:#f9f9f9
```

**Sources:** [lib/features/intro/widget/intro_page.dart:38](), [lib/features/common/general_pref_tiles.dart:18]()

---

## Locale-Specific Customizations

### Font Selection

Hiddify provides locale-specific font customization to ensure proper display of text in different scripts. The `preferredFontFamily` extension determines the appropriate font based on the active locale.

**Font Selection Logic** [lib/core/localization/locale_extensions.dart:8-9]():

```mermaid
graph LR
    Locale["AppLocale"]
    Check1{{"Is Persian (fa)?"}}
    Check2{{"Is Web or<br/>Not Windows?"}}
    Shabnam["Shabnam Font"]
    Emoji["Emoji Font"]
    Default["Default System Font"]
    
    Locale --> Check1
    Check1 -->|Yes| Shabnam
    Check1 -->|No| Check2
    Check2 -->|Yes| Default
    Check2 -->|No| Emoji
    
    style Locale fill:#f9f9f9
```

| Locale | Platform | Font Family |
|--------|----------|-------------|
| Persian (`fa`) | All | `FontFamily.shabnam` |
| Any | Web or non-Windows | System default (empty string) |
| Any | Windows Desktop | `FontFamily.emoji` |

The Shabnam font is specifically used for Persian to ensure proper rendering of Persian script, while the Emoji font is used on Windows desktop to ensure emoji characters display correctly.

**Sources:** [lib/core/localization/locale_extensions.dart:8-9]()

---

## Locale Selection UI

### LocalePrefTile Component

The `LocalePrefTile` widget provides a user interface for selecting the application locale. It displays the current locale and allows users to change it through a picker dialog.

```mermaid
graph TB
    LocaleTile["LocalePrefTile Widget"]
    Display["Display Current Locale"]
    UserTap["User Taps Tile"]
    Dialog["showSettingPicker Dialog"]
    OptionsList["List of AppLocale values"]
    UserSelect["User Selects Locale"]
    UpdatePref["LocalePreferences.changeLocale()"]
    SharedPrefs["SharedPreferences<br/>Update"]
    UIRefresh["UI Refresh<br/>(Riverpod rebuild)"]
    
    LocaleTile --> Display
    LocaleTile --> UserTap
    UserTap --> Dialog
    Dialog --> OptionsList
    OptionsList --> UserSelect
    UserSelect --> UpdatePref
    UpdatePref --> SharedPrefs
    UpdatePref --> UIRefresh
    
    style Dialog fill:#f9f9f9
    style UpdatePref fill:#f9f9f9
```

**Implementation Details** [lib/features/common/general_pref_tiles.dart:13-41]():

1. **Display**: Shows the locale's display name using `locale.localeName`
2. **Selection Dialog**: Uses `dialogNotifierProvider.notifier.showSettingPicker<AppLocale>()`
3. **Options**: Presents all values from `AppLocale.values`
4. **Update**: Calls `localePreferencesProvider.notifier.changeLocale()` with the selected locale
5. **Reset**: Provides a reset option to revert to English (`AppLocale.en`)

**Integration Points:**
- Used in the intro/onboarding page [lib/features/intro/widget/intro_page.dart:96]()
- Available in settings for locale changes after onboarding
- Uses the translations provider to display labels: `t.pages.settings.general.locale`

**Sources:** [lib/features/common/general_pref_tiles.dart:13-41](), [lib/features/intro/widget/intro_page.dart:96]()

### User Flow for Locale Change

```mermaid
sequenceDiagram
    participant User
    participant LocaleTile as LocalePrefTile
    participant Dialog as DialogNotifier
    participant Provider as LocalePreferences
    participant Storage as SharedPreferences
    participant UI as UI Components
    
    User->>LocaleTile: Tap locale tile
    LocaleTile->>Dialog: showSettingPicker()
    Dialog->>User: Display locale options
    User->>Dialog: Select new locale
    Dialog->>Provider: changeLocale(newLocale)
    Provider->>Storage: setString("locale", newLocale.name)
    Provider->>Provider: Update state
    Provider->>UI: Trigger rebuild
    UI->>User: Display in new language
```

**Sources:** [lib/features/common/general_pref_tiles.dart:25-37](), [lib/core/localization/locale_preferences.dart:26-29]()

---

## Backward Compatibility

The locale system includes backward compatibility handling for legacy locale codes. Specifically, the Chinese locale was changed from `zh` to `zh-CN` to properly distinguish between Simplified and Traditional Chinese.

**Compatibility Handling** [lib/core/localization/locale_preferences.dart:14-16]():

```dart
if (persisted == "zh") {
  return AppLocale.zhCn;
}
```

This ensures that users who had previously selected the Chinese locale (`zh`) are automatically migrated to the new Simplified Chinese locale (`zh-CN`) without losing their preference.

**Sources:** [lib/core/localization/locale_preferences.dart:14-16]()

---

