<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · extra page Node Composer & Parameter Controls · fetched 2026-11-12 -->

# Node Composer & Parameter Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CODEX-REPORT.md
- docs/audit/2026-09-30-vendor-transport-and-ui-toast-structure-review.md
- docs/engineering/concept-owners/generation.parameter-alias-dedupe.json
- docs/engineering/direction-check-2026-10-11-model-catalog-lifecycle.md
- docs/fixes/2026-09-06-vendor-preference-picker.root-cause.json
- docs/fixes/2026-09-09-credential-validate-before-save.root-cause.json
- docs/fixes/2026-09-09-model-vendor-preference.root-cause.json
- docs/fixes/2026-09-09-provider-explicit-recovery.root-cause.json
- docs/fixes/2026-09-09-quote-bound-spend.root-cause.json
- docs/fixes/2026-09-09-storyboard-visible-action.root-cause.json
- docs/fixes/2026-09-11-shot-pricing-single-rule.root-cause.json
- docs/fixes/2026-09-22-vendor-landing-one-owner.root-cause.json
- docs/fixes/2026-09-29-failure-belongs-to-the-dispatched-attempt.root-cause.json
- docs/fixes/2026-09-29-failure-reason-from-upstream-evidence.root-cause.json
- docs/fixes/2026-09-29-generated-media-decode-verdict.root-cause.json
- docs/fixes/2026-09-29-toast-identity-withdrawal-and-window-fit.root-cause.json
- docs/fixes/2026-10-08-spend-walks-size-visibility.root-cause.json
- docs/plan/2026-09-09-spend-guard-credentials.md
- docs/plan/2026-09-30-generation-failure-truth.md
- docs/plan/2026-10-05-param-alias-direction-check.md
- docs/plan/spend-guard-evidence/credential-envelope-green.log
- docs/plan/spend-guard-evidence/credential-envelope-red.log
- docs/qa/2026-09-06-vendor-order-design-lab.md
- docs/research/2026-09-30-generation-failure-truth/prior-art.md
- electron/parity/vendorLandingParity.test.ts
- electron/shared/contracts/vendorPreference.ts
- src/config/modelBoxPreference.test.ts
- src/config/modelBoxPreference.ts
- src/config/modelCatalogCache.ts
- src/config/modelCatalogStatus.test.ts
- src/config/modelCatalogStatus.ts
- src/config/modelIdentity.test.ts
- src/config/modelIdentity.ts
- src/config/modelOptionMappers.test.ts
- src/config/modelOptionMappers.ts
- src/config/modelOptionResolvers.ts
- src/config/models.ts
- src/config/useModelOptions.ts
- src/design/NomiSegmented.tsx
- src/design/NomiSelect.tsx
- src/ui/toast.test.ts
- src/ui/toast.tsx
- src/ui/toastOccurrence.test.ts
- src/ui/toastPolicy.test.ts
- src/utils/showInfoToast.test.ts
- src/utils/showInfoToast.ts
- src/utils/showUndoToast.ts
- src/workbench/adoption/adoptionReceipt.test.ts
- src/workbench/adoption/adoptionReceipt.ts
- src/workbench/api/modelBoxPreferenceApi.ts
- src/workbench/common/BulkModelPicker.tsx
- src/workbench/common/modelSelectStructure.test.ts
- src/workbench/common/useDedupedModelSelect.test.ts
- src/workbench/common/useDedupedModelSelect.ts
- src/workbench/common/useModelBoxPreference.ts
- src/workbench/generationCanvas/adapters/modelOptionsAdapter.test.ts
- src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts
- src/workbench/generationCanvas/nodes/InlineParameterBar.test.ts
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx
- src/workbench/generationCanvas/nodes/NodeParameterControls.tsx
- src/workbench/generationCanvas/nodes/controls/ParameterControlBody.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.test.ts
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/workbench/generationCanvas/nodes/nodeRecoveryNotice.test.ts
- src/workbench/generationCanvas/nodes/nodeRecoveryNotice.ts
- src/workbench/generationCanvas/nodes/parameterOptionPresentation.test.ts
- src/workbench/generationCanvas/nodes/parameterOptionPresentation.ts
- src/workbench/generationCanvas/nodes/primaryParameterChips.test.ts
- src/workbench/generationCanvas/nodes/primaryParameterChips.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.test.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts
- src/workbench/generationCanvas/spend/planCostEstimate.test.ts
- src/workbench/generationCanvas/spend/planCostEstimate.ts
- src/workbench/observability/legacyEvidence.test.ts
- tests/experience-laws/parameterReachability.mjs
- tests/experience-laws/parameterReachability.test.mjs
- tests/experience-laws/reachabilityLedger.json
- tests/ux/failure-toast-layout.e2e.mjs
- tests/ux/fixtures/failure-toast-layout/main.tsx
- tests/ux/full-walk/playbooks/pb07-failure-kinds.walk.mjs
- tests/ux/full-walk/vendorClaims.test.mjs
- tests/ux/vendor-preference-order.walk.mjs

