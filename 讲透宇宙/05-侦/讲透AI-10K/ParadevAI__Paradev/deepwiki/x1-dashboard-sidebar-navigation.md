<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · extra page Dashboard, Sidebar & Navigation · fetched 2026-11-19 -->

# Dashboard, Sidebar & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/docs/SIDEBAR_SORT_FILTER.md](apps/desktop/docs/SIDEBAR_SORT_FILTER.md)
- [apps/desktop/src/lib/trpc/routers/resource-metrics.schema.test.ts](apps/desktop/src/lib/trpc/routers/resource-metrics.schema.test.ts)
- [apps/desktop/src/lib/trpc/routers/resource-metrics.schema.ts](apps/desktop/src/lib/trpc/routers/resource-metrics.schema.ts)
- [apps/desktop/src/lib/trpc/routers/resource-metrics.ts](apps/desktop/src/lib/trpc/routers/resource-metrics.ts)
- [apps/desktop/src/main/lib/resource-metrics/index.ts](apps/desktop/src/main/lib/resource-metrics/index.ts)
- [apps/desktop/src/main/lib/resource-metrics/session-normalization.ts](apps/desktop/src/main/lib/resource-metrics/session-normalization.ts)
- [apps/desktop/src/main/lib/resource-metrics/session-sources.test.ts](apps/desktop/src/main/lib/resource-metrics/session-sources.test.ts)
- [apps/desktop/src/main/lib/resource-metrics/session-sources.ts](apps/desktop/src/main/lib/resource-metrics/session-sources.ts)
- [apps/desktop/src/renderer/commandPalette/modules/addProject/commands.tsx](apps/desktop/src/renderer/commandPalette/modules/addProject/commands.tsx)
- [apps/desktop/src/renderer/components/UpdatesPill/CountdownBorder.tsx](apps/desktop/src/renderer/components/UpdatesPill/CountdownBorder.tsx)
- [apps/desktop/src/renderer/components/UpdatesPill/UpdatesPill.tsx](apps/desktop/src/renderer/components/UpdatesPill/UpdatesPill.tsx)
- [apps/desktop/src/renderer/globals.css](apps/desktop/src/renderer/globals.css)
- [apps/desktop/src/renderer/hooks/host-service/useDestroyWorkspace/index.ts](apps/desktop/src/renderer/hooks/host-service/useDestroyWorkspace/index.ts)
- [apps/desktop/src/renderer/hooks/host-service/useDestroyWorkspace/useDestroyWorkspace.ts](apps/desktop/src/renderer/hooks/host-service/useDestroyWorkspace/useDestroyWorkspace.ts)
- [apps/desktop/src/renderer/hooks/host-service/useWorkspaceHostUrl/index.ts](apps/desktop/src/renderer/hooks/host-service/useWorkspaceHostUrl/index.ts)
- [apps/desktop/src/renderer/hooks/host-service/useWorkspaceHostUrl/useWorkspaceHostUrl.ts](apps/desktop/src/renderer/hooks/host-service/useWorkspaceHostUrl/useWorkspaceHostUrl.ts)
- [apps/desktop/src/renderer/lib/githubQueryPolicy/githubQueryPolicy.test.ts](apps/desktop/src/renderer/lib/githubQueryPolicy/githubQueryPolicy.test.ts)
- [apps/desktop/src/renderer/lib/githubQueryPolicy/githubQueryPolicy.ts](apps/desktop/src/renderer/lib/githubQueryPolicy/githubQueryPolicy.ts)
- [apps/desktop/src/renderer/lib/githubQueryPolicy/index.ts](apps/desktop/src/renderer/lib/githubQueryPolicy/index.ts)
- [apps/desktop/src/renderer/lib/githubQueryPolicy/useHoverGitHubStatus.ts](apps/desktop/src/renderer/lib/githubQueryPolicy/useHoverGitHubStatus.ts)
- [apps/desktop/src/renderer/react-query/projects/useCreateV1Project.ts](apps/desktop/src/renderer/react-query/projects/useCreateV1Project.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/AddRepositoryModals/AddRepositoryModals.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/AddRepositoryModals/AddRepositoryModals.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/DashboardSidebar.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/DashboardSidebar.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/DashboardSidebarDeleteDialog.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/DashboardSidebarDeleteDialog.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/components/DestroyConfirmPane/DestroyConfirmPane.test.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/components/DestroyConfirmPane/DestroyConfirmPane.test.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/components/DestroyConfirmPane/DestroyConfirmPane.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/components/DestroyConfirmPane/DestroyConfirmPane.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/components/TeardownFailedPane/TeardownFailedPane.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/components/TeardownFailedPane/TeardownFailedPane.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/hooks/useDestroyDialogState/useDestroyDialogState.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/hooks/useDestroyDialogState/useDestroyDialogState.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/utils/shouldConfirmDeleteDialogKey.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/utils/shouldConfirmDeleteDialogKey.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/utils/shouldConfirmDeleteDialogKey.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarDeleteDialog/utils/shouldConfirmDeleteDialogKey.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarGroupHeader/DashboardSidebarGroupHeader.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarGroupHeader/DashboardSidebarGroupHeader.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarGroupHeader/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarGroupHeader/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarHeader/DashboardSidebarHeader.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarHeader/DashboardSidebarHeader.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarProjectSection/DashboardSidebarProjectSection.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarProjectSection/DashboardSidebarProjectSection.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarProjectSection/components/DashboardSidebarCollapsedProjectContent/DashboardSidebarCollapsedProjectContent.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarProjectSection/components/DashboardSidebarCollapsedProjectContent/DashboardSidebarCollapsedProjectContent.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarProjectSection/components/DashboardSidebarCollapsedProjectContent/components/SortableCollapsedWorkspaceItem/SortableCollapsedWorkspaceItem.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarProjectSection/components/DashboardSidebarCollapsedProjectContent/components/SortableCollapsedWorkspaceItem/SortableCollapsedWorkspaceItem.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarProjectSection/components/DashboardSidebarExpandedProjectContent/DashboardSidebarExpandedProjectContent.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarProjectSection/components/DashboardSidebarExpandedProjectContent/DashboardSidebarExpandedProjectContent.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarSectionHeader/DashboardSidebarSectionHeader.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarSectionHeader/DashboardSidebarSectionHeader.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarSectionHeader/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarSectionHeader/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/DashboardSidebarWorkspaceItem.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/DashboardSidebarWorkspaceItem.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarCollapsedWorkspaceButton/DashboardSidebarCollapsedWorkspaceButton.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarCollapsedWorkspaceButton/DashboardSidebarCollapsedWorkspaceButton.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarExpandedWorkspaceRow/DashboardSidebarExpandedWorkspaceRow.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarExpandedWorkspaceRow/DashboardSidebarExpandedWorkspaceRow.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarWorkspaceContextMenu/DashboardSidebarWorkspaceContextMenu.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarWorkspaceContextMenu/DashboardSidebarWorkspaceContextMenu.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarWorkspaceIcon/DashboardSidebarWorkspaceIcon.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarWorkspaceIcon/DashboardSidebarWorkspaceIcon.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/hooks/useDashboardSidebarWorkspaceItemActions/useDashboardSidebarWorkspaceItemActions.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/hooks/useDashboardSidebarWorkspaceItemActions/useDashboardSidebarWorkspaceItemActions.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspacesHeader/DashboardSidebarWorkspacesHeader.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspacesHeader/DashboardSidebarWorkspacesHeader.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/SidebarDragOverlay/SidebarDragOverlay.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/SidebarDragOverlay/SidebarDragOverlay.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/SortableSectionHeader/SortableSectionHeader.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/SortableSectionHeader/SortableSectionHeader.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/SortableWorkspaceItem/SortableWorkspaceItem.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/SortableWorkspaceItem/SortableWorkspaceItem.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useDashboardSidebarData/selectPendingInserts.test.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useDashboardSidebarData/selectPendingInserts.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useDashboardSidebarData/selectPendingInserts.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useDashboardSidebarData/selectPendingInserts.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useDashboardSidebarData/useDashboardSidebarData.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useDashboardSidebarData/useDashboardSidebarData.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useDashboardSidebarShortcuts/useDashboardSidebarShortcuts.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useDashboardSidebarShortcuts/useDashboardSidebarShortcuts.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useNavigateAwayFromWorkspace/useNavigateAwayFromWorkspace.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useNavigateAwayFromWorkspace/useNavigateAwayFromWorkspace.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useSidebarDnd/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useSidebarDnd/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useSidebarDnd/useSidebarDnd.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useSidebarDnd/useSidebarDnd.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/providers/DashboardSidebarDndProvider/DashboardSidebarDndProvider.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/providers/DashboardSidebarDndProvider/DashboardSidebarDndProvider.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/types.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/types.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/TopBar.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/TopBar.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/ResourceConsumption.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/ResourceConsumption.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/components/AppResourceSection/AppResourceSection.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/components/AppResourceSection/AppResourceSection.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/components/MetricBadge/MetricBadge.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/components/MetricBadge/MetricBadge.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/components/UsageSeverityBadge/UsageSeverityBadge.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/components/UsageSeverityBadge/UsageSeverityBadge.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/components/WorkspaceResourceSection/WorkspaceResourceSection.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/components/WorkspaceResourceSection/WorkspaceResourceSection.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/types.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/types.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/utils/normalizeSnapshot.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/utils/normalizeSnapshot.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/utils/resourceSeverity.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/utils/resourceSeverity.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/layout.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/layout.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/workspace/page.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/workspace/page.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/DashboardNewWorkspaceForm/PromptGroup/components/ProjectPickerPill/ProjectPickerPill.tsx](apps/desktop/src/renderer/routes/_authenticated/components/DashboardNewWorkspaceModal/components/DashboardNewWorkspaceForm/PromptGroup/components/ProjectPickerPill/ProjectPickerPill.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/EmptyProjectModal/EmptyProjectModal.tsx](apps/desktop/src/renderer/routes/_authenticated/components/EmptyProjectModal/EmptyProjectModal.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/components/EmptyProjectModal/index.ts](apps/desktop/src/renderer/routes/_authenticated/components/EmptyProjectModal/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/components/TemplateGalleryModal/TemplateGalleryModal.tsx](apps/desktop/src/renderer/routes/_authenticated/components/TemplateGalleryModal/TemplateGalleryModal.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/hooks/useDashboardSidebarState/sidebarMutations.test.ts](apps/desktop/src/renderer/routes/_authenticated/hooks/useDashboardSidebarState/sidebarMutations.test.ts)
- [apps/desktop/src/renderer/routes/_authenticated/hooks/useDashboardSidebarState/sidebarMutations.ts](apps/desktop/src/renderer/routes/_authenticated/hooks/useDashboardSidebarState/sidebarMutations.ts)
- [apps/desktop/src/renderer/routes/_authenticated/hooks/useDashboardSidebarState/useDashboardSidebarState.ts](apps/desktop/src/renderer/routes/_authenticated/hooks/useDashboardSidebarState/useDashboardSidebarState.ts)
- [apps/desktop/src/renderer/routes/_authenticated/settings/project/$projectId/components/ProjectSettings/ProjectSettings.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/project/$projectId/components/ProjectSettings/ProjectSettings.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/utils/projectCreateError/projectCreateError.test.ts](apps/desktop/src/renderer/routes/_authenticated/utils/projectCreateError/projectCreateError.test.ts)
- [apps/desktop/src/renderer/screens/main/components/AsciiSpinner/AsciiSpinner.tsx](apps/desktop/src/renderer/screens/main/components/AsciiSpinner/AsciiSpinner.tsx)
- [apps/desktop/src/renderer/screens/main/components/AsciiSpinner/index.ts](apps/desktop/src/renderer/screens/main/components/AsciiSpinner/index.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/ProjectSection/ProjectHeader.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/ProjectSection/ProjectHeader.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/ProjectSection/ProjectSection.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/ProjectSection/ProjectSection.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/ProjectSection/ProjectThumbnail/ProjectThumbnail.test.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/ProjectSection/ProjectThumbnail/ProjectThumbnail.test.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/ProjectSection/ProjectThumbnail/ProjectThumbnail.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/ProjectSection/ProjectThumbnail/ProjectThumbnail.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/CollapsedWorkspaceItem.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/CollapsedWorkspaceItem.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceAheadBehind.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceAheadBehind.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceContextMenu.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceContextMenu.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceDiffStats.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceDiffStats.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceIcon.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceIcon.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceListItem.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceListItem.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceStatusBadge.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceStatusBadge.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/components/WorkspaceHoverCard/WorkspaceHoverCard.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/components/WorkspaceHoverCard/WorkspaceHoverCard.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/components/WorkspaceHoverCard/components/ChecksList/ChecksList.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/components/WorkspaceHoverCard/components/ChecksList/ChecksList.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/components/WorkspaceHoverCard/components/ReviewStatus/ReviewStatus.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/components/WorkspaceHoverCard/components/ReviewStatus/ReviewStatus.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/constants.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/constants.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceSidebar.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceSidebar.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspacesListView/WorkspaceRow/WorkspaceRow.tsx](apps/desktop/src/renderer/screens/main/components/WorkspacesListView/WorkspaceRow/WorkspaceRow.tsx)
- [apps/desktop/src/renderer/screens/main/hooks/usePRStatus/usePRStatus.ts](apps/desktop/src/renderer/screens/main/hooks/usePRStatus/usePRStatus.ts)
- [apps/desktop/src/renderer/stores/add-repository-modal.ts](apps/desktop/src/renderer/stores/add-repository-modal.ts)
- [packages/ui/src/atoms/WaveSpinner/WaveSpinner.tsx](packages/ui/src/atoms/WaveSpinner/WaveSpinner.tsx)
- [packages/ui/src/components/ai-elements/braille-spinner.tsx](packages/ui/src/components/ai-elements/braille-spinner.tsx)
- [packages/ui/src/globals.css](packages/ui/src/globals.css)
- [packages/ui/src/motion.css](packages/ui/src/motion.css)

