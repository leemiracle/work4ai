<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · extra page UI v2 Pages and Components · fetched 2026-11-19 -->

# UI v2 Pages and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-v2/public/marketing-banner-bg-dark.svg](ui-v2/public/marketing-banner-bg-dark.svg)
- [ui-v2/public/marketing-banner-bg-light.svg](ui-v2/public/marketing-banner-bg-light.svg)
- [ui-v2/src/api/admin/admin.test.ts](ui-v2/src/api/admin/admin.test.ts)
- [ui-v2/src/api/admin/admin.ts](ui-v2/src/api/admin/admin.ts)
- [ui-v2/src/api/admin/index.ts](ui-v2/src/api/admin/index.ts)
- [ui-v2/src/api/block-documents/block-documents.test.ts](ui-v2/src/api/block-documents/block-documents.test.ts)
- [ui-v2/src/api/block-documents/block-documents.ts](ui-v2/src/api/block-documents/block-documents.ts)
- [ui-v2/src/api/block-documents/index.ts](ui-v2/src/api/block-documents/index.ts)
- [ui-v2/src/api/flow-runs/constants.ts](ui-v2/src/api/flow-runs/constants.ts)
- [ui-v2/src/api/flow-runs/state-utilities.test.ts](ui-v2/src/api/flow-runs/state-utilities.test.ts)
- [ui-v2/src/api/flow-runs/state-utilities.ts](ui-v2/src/api/flow-runs/state-utilities.ts)
- [ui-v2/src/api/task-runs/index.ts](ui-v2/src/api/task-runs/index.ts)
- [ui-v2/src/api/task-runs/task-runs.test.ts](ui-v2/src/api/task-runs/task-runs.test.ts)
- [ui-v2/src/components/artifacts/artifact/detail-image.tsx](ui-v2/src/components/artifacts/artifact/detail-image.tsx)
- [ui-v2/src/components/artifacts/artifact/detail-markdown.test.tsx](ui-v2/src/components/artifacts/artifact/detail-markdown.test.tsx)
- [ui-v2/src/components/artifacts/artifact/detail-markdown.tsx](ui-v2/src/components/artifacts/artifact/detail-markdown.tsx)
- [ui-v2/src/components/artifacts/key/artifacts-key-header.tsx](ui-v2/src/components/artifacts/key/artifacts-key-header.tsx)
- [ui-v2/src/components/artifacts/key/timeline/timelineCard.tsx](ui-v2/src/components/artifacts/key/timeline/timelineCard.tsx)
- [ui-v2/src/components/artifacts/key/timeline/timelineContainer.tsx](ui-v2/src/components/artifacts/key/timeline/timelineContainer.tsx)
- [ui-v2/src/components/artifacts/key/timeline/timelineRow.tsx](ui-v2/src/components/artifacts/key/timeline/timelineRow.tsx)
- [ui-v2/src/components/automations/automations-create-header/index.ts](ui-v2/src/components/automations/automations-create-header/index.ts)
- [ui-v2/src/components/automations/automations-wizard/index.ts](ui-v2/src/components/automations/automations-wizard/index.ts)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/state-multi-select.test.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/state-multi-select.test.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.stories.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.stories.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.test.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.test.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.tsx](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-json-input.tsx)
- [ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-step-utils.ts](ui-v2/src/components/automations/automations-wizard/trigger-step/trigger-step-utils.ts)
- [ui-v2/src/components/automations/trigger-details/trigger-details-work-queue-status.stories.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-work-queue-status.stories.tsx)
- [ui-v2/src/components/automations/trigger-details/trigger-details-work-queue-status.test.tsx](ui-v2/src/components/automations/trigger-details/trigger-details-work-queue-status.test.tsx)
- [ui-v2/src/components/blocks/block-type-details.tsx](ui-v2/src/components/blocks/block-type-details.tsx)
- [ui-v2/src/components/blocks/block-type-page/block-type-page.tsx](ui-v2/src/components/blocks/block-type-page/block-type-page.tsx)
- [ui-v2/src/components/blocks/block-types-multi-select/block-types-multi-select.stories.tsx](ui-v2/src/components/blocks/block-types-multi-select/block-types-multi-select.stories.tsx)
- [ui-v2/src/components/blocks/block-types-multi-select/block-types-multi-select.tsx](ui-v2/src/components/blocks/block-types-multi-select/block-types-multi-select.tsx)
- [ui-v2/src/components/blocks/block-types-multi-select/index.ts](ui-v2/src/components/blocks/block-types-multi-select/index.ts)
- [ui-v2/src/components/blocks/blocks-catalog-page/block-type-card.tsx](ui-v2/src/components/blocks/blocks-catalog-page/block-type-card.tsx)
- [ui-v2/src/components/blocks/blocks-page.tsx](ui-v2/src/components/blocks/blocks-page.tsx)
- [ui-v2/src/components/blocks/default-result-storage-card.stories.tsx](ui-v2/src/components/blocks/default-result-storage-card.stories.tsx)
- [ui-v2/src/components/blocks/default-result-storage-card.test.tsx](ui-v2/src/components/blocks/default-result-storage-card.test.tsx)
- [ui-v2/src/components/blocks/default-result-storage-card.tsx](ui-v2/src/components/blocks/default-result-storage-card.tsx)
- [ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/index.ts](ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/index.ts)
- [ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.stories.tsx](ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.stories.tsx)
- [ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.test.tsx](ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.test.tsx)
- [ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.tsx](ui-v2/src/components/concurrency/task-run-concurrency-limits/task-run-concurrency-limit-active-task-runs/task-run-concurrency-limit-active-task-runs.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-run-state-type-empty.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-run-state-type-empty.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion-content.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion-content.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion-header.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion-header.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion.stories.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion.stories.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion.test.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/flow-runs-accordion.test.tsx)
- [ui-v2/src/components/dashboard/flow-runs-accordion/index.tsx](ui-v2/src/components/dashboard/flow-runs-accordion/index.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.stories.tsx](ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.stories.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.test.tsx](ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.test.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.tsx](ui-v2/src/components/dashboard/flow-runs-card/flow-runs-state-tabs.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/index.test.tsx](ui-v2/src/components/dashboard/flow-runs-card/index.test.tsx)
- [ui-v2/src/components/dashboard/flow-runs-card/index.tsx](ui-v2/src/components/dashboard/flow-runs-card/index.tsx)
- [ui-v2/src/components/dashboard/index.ts](ui-v2/src/components/dashboard/index.ts)
- [ui-v2/src/components/dashboard/marketing-banner/index.ts](ui-v2/src/components/dashboard/marketing-banner/index.ts)
- [ui-v2/src/components/dashboard/marketing-banner/marketing-banner.stories.tsx](ui-v2/src/components/dashboard/marketing-banner/marketing-banner.stories.tsx)
- [ui-v2/src/components/dashboard/marketing-banner/marketing-banner.test.tsx](ui-v2/src/components/dashboard/marketing-banner/marketing-banner.test.tsx)
- [ui-v2/src/components/dashboard/marketing-banner/marketing-banner.tsx](ui-v2/src/components/dashboard/marketing-banner/marketing-banner.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/index.test.tsx](ui-v2/src/components/dashboard/task-runs-card/index.test.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/index.tsx](ui-v2/src/components/dashboard/task-runs-card/index.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/task-runs-stats.test.tsx](ui-v2/src/components/dashboard/task-runs-card/task-runs-stats.test.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/task-runs-stats.tsx](ui-v2/src/components/dashboard/task-runs-card/task-runs-stats.tsx)
- [ui-v2/src/components/dashboard/task-runs-card/task-runs-trends.tsx](ui-v2/src/components/dashboard/task-runs-card/task-runs-trends.tsx)
- [ui-v2/src/components/deployments/create-flow-run-form/create-flow-run-form.tsx](ui-v2/src/components/deployments/create-flow-run-form/create-flow-run-form.tsx)
- [ui-v2/src/components/deployments/create-flow-run-form/use-create-flow-run-form.test.tsx](ui-v2/src/components/deployments/create-flow-run-form/use-create-flow-run-form.test.tsx)
- [ui-v2/src/components/deployments/create-flow-run-form/use-create-flow-run-form.tsx](ui-v2/src/components/deployments/create-flow-run-form/use-create-flow-run-form.tsx)
- [ui-v2/src/components/deployments/custom-run-page.tsx](ui-v2/src/components/deployments/custom-run-page.tsx)
- [ui-v2/src/components/deployments/deployment-description.stories.tsx](ui-v2/src/components/deployments/deployment-description.stories.tsx)
- [ui-v2/src/components/deployments/deployment-description.test.tsx](ui-v2/src/components/deployments/deployment-description.test.tsx)
- [ui-v2/src/components/deployments/deployment-description.tsx](ui-v2/src/components/deployments/deployment-description.tsx)
- [ui-v2/src/components/deployments/deployment-details-page.tsx](ui-v2/src/components/deployments/deployment-details-page.tsx)
- [ui-v2/src/components/deployments/deployment-details-runs-tab.tsx](ui-v2/src/components/deployments/deployment-details-runs-tab.tsx)
- [ui-v2/src/components/deployments/deployment-details-tabs.tsx](ui-v2/src/components/deployments/deployment-details-tabs.tsx)
- [ui-v2/src/components/deployments/deployment-details-upcoming-tab.tsx](ui-v2/src/components/deployments/deployment-details-upcoming-tab.tsx)
- [ui-v2/src/components/deployments/deployment-triggers.tsx](ui-v2/src/components/deployments/deployment-triggers.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/activity-chart.test.tsx](ui-v2/src/components/flow-runs/activity-chart/activity-chart.test.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/activity-chart.tsx](ui-v2/src/components/flow-runs/activity-chart/activity-chart.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/flowRunCell.test.tsx](ui-v2/src/components/flow-runs/activity-chart/flowRunCell.test.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/flowRunCell.tsx](ui-v2/src/components/flow-runs/activity-chart/flowRunCell.tsx)
- [ui-v2/src/components/flow-runs/activity-chart/popover.tsx](ui-v2/src/components/flow-runs/activity-chart/popover.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-details-page.stories.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-details-page.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-details-page.test.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-details-page.test.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.stories.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.test.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.test.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/flow-run-header.tsx)
- [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx](ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx)
- [ui-v2/src/components/flow-runs/flow-run-graph/consts.test.ts](ui-v2/src/components/flow-runs/flow-run-graph/consts.test.ts)
- [ui-v2/src/components/flow-runs/flow-run-graph/consts.ts](ui-v2/src/components/flow-runs/flow-run-graph/consts.ts)
- [ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.stories.tsx](ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.test.tsx](ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.test.tsx)
- [ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.tsx](ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph-events-popover.tsx)
- [ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph.tsx](ui-v2/src/components/flow-runs/flow-run-graph/flow-run-graph.tsx)
- [ui-v2/src/components/flow-runs/flow-run-not-found.tsx](ui-v2/src/components/flow-runs/flow-run-not-found.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filter.test.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filter.test.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filter.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filter.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filters.constants.ts](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-filters/state-filters.constants.ts)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-list.stories.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-list.stories.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-list.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-list.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-pagination.tsx](ui-v2/src/components/flow-runs/flow-runs-list/flow-runs-pagination.tsx)
- [ui-v2/src/components/flow-runs/flow-runs-list/index.ts](ui-v2/src/components/flow-runs/flow-runs-list/index.ts)
- [ui-v2/src/components/flows/detail/deployment-columns.tsx](ui-v2/src/components/flows/detail/deployment-columns.tsx)
- [ui-v2/src/components/flows/detail/flow-deployments-tab.tsx](ui-v2/src/components/flows/detail/flow-deployments-tab.tsx)
- [ui-v2/src/components/flows/detail/index.tsx](ui-v2/src/components/flows/detail/index.tsx)
- [ui-v2/src/components/flows/detail/mini-deployment-activity.tsx](ui-v2/src/components/flows/detail/mini-deployment-activity.tsx)
- [ui-v2/src/components/flows/detail/runs-columns.tsx](ui-v2/src/components/flows/detail/runs-columns.tsx)
- [ui-v2/src/components/flows/flow-link.tsx](ui-v2/src/components/flows/flow-link.tsx)
- [ui-v2/src/components/runs/runs-page.stories.tsx](ui-v2/src/components/runs/runs-page.stories.tsx)
- [ui-v2/src/components/runs/runs-page.test.tsx](ui-v2/src/components/runs/runs-page.test.tsx)
- [ui-v2/src/components/runs/runs-page.tsx](ui-v2/src/components/runs/runs-page.tsx)
- [ui-v2/src/components/runs/save-filter-dialog.test.tsx](ui-v2/src/components/runs/save-filter-dialog.test.tsx)
- [ui-v2/src/components/runs/save-filter-dialog.tsx](ui-v2/src/components/runs/save-filter-dialog.tsx)
- [ui-v2/src/components/runs/use-runs-saved-filters.ts](ui-v2/src/components/runs/use-runs-saved-filters.ts)
- [ui-v2/src/components/task-runs/task-run-details-page/index.tsx](ui-v2/src/components/task-runs/task-run-details-page/index.tsx)
- [ui-v2/src/components/task-runs/task-run-details-page/task-run-details-page.test.tsx](ui-v2/src/components/task-runs/task-run-details-page/task-run-details-page.test.tsx)
- [ui-v2/src/components/task-runs/task-run-state-filter.test.tsx](ui-v2/src/components/task-runs/task-run-state-filter.test.tsx)
- [ui-v2/src/components/task-runs/task-runs-list/task-runs-pagination.tsx](ui-v2/src/components/task-runs/task-runs-list/task-runs-pagination.tsx)
- [ui-v2/src/components/ui-version-switch/actions.test.ts](ui-v2/src/components/ui-version-switch/actions.test.ts)
- [ui-v2/src/components/ui/badge/styles.ts](ui-v2/src/components/ui/badge/styles.ts)
- [ui-v2/src/components/ui/chart.tsx](ui-v2/src/components/ui/chart.tsx)
- [ui-v2/src/components/ui/error-boundary.tsx](ui-v2/src/components/ui/error-boundary.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/context.tsx](ui-v2/src/components/ui/flow-run-activity-bar-graph/context.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/flow-run-activity-bar-graph.stories.tsx](ui-v2/src/components/ui/flow-run-activity-bar-graph/flow-run-activity-bar-graph.stories.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/flow-run-activity-bar-graph.test.tsx](ui-v2/src/components/ui/flow-run-activity-bar-graph/flow-run-activity-bar-graph.test.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx](ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx)
- [ui-v2/src/components/ui/flow-run-activity-bar-graph/utils.test.ts](ui-v2/src/components/ui/flow-run-activity-bar-graph/utils.test.ts)
- [ui-v2/src/components/ui/icons/constants.ts](ui-v2/src/components/ui/icons/constants.ts)
- [ui-v2/src/components/ui/state-badge/index.tsx](ui-v2/src/components/ui/state-badge/index.tsx)
- [ui-v2/src/components/ui/state-badge/state-badge.stories.tsx](ui-v2/src/components/ui/state-badge/state-badge.stories.tsx)
- [ui-v2/src/components/ui/state-badge/state-badge.test.tsx](ui-v2/src/components/ui/state-badge/state-badge.test.tsx)
- [ui-v2/src/components/ui/status-badge/index.tsx](ui-v2/src/components/ui/status-badge/index.tsx)
- [ui-v2/src/components/ui/status-badge/status-badge.test.tsx](ui-v2/src/components/ui/status-badge/status-badge.test.tsx)
- [ui-v2/src/components/ui/tab-error-state.stories.tsx](ui-v2/src/components/ui/tab-error-state.stories.tsx)
- [ui-v2/src/components/ui/tab-error-state.test.tsx](ui-v2/src/components/ui/tab-error-state.test.tsx)
- [ui-v2/src/components/ui/tab-error-state.tsx](ui-v2/src/components/ui/tab-error-state.tsx)
- [ui-v2/src/components/work-pools/work-pool-flow-runs-tab/work-pool-flow-runs-tab.test.tsx](ui-v2/src/components/work-pools/work-pool-flow-runs-tab/work-pool-flow-runs-tab.test.tsx)
- [ui-v2/src/components/work-pools/work-pool-flow-runs-tab/work-pool-flow-runs-tab.tsx](ui-v2/src/components/work-pools/work-pool-flow-runs-tab/work-pool-flow-runs-tab.tsx)
- [ui-v2/src/components/work-pools/work-pool-menu/hooks/use-work-pool-menu.test.ts](ui-v2/src/components/work-pools/work-pool-menu/hooks/use-work-pool-menu.test.ts)
- [ui-v2/src/components/work-pools/work-pool-menu/hooks/use-work-pool-menu.ts](ui-v2/src/components/work-pools/work-pool-menu/hooks/use-work-pool-menu.ts)
- [ui-v2/src/hooks/use-page-title.test.ts](ui-v2/src/hooks/use-page-title.test.ts)
- [ui-v2/src/hooks/use-page-title.ts](ui-v2/src/hooks/use-page-title.ts)
- [ui-v2/src/hooks/use-runs-filters.ts](ui-v2/src/hooks/use-runs-filters.ts)
- [ui-v2/src/mocks/create-fake-flow-run.ts](ui-v2/src/mocks/create-fake-flow-run.ts)
- [ui-v2/src/mocks/create-fake-state.ts](ui-v2/src/mocks/create-fake-state.ts)
- [ui-v2/src/mocks/create-fake-task-run.ts](ui-v2/src/mocks/create-fake-task-run.ts)
- [ui-v2/src/mocks/mock-json-input.tsx](ui-v2/src/mocks/mock-json-input.tsx)
- [ui-v2/src/mocks/mock-use-debounce.ts](ui-v2/src/mocks/mock-use-debounce.ts)
- [ui-v2/src/routes/automations/create.tsx](ui-v2/src/routes/automations/create.tsx)
- [ui-v2/src/routes/blocks/index.tsx](ui-v2/src/routes/blocks/index.tsx)
- [ui-v2/src/routes/dashboard.tsx](ui-v2/src/routes/dashboard.tsx)
- [ui-v2/src/routes/deployments/deployment.$id.tsx](ui-v2/src/routes/deployments/deployment.$id.tsx)
- [ui-v2/src/routes/deployments/deployment_.$id.run.tsx](ui-v2/src/routes/deployments/deployment_.$id.run.tsx)
- [ui-v2/src/routes/flows/flow.$id.tsx](ui-v2/src/routes/flows/flow.$id.tsx)
- [ui-v2/src/routes/runs/flow-run.$id.tsx](ui-v2/src/routes/runs/flow-run.$id.tsx)
- [ui-v2/src/routes/runs/index.tsx](ui-v2/src/routes/runs/index.tsx)
- [ui-v2/src/routes/runs/task-run.$id.tsx](ui-v2/src/routes/runs/task-run.$id.tsx)
- [ui-v2/src/routes/work-pools/-use-redirect-details-tab-on-desktop.ts](ui-v2/src/routes/work-pools/-use-redirect-details-tab-on-desktop.ts)
- [ui-v2/src/routes/work-pools/work-pool.$workPoolName.tsx](ui-v2/src/routes/work-pools/work-pool.$workPoolName.tsx)
- [ui-v2/src/utils/state-colors.test.ts](ui-v2/src/utils/state-colors.test.ts)
- [ui-v2/src/utils/state-colors.ts](ui-v2/src/utils/state-colors.ts)
- [ui-v2/tests/utils/index.ts](ui-v2/tests/utils/index.ts)

