<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 10 Website, Docs and Localization · fetched 2026-11-16 -->

# Website, Docs and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/tests/telemetry_kill_switch_dispatch.rs](crates/cli/tests/telemetry_kill_switch_dispatch.rs)
- [crates/telemetry/src/actor.rs](crates/telemetry/src/actor.rs)
- [crates/telemetry/src/buffer.rs](crates/telemetry/src/buffer.rs)
- [crates/telemetry/src/client.rs](crates/telemetry/src/client.rs)
- [crates/telemetry/src/decision.rs](crates/telemetry/src/decision.rs)
- [crates/telemetry/src/envelope.rs](crates/telemetry/src/envelope.rs)
- [crates/telemetry/src/event.rs](crates/telemetry/src/event.rs)
- [crates/telemetry/src/lib.rs](crates/telemetry/src/lib.rs)
- [crates/telemetry/src/notice.rs](crates/telemetry/src/notice.rs)
- [crates/telemetry/src/tests.rs](crates/telemetry/src/tests.rs)
- [crates/tui/src/codex_model_cache.rs](crates/tui/src/codex_model_cache.rs)
- [crates/tui/src/telemetry_notice.rs](crates/tui/src/telemetry_notice.rs)
- [crates/tui/tests/integration/telemetry_contract.rs](crates/tui/tests/integration/telemetry_contract.rs)
- [docs/LOCALIZATION.md](docs/LOCALIZATION.md)
- [docs/TELEMETRY.md](docs/TELEMETRY.md)
- [scripts/check-tui-locale-parity.py](scripts/check-tui-locale-parity.py)
- [web/app/[locale]/community/page.tsx](web/app/[locale]/community/page.tsx)
- [web/app/[locale]/contribute/page.tsx](web/app/[locale]/contribute/page.tsx)
- [web/app/[locale]/docs/layout.tsx](web/app/[locale]/docs/layout.tsx)
- [web/app/[locale]/feed/page.tsx](web/app/[locale]/feed/page.tsx)
- [web/app/[locale]/install/page.tsx](web/app/[locale]/install/page.tsx)
- [web/app/[locale]/layout.tsx](web/app/[locale]/layout.tsx)
- [web/app/[locale]/models/page.tsx](web/app/[locale]/models/page.tsx)
- [web/app/[locale]/page.tsx](web/app/[locale]/page.tsx)
- [web/app/[locale]/runtime/page.tsx](web/app/[locale]/runtime/page.tsx)
- [web/app/globals.css](web/app/globals.css)
- [web/app/not-found.tsx](web/app/not-found.tsx)
- [web/components/footer.tsx](web/components/footer.tsx)
- [web/components/nav.tsx](web/components/nav.tsx)
- [web/lib/locale-layout.test.ts](web/lib/locale-layout.test.ts)
- [web/lib/public-copy.test.ts](web/lib/public-copy.test.ts)
- [web/tailwind.config.ts](web/tailwind.config.ts)

</details>



## Purpose and Scope
This page serves as a high-level overview of Codewhale's external-facing surfaces, including the Next.js marketing and documentation site (`web/`), localization infrastructure spanning TUI locale packs and web dictionaries (`crates/localization/`, `web/lib/i18n/`), content contracts and drift checks, and the cross-platform pet companion app (`pet/`). 

As a parent wiki page, this document summarizes architectural concepts and routes to dedicated child pages for deep technical details.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Website User Request"] --> NL2["Localized Dictionaries"]
        NL3["Terminal TUI Text"] --> NL4["Locale JSON Packs"]
    end
    subgraph "Code Entity Space"
        NL2 --> CE1["web/app/[locale]/layout.tsx"]
        CE1 --> CE2["web/app/[locale]/page.tsx"]
        NL4 --> CE3["crates/localization/locales/en.json"]
        CE3 --> CE4["scripts/check-tui-locale-parity.py"]
    end
```
Sources: `web/app/[locale]/layout.tsx:1-130`, `web/app/[locale]/page.tsx:1-50`, `docs/LOCALIZATION.md:39-65`

---

## 10.1. Web App (`web/`)
The Next.js marketing and documentation site is located in `web/`. It uses App Router architecture with dynamic locale routing (`web/app/[locale]/`), custom variable fonts (`sansLatin` and `sansExt` defined in `web/app/[locale]/layout.tsx:22-54`), and a role-based CSS token system (`web/app/globals.css:1-31`, `web/tailwind.config.ts:1-90`). The app manages static edge caching, server-side data revalidation against runtime facts, and localized layouts for navigation, footers, and interactive terminal captures.

For details, see [Web App (web/)](#10.1).

Sources: `web/app/[locale]/layout.tsx:1-130`, `web/app/globals.css:1-31`, `web/tailwind.config.ts:1-90`

---

## 10.2. Public Surface Facts and Content Contracts
Codewhale maintains strict data and content contracts between core build artifacts and public web surfaces. Machine-readable facts (`facts.generated.ts`, `public-surface-facts.json`) feed schema definitions and release badges. Automated test suites (`web/lib/public-copy.test.ts:1-50`) verify public copy invariants, preventing unreleased managed-product terms from leaking into public marketing and enforcing documentation map parity.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PS1["Release Documentation & Facts"] --> PS2["Public Copy Verification"]
    end
    subgraph "Code Entity Space"
        PS2 --> CE5["web/lib/public-copy.test.ts"]
        CE5 --> CE6["web/app/[locale]/install/page.tsx"]
        CE5 --> CE7["web/components/footer.tsx"]
    end
```
Sources: `web/lib/public-copy.test.ts:1-50`, `web/app/[locale]/install/page.tsx:1-30`, `web/components/footer.tsx:1-80`

For details, see [Public Surface Facts and Content Contracts](#10.2).

Sources: `web/lib/public-copy.test.ts:1-50`, `web/app/[locale]/install/page.tsx:1-30`

---

## 10.3. Localization and Translations
Localization is partitioned across three primary surfaces: TUI locale JSON packs (`crates/localization/locales/`), web i18n dictionaries (`web/lib/i18n/dictionaries/`), and translated documentation (`docs/zh_hans/`). CI pipelines and parity scripts (`scripts/check-tui-locale-parity.py`) enforce exact raw key parity against English reference packs, while fallback mechanisms handle partial website localization states.

For details, see [Localization and Translations](#10.3).

Sources: `docs/LOCALIZATION.md:1-114`, `crates/tui/src/codex_model_cache.rs:1-45`

---

## 10.4. Pet Companion App (`pet/`)
The `pet/` directory houses the cross-platform companion application. It features a TypeScript core shared with the TUI's pet mode, native shell integrations for Android, iOS, and macOS, and structured recording tapes that mirror core agent activities.

For details, see [Pet Companion App](#10.4).

Sources: `web/app/[locale]/page.tsx:97-100`, `web/components/footer.tsx:34-38`

---

