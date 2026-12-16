<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · extra page Inspector Panes, Services, and Property Grids · fetched 2026-11-12 -->

# Inspector Panes, Services, and Property Grids

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/Engines/Extensions/engine.multiview.ts
- packages/dev/core/src/Materials/Node/Blocks/Fragment/imageProcessingBlock.ts
- packages/dev/core/src/Materials/Textures/mirrorTexture.ts
- packages/dev/core/src/Materials/imageProcessingConfiguration.ts
- packages/dev/core/src/Particles/particleHelper.ts
- packages/dev/core/src/Particles/particleSystemSet.ts
- packages/dev/core/src/Physics/index.ts
- packages/dev/core/src/Physics/v1/index.ts
- packages/dev/core/src/Physics/v1/physicsJoint.ts
- packages/dev/core/src/Physics/v2/Plugins/index.ts
- packages/dev/core/src/Physics/v2/index.ts
- packages/dev/core/src/PostProcesses/imageProcessingPostProcess.ts
- packages/dev/inspector-v2/src/components/properties/frameGraph/frameGraphProperties.tsx
- packages/dev/inspector-v2/src/components/properties/materials/materialProperties.tsx
- packages/dev/inspector-v2/src/components/properties/materials/materialTextureDebugPropertyLine.tsx
- packages/dev/inspector-v2/src/components/properties/materials/nodeMaterialProperties.tsx
- packages/dev/inspector-v2/src/components/properties/materials/normalMapProperties.tsx
- packages/dev/inspector-v2/src/components/properties/materials/openpbrMaterialProperties.tsx
- packages/dev/inspector-v2/src/components/properties/materials/pbrBaseMaterialProperties.tsx
- packages/dev/inspector-v2/src/components/properties/materials/standardMaterialProperties.tsx
- packages/dev/inspector-v2/src/components/properties/nodes/abstractMeshProperties.tsx
- packages/dev/inspector-v2/src/components/properties/nodes/meshProperties.tsx
- packages/dev/inspector-v2/src/components/properties/nodes/nodeProperties.tsx
- packages/dev/inspector-v2/src/components/properties/particles/systemProperties.tsx
- packages/dev/inspector-v2/src/services/panes/properties/frameGraphPropertiesService.tsx
- packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx
- packages/dev/inspector-v2/src/services/panes/properties/nodePropertiesService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/animationGroupExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/effectLayersExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/frameGraphExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/guiExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/materialExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/particleSystemExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/postProcessExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/renderingPipelinesExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/skeletonExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/spriteManagerExplorerService.tsx
- packages/dev/inspector-v2/src/services/panes/scene/texturesExplorerService.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/debugTabComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/animations/targetedAnimationPropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/cameras/commonCameraPropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/cameras/followCameraPropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/lights/commonLightPropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/materials/commonMaterialPropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/materials/texturePropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/meshes/meshPropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/meshes/skeletonPropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/meshes/transformNodePropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/parentPropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/particleSystems/particleSystemPropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/postProcesses/defaultRenderingPipelinePropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/scenePropertyGridComponent.tsx
- packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/sprites/spriteManagerPropertyGridComponent.tsx
- packages/dev/inspector/src/components/sceneExplorer/entities/textureTreeItemComponent.tsx
- packages/dev/materials/src/water/waterMaterial.ts
- packages/dev/sharedUiComponents/src/fluent/hoc/propertyLines/dropdownPropertyLine.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/checkbox.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/switch.tsx
- packages/dev/sharedUiComponents/src/fluent/primitives/tooltip.tsx
- packages/dev/sharedUiComponents/src/lines/booleanLineComponent.tsx
- packages/dev/sharedUiComponents/src/lines/textLineComponent.tsx
- packages/public/@babylonjs/inspector-v2/package.json
- packages/public/umd/babylonjs-inspector-v2/readme.md
- packages/tools/tests/test/visualization/ReferenceImages/msdf-projected.png

</details>