</details>



The Prefect UI v2 is a React-based application designed to provide a comprehensive interface for managing and monitoring workflow orchestration. It utilizes a modern stack including **TanStack Query** for state management and **TanStack Table** for data presentation. This page details the implementation of major page components, their hierarchy, and the standardized patterns used for data fetching and status visualization.

## Component Hierarchy and Data Flow

The UI v2 architecture follows a pattern where route-level components (defined in `ui-v2/src/routes/`) handle search parameter validation and data fetching orchestration, passing state down to specialized page components (defined in `ui-v2/src/components/`).

### Route to Page Mapping
| Route | Page Component | Primary API Services |
| :--- | :--- | :--- |
| `/dashboard` | `Dashboard` (impl. in `dashboard.tsx`) | `flow-runs`, `task-runs`, `work-pools` |
| `/runs` | `RunsPage` | `flow-runs`, `task-runs` |
| `/flows/flow/$id` | `FlowDetail` | `flows`, `flow-runs`, `deployments` |
| `/deployments/deployment/$id` | `DeploymentDetailsPage` | `deployments` |
| `/blocks` | `BlocksPage` | `block-documents` |

### System Entity to Code Mapping
The following diagram illustrates how natural language concepts in the Prefect UI map to specific React components and API query factories.

**UI Component Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dashboard"]
        B["Flow Run Details"]
        C["Global Runs List"]
    end

    subgraph "Code Entity Space"
        direction LR
        R1["route: /dashboard"] --> P1["Dashboard (dashboard.tsx)"]
        R2["route: /runs/flow-run/$id"] --> P2["FlowRunDetailsPage (index.tsx)"]
        R3["route: /runs"] --> P3["RunsPage (runs-page.tsx)"]
        
        P1 --> Q1["buildFilterFlowRunsQuery"]
        P2 --> Q2["buildGetFlowRunDetailsQuery"]
        P3 --> Q3["buildPaginateFlowRunsQuery"]
        
        Q1 -.-> S1["POST /flow_runs/filter"]
        Q2 -.-> S2["GET /flow_runs/{id}"]
        Q3 -.-> S3["POST /flow_runs/paginate"]
    end
