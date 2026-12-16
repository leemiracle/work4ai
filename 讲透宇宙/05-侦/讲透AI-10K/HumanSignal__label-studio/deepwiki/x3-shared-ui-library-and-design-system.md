<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · extra page Shared UI Library and Design System · fetched 2026-11-19 -->

# Shared UI Library and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/libs/core/src/lib/utils/dom.test.ts](web/libs/core/src/lib/utils/dom.test.ts)
- [web/libs/core/src/lib/utils/dom.ts](web/libs/core/src/lib/utils/dom.ts)
- [web/libs/datamanager/src/components/Common/ColumnPicker.jsx](web/libs/datamanager/src/components/Common/ColumnPicker.jsx)
- [web/libs/datamanager/src/components/Common/FieldsButton.jsx](web/libs/datamanager/src/components/Common/FieldsButton.jsx)
- [web/libs/datamanager/src/components/Common/FieldsButton.test.jsx](web/libs/datamanager/src/components/Common/FieldsButton.test.jsx)
- [web/libs/datamanager/src/components/DataManager/Toolbar/LabelButton.jsx](web/libs/datamanager/src/components/DataManager/Toolbar/LabelButton.jsx)
- [web/libs/datamanager/src/components/DataManager/Toolbar/ResetColumnsButton.jsx](web/libs/datamanager/src/components/DataManager/Toolbar/ResetColumnsButton.jsx)
- [web/libs/datamanager/src/components/DataManager/Toolbar/ResetColumnsButton.test.jsx](web/libs/datamanager/src/components/DataManager/Toolbar/ResetColumnsButton.test.jsx)
- [web/libs/datamanager/src/components/DataManager/Toolbar/instruments.jsx](web/libs/datamanager/src/components/DataManager/Toolbar/instruments.jsx)
- [web/libs/datamanager/src/components/Filters/FilterDropdown.jsx](web/libs/datamanager/src/components/Filters/FilterDropdown.jsx)
- [web/libs/datamanager/src/components/Filters/FilterLine/FilterLine.test.tsx](web/libs/datamanager/src/components/Filters/FilterLine/FilterLine.test.tsx)
- [web/libs/datamanager/src/stores/Tabs/project_column_defaults.js](web/libs/datamanager/src/stores/Tabs/project_column_defaults.js)
- [web/libs/datamanager/src/stores/Tabs/project_column_defaults.test.js](web/libs/datamanager/src/stores/Tabs/project_column_defaults.test.js)
- [web/libs/editor/src/utils/scissors.js](web/libs/editor/src/utils/scissors.js)
- [web/libs/editor/tests/integration/e2e/control_tags/choice.cy.ts](web/libs/editor/tests/integration/e2e/control_tags/choice.cy.ts)
- [web/libs/editor/tests/integration/e2e/sync/audio_paragraphs.cy.ts](web/libs/editor/tests/integration/e2e/sync/audio_paragraphs.cy.ts)
- [web/libs/frontend-test/src/helpers/LSF/Choices.ts](web/libs/frontend-test/src/helpers/LSF/Choices.ts)
- [web/libs/ui/__mocks__/icons.tsx](web/libs/ui/__mocks__/icons.tsx)
- [web/libs/ui/src/assets/icons/cloud-custom.svg](web/libs/ui/src/assets/icons/cloud-custom.svg)
- [web/libs/ui/src/assets/icons/globe.svg](web/libs/ui/src/assets/icons/globe.svg)
- [web/libs/ui/src/assets/icons/index.ts](web/libs/ui/src/assets/icons/index.ts)
- [web/libs/ui/src/assets/icons/monitors.svg](web/libs/ui/src/assets/icons/monitors.svg)
- [web/libs/ui/src/assets/icons/phone.svg](web/libs/ui/src/assets/icons/phone.svg)
- [web/libs/ui/src/assets/icons/pin.svg](web/libs/ui/src/assets/icons/pin.svg)
- [web/libs/ui/src/assets/icons/settings.svg](web/libs/ui/src/assets/icons/settings.svg)
- [web/libs/ui/src/assets/icons/smartphone.svg](web/libs/ui/src/assets/icons/smartphone.svg)
- [web/libs/ui/src/assets/icons/spark.svg](web/libs/ui/src/assets/icons/spark.svg)
- [web/libs/ui/src/assets/icons/upright-pin.svg](web/libs/ui/src/assets/icons/upright-pin.svg)
- [web/libs/ui/src/index.ts](web/libs/ui/src/index.ts)
- [web/libs/ui/src/lib/MultiStateToggle/MultiStateToggle.module.css](web/libs/ui/src/lib/MultiStateToggle/MultiStateToggle.module.css)
- [web/libs/ui/src/lib/MultiStateToggle/MultiStateToggle.tsx](web/libs/ui/src/lib/MultiStateToggle/MultiStateToggle.tsx)
- [web/libs/ui/src/lib/Tooltip/Tooltip.module.css](web/libs/ui/src/lib/Tooltip/Tooltip.module.css)
- [web/libs/ui/src/lib/Tooltip/Tooltip.tsx](web/libs/ui/src/lib/Tooltip/Tooltip.tsx)
- [web/libs/ui/src/lib/Tooltip/tooltip.stories.tsx](web/libs/ui/src/lib/Tooltip/tooltip.stories.tsx)
- [web/libs/ui/src/lib/badge-group/badge-group.stories.tsx](web/libs/ui/src/lib/badge-group/badge-group.stories.tsx)
- [web/libs/ui/src/lib/badge-group/badge-group.tsx](web/libs/ui/src/lib/badge-group/badge-group.tsx)
- [web/libs/ui/src/lib/badge-group/index.ts](web/libs/ui/src/lib/badge-group/index.ts)
- [web/libs/ui/src/lib/badge-group/useBadgeOverflow.ts](web/libs/ui/src/lib/badge-group/useBadgeOverflow.ts)
- [web/libs/ui/src/lib/badge/badge.module.css](web/libs/ui/src/lib/badge/badge.module.css)
- [web/libs/ui/src/lib/badge/badge.spec.tsx](web/libs/ui/src/lib/badge/badge.spec.tsx)
- [web/libs/ui/src/lib/badge/badge.stories.tsx](web/libs/ui/src/lib/badge/badge.stories.tsx)
- [web/libs/ui/src/lib/badge/badge.tsx](web/libs/ui/src/lib/badge/badge.tsx)
- [web/libs/ui/src/lib/button/button.module.css](web/libs/ui/src/lib/button/button.module.css)
- [web/libs/ui/src/lib/button/button.stories.tsx](web/libs/ui/src/lib/button/button.stories.tsx)
- [web/libs/ui/src/lib/button/button.tsx](web/libs/ui/src/lib/button/button.tsx)
- [web/libs/ui/src/lib/checkbox/checkbox.module.css](web/libs/ui/src/lib/checkbox/checkbox.module.css)
- [web/libs/ui/src/lib/collapsible-panel/collapsible-panel.tsx](web/libs/ui/src/lib/collapsible-panel/collapsible-panel.tsx)
- [web/libs/ui/src/lib/collection-uploader/collection-header.stories.tsx](web/libs/ui/src/lib/collection-uploader/collection-header.stories.tsx)
- [web/libs/ui/src/lib/collection-uploader/collection-header.tsx](web/libs/ui/src/lib/collection-uploader/collection-header.tsx)
- [web/libs/ui/src/lib/collection-uploader/collection-uploader.stories.tsx](web/libs/ui/src/lib/collection-uploader/collection-uploader.stories.tsx)
- [web/libs/ui/src/lib/collection-uploader/collection-uploader.test.tsx](web/libs/ui/src/lib/collection-uploader/collection-uploader.test.tsx)
- [web/libs/ui/src/lib/collection-uploader/collection-uploader.tsx](web/libs/ui/src/lib/collection-uploader/collection-uploader.tsx)
- [web/libs/ui/src/lib/collection-uploader/media-card.stories.tsx](web/libs/ui/src/lib/collection-uploader/media-card.stories.tsx)
- [web/libs/ui/src/lib/collection-uploader/media-card.test.tsx](web/libs/ui/src/lib/collection-uploader/media-card.test.tsx)
- [web/libs/ui/src/lib/collection-uploader/media-card.tsx](web/libs/ui/src/lib/collection-uploader/media-card.tsx)
- [web/libs/ui/src/lib/collection-uploader/submission-rules.test.tsx](web/libs/ui/src/lib/collection-uploader/submission-rules.test.tsx)
- [web/libs/ui/src/lib/collection-uploader/submission-rules.tsx](web/libs/ui/src/lib/collection-uploader/submission-rules.tsx)
- [web/libs/ui/src/lib/collection-uploader/use-collection-submission.test.tsx](web/libs/ui/src/lib/collection-uploader/use-collection-submission.test.tsx)
- [web/libs/ui/src/lib/collection-uploader/use-collection-submission.ts](web/libs/ui/src/lib/collection-uploader/use-collection-submission.ts)
- [web/libs/ui/src/lib/data-table/data-table.module.css](web/libs/ui/src/lib/data-table/data-table.module.css)
- [web/libs/ui/src/lib/data-table/data-table.stories.tsx](web/libs/ui/src/lib/data-table/data-table.stories.tsx)
- [web/libs/ui/src/lib/data-table/data-table.test.tsx](web/libs/ui/src/lib/data-table/data-table.test.tsx)
- [web/libs/ui/src/lib/data-table/data-table.tsx](web/libs/ui/src/lib/data-table/data-table.tsx)
- [web/libs/ui/src/lib/data-table/index.ts](web/libs/ui/src/lib/data-table/index.ts)
- [web/libs/ui/src/lib/date-range-picker/calendar-picker.tsx](web/libs/ui/src/lib/date-range-picker/calendar-picker.tsx)
- [web/libs/ui/src/lib/drawer/drawer.tsx](web/libs/ui/src/lib/drawer/drawer.tsx)
- [web/libs/ui/src/lib/enterprise-badge/enterprise-badge.stories.tsx](web/libs/ui/src/lib/enterprise-badge/enterprise-badge.stories.tsx)
- [web/libs/ui/src/lib/enterprise-badge/enterprise-badge.tsx](web/libs/ui/src/lib/enterprise-badge/enterprise-badge.tsx)
- [web/libs/ui/src/lib/multi-tree-select/multi-tree-select-dropdown.test.tsx](web/libs/ui/src/lib/multi-tree-select/multi-tree-select-dropdown.test.tsx)
- [web/libs/ui/src/lib/multi-tree-select/multi-tree-select-dropdown.tsx](web/libs/ui/src/lib/multi-tree-select/multi-tree-select-dropdown.tsx)
- [web/libs/ui/src/lib/multi-tree-select/multi-tree-select.prefix.css](web/libs/ui/src/lib/multi-tree-select/multi-tree-select.prefix.css)
- [web/libs/ui/src/lib/multi-tree-select/multi-tree-select.tsx](web/libs/ui/src/lib/multi-tree-select/multi-tree-select.tsx)
- [web/libs/ui/src/lib/multi-tree-select/tree-context.tsx](web/libs/ui/src/lib/multi-tree-select/tree-context.tsx)
- [web/libs/ui/src/lib/multi-tree-select/tree-node.tsx](web/libs/ui/src/lib/multi-tree-select/tree-node.tsx)
- [web/libs/ui/src/lib/multi-tree-select/tree-search.tsx](web/libs/ui/src/lib/multi-tree-select/tree-search.tsx)
- [web/libs/ui/src/lib/select/select.module.css](web/libs/ui/src/lib/select/select.module.css)
- [web/libs/ui/src/lib/select/select.spec.tsx](web/libs/ui/src/lib/select/select.spec.tsx)
- [web/libs/ui/src/lib/select/select.stories.tsx](web/libs/ui/src/lib/select/select.stories.tsx)
- [web/libs/ui/src/lib/select/select.tsx](web/libs/ui/src/lib/select/select.tsx)
- [web/libs/ui/src/lib/select/types.ts](web/libs/ui/src/lib/select/types.ts)
- [web/libs/ui/src/lib/tag-autocomplete/index.ts](web/libs/ui/src/lib/tag-autocomplete/index.ts)
- [web/libs/ui/src/lib/tag-autocomplete/tag-autocomplete.stories.tsx](web/libs/ui/src/lib/tag-autocomplete/tag-autocomplete.stories.tsx)
- [web/libs/ui/src/lib/tag-autocomplete/tag-autocomplete.tsx](web/libs/ui/src/lib/tag-autocomplete/tag-autocomplete.tsx)
- [web/libs/ui/src/lib/tag-autocomplete/use-tag-autocomplete.ts](web/libs/ui/src/lib/tag-autocomplete/use-tag-autocomplete.ts)
- [web/libs/ui/src/lib/taxonomy-multi-tree-select/taxonomy-multi-tree-select.module.css](web/libs/ui/src/lib/taxonomy-multi-tree-select/taxonomy-multi-tree-select.module.css)
- [web/libs/ui/src/lib/taxonomy-multi-tree-select/taxonomy-multi-tree-select.test.tsx](web/libs/ui/src/lib/taxonomy-multi-tree-select/taxonomy-multi-tree-select.test.tsx)
- [web/libs/ui/src/lib/taxonomy-multi-tree-select/taxonomy-selection-chip.test.tsx](web/libs/ui/src/lib/taxonomy-multi-tree-select/taxonomy-selection-chip.test.tsx)
- [web/libs/ui/src/lib/taxonomy-multi-tree-select/taxonomy-selection-chip.tsx](web/libs/ui/src/lib/taxonomy-multi-tree-select/taxonomy-selection-chip.tsx)
- [web/libs/ui/src/lib/toast/toast.tsx](web/libs/ui/src/lib/toast/toast.tsx)
- [web/libs/ui/src/shad/components/ui/sheet.tsx](web/libs/ui/src/shad/components/ui/sheet.tsx)

