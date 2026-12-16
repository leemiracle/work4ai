<!-- source: DeepWiki mcp.deepwiki.com · repo cocos/cocos-engine · page 7 Editor Integration · fetched 2026-11-12 -->

# Editor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/assets/primitives.fbx
- editor/assets/primitives.fbx.meta
- editor/assets/tools/parsed-effect-info.json.meta
- editor/i18n/en/assets.js
- editor/i18n/zh/assets.js
- editor/inspector/assets-footer.js
- editor/inspector/assets/animation-graph-variant.js
- editor/inspector/assets/animation-mask.js
- editor/inspector/assets/audio-clip.js
- editor/inspector/assets/effect.js
- editor/inspector/assets/erp-texture-cube.js
- editor/inspector/assets/fbx/animation.js
- editor/inspector/assets/fbx/fbx.js
- editor/inspector/assets/fbx/index.js
- editor/inspector/assets/fbx/material.js
- editor/inspector/assets/fbx/model.js
- editor/inspector/assets/fbx/preview.js
- editor/inspector/assets/image-preview.js
- editor/inspector/assets/image.js
- editor/inspector/assets/label-atlas.js
- editor/inspector/assets/material-header.js
- editor/inspector/assets/material.js
- editor/inspector/assets/mesh-preview.js
- editor/inspector/assets/particle.js
- editor/inspector/assets/physics-material.js
- editor/inspector/assets/prefab-preview.js
- editor/inspector/assets/render-pipeline.js
- editor/inspector/assets/render-texture.js
- editor/inspector/assets/skeleton-preview.js
- editor/inspector/assets/spine-preview.js
- editor/inspector/assets/texture-cube.js
- editor/inspector/assets/texture/index.js
- editor/inspector/assets/texture/texture.js
- editor/inspector/assets/video-clip.js
- editor/inspector/components/class.js
- editor/inspector/components/particle-system.js
- editor/inspector/components/widget.js
- editor/inspector/contributions/asset.css
- editor/inspector/contributions/asset.js
- editor/inspector/contributions/node.css
- editor/inspector/contributions/node.js
- editor/inspector/contributions/utils.js
- editor/inspector/utils/assets.js
- editor/inspector/utils/preview.js
- editor/inspector/utils/prop.js

</details>



## Overview

The Editor Integration system in Cocos Creator connects the runtime engine with the editor UI, enabling property inspection, editing, and asset management through a visual interface. This system is responsible for:

- Exposing engine data (nodes, components, assets) to the editor
- Providing property editing and synchronization
- Supporting undo/redo and preview workflows
- Enabling internationalization for editor UI
- Managing communication between the editor and engine

This page documents the architecture, data flow, and key code entities involved in editor integration.

