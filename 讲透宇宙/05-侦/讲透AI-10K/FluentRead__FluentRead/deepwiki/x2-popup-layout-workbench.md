<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · extra page Popup Layout Workbench · fetched 2026-11-19 -->

# Popup Layout Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/index.md](docs/config/index.md)
- [src/app/popup/PopupApp.vue](src/app/popup/PopupApp.vue)
- [src/app/popup/popup.css](src/app/popup/popup.css)
- [src/core/config/interfaceAppearance.ts](src/core/config/interfaceAppearance.ts)
- [src/features/settings/ui/InterfaceSettings.vue](src/features/settings/ui/InterfaceSettings.vue)
- [src/features/settings/ui/components/PopupLayoutPreview.vue](src/features/settings/ui/components/PopupLayoutPreview.vue)
- [src/ui/styles/interface-skins.css](src/ui/styles/interface-skins.css)
- [src/ui/styles/interface-skins/compact.css](src/ui/styles/interface-skins/compact.css)
- [src/ui/styles/interface-skins/minimal.css](src/ui/styles/interface-skins/minimal.css)
- [tests/interfaceAppearance.test.ts](tests/interfaceAppearance.test.ts)

</details>



This page details the implementation of the Popup Layout Workbench, a subsystem within FluentRead that allows users to customize the layout and visibility of modules and quick features in the extension's popup interface. It covers the core Vue components involved, the composable for drag-and-drop reordering, and the logic for normalizing and testing the order of these UI elements.

## Overview

The Popup Layout Workbench provides a visual editor for users to arrange the various sections (modules) and quick action buttons (quick features) that appear in the FluentRead browser extension popup. This includes drag-and-drop functionality, keyboard-based reordering, and toggling the visibility of individual items. The system is designed to be flexible, allowing for different interface skins and ensuring accessibility.

The primary components are:
*   `PopupLayoutEditor.vue`: The main editor interface where users manage the order and visibility of popup items.
*   `PopupLayoutPreview.vue`: A live preview of the popup layout, reflecting changes made in the editor [src/features/settings/ui/components/PopupLayoutPreview.vue:2-6]().
*   `PopupLayoutPreviewItem.vue`: A reusable component for individual draggable items within the preview.
*   `usePopupLayoutReorder.ts`: A Vue composable that encapsulates the drag-and-drop and keyboard reordering logic.

## Architecture and Data Flow

The Popup Layout Workbench is integrated into the `InterfaceSettings.vue` component, which is part of the broader settings center [src/features/settings/ui/InterfaceSettings.vue:77-80](). The `InterfaceSettings.vue` component orchestrates the `PopupLayoutEditor` and `PopupLayoutPreview` components, passing configuration data and handling updates to the popup layout order and visibility [src/features/settings/ui/InterfaceSettings.vue:117-148]().

The data flow for layout customization involves:
1.  **Configuration**: The current popup module and quick feature orders (`props.config.popupModuleOrder` and `props.config.popupQuickFeatureOrder`) are passed down from `InterfaceSettings.vue` to `PopupLayoutPreview.vue` and `PopupLayoutEditor.vue` [src/features/settings/ui/InterfaceSettings.vue:121-124]().
2.  **Editing**:
    *   In `PopupLayoutEditor.vue`, users can drag and drop items, use keyboard shortcuts, or click buttons to change the order or visibility of modules/features.
    *   These actions trigger `update:order` or `update:visibility` events.
3.  **Preview**: `PopupLayoutPreview.vue` receives the updated order and visibility data and renders a scaled, interactive representation of the popup [src/features/settings/ui/components/PopupLayoutPreview.vue:118-124](). It also uses the `usePopupLayoutReorder` composable to allow direct drag-and-drop reordering within the preview itself [src/features/settings/ui/components/PopupLayoutPreview.vue:132]().
4.  **Persistence**: The `InterfaceSettings.vue` component listens for these update events and applies the changes to the application's configuration, which is then persisted.

### Diagram: Popup Layout Workbench Component Interaction

```mermaid
graph TD
    A["InterfaceSettings.vue"] --> B["Popup Layout Workbench"]
    B --> C["PopupLayoutEditor.vue"]
    B --> D["PopupLayoutPreview.vue"]
    D --> E["PopupLayoutPreviewItem.vue"]
    C -- "update:order, update:visibility events" --> A
    D -- "update:moduleOrder, update:quickFeatureOrder, edit:scope events" --> A
    C -- "items, order, defaultOrder, scope, copyPrefix props" --> C
    D -- "skin, skinLabel, moduleItems, moduleOrder, quickFeatureItems, quickFeatureOrder, editScope props" --> D
    C -- "usePopupLayoutReorder" --> F["usePopupLayoutReorder.ts"]
    D -- "usePopupLayoutReorder" --> F
    E -- "controller prop" --> F
    A -- "config prop" --> C
    A -- "config prop" --> D
```
Sources:
*   [src/features/settings/ui/InterfaceSettings.vue:118-128]()
*   [src/features/settings/ui/components/PopupLayoutPreview.vue:143-157]()
*   [src/features/settings/ui/usePopupLayoutReorder.ts:18-148]()

