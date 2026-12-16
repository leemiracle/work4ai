<!-- source: DeepWiki mcp.deepwiki.com · repo Deng-m1/MaliangAINovalWriter · page 5 Assets and Typography · fetched 2026-11-12 -->

# Assets and Typography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AINoval/assets/fonts/NotoSansSC-Black.ttf
- AINoval/assets/fonts/NotoSansSC-Bold.ttf
- AINoval/assets/fonts/NotoSansSC-Regular.ttf
- AINoval/assets/fonts/Roboto-Bold.ttf
- AINoval/assets/fonts/Roboto-Regular.ttf
- AINoval/assets/icons/anthropic.svg
- AINoval/assets/icons/deepseek-color.svg
- AINoval/assets/icons/gemini-color.svg

</details>



This document details the visual design system of the MaliangAINovalWriter platform, specifically focusing on font assets, iconography for AI providers, and the typography implementation. The application adheres to a minimalist "Pure Black & White" aesthetic to minimize distractions during the creative writing process.

## Typography System Architecture

The typography system is built upon two primary font families: **Noto Sans SC** for comprehensive Chinese character support and **Roboto** for Latin characters and numerical data. These are integrated into Flutter's `ThemeData` to provide a consistent `TextTheme` across the application.

### Font Asset Families

The application bundles several weights of each family to support the hierarchical design system.

| Font Family | Files | Purpose |
| :--- | :--- | :--- |
| **Noto Sans SC** | `NotoSansSC-Regular.ttf`, `NotoSansSC-Bold.ttf`, `NotoSansSC-Black.ttf` | Primary typeface for Chinese content, novel text, and UI labels. |
| **Roboto** | `Roboto-Regular.ttf`, `Roboto-Bold.ttf` | Secondary typeface for Latin characters, numbers, and technical UI elements. |

Sources: [AINoval/assets/fonts/NotoSansSC-Regular.ttf:1-38](), [AINoval/assets/fonts/NotoSansSC-Bold.ttf:1-37](), [AINoval/assets/fonts/NotoSansSC-Black.ttf:1-36](), [AINoval/assets/fonts/Roboto-Regular.ttf:1-22](), [AINoval/assets/fonts/Roboto-Bold.ttf:1-19]()

### Typography Hierarchy and Code Entities

The typography system maps logical design roles to specific Flutter `TextStyle` objects within the global theme.

```mermaid
graph TB
    subgraph "Natural Language Design Space"
        DesignRole_Body["Body Content (Novel Text)"]
        DesignRole_Header["Section Headers"]
        DesignRole_Technical["Technical/AI Metadata"]
    end

    subgraph "Code Entity Space (Flutter Theme)"
        TextStyle_Body["TextStyle(fontFamily: 'NotoSansSC', fontWeight: FontWeight.normal)"]
        TextStyle_Bold["TextStyle(fontFamily: 'NotoSansSC', fontWeight: FontWeight.bold)"]
        TextStyle_Mono["TextStyle(fontFamily: 'Roboto', fontWeight: FontWeight.normal)"]
        
        ThemeData["ThemeData.textTheme"]
        BodyLarge["bodyLarge"]
        TitleMedium["titleMedium"]
        LabelSmall["labelSmall"]
    end

    DesignRole_Body -.-> BodyLarge
    DesignRole_Header -.-> TitleMedium
    DesignRole_Technical -.-> LabelSmall

    BodyLarge --> TextStyle_Body
    TitleMedium --> TextStyle_Bold
    LabelSmall --> TextStyle_Mono
    
    ThemeData --> BodyLarge
    ThemeData --> TitleMedium
    ThemeData --> LabelSmall
```

Sources: [.cursor/rules/web.mdc:6](), [AINoval/assets/fonts/NotoSansSC-Regular.ttf:1-10](), [AINoval/assets/fonts/Roboto-Regular.ttf:1-10]()

## AI Provider Icon Assets

The application uses vector graphics (`.svg`) to represent different AI model providers within the settings and chat interfaces. These assets are critical for the `AIProviderRegistry` and UI components like `SettingsPanel`.

### Supported Provider Icons

| Provider | Asset Path | Description |
| :--- | :--- | :--- |
| **Anthropic** | `assets/icons/anthropic.svg` | Vector path representing the Anthropic brand. |
| **DeepSeek** | `assets/icons/deepseek-color.svg` | Colored SVG icon for DeepSeek models. |
| **Google Gemini** | `assets/icons/gemini-color.svg` | Linear gradient SVG for Google Gemini models. |

Sources: [AINoval/assets/icons/anthropic.svg:1](), [AINoval/assets/icons/deepseek-color.svg:1](), [AINoval/assets/icons/gemini-color.svg:1]()

## Visual Design System Implementation

The visual system is strictly enforced through a "Pure Black & White" palette, which is defined in the global theme configuration.

### Asset Loading and Data Flow

```mermaid
graph LR
    subgraph "Asset Storage"
        FontFiles["/assets/fonts/*.ttf"]
        IconFiles["/assets/icons/*.svg"]
    end

    subgraph "Flutter Framework"
        Pubspec["pubspec.yaml"]
        AssetBundle["rootBundle / DefaultAssetBundle"]
    end

    subgraph "UI Components"
        Editor["EditorScreen<br/>(Uses NotoSansSC)"]
        ProviderIcons["AIProviderWidget<br/>(Uses SvgPicture.asset)"]
        Stats["CreditDashboard<br/>(Uses Roboto)"]
    end

    FontFiles --> Pubspec
    IconFiles --> Pubspec
    Pubspec --> AssetBundle
    
    AssetBundle --> Editor
    AssetBundle --> ProviderIcons
    AssetBundle --> Stats
```

Sources: [.cursor/rules/web.mdc:6](), [AINoval/assets/icons/anthropic.svg:1](), [AINoval/assets/fonts/NotoSansSC-Regular.ttf:1-5]()

### Typography Standards

The following table describes the standard weights and families used for specific UI contexts:

| Context | Font Family | Weight | Size (Logical Pixels) |
| :--- | :--- | :--- | :--- |
| **Novel Content** | Noto Sans SC | Regular | 16.0 - 18.0 |
| **Chapter Titles** | Noto Sans SC | Bold | 20.0 - 24.0 |
| **AI Chat Bubbles** | Noto Sans SC | Regular | 14.0 |
| **System Metrics** | Roboto | Regular | 12.0 |
| **Buttons/Labels** | Noto Sans SC | Black | 14.0 (All Caps) |

Sources: [.cursor/rules/web.mdc:6](), [AINoval/assets/fonts/NotoSansSC-Black.ttf:1-8](), [AINoval/assets/fonts/Roboto-Regular.ttf:1-8]()

## Layout and Spacing Standards

MaliangAINovalWriter utilizes a fixed-step spacing system to maintain visual rhythm.

| Token | Value | Application |
| :--- | :--- | :--- |
| `padding-small` | 8.0 | Spacing between icons and text. |
| `padding-medium` | 16.0 | Standard padding for cards and containers. |
| `padding-large` | 24.0 | Screen-level margins. |
| `editor-line-height` | 1.6 - 1.8 | Line spacing for the novel editor to improve readability. |

Sources: [.cursor/rules/web.mdc:6]()

---