</details>



## Purpose and Scope

This section documents the shared UI library and design system implemented in the Label Studio frontend monorepo, specifically within `web/libs/ui`. This library provides a collection of reusable React components used throughout Label Studio's user interfaces, ensuring consistent visual language, interactivity, and accessibility.

The library includes basic UI controls like buttons, badges, and selects, as well as more advanced components such as data tables, hierarchical multi-tree selects, and collection uploader for media management. It also contains design tokens, a comprehensive icon set, Tailwind CSS integration, and Storybook for component development, documentation, and visual testing.

---

## UI Components Overview

The shared UI library exports its components through `web/libs/ui/src/index.ts`, aggregating and exposing them for usage in Label Studio's frontend apps.

### Key Components

- **Select**: A highly customizable dropdown select component supporting:
  - Single and multi-selection.
  - Searchable options with grouping by arbitrary fields.
  - Virtualized rendering for long lists using `react-window`.
  - Creatable options for dynamic entries.
  - Accessible interaction via command menu and popover components.
  - Bulk select/deselect and persistent selected items groups.

- **Button**: Styled buttons with multiple size/appearance variants supporting icons and disabled/read-only states.

- **Badge**: Inline badge components for counts or status indicators, composable with other text or UI elements.

- **Data Table**: A powerful, flexible data table built on TanStack `react-table` supporting:
  - Column sorting, visibility toggling, and pinning.
  - Selection and multiselect with callbacks.
  - Custom cell rendering and tooltip help.
  - Empty and loading states with skeleton placeholders.
  - Server-side or client-side sorting.

