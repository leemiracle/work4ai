<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 6 UI Components · fetched 2026-11-12 -->

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/desktop/ColorSelect.vue](src/components/desktop/ColorSelect.vue)
- [src/components/desktop/IconSelect.vue](src/components/desktop/IconSelect.vue)
- [src/components/mobile/ColorSelectionSheet.vue](src/components/mobile/ColorSelectionSheet.vue)
- [src/components/mobile/IconSelectionSheet.vue](src/components/mobile/IconSelectionSheet.vue)
- [src/components/mobile/ListItemSelectionSheet.vue](src/components/mobile/ListItemSelectionSheet.vue)
- [src/components/mobile/TransactionTagSelectionSheet.vue](src/components/mobile/TransactionTagSelectionSheet.vue)
- [src/components/mobile/TreeViewSelectionSheet.vue](src/components/mobile/TreeViewSelectionSheet.vue)
- [src/components/mobile/TwoColumnListItemSelectionSheet.vue](src/components/mobile/TwoColumnListItemSelectionSheet.vue)
- [src/lib/common.ts](src/lib/common.ts)
- [src/lib/ui/mobile.ts](src/lib/ui/mobile.ts)
- [src/lib/webauthn.ts](src/lib/webauthn.ts)

</details>



This page provides an overview of the cross-platform UI strategy in ezBookkeeping, covering the desktop and mobile stacks, the shared pattern architecture that decouples business logic from rendering, and key selection and input components. 

ezBookkeeping implements a dual-UI architecture where a single codebase provides tailored experiences for desktop browsers and mobile devices. Business logic, data models, internationalization, and Pinia stores are shared across platforms, while the visual presentation layer uses **Vuetify** for desktop and **Framework7** for mobile.

