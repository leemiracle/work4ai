<!-- source: DeepWiki mcp.deepwiki.com · repo Zfinix/eleven · page 6 Home, Projects & Settings · fetched 2026-11-16 -->

# Home, Projects & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/chat/Conversation.tsx](app/src/chat/Conversation.tsx)
- [app/src/chat/threadMenu.ts](app/src/chat/threadMenu.ts)
- [app/src/engine/binaryInfo.ts](app/src/engine/binaryInfo.ts)
- [app/src/home/AgentActivity.tsx](app/src/home/AgentActivity.tsx)
- [app/src/home/Canvas.tsx](app/src/home/Canvas.tsx)
- [app/src/home/Landing.tsx](app/src/home/Landing.tsx)
- [app/src/home/WhatsNew.tsx](app/src/home/WhatsNew.tsx)
- [app/src/settings/catalog.ts](app/src/settings/catalog.ts)
- [app/src/settings/store.ts](app/src/settings/store.ts)
- [app/tests/rea-objc.test.ts](app/tests/rea-objc.test.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of Eleven's non-workbench surfaces: the landing page, home screen components, project management, command palette, and the Zod-backed settings and configuration subsystem. 

As a parent page, it summarizes the architecture of these non-workbench modules and links to detailed child pages for deeper technical walkthroughs.

---

## 6.1 Home Screen & What's New

The home experience greets users with a landing interface (`Landing`) [app/src/home/Landing.tsx:45-61] featuring a centralized chat composer, quick starter suggestions for binaries, shaders, and models, and an integrated preview canvas (`Canvas`) [app/src/home/Canvas.tsx:57-101] that surfaces decompiled functions or tool outputs inline. 

The sidebar and landing integration incorporates real-time agent activity tracking via `AgentActivity` [app/src/home/AgentActivity.tsx:56-82], highlighting ongoing tasks and proposed edits from active ACP sessions. Additionally, release notes and feature announcements are displayed using the `WhatsNew` component [app/src/home/WhatsNew.tsx:103-141], rendering aside-style cards complete with release art and interactive paginators.

```mermaid
graph TD
    LandingScreen["Landing"] -->|embeds| Composer["Composer Component"]
    LandingScreen -->|renders| Suggestions["Suggestion Cards"]
    HomeShell["Home Shell"] -->|hosts| Canvas["Canvas Component"]
    HomeShell -->|tracks| AgentAct["AgentActivity"]
    HomeShell -->|displays| WhatsNew["WhatsNew Announcement Card"]
    
    subgraph "Code Entity Space"
        LandingScreen --> FileLanding["app/src/home/Landing.tsx:45"]
        Canvas --> FileCanvas["app/src/home/Canvas.tsx:57"]
        AgentAct --> FileAgentActivity["app/src/home/AgentActivity.tsx:56"]
        WhatsNew --> FileWhatsNew["app/src/home/WhatsNew.tsx:103"]
    end
```
*Diagram 1: Natural Language to Code Entity Space mapping for Home UI components.*

**Sources:**
- `app/src/home/Landing.tsx:45-61`
- `app/src/home/Canvas.tsx:57-101`
- `app/src/home/AgentActivity.tsx:56-82`
- `app/src/home/WhatsNew.tsx:103-141`

For detailed breakdowns of the landing canvas layout, sidebar integrations, and news feed logic, see [Home Screen & What's New](#6.1).

---

## 6.2 Projects & Palette

Projects manage target binaries, discovered architectural slices [app/src/engine/binaryInfo.ts:5-10], project persistence, and associated workspace files. The projects page handles listing recent targets, categorizing file types with distinct file icons, and invoking the command and file palette for fast navigation.

**Sources:**
- `app/src/engine/binaryInfo.ts:5-10`

For full technical specifications on project file structures, project loading procedures, and palette indexing, see [Projects & Palette](#6.2).

---

## 6.3 Settings System

Eleven's configuration infrastructure is built around a strongly-typed Zod-backed settings store [app/src/settings/store.ts:1-165] that defines global defaults, permissions, appearance tokens, editor behavior, tool paths (`PATH_KEYS`), and toolchain preferences.

Settings screens and controls are dynamically constructed via catalog definitions [app/src/settings/catalog.ts:29-127]. The context type `Ctx` exposes stateupdaters, toasts, probes, and reset actions that allow settings sections to safely modify store values and trigger side effects such as toolchain adoption [app/src/settings/catalog.ts:110] or folder clearance [app/src/settings/catalog.ts:18].

```mermaid
graph TD
    UserSettings["Settings Store"] -->|validates via| ZodSchema["Zod Schema Definitions"]
    UserSettings -->|provides state to| Catalog["catalog.ts Ctx"]
    Catalog -->|builds rows via| Helpers["makeHelpers tg/seg/sel/path"]
    Helpers -->|invokes updates| StoreSave["saveSettings / Store"]

    subgraph "Code Entity Space"
        UserSettings --> FileStore["app/src/settings/store.ts:52"]
        Catalog --> FileCatalog["app/src/settings/catalog.ts:29"]
        Helpers --> FileHelpers["app/src/settings/catalog.ts:87"]
    end
```
*Diagram 2: Settings Data Flow mapping from store definitions to catalog helpers.*

**Sources:**
- `app/src/settings/store.ts:1-165`
- `app/src/settings/catalog.ts:29-127`

For complete details on the settings store schema, catalog pages, and system probes, see [Settings System](#6.3).

---

## 6.4 Keybindings, Menus & Notifications

Navigation across non-workbench and workbench surfaces relies on a centralized command registry, customizable keymaps (`KEYMAP_IDS`), menu bar definitions (`useMenuBar`), and notification systems (including moments, toasts, and completion alerts configured in `Settings`).

**Sources:**
- `app/src/settings/store.ts:8-9`

For details on command registration, keyboard shortcut overrides, and notification dispatchers, see [Keybindings, Menus & Notifications](#6.4).

---