- **MultiTreeSelect**: Hierarchical tree selection supporting:
  - Multi-select with nested structure.
  - Search and keyboard navigation.
  - Efficient rendering and internal state management via context.

- **CollectionUploader**: A complex component managing collection-level media uploads including drag-and-drop, file selection, upload status rendering, submission validation, and media cards display.

- **MediaCard**: Showcases a single media item with:
  - States such as uploading, failed, submitted.
  - Media preview (image, video, audio, PDF).
  - Action buttons for retry, replace, remove.
  - Metadata and validation badges.

### Select Component Example:  
Implemented in `web/libs/ui/src/lib/select/select.tsx` (lines 1-209), it offers grouping of flat option arrays by any field via `groupOptionsByField()` function, multi-selection mode with collapsible selected item groups, and performant virtualization with `react-window` integration.

```mermaid
graph TD
  Options["Options (flat array)"]
  groupByField["string: groupBy field name"]
  groupOptionsByFieldFunc["groupOptionsByField(options, groupBy)"]
  GroupedOptions["[{ groupKey, items[] }]"]
  Options --> groupOptionsByFieldFunc
  groupByField --> groupOptionsByFieldFunc
  groupOptionsByFieldFunc --> GroupedOptions
```

---

## Design Tokens

Design tokens provide centralized definitions for colors, spacing, fonts, and other UI constants facilitating consistent design.