</details>



This page details the implementation of the Node Composer, Node Parameter Controls, and the Inline Parameter Bar within the Nomi generation canvas. It covers how these components host and render node-specific parameters, manage parameter aliasing, display primary parameter chips, and adhere to the parameter reachability law.

## NodeGenerationComposer Hosts

The `NodeGenerationComposer` [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:124-128]() is a floating UI component that appears below generation nodes on the canvas. It consolidates references, prompts, parameters, and generation controls. The composer can be hosted in three distinct contexts, each with specific rendering behaviors defined by the `NodeComposerHost` type [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:97]():

*   **`canvas`**: The default host, where the composer floats on the canvas below the node. It features absolute positioning, shadows, and a circular "generate" button.
*   **`panel`**: Used within the Agent panel's intervention slot. In this mode, the composer sheds its own casing (no positioning, borders, or shadows) and delegates the "generate" action to the panel's footer. Certain elements like prompt optimization tools and "more" options are hidden in this context [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:83-89]().
*   **`inline`**: Renders the composer in a standard content flow, identical to the `canvas` host in terms of layout and controls, but without React Flow integration or scaling. This is used for detailed views outside the main canvas.

The `composerMaxHeight` function [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:116-118]() dynamically determines the maximum height of the composer based on the node's kind, ensuring content-driven sizing. Text nodes use a specialized `TextNodeComposer` [src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx:124-128]() for their processing frame, distinct from the `GenericNodeGenerationComposer` used by other generation nodes.

Sources:
- src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx

## NodeParameterControls

The `NodeParameterControls` component [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:123-130]() is responsible for rendering and managing the parameters associated with a generation node. It handles:

*   **Model Selection**: Displays available model options and allows users to select a model for the node [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:10-13](). The `useNodeModelAutoSelect` hook [src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts:65-75]() manages automatic model selection, vendor synchronization, and recovery from disconnected vendors.
*   **Parameter Display**: Renders dynamic controls based on the selected model's archetype and catalog configuration [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:86-86]().
*   **Reference Slots**: Manages image and video reference slots, allowing users to connect assets to parameters [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:17-19](). The `buildImageUrlSlots` function [src/workbench/generationCanvas/nodes/controls/parameterControlModel.test.ts:88-125]() is used to derive image URL slots, especially for ComfyUI workflows.
*   **Archetype Modes and Variants**: Handles switching between different archetype modes and variants, which can change the available parameters and their default values [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:50-60]().
*   **Conditional Parameters**: Applies conditional logic to parameters, such as `normalizeConditionalParameters` [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:2-2]() for video capabilities.
*   **Parameter Layout**: The `parameterLayout` prop [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:104-108]() dictates how parameters are presented, either as a summary pill or individual chips, which is then passed to `InlineParameterBar`.

The component interacts with the `generationCanvasStore` [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:27-27]() for node updates and uses `useNodeWriteAccess` [src/workbench/generationCanvas/nodes/NodeParameterControls.tsx:28-28]() to manage write operations to the node.

### Parameter Control Model Aliasing

The `parameterControlModel.ts` file [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts]() defines the pure model logic for node parameter controls, separating data shaping from React rendering. It parses catalog and archetype metadata into renderable controls and reference slot descriptions.

Key aliases are defined for common parameter roles [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:113-122]():

*   `ASPECT_RATIO_ALIASES`: `aspect_ratio`, `aspectRatio`, `aspect`, `size`, `imageSize`, `videoSize`, `ratio`, `video_size`, `image_size`
*   `DURATION_ALIASES`: `durationSeconds`, `videoDuration`, `duration`, `video_duration`, `length`, `clip_length`
*   `RESOLUTION_ALIASES`: `resolution`, `videoResolution`, `video_resolution`, `output_resolution`, `outputResolution`, `resolution_type`, `mode`, `upscale_factor`
*   `FORMAT_ALIASES`: `output_format`, `outputFormat`, `format`, `image_format`