For information about the Inspector System specifically, see page [Inspector System](#7.1).

Sources: [editor/inspector/contributions/node.js](), [editor/inspector/contributions/asset.js](), [editor/inspector/utils/prop.js]()

## Inspector System Overview

The Inspector system is the main UI for property editing in the Cocos Creator editor. It adapts to the type of object being inspected (node, component, or asset) and provides specialized editors for each.

### Inspector System Code Structure

```mermaid
%% Inspector System Code Entities
flowchart TD
    "editor/inspector/contributions/node.js"["[node.js] Node Inspector"]
    "editor/inspector/contributions/asset.js"["[asset.js] Asset Inspector"]
    "editor/inspector/components/class.js"["[class.js] Component Inspector"]
    "editor/inspector/assets/material.js"["[material.js] Material Editor"]
    "editor/inspector/assets/fbx/model.js"["[model.js] FBX Model Editor"]
    "editor/inspector/assets/fbx/animation.js"["[animation.js] Animation Editor"]
    "editor/inspector/assets/image.js"["[image.js] Image Editor"]

    "editor/inspector/contributions/node.js" --> "Node Properties"
    "editor/inspector/contributions/asset.js" --> "Asset Properties"
    "editor/inspector/components/class.js" --> "Component Properties"
    "editor/inspector/assets/material.js" --> "Material Properties"
    "editor/inspector/assets/fbx/model.js" --> "Model Import Settings"
    "editor/inspector/assets/fbx/animation.js" --> "Animation Clip Editing"
    "editor/inspector/assets/image.js" --> "Image/Texture Settings"
```

#### Node Inspector
The Node Inspector (`editor/inspector/contributions/node.js`) is responsible for editing properties of scene nodes. This includes basic properties like transform, name, and active state, as well as managing the attachment and ordering of components. It also handles interactions with prefab assets and the node's layer.

#### Asset Inspector
The Asset Inspector (`editor/inspector/contributions/asset.js`) provides a generic framework for inspecting various asset types. It dynamically loads type-specific sub-inspectors (e.g., for materials, FBX models, images) and manages common asset operations like saving, resetting, and cloning.

#### Component Inspectors
Component inspectors (`editor/inspector/components/class.js`) provide specialized UI for editing properties of individual components attached to a node. Each component type can define its own inspector logic and template. For example, `editor/inspector/components/particle-system.js` provides a detailed inspector for the ParticleSystem component.

For details, see [Inspector System](#7.1).

Sources: [editor/inspector/contributions/node.js](), [editor/inspector/contributions/asset.js](), [editor/inspector/components/class.js](), [editor/inspector/assets/material.js](), [editor/inspector/assets/fbx/model.js](), [editor/inspector/assets/fbx/animation.js](), [editor/inspector/assets/image.js](), [editor/inspector/components/particle-system.js]()

## Property System and Data Flow

The property system manages the display, editing, and synchronization of properties between the editor UI and the engine.

### Property Dump and Serialization

Properties are serialized ("dumped") from engine objects to the editor in a structured format containing:
- Type (number, string, boolean, object, enum, asset reference, etc.)
- Value(s)
- Metadata (range, options, read-only, display name, tooltip, etc.)

This dump format is used to generate the UI and to validate/sanitize user input. The `sortProp` function in `editor/inspector/utils/prop.js` is used to order properties based on their `displayOrder` metadata.

#### Example: Property Dump Structure

| Field         | Description                        |
|---------------|------------------------------------|
| `type`        | Data type (e.g., `number`, `enum`) |
| `value`       | Current value                      |
| `displayName` | UI label                           |
| `tooltip`     | Help text                          |
| `readOnly`    | Boolean                            |
| `range`       | Min/max (if applicable)            |

Sources: [editor/inspector/utils/prop.js:8-32]()

### UI Property Elements

Each property type is mapped to a specific UI element. The `updateCustomPropElements` function in `editor/inspector/utils/prop.js` dynamically creates `ui-prop` elements based on the property dump. Utility functions like `setDisabled`, `setReadonly`, and `setHidden` control the interactive state of these UI elements.

| Property Type | UI Element         |
|---------------|--------------------|
| number        | `ui-num-input`     |
| string        | `ui-input`         |
| boolean       | `ui-checkbox`      |
| enum         | `ui-select`        |
| asset         | `ui-asset`         |
| vector/color  | Compound elements  |

Sources: [editor/inspector/utils/prop.js:42-85](), [editor/inspector/utils/prop.js:118-184](), [editor/inspector/contributions/node.js]()

### Change Propagation and Undo/Redo

When a property is changed in the UI, the system initiates an undo/redo recording session. The `snapshotLock` function in `editor/inspector/contributions/node.js` manages a queue of recording operations to ensure proper sequencing, especially for asynchronous operations. `beginRecording` and `endRecording` messages are sent to the scene process to manage the undo stack.

#### Property Change and Undo/Redo Sequence

```mermaid
sequenceDiagram
    participant "User"
    participant "InspectorUI"
    participant "Editor.Message"
    participant "Engine"

    "User"->>"InspectorUI": Select Node/Asset
    "InspectorUI"->>"Editor.Message": request("query-node", uuid)
    "Editor.Message"->>"Engine": Query Node Data
    "Engine"->>"Editor.Message": Return Property Dump
    "Editor.Message"->>"InspectorUI": Render Properties

    "User"->>"InspectorUI": Edit Property
    "InspectorUI"->>"Editor.Message": request("begin-recording", uuids)
    "Editor.Message"->>"Engine": Begin Recording
    "Engine"->>"Editor.Message": Return undoID

    "InspectorUI"->>"Editor.Message": request("set-property", {uuid, path, value})
    "Editor.Message"->>"Engine": Set Property
    "Engine"->>"Editor.Message": Ack

    "InspectorUI"->>"Editor.Message": request("end-recording", undoID)
    "Editor.Message"->>"Engine": End Recording
    "Engine"->>"Editor.Message": Ack

    "Engine"->>"Editor.Message": broadcast("change-node", uuid)
    "Editor.Message"->>"InspectorUI": Update UI
```

Sources: [editor/inspector/contributions/node.js:17-58](), [editor/inspector/contributions/node.js:61-74](), [editor/inspector/contributions/node.js:77-178](), [editor/inspector/utils/prop.js]()

## Editor-Engine Communication Protocol

Inspector panels and other editor UI components communicate with the engine using a message-based protocol. This protocol is implemented via the `Editor.Message` API, which supports request/response and broadcast patterns. The `messageProtocol.scene` constant [editor/inspector/contributions/node.js:13-15]() defines the channel for scene-related messages.

### Key Message Types

| Message Name                | Purpose                                 |
|-----------------------------|-----------------------------------------|
| `query-node`                | Request node property data              |
| `set-property`              | Update a property value                 |
| `begin-recording`           | Start undo/redo recording session       |
| `end-recording`             | Commit undo/redo recording              |
| `preview-set-property`      | Preview a property change               |
| `cancel-preview-set-property` | Cancel a previewed change             |
| `change-node` (broadcast)   | Notify UI of node property changes      |
| `set-node-and-children-layer` | Set layer for node and its children [editor/inspector/contributions/node.js:143-148]()

### Communication Flow Diagram

```mermaid
%% Editor-Engine Message Flow
flowchart TD
    "NodeInspector"["[NodeInspector] editor/inspector/contributions/node.js"]
    "AssetInspector"["[AssetInspector] editor/inspector/contributions/asset.js"]
    "ComponentInspector"["[ComponentInspector] editor/inspector/components/class.js"]

    "Editor.Message.request()"["Editor.Message.request()"]
    "Editor.Message.broadcast()"["Editor.Message.broadcast()"]
    "Editor.Message.send()"["Editor.Message.send()"]

    "Engine.PropertyQueryHandler"["PropertyQueryHandler"]
    "Engine.PropertySetHandler"["PropertySetHandler"]
    "Engine.RecordingHandler"["RecordingHandler"]
    "Engine.PreviewHandler"["PreviewHandler"]

    "NodeInspector" -- "request('query-node')" --> "Editor.Message.request()"
    "NodeInspector" -- "request('set-property')" --> "Editor.Message.request()"
    "AssetInspector" -- "request('query-asset')" --> "Editor.Message.request()"
    "ComponentInspector" -- "request('set-component-property')" --> "Editor.Message.request()"

    "Editor.Message.request()" --> "Engine.PropertyQueryHandler"
    "Editor.Message.request()" --> "Engine.PropertySetHandler"
    "Editor.Message.request()" --> "Engine.RecordingHandler"
    "Editor.Message.request()" --> "Engine.PreviewHandler"

    "Engine.PropertySetHandler" -- "broadcast('change-node')" --> "Editor.Message.broadcast()"
    "Editor.Message.broadcast()" --> "NodeInspector"
    "Editor.Message.broadcast()" --> "ComponentInspector"
```

Sources: [editor/inspector/contributions/node.js:13-74](), [editor/inspector/contributions/node.js:77-178](), [editor/inspector/contributions/node.js:239-312](), [editor/inspector/contributions/node.js:143-148]()

## Preview Systems

The editor provides real-time preview for assets such as materials, models, animations, and images. These previews are rendered using WebGL and are tightly integrated with the inspector panels.

### Preview System Code Entities

```mermaid
%% Preview System Code Entities
flowchart TD
    "editor/inspector/assets/material-header.js"["[material-header.js] Material Preview UI"]
    "editor/inspector/assets/fbx/preview.js"["[fbx/preview.js] Model Preview UI"]
    "editor/inspector/assets/mesh-preview.js"["[mesh-preview.js] Mesh Preview UI"]
    "editor/inspector/assets/fbx/animation.js"["[fbx/animation.js] Animation Preview UI"]
    "editor/inspector/assets/image-preview.js"["[image-preview.js] Image Preview UI"]
    "editor/inspector/assets/spine-preview.js"["[spine-preview.js] Spine Preview UI"]
    "editor/inspector/assets/skeleton-preview.js"["[skeleton-preview.js] Skeleton Preview UI"]
    "editor/inspector/utils/preview.js"["[preview.js] Preview Utilities"]

    "Material Preview" --> "editor/inspector/assets/material-header.js"
    "Model Preview" --> "editor/inspector/assets/fbx/preview.js"
    "Mesh Preview" --> "editor/inspector/assets/mesh-preview.js"
    "Animation Preview" --> "editor/inspector/assets/fbx/animation.js"
    "Image Preview" --> "editor/inspector/assets/image-preview.js"
    "Spine Preview" --> "editor/inspector/assets/spine-preview.js"
    "Skeleton Preview" --> "editor/inspector/assets/skeleton-preview.js"
```

### Preview System Architecture

```mermaid
%% Asset Preview System Architecture
flowchart TD
    "PreviewManager"
    "MaterialPreview"
    "ModelPreview"
    "MeshPreview"
    "AnimationPreview"
    "ImagePreview"
    "SpinePreview"
    "SkeletonPreview"
    "WebGLCanvas"
    "GLPreview"
    "PreviewData"
    "PrimitiveSelection"
    "LightingToggle"
    "CameraControls"
    "TimelineControls"
    "FilterControls"

    "PreviewManager" --> "MaterialPreview"
    "PreviewManager" --> "ModelPreview"
    "PreviewManager" --> "MeshPreview"
    "PreviewManager" --> "AnimationPreview"
    "PreviewManager" --> "ImagePreview"
    "PreviewManager" --> "SpinePreview"
    "PreviewManager" --> "SkeletonPreview"

    "MaterialPreview" --> "WebGLCanvas"
    "ModelPreview" --> "WebGLCanvas"
    "MeshPreview" --> "WebGLCanvas"
    "AnimationPreview" --> "WebGLCanvas"
    "ImagePreview" --> "WebGLCanvas"
    "SpinePreview" --> "WebGLCanvas"
    "SkeletonPreview" --> "WebGLCanvas"

    "WebGLCanvas" --> "GLPreview"
    "GLPreview" --> "PreviewData"

    "MaterialPreview" --> "PrimitiveSelection"
    "MaterialPreview" --> "LightingToggle"
    "ModelPreview" --> "CameraControls"
    "AnimationPreview" --> "TimelineControls"
    "ImagePreview" --> "FilterControls"
```

Sources: [editor/inspector/assets/material-header.js](), [editor/inspector/assets/fbx/preview.js](), [editor/inspector/assets/mesh-preview.js](), [editor/inspector/assets/fbx/animation.js](), [editor/inspector/assets/image-preview.js](), [editor/inspector/assets/spine-preview.js](), [editor/inspector/assets/skeleton-preview.js](), [editor/inspector/utils/preview.js]()

## Asset-Specific Editors

The editor provides specialized inspectors for different asset types, each with custom UI and logic.

### Material Editor
The material editor (`editor/inspector/assets/material.js`) allows users to select effects and techniques, edit shader parameters, and preview the material on various primitive shapes. It dynamically renders UI based on the selected effect's properties.

### FBX Model Editor
The FBX model editor (`editor/inspector/assets/fbx/fbx.js`, `editor/inspector/assets/fbx/model.js`) provides comprehensive settings for importing 3D models. This includes options for mesh optimization, LOD configuration, normal and tangent generation, and animation import settings. The `primitives.fbx.meta` file [editor/assets/primitives.fbx.meta]() shows an example of metadata for an FBX asset.

### Animation Editor
The animation editor (`editor/inspector/assets/fbx/animation.js`) offers a timeline-based interface for editing animation clips, including frame scrubbing, setting start/end frames, adjusting FPS, and managing animation events. It also supports additive animation settings.

### Image/Texture Editor
The image editor (`editor/inspector/assets/image.js`) and texture editor (`editor/inspector/assets/texture/index.js`, `editor/inspector/assets/texture/texture.js`) allow configuration of image and texture assets, including format selection, filter modes, compression settings, and mipmap generation. The `erp-texture-cube.js` [editor/inspector/assets/erp-texture-cube.js]() and `render-texture.js` [editor/inspector/assets/render-texture.js]() files provide specific inspectors for environment map textures and render textures, respectively.

### Other Asset Editors
Other asset-specific editors include:
- `editor/inspector/assets/render-pipeline.js`: For configuring render pipeline assets.
- `editor/inspector/assets/physics-material.js`: For editing physics material properties.
- `editor/inspector/assets/animation-mask.js`: For defining animation masks.
- `editor/inspector/assets/effect.js`: For editing effect assets.
- `editor/inspector/assets/label-atlas.js`: For configuring label atlas assets.
- `editor/inspector/assets/particle.js`: For particle system assets.
- `editor/inspector/assets/video-clip.js`: For video clip assets.
- `editor/inspector/assets/audio-clip.js`: For audio clip assets.
- `editor/inspector/assets/animation-graph-variant.js`: For animation graph variants.

#### Asset Editor System Code Mapping

```mermaid
%% Asset Editor System Code Mapping
flowchart TD
    "AssetInspector"["[AssetInspector] editor/inspector/contributions/asset.js"]
    "MaterialEditor"["[MaterialEditor] editor/inspector/assets/material.js"]
    "FBXModelEditor"["[FBXModelEditor] editor/inspector/assets/fbx/model.js"]
    "AnimationEditor"["[AnimationEditor] editor/inspector/assets/fbx/animation.js"]
    "ImageEditor"["[ImageEditor] editor/inspector/assets/image.js"]
    "TextureEditor"["[TextureEditor] editor/inspector/assets/texture/texture.js"]
    "RenderPipelineEditor"["[RenderPipelineEditor] editor/inspector/assets/render-pipeline.js"]
    "PhysicsMaterialEditor"["[PhysicsMaterialEditor] editor/inspector/assets/physics-material.js"]
    "AnimationMaskEditor"["[AnimationMaskEditor] editor/inspector/assets/animation-mask.js"]
    "EffectEditor"["[EffectEditor] editor/inspector/assets/effect.js"]
    "LabelAtlasEditor"["[LabelAtlasEditor] editor/inspector/assets/label-atlas.js"]
    "ParticleEditor"["[ParticleEditor] editor/inspector/assets/particle.js"]
    "VideoClipEditor"["[VideoClipEditor] editor/inspector/assets/video-clip.js"]
    "AudioClipEditor"["[AudioClipEditor] editor/inspector/assets/audio-clip.js"]
    "AnimationGraphVariantEditor"["[AnimationGraphVariantEditor] editor/inspector/assets/animation-graph-variant.js"]
    "ERPTextureCubeEditor"["[ERPTextureCubeEditor] editor/inspector/assets/erp-texture-cube.js"]
    "RenderTextureEditor"["[RenderTextureEditor] editor/inspector/assets/render-texture.js"]
    "TextureCubeEditor"["[TextureCubeEditor] editor/inspector/assets/texture-cube.js"]


    "AssetInspector" --> "MaterialEditor"
    "AssetInspector" --> "FBXModelEditor"
    "AssetInspector" --> "AnimationEditor"
    "AssetInspector" --> "ImageEditor"
    "AssetInspector" --> "TextureEditor"
    "AssetInspector" --> "RenderPipelineEditor"
    "AssetInspector" --> "PhysicsMaterialEditor"
    "AssetInspector" --> "AnimationMaskEditor"
    "AssetInspector" --> "EffectEditor"
    "AssetInspector" --> "LabelAtlasEditor"
    "AssetInspector" --> "ParticleEditor"
    "AssetInspector" --> "VideoClipEditor"
    "AssetInspector" --> "AudioClipEditor"
    "AssetInspector" --> "AnimationGraphVariantEditor"
    "AssetInspector" --> "ERPTextureCubeEditor"
    "AssetInspector" --> "RenderTextureEditor"
    "AssetInspector" --> "TextureCubeEditor"
```

Sources: [editor/inspector/assets/material.js](), [editor/inspector/assets/fbx/fbx.js](), [editor/inspector/assets/fbx/model.js](), [editor/inspector/assets/fbx/animation.js](), [editor/inspector/assets/image.js](), [editor/inspector/assets/texture/index.js](), [editor/inspector/assets/texture/texture.js](), [editor/inspector/assets/render-pipeline.js](), [editor/inspector/assets/physics-material.js](), [editor/inspector/assets/animation-mask.js](), [editor/inspector/assets/effect.js](), [editor/inspector/assets/label-atlas.js](), [editor/inspector/assets/particle.js](), [editor/inspector/assets/video-clip.js](), [editor/inspector/assets/audio-clip.js](), [editor/inspector/assets/animation-graph-variant.js](), [editor/inspector/assets/erp-texture-cube.js](), [editor/inspector/assets/render-texture.js](), [editor/inspector/assets/texture-cube.js](), [editor/assets/primitives.fbx.meta]()

## Property Data Flow

The property data flow between the engine and the editor UI is bidirectional, supporting real-time updates and feedback.

### Data Flow Architecture

```mermaid
%% Property Data Flow: Engine <-> Editor
flowchart TD
    "Node/Component/Asset" --> "PropertyDumpMechanism"
    "PropertyDumpMechanism" --> "MessageSystem"
    "MessageSystem" --> "InspectorPanel"
    "InspectorPanel" --> "PropertyElements"
    "PropertyElements" --> "UserInput"

    "UserInput" --> "PropertySetMechanism"
    "PropertySetMechanism" --> "MessageSystem"
    "MessageSystem" --> "PropertyData"
    "PropertyData" --> "Node/Component/Asset"
```

**Steps:**
1. Engine objects expose properties via serialization ("dump").
2. Properties are sent to the editor via the message system.
3. Inspector UI renders properties using type-specific elements.
4. User edits are captured and sent back to the engine.
5. Engine applies changes and updates the property dump.
6. UI is updated in real time.

Sources: [editor/inspector/utils/prop.js:1-60](), [editor/inspector/contributions/node.js:77-178](), [editor/inspector/contributions/asset.js:84-158]()

## Internationalization (i18n) Support

The inspector system supports internationalization for property labels, tooltips, and UI text. The i18n system uses key-based lookups (e.g., `i18n:ENGINE.assets.image.type`) in UI templates. The `Editor.Message.addBroadcastListener('i18n:change', panel.i18nChangeBind)` [editor/inspector/contributions/asset.js:79]() ensures that the UI updates when the language changes.

- English translations: [editor/i18n/en/assets.js]()
- Chinese translations: [editor/i18n/zh/assets.js]()

Example usage in inspector templates:

```html
<ui-label value="i18n:ENGINE.assets.image.type" tooltip="i18n:ENGINE.assets.image.typeTip"></ui-label>
```

Sources: [editor/i18n/en/assets.js](), [editor/i18n/zh/assets.js](), [editor/inspector/assets/image.js:25-28](), [editor/inspector/contributions/asset.js:79]()

## Conclusion

The Editor Integration system in Cocos Creator provides a comprehensive framework for inspecting and modifying properties of nodes, components, and assets through the editor UI. The system features:

1. A flexible inspector architecture that adapts to different object types
2. A robust property system with type-specific UI elements
3. A message-based communication protocol between the editor and engine
4. Real-time preview capabilities for visual assets
5. Specialized editors for different asset types
6. Undo/redo support for all property changes
7. Internationalization support for multiple languages

This integration enables developers to efficiently work with game objects and assets through a user-friendly interface, without having to write code for common property adjustments.

---

