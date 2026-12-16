<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page App Shell, Sidebar & Navigation · fetched 2026-11-17 -->

# App Shell, Sidebar & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/alix-picker-unicode-20261029.txt](config/test-lines-allocations/alix-picker-unicode-20261029.txt)
- [config/test-lines-allocations/files-search-sigma-matching.txt](config/test-lines-allocations/files-search-sigma-matching.txt)
- [config/test-lines-allocations/hf-copy-menu-timeout.txt](config/test-lines-allocations/hf-copy-menu-timeout.txt)
- [config/test-lines-allocations/sidebar-home-icon-click.txt](config/test-lines-allocations/sidebar-home-icon-click.txt)
- [config/test-lines-allocations/sidebar-offline-avatars.txt](config/test-lines-allocations/sidebar-offline-avatars.txt)
- [config/test-lines-allocations/systems-overview-cls.txt](config/test-lines-allocations/systems-overview-cls.txt)
- [docs/web/control-ui/sessions-and-sidebar.md](docs/web/control-ui/sessions-and-sidebar.md)
- [scripts/control-ui-mock-dev.ts](scripts/control-ui-mock-dev.ts)
- [scripts/perf/session-files-list-measure.ts](scripts/perf/session-files-list-measure.ts)
- [src/gateway/server-methods/session-repository-artifacts.ts](src/gateway/server-methods/session-repository-artifacts.ts)
- [src/gateway/server-methods/sessions-files.repository.test.ts](src/gateway/server-methods/sessions-files.repository.test.ts)
- [src/gateway/server-methods/sessions-files.test.ts](src/gateway/server-methods/sessions-files.test.ts)
- [src/gateway/server-methods/workspace-files.ts](src/gateway/server-methods/workspace-files.ts)
- [src/infra/device-pairing-approval-policy.test.ts](src/infra/device-pairing-approval-policy.test.ts)
- [src/shared/search-case.ts](src/shared/search-case.ts)
- [ui/src/app/app-shell-view-callbacks.ts](ui/src/app/app-shell-view-callbacks.ts)
- [ui/src/app/app-shell-view-state.ts](ui/src/app/app-shell-view-state.ts)
- [ui/src/app/app-shell-view.test.ts](ui/src/app/app-shell-view.test.ts)
- [ui/src/app/app-shell-view.tsx](ui/src/app/app-shell-view.tsx)
- [ui/src/app/bootstrap-theme.palette.test.ts](ui/src/app/bootstrap-theme.palette.test.ts)
- [ui/src/app/bootstrap-theme.ts](ui/src/app/bootstrap-theme.ts)
- [ui/src/app/creator-boot-boundary.test.ts](ui/src/app/creator-boot-boundary.test.ts)
- [ui/src/app/gateway-store.auth.test.ts](ui/src/app/gateway-store.auth.test.ts)
- [ui/src/app/gateway-store.observers.test.ts](ui/src/app/gateway-store.observers.test.ts)
- [ui/src/app/gateway-store.ts](ui/src/app/gateway-store.ts)
- [ui/src/app/shell-assistant-toggles.tsx](ui/src/app/shell-assistant-toggles.tsx)
- [ui/src/components/app-sidebar-base.ts](ui/src/components/app-sidebar-base.ts)
- [ui/src/components/app-sidebar-catalog-animation.browser.test.ts](ui/src/components/app-sidebar-catalog-animation.browser.test.ts)
- [ui/src/components/app-sidebar-online.tsx](ui/src/components/app-sidebar-online.tsx)
- [ui/src/components/app-sidebar-owner-avatar.browser.test.ts](ui/src/components/app-sidebar-owner-avatar.browser.test.ts)
- [ui/src/components/app-sidebar-owner.tsx](ui/src/components/app-sidebar-owner.tsx)
- [ui/src/components/app-sidebar-people-filter-menu.tsx](ui/src/components/app-sidebar-people-filter-menu.tsx)
- [ui/src/components/app-sidebar-personal-navigation.ts](ui/src/components/app-sidebar-personal-navigation.ts)
- [ui/src/components/app-sidebar-rail.test.ts](ui/src/components/app-sidebar-rail.test.ts)
- [ui/src/components/app-sidebar-rail.tsx](ui/src/components/app-sidebar-rail.tsx)
- [ui/src/components/app-sidebar-render.tsx](ui/src/components/app-sidebar-render.tsx)
- [ui/src/components/app-sidebar-session-catalog-render.tsx](ui/src/components/app-sidebar-session-catalog-render.tsx)
- [ui/src/components/app-sidebar-session-catalogs.ts](ui/src/components/app-sidebar-session-catalogs.ts)
- [ui/src/components/app-sidebar-session-filter-summary.tsx](ui/src/components/app-sidebar-session-filter-summary.tsx)
- [ui/src/components/app-sidebar-session-filter.browser.test.ts](ui/src/components/app-sidebar-session-filter.browser.test.ts)
- [ui/src/components/app-sidebar-session-indicators.tsx](ui/src/components/app-sidebar-session-indicators.tsx)
- [ui/src/components/app-sidebar-session-list-render.tsx](ui/src/components/app-sidebar-session-list-render.tsx)
- [ui/src/components/app-sidebar-session-menu-renderers.tsx](ui/src/components/app-sidebar-session-menu-renderers.tsx)
- [ui/src/components/app-sidebar-session-navigation-logic.test.ts](ui/src/components/app-sidebar-session-navigation-logic.test.ts)
- [ui/src/components/app-sidebar-session-navigation-logic.ts](ui/src/components/app-sidebar-session-navigation-logic.ts)
- [ui/src/components/app-sidebar-session-navigation.test-support.ts](ui/src/components/app-sidebar-session-navigation.test-support.ts)
- [ui/src/components/app-sidebar-session-navigation.ts](ui/src/components/app-sidebar-session-navigation.ts)
- [ui/src/components/app-sidebar-session-projection.test.ts](ui/src/components/app-sidebar-session-projection.test.ts)
- [ui/src/components/app-sidebar-session-projection.ts](ui/src/components/app-sidebar-session-projection.ts)
- [ui/src/components/app-sidebar-session-render-types.ts](ui/src/components/app-sidebar-session-render-types.ts)
- [ui/src/components/app-sidebar-session-row-render.tsx](ui/src/components/app-sidebar-session-row-render.tsx)
- [ui/src/components/app-sidebar-session-section-render.tsx](ui/src/components/app-sidebar-session-section-render.tsx)
- [ui/src/components/app-sidebar-session-types.ts](ui/src/components/app-sidebar-session-types.ts)
- [ui/src/components/app-sidebar-session-visibility.browser.test.ts](ui/src/components/app-sidebar-session-visibility.browser.test.ts)
- [ui/src/components/app-sidebar.live-pins.test.ts](ui/src/components/app-sidebar.live-pins.test.ts)
- [ui/src/components/app-sidebar.pinned-agents.test.ts](ui/src/components/app-sidebar.pinned-agents.test.ts)
- [ui/src/components/app-sidebar.projection-memo.test.ts](ui/src/components/app-sidebar.projection-memo.test.ts)
- [ui/src/components/app-sidebar.session-status.test.ts](ui/src/components/app-sidebar.session-status.test.ts)
- [ui/src/components/app-sidebar.tsx](ui/src/components/app-sidebar.tsx)
- [ui/src/components/board/board-report-visibility.test.ts](ui/src/components/board/board-report-visibility.test.ts)
- [ui/src/components/board/board-tabs.tsx](ui/src/components/board/board-tabs.tsx)
- [ui/src/components/board/board-view-retention.test.ts](ui/src/components/board/board-view-retention.test.ts)
- [ui/src/components/board/board-view-state.ts](ui/src/components/board/board-view-state.ts)
- [ui/src/components/board/board-view.browser.test.ts](ui/src/components/board/board-view.browser.test.ts)
- [ui/src/components/board/board-view.test.ts](ui/src/components/board/board-view.test.ts)
- [ui/src/components/board/board-view.tsx](ui/src/components/board/board-view.tsx)
- [ui/src/components/board/board-widget-cell-plugin.test.ts](ui/src/components/board/board-widget-cell-plugin.test.ts)
- [ui/src/components/board/board-widget-cell.solid.tsx](ui/src/components/board/board-widget-cell.solid.tsx)
- [ui/src/components/board/core-board-widget.test.tsx](ui/src/components/board/core-board-widget.test.tsx)
- [ui/src/components/board/core-board-widget.tsx](ui/src/components/board/core-board-widget.tsx)
- [ui/src/components/decision-model-picker.browser.test.tsx](ui/src/components/decision-model-picker.browser.test.tsx)
- [ui/src/components/desktop/desktop-panel-session.test.ts](ui/src/components/desktop/desktop-panel-session.test.ts)
- [ui/src/components/gateway-status.ts](ui/src/components/gateway-status.ts)
- [ui/src/components/menu-shortcuts.ts](ui/src/components/menu-shortcuts.ts)
- [ui/src/components/multi-select.browser.test.ts](ui/src/components/multi-select.browser.test.ts)
- [ui/src/components/multi-select.tsx](ui/src/components/multi-select.tsx)
- [ui/src/components/select-picker-search.ts](ui/src/components/select-picker-search.ts)
- [ui/src/components/select-picker-types.ts](ui/src/components/select-picker-types.ts)
- [ui/src/components/select-picker-view.tsx](ui/src/components/select-picker-view.tsx)
- [ui/src/components/select-picker.behavior.browser.test.ts](ui/src/components/select-picker.behavior.browser.test.ts)
- [ui/src/components/select-picker.browser.test.tsx](ui/src/components/select-picker.browser.test.tsx)
- [ui/src/components/session-glyph.browser.test.tsx](ui/src/components/session-glyph.browser.test.tsx)
- [ui/src/components/session-menu-solid.test.tsx](ui/src/components/session-menu-solid.test.tsx)
- [ui/src/components/session-owner-chip.browser.test.tsx](ui/src/components/session-owner-chip.browser.test.tsx)
- [ui/src/components/session-people-search.browser.test.ts](ui/src/components/session-people-search.browser.test.ts)
- [ui/src/components/session-people-search.test.ts](ui/src/components/session-people-search.test.ts)
- [ui/src/components/sidebar-agent-roster-work.browser.test.tsx](ui/src/components/sidebar-agent-roster-work.browser.test.tsx)
- [ui/src/components/sidebar-agent-roster.tsx](ui/src/components/sidebar-agent-roster.tsx)
- [ui/src/components/sidebar-collapse-toggle.tsx](ui/src/components/sidebar-collapse-toggle.tsx)
- [ui/src/components/sidebar-projection-memo.ts](ui/src/components/sidebar-projection-memo.ts)
- [ui/src/components/sidebar-snapshot-capture.ts](ui/src/components/sidebar-snapshot-capture.ts)
- [ui/src/components/sidebar-snapshot-data.ts](ui/src/components/sidebar-snapshot-data.ts)
- [ui/src/components/sidebar-snapshot-model.test.ts](ui/src/components/sidebar-snapshot-model.test.ts)
- [ui/src/components/sidebar-snapshot-model.ts](ui/src/components/sidebar-snapshot-model.ts)
- [ui/src/components/sidebar-snapshot.test.ts](ui/src/components/sidebar-snapshot.test.ts)
- [ui/src/components/solid/copy-button.tsx](ui/src/components/solid/copy-button.tsx)
- [ui/src/components/solid/gateway-status.tsx](ui/src/components/solid/gateway-status.tsx)
- [ui/src/components/solid/menu-machine.ts](ui/src/components/solid/menu-machine.ts)
- [ui/src/components/solid/menu-native-contract.browser.test.tsx](ui/src/components/solid/menu-native-contract.browser.test.tsx)
- [ui/src/components/solid/menu-runtime.ts](ui/src/components/solid/menu-runtime.ts)
- [ui/src/components/solid/menu.tsx](ui/src/components/solid/menu.tsx)
- [ui/src/components/solid/model-picker.tsx](ui/src/components/solid/model-picker.tsx)
- [ui/src/components/solid/session-presentation.tsx](ui/src/components/solid/session-presentation.tsx)
- [ui/src/components/web-awesome-migration.node.test.ts](ui/src/components/web-awesome-migration.node.test.ts)
- [ui/src/e2e/activity-session-feed.capture.e2e.test.ts](ui/src/e2e/activity-session-feed.capture.e2e.test.ts)
- [ui/src/e2e/agent-page-scope.e2e.test.ts](ui/src/e2e/agent-page-scope.e2e.test.ts)
- [ui/src/e2e/assistant-panel-context.e2e.test.ts](ui/src/e2e/assistant-panel-context.e2e.test.ts)
- [ui/src/e2e/chat-close-all.e2e.test.ts](ui/src/e2e/chat-close-all.e2e.test.ts)
- [ui/src/e2e/chat-daybreak.real-gateway.e2e.test.ts](ui/src/e2e/chat-daybreak.real-gateway.e2e.test.ts)
- [ui/src/e2e/chat-header-axis.e2e.test.ts](ui/src/e2e/chat-header-axis.e2e.test.ts)
- [ui/src/e2e/chat-message-actions.e2e.test.ts](ui/src/e2e/chat-message-actions.e2e.test.ts)
- [ui/src/e2e/chat-native-runtime-recovery.e2e.test.ts](ui/src/e2e/chat-native-runtime-recovery.e2e.test.ts)
- [ui/src/e2e/chat-panel-layout.e2e.test.ts](ui/src/e2e/chat-panel-layout.e2e.test.ts)
- [ui/src/e2e/chat-stop-long-turn.real-gateway.e2e.test.ts](ui/src/e2e/chat-stop-long-turn.real-gateway.e2e.test.ts)
- [ui/src/e2e/chat-widget-sandbox.real-gateway.e2e.test.ts](ui/src/e2e/chat-widget-sandbox.real-gateway.e2e.test.ts)
- [ui/src/e2e/claude-sessions.e2e.test.ts](ui/src/e2e/claude-sessions.e2e.test.ts)
- [ui/src/e2e/cloud-session-disk-space.e2e.test.ts](ui/src/e2e/cloud-session-disk-space.e2e.test.ts)
- [ui/src/e2e/control-ui-stale-build-reload.e2e.test.ts](ui/src/e2e/control-ui-stale-build-reload.e2e.test.ts)
- [ui/src/e2e/dashboard-website.e2e.test.ts](ui/src/e2e/dashboard-website.e2e.test.ts)
- [ui/src/e2e/gateway-foreground-recovery.e2e.test.ts](ui/src/e2e/gateway-foreground-recovery.e2e.test.ts)
- [ui/src/e2e/gateway-retry-feedback.e2e.test.ts](ui/src/e2e/gateway-retry-feedback.e2e.test.ts)
- [ui/src/e2e/gateway-status.e2e.test.ts](ui/src/e2e/gateway-status.e2e.test.ts)
- [ui/src/e2e/link-hover-preview.e2e.test.ts](ui/src/e2e/link-hover-preview.e2e.test.ts)
- [ui/src/e2e/login-gate.e2e.test.ts](ui/src/e2e/login-gate.e2e.test.ts)
- [ui/src/e2e/mobile-chat-header.e2e.test.ts](ui/src/e2e/mobile-chat-header.e2e.test.ts)
- [ui/src/e2e/mobile-sidebar-session-menu.e2e.test.ts](ui/src/e2e/mobile-sidebar-session-menu.e2e.test.ts)
- [ui/src/e2e/native-nav-responsive-layout.e2e.test.ts](ui/src/e2e/native-nav-responsive-layout.e2e.test.ts)
- [ui/src/e2e/native-nav-sidebar-toggle.e2e.test.ts](ui/src/e2e/native-nav-sidebar-toggle.e2e.test.ts)
- [ui/src/e2e/native-page-header-clearance.e2e.test.ts](ui/src/e2e/native-page-header-clearance.e2e.test.ts)
- [ui/src/e2e/new-session-pending-sidebar.e2e.test.ts](ui/src/e2e/new-session-pending-sidebar.e2e.test.ts)
- [ui/src/e2e/personal-session-groups.e2e.test.ts](ui/src/e2e/personal-session-groups.e2e.test.ts)
- [ui/src/e2e/phone-stale-build-recovery.e2e.test.ts](ui/src/e2e/phone-stale-build-recovery.e2e.test.ts)
- [ui/src/e2e/post-deploy-session-entry.e2e.test.ts](ui/src/e2e/post-deploy-session-entry.e2e.test.ts)
- [ui/src/e2e/quota-reset-status.real-gateway.e2e.test.ts](ui/src/e2e/quota-reset-status.real-gateway.e2e.test.ts)
- [ui/src/e2e/service-worker-update.e2e.test.ts](ui/src/e2e/service-worker-update.e2e.test.ts)
- [ui/src/e2e/session-management.archive-undo.e2e.test.ts](ui/src/e2e/session-management.archive-undo.e2e.test.ts)
- [ui/src/e2e/session-management.bulk-delete-scope.e2e.test.ts](ui/src/e2e/session-management.bulk-delete-scope.e2e.test.ts)
- [ui/src/e2e/session-management.groups.e2e.test.ts](ui/src/e2e/session-management.groups.e2e.test.ts)
- [ui/src/e2e/session-management.sidebar-reconnect.e2e.test.ts](ui/src/e2e/session-management.sidebar-reconnect.e2e.test.ts)
- [ui/src/e2e/session-management.trailing-state.e2e.test.ts](ui/src/e2e/session-management.trailing-state.e2e.test.ts)
- [ui/src/e2e/session-owner-assignment.e2e.test.ts](ui/src/e2e/session-owner-assignment.e2e.test.ts)
- [ui/src/e2e/session-ownership.e2e.test.ts](ui/src/e2e/session-ownership.e2e.test.ts)
- [ui/src/e2e/session-placement-module-boundaries.test-support.ts](ui/src/e2e/session-placement-module-boundaries.test-support.ts)
- [ui/src/e2e/settings-exit-layout-shift.e2e.test.ts](ui/src/e2e/settings-exit-layout-shift.e2e.test.ts)
- [ui/src/e2e/sidebar-agent-first.e2e.test.ts](ui/src/e2e/sidebar-agent-first.e2e.test.ts)
- [ui/src/e2e/sidebar-complete-roster.e2e.test.ts](ui/src/e2e/sidebar-complete-roster.e2e.test.ts)
- [ui/src/e2e/sidebar-dev-branch.e2e.test.ts](ui/src/e2e/sidebar-dev-branch.e2e.test.ts)
- [ui/src/e2e/sidebar-outbox.e2e.test.ts](ui/src/e2e/sidebar-outbox.e2e.test.ts)
- [ui/src/e2e/sidebar-per-tab-visibility.capture.e2e.test.ts](ui/src/e2e/sidebar-per-tab-visibility.capture.e2e.test.ts)
- [ui/src/e2e/sidebar-pin-placement.e2e.test.ts](ui/src/e2e/sidebar-pin-placement.e2e.test.ts)
- [ui/src/e2e/sidebar-pinned-agents.e2e.test.ts](ui/src/e2e/sidebar-pinned-agents.e2e.test.ts)
- [ui/src/e2e/sidebar-rail-alignment.e2e.test.ts](ui/src/e2e/sidebar-rail-alignment.e2e.test.ts)
- [ui/src/e2e/sidebar-rail.e2e.test.ts](ui/src/e2e/sidebar-rail.e2e.test.ts)
- [ui/src/e2e/sidebar-refresh-availability.e2e.test.ts](ui/src/e2e/sidebar-refresh-availability.e2e.test.ts)
- [ui/src/e2e/sidebar-roster.e2e.test.ts](ui/src/e2e/sidebar-roster.e2e.test.ts)
- [ui/src/e2e/sidebar-selection-overflow.e2e.test.ts](ui/src/e2e/sidebar-selection-overflow.e2e.test.ts)
- [ui/src/e2e/sidebar-transient-surfaces.e2e.test.ts](ui/src/e2e/sidebar-transient-surfaces.e2e.test.ts)
- [ui/src/e2e/sidebar-users-filter.e2e.test.ts](ui/src/e2e/sidebar-users-filter.e2e.test.ts)
- [ui/src/e2e/systems-workspace.e2e.test.ts](ui/src/e2e/systems-workspace.e2e.test.ts)
- [ui/src/e2e/usage-reconnect.e2e.test.ts](ui/src/e2e/usage-reconnect.e2e.test.ts)
- [ui/src/i18n/locales/en-agents-home.ts](ui/src/i18n/locales/en-agents-home.ts)
- [ui/src/i18n/locales/en-template-creator.ts](ui/src/i18n/locales/en-template-creator.ts)
- [ui/src/lib/board/widgets/index.test.ts](ui/src/lib/board/widgets/index.test.ts)
- [ui/src/lib/board/widgets/index.ts](ui/src/lib/board/widgets/index.ts)
- [ui/src/lib/identity-avatar-context.ts](ui/src/lib/identity-avatar-context.ts)
- [ui/src/lib/reactive/live-value.test.tsx](ui/src/lib/reactive/live-value.test.tsx)
- [ui/src/lib/sessions/session-archive-state.ts](ui/src/lib/sessions/session-archive-state.ts)
- [ui/src/lib/sessions/session-boot-snapshot.ts](ui/src/lib/sessions/session-boot-snapshot.ts)
- [ui/src/lib/sessions/session-event-subscription.ts](ui/src/lib/sessions/session-event-subscription.ts)
- [ui/src/lib/sessions/session-github-publication.ts](ui/src/lib/sessions/session-github-publication.ts)
- [ui/src/lib/sessions/session-roster-warm-boot.test.ts](ui/src/lib/sessions/session-roster-warm-boot.test.ts)
- [ui/src/pages/chat/board-session-surface.test.tsx](ui/src/pages/chat/board-session-surface.test.tsx)
- [ui/src/pages/chat/board-session-surface.tsx](ui/src/pages/chat/board-session-surface.tsx)
- [ui/src/pages/chat/chat-pane-session-panel-toggle.test.tsx](ui/src/pages/chat/chat-pane-session-panel-toggle.test.tsx)
- [ui/src/pages/chat/chat-pane-session-panel-toggle.ts](ui/src/pages/chat/chat-pane-session-panel-toggle.ts)
- [ui/src/pages/chat/chat-pane-side-panels.test.ts](ui/src/pages/chat/chat-pane-side-panels.test.ts)
- [ui/src/pages/chat/chat-pane-sidebar-layout.lazy.test.tsx](ui/src/pages/chat/chat-pane-sidebar-layout.lazy.test.tsx)
- [ui/src/pages/chat/chat-pane-sidebar-layout.test.tsx](ui/src/pages/chat/chat-pane-sidebar-layout.test.tsx)
- [ui/src/pages/chat/chat-pane-sidebar-layout.ts](ui/src/pages/chat/chat-pane-sidebar-layout.ts)
- [ui/src/pages/chat/chat-pane-sidebar-view.test.tsx](ui/src/pages/chat/chat-pane-sidebar-view.test.tsx)
- [ui/src/pages/chat/chat-pane-sidebar-view.tsx](ui/src/pages/chat/chat-pane-sidebar-view.tsx)
- [ui/src/pages/chat/chat-pane-warm-reload.test.ts](ui/src/pages/chat/chat-pane-warm-reload.test.ts)
- [ui/src/pages/chat/chat-view.test-helpers.ts](ui/src/pages/chat/chat-view.test-helpers.ts)
- [ui/src/pages/chat/components/chat-session-workspace-catalog.ts](ui/src/pages/chat/components/chat-session-workspace-catalog.ts)
- [ui/src/pages/chat/components/chat-session-workspace-loading.test.ts](ui/src/pages/chat/components/chat-session-workspace-loading.test.ts)
- [ui/src/pages/chat/components/chat-sidebar-region-header.tsx](ui/src/pages/chat/components/chat-sidebar-region-header.tsx)
- [ui/src/pages/chat/components/chat-sidebar-region-hosted-tabs.test.ts](ui/src/pages/chat/components/chat-sidebar-region-hosted-tabs.test.ts)
- [ui/src/pages/chat/components/chat-sidebar-region-types.ts](ui/src/pages/chat/components/chat-sidebar-region-types.ts)
- [ui/src/pages/chat/components/chat-sidebar-region.runtime.tsx](ui/src/pages/chat/components/chat-sidebar-region.runtime.tsx)
- [ui/src/pages/chat/components/chat-sidebar-region.test.ts](ui/src/pages/chat/components/chat-sidebar-region.test.ts)
- [ui/src/pages/chat/components/chat-transcript-attachments.ts](ui/src/pages/chat/components/chat-transcript-attachments.ts)
- [ui/src/pages/chat/dashboard-presentation-defaults.test-support.ts](ui/src/pages/chat/dashboard-presentation-defaults.test-support.ts)
- [ui/src/pages/chat/dashboard-presentation-defaults.test.ts](ui/src/pages/chat/dashboard-presentation-defaults.test.ts)
- [ui/src/pages/chat/sidebar-snapshot-store.test.ts](ui/src/pages/chat/sidebar-snapshot-store.test.ts)
- [ui/src/pages/systems/systems-backups.tsx](ui/src/pages/systems/systems-backups.tsx)
- [ui/src/pages/systems/systems-page.test.ts](ui/src/pages/systems/systems-page.test.ts)
- [ui/src/pages/systems/systems-page.tsx](ui/src/pages/systems/systems-page.tsx)
- [ui/src/pages/systems/systems-read.ts](ui/src/pages/systems/systems-read.ts)
- [ui/src/pages/systems/systems-sidebar.tsx](ui/src/pages/systems/systems-sidebar.tsx)
- [ui/src/pages/systems/systems-state.ts](ui/src/pages/systems/systems-state.ts)
- [ui/src/pages/templates/creator-flow.ts](ui/src/pages/templates/creator-flow.ts)
- [ui/src/pages/templates/creator-owner.test.ts](ui/src/pages/templates/creator-owner.test.ts)
- [ui/src/pages/workboard/workboard-sidebar.e2e.test.ts](ui/src/pages/workboard/workboard-sidebar.e2e.test.ts)
- [ui/src/styles/activity.css](ui/src/styles/activity.css)
- [ui/src/styles/app-sidebar.css](ui/src/styles/app-sidebar.css)
- [ui/src/styles/board.css](ui/src/styles/board.css)
- [ui/src/styles/chat/board.css](ui/src/styles/chat/board.css)
- [ui/src/styles/command-palette.css](ui/src/styles/command-palette.css)
- [ui/src/styles/hub-tabs.css](ui/src/styles/hub-tabs.css)
- [ui/src/styles/layout.css](ui/src/styles/layout.css)
- [ui/src/styles/rail-header.css](ui/src/styles/rail-header.css)
- [ui/src/styles/select-picker.css](ui/src/styles/select-picker.css)
- [ui/src/styles/session-panel-rail.css](ui/src/styles/session-panel-rail.css)
- [ui/src/styles/session-title-placeholder.css](ui/src/styles/session-title-placeholder.css)
- [ui/src/styles/sidebar-agent-roster.css](ui/src/styles/sidebar-agent-roster.css)
- [ui/src/styles/sidebar-pinned-agents.css](ui/src/styles/sidebar-pinned-agents.css)
- [ui/src/styles/sidebar-rail.css](ui/src/styles/sidebar-rail.css)
- [ui/src/styles/systems.css](ui/src/styles/systems.css)
- [ui/src/styles/wizard-step-controls.css](ui/src/styles/wizard-step-controls.css)
- [ui/src/test-helpers/app-sidebar-cases/basics.ts](ui/src/test-helpers/app-sidebar-cases/basics.ts)
- [ui/src/test-helpers/app-sidebar-cases/categorized-child-sessions.ts](ui/src/test-helpers/app-sidebar-cases/categorized-child-sessions.ts)
- [ui/src/test-helpers/app-sidebar-cases/compact.test-support.ts](ui/src/test-helpers/app-sidebar-cases/compact.test-support.ts)
- [ui/src/test-helpers/app-sidebar-cases/footer-status.ts](ui/src/test-helpers/app-sidebar-cases/footer-status.ts)
- [ui/src/test-helpers/app-sidebar-cases/section-reordering.ts](ui/src/test-helpers/app-sidebar-cases/section-reordering.ts)
- [ui/src/test-helpers/app-sidebar-cases/session-list-sections.ts](ui/src/test-helpers/app-sidebar-cases/session-list-sections.ts)
- [ui/src/test-helpers/app-sidebar-cases/session-ownership-filtering.ts](ui/src/test-helpers/app-sidebar-cases/session-ownership-filtering.ts)
- [ui/src/test-helpers/app-sidebar-cases/sessions.ts](ui/src/test-helpers/app-sidebar-cases/sessions.ts)
- [ui/src/test-helpers/chat-model.ts](ui/src/test-helpers/chat-model.ts)
- [ui/src/test-helpers/chat-pane-embedded-panels.ts](ui/src/test-helpers/chat-pane-embedded-panels.ts)
- [ui/src/test-helpers/control-ui-e2e-readiness.e2e.test.ts](ui/src/test-helpers/control-ui-e2e-readiness.e2e.test.ts)
- [ui/src/test-helpers/control-ui-e2e-suite.fixture.test-support.ts](ui/src/test-helpers/control-ui-e2e-suite.fixture.test-support.ts)