These aliases are used to build a `PARAMETER_CONTROL_BINDING_KEYS` map [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:133-138]() and to derive the `ParameterRole` [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:150-156]() for a given control, ensuring consistent semantic interpretation across different model definitions. The `parameterControlRole` function [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:170-171]() determines the semantic role of a control.

Sources:
- src/workbench/generationCanvas/nodes/NodeParameterControls.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.test.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts

## InlineParameterBar

The `InlineParameterBar` component [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:58-141]() is a versatile component for displaying and interacting with node parameters. It supports two primary layouts for parameters, controlled by the `parameterLayout` prop [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:55-55]():

*   **`summary` (Default for Canvas Nodes)**: Displays a single summary pill that reports the current configuration (e.g., "16:9 · 5s"). Clicking this pill opens a unified panel containing all parameters. This layout is used for canvas nodes [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:47-49]().
*   **`chips` (For Payment Confirmation Cards)**: Each primary parameter is presented as an individual dropdown chip, allowing for direct interaction without opening a separate panel. This layout is used in payment confirmation cards within the Agent panel [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:50-52]().

The component also handles:

*   **Model Selection**: Provides a dropdown for selecting models, with options for hiding the model picker and displaying model catalog status [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:58-60](). The `useDedupedModelSelect` hook [src/workbench/common/useDedupedModelSelect.ts:1-3]() is used to manage the deduplicated model selection logic, presenting models in a user-friendly way by grouping providers and indicating model health.
*   **Variant Selection**: If a model has variants, a separate dropdown for variant selection is displayed [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:70-73]().
*   **Panel Mode**: Determines how the parameter panel is rendered (`portal` or `inline`) [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:101-101]().
*   **Primary Parameter Chips**: The `splitPrimaryParameterControls` function [src/workbench/generationCanvas/nodes/primaryParameterChips.ts]() determines which parameters are considered "primary" and should be displayed as individual chips in the `chips` layout. This decision is derived from the model's archetype. Parameters not designated as primary are grouped under a "gear" icon.

### Primary Parameter Chips

The concept of "primary parameter chips" is central to the `chips` layout of the `InlineParameterBar`. These are parameters that are deemed important enough to be exposed directly as interactive chips, rather than being hidden within a panel. The logic for identifying primary parameters is encapsulated in `primaryParameterChips.ts` [src/workbench/generationCanvas/nodes/primaryParameterChips.ts]().

The `parameterChipLabel` [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:21-21]() and `parameterChipValue` [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:23-23]() functions are used to format the display of these chips. The `overflowParameterControls` function [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:20-20]() handles parameters that are not primary, typically grouping them under a "gear" icon.

Sources:
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/InlineParameterBar.test.ts
- src/workbench/generationCanvas/nodes/primaryParameterChips.ts
- src/workbench/common/useDedupedModelSelect.ts
- src/workbench/common/useDedupedModelSelect.test.ts

## Parameter Reachability Law

The "Parameter Reachability Law" is an experience law that dictates how parameters should be presented and accessible to the user. It emphasizes that users should not have to navigate through multiple layers to find and adjust common parameters.

This law is reflected in the design of the `InlineParameterBar`'s `chips` layout, where primary parameters are directly exposed as interactive chips, minimizing clicks for critical adjustments [src/workbench/generationCanvas/nodes/InlineParameterBar.tsx:50-52](). The `parameterControlRole` function [src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts:170-171]() plays a role in identifying these primary parameters by assigning semantic roles.

The law also influences the design of the `NomiSelect` component [src/design/NomiSelect.tsx:29-29], which is used for model and parameter selection. It ensures that important information like model names and variants are not truncated or hidden, and that actions like "hide model" are accessible where the user expects them [src/design/NomiSelect.tsx:90-102]().

The `parameterReachability.mjs` [tests/experience-laws/parameterReachability.mjs]() and `parameterReachability.test.mjs` [tests/experience-laws/parameterReachability.test.mjs]() files likely contain automated tests to ensure adherence to this experience law, verifying that parameters are displayed and accessible as intended.

Sources:
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/design/NomiSelect.tsx
- tests/experience-laws/parameterReachability.mjs
- tests/experience-laws/parameterReachability.test.mjs

## Component Interaction Diagram