- Tokens are stored in JSON format in `web/design-tokens.json`.
- Conversion tooling (`web/tools/design-tokens-converter/design-tokens-converter.mjs`) processes these tokens for integration into Tailwind CSS and component styles.

---

## Icons

The shared UI library includes a comprehensive scalable SVG icon set:

- Icon components are React components exported from `web/libs/ui/src/assets/icons/index.ts`.
- Icons cover generic UI needs (arrows, checks, bells) as well as domain-specific visuals for annotation, ML hints, and state indicators.

---

## Tailwind CSS Setup

Tailwind CSS is the primary styling framework for UI components, set up as follows:

- Configuration is at `web/libs/ui/src/tailwind.config.js`.
- Custom themes and tokens from design tokens are embedded in the Tailwind config for consistent styling.
- Components use Tailwind utilities extensively, often combined with CSS Modules (e.g., for the Select component’s `select.module.css`).
- Integration with internal `@humansignal/shad` UI primitives ensures accessible and consistent behaviors.

---

## Storybook Integration

Storybook is adopted for rapid component development and visual testing:

- Hosted alongside component code, e.g., `select/select.stories.tsx`, `button/button.stories.tsx`, and `collection-uploader/media-card.stories.tsx`.
- Enables interactive exploration of component props and states.
- Supports mocking and testing scenarios for components.
  