</details>



This leaf page details the implementation of OpenClaw's Control UI App Shell, bootstrap sequence, dynamic lazy modules, sidebar session management, session hovercards, attention panel, command palette, canvas widgets, and dashboards/board panels (`src/boards`, `extensions/workboard`). The application shell uses SolidJS components and CSS Grid geometry to deliver a high-performance, responsive operator dashboard.

## Purpose & Scope
The App Shell serves as the outer container and layout manager for the OpenClaw Control UI (`ui/src/app/app-shell-view.tsx`, `ui/src/styles/layout.css`) [ui/src/app/app-shell-view.tsx:1-82](). It coordinates navigation via the sidebar rail (`ui/src/styles/sidebar-rail.css`) [ui/src/styles/sidebar-rail.css:1-85](), manages global state such as active sessions, routing, theme modes, connection status, and hosts dynamic feature plugins, command palettes (`ui/src/components/command-palette-view.tsx`), and board panels (`ui/src/components/board/board-widget-cell.solid.tsx`) [ui/src/components/board/board-widget-cell.solid.tsx:63-143]().

Sources: `[ui/src/app/app-shell-view.tsx:1-82]()`, `[ui/src/styles/layout.css:38-88]()`, `[ui/src/styles/sidebar-rail.css:1-85]`, `[ui/src/components/board/board-widget-cell.solid.tsx:63-143]()`

