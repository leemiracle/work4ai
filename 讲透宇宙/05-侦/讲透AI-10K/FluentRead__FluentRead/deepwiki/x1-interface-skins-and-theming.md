<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · extra page Interface Skins and Theming · fetched 2026-11-19 -->

# Interface Skins and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/index.md](docs/config/index.md)
- [entrypoints/options/index.html](entrypoints/options/index.html)
- [entrypoints/options/main.ts](entrypoints/options/main.ts)
- [entrypoints/popup/main.ts](entrypoints/popup/main.ts)
- [src/app/popup/PopupApp.vue](src/app/popup/PopupApp.vue)
- [src/app/popup/popup.css](src/app/popup/popup.css)
- [src/core/config/interfaceAppearance.ts](src/core/config/interfaceAppearance.ts)
- [src/features/settings/ui/InterfaceSettings.vue](src/features/settings/ui/InterfaceSettings.vue)
- [src/features/settings/ui/components/InterfaceSkinPreview.vue](src/features/settings/ui/components/InterfaceSkinPreview.vue)
- [src/features/settings/ui/components/PopupLayoutPreview.vue](src/features/settings/ui/components/PopupLayoutPreview.vue)
- [src/ui/styles/interface-skins.css](src/ui/styles/interface-skins.css)
- [src/ui/styles/interface-skins/cheese.css](src/ui/styles/interface-skins/cheese.css)
- [src/ui/styles/interface-skins/compact.css](src/ui/styles/interface-skins/compact.css)
- [src/ui/styles/interface-skins/matcha.css](src/ui/styles/interface-skins/matcha.css)
- [src/ui/styles/interface-skins/midnight.css](src/ui/styles/interface-skins/midnight.css)
- [src/ui/styles/interface-skins/minimal.css](src/ui/styles/interface-skins/minimal.css)
- [src/ui/styles/interface-skins/ocean.css](src/ui/styles/interface-skins/ocean.css)
- [src/ui/styles/interface-skins/palette.css](src/ui/styles/interface-skins/palette.css)
- [src/ui/styles/interface-skins/paper.css](src/ui/styles/interface-skins/paper.css)
- [styles/theme.css](styles/theme.css)
- [tests/interfaceAppearance.test.ts](tests/interfaceAppearance.test.ts)

</details>



This page details FluentRead's interface skin and theming system, covering the configuration registries in `src/core/config/interfaceAppearance.ts](), the CSS modules that define each skin (`src/ui/styles/interface-skins.css](), `src/ui/styles/interface-skins/minimal.css](), `src/ui/styles/interface-skins/compact.css]()), the `InterfaceSkinPreview` and `InterfaceBackdrop` Vue components used for visual previews, and the global CSS tokens in `styles/theme.css`() that support dark mode. The system allows users to customize the appearance of the extension's popup and options pages.

---

## 1. Interface Skin Configuration & Registries

The core of the interface skin system is defined in `src/core/config/interfaceAppearance.ts](). This file acts as a single source of truth for pluggable skins, popup module layouts, and column visibility configurations. It maintains registries for interface skin groups, individual skin options, and their associated metadata.

### Skin Groups and Options

Interface skins are categorized into two main groups: `'utility'` and `'palette'` [src/core/config/interfaceAppearance.ts:8-19]().

- **Utility Skins**: Focus on efficiency and readability, offering familiar, minimal, compact, and high-contrast options.
- **Palette Skins**: Emphasize aesthetic styles with colors, backgrounds, and small patterns (e.g., cheese, ocean, matcha, sakura, midnight, paper, aurora, arcade, sunset).

The `interfaceSkinOptions` array [src/core/config/interfaceAppearance.ts:21-175]() defines each available skin with properties such as:
- `value`: A unique identifier for the skin (e.g., `'default'`, `'minimal'`, `'ocean'`) [src/core/config/interfaceAppearance.ts:23, 34, 78]().
- `motif`: A string indicating a background motif, often matching the `value` for palette skins or `'none'` for utility skins [src/core/config/interfaceAppearance.ts:24, 35, 79]().
- `label` and `description`: User-facing text for the skin [src/core/config/interfaceAppearance.ts:25-26, 36-37]().
- `group`: The category the skin belongs to (`'utility'` or `'palette'`) [src/core/config/interfaceAppearance.ts:27, 38]().
- `kind`: General classification (`'default'`, `'minimal'`, `'compact'`, `'contrast'`, `'palette'`) [src/core/config/interfaceAppearance.ts:28, 39]().
- `popupHeight`: Always `'content'`, indicating the popup height adapts to its content dynamically [src/core/config/interfaceAppearance.ts:29, 40]().
- `popupWidth`: The default width for the popup when this skin is active (e.g., `360` for `'default'`, `350` for `'minimal'`, `340` for `'compact'`) [src/core/config/interfaceAppearance.ts:30, 41, 52]().
- `preview`: An object containing color values (`canvas`, `surface`, `accent`, `ink`) used for rendering a miniature preview of the skin [src/core/config/interfaceAppearance.ts:31, 42]().

The `interfaceSkinByValue` Map provides quick lookup for skin options by their `value` [src/core/config/interfaceAppearance.ts:182-184]().

### Normalization Functions

Several functions are provided to normalize and manage skin-related configurations:
- `normalizeInterfaceSkin(skin: string | null | undefined)`: Ensures that the selected skin is a registered one, defaulting to `'default'` if an unknown or invalid skin is provided.
- `interfaceSkinUsesContentHeight(skin: InterfaceSkin)`: Returns `true` for all registered skins, indicating that the popup height is content-driven.
- `interfaceSkinPopupWidth(skin: InterfaceSkin)`: Returns the `popupWidth` for a given skin, defaulting to `360` if the skin is not found.

These normalization functions are tested in `tests/interfaceAppearance.test.ts`() to ensure correct behavior and fallback mechanisms [tests/interfaceAppearance.test.ts:167-183]().

#### Interface Skin Configuration Flow

```mermaid
graph TD
    "A[User selects skin in Options]" --> "B{Config.interfaceSkin}"
    "B -- Stored value" --> "C[src/core/config/interfaceAppearance.ts::interfaceSkinOptions]"
    "C -- Lookup skin metadata" --> "D[getInterfaceSkinOption]"
    "D -- Apply to UI" --> "E[Popup/Options Root Element]"
    "E -- data-interface-skin attribute" --> "F[src/ui/styles/interface-skins.css]"
    "F -- Imports specific skin CSS" --> "G[src/ui/styles/interface-skins/minimal.css]"
    "G -- Applies styles based on attribute" --> "E"
    "B -- Normalization" --> "H[normalizeInterfaceSkin]"
    "H -- Ensures valid skin" --> "B"