## Key Components and Functions

### `PopupLayoutEditor.vue`

This component provides the primary interface for users to customize the popup layout. It displays two lists: "visible items" and "hidden items".

*   **Props**:
    *   `items`: An array of items, each representing a module or quick feature with `id`, `label`, `description`, `visible`, and `required` properties.
    *   `order`: The current ordered list of item IDs.
    *   `defaultOrder`: The default ordered list of item IDs.
    *   `scope`: Indicates whether the editor is managing `popupModule` or `quickFeature` items.
    *   `copyPrefix`: A string used for i18n keys.
*   **Events**:
    *   `update:order`: Emitted when the order of items changes.
    *   `update:visibility`: Emitted when an item's visibility changes.
*   **Functionality**:
    *   **Drag-and-Drop**: Items in the "visible items" list can be dragged and dropped to reorder them.
    *   **Keyboard Reordering**: Users can use arrow keys on the drag handle to move items up or down.
    *   **Visibility Toggle**: Buttons are provided to hide visible items or add hidden items back to the visible list.
    *   **Restore Default**: A button to reset the order to its default state.
    *   **Accessibility**: Uses `aria-live="polite"` for announcements and `aria-label` for interactive elements.

### `PopupLayoutPreview.vue`

This component renders a scaled, interactive preview of the popup based on the current layout configuration [src/features/settings/ui/components/PopupLayoutPreview.vue:2-6]().

*   **Props**:
    *   `skin`, `skinLabel`: Information about the selected interface skin for visual consistency [src/features/settings/ui/components/PopupLayoutPreview.vue:144-145]().
    *   `moduleItems`, `moduleOrder`: Data and order for popup modules [src/features/settings/ui/components/PopupLayoutPreview.vue:146-147]().
    *   `quickFeatureItems`, `quickFeatureOrder`: Data and order for quick features [src/features/settings/ui/components/PopupLayoutPreview.vue:148-149]().
    *   `editScope`: Indicates whether the user is currently editing `popupModule` or `quickFeature` [src/features/settings/ui/components/PopupLayoutPreview.vue:150]().
*   **Events**:
    *   `update:moduleOrder`, `update:quickFeatureOrder`: Emitted when the order changes within the preview [src/features/settings/ui/components/PopupLayoutPreview.vue:154-155]().
    *   `edit:scope`: Emitted to switch the active editing scope between modules and quick features [src/features/settings/ui/components/PopupLayoutPreview.vue:156]().
*   **Functionality**:
    *   **Live Rendering**: Displays a miniature version of the popup, showing how modules and quick features are arranged and which ones are visible [src/features/settings/ui/components/PopupLayoutPreview.vue:8-124]().
    *   **Interactive Drag-and-Drop**: Users can directly drag and drop items within the preview to reorder them, using `PopupLayoutPreviewItem.vue` and `usePopupLayoutReorder` [src/features/settings/ui/components/PopupLayoutPreview.vue:26-28](), [src/features/settings/ui/components/PopupLayoutPreview.vue:95-97]().
    *   **Scope Switching**: A button allows switching to edit quick features directly from the preview [src/features/settings/ui/components/PopupLayoutPreview.vue:87-91]().

### `PopupLayoutPreviewItem.vue`

A generic component used within `PopupLayoutPreview.vue` to make individual layout elements draggable and reorderable.

*   **Props**:
    *   `item`: The data for the item being rendered.
    *   `editable`: Boolean indicating if the item is currently editable (draggable).
    *   `controller`: An instance of the `usePopupLayoutReorder` composable to manage drag/drop events.
    *   `axis`: Specifies the drag axis (`x` or `y`).
*   **Functionality**:
    *   Wraps content to make it draggable.
    *   Provides a drag handle for accessibility and visual indication.
    *   Handles `dragstart`, `dragover`, `drop`, `dragend`, and keyboard events, delegating to the `controller`.

### `usePopupLayoutReorder.ts`

This composable provides the core logic for drag-and-drop and keyboard-based reordering of layout items. It is designed to be agnostic to the specific UI elements and focuses solely on managing the order of IDs.