---

## 1. Bootstrap & Application Runtime

The application bootstrap sequence initializes browser history, resolves base paths, loads persistent user settings, and boots the application router. 

```mermaid
graph TD
    title "Natural_Language_to_Code_Bootstrap_and_Shell_Runtime"
    NL_Boot["Application Bootstrap"] --> Code_Boot["bootstrapApplication @ ui/src/app/bootstrap.ts"]
    NL_Router["Router Initialization"] --> Code_Router["createApplicationRouter @ ui/src/app/app-routes.ts"]
    NL_Shell["Shell View Hosting"] --> Code_Shell["ApplicationShell @ ui/src/app/app-shell-view.tsx"]
    NL_Grid["CSS Grid Layout"] --> Code_Grid["shellClass @ ui/src/styles/layout.css"]
```
Sources: `[ui/src/app/bootstrap.ts]()`, `[ui/src/app/app-shell-view.tsx:80-160]()`, `[ui/src/styles/layout.css:38-88]()`

---

## 2. Shell Layout, CSS Grid & View Hosting

The layout of the application shell is governed by styles defined in `ui/src/styles/layout.css`. The `.shell` class establishes a CSS Grid container with distinct columns for the navigation sidebar and the main content viewport `[ui/src/styles/layout.css:38-88]()`:

```css
.shell {
  display: grid;
  grid-template-columns: var(--shell-nav-width) minmax(0, 1fr);
  grid-template-rows: var(--shell-topbar-height) auto minmax(0, 1fr);
  grid-template-areas:
    "nav topbar"
    "nav notice"
    "nav content";
  overflow: hidden;
}
```

When navigation is collapsed via `.shell--nav-collapsed`, the grid template updates its columns to collapse the sidebar width to `0px` and shifts chrome controls into the content header `[ui/src/styles/layout.css:156-162]()`. The application shell additionally handles environment stripes (`.control-ui-environment-stripe`) and read-only notice banners (`.shell-config-read-only`) `[ui/src/styles/layout.css:97-124]()`.

```mermaid
graph TD
    title "Shell_Layout_Control_Flow"
    S["ApplicationShell @ ui/src/app/app-shell-view.tsx"] --> L["layoutCssShellGrid @ ui/src/styles/layout.css"]
    L --> C["CollapsedState @ ui/src/styles/layout.css:156-162"]
    L --> E["EnvironmentStripe @ ui/src/styles/layout.css:97-104"]
```
Sources: `[ui/src/styles/layout.css:38-174]()`, `[ui/src/app/app-shell-view.tsx:143-180]()`

---

## 3. Lazy Modules & Component Loading

