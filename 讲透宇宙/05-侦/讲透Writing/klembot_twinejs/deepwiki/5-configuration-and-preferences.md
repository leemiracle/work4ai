<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · page 5 Configuration and Preferences · fetched 2026-11-12 -->

# Configuration and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- public/locales/en-US.json
- src/dialogs/__tests__/app-prefs.test.tsx
- src/dialogs/app-prefs.tsx
- src/routes/index.tsx
- src/store/prefs/defaults.ts
- src/store/prefs/prefs.types.ts
- src/test-util/fakes.ts
- src/util/__tests__/locales.test.ts
- src/util/i18n.ts

</details>



The Configuration and Preferences section oversees how user preferences, application settings, visual themes, and localization (i18n) are managed within Twine. This parent page provides a high-level architectural overview of how user settings and language resources flow through the application.

For detailed technical documentation, see the child pages:
- [Preferences System](#5.1) — Details the preferences state shape, defaults, reducers, persistence, theme management, and the `AppPrefsDialog` component.
- [Internationalization](#5.2) — Explains the `i18next` configuration in web and Electron environments, locale loading, supported languages, and the translation workflow.

---

## Configuration and Preferences Architecture

Twine centralizes user settings and localization to ensure a consistent experience across both web and desktop environments. The architecture bridges user-facing controls with the underlying Redux-like React Context and translation modules.

```mermaid
graph TD
    User["User Interface"] -->|dispatches| AppPrefsDialog["src/dialogs/app-prefs.tsx"]
    AppPrefsDialog -->|updates| PrefsContext["src/store/prefs"]
    PrefsContext -->|persists via| Storage["Local Storage / IPC"]
    
    User -->|selects locale| I18nModule["src/util/i18n.ts"]
    I18nModule -->|loads JSON| LocaleFiles["public/locales/en-US.json"]

    sub-topic1["For details on preferences, see 5.1 Preferences System"]
    sub-topic2["For details on localization, see 5.2 Internationalization"]
```

**Diagram: Configuration and Localization Flow**

Sources:
- [src/dialogs/app-prefs.tsx:1-119]()
- [src/store/prefs/prefs.types.ts:1-130]()
- [src/util/i18n.ts:1-21]()
- [public/locales/en-US.json:1-58]()

---

## Preferences and Theme Management

Twine maintains a strongly-typed preferences state (`PrefsState`) defined in `src/store/prefs/prefs.types.ts`. Default values—such as default font scales, dialog widths, themes (`appTheme`), and active story formats—are initialized via `src/store/prefs/defaults.ts`. 

Users modify these settings through the application preferences dialog (`src/dialogs/app-prefs.tsx`), which dispatches updates through `PrefsContext`. Themes and editor configurations update reactively across components.

```mermaid
graph TD
    Defaults["src/store/prefs/defaults.ts"] -->|initializes| PrefsState["src/store/prefs/prefs.types.ts"]
    PrefsState -->|managed by| PrefsContext["PrefsContext"]
    PrefsContext -->|rendered in| AppPrefsDialog["src/dialogs/app-prefs.tsx"]
    AppPrefsDialog -->|triggers| SetPref["setPref action"]
```

**Diagram: Preferences State Lifecycle**

Sources:
- [src/store/prefs/defaults.ts:1-36]()
- [src/store/prefs/prefs.types.ts:1-130]()
- [src/dialogs/app-prefs.tsx:1-119]()

For complete details on the state shape, default configurations, action types, and persistence layer, see [Preferences System](#5.1).

---

## Internationalization and Localization

Language selection and UI translation are managed using `i18next` configured inside `src/util/i18n.ts`. Translation strings are stored in JSON format under directories like `public/locales/en-US.json`, supporting localized UI labels across dialogs, toolbars, and menus.

```mermaid
graph TD
    LocalePref["prefs.locale"] -->|determines language| I18nInstance["src/util/i18n.ts"]
    I18nInstance -->|fetches via HttpBackend| LocaleJSON["public/locales/en-US.json"]
    LocaleJSON -->|translates| UIComponents["React Components"]
```

**Diagram: Localization Pipeline**

Sources:
- [src/util/i18n.ts:1-21]()
- [public/locales/en-US.json:1-58]()

For complete details on supported locales, fallback rules, and translation loading, see [Internationalization](#5.2).

---