---

## Component Details

### Select Component

- **File:** `web/libs/ui/src/lib/select/select.tsx`
- Supports grouping options by arbitrary fields (`groupBy`).
- Accommodates multi-selection with collapsible UI groups for selected items (`SelectedItemsGroup`).
- Uses virtualization (`VariableSizeList` from `react-window`) for performance with large lists.
- Built on accessible primitives (`Command` from `@humansignal/shad`).
- Searchable with creatable options.
- Supports controlled and uncontrolled modes.

---

### Data Table Component

- **File:** `web/libs/ui/src/lib/data-table/data-table.tsx`
- Uses TanStack `react-table` internally.
- Features include column visibility toggling, sorting, custom cell renderers, selectable rows, and empty/loading states.
- Supports manual (server-side) sorting for data consistency.

---

### CollectionUploader and MediaCard

- **Files:**  
  - `web/libs/ui/src/lib/collection-uploader/collection-uploader.tsx`  
  - `web/libs/ui/src/lib/collection-uploader/media-card.tsx`

**CollectionUploader** allows drag-and-drop and file picking, managing upload lifecycle and submission validations.

**MediaCard** displays single media files with comprehensive state handling (uploading, failed, submitted), supporting media previews (image, video, audio, PDF), showing progress, metadata, and enabling interaction for retry, replace, remove actions.

---

## Architecture Diagram (Natural Language to Code Entities)

```mermaid
graph LR
  subgraph NaturalLanguage["Natural Language Space (UI Concepts)"]
    Select["Select Dropdown"]
    Button["Button"]
    Badge["Badge"]
    DataTable["Tabular Data Table"]
    MultiTreeSelect["Hierarchical Multi-Tree Select"]
    CollectionUploader["Collection Uploader Surface"]
    Icons["Icon Set"]
    DesignTokens["Design Tokens"]
    TailwindSetup["Tailwind CSS Setup"]
    Storybook["Storybook UI Explorations"]
  end

  subgraph CodeSpace["Code Entity Space (Files / Modules)"]
    SelectTsx["web/libs/ui/src/lib/select/select.tsx"]
    SelectTypes["web/libs/ui/src/lib/select/types.ts"]
    ButtonTsx["web/libs/ui/src/lib/button/button.tsx"]
    BadgeTsx["web/libs/ui/src/lib/badge/badge.tsx"]
    DataTableTsx["web/libs/ui/src/lib/data-table/data-table.tsx"]
    MultiTreeSelectIndex["web/libs/ui/src/lib/multi-tree-select/index.ts"]
    CollectionUploaderTsx["web/libs/ui/src/lib/collection-uploader/collection-uploader.tsx"]
    MediaCardTsx["web/libs/ui/src/lib/collection-uploader/media-card.tsx"]
    IconsIndex["web/libs/ui/src/assets/icons/index.ts"]
    DesignTokensJson["web/design-tokens.json"]
    TailwindConfig["web/libs/ui/src/tailwind.config.js"]
    StorybookConfigs["web/libs/ui/.storybook/*"]
  end

  Select --> SelectTsx
  Select --> SelectTypes
  Button --> ButtonTsx
  Badge --> BadgeTsx
  DataTable --> DataTableTsx
  MultiTreeSelect --> MultiTreeSelectIndex
  CollectionUploader --> CollectionUploaderTsx
  CollectionUploader --> MediaCardTsx
  Icons --> IconsIndex
  DesignTokens --> DesignTokensJson
  TailwindSetup --> TailwindConfig
  Storybook --> StorybookConfigs
```