The Control UI uses lazy loading for non-critical panels, settings pages, and heavy UI modules (such as `SidebarAgentRoster`, `SidebarPages`, and `PickerWindow`) via Solid's `lazy()` primitive and dynamic imports. This maintains startup performance budgets. Component boundaries handle fallback rendering while asynchronous modules resolve [ui/src/app/app-shell-view.tsx:40-49]() [ui/src/components/app-sidebar-owner.tsx:59-67]().

```mermaid
graph TD
    title "Lazy_Module_Loading_Flow"
    U["UserActionOrRouteSwitch"] --> L["lazyImport @ ui/src/components/app-sidebar-owner.tsx"]
    L --> D["DynamicModuleResolution"]
    R["ComponentMountAndSolidReconcile"] --> S["shellComponentMounted @ ui/src/app/app-shell-view.tsx"]
```
Sources: `[ui/src/components/app-sidebar-owner.tsx:59-71]()`, `[ui/src/app/app-shell-view.tsx:40-49]()`, `[ui/src/components/select-picker-view.tsx:31]()`

---

## 4. Sidebar Session Rows, Tree, Navigation & Hovercards

The sidebar (`AppSidebarOwner` in `ui/src/components/app-sidebar-owner.tsx`) manages session lists, catalog projection, categorization, sorting modes, and child session expansions `[ui/src/components/app-sidebar-owner.tsx:73-132]()`. It extends `AppSidebarSessionNavigationElement` and implements `SessionListHost`.

