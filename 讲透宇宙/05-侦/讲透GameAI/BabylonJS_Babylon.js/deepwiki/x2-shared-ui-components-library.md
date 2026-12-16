<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · extra page Shared UI Components Library · fetched 2026-11-12 -->

# Shared UI Components Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/buildTools/package.json
- packages/dev/inspector/package.json
- packages/dev/inspector/src/components/actionTabs/actionTabs.scss
- packages/dev/inspector/src/components/actionTabs/lines/quaternionLineComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/particleSystems/attractorGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/particleSystems/attractorsGridComponent.tsx
- packages/dev/inspector/src/components/sceneExplorer/entities/sceneTreeItemComponent.tsx
- packages/dev/inspector/src/components/sceneExplorer/treeItemSelectableComponent.tsx
- packages/dev/inspector/src/components/sceneExplorer/treeNodeDebugger.ts
- packages/dev/sharedUiComponents/package.json
- packages/dev/sharedUiComponents/src/copyCommandToClipboard.ts
- packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/colorPropertyLine.tsx
- packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/hexPropertyLine.tsx
- packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/inputPropertyLine.tsx
- packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx
- packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/spinButtonPropertyLine.tsx
- packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/syncedSliderPropertyLine.tsx
- packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/vectorPropertyLine.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/colorPicker.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/dropdown.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/gradient.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/infoLabel.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/link.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/spinButton.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/syncedSlider.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/textInput.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/toast.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/utils.ts
- packages/dev/sharedUiComponents/src/lines/checkBoxLineComponent.tsx
- packages/dev/sharedUiComponents/src/lines/colorLineComponent.tsx
- packages/dev/sharedUiComponents/src/lines/floatLineComponent.tsx
- packages/dev/sharedUiComponents/src/lines/numericInputComponent.tsx
- packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx
- packages/dev/sharedUiComponents/src/lines/sliderLineComponent.tsx
- packages/dev/sharedUiComponents/src/lines/targetsProxy.tsx
- packages/dev/sharedUiComponents/src/lines/textInputLineComponent.tsx
- packages/dev/sharedUiComponents/src/lines/vector3LineComponent.tsx
- packages/dev/sharedUiComponents/src/stringTools.ts
- packages/public/umd/babylonjs-testproject/src/index.ts
- packages/public/umd/babylonjs-testproject/tsconfig.json
- packages/tools/guiEditor/package.json
- packages/tools/nodeEditor/package.json
- packages/tools/nodeGeometryEditor/package.json
- packages/tools/nodeParticleEditor/package.json
- packages/tools/nodeRenderGraphEditor/package.json
- packages/tools/playground/package.json
- packages/tools/sandbox/package.json
- packages/tools/smartFiltersDebugger/package.json
- packages/tools/smartFiltersEditor/package.json
- packages/tools/testTools/package.json
- packages/tools/testsMemoryLeaks/package.json
- packages/tools/viewer-configurator/package.json
- packages/tools/vsm/package.json

</details>



## Purpose and Scope

The `sharedUiComponents` package in Babylon.js provides a centralized collection of reusable UI components, property editors, and layout utilities designed specifically for the Babylon.js editors and tooling environment. This library plays a critical role in supplying both legacy line-based UI components and the more modern implementations built on Fluent UI primitives, enabling a consistent, extensible, and maintainable editor user experience across various Babylon.js editors such as the Inspector, Node Editor, GUI Editor, and others.

This page details the architecture, major classes, components, and data flow within the `sharedUiComponents` package. It explains how legacy components coexist with and are progressively complemented or replaced by Fluent-based property lines and layout helpers. This document intends to serve developers contributing to Babylon.js editors, or those building new editor extensions who want to leverage this shared UI component library.

---

## 1. Package Overview and Structure

The package is located under `packages/dev/sharedUiComponents` [packages/dev/sharedUiComponents/package.json:2-3](). Its core entry points provide Fluent UI components and legacy line components for integration in editor panes.

- **Legacy Line Components:** Classic UI elements such as `OptionsLine`, `SliderLineComponent`, `Vector3LineComponent`, and `ColorLine`, which use raw React with traditional HTML elements for flexibility and straightforward integration with Babylon.js runtime objects.
- **Fluent UI Primitives and Property Lines:** Functional components built on top of Fluent UI React components, including property editors like `PropertyLine`, `SyncedSliderInput`, `SpinButton`, `Dropdown`, and vector/quaternion editors. These provide advanced features such as accessibility, theming, and consistent styling.
- **Utilities and Helpers:** Various icons, clipboard copying utilities, layout wrappers, and context providers (`ToolContext`) for sizing and theming.

The package uses React and Fluent UI React components as dependencies, with TypeScript source files enabling strict typing and extensibility.