</details>



## Purpose and Scope

This page documents the implementation of the primary desktop navigation surfaces in the Paradev Electron application: the `DashboardSidebar`, the `TopBar`, individual workspace list items (`WorkspaceListItem` and `DashboardSidebarWorkspaceItem`), drag-and-drop (DnD) ordering mechanics, workspace deletion and destroy flows, and the resource consumption widget. 

These components form the primary shell layout for authenticated views under the TanStack Router layout route `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/layout.tsx]()`.

---

## 1. Layout Architecture & Top-Level Containers

The authenticated dashboard layout is governed by `DashboardLayout` in `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/layout.tsx]()`, which mounts the window chrome, `TopBar`, `DashboardSidebar`, and the main content router `Outlet`.

```mermaid
graph TD
    DashboardLayout["DashboardLayout\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/layout.tsx]()"] --> TopBar["TopBar\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/TopBar.tsx]()"]
    DashboardLayout --> DashboardSidebar["DashboardSidebar\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/DashboardSidebar.tsx]()"]
    DashboardLayout --> Outlet["TanStack Router Outlet\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/layout.tsx]()"]

    TopBar --> NavigationControls["NavigationControls"]
    TopBar --> ResourceConsumption["ResourceConsumption"]
    TopBar --> PortsDropdown["PortsDropdown"]
    TopBar --> OrganizationDropdown["OrganizationDropdown"]

    DashboardSidebar --> DashboardSidebarHeader["DashboardSidebarHeader\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarHeader/DashboardSidebarHeader.tsx]()"]
    DashboardSidebar --> ProjectSections["Project Sections & Workspaces"]

    style DashboardLayout fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TopBar fill:#f9f9f9,stroke:#333,stroke-width:1px
    style DashboardSidebar fill:#f9f9f9,stroke:#333,stroke-width:1px
```

