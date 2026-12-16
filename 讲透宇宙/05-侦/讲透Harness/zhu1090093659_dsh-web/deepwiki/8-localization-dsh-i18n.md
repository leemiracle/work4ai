<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · page 8 Localization (dsh-i18n) · fetched 2026-11-13 -->

# Localization (dsh-i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md)
- [.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md](.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.zh.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/i18n.md](docs/i18n.md)
- [docs/release-notes/v0.2.1.md](docs/release-notes/v0.2.1.md)
- [packages/AGENTS.md](packages/AGENTS.md)
- [scripts/verify-docs.mjs](scripts/verify-docs.mjs)
- [scripts/verify-docs.test.mjs](scripts/verify-docs.test.mjs)

</details>



This section provides a high-level overview of the localization system in the DeepSeek Harness (DSH) Web ecosystem, focusing on the `dsh-i18n` language-pack package and the conventions used for localization in individual plugins. It explains how the third language (Russian) support is managed centrally, how language packs integrate with per-plugin locales, and how verification tooling enforces language consistency and quality. Detailed technical information and usage instructions are covered in the child pages.

---

## Overview of Localization in dsh-web

The DSH Web platform uses a structured multi-language localization system to support English (`en`), Simplified Chinese (`zh`), and Russian (`ru`) languages. Each plugin package maintains its own set of locale dictionaries for `zh` and `en`, which are fully type-checked and enforced for key parity at compile time. This ensures consistent bilingual coverage within each package.

For additional languages beyond `zh` and `en`, especially Russian (`ru`), a centralized approach is adopted: The `dsh-i18n` package acts as a dedicated language pack that provides the full Russian translations for all plugins in a single place. This design avoids scattering the translation workload and review process across multiple packages, simplifying maintenance and contribution.

At runtime, the localization mechanism integrates plugin-specific dictionaries with the global catalog managed by the framework’s SDK locale service, enabling seamless language switching and fallback handling.

---

## Centralized Russian Language Pack (`dsh-i18n`)

The `dsh-i18n` package is a pure browser-side plugin responsible for managing the Russian translations for all DSH plugin namespaces. It works as follows:

- In `dsh-i18n`, the Russian language is registered globally via `ctx.locale.addLanguage({ id: 'ru', label: 'Русский', fallback: 'en' })`.
- The package then registers Russian locale dictionaries separately for each plugin’s namespace using `ctx.locale.register(ns, 'ru', dict)`. Here, `ns` refers to the plugin’s namespace, and `dict` is the Russian translation dictionary.
- Each plugin package continues to own and ship its own `zh` and `en` dictionaries exclusively. `ru` dictionaries live only in `dsh-i18n`, located at `packages/dsh-i18n/src/client/ru/<pluginShortName>.ts`.
- There is a central map of namespaces to these Russian dictionary modules in `src/client/ru/index.ts`.
- This approach keeps source packages unchanged for Russian, centralizes the translation effort, ensures parity, and streamlines external contribution review.

### Registration Failure Semantics

- `addLanguage` throws if the language id is already registered or fallback chain is invalid; errors during this are caught to allow registering dictionaries.
- `register` throws if the `(namespace, locale)` pair is registered multiple times.
- Registrations are idempotent and disposable.

### Runtime Behavior for Legacy Sidebar Rows

- Some legacy sidebar UI components in plugins like `dsh-task-board` and others rendered text using localized helpers tied to `documentElement.lang`, causing them to ignore dynamic language switching.
- This was addressed by wiring their localized helpers to `ctx.locale.bind(NS)` to listen to the SDK’s locale events dynamically.
- The sidebar entry core supports an optional `refresh` subscription that updates UI labels and tooltips on language change.
- This ensures language switching applies immediately without page reloads.

---

## i18n Key Consistency and Audit Gate

A comprehensive repository gate and audit tooling (`scripts/i18n-audit.mjs`) enforce critical invariants to maintain localization quality:

- Verifies parity of message keys between `zh` and `en` dictionaries in each plugin.
- Verifies that placeholders (`{placeholder}`) are consistent across `zh`, `en`, and `ru`.
- Checks that `ru` dictionaries in `dsh-i18n` fully cover the `zh` keys of every plugin.
- Scans client-side source code for untranslated Chinese (CJK) text literals outside of dictionaries, whitelisting only annotated lines.
- Allows line/file opt-outs via `i18n-allow: <reason>` comments.
- Reports per-namespace coverage and exports JSON templates for translators.