Sources:  
`packages/dev/sharedUiComponents/package.json` [1-57]()

---

## 2. Legacy Line Components

Legacy line components are class-based React components primarily designed using traditional JSX markup combined with Babylon.js runtime integration. They serve as controllers over Babylon.js scene graph and inspector target properties and provide various input/editing controls.

### 2.1 `OptionsLine`

- Provides a dropdown selector for enumerated options [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:129-136]().
- Binds to a `target` object and a `propertyName` to read/write values [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:16-17]().
- Supports null values via special sentinel constants (`Null_Value`) [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:12]().
- Features clipboard copy of the applied change code snippet [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:113-124]().
- Renders both a Fluent-based and original classic UI dropdown on demand [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:126-164]().
- Notifies changes through an observable mechanism `onPropertyChangedObservable` [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:73-85]().

Key methods include state synchronization (`shouldComponentUpdate`), value remapping (for null support), and update triggers upon option selection.

```tsx
// Render Fluent dropdown wrapped in a PropertyLine container (label + copy function)
<PropertyLine label={this.props.label} onCopy={() => this.onCopyClickStr()}>
    <Dropdown options={this.props.options} onChange={...} value={this.state.value} />
</PropertyLine>
```

Sources:  
`packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx` [1-169]()

### 2.2 `SliderLineComponent`

- Represents a numeric slider input bound to a property [packages/dev/sharedUiComponents/src/lines/sliderLineComponent.tsx:12-31]().
- Supports min/max limits, step size, unit display, and event hooks (`onChange`, `onInput`) [packages/dev/sharedUiComponents/src/lines/sliderLineComponent.tsx:16-22]().
- Can render either legacy input slider or Fluent UI `SyncedSliderPropertyLine` which integrates a sync’ed slider and spin button [packages/dev/sharedUiComponents/src/lines/sliderLineComponent.tsx:145-184]().
- Includes clipboard copy functionality for applied property changes [packages/dev/sharedUiComponents/src/lines/sliderLineComponent.tsx:130-143]().
- Supports optional Euler angle conversion for rotation properties [packages/dev/sharedUiComponents/src/lines/sliderLineComponent.tsx:87-89]().

Sources:  
`packages/dev/sharedUiComponents/src/lines/sliderLineComponent.tsx` [1-210]()

### 2.3 `Vector3LineComponent`

- Extends legacy editing paradigms to vector3 types (x, y, z properties).
- Supports expansion to open detailed vector controls.
- Binds to Babylon.js `Vector3` objects and updates live.
- Provides copy-to-clipboard for inline Babylon.js code to recreate the vector.
- Can render Fluent UI alternative `Vector3PropertyLine` which is more declarative and uses value adapters.

Sources:  
`packages/dev/sharedUiComponents/src/lines/vector3LineComponent.tsx` [1-174]()

### 2.4 `ColorLine`

- Specialized editor for `Color3` and `Color4` property types.
- Handles conversion between string hex representations and Babylon.js color objects.
- Supports linear vs gamma color space conversion hints for accurate color display and editing.
- Offers color picker expansion and alpha channel disable option.
- Emits change notifications through observables.
- Clipboard copy yields property-setting code snippet in Babylon.js syntax.

Sources:  
`packages/dev/sharedUiComponents/src/lines/colorLineComponent.tsx` [1-182]()

---

## 3. Fluent-Based Primitives and Property Lines

Babylon.js editor UIs have been moving towards Fluent UI React primitives for property editing. These are typed, functional components designed for broad reusability and integrate rich UI behaviors such as layout, keyboard handling, accessibility, and dynamic theming.

### 3.1 Property Line Layout: `PropertyLine`

- Core container for labeled property editor lines [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx:158-164]().
- Supports tooltips, descriptions, clipboard copy, and optional expandable content sections [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx:100-111,136-146]().
- Uses Fluent UI styling (`makeStyles`) for consistent horizontal label and value alignment [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx:36-85]().
- Manages internal state for expansion and clipboard copy toast notifications [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx:170-180]().
- Supports nullable property state handling, toggles, and icon buttons within the line [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx:114-133]().

```tsx
<PropertyLine label="Position" onCopy={() => "globalThis.debugNode.position = new Vector3(1,2,3);"}>
    {/* Editable input or control goes here */}
</PropertyLine>
```

Sources:  
`packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx` [1-315]()

### 3.2 Synchronized Slider and Input: `SyncedSliderInput`

