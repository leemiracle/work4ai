<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 6 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/posthog/__tests__/posthog.test.ts](packages/cli/src/posthog/__tests__/posthog.test.ts)
- [packages/cli/src/posthog/index.ts](packages/cli/src/posthog/index.ts)
- [packages/frontend/@n8n/composables/src/registries/telemetryRegistry.ts](packages/frontend/@n8n/composables/src/registries/telemetryRegistry.ts)
- [packages/frontend/@n8n/composables/src/useTelemetry.test.ts](packages/frontend/@n8n/composables/src/useTelemetry.test.ts)
- [packages/frontend/@n8n/composables/src/useTelemetry.ts](packages/frontend/@n8n/composables/src/useTelemetry.ts)
- [packages/frontend/@n8n/design-system/src/components/N8nBadge/Badge.test.ts](packages/frontend/@n8n/design-system/src/components/N8nBadge/Badge.test.ts)
- [packages/frontend/@n8n/design-system/src/components/N8nBadge/Badge.vue](packages/frontend/@n8n/design-system/src/components/N8nBadge/Badge.vue)
- [packages/frontend/@n8n/design-system/src/components/N8nNodeCreatorNode/NodeCreatorNode.vue](packages/frontend/@n8n/design-system/src/components/N8nNodeCreatorNode/NodeCreatorNode.vue)
- [packages/frontend/@n8n/design-system/src/components/PreviewBadge/PreviewBadge.stories.ts](packages/frontend/@n8n/design-system/src/components/PreviewBadge/PreviewBadge.stories.ts)
- [packages/frontend/@n8n/design-system/src/components/PreviewBadge/PreviewBadge.test.ts](packages/frontend/@n8n/design-system/src/components/PreviewBadge/PreviewBadge.test.ts)
- [packages/frontend/@n8n/design-system/src/components/PreviewBadge/PreviewBadge.vue](packages/frontend/@n8n/design-system/src/components/PreviewBadge/PreviewBadge.vue)
- [packages/frontend/@n8n/design-system/src/types/node-creator-node.ts](packages/frontend/@n8n/design-system/src/types/node-creator-node.ts)
- [packages/frontend/editor-ui/src/Interface.ts](packages/frontend/editor-ui/src/Interface.ts)
- [packages/frontend/editor-ui/src/app/constants/nodeCreator.ts](packages/frontend/editor-ui/src/app/constants/nodeCreator.ts)
- [packages/frontend/editor-ui/src/app/plugins/telemetry.test.ts](packages/frontend/editor-ui/src/app/plugins/telemetry.test.ts)
- [packages/frontend/editor-ui/src/app/plugins/telemetry/index.ts](packages/frontend/editor-ui/src/app/plugins/telemetry/index.ts)
- [packages/frontend/editor-ui/src/app/plugins/telemetry/telemetryRegistration.test.ts](packages/frontend/editor-ui/src/app/plugins/telemetry/telemetryRegistration.test.ts)
- [packages/frontend/editor-ui/src/app/stores/posthog.store.test.ts](packages/frontend/editor-ui/src/app/stores/posthog.store.test.ts)
- [packages/frontend/editor-ui/src/app/stores/posthog.store.ts](packages/frontend/editor-ui/src/app/stores/posthog.store.ts)
- [packages/frontend/editor-ui/src/experiments/inlineAgents/useInlineAgentsExperiment.ts](packages/frontend/editor-ui/src/experiments/inlineAgents/useInlineAgentsExperiment.ts)
- [packages/frontend/editor-ui/src/features/agents/views/SettingsAgentsView.vue](packages/frontend/editor-ui/src/features/agents/views/SettingsAgentsView.vue)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/ItemTypes/CategoryItem.vue](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/ItemTypes/CategoryItem.vue)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/ItemTypes/NodeItem.test.ts](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/ItemTypes/NodeItem.test.ts)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/ItemTypes/NodeItem.vue](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/ItemTypes/NodeItem.vue)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Modes/AgentsMode.test.ts](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Modes/AgentsMode.test.ts)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Modes/NodesMode.test.ts](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Modes/NodesMode.test.ts)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Modes/NodesMode.vue](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Modes/NodesMode.vue)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Renderers/CategorizedItemsRenderer.vue](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Renderers/CategorizedItemsRenderer.vue)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Renderers/ItemsRenderer.test.ts](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Renderers/ItemsRenderer.test.ts)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Renderers/ItemsRenderer.vue](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/Renderers/ItemsRenderer.vue)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/components/SectionHeaderCreditsTag.vue](packages/frontend/editor-ui/src/features/shared/nodeCreator/components/SectionHeaderCreditsTag.vue)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/composables/useViewStacks.ts](packages/frontend/editor-ui/src/features/shared/nodeCreator/composables/useViewStacks.ts)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/nodeCreator.utils.test.ts](packages/frontend/editor-ui/src/features/shared/nodeCreator/nodeCreator.utils.test.ts)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/nodeCreator.utils.ts](packages/frontend/editor-ui/src/features/shared/nodeCreator/nodeCreator.utils.ts)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/views/viewsData.test.ts](packages/frontend/editor-ui/src/features/shared/nodeCreator/views/viewsData.test.ts)
- [packages/frontend/editor-ui/src/features/shared/nodeCreator/views/viewsData.ts](packages/frontend/editor-ui/src/features/shared/nodeCreator/views/viewsData.ts)
- [packages/frontend/editor-ui/src/features/workflows/templates/utils/templateActions.test.ts](packages/frontend/editor-ui/src/features/workflows/templates/utils/templateActions.test.ts)
- [packages/nodes-base/nodes/MessageAnAgent/MessageAnAgent.node.json](packages/nodes-base/nodes/MessageAnAgent/MessageAnAgent.node.json)
- [packages/nodes-base/nodes/MessageAnAgent/MessageAnAgent.node.ts](packages/nodes-base/nodes/MessageAnAgent/MessageAnAgent.node.ts)
- [packages/nodes-base/nodes/MessageAnAgent/__tests__/MessageAnAgent.node.test.ts](packages/nodes-base/nodes/MessageAnAgent/__tests__/MessageAnAgent.node.test.ts)
- [packages/nodes-base/nodes/MessageAnAgent/generateSchemaFromExample.ts](packages/nodes-base/nodes/MessageAnAgent/generateSchemaFromExample.ts)
- [packages/nodes-base/nodes/MessageAnAgent/shared.ts](packages/nodes-base/nodes/MessageAnAgent/shared.ts)
- [packages/nodes-base/nodes/MessageAnAgent/v2/MessageAnAgentV2.node.ts](packages/nodes-base/nodes/MessageAnAgent/v2/MessageAnAgentV2.node.ts)