*   **`PopupLayoutReorderOptions`**: An interface defining the required options for the composable:
    *   `order()`: A function that returns the current full order of all items (visible and hidden).
    *   `visibleIds()`: A function that returns the IDs of currently visible items.
    *   `onUpdate(order: string[], movedId: string)`: A callback function invoked when the order changes.
*   **State**:
    *   `draggedItem`: The ID of the item currently being dragged.
    *   `dropTarget`: The ID of the item over which the dragged item is hovering.
    *   `dropPosition`: Indicates whether the dragged item should be placed `before` or `after` the `dropTarget`.
*   **Key Functions**:
    *   `start(event: DragEvent, id: string)`: Initiates a drag operation, setting `draggedItem` and `dataTransfer` properties.
    *   `over(event: DragEvent, id: string, axis: PopupLayoutDropAxis)`: Handles `dragover` events, determining the `dropTarget` and `dropPosition` based on the event coordinates and axis.
    *   `drop(event: DragEvent, id: string, axis: PopupLayoutDropAxis)`: Finalizes a drag-and-drop operation, reordering the visible items and calling `onUpdate`.
    *   `finish()`: Resets the drag state.
    *   `move(id: string, offset: -1 | 1)`: Reorders an item using keyboard input, moving it up or down within the visible items list.
    *   `reorderVisibleSlots(...)`: A crucial helper that reorders only the *visible* items while preserving the relative positions of *hidden* items within the overall order. This ensures that hidden items maintain their "slot" in the full order, so they reappear in a predictable place if made visible again.
    *   `visibleOrder(order: readonly string[])`: Filters the full order to return only the IDs of currently visible items, handling duplicates and unregistered IDs.

### Diagram: `usePopupLayoutReorder` Logic

```mermaid
graph TD
    A["User Action: Drag Start / Key Press"] --> B["usePopupLayoutReorder"]
    B -- "start(event, id)" --> C["Set draggedItem"]
    B -- "move(id, offset)" --> D["Calculate new visible index"]

    C --> E["Drag Over Event"]
    E -- "over(event, id, axis)" --> F["Determine dropTarget and dropPosition"]
    F -- "getDropPosition(event, axis)" --> G["Calculate midpoint of target element"]

    F --> H["Drop Event"]
    H -- "drop(event, id, axis)" --> I["Call reorderVisibleSlots"]
    D --> I

    I -- "reorderVisibleSlots(fullOrder, sourceId, targetId, position)" --> J["Filter fullOrder to get visible items"]
    J --> K["Reorder visible items array"]
    K --> L["Map reordered visible items back to fullOrder, preserving hidden items' positions"]
    L --> M["options.onUpdate(newFullOrder, movedId)"]
    M --> N["Update Configuration"]

    H --> O["finish()"]
    O --> P["Reset draggedItem, dropTarget, dropPosition"]
```
Sources:
*   [src/features/settings/ui/usePopupLayoutReorder.ts:1-148]()

## Module/Quick-Feature Order Normalization

Order normalization is handled by functions such as `normalizePopupModuleOrder` and `normalizePopupQuickFeatureOrder` defined in `src/core/config/interfaceAppearance.ts` [src/core/config/interfaceAppearance.ts:186-215]() and tested extensively in `tests/interfaceAppearance.test.ts` [tests/interfaceAppearance.test.ts:100-157](). This is crucial for robustness, ensuring that:
1.  Only registered items are included in the order [tests/interfaceAppearance.test.ts:100-115]().
2.  Duplicate entries are removed [tests/interfaceAppearance.test.ts:100-115]().
3.  Any new items not yet present in the saved `order` are appended to the end [tests/interfaceAppearance.test.ts:100-115]().

This normalization guarantees that the UI always displays a consistent and valid set of items, even if the underlying configuration has become stale or contains invalid entries.

Sources:
*   [src/core/config/interfaceAppearance.ts:186-215]()
*   [tests/interfaceAppearance.test.ts:100-157]()

## Drag-and-Drop Tests

Reordering behavior is verified via unit tests (e.g., in `tests/interfaceAppearance.test.ts` and related workbench tests) which cover various scenarios:

*   **Reordering visible slots while preserving hidden entries**: Verifies that hidden items maintain their relative positions when visible items are reordered [tests/interfaceAppearance.test.ts:100-157]().
*   **Handling invalid input**: Tests that unknown IDs, duplicate registrations, and malformed arrays are handled gracefully without causing errors or incorrect updates.
*   **Normalization consistency**: Confirms that default lists align with expected registry schemas.

These tests are critical for ensuring the reliability and predictability of the drag-and-drop functionality, which is a central part of the Popup Layout Workbench's user experience.

Sources:
*   [tests/interfaceAppearance.test.ts:1-183]()

---

