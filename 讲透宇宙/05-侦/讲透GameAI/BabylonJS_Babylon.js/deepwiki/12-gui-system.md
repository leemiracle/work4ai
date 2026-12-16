<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 12 GUI System · fetched 2026-11-12 -->

# GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/Cameras/VR/vrExperienceHelper.pure.ts
- packages/dev/core/src/Engines/ICanvas.ts
- packages/dev/core/src/FrameGraph/Tasks/Rendering/iblShadowsRendererTask.ts
- packages/dev/core/src/Materials/Textures/dynamicTexture.pure.ts
- packages/dev/core/src/Materials/Textures/dynamicTexture.ts
- packages/dev/core/src/Materials/Textures/htmlElementTexture.pure.ts
- packages/dev/gui/src/2D/advancedDynamicTexture.ts
- packages/dev/gui/src/2D/controls/button.ts
- packages/dev/gui/src/2D/controls/checkbox.ts
- packages/dev/gui/src/2D/controls/colorpicker.ts
- packages/dev/gui/src/2D/controls/container.ts
- packages/dev/gui/src/2D/controls/control.ts
- packages/dev/gui/src/2D/controls/ellipse.ts
- packages/dev/gui/src/2D/controls/focusableButton.ts
- packages/dev/gui/src/2D/controls/focusableControl.ts
- packages/dev/gui/src/2D/controls/gradient/BaseGradient.ts
- packages/dev/gui/src/2D/controls/gradient/LinearGradient.ts
- packages/dev/gui/src/2D/controls/gradient/RadialGradient.ts
- packages/dev/gui/src/2D/controls/grid.ts
- packages/dev/gui/src/2D/controls/image.ts
- packages/dev/gui/src/2D/controls/index.ts
- packages/dev/gui/src/2D/controls/inputText.ts
- packages/dev/gui/src/2D/controls/inputTextArea.ts
- packages/dev/gui/src/2D/controls/line.ts
- packages/dev/gui/src/2D/controls/multiLine.ts
- packages/dev/gui/src/2D/controls/radioButton.ts
- packages/dev/gui/src/2D/controls/sliders/baseSlider.ts
- packages/dev/gui/src/2D/controls/sliders/imageScrollBar.ts
- packages/dev/gui/src/2D/controls/sliders/scrollBar.ts
- packages/dev/gui/src/2D/controls/sliders/slider.ts
- packages/dev/gui/src/2D/controls/stackPanel.ts
- packages/dev/gui/src/2D/controls/textBlock.ts
- packages/dev/gui/src/2D/controls/virtualKeyboard.ts
- packages/dev/gui/src/2D/multiLinePoint.ts
- packages/dev/gui/src/2D/valueAndUnit.ts
- packages/dev/gui/test/unit/serialization.test.ts
- packages/dev/sharedUiComponents/src/imgs/autoStretchHeightIcon.svg
- packages/tools/guiEditor/src/components/propertyTab/propertyGrids/gui/containerPropertyGridComponent.tsx
- packages/tools/guiEditor/src/diagram/gizmoGeneric.tsx
- packages/tools/guiEditor/src/diagram/gizmoLine.tsx
- packages/tools/guiEditor/src/diagram/gizmoScalePoint.tsx
- packages/tools/guiEditor/src/diagram/gizmoWrapper.tsx
- packages/tools/tests/test/visualization/ReferenceImages/GUI-Images-in-Grid.png
- packages/tools/tests/test/visualization/ReferenceImages/gui-inputtextarea-withplaceholder.png

</details>



The purpose of this page is to document the high-level architecture of the Babylon.js GUI framework, which includes both the 2D canvas-based system and the 3D world-space XR GUI framework, alongside the visual GUI Editor tool. This is a parent page providing an overview, with child pages detailing the fine-grained implementation.

The GUI framework consists of three main components:
- A **2D GUI framework** built on canvas dynamic textures that can be used as screen overlays or mapped onto meshes [packages/dev/gui/src/2D/advancedDynamicTexture.ts:44-48]().
- A **3D GUI framework** composed of interactive mesh-based controls designed for positioning in world-space, particularly for VR and AR usage.
- The **GUI Editor**, a visual design tool allowing developers and artists to author 2D GUI layouts interactively.

---

## System Overview