### TopBar Implementation
The `TopBar` component (`[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/TopBar.tsx]()`) handles platform-specific window framing (such as macOS traffic light insets), inline navigation controls, online status detection, resource meters, and workspace actions:
- **macOS Traffic Light Inset**: Computes dynamic padding based on zoom factor (`useZoomFactor()`) when the sidebar does not host the window chrome (`[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/TopBar.tsx]()`).
- **Sidebar Host Integration**: When `isV2CloudEnabled` and the sidebar is expanded, chrome management delegates to the sidebar header (`[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/TopBar.tsx]()`).

Sources:
- `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/layout.tsx]()`
- `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/TopBar.tsx]()`

---

## 2. Dashboard Sidebar & Workspace List Items

The sidebar (`DashboardSidebar`) organizes projects, workspaces, sessions, and pinned references into sortable sections.

### Workspace List Items
Workspaces are rendered via `DashboardSidebarWorkspaceItem` (`[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/DashboardSidebarWorkspaceItem.tsx]()`) which delegates to either expanded rows (`DashboardSidebarExpandedWorkspaceRow`) or collapsed icon buttons (`DashboardSidebarCollapsedWorkspaceButton`).

```mermaid
graph TD
    DashboardSidebarWorkspaceItem["DashboardSidebarWorkspaceItem\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/DashboardSidebarWorkspaceItem.tsx]()"] -->|isCollapsed = true| Collapsed["DashboardSidebarCollapsedWorkspaceButton"]
    DashboardSidebarWorkspaceItem -->|isCollapsed = false| Expanded["DashboardSidebarExpandedWorkspaceRow\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarExpandedWorkspaceRow/DashboardSidebarExpandedWorkspaceRow.tsx]()"]
    
    Expanded --> StatusLead["DashboardSidebarWorkspaceLeadIndicator"]
    Expanded --> Marquee["WorkspaceNameMarquee"]
    Expanded --> Chips["DashboardSidebarWorkspaceChips"]
    
    DashboardSidebarWorkspaceItem --> Actions["useDashboardSidebarWorkspaceItemActions\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/hooks/useDashboardSidebarWorkspaceItemActions/useDashboardSidebarWorkspaceItemActions.ts]()"]
    Actions --> Nav["Navigate to v2-workspace"]
    Actions --> Rename["submitRename / startRename"]
    Actions --> Delete["requestDelete"]

    style DashboardSidebarWorkspaceItem fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Key features of `DashboardSidebarWorkspaceItem`:
- **Optimistic State Tracking**: Displays `pendingName` immediately upon rename submission while waiting for store synchronization (`[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/DashboardSidebarWorkspaceItem.tsx]()`).
- **Context Menus**: Wraps elements in `DashboardSidebarWorkspaceContextMenu` (`[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarWorkspaceContextMenu/DashboardSidebarWorkspaceContextMenu.tsx]().`) to handle pinning, unread flags, path copying, and termination.

Sources:
- `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/DashboardSidebarWorkspaceItem.tsx]()`
- `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarExpandedWorkspaceRow/DashboardSidebarExpandedWorkspaceRow.tsx]()`
- `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/components/DashboardSidebarWorkspaceContextMenu/DashboardSidebarWorkspaceContextMenu.tsx]()`
- `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/components/DashboardSidebarWorkspaceItem/hooks/useDashboardSidebarWorkspaceItemActions/useDashboardSidebarWorkspaceItemActions.ts]()`

---

## 3. Drag-and-Drop (DnD) Ordering & State Management

Ordering and section re-assignment for projects and workspaces are managed using `@dnd-kit/sortable` integrated with local Zustand and TanStack DB collections.

```mermaid
graph TD
    DndContext["DndContext (DashboardSidebarDndProvider)"] --> SortableContext["SortableContext (verticalListSortingStrategy)"]
    SortableContext --> SortableProjectWrapper["SortableProjectWrapper\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/DashboardSidebar.tsx]()"]
    SortableProjectWrapper --> ProjectSection["DashboardSidebarProjectSection"]
    
    ProjectSection --> DnDHook["useDashboardSidebarDnd\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/hooks/useSidebarDnd/useSidebarDnd.ts]()"]
    DnDHook --> StateMutations["useDashboardSidebarState\n[apps/desktop/src/renderer/routes/_authenticated/hooks/useDashboardSidebarState/useDashboardSidebarState.ts]()"]
    StateMutations --> Collections["AppCollections (v2WorkspaceLocalState, v2SidebarSections)"]

    style DndContext fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### State Mutations