The sidebar navigation rail (`ui/src/styles/sidebar-rail.css`) separates views into **Pages**, **Sessions**, and **Users**, maintaining active pin lists, workspace items, and action buttons (`sidebar-rail__pins`, `sidebar-rail__views`) `[ui/src/styles/sidebar-rail.css:74-110]()`. Individual session rows are rendered via `renderSessionSection` (`ui/src/components/app-sidebar-session-section-render.tsx`), supporting pinned sections, project categorization, running dots, attention badges, and owner presence indicators `[ui/src/components/app-sidebar-session-section-render.tsx:21-144]()`.

```mermaid
graph TD
    title "Natural_Language_to_Code_Sidebar_and_Navigation_Rail"
    NL_Owner["SidebarStateHost"] --> Code_Owner["AppSidebarOwner @ ui/src/components/app-sidebar-owner.tsx"]
    NL_Rail["NavigationRailLayout"] --> Code_Rail["sidebarRailClass @ ui/src/styles/sidebar-rail.css"]
    NL_Section["SessionSectionRenderer"] --> Code_Section["renderSessionSection @ ui/src/components/app-sidebar-session-section-render.tsx"]
    NL_Menus["SidebarMenusAndGroups"] --> Code_Menus["createSidebarMenus @ ui/src/components/app-sidebar-owner.tsx"]
```
Sources: `[ui/src/components/app-sidebar-owner.tsx:73-132]()`, `[ui/src/styles/sidebar-rail.css:74-110]()`, `[ui/src/components/app-sidebar-session-section-render.tsx:21-144]()`

