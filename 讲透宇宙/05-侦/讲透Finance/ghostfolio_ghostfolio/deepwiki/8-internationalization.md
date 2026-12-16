<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 8 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/eslint.config.cjs](apps/api/eslint.config.cjs)
- [apps/api/src/app/auth/google.strategy.ts](apps/api/src/app/auth/google.strategy.ts)
- [apps/api/src/services/i18n/i18n.service.ts](apps/api/src/services/i18n/i18n.service.ts)
- [apps/client/eslint.config.cjs](apps/client/eslint.config.cjs)
- [apps/client/src/app/core/module-preload.service.ts](apps/client/src/app/core/module-preload.service.ts)
- [apps/client/src/locales/messages.ca.xlf](apps/client/src/locales/messages.ca.xlf)
- [apps/client/src/locales/messages.de.xlf](apps/client/src/locales/messages.de.xlf)
- [apps/client/src/locales/messages.es.xlf](apps/client/src/locales/messages.es.xlf)
- [apps/client/src/locales/messages.fr.xlf](apps/client/src/locales/messages.fr.xlf)
- [apps/client/src/locales/messages.it.xlf](apps/client/src/locales/messages.it.xlf)
- [apps/client/src/locales/messages.ko.xlf](apps/client/src/locales/messages.ko.xlf)
- [apps/client/src/locales/messages.nl.xlf](apps/client/src/locales/messages.nl.xlf)
- [apps/client/src/locales/messages.pl.xlf](apps/client/src/locales/messages.pl.xlf)
- [apps/client/src/locales/messages.pt.xlf](apps/client/src/locales/messages.pt.xlf)
- [apps/client/src/locales/messages.tr.xlf](apps/client/src/locales/messages.tr.xlf)
- [apps/client/src/locales/messages.uk.xlf](apps/client/src/locales/messages.uk.xlf)
- [apps/client/src/locales/messages.xlf](apps/client/src/locales/messages.xlf)
- [apps/client/src/locales/messages.zh.xlf](apps/client/src/locales/messages.zh.xlf)
- [eslint.config.cjs](eslint.config.cjs)
- [libs/ui/eslint.config.cjs](libs/ui/eslint.config.cjs)

</details>



This document explains Ghostfolio's internationalization (i18n) system, which enables the application to support multiple languages. The i18n functionality allows users to interact with Ghostfolio in their preferred language, enhancing accessibility and user experience across different regions.

## Overview

Ghostfolio implements internationalization through Angular's built-in i18n capabilities, using the XML Localization Interchange File Format (XLIFF) to manage translations. The system extracts translatable strings from the source code, stores them in XLF files, and provides localized content via server-side metadata injection and client-side rendering.

```mermaid
flowchart TD
    subgraph "Internationalization System"
        A["Source Code\n(English Text)"] --> B["Extraction Process"]
        B --> C["messages.xlf\n(Source File)"]
        C --> D["Translation Process"]
        D --> E["Language-Specific XLF Files\n(messages.xx.xlf)"]
        E --> F["Angular i18n Runtime"]
        F --> G["Localized UI"]
    end
```

Sources:
- [apps/client/src/locales/messages.xlf:1-4]()
- [apps/client/src/locales/messages.de.xlf:1-3]()
- [apps/client/src/locales/messages.it.xlf:1-4]()
- [apps/client/src/locales/messages.es.xlf:1-5]()

## Translation File Structure

Ghostfolio uses XLF version 1.2 files to store translations. Each language has its own translation file following the naming convention `messages.[language-code].xlf`. The source strings are in English and stored in `messages.xlf`.

### XLF File Format

```mermaid
classDiagram
    class "XLF_File" {
        version="1.2"
        xmlns="urn:oasis:names:tc:xliff:document:1.2"
    }
    class "file_Element" {
        source-language="en"
        target-language="xx"
        datatype="plaintext"
        original="ng2.template"
    }
    class "trans-unit_Element" {
        id: String
        datatype="html"
        source: String
        target: String
        context-group: ContextGroup[]
    }
    class "ContextGroup" {
        purpose="location"
        context-type="sourcefile": String
        context-type="linenumber": Number
    }
    
    "XLF_File" --> "file_Element"
    "file_Element" --> "trans-unit_Element" : "contains"
    "trans-unit_Element" --> "ContextGroup" : "has"
```

Each `trans-unit` element represents a translatable string and contains a unique identifier, the source text, and the translated text. The `context-group` provides traceability back to the specific component or template file.

**Example: Spanish Translation Mapping**
In `apps/client/src/locales/messages.es.xlf`, the string "Create Account" is mapped to "Crear una cuenta" and associated with multiple UI locations:
- `apps/client/src/app/app.component.html` [apps/client/src/locales/messages.es.xlf:9]()
- `apps/client/src/app/pages/register/register-page.html` [apps/client/src/locales/messages.es.xlf:13]()