This page provides a comprehensive technical description of the Babylon.js Inspector v2 architecture focusing on panes, services, and property grids. It details how the Inspector's modular service and extension system manages scene explorer services, property grid components for various entity types, and legacy Inspector v1 property grids. The explanation spans the implementation, data flow, and key classes and functions involved. Mermaid diagrams illustrate the relationships between natural language concepts and their corresponding code entities.

---

## 1. Inspector v2 Service/Extension Architecture

Inspector v2 is architected as a modular system based on service definitions that produce extensions providing UI panes and functionalities. It relies heavily on dependency injection via service definitions to compose complex features from smaller, focused services (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:1-52]()`).

### Key Concepts

- **`ServiceDefinition`**: A type describing a service that provides some functionality or UI. Services can consume other services as dependencies (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:1-38]()`).
- **Extensions**: Components or features registered dynamically to the Inspector interface.
- **Scene Explorer Services**: Services that provide browsable hierarchical views of scene entities (nodes, GUI controls, materials, etc.).
- **Property Grid Services**: Provide the detailed property grid UI for specific entity types such as meshes and materials (`[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:1-62]()`).

### Data Flow and Composition

- Services are registered with required dependencies (e.g., `NodeExplorerServiceDefinition` consumes `SceneExplorerService`, `SceneContext`, `GizmoService`, and `WatcherService`) (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:49-52]()`).
- When the Inspector initializes or when the scene changes, these services instantiate their view models and register sections or commands with the `SceneExplorerService` (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:64-110]()`).
- Scene explorer services emit hierarchical data representing scene entities, along with observables to handle updates and commands (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:58-137]()`).

### Example: Node Explorer Service

The `NodeExplorerServiceDefinition` provides the "Nodes" section in the Scene Explorer allowing browsing of all `Node`-derived entities (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:49-67]()`). It:

- Uses the current `ISceneContext` to access the current scene (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:52-56]()`).
- Maintains a set of known scene nodes for validation (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:60-110]()`).
- Adds a section via `sceneExplorerService.addSection` providing `getRootEntities`, `getEntityChildren`, and `getEntityDisplayInfo` (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:64-138]()`).

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        direction TB
        NodeExplorer["Node Explorer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        direction TB
        ServiceDef["NodeExplorerServiceDefinition"]
        SceneContext["SceneContextIdentity"]
        SceneExplorer["SceneExplorerServiceIdentity"]
        GizmoService["GizmoServiceIdentity"]
        WatcherService["WatcherServiceIdentity"]
        ObservableNodeMoved["Observable<Node>"]
    end

    NodeExplorer --> ServiceDef
    ServiceDef --> SceneContext
    ServiceDef --> SceneExplorer
    ServiceDef --> GizmoService
    ServiceDef --> WatcherService
    ServiceDef --> ObservableNodeMoved
```
Sources: `[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:1-138]()`

---

## 2. Scene Explorer Services

The Inspector v2 architecture uses various scene explorer services to subdivide scene content into logical sections with browsable hierarchies.

### Examples

- **`NodeExplorerServiceDefinition`**: Browses transform nodes, cameras, lights, and meshes in the scene (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:49-67]()`).
- **`MaterialPropertiesServiceDefinition`**: Explores the scene's materials with specialized UI components (`[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:58-65]()`).
- **`NodePropertiesServiceDefinition`**: Manages property registration across `Node`, `AbstractMesh`, `Mesh`, and `GaussianSplattingMesh` types (`[packages/dev/inspector-v2/src/services/panes/properties/nodePropertiesService.tsx:23-115]()`).

### Implementation Details

Each explorer service:
- Registers sections with `SceneExplorerService` via `.addSection()` or `.addSectionContent()` (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:64](), [packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:62]()`).
- Defines predicate functions to filter entities for the section (`[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:64]()`).
- Provides entity hierarchy data through functions like `getRootEntities` and `getEntityChildren` (`[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:67-111]()`).

Sources: `[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:49-138](), [packages/dev/inspector-v2/src/services/panes/properties/nodePropertiesService.tsx:23-115]()`

---

## 3. Property Grid Components

Property grids render detailed editable views of an entity's properties. They are structured as React components bound to specific types (`[packages/dev/inspector-v2/src/components/properties/nodes/abstractMeshProperties.tsx:44-93]()`, `[packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/meshes/meshPropertyGridComponent.tsx:58-80]()`).

