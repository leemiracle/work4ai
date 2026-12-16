<!-- source: DeepWiki mcp.deepwiki.com · repo grishka/NearDrop · page 5 Internationalization · fetched 2026-11-16 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NearDrop/Base.lproj/Localizable.strings](NearDrop/Base.lproj/Localizable.strings)
- [NearDrop/ja.lproj/Localizable.stringsdict](NearDrop/ja.lproj/Localizable.stringsdict)
- [NearDrop/ru.lproj/Localizable.strings](NearDrop/ru.lproj/Localizable.strings)
- [ShareExtension/ja.lproj/Localizable.strings](ShareExtension/ja.lproj/Localizable.strings)
- [ShareExtension/ja.lproj/Localizable.stringsdict](ShareExtension/ja.lproj/Localizable.stringsdict)
- [ShareExtension/ja.lproj/ShareViewController.strings](ShareExtension/ja.lproj/ShareViewController.strings)

</details>



This document outlines the internationalization (i18n) and localization (l10n) system implemented in NearDrop. It explains how the application supports multiple languages, the file structure for localized resources, and the mechanisms used to display text in the user's preferred language. For specific details about the localization implementation across the application, see [Localization System](#5.1), and for a comprehensive list of supported languages, see [Supported Languages](#5.2).

## Internationalization Architecture

NearDrop follows Apple's standard localization approach for macOS applications. The system is structured around language-specific resource bundles (`.lproj` directories) containing localized strings and interface elements.

```mermaid
graph TD
    subgraph "Code Access Points"
        NSLocalizedString["NSLocalizedString()"]
        InterfaceBuilder["Interface Builder Elements"]
    end

    subgraph "Resource Structure"
        Base["Base.lproj (Default)"]
        LanguageBundles["Language-specific .lproj"]
    end

    subgraph "Resource File Types"
        StringsFiles["Localizable.strings"]
        StringsDictFiles["Localizable.stringsdict"]
        XIBFiles["XIB Files (Interface)"]
    end

    NSLocalizedString -->|"Looks up"| StringsFiles
    NSLocalizedString -->|"Pluralization"| StringsDictFiles
    InterfaceBuilder -->|"Localized UI"| XIBFiles
    
    Base -->|"Contains"| StringsFiles
    Base -->|"Contains"| StringsDictFiles
    Base -->|"Contains"| XIBFiles
    
    LanguageBundles -->|"Override"| StringsFiles
    LanguageBundles -->|"Override"| StringsDictFiles
    LanguageBundles -->|"Override"| XIBFiles
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [NearDrop/ja.lproj/Localizable.stringsdict:1-22]()

The localization system works at two main levels:

1. **Code level**: Uses the `NSLocalizedString()` function to look up translations
2. **Interface level**: Uses localized XIB files for interface elements

When a user runs the application, the system automatically selects resources matching their preferred language.

## Localization File Types

NearDrop uses three primary file types for localization:

### 1. Localizable.strings

These files contain key-value pairs for translating text strings:

```
"KeyName" = "Translated Text";
```

For example, in the base (English) strings file:
```
"Accept" = "Accept";
```

And in the Russian localization:
```
"Accept" = "Принять";
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [NearDrop/ru.lproj/Localizable.strings:1-41]()

### 2. Localizable.stringsdict

These XML property list files handle pluralization rules, which vary across languages:

```mermaid
graph LR
    subgraph "Pluralization Logic"
        NSLocalizedString["NSLocalizedString()"] -->|"Format with count"| StringsDict["Localizable.stringsdict"]
        StringsDict -->|"Language-specific rules"| PluralForms["Plural Forms"]
        PluralForms -->|"one"| SingularForm["Singular Form"]
        PluralForms -->|"other"| PluralForm["Plural Form"]
        PluralForms -->|"Language-specific forms"| OtherForms["Other Forms (if needed)"]
    end
```

Sources: [NearDrop/ja.lproj/Localizable.stringsdict:1-22](), [ShareExtension/ja.lproj/Localizable.stringsdict:1-22]()

For example, the Japanese `.stringsdict` file defines pluralization for files:

```xml
<key>NFiles</key>
<dict>
    <key>NSStringLocalizedFormatKey</key>
    <string>%#@files@</string>
    <key>files</key>
    <dict>
        <key>NSStringFormatSpecTypeKey</key>
        <string>NSStringPluralRuleType</string>
        <key>NSStringFormatValueTypeKey</key>
        <string>d</string>
        <key>one</key>
        <string>%dつのファイル</string>
        <key>other</key>
        <string>%dつのファイル</string>
    </dict>
</dict>
```

This allows proper handling of numeric expressions with correct grammatical forms.

### 3. Localized Interface Files (.strings for XIB)

These files localize UI elements created in Interface Builder:

