<!-- source: DeepWiki mcp.deepwiki.com · repo Zfinix/eleven · page 7 UI Foundations & Internationalization · fetched 2026-11-16 -->

# UI Foundations & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/locales/zh.json](app/locales/zh.json)
- [app/src/Shell.tsx](app/src/Shell.tsx)
- [app/src/i18n/en.ts](app/src/i18n/en.ts)
- [app/src/settings/model.ts](app/src/settings/model.ts)
- [app/src/theme.tsx](app/src/theme.tsx)
- [app/src/workbench/DiffView.tsx](app/src/workbench/DiffView.tsx)
- [app/src/workbench/diff.ts](app/src/workbench/diff.ts)
- [app/tests/i18n.test.ts](app/tests/i18n.test.ts)
- [app/tests/m8-diff.test.ts](app/tests/m8-diff.test.ts)
- [app/tests/settings-appearance.test.tsx](app/tests/settings-appearance.test.tsx)

</details>



This parent page outlines the shared design system, theme architecture, window management shell, and the internationalization (i18n) infrastructure utilized across Eleven. 

For detailed technical breakdowns of UI primitives, widget kits, icon assets, and localization validation pipelines, refer to the following child pages:
- For component primitives and theme tokens, see [Component Kit & Theming](#7.1).
- For translation dictionaries, schema enforcement, and fallback mechanics, see [Internationalization (i18n)](#7.2).

---

## 1. Design System & Theme Architecture

Eleven implements a reactive theming model built on GPUIX, supporting dark, light, and system-inherited appearances [app/src/theme.tsx:15-157](). The design system manages color palettes (`DARK` and `LIGHT`), dynamic transparency adjustments (`glassTint`), and backdrop blur radii (`frostRadius`) [app/src/theme.tsx:17-139](). 

The `ThemeContext` React context provider distributes the active palette and appearance mode down the component tree [app/src/theme.tsx:159-165](). The top-level `Shell` container wraps every screen, applying the frosted window backdrop, window borders, drop target handlers, and the context menu layer [app/src/Shell.tsx:24-48]().

Title for the Theme and Shell Architecture Diagram:
```mermaid
graph TD
  UserAppearance["UserAppearanceSetting"] --> ThemeResolver["systemIsDark() / paletteFor()"]
  ThemeResolver --> PaletteTokens["DARK & LIGHT Palette Objects"]
  PaletteTokens --> ThemeContext["ThemeContext Provider"]
  ThemeContext --> ShellLayout["Shell Container"]
  ShellLayout --> GlassEffects["glassTint() & frostRadius()"]
```
Sources: `[app/src/theme.tsx:15-157](), [app/src/Shell.tsx:24-48]()`

---

## 2. Localization & Internationalization (i18n)

The internationalization subsystem is schema-driven, using English as the base type definition dictionary (`en.ts`) to validate all localized strings [app/src/i18n/en.ts:1-3](). Translation keys are strictly typed via message ID guards, preventing invalid or prototype-polluting lookups [app/tests/i18n.test.ts:66-75]().

Non-English locales (such as `zh.json`) are loaded asynchronously and verified against the English schema during test execution [app/locales/zh.json:1-174](), [app/tests/i18n.test.ts:24-35](). The i18n harness checks placeholder parity (e.g., `{version}`, `{count}`) between source strings and target translations, provides automatic fallback to English for missing keys, and handles locale-aware list formatting via `listOf` [app/tests/i18n.test.ts:59-64, 87-92]().

Title for the Internationalization System Architecture Diagram:
```mermaid
graph TD
  SourceSchema["en.ts Dictionary Schema"] --> TranslationEngine["translate() / t() Engine"]
  LocaleFiles["zh.json Locale Files"] --> TranslationEngine
  TranslationEngine --> FallbackHandler["Missing Key Fallback"]
  FallbackHandler --> ParameterInjection["Placeholder Interpolation"]
  ParameterInjection --> ValidationSuite["i18n.test.ts Parity Tests"]
```
Sources: `[app/src/i18n/en.ts:1-3](), [app/locales/zh.json:1-174](), [app/tests/i18n.test.ts:24-92]()`

---