---

## 5. Command Palette

The command palette provides quick navigation, route jumping, session search, and slash-command execution triggered via global keyboard shortcuts (`Cmd+K` / `Ctrl+K`). Items are filtered via search logic and selected choices invoke navigation handlers or dispatch workspace panel toggles.

Sources: `[ui/src/components/command-palette-view.tsx:1-114]()`

---

## 6. Attention Panel & Issue Management

System-wide warnings, connection health states, and operational alerts are aggregated and displayed through the attention panel and status indicators (such as `GatewayStatus` in `ui/src/components/solid/gateway-status.tsx`), keeping users informed of disconnects, read-only configuration states, or pending approvals.

Sources: `[ui/src/styles/layout.css:97-124]()`, `[ui/src/components/app-sidebar-owner.tsx:54]()`

---

## 7. Dashboards, Canvas Widgets & Board Panels

Session dashboards and board panels (`ui/src/components/board/board-widget-cell.solid.tsx`, `src/boards`, `extensions/workboard`) present live, agent-constructed layouts of interactive widgets, HTML panes, and MCP application views `[ui/src/components/board/board-widget-cell.solid.tsx:135-143]()`.

The widget container (`BoardWidgetCellContent`) manages presentation readiness, error boundaries (`createErrorBoundary`), action outcomes, and view lifecycles (`createBoardMcpAppLifecycle`) across board revisions `[ui/src/components/board/board-widget-cell.solid.tsx:63-160]()`.

Sources: `[ui/src/components/board/board-widget-cell.solid.tsx:1-160]()`

---