- Combines a slider and a numeric spin button input synchronized to the same value [packages/dev/sharedUiComponents/src/fluent/primitives/syncedSlider.tsx:68-73]().
- Supports min, max, step, precision control, and unit label [packages/dev/sharedUiComponents/src/fluent/primitives/syncedSlider.tsx:49-66]().
- Optional flag to notify parent only on slider release [packages/dev/sharedUiComponents/src/fluent/primitives/syncedSlider.tsx:60-61]().
- Handles pointer event synchronization for drag operations [packages/dev/sharedUiComponents/src/fluent/primitives/syncedSlider.tsx:97-107]().
- Uses Fluent UI's `Slider` and a custom `SpinButton` component [packages/dev/sharedUiComponents/src/fluent/primitives/syncedSlider.tsx:131-153]().
- Supports compact layouts to adapt to different UI space constraints [packages/dev/sharedUiComponents/src/fluent/primitives/syncedSlider.tsx:63-65]().

Sources:  
`packages/dev/sharedUiComponents/src/fluent/primitives/syncedSlider.tsx` [1-158]()

### 3.3 Spin Button Numeric Input: `SpinButton`

- Numeric text input with drag-to-scrub capability [packages/dev/sharedUiComponents/src/fluent/primitives/spinButton.tsx:78-81]().
- Supports keyboard modifiers (Alt/Shift) to change increment step dynamically [packages/dev/sharedUiComponents/src/fluent/primitives/spinButton.tsx:13-25,95-97]().
- Provides expression evaluation for complex math input (`10*60` = 600) [packages/dev/sharedUiComponents/src/fluent/primitives/spinButton.tsx:34-51]().
- Supports formatting precision, disabling drag button, and fixed precision override [packages/dev/sharedUiComponents/src/fluent/primitives/spinButton.tsx:56-67]().
- Integrates Fluent UI `Input` and icons for interface [packages/dev/sharedUiComponents/src/fluent/primitives/spinButton.tsx:5-6]().

Sources:  
`packages/dev/sharedUiComponents/src/fluent/primitives/spinButton.tsx` [1-347]()

### 3.4 Vector and Quaternion Property Lines

- Adapt legacy vector/quaternion editing into Fluent UI-based controlled components [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/vectorPropertyLine.tsx:81-107]().
- Use adapters that translate between vector components and full vector objects [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/vectorPropertyLine.tsx:16-54]().
- Support Euler angles and quaternion conversions transparently [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/vectorPropertyLine.tsx:60-65]().
- Provide single unified interfaces for commonly edited vector types (`Vector2`, `Vector3`, `Vector4`, `Quaternion`) [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/vectorPropertyLine.tsx:81-107]().

Sources:  
`packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/vectorPropertyLine.tsx` [1-108]()

---

## 4. Data Flow and Change Propagation

Shared UI components follow a controlled/uncontrolled hybrid model:

- **State Initialization and Updates:** Components initialize state from the bound `target` property or prop values, cloning complex types where needed to avoid mutation side effects.
- **Local UI Changes:** User inputs update local component state immediately for responsiveness.
- **Property Sync:** Changes propagate back to the underlying `target` property (often a Babylon.js scene object) unless flagged for manual updates [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:97-99]().
- **Observable Notifications:** Property changes emit events to subscribed observers, enabling tooling to respond (e.g. refresh views, update undo history) [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:73-85]().
- **Clipboard Commands:** Components generate Babylon.js code snippets representing the property mutation for convenient copy-paste debugging or scripting [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:113-124]().
- **Fluent vs Legacy Rendering:** Components often have `_renderFluent()` and `_renderOriginal()` methods; legacy components retain the original UI for backward compatibility alongside the modern Fluent UI [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:126-164]().

---

## 5. Context and Styling

- The shared UI components often access `ToolContext` (React Context) to adapt UI sizing and theming responsively [packages/dev/sharedUiComponents/src/fluent/hoc/fluentToolWrapper.tsx]() (general).
- Fluent UI's theming tokens and `makeStyles` style hook are extensively used to maintain consistent spacing, fonts, and colors [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx:36-85]().
- Thoughtful layout helpers, flexbox wrappers, and info labels ensure readable and accessible UI lines.

---

## 6. Clipboard Utility: `copyCommandToClipboard`

- A utility function used by many components to generate and copy property-setting JavaScript commands based on the current component state [packages/dev/sharedUiComponents/src/copyCommandToClipboard.ts]() (general).
- It utilizes target object introspection to generate fully qualified commands using the `globalThis.debugNode` alias and Babylon.js namespaces [packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx:113-124]().
- Provides immediate UX feedback by showing toast notifications on successful copy [packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx:175-180]().

---

## 7. Diagrams

### Diagram 1: Shared UI Components Package Structure and Component Categorization