This gate is integrated as a core pre-merge check alongside type checking, testing, and docs verification, ensuring no regressions.

---

## UI Localization Workflow Summary

1. Plugins maintain and ship bilingual (zh/en) locale dictionaries internally.
2. Russian translations reside in `dsh-i18n`, mapping plugin namespaces to their respective ru dictionaries.
3. Upon startup, `dsh-i18n` registers Russian language and hooks up all `ru` dictionaries.
4. Plugins use `ctx.locale` scoped translation seats (`ctx.locale.bind(ns)`) in their UI components, enabling reactive localization.
5. Language switching updates UI promptly, covering shell and plugin client components.
6. Localization consistency is enforced with `pnpm i18n:check` (which runs the audit script).
7. Docs follow strict bilingual pairing, enforced by `pnpm docs:check`, including README triplets with English, Chinese, and pairing records.

---

## Relation of dsh-i18n to Per-Plugin Locale Conventions

Each plugin package defines its `zh` and `en` translations internally in `src/client/locales/` or similar structures. These are registered with the SDK locale system scoped to the plugin namespace.

The `dsh-i18n` package complements this by registering the third language `ru` dictionaries centrally for all plugins, avoiding duplication of Russian translation files inside every plugin.

This means:

- Package source remains focused on bilingual support.
- `dsh-i18n` acts as a centralized Russian language pack, with a clean separation of responsibilities.
- The codebase and audit gating rely on the assumption that only `zh/en` pairs reside in the plugin packages.
- RU support is effectively a "plug-in" layer that plugs into existing namespaces.
  
This layered approach aligns with maintainability, separation of concerns, and efficient workload distribution.

---

## Further Reading and Details

This page provides a high-level overview of the localization strategy and language pack architecture in dsh-web. For implementation specifics and verification details, please refer to the dedicated child pages:

- [Language Pack Architecture](#8.1) — Details on the internal structure of the `dsh-i18n` package, registration wiring, and the organization of Russian locale overrides for each plugin.
- [README i18n & Docs Verification](#8.2) — Explanation of the README bilingual triplet files, their pairing mechanism, the `verify-docs.mjs` automation script for documentation consistency, and how localized docs are maintained.

---

## Diagrams: Bridging Natural Language Space to Code Entities

### Diagram 1: Localization Package and Plugin Namespace Integration

```mermaid
graph TD
  NL[Natural Language Space] -->|dictionary keys| ZH_EN[Plugin zh/en locales]
  NL -->|dictionary keys| RU[dsh-i18n ru locales]

  subgraph Plugin1 "dsh-task-board"
    NS1[Namespace: dsh-task-board]
    ZH_EN --> NS1
    RU --> NS1
  end

  subgraph Plugin2 "dsh-ssh"
    NS2[Namespace: dsh-ssh]
    ZH_EN --> NS2
    RU --> NS2
  end

  NL --> LocaleService["SDK ctx.locale Service"]
  LocaleService --> NS1
  LocaleService --> NS2

  RU -->|register(ns, "ru", dict)| LocaleService
  ZH_EN -->|register(ns, {zh,en})| LocaleService
```

This diagram shows the split of language dictionaries: plugins own bilingual `zh/en` locales, and the centralized `dsh-i18n` owns the `ru` locales for each plugin namespace, all registered with the SDK's locale service.

---

### Diagram 2: Localization Flow from Dictionaries to UI Components

```mermaid
graph LR
  DSH_UI["Client UI Component"]
  LocaleService["ctx.locale Service"]
  Dict_ZH_EN["Plugin's zh/en dict"]
  Dict_RU["dsh-i18n ru dict"]

  LocaleService -->|bind(ns)| DSH_UI
  Dict_ZH_EN -->|register(ns, {zh, en})| LocaleService
  Dict_RU -->|register(ns, 'ru')| LocaleService

  subgraph Runtime
    LocaleService
    DSH_UI
  end
```

Here the client UI component binds to a translate seat (namespace-bound) from the locale service, which serves translations from both plugin-local bilingual dictionaries and centralized Russian dictionaries.

---

## Sources

- `.agents/notes/implemented/architecture/2026-08-31-dsh-i18n-language-pack.md:1-35`  
- `docs/i18n.md:1-75`  
- `docs/AGENTS.md:1-153`  
- `scripts/verify-docs.mjs:1-153`

---