</details>



## Purpose and scope

This page gives a high-level map of the n8n frontend: its shared UI contracts, Pinia store areas, reusable design-system components, and examples of how frontend features are surfaced. It is a parent page; detailed implementation coverage is in the linked child pages.

Sources: [packages/frontend/editor-ui/src/Interface.ts:75-99]()

---

## Frontend structure at a glance

The editor’s `Interface.ts` centralizes types used across the UI, including workflow and node types, modal state, and selected design-system types. The shared store package names state areas such as `WORKFLOWS`, `NDV`, `CREDENTIALS`, `PUSH`, `PROJECTS`, and `AI_GATEWAY`, providing a useful map of the frontend’s feature boundaries. For details on application setup, routing, API access, and initialization, see [Frontend Architecture and State Management](#6.1).

Sources: [packages/frontend/editor-ui/src/Interface.ts:1-16](), [packages/frontend/editor-ui/src/Interface.ts:75-99]()

### Frontend domains mapped to store identifiers

```mermaid
graph LR
    EditorUI["Editor UI"] --> WorkflowEditing["Workflow editing"]
    EditorUI --> NodeParameters["Node parameters"]
    EditorUI --> Credentials["Credentials"]
    EditorUI --> Collaboration["Collaboration"]
    EditorUI --> AISettings["AI Gateway"]

    WorkflowEditing --> WorkflowsStore["WORKFLOWS"]
    NodeParameters --> NDVStore["NDV"]
    Credentials --> CredentialsStore["CREDENTIALS"]
    Collaboration --> CollaborationStore["COLLABORATION"]
    AISettings --> AIGatewayStore["AI_GATEWAY"]
```

Sources: [packages/frontend/editor-ui/src/Interface.ts:75-99]()

---

## Workflow canvas and node management

The UI’s shared types include `INodeUi`, which extends the workflow node shape with editor-facing properties such as position, color, notes, issues, and draggable state. The store catalog separately identifies workflow documents, node types, node creator state, and collaboration state. Together, these names indicate the boundaries between workflow data, its editor representation, and related UI state. For canvas rendering, editing operations, and collaboration details, see [Workflow Canvas and Node Management](#6.2).

Sources: [packages/frontend/editor-ui/src/Interface.ts:192-205]()

---

## Parameter input and expression editor

The shared UI type module imports workflow parameter and execution types, including `INodeParameters`, `NodeParameterValueType`, and `IRunData`. The store catalog includes `NDV` and `EXECUTION_DATA`, reflecting separate state areas for node details and execution data. For parameter components, expression editing, and NDV internals, see [Parameter Input and Expression Editor](#6.3).

Sources: [packages/frontend/editor-ui/src/Interface.ts:17-45]()

---

## Design system and reusable components

`Interface.ts` imports selected types from `@n8n/design-system` and explicitly re-exports a subset. Its comment explains that this avoids pulling the package’s component exports into the module graph of every file importing from `@/Interface`. In the UI, components use `N8nCard`, `N8nHeading`, `N8nIcon`, and `N8nText` to compose layout views [packages/frontend/editor-ui/src/Interface.ts:75-99](). For component foundations, theming, and Storybook, see [Design System and Reusable Components](#6.4).

Sources: [packages/frontend/editor-ui/src/Interface.ts:75-99]()

---

## Internationalization and localization

Layouts and components obtain text through `useI18n()` and render translated strings via `i18n.baseText(...)` [packages/frontend/editor-ui/src/app/stores/posthog.store.ts:1-10](). This is one example of localization being used in a UI feature. For translation files, Vue i18n integration, and localization conventions, see [Internationalization and Localization](#6.5).

Sources: [packages/frontend/editor-ui/src/app/stores/posthog.store.ts:1-10]()

---

## Workflow lists, headers and publish actions

Available feature stores include workflow lists, project management, and folder catalogs, marking distinct state areas relevant to workflow and project browsing. Interface views illustrate how empty states and card lists can adapt their content to user permissions and available features, including workflow creation and conditional cards. For list views, headers, and publish flows, see [Workflow Lists, Headers and Publish Actions](#6.6).

Sources: [packages/frontend/editor-ui/src/Interface.ts:1-54]()

---

## Credential management UI and AI Gateway

The shared UI types include `CREDENTIAL_EDIT_MODAL_KEY`, and state stores manage `CREDENTIALS` and `AI_GATEWAY` data. These identifiers provide entry points for the credential and AI Gateway interfaces; this page does not describe their implementation. For credential editing, OAuth flows, and AI Gateway settings, see [Credential Management UI and AI Gateway](#6.7).

Sources: [packages/frontend/editor-ui/src/Interface.ts:63-65]()

---

## Telemetry and feature flags

The frontend `usePostHog` Pinia store holds feature flags and payloads, supports local overrides, and exposes helpers such as `getVariant` and `isFeatureEnabled` [packages/frontend/editor-ui/src/app/stores/posthog.store.ts:42-115](). `TelemetryService` provides the frontend telemetry implementation, including identification, event tracking, and page events [packages/frontend/editor-ui/src/app/plugins/telemetry/index.ts:41-83](). The shared interface also declares browser-level analytics and feature-flag globals [packages/frontend/editor-ui/src/Interface.ts:101-163](). For details on feature-flag delivery and telemetry behavior, see [Frontend Architecture and State Management](#6.1).

Sources: [packages/frontend/editor-ui/src/app/stores/posthog.store.ts:42-115](), [packages/frontend/editor-ui/src/Interface.ts:101-163](), [packages/frontend/editor-ui/src/app/plugins/telemetry/index.ts:41-83]()

---

## UI concepts mapped to code entities

This diagram connects user-facing concepts to names visible in the codebase. It is a navigation aid, not a full dependency graph.

Sources: [packages/frontend/editor-ui/src/Interface.ts:75-99](), [packages/frontend/editor-ui/src/Interface.ts:192-205]()

### UI features and code identifiers

```mermaid
graph LR
    Canvas["Workflow canvas"] --> NodeUi["INodeUi"]
    Parameters["Parameter editing"] --> NodeParameters["INodeParameters"]
    Parameters --> NDV["NDV"]
    SharedComponents["Reusable components"] --> DesignSystem["N8nCard"]
    SharedComponents --> DesignSystemHeading["N8nHeading"]
    Localization["Localized text"] --> UseI18n["useI18n"]
    Localization --> BaseText["i18n.baseText"]
    WorkflowEmptyState["Workflow empty state"] --> EmptyStateLayout["EmptyStateLayout.vue"]
```

Sources: [packages/frontend/editor-ui/src/Interface.ts:17-45](), [packages/frontend/editor-ui/src/Interface.ts:192-205]()

---

## Child pages

The child pages cover implementation details for each frontend area. The store identifiers and UI contracts referenced above provide starting points for navigating those topics.

Sources: [packages/frontend/editor-ui/src/Interface.ts:1-99]()

| Child page | Focus |
|---|---|
| [Frontend Architecture and State Management](#6.1) | Vue 3 and Vite setup, Pinia stores, API client, push connections, router, frontend modules, and initialization. |
| [Workflow Canvas and Node Management](#6.2) | Canvas, node editing, connections, node groups, collaboration, and node creation. |
| [Parameter Input and Expression Editor](#6.3) | Parameter components, expression editing, resource locators, run data, and the NDV panel. |
| [Design System and Reusable Components](#6.4) | `@n8n/design-system`, component libraries, theming, reusable components, and Storybook. |
| [Internationalization and Localization](#6.5) | Translation files, Vue i18n, pluralization, interpolation, and `@n8n/i18n`. |
| [Workflow Lists, Headers and Publish Actions](#6.6) | Workflow and project views, headers, publish actions, review dialogs, and empty states. |
| [Credential Management UI and AI Gateway](#6.7) | Credential editing and selection, OAuth flows, and AI Gateway settings. |

Sources: [packages/frontend/editor-ui/src/Interface.ts:1-99]()

---