```mermaid
graph TD
    subgraph "Generation Canvas"
        NodeGenerationComposer["NodeGenerationComposer (src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx)"]
        NodeParameterControls["NodeParameterControls (src/workbench/generationCanvas/nodes/NodeParameterControls.tsx)"]
        InlineParameterBar["InlineParameterBar (src/workbench/generationCanvas/nodes/InlineParameterBar.tsx)"]
        PromptEditor["PromptEditor (src/workbench/assets/PromptEditor.tsx)"]
        NodePromptToolCluster["NodePromptToolCluster (src/workbench/generationCanvas/nodes/NodePromptToolCluster.tsx)"]
        NodePromptOptimizer["NodePromptOptimizer (src/workbench/generationCanvas/nodes/NodePromptOptimizer.tsx)"]
        NodePromptTranslator["NodePromptTranslator (src/workbench/generationCanvas/nodes/NodePromptTranslator.tsx)"]
    end

    subgraph "Parameter Control Logic"
        ParameterControlModel["parameterControlModel (src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts)"]
        PrimaryParameterChips["primaryParameterChips (src/workbench/generationCanvas/nodes/primaryParameterChips.ts)"]
        ArchetypeMeta["archetypeMeta (src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts)"]
        ModelOptionsAdapter["modelOptionsAdapter (src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts)"]
        UseNodeModelAutoSelect["useNodeModelAutoSelect (src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts)"]
    end

    subgraph "Shared UI Components"
        NomiSelect["NomiSelect (src/design/NomiSelect.tsx)"]
        WorkbenchIconButton["WorkbenchIconButton (src/design/actions.tsx)"]
        NomiLoadingMark["NomiLoadingMark (src/design/NomiLoadingMark.tsx)"]
        NotificationPolicy["notificationPolicy (src/ui/notificationPolicy.ts)"]
        ToastStore["useToastStore (src/ui/toast.tsx)"]
    end

    NodeGenerationComposer --> NodeParameterControls
    NodeGenerationComposer --> PromptEditor
    NodeGenerationComposer --> NodePromptToolCluster
    NodeGenerationComposer --> NodePromptOptimizer
    NodeGenerationComposer --> NodePromptTranslator
    NodeGenerationComposer --> NotificationPolicy

    NodeParameterControls --> InlineParameterBar
    NodeParameterControls --> ParameterControlModel
    NodeParameterControls --> ArchetypeMeta
    NodeParameterControls --> ModelOptionsAdapter
    NodeParameterControls --> UseNodeModelAutoSelect
    NodeParameterControls --> NomiSelect
    NodeParameterControls --> NotificationPolicy
    NodeParameterControls --> ToastStore

    InlineParameterBar --> ParameterControlModel
    InlineParameterBar --> PrimaryParameterChips
    InlineParameterBar --> NomiSelect
    InlineParameterBar --> WorkbenchIconButton
    InlineParameterBar --> UseNodeModelAutoSelect

    ParameterControlModel --> PrimaryParameterChips
    ParameterControlModel --> ArchetypeMeta
    ParameterControlModel --> ModelOptionsAdapter

    UseNodeModelAutoSelect --> ModelOptionsAdapter
    UseNodeModelAutoSelect --> ArchetypeMeta
    UseNodeModelAutoSelect --> ToastStore

    NomiSelect --> WorkbenchIconButton
    NomiSelect --> NotificationPolicy

    style NodeGenerationComposer fill:#f9f,stroke:#333,stroke-width:2px
    style NodeParameterControls fill:#bbf,stroke:#333,stroke-width:2px
    style InlineParameterBar fill:#ccf,stroke:#333,stroke-width:2px
    style ParameterControlModel fill:#ffc,stroke:#333,stroke-width:2px
    style PrimaryParameterChips fill:#ffc,stroke:#333,stroke-width:2px
    style ArchetypeMeta fill:#ffc,stroke:#333,stroke-width:2px
    style ModelOptionsAdapter fill:#ffc,stroke:#333,stroke-width:2px
    style UseNodeModelAutoSelect fill:#ffc,stroke:#333,stroke-width:2px
    style NomiSelect fill:#cfc,stroke:#333,stroke-width:2px
```