```
Sources: [ui-v2/src/routes/dashboard.tsx:1-33](), [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:6-15](), [ui-v2/src/routes/runs/index.tsx:12-35]().

---

## Dashboard

The Dashboard provides a high-level overview of the system state. It uses a `LayoutWell` structure to organize various cards.

### Flow Runs Card
The `FlowRunsCard` is a complex component that visualizes run history and provides state-based filtering.
- **Activity Visualization**: Uses `FlowRunActivityBarChart` which implements a `scaleSymlog` from D3 to handle wide ranges of run durations [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx:225-231]().
- **State Tabs**: Aggregates counts into logical groups (e.g., "FAILED" and "CRASHED" are grouped together) using `buildCountFlowRunsQuery` [ui-v2/src/components/dashboard/flow-runs-card/index.tsx:140-153]().
- **Dynamic Sizing**: Uses a `ResizeObserver` within `chartRef` to determine the number of bars to display based on available container width [ui-v2/src/components/dashboard/flow-runs-card/index.tsx:70-82]().

Sources: [ui-v2/src/routes/dashboard.tsx:121-153](), [ui-v2/src/components/dashboard/flow-runs-card/index.tsx:51-82](), [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx:192-231]().

---

## Runs (Flow and Task Runs)

The Runs infrastructure supports both global listing and deep-dive detail views.

### Global Runs List (`RunsPage`)
The `RunsPage` manages two primary tabs: `flow-runs` and `task-runs` [ui-v2/src/routes/runs/index.tsx:50-51]().
- **Filtering**: Implements complex Zod-validated search parameters including `range`, `state`, `flows`, and `tags` [ui-v2/src/routes/runs/index.tsx:50-74]().
- **Pagination**: Uses `buildPaginateFlowRunsQuery` which interacts with the `/flow_runs/paginate` endpoint [ui-v2/src/routes/runs/index.tsx:203-206]().
- **Selection**: Manages row selection state via `useFlowRunsSelectedRows` and `useTaskRunsSelectedRows` [ui-v2/src/components/runs/runs-page.tsx:181-190]().

### Flow Run Details
The `FlowRunDetailsPage` is a tabbed interface providing deep visibility into a specific execution.
- **Polling**: Automatically sets a `refetchInterval` of 5 seconds if the run is in a `RUNNING` or `PENDING` state [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:65-71]().
- **Favicon State**: Updates the browser favicon based on the flow run's current `state_type` using `useStateFavicon` [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:63]().
- **Components**:
    - `FlowRunGraph`: Visualizes the execution DAG [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:120-125]().
    - `FlowRunLogs`: Streams logs via `logsQueryKeyFactory` [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:149]().
    - `FlowRunArtifacts`: Displays generated data artifacts [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:206]().

Sources: [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:31-71](), [ui-v2/src/routes/runs/index.tsx:136-202](), [ui-v2/src/components/runs/runs-page.tsx:120-190]().

---

## Deployments and Flows

The UI provides dedicated detail views for orchestrating flows and deployments.

### Deployment Details
The `DeploymentDetailsPage` uses a `LayoutWellSidebar` to display schedules and triggers [ui-v2/src/components/deployments/deployment-details-page.tsx:57-68]().
- **Schedules**: Managed via `DeploymentSchedules` and configured through `DeploymentScheduleDialog` [ui-v2/src/components/deployments/deployment-details-page.tsx:59-63]().
- **Execution**: Provides a `RunFlowButton` to trigger manual runs [ui-v2/src/components/deployments/deployment-details-page.tsx:79]().

### Flow Details
The `FlowDetail` component aggregates information across three tabs: `runs`, `deployments`, and `details` [ui-v2/src/components/flows/detail/index.tsx:127-129]().
- **Stats Summary**: `FlowStatsSummary` provides high-level metrics for the specific flow [ui-v2/src/components/flows/detail/index.tsx:113]().

Sources: [ui-v2/src/components/deployments/deployment-details-page.tsx:22-109](), [ui-v2/src/components/flows/detail/index.tsx:26-188]().

---

## Data Table Patterns

The UI uses a standardized `DataTable` component built on TanStack Table. This pattern is prominent in Variables, Blocks, and Flow listings.

### Implementation Pattern
1. **Column Definition**: Defined using `createColumnHelper` or standard arrays to ensure type safety with API schemas.
2. **State Management**: Uses hooks like `useReactTable` to manage sorting, pagination, and selection state.
3. **Variable Table**: Implements specialized cells for `Variable` values, including copy-to-clipboard functionality [ui-v2/src/components/variables/data-table/cells.tsx:10-30]().

**Entity Interaction Diagram**
```mermaid
sequenceDiagram
    participant UI as DataTable (React)
    participant TS as TanStack Table State
    participant API as Prefect API (/filter)
    
    UI->>TS: onPaginationChange(page: 2)
    TS-->>UI: New State
    UI->>API: POST /deployments/filter { offset: 10, limit: 10 }
    API-->>UI: DeploymentResponse[]
    UI->>UI: Render rows with StateBadge/StatusBadge