```mermaid
graph TB
  subgraph "packages/dev/sharedUiComponents"
    A["sharedUiComponents"] --> B[Legacy Line Components]
    A --> C[Fluent UI Components & Property Lines]
    A --> D[Clipboard Utility]
    A --> E[Context & Styling Helpers]

    B --> B1[OptionsLine]
    B --> B2[SliderLineComponent]
    B --> B3[Vector3LineComponent]
    B --> B4[ColorLine]

    C --> C1[PropertyLine]
    C --> C2[SyncedSliderInput]
    C --> C3[SpinButton]
    C --> C4[VectorPropertyLine]
    C --> C5[QuaternionPropertyLine]

    D --> D1[copyCommandToClipboard]

    E --> E1[ToolContext]
    E --> E2[makeStyles & theme tokens]
  end
```
Sources:  
`packages/dev/sharedUiComponents/package.json` [1-57]()  
`packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx` [1-169]()  
`packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx` [1-315]()  
`packages/dev/sharedUiComponents/src/fluent/primitives/syncedSlider.tsx` [1-158]()  
`packages/dev/sharedUiComponents/src/fluent/primitives/spinButton.tsx` [1-347]()  
`packages/dev/sharedUiComponents/src/lines/vector3LineComponent.tsx` [1-174]()  
`packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/vectorPropertyLine.tsx` [1-108]()  

---

### Diagram 2: Data Flow Between Property Line Components and Babylon.js Runtime Objects

```mermaid
sequenceDiagram
  participant User as "User Input (UI)"
  participant Component as "OptionsLine"
  participant Target as "Target Object"
  participant Observable as "Observable<PropertyChangedEvent>"

  User->>Component: "updateValue(valueString)"
  Component-->>Component: "setState({ value })"
  Component->>Target: "target[propertyName] = value"
  Component->>Observable: "raiseOnPropertyChanged(newValue, store)"
```
Sources:  
`packages/dev/sharedUiComponents/src/lines/optionsLineComponent.tsx` [91-109]()  
`packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx` [168-180]()  

---

### Diagram 3: Fluent Property Line Component Interaction with Context and Clipboard

```mermaid
graph LR
  User["User Action"] --> PropertyLine["PropertyLine"]
  PropertyLine --> ToolContext["ToolContext"]
  PropertyLine --> ClipboardUtil["copyCommandToClipboard"]
  PropertyLine --> ChildComponent["Dropdown/SpinButton/Slider"]
  ClipboardUtil --> Toast["showToast"]
```
Sources:  
`packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/propertyLine.tsx` [158-188]()  
`packages/dev/sharedUiComponents/src/copyCommandToClipboard.ts` (general)  

---

## 8. Summary of Key Classes/Components

| Component Name       | Type            | Purpose                                                 | File and Lines                      |
|----------------------|-----------------|---------------------------------------------------------|-----------------------------------|
| `OptionsLine`         | Legacy React Class | Dropdown selector bound to object property with option list | `lines/optionsLineComponent.tsx` [1-169]() |
| `SliderLineComponent` | Legacy React Class | Numeric slider editor with optional spin button          | `lines/sliderLineComponent.tsx` [1-210]()   |
| `Vector3LineComponent`| Legacy React Class | Editor for Vector3 properties, with expansion            | `lines/vector3LineComponent.tsx` [1-174]()  |
| `ColorLine`           | Legacy React Class | Color editor supporting Color3/4, linear/gamma color spaces | `lines/colorLineComponent.tsx` [1-182]()    |
| `PropertyLine`        | Fluent UI Component | Flexible property line container with label, tooltip, copy | `fluent/hoc/propertyLines/propertyLine.tsx` [1-315]() |
| `SyncedSliderInput`   | Fluent UI Component | Slider + SpinButton combo for numeric inputs               | `fluent/primitives/syncedSlider.tsx` [1-158]() |
| `SpinButton`          | Fluent UI Component | Numeric input with drag scrub and keyboard modifiers       | `fluent/primitives/spinButton.tsx` [1-347]() |
| `VectorPropertyLine`  | Fluent UI Component | Adapts Vector2/3/4 and Quaternion vectors for editing       | `fluent/hoc/propertyLines/vectorPropertyLine.tsx` [1-108]() |

---

## 9. Conclusion

The `sharedUiComponents` package is foundational for Babylon.js editor tooling UI development. It supplies a carefully layered architecture that preserves backward compatibility with legacy components while pushing forward a modern, Fluent UI-based ecosystem for property editing and layout. Through its rich abstractions for property lines, numerical editors, color pickers, and vector/quaternion inputs, it standardizes editor UX and accelerates authoring of new editor features.

This package's design focuses heavily on reusability, accessibility, and seamless integration with Babylon.js runtime objects and observables, fostering uniformity across Babylon.js editor panels and extensions.

---

# End of 16.1.2 Shared UI Components Library wiki page

---