The GUI functionality is implemented inside the `@babylonjs/gui` package, utilizing core Babylon.js capabilities like `DynamicTexture` and observables for handling rendering and input [packages/dev/gui/src/2D/advancedDynamicTexture.ts:1-156](), [packages/dev/gui/src/2D/controls/control.ts:1-8](), [packages/dev/gui/src/2D/controls/container.ts:1-8]().

| Component              | Description                                         | Key Classes / Tools                     |
|------------------------|-----------------------------------------------------|---------------------------------------|
| **2D GUI**             | Canvas-based UI drawn to textures usable on screen or mesh materials. | `AdvancedDynamicTexture` (ADT), `Control` base class, various 2D controls |
| **3D GUI**             | Interactive 3D mesh controls for immersive world-space UIs. | `Control3D`, `HolographicButton`, `HolographicSlate` |
| **GUI Editor**         | Visual WYSIWYG editor for designing 2D GUI layouts | GUI Editor tool, Gizmos, Property Grids |

---

## 2D GUI and AdvancedDynamicTexture

The 2D GUI system is centered on the `AdvancedDynamicTexture` (ADT) class, a specialized `DynamicTexture` that acts as a canvas and root container for all 2D controls in a GUI hierarchy [packages/dev/gui/src/2D/advancedDynamicTexture.ts:48-106](). It can be configured either as a fullscreen overlay or as a texture mapped on arbitrary meshes.

### Architecture and Key Concepts

```mermaid
graph TD
    subgraph Code_Entity_Space
        ADT["AdvancedDynamicTexture"]
        DT["DynamicTexture"]
        RootCont["_rootContainer : Container"]
        Control["Control (Base Class)"]
        Container["Container (Composite Control)"]
        Btn["Button / TextBlock / InputText / Image / ..."]
    end

    subgraph Natural_Language_Space
        Canvas["UI Canvas"]
        Layout["Layout Tree & Measurements"]
        EventHandling["Input & Event Logic"]
    end

    ADT -- "extends" --> DT
    ADT -- "contains" --> RootCont
    RootCont -- "manages children" --> Control
    Container -- "inherits" --> Control
    Btn -- "inherits" --> Control
    Layout -- "implemented by" --> Control
    EventHandling -- "handled by" --> Control
    Canvas -- "represented by" --> ADT
```

### Controls and Layout System

Every UI element in the 2D GUI inherits from the `Control` base class, which encapsulates properties like position, size, alignment, and event handlers. `Container` controls serve as compositional elements that manage child controls, enabling complex nested layouts.

Common controls include:
- **Containers**:
  - `Container`: Basic composite control.
  - `StackPanel`: Lays out children linearly (vertical or horizontal) [packages/dev/gui/src/2D/controls/stackPanel.ts:5-8]().
  - `Grid`: Grid-based layout for row/column organization [packages/dev/gui/src/2D/controls/grid.ts:5-8]().
- **Text Controls**:
  - `TextBlock`: Multi-line text renderer [packages/dev/gui/src/2D/controls/textBlock.ts:5-8]().
  - `InputText` and `InputTextArea`: Single and multi-line text input controls [packages/dev/gui/src/2D/controls/inputText.ts:5-8](), [packages/dev/gui/src/2D/controls/inputTextArea.ts:5-8]().
- **Media Controls**:
  - `Image`: Displays external images with support for nine-patch slicing [packages/dev/gui/src/2D/controls/image.ts:5-8]().