```
Sources: [ui-v2/src/components/variables/data-table/data-table.tsx:20-50](), [ui-v2/src/components/variables/data-table/cells.tsx:10-40]().

---

## State and Status System

The UI distinguishes between **State** (for runs) and **Status** (for infrastructure/deployments).

### State Badges
Used for Flow and Task Runs. The `StateBadge` component maps `StateType` (e.g., `COMPLETED`, `FAILED`, `RUNNING`) to specific visual styles using Tailwind classes [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx:35-53]().
- **Pending Logic**: `isPendingLikeState` is used to determine if a run is currently active or awaiting execution [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:9-11]().

### Status Mapping
The UI uses a consistent icon set from `lucide-react` to represent different entity states [ui-v2/src/components/ui/icons/constants.ts:59-115]().

| Entity | Badge/Icon Component | Underlying Field |
| :--- | :--- | :--- |
| Flow Run | `StateBadge` | `state_type` |
| Task Run | `StateBadge` | `state_type` |
| Deployment | `StatusBadge` | `status` |
| Variable | `Variable` icon | Name/Value |

Sources: [ui-v2/src/components/ui/flow-run-activity-bar-graph/index.tsx:35-53](), [ui-v2/src/components/ui/icons/constants.ts:59-115](), [ui-v2/src/components/flow-runs/flow-run-details-page/index.tsx:9-11]().

---