For detailed technical documentation on each subsystem, see the respective child pages:
- [Desktop UI with Vuetify](#6.1) — Document the desktop UI implementation using Vuetify components, Material Design patterns, and SCSS overrides
- [Mobile UI with Framework7](#6.2) — Document the mobile UI implementation using Framework7 components, sheets/popups, font-size themes, and native iOS/Android patterns
- [Shared Component Patterns](#6.3) — Explain the composable pattern for sharing business logic between desktop and mobile UIs, plus shared common components (`MapView`, `ItemIcon`)
- [DateTime Selection Components](#6.4) — Document the date/time picker components with support for various calendar types and timezones
- [Specialized Input Components](#6.5) — Explain specialized inputs including `AmountInput` (desktop) and `NumberPadSheet` (mobile) with formula/evaluator support, and number inputs

---

## Dual UI Strategy & Architecture Overview

The application organizes its presentation layer into two distinct folders under `src/views/` and `src/components/`: `desktop/` and `mobile/`. Common business logic and data manipulation functions reside in composables and base modules (such as `src/components/base/`), allowing both Vuetify and Framework7 components to bind against identical data flows and validation rules.

### Component Architecture Overview

The following diagram illustrates how platform-specific views and selection wrappers consume shared base logic and utility functions, bridging natural language concepts to code entities.

```mermaid
graph TD
    subgraph Desktop_Layer_Vuetify
        D_2COL["TwoColumnSelect.vue"]
        D_ICON["ItemIcon.vue"]
        D_COLOR_SELECT["ColorSelect.vue"]
        D_ICON_SELECT["IconSelect.vue"]
    end

    subgraph Mobile_Layer_Framework7
        M_MAP_SHEET["MapSheet.vue"]
        M_LIST_POPUP["ListItemSelectionPopup.vue"]
        M_ICON["ItemIcon.vue"]
        M_UTIL["lib/ui/mobile.ts"]
        M_COLOR_SHEET["ColorSelectionSheet.vue"]
        M_ICON_SHEET["IconSelectionSheet.vue"]
        M_LIST_SHEET["ListItemSelectionSheet.vue"]
        M_2COL_SHEET["TwoColumnListItemSelectionSheet.vue"]
        M_TREEVIEW_SHEET["TreeViewSelectionSheet.vue"]
        M_TAG_SHEET["TransactionTagSelectionSheet.vue"]
    end

    subgraph Shared_Component_Files
        MAP_VIEW["MapView.vue"]
    end

    M_MAP_SHEET --> MAP_VIEW
    D_ICON --> ITEM_ICON_BASE["ItemIconBase.ts"]
    M_ICON --> ITEM_ICON_BASE
    D_COLOR_SELECT --> LIB_COLOR["lib/color.ts"]
    M_COLOR_SHEET --> LIB_COLOR
    D_ICON_SELECT --> LIB_ICON["lib/icon.ts"]
    M_ICON_SHEET --> LIB_ICON
    M_LIST_SHEET --> LIB_ICON
    M_2COL_SHEET --> LIB_ICON
    M_TREEVIEW_SHEET --> LIB_ICON
    M_TAG_SHEET --> TRANSACTION_TAG_SELECTION_BASE["TransactionTagSelectionBase.ts"]
    M_2COL_SHEET --> TWO_COLUMN_LIST_ITEM_SELECTION_BASE["TwoColumnListItemSelectionBase.ts"]
    M_TREEVIEW_SHEET --> TWO_LEVEL_ITEM_SELECTION_BASE["TwoLevelItemSelectionBase.ts"]
    M_UTIL --> LIB_COMMON["lib/common.ts"]
    M_COLOR_SHEET --> LIB_COMMON
    M_ICON_SHEET --> LIB_COMMON
    D_COLOR_SELECT --> LIB_COMMON
    D_ICON_SELECT --> LIB_COMMON
```

Sources: [src/components/mobile/MapSheet.vue:1-36](), [src/components/common/MapView.vue:1-27](), [src/components/desktop/ItemIcon.vue:1-53](), [src/components/mobile/ItemIcon.vue:1-30](), [src/components/desktop/ColorSelect.vue:1-13](), [src/components/mobile/ColorSelectionSheet.vue:1-14](), [src/lib/color.ts](), [src/components/desktop/IconSelect.vue:1-13](), [src/components/mobile/IconSelectionSheet.vue:1-13](), [src/lib/icon.ts](), [src/components/mobile/ListItemSelectionSheet.vue:1-10](), [src/components/mobile/TwoColumnListItemSelectionSheet.vue:1-17](), [src/components/mobile/TreeViewSelectionSheet.vue:1-17](), [src/components/mobile/TransactionTagSelectionSheet.vue:1-24](), [src/components/base/TransactionTagSelectionBase.ts](), [src/components/base/TwoColumnListItemSelectionBase.ts](), [src/components/base/TwoLevelItemSelectionBase.ts](), [src/lib/ui/mobile.ts:1-52](), [src/lib/common.ts:1-50]()

---

## Desktop UI with Vuetify

The desktop UI leverages **Vuetify 3** to provide a dense, information-rich interface optimized for mouse and keyboard usage across wide viewports. It implements Material Design guidelines, custom SCSS overrides, and rich table layouts for multi-record management. Components like `ColorSelect.vue` [src/components/desktop/ColorSelect.vue:1-13]() and `IconSelect.vue` [src/components/desktop/IconSelect.vue:1-13]() demonstrate the use of Vuetify's `v-select` component to create custom dropdowns for color and icon selection. These components manage their own internal state for tabs and selected items, and use `scrollToSelectedItem` [src/lib/ui/common.ts]() to ensure the selected item is visible when the menu opens.

For detailed technical documentation, custom theme adjustments, and SCSS configurations, see [Desktop UI with Vuetify](#6.1).

Sources: [src/components/desktop/ItemIcon.vue:1-53](), [src/components/desktop/ColorSelect.vue:1-13](), [src/components/desktop/IconSelect.vue:1-13](), [src/lib/ui/common.ts]()

---

## Mobile UI with Framework7

The mobile UI utilizes **Framework7** to deliver native-feeling touch interactions, supporting iOS and Material Design themes, dynamic font-size scaling, and swipe-to-close sheets/popups. Common mobile patterns include bottom action sheets (`f7-sheet`) for pickers and full-screen views for complex filtering. Examples include `ColorSelectionSheet.vue` [src/components/mobile/ColorSelectionSheet.vue:1-14]() for color picking, `IconSelectionSheet.vue` [src/components/mobile/IconSelectionSheet.vue:1-13]() for icon selection, and `TransactionTagSelectionSheet.vue` [src/components/mobile/TransactionTagSelectionSheet.vue:1-24]() for managing transaction tags. These components structure their layouts using `f7-sheet` [src/components/mobile/ColorSelectionSheet.vue:2-4]() and `f7-toolbar` [src/components/mobile/ColorSelectionSheet.vue:5-14](), alongside `f7-searchbar` [src/components/mobile/TransactionTagSelectionSheet.vue:10-17]() for filtering. The `lib/ui/mobile.ts` [src/lib/ui/mobile.ts:1-52]() module provides functions for loading indicators (`showLoading`, `hideLoading` [src/lib/ui/mobile.ts:31-52]()), popovers, and font scaling (`setAppFontSize` [src/lib/ui/mobile.ts:109-122]()).

For details on mobile component design, touch handlers, and font scaling, see [Mobile UI with Framework7](#6.2).

Sources: [src/components/mobile/MapSheet.vue:1-36](), [src/components/mobile/ColorSelectionSheet.vue:1-14](), [src/components/mobile/IconSelectionSheet.vue:1-13](), [src/components/mobile/TransactionTagSelectionSheet.vue:1-24](), [src/lib/ui/mobile.ts:1-122]()

---

## Shared Component Patterns

To eliminate duplication, cross-cutting features and UI state coordination are abstracted into composables and base classes located under `src/components/base/`. Components such as `MapView` and `ItemIcon` provide universal rendering for geographic locations and entity icons across both platforms. Composables like `useTwoColumnListItemSelectionBase` [src/components/base/TwoColumnListItemSelectionBase.ts]() and `useTwoLevelItemSelectionBase` [src/components/base/TwoLevelItemSelectionBase.ts]() are used by mobile components like `TwoColumnListItemSelectionSheet.vue` [src/components/mobile/TwoColumnListItemSelectionSheet.vue:99-108]() and `TreeViewSelectionSheet.vue` [src/components/mobile/TreeViewSelectionSheet.vue:78-85]() to share filtering and selection logic. Utility functions in `src/lib/common.ts` [src/lib/common.ts:1-50]() such as `arrayContainsFieldValue` are also widely used across both platforms to check for item existence in arrays.

For an in-depth explanation of the composable architecture and shared element bindings, see [Shared Component Patterns](#6.3).

### UI Data Flow & Code Entity Mapping

The following diagram maps the relationship between shared components, composables, and platform-specific UI consumers in code entity space.

```mermaid
graph LR
    subgraph Code_Entity_Space
        MAP_VIEW["MapView.vue (src/components/common/MapView.vue)"]
        ITEM_ICON_BASE["useItemIconBase (src/components/base/ItemIconBase.ts)"]
        I18N_HELP["useI18n (src/locales/helpers.ts)"]
        TWO_COL_BASE["useTwoColumnListItemSelectionBase (src/components/base/TwoColumnListItemSelectionBase.ts)"]
        TWO_LEVEL_BASE["useTwoLevelItemSelectionBase (src/components/base/TwoLevelItemSelectionBase.ts)"]
        TAG_SELECTION_BASE["useTransactionTagSelectionBase (src/components/base/TransactionTagSelectionBase.ts)"]
        LIB_COMMON["lib/common.ts"]
        LIB_ICON["lib/icon.ts"]
        LIB_COLOR["lib/color.ts"]
    end

    subgraph Desktop_UI
        D_ICON["ItemIcon.vue (src/components/desktop/ItemIcon.vue)"]
        D_COLOR_SELECT["ColorSelect.vue (src/components/desktop/ColorSelect.vue)"]
        D_ICON_SELECT["IconSelect.vue (src/components/desktop/IconSelect.vue)"]
    end

    subgraph Mobile_UI
        M_MAP_SHEET["MapSheet.vue (src/components/mobile/MapSheet.vue)"]
        M_ICON["ItemIcon.vue (src/components/mobile/ItemIcon.vue)"]
        M_COLOR_SHEET["ColorSelectionSheet.vue (src/components/mobile/ColorSelectionSheet.vue)"]
        M_ICON_SHEET["IconSelectionSheet.vue (src/components/mobile/IconSelectionSheet.vue)"]
        M_2COL_SHEET["TwoColumnListItemSelectionSheet.vue (src/components/mobile/TwoColumnListItemSelectionSheet.vue)"]
        M_TREEVIEW_SHEET["TreeViewSelectionSheet.vue (src/components/mobile/TreeViewSelectionSheet.vue)"]
        M_TAG_SHEET["TransactionTagSelectionSheet.vue (src/components/mobile/TransactionTagSelectionSheet.vue)"]
    end

    MAP_VIEW --> M_MAP_SHEET
    ITEM_ICON_BASE --> D_ICON
    ITEM_ICON_BASE --> M_ICON
    I18N_HELP --> MAP_VIEW
    TWO_COL_BASE --> M_2COL_SHEET
    TWO_LEVEL_BASE --> M_TREEVIEW_SHEET
    TAG_SELECTION_BASE --> M_TAG_SHEET
    LIB_COMMON --> D_COLOR_SELECT
    LIB_COMMON --> D_ICON_SELECT
    LIB_COMMON --> M_COLOR_SHEET
    LIB_COMMON --> M_ICON_SHEET
    LIB_ICON --> D_ICON_SELECT
    LIB_ICON --> M_ICON_SHEET
    LIB_ICON --> M_2COL_SHEET
    LIB_ICON --> M_TREEVIEW_SHEET
    LIB_COLOR --> D_COLOR_SELECT
    LIB_COLOR --> M_COLOR_SHEET
```

Sources: [src/components/common/MapView.vue:1-27](), [src/components/mobile/MapSheet.vue:16-34](), [src/components/desktop/ItemIcon.vue:1-53](), [src/components/mobile/ItemIcon.vue:1-30](), [src/components/base/TwoColumnListItemSelectionBase.ts](), [src/components/mobile/TwoColumnListItemSelectionSheet.vue:99-108](), [src/components/base/TwoLevelItemSelectionBase.ts](), [src/components/mobile/TreeViewSelectionSheet.vue:78-85](), [src/components/base/TransactionTagSelectionBase.ts](), [src/components/mobile/TransactionTagSelectionSheet.vue:100-110](), [src/lib/common.ts:1-50](), [src/components/desktop/ColorSelect.vue:107-113](), [src/components/desktop/IconSelect.vue:130-137](), [src/components/mobile/ColorSelectionSheet.vue:89-95](), [src/components/mobile/IconSelectionSheet.vue:102-105](), [src/lib/icon.ts](), [src/components/desktop/IconSelect.vue:84-86](), [src/components/mobile/IconSelectionSheet.vue:61-63](), [src/components/mobile/TwoColumnListItemSelectionSheet.vue:33-36](), [src/components/mobile/TreeViewSelectionSheet.vue:29-32](), [src/lib/color.ts](), [src/components/desktop/ColorSelect.vue:65-67](), [src/components/mobile/ColorSelectionSheet.vue:44-46]()

---

## DateTime Selection Components

Date and time selection components handle complex scheduling requirements, supporting Gregorian, Buddhist, Chinese, and Persian calendars, fiscal year boundaries, and timezone offsets. 

For complete documentation on date/time pickers and calendar integrations, see [DateTime Selection Components](#6.4).

Sources: [src/components/base/DateTimeSelectionBase.ts]()

---

## Specialized Input Components

Specialized inputs handle domain-specific data entry, most notably monetary amounts and numerical values. This includes `AmountInput` on desktop and `NumberPadSheet` on mobile, both featuring formula evaluators, currency formatting, and rapid keypad interactions.

For details on expression evaluation, number padding, and specialized input behaviors, see [Specialized Input Components](#6.5).

Sources: [src/components/mobile/PinCodeInputSheet.vue:1-27](), [src/components/mobile/PasswordInputSheet.vue:1-36]()

---