---

## Tailwind and Styles Integration

The integration flow ties design tokens through tooling to the Tailwind CSS configuration, which is then consumed by React UI components:

```mermaid
flowchart TD
  DesignTokensJSON[Design Tokens (web/design-tokens.json)]
  TokensConverter["Tokens Converter\n(web/tools/design-tokens-converter/design-tokens-converter.mjs)"]
  TailwindConfig["Tailwind Config\n(web/libs/ui/src/tailwind.config.js)"]
  TailwindCSS["Tailwind CSS"]
  UIComponents["React UI Components\n(web/libs/ui/src/lib/**/*.tsx)"]
  Storybook["Storybook\n(Component Development and Visual Testing)"]

  DesignTokensJSON --> TokensConverter
  TokensConverter --> TailwindConfig
  TailwindConfig --> TailwindCSS
  TailwindCSS --> UIComponents
  UIComponents --> Storybook
```

---

## Data Flow and Component Interaction Highlights

### CollectionUploader Interaction Flow

```mermaid
sequenceDiagram
  participant User as User (Browser)
  participant CollectionUploader as CollectionUploader UI Component
  participant MediaCard as MediaCard Component
  participant Parent as Controlling Component (upload engine)

  User->>CollectionUploader: Drag or pick files
  CollectionUploader->>Parent: onPick(files)
  Parent->>CollectionUploader: passes rows with upload status and progress
  CollectionUploader->>MediaCard: renders each media card with props (state, file, progress)
  User->>MediaCard: interacts (retry, cancel, remove)
  MediaCard->>Parent: triggers callbacks (onRetry, onCancel, onRemove)
  Parent->>CollectionUploader: updates props (uploading rows)
```

### Select Component Basic Flow

```mermaid
sequenceDiagram
  participant User as User (Browser)
  participant SelectComp as Select Component
  participant OptionList as Options Internal State

  User->>SelectComp: Click/dropdown open
  SelectComp->>OptionList: render options grouped by field
  User->>SelectComp: Search input/change
  SelectComp->>OptionList: filter options by query
  User->>SelectComp: Select or deselect option(s)
  SelectComp->>Parent: onChange with updated selection
  Parent->>SelectComp: value prop update (controlled mode)
```

---

## Summary

The **Shared UI Library and Design System** in Label Studio provides a robust, extensible set of React components designed for consistent look, feel, and behavior across the app ecosystem. It leverages:

- Modern React with hooks and TypeScript for strong typing.
- Accessibility-enhanced primitives from `@humansignal/shad`.
- Virtualization techniques for scalable lists (e.g., selects with many options).
- Centralized design tokens with tooling for consistent theming.
- Tailwind CSS for utility-driven styling.
- A diverse icon set tailored to the domain.
- Storybook-driven development and testability for UI components.

This infrastructure ensures maintainability, theming consistency, and performant, accessible UI interactions across Label Studio applications.

---

## References and Sources

- `web/libs/ui/src/lib/select/select.tsx`  
- `web/libs/ui/src/lib/select/types.ts`  
- `web/libs/ui/src/lib/data-table/data-table.tsx`  
- `web/libs/ui/src/lib/collection-uploader/collection-uploader.tsx`  
- `web/libs/ui/src/lib/collection-uploader/media-card.tsx`  
- `web/libs/ui/src/assets/icons/index.ts`  
- `web/libs/ui/src/index.ts`  
- `web/design-tokens.json`  
- `web/libs/ui/src/tailwind.config.js`  
- `web/libs/ui/src/lib/select/select.stories.tsx`  
- `web/libs/ui/src/lib/button/button.stories.tsx`  
- `web/libs/ui/src/lib/collection-uploader/media-card.stories.tsx`

---