For in-depth coverage, see [2D GUI Controls and AdvancedDynamicTexture](#12.1).

Sources: [packages/dev/gui/src/2D/advancedDynamicTexture.ts:1-156](), [packages/dev/gui/src/2D/controls/control.ts:1-8](), [packages/dev/gui/src/2D/controls/container.ts:1-8](), [packages/dev/gui/src/2D/controls/stackPanel.ts:1-8](), [packages/dev/gui/src/2D/controls/grid.ts:1-8](), [packages/dev/gui/src/2D/controls/textBlock.ts:1-8](), [packages/dev/gui/src/2D/controls/inputText.ts:1-8](), [packages/dev/gui/src/2D/controls/image.ts:1-8]().

---

## 3D GUI and XR Interactions

The 3D GUI subsystem addresses the needs of immersive applications by providing controls rendered as meshes within the 3D scene. This enables natural integration with VR and AR environments.

### 3D GUI Architecture and Interaction Modes

```mermaid
graph LR
    subgraph Code_Entity_Space
        C3D["Control3D (Base Class)"]
        HButton["HolographicButton"]
        HSlate["HolographicSlate"]
        CylinderPanel["CylinderPanel"]
        FluentMat["FluentMaterial"]
    end

    subgraph Interaction_Space
        Pointer["Pointer Events"]
        FarInteraction["Far Interaction (Pointer Ray)"]
        NearInteraction["Near Interaction (Touch)"]
        XR["XR Session & Controllers"]
    end

    C3D -- "inherited by" --> HButton
    C3D -- "inherited by" --> HSlate
    C3D -- "composed with" --> CylinderPanel
    C3D -- "uses" --> FluentMat
    Pointer -- "activate" --> FarInteraction
    Pointer -- "activate" --> NearInteraction
    XR -- "provides input for" --> FarInteraction
    XR -- "provides input for" --> NearInteraction
    FarInteraction -- "notifies" --> C3D
    NearInteraction -- "notifies" --> C3D
```

The system distinguishes between near interaction (direct touch or close-range interaction) and far interaction (pointer rays or gaze cursors). Specialized 3D controls such as `HolographicButton`, `HolographicSlate`, and panel layouts like `CylinderPanel` enable spatial UIs.

For comprehensive information, see [3D GUI Controls](#12.2).

Sources: [packages/dev/gui/src/3D/controls/control3D.ts:1](), [packages/dev/gui/src/3D/controls/holographicSlate.ts:1](), [packages/dev/gui/src/3D/materials/fluent/fluentMaterial.ts:1]().

---

## GUI Editor

The GUI Editor is a standalone visual tool built with React that interfaces with the Babylon.js GUI system to allow visual creation and editing of 2D GUI layouts without writing code [packages/tools/guiEditor/src/diagram/gizmoLine.tsx:1-174]().

### Editor Features

- **Workbench:** The central canvas displaying the UI under composition, backed by an `AdvancedDynamicTexture` instance.
- **Gizmos:** Interactive visual handles enabling intuitive manipulation of GUI elements such as resizing, moving, and rotating controls (`GizmoLine`, `GizmoScalePoint`, etc.) [packages/tools/guiEditor/src/diagram/gizmoLine.tsx:34-40]().
- **Property Grid:** Contextual property editor panels for modifying attributes of selected controls, e.g., the `ContainerPropertyGridComponent` [packages/tools/guiEditor/src/components/propertyTab/propertyGrids/gui/containerPropertyGridComponent.tsx:1]().
- **Scene Explorer:** Hierarchical view of the GUI element structure for navigation and selection.

For detailed usage and components, see [GUI Editor](#12.3).

Sources: [packages/tools/guiEditor/src/diagram/gizmoLine.tsx:1-174](), [packages/tools/guiEditor/src/components/propertyTab/propertyGrids/gui/containerPropertyGridComponent.tsx:1]().

---

## Summary and Links

The Babylon.js GUI system offers full-featured UI capabilities both for traditional 2D overlays and immersive 3D spatial UI elements for XR.

- **[2D GUI Controls and AdvancedDynamicTexture](#12.1)** — In-depth documentation of the 2D GUI core, layout, controls, event handling, and rendering.
- **[3D GUI Controls](#12.2)** — Detailed review of mesh-based 3D UI controls, XR integration, and interaction patterns.
- **[GUI Editor](#12.3)** — Guide to using the visual GUI Editor tool, including its architecture and features.

---

Sources:

- [packages/dev/gui/src/2D/advancedDynamicTexture.ts:1-156]()
- [packages/dev/gui/src/2D/controls/control.ts:1-8]()
- [packages/dev/gui/src/2D/controls/container.ts:1-8]()
- [packages/dev/gui/src/2D/controls/stackPanel.ts:1-8]()
- [packages/dev/gui/src/2D/controls/grid.ts:1-8]()
- [packages/dev/gui/src/2D/controls/textBlock.ts:1-8]()
- [packages/dev/gui/src/2D/controls/inputText.ts:1-8]()
- [packages/dev/gui/src/2D/controls/image.ts:1-8]()
- [packages/dev/gui/src/3D/controls/control3D.ts:1]()
- [packages/dev/gui/src/3D/controls/holographicSlate.ts:1]()
- [packages/dev/gui/src/3D/materials/fluent/fluentMaterial.ts:1]()
- [packages/tools/guiEditor/src/diagram/gizmoLine.tsx:1-174]()
- [packages/tools/guiEditor/src/components/propertyTab/propertyGrids/gui/containerPropertyGridComponent.tsx:1]()

---