```
/* Class = "NSButtonCell"; title = "Cancel"; ObjectID = "6Up-t3-mwm"; */
"6Up-t3-mwm.title" = "キャンセル";
```

Sources: [ShareExtension/ja.lproj/ShareViewController.strings:1-12]()

## Localization Implementation Flow

The following diagram illustrates how localization is implemented in NearDrop, from code to user interface:

```mermaid
sequenceDiagram
    participant Code as "Source Code"
    participant System as "macOS Localization System"
    participant Resources as "Language Bundles"
    participant UI as "User Interface"
    
    Code->>System: NSLocalizedString("Accept", comment: "")
    System->>System: Determine user's preferred language
    System->>Resources: Look up "Accept" in appropriate .lproj
    alt Language bundle exists
        Resources->>System: Return localized string
    else Fallback to Base
        Resources->>System: Return string from Base.lproj
    end
    System->>UI: Display localized text
    
    Note over Code,UI: For Interface Builder elements
    Code->>System: Load XIB/Storyboard
    System->>Resources: Look up localizations for UI elements
    Resources->>UI: Apply translated labels, buttons, etc.
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [ShareExtension/ja.lproj/ShareViewController.strings:1-12]()

## Key Localization Areas

NearDrop localizes several key areas across both the main application and share extension:

| Area | Localization Scope | Example Keys |
|------|-------------------|--------------|
| UI Controls | Buttons, labels, status text | "Accept", "Decline", "Cancel" |
| Notifications | System notifications for file transfers | "DeviceSendingFiles" |
| Status Messages | Connection and transfer status | "Connecting", "Sending", "TransferFinished" |
| Error Messages | User-facing error notifications | "Error.Crypto", "NotEnoughSpace" |
| Device Information | Device details and metadata | "DeviceName", "PinCode" |

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [ShareExtension/ja.lproj/Localizable.strings:1-31]()

## String Format Patterns

NearDrop uses several string formatting patterns for dynamic content:

```mermaid
graph TD
    subgraph "String Format Patterns"
        SimpleParam["%@ Simple parameter"] -->|"Example"| DeviceName["DeviceName = \"Device name: %@\""]
        
        PositionalParam["%n$@ Positional parameter"] -->|"Example"| DeviceSending["DeviceSendingFiles = \"%1$@ is sending you %2$@\""]
        
        PluralizationParam["%d with stringsdict"] -->|"Example"| FileCount["NFiles pluralization"]
    end
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [NearDrop/ja.lproj/Localizable.stringsdict:1-22]()

## Resource Organization

The codebase organizes localized resources in a standardized structure across both main application and share extension targets:

```mermaid
graph TD
    subgraph "Project Structure"
        AppTarget["NearDrop App Target"]
        ShareTarget["ShareExtension Target"]
    end
    
    subgraph "Resource Bundles"
        AppBase["NearDrop/Base.lproj/"]
        AppLang["NearDrop/[lang].lproj/"]
        ShareBase["ShareExtension/Base.lproj/"]
        ShareLang["ShareExtension/[lang].lproj/"]
    end
    
    AppTarget -->|"Contains"| AppBase
    AppTarget -->|"Contains"| AppLang
    ShareTarget -->|"Contains"| ShareBase
    ShareTarget -->|"Contains"| ShareLang
    
    AppBase -->|"Default resources"| AppStrings["Localizable.strings"]
    AppBase -->|"Default resources"| AppDict["Localizable.stringsdict"]
    
    AppLang -->|"Translated resources"| LangStrings["Localizable.strings"]
    AppLang -->|"Translated resources"| LangDict["Localizable.stringsdict"]
    
    ShareBase -->|"Default resources"| ShareStrings["Localizable.strings"]
    ShareLang -->|"Translated resources"| ShareLangStrings["Localizable.strings"]
    ShareLang -->|"Interface"| ShareLangXIB["ShareViewController.strings"]
```

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [ShareExtension/ja.lproj/ShareViewController.strings:1-12](), [ShareExtension/ja.lproj/Localizable.strings:1-31]()

## Localization Best Practices

The NearDrop codebase follows several localization best practices:

1. **String separation**: UI text is separated from code into dedicated resource files
2. **Context comments**: Some strings include comments to provide context for translators
3. **Pluralization handling**: Proper handling of plural forms using `.stringsdict` files
4. **Format specifiers**: Consistent use of format specifiers for variables
5. **Positional parameters**: Using numbered parameters (%1$@) to support languages with different word order

Sources: [NearDrop/Base.lproj/Localizable.strings:1-41](), [NearDrop/ja.lproj/Localizable.stringsdict:1-22]()

This architecture ensures that NearDrop can be easily translated to additional languages and provides users with a native experience regardless of their preferred language.

---