Sources:
- src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx
- src/workbench/generationCanvas/nodes/NodeParameterControls.tsx
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/workbench/generationCanvas/nodes/primaryParameterChips.ts
- src/workbench/generationCanvas/nodes/controls/archetypeMeta.ts
- src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts
- src/design/NomiSelect.tsx
- src/design/actions.tsx
- src/design/NomiLoadingMark.tsx
- src/ui/notificationPolicy.ts
- src/ui/toast.tsx
- src/workbench/assets/PromptEditor.tsx
- src/workbench/generationCanvas/nodes/NodePromptToolCluster.tsx
- src/workbench/generationCanvas/nodes/NodePromptOptimizer.tsx
- src/workbench/generationCanvas/nodes/NodePromptTranslator.tsx

## Parameter Control Data Flow

```mermaid
graph TD
    A[User Interaction on Node] --> B{NodeGenerationComposer (src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx)}
    B -- "Node Data (GenerationCanvasNode)" --> C[NodeParameterControls (src/workbench/generationCanvas/nodes/NodeParameterControls.tsx)]
    C -- "Model Options, Rendered Controls, Meta" --> D[InlineParameterBar (src/workbench/generationCanvas/nodes/InlineParameterBar.tsx)]

    D -- "Parameter Layout ('summary' or 'chips')" --> D_Layout{InlineParameterBar Layout Logic}
    D_Layout -- "If 'summary'" --> D_Summary[Summary Pill (e.g., "16:9 · 5s")]
    D_Layout -- "If 'chips'" --> D_Chips[Primary Parameter Chips (e.g., "16:9", "5s")]

    C -- "Model Selection Change" --> E[useNodeModelAutoSelect (src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts)]
    E -- "Update Node Meta" --> F[generationCanvasStore (src/workbench/generationCanvas/store/generationCanvasStore.ts)]
    F -- "Node Updates" --> C

    C -- "Parameter Value Change" --> G[ParameterControlModel (src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts)]
    G -- "Parse Input, Apply Patches" --> F

    C -- "Reference Slot Updates" --> H[parameterReferenceSlots (src/workbench/generationCanvas/model/parameterReferenceSlots.ts)]
    H -- "Update Node Meta" --> F

    I[Model Catalog (electron/shared/modelArchetypes.ts)] --> J[ModelOptionsAdapter (src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts)]
    J -- "ModelOption[]" --> C
    J -- "Archetype Data" --> C

    K[User Feedback / Errors] --> L[NotificationPolicy (src/ui/notificationPolicy.ts)]
    L --> M[useToastStore (src/ui/toast.tsx)]

    D_Summary -- "Click to Open Panel" --> D_Panel[Parameter Panel (ParameterControlBody.tsx)]
    D_Chips -- "Click Chip to Open Dropdown" --> D_Dropdown[Parameter Dropdown (NomiSelect.tsx)]

    D_Panel --> G
    D_Dropdown --> G

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ffc,stroke:#333,stroke-width:2px
    style F fill:#eef,stroke:#333,stroke-width:2px
    style G fill:#ffc,stroke:#333,stroke-width:2px
    style H fill:#ffc,stroke:#333,stroke-width:2px
    style I fill:#ddf,stroke:#333,stroke-width:2px
    style J fill:#ffc,stroke:#333,stroke-width:2px
    style K fill:#fcc,stroke:#333,stroke-width:2px
    style L fill:#fcc,stroke:#333,stroke-width:2px
    style M fill:#fcc,stroke:#333,stroke-width:2px
    style D_Summary fill:#eee,stroke:#333,stroke-width:1px
    style D_Chips fill:#eee,stroke:#333,stroke-width:1px
    style D_Panel fill:#eee,stroke:#333,stroke-width:1px
    style D_Dropdown fill:#eee,stroke:#333,stroke-width:1px
```

Sources:
- src/workbench/generationCanvas/nodes/NodeGenerationComposer.tsx
- src/workbench/generationCanvas/nodes/NodeParameterControls.tsx
- src/workbench/generationCanvas/nodes/InlineParameterBar.tsx
- src/workbench/generationCanvas/nodes/controls/parameterControlModel.ts
- src/workbench/generationCanvas/nodes/useNodeModelAutoSelect.ts
- src/workbench/generationCanvas/store/generationCanvasStore.ts
- src/workbench/generationCanvas/model/parameterReferenceSlots.ts
- electron/shared/modelArchetypes.ts
- src/workbench/generationCanvas/adapters/modelOptionsAdapter.ts
- src/ui/notificationPolicy.ts
- src/ui/toast.tsx
- src/workbench/generationCanvas/nodes/controls/ParameterControlBody.tsx
- src/design/NomiSelect.tsx

---