### Inspector v2 Property Grid Component Structure

- React components grouped within the `components/properties` folder (`[packages/dev/inspector-v2/src/components/properties/nodes/abstractMeshProperties.tsx:1-44]()`).
- Use hooks such as `useProperty` to subscribe to entity properties reactively (`[packages/dev/inspector-v2/src/components/properties/nodes/abstractMeshProperties.tsx:47-49]()`).
- Render lines such as `SwitchPropertyLine`, `NumberInputPropertyLine`, and custom bound property lines (`[packages/dev/inspector-v2/src/components/properties/nodes/abstractMeshProperties.tsx:21-26](), [packages/dev/inspector-v2/src/components/properties/nodes/abstractMeshProperties.tsx:79]()`).

Example: `AbstractMeshGeneralProperties` component displays properties like vertex counts, skeleton, material, pickability, and instance source (`[packages/dev/inspector-v2/src/components/properties/nodes/abstractMeshProperties.tsx:44-93]()`).

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        direction TB
        MeshGeneralProps["Abstract Mesh General Properties UI"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        direction TB
        Component["AbstractMeshGeneralProperties"]
        MeshEntity["AbstractMesh"]
        SelectionService["ISelectionService"]
        UseProperty["useProperty hook"]
    end

    MeshGeneralProps --> Component
    Component --> MeshEntity
    Component --> SelectionService
    Component --> UseProperty
```
Sources: `[packages/dev/inspector-v2/src/components/properties/nodes/abstractMeshProperties.tsx:1-94]()`

### Legacy Inspector v1 Property Grids

Babylon.js includes legacy Inspector v1 components located under `packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/` (`[packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/meshes/meshPropertyGridComponent.tsx:1-40]()`).
- Utilizes class-based React components (`[packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/meshes/meshPropertyGridComponent.tsx:58-67]()`).
- Manages imperative state and direct Babylon.js API hooks for mesh visualization toggles (e.g., normals, wireframes over) (`[packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/meshes/meshPropertyGridComponent.tsx:82-155]()`).

Sources: `[packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/meshes/meshPropertyGridComponent.tsx:1-155]()`

---

## 4. Material Properties Service and Components

Inspector v2 defines material properties services to handle a variety of material types:
- `StandardMaterial` (`[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:85-114]()`)
- `PBRBaseMaterial` (`[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:127-140]()`)
- `NodeMaterial`, `MultiMaterial`, and `OpenPBRMaterial` (`[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:6-10]()`)

### Material Properties Service

- Defined as `MaterialPropertiesServiceDefinition` (`[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:58-62]()`).
- Declares content sections via `propertiesService.addSectionContent` (`[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:62-83]()`).
- Listens for property changes via `propertiesService.onPropertyChanged` and marks PBR base materials as dirty (`[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:116-125]()`).

Sources: `[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:1-137]()`

---

## 5. Relationship Summary

| Natural Language Entity | Code Entity / Component | Location |
|------------------------|-------------------------|----------|
| Node Explorer | `NodeExplorerServiceDefinition` | `[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:49]()` |
| Node Properties Service | `NodePropertiesServiceDefinition` | `[packages/dev/inspector-v2/src/services/panes/properties/nodePropertiesService.tsx:23]()` |
| Material Properties Service | `MaterialPropertiesServiceDefinition` | `[packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:58]()` |
| Abstract Mesh Properties UI | `AbstractMeshGeneralProperties` | `[packages/dev/inspector-v2/src/components/properties/nodes/abstractMeshProperties.tsx:44]()` |
| Mesh Property Grid (Legacy) | `MeshPropertyGridComponent` | `[packages/dev/inspector/src/components/actionTabs/tabs/propertyGrids/meshes/meshPropertyGridComponent.tsx:58]()` |

Sources: `[packages/dev/inspector-v2/src/services/panes/scene/nodeExplorerService.tsx:1-138](), [packages/dev/inspector-v2/src/services/panes/properties/materialPropertiesService.tsx:1-137]()`

---

