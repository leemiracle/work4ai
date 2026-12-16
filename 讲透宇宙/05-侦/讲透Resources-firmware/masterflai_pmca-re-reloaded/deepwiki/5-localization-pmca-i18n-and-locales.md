<!-- source: DeepWiki mcp.deepwiki.com · repo masterflai/pmca-re-reloaded · page 5 Localization (pmca-i18n and locales/) · fetched 2026-11-16 -->

# Localization (pmca-i18n and locales/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-gui/src/i18n.ts](crates/pmca-gui/src/i18n.ts)
- [crates/pmca-usb/src/winusb_install/mod.rs](crates/pmca-usb/src/winusb_install/mod.rs)
- [crates/pmca-usb/src/winusb_install/setup.rs](crates/pmca-usb/src/winusb_install/setup.rs)
- [locales/de-DE/pmca.ftl](locales/de-DE/pmca.ftl)
- [locales/en-US/pmca.ftl](locales/en-US/pmca.ftl)

</details>



This page provides an architectural overview of the internationalization (i18n) subsystem in PMCA-RE RELOADED. The localization engine manages user-facing strings across 27 locales using Project Fluent (`.ftl`) text files stored in the `locales/` directory [locales/en-US/pmca.ftl:1-3](), integrated into the Tauri GUI frontend through `crates/pmca-gui/src/i18n.ts` [crates/pmca-gui/src/i18n.ts:1-3]().

For deep technical details, refer to the following child pages:
- [Message Catalogue Structure](#5.1) — Key namespaces (`nav-`, `btn-`, `err-`, `mode-`, `shell-cmd-`, `tweak-`), variable interpolation, and `en-US` as the source of truth.
- [Translation Workflow and Tooling](#5.2) — Adding and updating locales, PowerShell validation scripts in `tools/`, and contribution processes.

---

## Runtime Architecture and Shipped Locales

The frontend initializes localization by defining the supported shipped locales (`LOCALES`) and establishing fallback mechanics (`FALLBACK = "en-US"`) [crates/pmca-gui/src/i18n.ts:10-41](). Localization assets are embedded in the binary or fetched via Tauri backend commands (`locale_catalog`), preventing drift between web assets and the core application [crates/pmca-gui/src/i18n.ts:86-94]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["EnglishSourceText"]
      B["LocalizedTargetText"]
    end
    subgraph "CodeEntitySpace"
      C["locales/en-US/pmca.ftl"]
      D["crates/pmca-gui/src/i18n.ts"]
      E["parseFtl()"]
      F["loadCatalog()"]
      G["tr() / trFill()"]
    end
    C -->|ParsedBy| E
    E -->|StoredIn| D
    F -->|InvokesTauri| D
    G -->|LooksUpKey| D
    A -.->|Fallback| C
    B -.->|ActiveLocale| D
```
*Diagram 1: Translation File-to-Runtime pipeline bridging natural language resources to TypeScript execution structures.*

Sources: `crates/pmca-gui/src/i18n.ts:1-94`, `locales/en-US/pmca.ftl:1-5`

### Supported Locales Matrix

The framework ships with 27 built-in language targets, expandable dynamically via installed plugins (`available_locales`) [crates/pmca-gui/src/i18n.ts:10-59]().

| Language Code | Target Locale | Code Reference |
| :--- | :--- | :--- |
| `en-US` | English (Fallback) | [crates/pmca-gui/src/i18n.ts:11-41]() |
| `de-DE` | German | [locales/de-DE/pmca.ftl:1-4]() |
| `fr-FR` | French | [crates/pmca-gui/src/i18n.ts:13-13]() |
| `ja-JP` | Japanese | [crates/pmca-gui/src/i18n.ts:14-14]() |
| `zh-CN` | Simplified Chinese | [crates/pmca-gui/src/i18n.ts:15-15]() |
| `ar-SA` | Arabic (RTL support) | [crates/pmca-gui/src/i18n.ts:25-25](), [crates/pmca-gui/src/i18n.ts:61-62]() |

Sources: `crates/pmca-gui/src/i18n.ts:10-62`, `locales/de-DE/pmca.ftl:1-4`

---

## String Resolution and Translation Flow

When the user interacts with the UI, language selection is resolved via `detectLocale()`, inspecting `localStorage` or falling back to browser/system navigator languages [crates/pmca-gui/src/i18n.ts:99-113](). Lookups execute through `tr(key)` and variable-interpolating `trFill(key, values)` functions [crates/pmca-gui/src/i18n.ts:116-125]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["UserLanguagePreference"]
      B["LocalizedUIString"]
    end
    subgraph "CodeEntitySpace"
      C["detectLocale()"]
      D["loadCatalog()"]
      E["activeCatalog[key]"]
      F["trFill()"]
    end
    A -->|Evaluates| C
    C -->|Requests| D
    D -->|Populates| E
    E -->|Interpolates| F
    F -->|Renders| B
```
*Diagram 2: Translation resolution flow mapping localized text selection to runtime lookup functions.*

Sources: `crates/pmca-gui/src/i18n.ts:99-125`

---

## 5.1 Message Catalogue Structure

The `en-US` catalogue serves as the authoritative source of truth [locales/en-US/pmca.ftl:1-3](). Keys are categorized into explicit namespaces to prevent collision and organize UI boundaries:
- Navigation labels (`nav-`) [locales/en-US/pmca.ftl:7-17]()
- Button actions (`btn-`) [locales/en-US/pmca.ftl:69-82]()
- Error definitions (`err-`) [crates/pmca-gui/src/i18n.ts:163-169]()
- Camera modes (`mode-`) [crates/pmca-gui/src/i18n.ts:172-174]()
- Shell commands and specific tweaks (`shell-cmd-`, `tweak-`)

For complete structural conventions, variable interpolation rules (`{ $name }`), and catalogue maintenance guidelines, see [Message Catalogue Structure](#5.1).

Sources: `locales/en-US/pmca.ftl:1-82`, `crates/pmca-gui/src/i18n.ts:116-174`

---

## 5.2 Translation Workflow and Tooling

Maintaining 27 parallel translation files requires automated validation. The repository includes specialized PowerShell utility scripts located in the `tools/` directory:
- `check-locales` — Validates structural parity across all `.ftl` files.
- `check-untranslated` — Identifies missing translation keys compared to `en-US`.
- `find-unused-keys` — Scans the source tree for orphaned translation keys.

For instructions on adding new locales, executing validation tools, and the community contribution workflow, see [Translation Workflow and Tooling](#5.2).

Sources: `crates/pmca-gui/src/i18n.ts:8-10`, `locales/en-US/pmca.ftl:2-3`

---

