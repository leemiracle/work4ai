<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/dsh-superagent-prototype · page 7 Management Panel (Client) · fetched 2026-11-19 -->

# Management Panel (Client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/app.tsx](src/client/app.tsx)
- [src/client/route.ts](src/client/route.ts)
- [src/navigation.ts](src/navigation.ts)
- [tests/navigation.spec.ts](tests/navigation.spec.ts)

</details>



The management panel client is an embedded React single-page application hosted inside the orchestration runtime. It exposes a reactive UI for inspecting threads, evaluating admission decisions, monitoring ticket execution pipelines, and configuring system parameters and source integrations. 

For full details on sub-components, see the respective child pages:
- [Panel Shell, Routing, and Providers](#7.1) — `src/client/app.tsx`, `src/client/route.ts`, `src/client/provider.tsx`, navigation, index entry and bundle patching.
- [UI Primitives and Styling](#7.2) — `src/client/controls.tsx` components, widgets, `client.css` design tokens, marks, class-doc tests.
- [Panel Screens](#7.3) — Overview, execution, eval, thread/trigger, ticket/rows, settings, deployment screens.
- [Localization](#7.4) — `src/client/locales.ts` bilingual dictionary, `GLOSSARY` groupings, locale JSON dictionaries, text helpers.

Sources: [src/client/app.tsx:1-25](), [src/client/route.ts:1-25]()

---

## 7.1 Panel Shell, Routing, and Providers

The panel entry point initializes the root React component tree inside `src/client/app.tsx`, wrapping the application with data-fetching providers and context state managers defined in `src/client/provider.tsx`. Routing logic, URL synchronization, and session history preservation are managed in `src/client/route.ts` and `src/navigation.ts`, ensuring that tab states and query parameters persist across navigation actions and reloads.

```mermaid
graph TD
  A["AppShell[src/client/app.tsx]"] --> B["PanelProvider[src/client/provider.tsx]"]
  B --> C["RouteParser[src/client/route.ts]"]
  C --> D["Navigation[src/navigation.ts]"]
```
Sources: [src/client/app.tsx:1-19](), [src/client/route.ts:1-10](), [src/navigation.ts:1-15]()

For details, see [Panel Shell, Routing, and Providers](#7.1).

---

## 7.2 UI Primitives and Styling

Interface controls, interactive elements, and layout frames are constructed from modular components within `src/client/controls.tsx` and accompanying widgets. Visual styling relies on design tokens and class definitions declared in CSS stylesheets (`client.css`), supporting both light and dark display contexts and maintaining semantic accessibility markers.

```mermaid
graph TD
  A["ControlComponents[src/client/controls.tsx]"] --> B["Widgets[src/client/widgets.tsx]"]
  B --> C["DesignTokens[src/client/client.css]"]
```
Sources: [src/client/app.tsx:4-20]()

For details, see [UI Primitives and Styling](#7.2).

---

## 7.3 Panel Screens

The client organizes its functional areas into distinct views spanning overview dashboards, execution streams, evaluation monitors, thread triggers, ticket row breakdowns, and deployment settings. Each screen binds directly to orchestrator API endpoints to fetch live status updates and drive administrative mutations.

```mermaid
graph TD
  A["OverviewPage[src/client/overview.tsx]"] --> B["ExecutionScreen[src/client/execution.tsx]"]
  A --> C["EvalScreen[src/client/eval.tsx]"]
  A --> D["TriggerScreen[src/client/trigger.tsx]"]
  A --> E["TicketScreen[src/client/ticket.tsx]"]
  A --> F["SettingsScreen[src/client/settings.tsx]"]
```
Sources: [src/client/app.tsx:10-19]()

For details, see [Panel Screens](#7.3).

---

## 7.4 Localization

The management panel features full bilingual support for English and Chinese, powered by the dictionary structures and lookup helpers in `src/client/locales.ts`. Domain nomenclature and glossary mappings are structured into groups (`GLOSSARY`), allowing runtime translation of status keys, UI elements, and domain entities.

```mermaid
graph TD
  A["LocalesDictionary[src/client/locales.ts]"] --> B["GlossaryMappings[src/client/app.tsx]"]
  A --> C["TextHelpers[src/client/text.ts]"]
```
Sources: [src/client/app.tsx:9-16](), [src/client/route.ts:1-6]()

For details, see [Localization](#7.4).

---