```
Sources:
- `src/core/config/interfaceAppearance.ts`
- `tests/interfaceAppearance.test.ts`
- `src/ui/styles/interface-skins.css`

---

## 2. Interface Skin CSS Modules

The visual implementation of interface skins is handled through dedicated CSS modules located in `src/ui/styles/interface-skins/`().

### Central Assembly

`src/ui/styles/interface-skins.css`() acts as the central assembly point, importing all individual skin CSS files [src/ui/styles/interface-skins.css:8-21](). This file also includes global rules that apply to all skins, such as ensuring popup height adapts to content and handling multi-language text wrapping [src/ui/styles/interface-skins.css:23-51]().

### Individual Skin Modules

Each skin has its own CSS file, targeting the root attribute `[data-interface-skin="..."]`:
- `src/ui/styles/interface-skins/minimal.css`(): Defines styles for the `'minimal'` skin, focusing on whitespace, light gray controls, and rounded corners without heavy box shadows [src/ui/styles/interface-skins/minimal.css:1-38]().
- `src/ui/styles/interface-skins/compact.css`(): Implements the `'compact'` style by reducing spacing, padding, and control heights for high-frequency operations [src/ui/styles/interface-skins/compact.css:1-120]().
- `src/app/popup/popup.css`(): Defines the base layout structure, default color system, and responsiveness rules for the popup shell [src/app/popup/popup.css:1-50]().

Sources:
- `src/ui/styles/interface-skins.css`
- `src/ui/styles/interface-skins/minimal.css`
- `src/ui/styles/interface-skins/compact.css`
- `src/app/popup/popup.css`

---

## 3. Visual Preview Subsystem

To allow users to preview skins before applying them, FluentRead uses specialized Vue components located across `src/features/settings/ui/components/` and `src/ui/components/`.

### InterfaceSkinPreview and InterfaceBackdrop

- **`InterfaceSkinPreview.vue`**: Renders a miniature, non-interactive example of the currently selected interface skin in the settings center [src/features/settings/ui/InterfaceSettings.vue:18-23](). It dynamically sets CSS variables (`--skin-preview-canvas`, `--skin-preview-surface`, `--skin-preview-accent`, `--skin-preview-ink`) based on the `preview` property of the selected `InterfaceSkinOption` [src/features/settings/ui/InterfaceSettings.vue:49-57]().
- **`InterfaceBackdrop.vue`**: Used within `InterfaceSkinPreview` and `PopupApp.vue` to render background motifs for palette skins [src/app/popup/PopupApp.vue:23](), [src/features/settings/ui/InterfaceSettings.vue:59](). It accepts a `motif` prop corresponding to the skin's motif attribute.
- **`PopupLayoutPreview.vue`**: In the layout workbench, this component renders a scaled interactive preview of the popup module order and quick feature cards, updating dynamically when items are reordered or toggled [src/features/settings/ui/components/PopupLayoutPreview.vue:8-124]().

#### Preview Subsystem Data Flow

```mermaid
graph TD
    "A[InterfaceSettings.vue]" --> "B[InterfaceSkinPreview.vue]"
    "B -- props: skin" --> "C[InterfaceBackdrop.vue]"
    "C -- renders motif background" --> "D[Preview Canvas DOM]"
    "A[InterfaceSettings.vue]" --> "E[PopupLayoutPreview.vue]"
    "E -- props: moduleOrder/quickFeatureOrder" --> "F[PopupLayoutPreviewItem.vue]"
```
Sources:
- `src/features/settings/ui/InterfaceSettings.vue`
- `src/features/settings/ui/components/PopupLayoutPreview.vue`
- `src/ui/components/InterfaceBackdrop.vue`

---

## 4. Global Theming, Tokens, and Dark Mode

FluentRead supports light and dark modes through CSS custom properties defined in `styles/theme.css`().

### CSS Tokens

`styles/theme.css`() defines a set of root variables (`--fr-bg-color`, `--fr-text-color`, `--fr-border-color`, `--fr-hover-color`) governing the global canvas and component base states [styles/theme.css:2-14](). 

The `:root.dark` selector overrides these variables for dark mode, mapping them to dark background layers and lighter text colors while instructing the browser via `color-scheme: dark` [styles/theme.css:23-39]().

### Element Plus and Custom Component Adaptation

Third-party UI components (such as Element Plus dropdowns, inputs, and dialogs) are styled via explicit selectors in `styles/theme.css`() to ensure they respect the active theme and dark mode states without flash-of-unstyled-content (FOUC) [styles/theme.css:41-149](). Smooth transitions are applied to `background-color`, `color`, and `border-color` properties across all elements [styles/theme.css:151-153]().

Sources:
- `styles/theme.css`

---