Sources:
- [apps/client/src/locales/messages.xlf:1-5]()
- [apps/client/src/locales/messages.es.xlf:5-24]()
- [apps/client/src/locales/messages.de.xlf:4-23]()

## Supported Languages

Ghostfolio supports over 11 languages. The following table lists the core language files:

| Language Code | Language Name | Translation File |
|---------------|---------------|------------------|
| en            | English       | `messages.xlf` |
| de            | German        | `messages.de.xlf` |
| it            | Italian       | `messages.it.xlf` |
| es            | Spanish       | `messages.es.xlf` |
| nl            | Dutch         | `messages.nl.xlf` |
| fr            | French        | `messages.fr.xlf` |
| pt            | Portuguese    | `messages.pt.xlf` |
| tr            | Turkish       | `messages.tr.xlf` |
| pl            | Polish        | `messages.pl.xlf` |
| zh            | Chinese       | `messages.zh.xlf` |
| ca            | Catalan       | `messages.ca.xlf` |
| uk            | Ukrainian     | `messages.uk.xlf` |
| ko            | Korean        | `messages.ko.xlf` |

Sources:
- [apps/client/src/locales/messages.de.xlf:2]()
- [apps/client/src/locales/messages.it.xlf:3]()
- [apps/client/src/locales/messages.es.xlf:3]()
- [apps/client/src/locales/messages.nl.xlf:2]()
- [apps/client/src/locales/messages.fr.xlf:2]()
- [apps/client/src/locales/messages.pt.xlf:2]()
- [apps/client/src/locales/messages.tr.xlf:2]()
- [apps/client/src/locales/messages.pl.xlf:2]()
- [apps/client/src/locales/messages.zh.xlf:3]()
- [apps/client/src/locales/messages.ca.xlf:2]()
- [apps/client/src/locales/messages.uk.xlf:2]()

## Implementation Details

### Server-Side Metadata and i18n Service
The backend utilizes `I18nService` to handle localized strings and metadata injection. This is critical for SEO and ensuring the initial HTML payload contains the correct language context.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        Service["I18nService"]
        Strategy["GoogleStrategy"]
    end
    subgraph "Natural Language Space"
        Locale["User Locale (e.g., 'de-CH')"]
        UI["Localized Interface"]
    end
    Locale --> Service
    Service --> UI
    Strategy -- "Determines Locale" --> Service
```

The `GoogleStrategy` in the authentication layer often interacts with user profile data to determine the preferred language during OAuth flows [apps/api/src/app/auth/google.strategy.ts:1-35]().

### Localized Routing
Ghostfolio supports localized URL paths. These are defined in `libs/common/src/lib/routes/routes.ts` and mapped in the XLF files using specific IDs like `routes.about`, `routes.faq`, and `routes.pricing`.

**Example Route Translation (Turkish):**
- Source: `about` [apps/client/src/locales/messages.tr.xlf:5]()
- Target: `hakkinda` [apps/client/src/locales/messages.tr.xlf:6]()

Sources:
- [libs/common/src/lib/routes/routes.ts:176-285]()
- [apps/client/src/locales/messages.tr.xlf:4-135]()
- [apps/client/src/locales/messages.pl.xlf:4-135]()

### Code-to-Translation Mapping

The following diagram bridges the gap between the code definitions (Routes) and their localized representations in the XLIFF files.

```mermaid
sequenceDiagram
    participant R as "libs/common/src/lib/routes/routes.ts"
    participant X as "apps/client/src/locales/messages.xlf"
    participant L as "Language XLF (e.g. messages.de.xlf)"
    
    R->>X: Defines Route ID (e.g. "routes.markets")
    X->>L: Provides English Source ("markets")
    L->>L: Translates to Target ("märkte")
```

Sources:
- [libs/common/src/lib/routes/routes.ts:259-260]()
- [apps/client/src/locales/messages.xlf:81-92]()
- [apps/client/src/locales/messages.de.xlf:105-124]()

## Best Practices for Developers

1.  **Mark Strings in Templates**: Use the `i18n` attribute in Angular templates.
2.  **Provide Context**: Use the `i18n="meaning|description@@id"` syntax to help translators understand the usage [apps/client/src/locales/messages.xlf:7]().
3.  **Kebab-Case for Routes**: When translating routes, ensure the target string follows the `kebab-case` convention as noted in the XLF files [apps/client/src/locales/messages.xlf:39]().
4.  **Handle State**: Ensure the `<target>` element has the `state="translated"` attribute once a translation is verified [apps/client/src/locales/messages.es.xlf:7]().

Sources:
- [apps/client/src/locales/messages.xlf:7]()
- [apps/client/src/locales/messages.xlf:39]()
- [apps/client/src/locales/messages.es.xlf:7]()

## Conclusion

The internationalization system in Ghostfolio is a comprehensive implementation involving Angular's i18n framework, a structured XLIFF translation workflow, and backend services to manage user-specific locales. This architecture ensures that Ghostfolio remains accessible and user-friendly for a diverse global user base.

---