When a drag operation completes, `useDashboardSidebarState` (`[apps/desktop/src/renderer/routes/_authenticated/hooks/useDashboardSidebarState/useDashboardSidebarState.ts]()`) updates tab orders and persists section re-mappings. It handles:
- Rewriting flat top-level project lanes (`writeProjectTopLevelOrder`).
- Moving workspaces across tag-based folders (`applyFolderTagChange`).

Sources:
- `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/DashboardSidebar/DashboardSidebar.tsx]()`
- `[apps/desktop/src/renderer/routes/_authenticated/hooks/useDashboardSidebarState/useDashboardSidebarState.ts]()`

---

## 4. Workspace Deletion & Destroy Flows

Workspace destruction and removal use a decoupled intent store (`useDeleteWorkspaceIntent`) paired with global confirmation dialogs (`DeleteWorkspaceDialog`) to prevent unmounting issues mid-flight.

```mermaid
sequenceDiagram
    participant User
    participant Row as WorkspaceListItem / SidebarItem
    participant Intent as useDeleteWorkspaceIntent Store
    participant Dialog as DeleteWorkspaceDialog
    participant TRPC as electronTrpc.workspaces

    User->>Row: Click "Delete / Archive"
    Row->>Intent: request({ workspaceId, workspaceName })
    Intent->>Dialog: Opens global dialog instance
    User->>Dialog: Confirm destruction
    Dialog->>TRPC: Mutate delete / destroy worktree
    TRPC-->>Dialog: Success callback
    Dialog->>Intent: Clear active intent
```

Key files involved in the deletion lifecycle:
- **Intent Store**: `[apps/desktop/src/renderer/stores/delete-workspace-intent.ts]()` (not shown in full content, but referenced across layout and sidebar items).
- **Dialog Components**: `[apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/components/DeleteWorkspaceDialog.tsx]()` and related destroy confirmation panes under `DashboardSidebarDeleteDialog`.

Sources:
- `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/layout.tsx]()`
- `[apps/desktop/src/renderer/screens/main/components/WorkspaceSidebar/WorkspaceListItem/WorkspaceListItem.tsx]()`

---

## 5. Resource Consumption Widget

The resource consumption widget (`ResourceConsumption`) monitors system resource usage (CPU, memory, and daemon status) from within the top bar or sidebar.

```mermaid
graph LR
    Metrics["Main Process Resource Metrics\n[apps/desktop/src/main/lib/resource-metrics/index.ts]()"] -->|IPC / tRPC| RendererQuery["ResourceConsumption Query"]
    RendererQuery --> WidgetUI["ResourceConsumption Component\n[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/components/ResourceConsumption/ResourceConsumption.tsx]()"]

    style WidgetUI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

- **Metrics Source**: Electron main process periodically samples resource utilization (`[apps/desktop/src/main/lib/resource-metrics/index.ts]()`).
- **Presentation**: Rendered inside `TopBar` (`[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/TopBar.tsx]()`) for v1 views or summarized within status badges.

Sources:
- `[apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/TopBar/TopBar.tsx]()`
- `[apps/desktop/src/main/lib/resource-metrics/index.ts]()`

---

