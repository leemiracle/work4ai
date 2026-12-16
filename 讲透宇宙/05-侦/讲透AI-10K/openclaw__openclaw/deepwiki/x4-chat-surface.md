<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Chat Surface · fetched 2026-11-19 -->

# Chat Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/emoji-picker-horizontal-overflow.txt](config/test-lines-allocations/emoji-picker-horizontal-overflow.txt)
- [config/test-lines-allocations/session-menu-state-ownership.txt](config/test-lines-allocations/session-menu-state-ownership.txt)
- [config/test-lines-allocations/sessions-diff-git-cost.txt](config/test-lines-allocations/sessions-diff-git-cost.txt)
- [config/test-lines-allocations/split-diff-long-lines.txt](config/test-lines-allocations/split-diff-long-lines.txt)
- [config/test-lines-allocations/webkit-media-scroll-20261030.txt](config/test-lines-allocations/webkit-media-scroll-20261030.txt)
- [config/test-lines-allocations/workspace-svg-preview.txt](config/test-lines-allocations/workspace-svg-preview.txt)
- [docs/cli/acp.md](docs/cli/acp.md)
- [docs/gateway/protocol/handshake.md](docs/gateway/protocol/handshake.md)
- [docs/plugins/feature-plugins.md](docs/plugins/feature-plugins.md)
- [docs/plugins/manifest/surfaces.md](docs/plugins/manifest/surfaces.md)
- [docs/tools/ask-user.md](docs/tools/ask-user.md)
- [docs/web/control-ui/chat.md](docs/web/control-ui/chat.md)
- [docs/web/control-ui/offline-and-reconnect.md](docs/web/control-ui/offline-and-reconnect.md)
- [packages/gateway-protocol/src/client-info.ts](packages/gateway-protocol/src/client-info.ts)
- [packages/gateway-protocol/src/plugins-validators.test.ts](packages/gateway-protocol/src/plugins-validators.test.ts)
- [packages/gateway-protocol/src/schema/plugins.ts](packages/gateway-protocol/src/schema/plugins.ts)
- [scripts/check-protocol-event-coverage.mjs](scripts/check-protocol-event-coverage.mjs)
- [scripts/check-protocol-event-coverage.mts](scripts/check-protocol-event-coverage.mts)
- [scripts/perf/checkout-diff-promisor-measure.py](scripts/perf/checkout-diff-promisor-measure.py)
- [src/acp/server.ts](src/acp/server.ts)
- [src/agents/openclaw-tools.registration.ts](src/agents/openclaw-tools.registration.ts)
- [src/gateway/control-ui-plugin-assets.test.ts](src/gateway/control-ui-plugin-assets.test.ts)
- [src/gateway/server-methods/plugins-control-ui.ts](src/gateway/server-methods/plugins-control-ui.ts)
- [src/gateway/server.acp-session-cwd.test.ts](src/gateway/server.acp-session-cwd.test.ts)
- [src/gateway/server.session-row-deltas.integration.test.ts](src/gateway/server.session-row-deltas.integration.test.ts)
- [src/gateway/server/ws-connection/message-handler.control-ui-build-admission.test.ts](src/gateway/server/ws-connection/message-handler.control-ui-build-admission.test.ts)
- [src/infra/safe-package-install.test.ts](src/infra/safe-package-install.test.ts)
- [src/plugins/management-catalog.ts](src/plugins/management-catalog.ts)
- [src/plugins/management-service-featured.test.ts](src/plugins/management-service-featured.test.ts)
- [src/plugins/management-service.catalog.test.ts](src/plugins/management-service.catalog.test.ts)
- [src/plugins/management-service.test.ts](src/plugins/management-service.test.ts)
- [src/plugins/management-service.ts](src/plugins/management-service.ts)
- [src/plugins/plugin-cache-management.ts](src/plugins/plugin-cache-management.ts)
- [test/scripts/check-protocol-event-coverage.test.ts](test/scripts/check-protocol-event-coverage.test.ts)
- [test/scripts/check-release-metadata-only.test.ts](test/scripts/check-release-metadata-only.test.ts)
- [test/scripts/route-leaks-apps-pilot.test.ts](test/scripts/route-leaks-apps-pilot.test.ts)
- [test/vitest/vitest.ui-isolated-paths.mjs](test/vitest/vitest.ui-isolated-paths.mjs)
- [ui/src/api/gateway-browser-socket.test.ts](ui/src/api/gateway-browser-socket.test.ts)
- [ui/src/api/gateway-browser-socket.ts](ui/src/api/gateway-browser-socket.ts)
- [ui/src/api/gateway-connect-errors.ts](ui/src/api/gateway-connect-errors.ts)
- [ui/src/api/gateway-connect-plan.ts](ui/src/api/gateway-connect-plan.ts)
- [ui/src/api/gateway-connect.node.test.ts](ui/src/api/gateway-connect.node.test.ts)
- [ui/src/api/gateway-heartbeat-policy.ts](ui/src/api/gateway-heartbeat-policy.ts)
- [ui/src/api/gateway-preconnect.node.test.ts](ui/src/api/gateway-preconnect.node.test.ts)
- [ui/src/api/gateway-session-row-events.node.test.ts](ui/src/api/gateway-session-row-events.node.test.ts)
- [ui/src/api/gateway-session-row-events.ts](ui/src/api/gateway-session-row-events.ts)
- [ui/src/api/gateway.node.test.ts](ui/src/api/gateway.node.test.ts)
- [ui/src/api/gateway.ts](ui/src/api/gateway.ts)
- [ui/src/app/application-runtime.ts](ui/src/app/application-runtime.ts)
- [ui/src/app/bootstrap.gateway-credentials.test.ts](ui/src/app/bootstrap.gateway-credentials.test.ts)
- [ui/src/app/bootstrap.test.ts](ui/src/app/bootstrap.test.ts)
- [ui/src/app/bootstrap.ts](ui/src/app/bootstrap.ts)
- [ui/src/app/control-ui-environment-presentation.runtime.ts](ui/src/app/control-ui-environment-presentation.runtime.ts)
- [ui/src/app/early-gateway.test.ts](ui/src/app/early-gateway.test.ts)
- [ui/src/app/early-gateway.ts](ui/src/app/early-gateway.ts)
- [ui/src/app/native-gateway-auth.node.test.ts](ui/src/app/native-gateway-auth.node.test.ts)
- [ui/src/app/stale-chunk-reload.ts](ui/src/app/stale-chunk-reload.ts)
- [ui/src/components/app-sidebar-session-narration-retry.test.ts](ui/src/components/app-sidebar-session-narration-retry.test.ts)
- [ui/src/components/app-topbar-solid.tsx](ui/src/components/app-topbar-solid.tsx)
- [ui/src/components/board/board-mcp-app-content.tsx](ui/src/components/board/board-mcp-app-content.tsx)
- [ui/src/components/board/board-widget-cell-mcp-app.test.tsx](ui/src/components/board/board-widget-cell-mcp-app.test.tsx)
- [ui/src/components/login-gate-feedback.ts](ui/src/components/login-gate-feedback.ts)
- [ui/src/components/mcp-app-view-lazy.ts](ui/src/components/mcp-app-view-lazy.ts)
- [ui/src/components/mcp-app-view.browser.test.ts](ui/src/components/mcp-app-view.browser.test.ts)
- [ui/src/components/menu-surface.browser.test.tsx](ui/src/components/menu-surface.browser.test.tsx)
- [ui/src/components/native-link-menu.css](ui/src/components/native-link-menu.css)
- [ui/src/components/session-automation-confirm.ts](ui/src/components/session-automation-confirm.ts)
- [ui/src/components/session-owner-menu.ts](ui/src/components/session-owner-menu.ts)
- [ui/src/components/sidebar-projection-cache.ts](ui/src/components/sidebar-projection-cache.ts)
- [ui/src/components/solid/lazy-view-error.tsx](ui/src/components/solid/lazy-view-error.tsx)
- [ui/src/components/solid/mobile-nav-toggle.tsx](ui/src/components/solid/mobile-nav-toggle.tsx)
- [ui/src/e2e/background-work.real-gateway.e2e.test.ts](ui/src/e2e/background-work.real-gateway.e2e.test.ts)
- [ui/src/e2e/board-fixture.e2e.test.ts](ui/src/e2e/board-fixture.e2e.test.ts)
- [ui/src/e2e/chat-attachment-focus.e2e.test.ts](ui/src/e2e/chat-attachment-focus.e2e.test.ts)
- [ui/src/e2e/chat-attachment-menu.e2e.test.ts](ui/src/e2e/chat-attachment-menu.e2e.test.ts)
- [ui/src/e2e/chat-collaborator-scroll.real-gateway.e2e.test.ts](ui/src/e2e/chat-collaborator-scroll.real-gateway.e2e.test.ts)
- [ui/src/e2e/chat-composer-capability-menu-height.e2e.test.ts](ui/src/e2e/chat-composer-capability-menu-height.e2e.test.ts)
- [ui/src/e2e/chat-composer-capability-menu.e2e.test.ts](ui/src/e2e/chat-composer-capability-menu.e2e.test.ts)
- [ui/src/e2e/chat-details.test-support.ts](ui/src/e2e/chat-details.test-support.ts)
- [ui/src/e2e/chat-file-links.e2e.test.ts](ui/src/e2e/chat-file-links.e2e.test.ts)
- [ui/src/e2e/chat-flow.catalog-bootstrap.e2e.test.ts](ui/src/e2e/chat-flow.catalog-bootstrap.e2e.test.ts)
- [ui/src/e2e/chat-image-lightbox.e2e.test.ts](ui/src/e2e/chat-image-lightbox.e2e.test.ts)
- [ui/src/e2e/chat-media-picker.e2e.test.ts](ui/src/e2e/chat-media-picker.e2e.test.ts)
- [ui/src/e2e/chat-mention-cache.e2e.test.ts](ui/src/e2e/chat-mention-cache.e2e.test.ts)
- [ui/src/e2e/chat-mobile-bubble-margin.e2e.test.ts](ui/src/e2e/chat-mobile-bubble-margin.e2e.test.ts)
- [ui/src/e2e/chat-mobile-bubble-margin.test-support.ts](ui/src/e2e/chat-mobile-bubble-margin.test-support.ts)
- [ui/src/e2e/chat-queue-update-reload.e2e.test.ts](ui/src/e2e/chat-queue-update-reload.e2e.test.ts)
- [ui/src/e2e/chat-session-companion-clear.e2e.test.ts](ui/src/e2e/chat-session-companion-clear.e2e.test.ts)
- [ui/src/e2e/chat-sidebar-panel-contract.test-support.ts](ui/src/e2e/chat-sidebar-panel-contract.test-support.ts)
- [ui/src/e2e/chat-skill-library.e2e.test.ts](ui/src/e2e/chat-skill-library.e2e.test.ts)
- [ui/src/e2e/chat-workspace-files.e2e.test.ts](ui/src/e2e/chat-workspace-files.e2e.test.ts)
- [ui/src/e2e/composer-text-readability.e2e.test.ts](ui/src/e2e/composer-text-readability.e2e.test.ts)
- [ui/src/e2e/desktop-document-mode.e2e.test.ts](ui/src/e2e/desktop-document-mode.e2e.test.ts)
- [ui/src/e2e/desktop-panel.e2e.test.ts](ui/src/e2e/desktop-panel.e2e.test.ts)
- [ui/src/e2e/device-alias-rename.real-gateway.e2e.test.ts](ui/src/e2e/device-alias-rename.real-gateway.e2e.test.ts)
- [ui/src/e2e/device-platform-family.real-gateway.e2e.test.ts](ui/src/e2e/device-platform-family.real-gateway.e2e.test.ts)
- [ui/src/e2e/link-reader-checks.e2e.test.ts](ui/src/e2e/link-reader-checks.e2e.test.ts)
- [ui/src/e2e/link-reader-loading.e2e.test.ts](ui/src/e2e/link-reader-loading.e2e.test.ts)
- [ui/src/e2e/mobile-new-conversation.e2e.test.ts](ui/src/e2e/mobile-new-conversation.e2e.test.ts)
- [ui/src/e2e/new-session-page.capability-menu.e2e.test.ts](ui/src/e2e/new-session-page.capability-menu.e2e.test.ts)
- [ui/src/e2e/new-session-page.config-startup.e2e.test.ts](ui/src/e2e/new-session-page.config-startup.e2e.test.ts)
- [ui/src/e2e/new-session-page.instant-thread.e2e.test.ts](ui/src/e2e/new-session-page.instant-thread.e2e.test.ts)
- [ui/src/e2e/new-session-page.transition.e2e.test.ts](ui/src/e2e/new-session-page.transition.e2e.test.ts)
- [ui/src/e2e/new-session-sidebar-visibility.e2e.test.ts](ui/src/e2e/new-session-sidebar-visibility.e2e.test.ts)
- [ui/src/e2e/plugins-settings-refresh.e2e.test.ts](ui/src/e2e/plugins-settings-refresh.e2e.test.ts)
- [ui/src/e2e/question-flow.e2e.test.ts](ui/src/e2e/question-flow.e2e.test.ts)
- [ui/src/e2e/question-footer.test-support.ts](ui/src/e2e/question-footer.test-support.ts)
- [ui/src/e2e/screen-requester-routing.e2e.test.ts](ui/src/e2e/screen-requester-routing.e2e.test.ts)
- [ui/src/e2e/session-active-resources.e2e.test.ts](ui/src/e2e/session-active-resources.e2e.test.ts)
- [ui/src/e2e/session-management.archive-automation.e2e.test.ts](ui/src/e2e/session-management.archive-automation.e2e.test.ts)
- [ui/src/e2e/session-progress-motion.e2e.test.ts](ui/src/e2e/session-progress-motion.e2e.test.ts)
- [ui/src/e2e/session-reconnect-existence.e2e.test.ts](ui/src/e2e/session-reconnect-existence.e2e.test.ts)
- [ui/src/e2e/subagents-panel.e2e.test.ts](ui/src/e2e/subagents-panel.e2e.test.ts)
- [ui/src/i18n/locales/en-chat-composer-menu.ts](ui/src/i18n/locales/en-chat-composer-menu.ts)
- [ui/src/i18n/locales/en-chat-composer.ts](ui/src/i18n/locales/en-chat-composer.ts)
- [ui/src/i18n/locales/en-file-preview.ts](ui/src/i18n/locales/en-file-preview.ts)
- [ui/src/lib/text-direction.test.ts](ui/src/lib/text-direction.test.ts)
- [ui/src/lib/text-direction.ts](ui/src/lib/text-direction.ts)
- [ui/src/main.ts](ui/src/main.ts)
- [ui/src/pages/chat/chat-composer-capability-host.test.ts](ui/src/pages/chat/chat-composer-capability-host.test.ts)
- [ui/src/pages/chat/chat-composer-capability-host.tsx](ui/src/pages/chat/chat-composer-capability-host.tsx)
- [ui/src/pages/chat/chat-composer-overflow.browser.test.tsx](ui/src/pages/chat/chat-composer-overflow.browser.test.tsx)
- [ui/src/pages/chat/chat-composer-suggestions.test.ts](ui/src/pages/chat/chat-composer-suggestions.test.ts)
- [ui/src/pages/chat/chat-footer-view.test.ts](ui/src/pages/chat/chat-footer-view.test.ts)
- [ui/src/pages/chat/chat-layout.browser.test-support.ts](ui/src/pages/chat/chat-layout.browser.test-support.ts)
- [ui/src/pages/chat/chat-pane-attachment-catalog.ts](ui/src/pages/chat/chat-pane-attachment-catalog.ts)
- [ui/src/pages/chat/chat-pane-board.test.tsx](ui/src/pages/chat/chat-pane-board.test.tsx)
- [ui/src/pages/chat/chat-pane-board.ts](ui/src/pages/chat/chat-pane-board.ts)
- [ui/src/pages/chat/chat-pane-embedded-panels.test.ts](ui/src/pages/chat/chat-pane-embedded-panels.test.ts)
- [ui/src/pages/chat/chat-pane-header.ts](ui/src/pages/chat/chat-pane-header.ts)
- [ui/src/pages/chat/chat-pane-panel-presentation.test.ts](ui/src/pages/chat/chat-pane-panel-presentation.test.ts)
- [ui/src/pages/chat/chat-pane-panel-toolbar.test.ts](ui/src/pages/chat/chat-pane-panel-toolbar.test.ts)
- [ui/src/pages/chat/chat-pane-runtime.test-support.ts](ui/src/pages/chat/chat-pane-runtime.test-support.ts)
- [ui/src/pages/chat/chat-pane-session-access.test.ts](ui/src/pages/chat/chat-pane-session-access.test.ts)
- [ui/src/pages/chat/chat-pane-session-observation.ts](ui/src/pages/chat/chat-pane-session-observation.ts)
- [ui/src/pages/chat/chat-pane-session-operations.ts](ui/src/pages/chat/chat-pane-session-operations.ts)
- [ui/src/pages/chat/chat-pane-sharing-actions.ts](ui/src/pages/chat/chat-pane-sharing-actions.ts)
- [ui/src/pages/chat/chat-pane-sharing.test.ts](ui/src/pages/chat/chat-pane-sharing.test.ts)
- [ui/src/pages/chat/chat-pane-sharing.ts](ui/src/pages/chat/chat-pane-sharing.ts)
- [ui/src/pages/chat/chat-view-frame.ts](ui/src/pages/chat/chat-view-frame.ts)
- [ui/src/pages/chat/chat-view.test.ts](ui/src/pages/chat/chat-view.test.ts)
- [ui/src/pages/chat/chat-view.tsx](ui/src/pages/chat/chat-view.tsx)
- [ui/src/pages/chat/components/chat-attachment-card-solid.test.tsx](ui/src/pages/chat/components/chat-attachment-card-solid.test.tsx)
- [ui/src/pages/chat/components/chat-attachment-card-solid.tsx](ui/src/pages/chat/components/chat-attachment-card-solid.tsx)
- [ui/src/pages/chat/components/chat-attachment-context-copy.ts](ui/src/pages/chat/components/chat-attachment-context-copy.ts)
- [ui/src/pages/chat/components/chat-attachment-download.test.ts](ui/src/pages/chat/components/chat-attachment-download.test.ts)
- [ui/src/pages/chat/components/chat-attachment-download.ts](ui/src/pages/chat/components/chat-attachment-download.ts)
- [ui/src/pages/chat/components/chat-attachment-inputs.test.tsx](ui/src/pages/chat/components/chat-attachment-inputs.test.tsx)
- [ui/src/pages/chat/components/chat-attachment-inputs.ts](ui/src/pages/chat/components/chat-attachment-inputs.ts)
- [ui/src/pages/chat/components/chat-attachment-inputs.tsx](ui/src/pages/chat/components/chat-attachment-inputs.tsx)
- [ui/src/pages/chat/components/chat-attachment-picker-policy.ts](ui/src/pages/chat/components/chat-attachment-picker-policy.ts)
- [ui/src/pages/chat/components/chat-attachment-resize.browser.test.ts](ui/src/pages/chat/components/chat-attachment-resize.browser.test.ts)
- [ui/src/pages/chat/components/chat-attachment-text-reader.ts](ui/src/pages/chat/components/chat-attachment-text-reader.ts)
- [ui/src/pages/chat/components/chat-audio-player.test.ts](ui/src/pages/chat/components/chat-audio-player.test.ts)
- [ui/src/pages/chat/components/chat-audio-player.tsx](ui/src/pages/chat/components/chat-audio-player.tsx)
- [ui/src/pages/chat/components/chat-camera-capture.tsx](ui/src/pages/chat/components/chat-camera-capture.tsx)
- [ui/src/pages/chat/components/chat-composer-menu-inputs.ts](ui/src/pages/chat/components/chat-composer-menu-inputs.ts)
- [ui/src/pages/chat/components/chat-composer-menu-invalidation.test.tsx](ui/src/pages/chat/components/chat-composer-menu-invalidation.test.tsx)
- [ui/src/pages/chat/components/chat-composer-menu.test-support.ts](ui/src/pages/chat/components/chat-composer-menu.test-support.ts)
- [ui/src/pages/chat/components/chat-composer-menu.test.tsx](ui/src/pages/chat/components/chat-composer-menu.test.tsx)
- [ui/src/pages/chat/components/chat-composer-plugins-menu.tsx](ui/src/pages/chat/components/chat-composer-plugins-menu.tsx)
- [ui/src/pages/chat/components/chat-composer-plus-menu-body.tsx](ui/src/pages/chat/components/chat-composer-plus-menu-body.tsx)
- [ui/src/pages/chat/components/chat-composer-plus-menu-content.tsx](ui/src/pages/chat/components/chat-composer-plus-menu-content.tsx)
- [ui/src/pages/chat/components/chat-composer-plus-menu.tsx](ui/src/pages/chat/components/chat-composer-plus-menu.tsx)
- [ui/src/pages/chat/components/chat-composer-plus-menu.types.ts](ui/src/pages/chat/components/chat-composer-plus-menu.types.ts)
- [ui/src/pages/chat/components/chat-context-copy.test.ts](ui/src/pages/chat/components/chat-context-copy.test.ts)
- [ui/src/pages/chat/components/chat-context-copy.ts](ui/src/pages/chat/components/chat-context-copy.ts)
- [ui/src/pages/chat/components/chat-detail-file-presentation.ts](ui/src/pages/chat/components/chat-detail-file-presentation.ts)
- [ui/src/pages/chat/components/chat-detail-panel-operation-lifetime.ts](ui/src/pages/chat/components/chat-detail-panel-operation-lifetime.ts)
- [ui/src/pages/chat/components/chat-detail-panel.tsx](ui/src/pages/chat/components/chat-detail-panel.tsx)
- [ui/src/pages/chat/components/chat-detail-slot-view.test.tsx](ui/src/pages/chat/components/chat-detail-slot-view.test.tsx)
- [ui/src/pages/chat/components/chat-detail-slot-view.tsx](ui/src/pages/chat/components/chat-detail-slot-view.tsx)
- [ui/src/pages/chat/components/chat-file-reader-controls.ts](ui/src/pages/chat/components/chat-file-reader-controls.ts)
- [ui/src/pages/chat/components/chat-file-session-attachment-lifetime.test.tsx](ui/src/pages/chat/components/chat-file-session-attachment-lifetime.test.tsx)
- [ui/src/pages/chat/components/chat-file-session-attachment.test.tsx](ui/src/pages/chat/components/chat-file-session-attachment.test.tsx)
- [ui/src/pages/chat/components/chat-file-session-attachment.ts](ui/src/pages/chat/components/chat-file-session-attachment.ts)
- [ui/src/pages/chat/components/chat-file-view-request.browser.test.tsx](ui/src/pages/chat/components/chat-file-view-request.browser.test.tsx)
- [ui/src/pages/chat/components/chat-files-panel.test.ts](ui/src/pages/chat/components/chat-files-panel.test.ts)
- [ui/src/pages/chat/components/chat-files-panel.tsx](ui/src/pages/chat/components/chat-files-panel.tsx)
- [ui/src/pages/chat/components/chat-header-session-menu.tsx](ui/src/pages/chat/components/chat-header-session-menu.tsx)
- [ui/src/pages/chat/components/chat-media-source.ts](ui/src/pages/chat/components/chat-media-source.ts)
- [ui/src/pages/chat/components/chat-message-attachment-source.test.ts](ui/src/pages/chat/components/chat-message-attachment-source.test.ts)
- [ui/src/pages/chat/components/chat-message-attachment-source.ts](ui/src/pages/chat/components/chat-message-attachment-source.ts)
- [ui/src/pages/chat/components/chat-message-bubble-options.ts](ui/src/pages/chat/components/chat-message-bubble-options.ts)
- [ui/src/pages/chat/components/chat-message-bubble-presentation.ts](ui/src/pages/chat/components/chat-message-bubble-presentation.ts)
- [ui/src/pages/chat/components/chat-message-deferred.test.tsx](ui/src/pages/chat/components/chat-message-deferred.test.tsx)
- [ui/src/pages/chat/components/chat-message-group.solid.test.tsx](ui/src/pages/chat/components/chat-message-group.solid.test.tsx)
- [ui/src/pages/chat/components/chat-message-image-gallery.test.ts](ui/src/pages/chat/components/chat-message-image-gallery.test.ts)
- [ui/src/pages/chat/components/chat-message-image-open.ts](ui/src/pages/chat/components/chat-message-image-open.ts)
- [ui/src/pages/chat/components/chat-message-images-solid.tsx](ui/src/pages/chat/components/chat-message-images-solid.tsx)
- [ui/src/pages/chat/components/chat-message-media.ts](ui/src/pages/chat/components/chat-message-media.ts)
- [ui/src/pages/chat/components/chat-message-reactions.browser.test.tsx](ui/src/pages/chat/components/chat-message-reactions.browser.test.tsx)
- [ui/src/pages/chat/components/chat-message-reactions.css](ui/src/pages/chat/components/chat-message-reactions.css)
- [ui/src/pages/chat/components/chat-message-timestamp-view.tsx](ui/src/pages/chat/components/chat-message-timestamp-view.tsx)
- [ui/src/pages/chat/components/chat-pane-header.browser.test.tsx](ui/src/pages/chat/components/chat-pane-header.browser.test.tsx)
- [ui/src/pages/chat/components/chat-pane-header.test.tsx](ui/src/pages/chat/components/chat-pane-header.test.tsx)
- [ui/src/pages/chat/components/chat-pane-header.tsx](ui/src/pages/chat/components/chat-pane-header.tsx)
- [ui/src/pages/chat/components/chat-pane-mobile-chrome.runtime.tsx](ui/src/pages/chat/components/chat-pane-mobile-chrome.runtime.tsx)
- [ui/src/pages/chat/components/chat-pane-mobile-composition.css](ui/src/pages/chat/components/chat-pane-mobile-composition.css)
- [ui/src/pages/chat/components/chat-pane-mobile-header.css](ui/src/pages/chat/components/chat-pane-mobile-header.css)
- [ui/src/pages/chat/components/chat-pane-mobile-header.tsx](ui/src/pages/chat/components/chat-pane-mobile-header.tsx)
- [ui/src/pages/chat/components/chat-selection-annotations.tsx](ui/src/pages/chat/components/chat-selection-annotations.tsx)
- [ui/src/pages/chat/components/chat-session-sharing-menu.tsx](ui/src/pages/chat/components/chat-session-sharing-menu.tsx)
- [ui/src/pages/chat/components/chat-session-sharing-mobile-adapter.tsx](ui/src/pages/chat/components/chat-session-sharing-mobile-adapter.tsx)
- [ui/src/pages/chat/components/chat-session-sharing-mobile.test.tsx](ui/src/pages/chat/components/chat-session-sharing-mobile.test.tsx)
- [ui/src/pages/chat/components/chat-session-sharing-mobile.tsx](ui/src/pages/chat/components/chat-session-sharing-mobile.tsx)
- [ui/src/pages/chat/components/chat-session-sharing-options.tsx](ui/src/pages/chat/components/chat-session-sharing-options.tsx)
- [ui/src/pages/chat/components/chat-session-sharing-shared.tsx](ui/src/pages/chat/components/chat-session-sharing-shared.tsx)
- [ui/src/pages/chat/components/chat-session-sharing.solid.tsx](ui/src/pages/chat/components/chat-session-sharing.solid.tsx)
- [ui/src/pages/chat/components/chat-session-sharing.test.tsx](ui/src/pages/chat/components/chat-session-sharing.test.tsx)
- [ui/src/pages/chat/components/chat-session-workspace-artifacts.test.ts](ui/src/pages/chat/components/chat-session-workspace-artifacts.test.ts)
- [ui/src/pages/chat/components/chat-session-workspace-content.runtime.ts](ui/src/pages/chat/components/chat-session-workspace-content.runtime.ts)
- [ui/src/pages/chat/components/chat-session-workspace-desktop.tsx](ui/src/pages/chat/components/chat-session-workspace-desktop.tsx)
- [ui/src/pages/chat/components/chat-session-workspace-diff.ts](ui/src/pages/chat/components/chat-session-workspace-diff.ts)
- [ui/src/pages/chat/components/chat-session-workspace-file-content.ts](ui/src/pages/chat/components/chat-session-workspace-file-content.ts)
- [ui/src/pages/chat/components/chat-session-workspace-mobile-adapter.tsx](ui/src/pages/chat/components/chat-session-workspace-mobile-adapter.tsx)
- [ui/src/pages/chat/components/chat-session-workspace-mobile.css](ui/src/pages/chat/components/chat-session-workspace-mobile.css)
- [ui/src/pages/chat/components/chat-session-workspace-preview.ts](ui/src/pages/chat/components/chat-session-workspace-preview.ts)
- [ui/src/pages/chat/components/chat-session-workspace-rail-solid.tsx](ui/src/pages/chat/components/chat-session-workspace-rail-solid.tsx)
- [ui/src/pages/chat/components/chat-session-workspace-rail.browser.test.tsx](ui/src/pages/chat/components/chat-session-workspace-rail.browser.test.tsx)
- [ui/src/pages/chat/components/chat-session-workspace-rail.test.tsx](ui/src/pages/chat/components/chat-session-workspace-rail.test.tsx)
- [ui/src/pages/chat/components/chat-session-workspace-reference.test.ts](ui/src/pages/chat/components/chat-session-workspace-reference.test.ts)
- [ui/src/pages/chat/components/chat-session-workspace-row.tsx](ui/src/pages/chat/components/chat-session-workspace-row.tsx)
- [ui/src/pages/chat/components/chat-session-workspace-state.ts](ui/src/pages/chat/components/chat-session-workspace-state.ts)
- [ui/src/pages/chat/components/chat-session-workspace-types.ts](ui/src/pages/chat/components/chat-session-workspace-types.ts)
- [ui/src/pages/chat/components/chat-session-workspace.test.ts](ui/src/pages/chat/components/chat-session-workspace.test.ts)
- [ui/src/pages/chat/components/chat-session-workspace.ts](ui/src/pages/chat/components/chat-session-workspace.ts)
- [ui/src/pages/chat/components/chat-sidebar-attachment.tsx](ui/src/pages/chat/components/chat-sidebar-attachment.tsx)
- [ui/src/pages/chat/components/chat-sidebar-content-types.ts](ui/src/pages/chat/components/chat-sidebar-content-types.ts)
- [ui/src/pages/chat/components/chat-sidebar-content.tsx](ui/src/pages/chat/components/chat-sidebar-content.tsx)
- [ui/src/pages/chat/components/chat-sidebar-file-chrome.tsx](ui/src/pages/chat/components/chat-sidebar-file-chrome.tsx)
- [ui/src/pages/chat/components/chat-sidebar-file-mobile.tsx](ui/src/pages/chat/components/chat-sidebar-file-mobile.tsx)
- [ui/src/pages/chat/components/chat-sidebar-file-view.browser.test.ts](ui/src/pages/chat/components/chat-sidebar-file-view.browser.test.ts)
- [ui/src/pages/chat/components/chat-sidebar-file-view.tsx](ui/src/pages/chat/components/chat-sidebar-file-view.tsx)
- [ui/src/pages/chat/components/chat-sidebar-image-view.tsx](ui/src/pages/chat/components/chat-sidebar-image-view.tsx)
- [ui/src/pages/chat/components/chat-sidebar-view-types.ts](ui/src/pages/chat/components/chat-sidebar-view-types.ts)
- [ui/src/pages/chat/components/chat-sidebar.test.ts](ui/src/pages/chat/components/chat-sidebar.test.ts)
- [ui/src/pages/chat/components/chat-thread-interactions.ts](ui/src/pages/chat/components/chat-thread-interactions.ts)
- [ui/src/pages/chat/components/chat-thread-view.tsx](ui/src/pages/chat/components/chat-thread-view.tsx)
- [ui/src/pages/chat/components/chat-transcript-controller.test.tsx](ui/src/pages/chat/components/chat-transcript-controller.test.tsx)
- [ui/src/pages/chat/components/chat-transcript-end-anchor.test.ts](ui/src/pages/chat/components/chat-transcript-end-anchor.test.ts)
- [ui/src/pages/chat/components/chat-transcript-end-anchor.ts](ui/src/pages/chat/components/chat-transcript-end-anchor.ts)
- [ui/src/pages/chat/components/chat-transcript-end-follow.browser.test.ts](ui/src/pages/chat/components/chat-transcript-end-follow.browser.test.ts)
- [ui/src/pages/chat/components/chat-transcript-geometry-updates.browser.test.tsx](ui/src/pages/chat/components/chat-transcript-geometry-updates.browser.test.tsx)
- [ui/src/pages/chat/components/chat-transcript-geometry.test.tsx](ui/src/pages/chat/components/chat-transcript-geometry.test.tsx)
- [ui/src/pages/chat/components/chat-transcript-initial-range.ts](ui/src/pages/chat/components/chat-transcript-initial-range.ts)
- [ui/src/pages/chat/components/chat-transcript-invalidation.test.ts](ui/src/pages/chat/components/chat-transcript-invalidation.test.ts)
- [ui/src/pages/chat/components/chat-transcript-layout-owner.ts](ui/src/pages/chat/components/chat-transcript-layout-owner.ts)
- [ui/src/pages/chat/components/chat-transcript-layout-solid.tsx](ui/src/pages/chat/components/chat-transcript-layout-solid.tsx)
- [ui/src/pages/chat/components/chat-transcript-layout.ts](ui/src/pages/chat/components/chat-transcript-layout.ts)
- [ui/src/pages/chat/components/chat-transcript-prepend-anchor.test.ts](ui/src/pages/chat/components/chat-transcript-prepend-anchor.test.ts)
- [ui/src/pages/chat/components/chat-transcript-prepend-anchor.ts](ui/src/pages/chat/components/chat-transcript-prepend-anchor.ts)
- [ui/src/pages/chat/components/chat-transcript-projection-scale.test.ts](ui/src/pages/chat/components/chat-transcript-projection-scale.test.ts)
- [ui/src/pages/chat/components/chat-transcript-projection.ts](ui/src/pages/chat/components/chat-transcript-projection.ts)
- [ui/src/pages/chat/components/chat-transcript-resize-delivery.test.tsx](ui/src/pages/chat/components/chat-transcript-resize-delivery.test.tsx)
- [ui/src/pages/chat/components/chat-transcript-scroll-ownership.test.tsx](ui/src/pages/chat/components/chat-transcript-scroll-ownership.test.tsx)
- [ui/src/pages/chat/components/chat-transcript-search-state.ts](ui/src/pages/chat/components/chat-transcript-search-state.ts)
- [ui/src/pages/chat/components/chat-transcript-session.ts](ui/src/pages/chat/components/chat-transcript-session.ts)
- [ui/src/pages/chat/components/chat-transcript-stream-source.ts](ui/src/pages/chat/components/chat-transcript-stream-source.ts)
- [ui/src/pages/chat/components/chat-transcript-viewport-rect.ts](ui/src/pages/chat/components/chat-transcript-viewport-rect.ts)
- [ui/src/pages/chat/components/chat-transcript-virtualizer-host.ts](ui/src/pages/chat/components/chat-transcript-virtualizer-host.ts)
- [ui/src/pages/chat/components/chat-video-player.test.ts](ui/src/pages/chat/components/chat-video-player.test.ts)
- [ui/src/pages/chat/components/chat-video-player.tsx](ui/src/pages/chat/components/chat-video-player.tsx)
- [ui/src/pages/chat/components/session-diff-chrome.tsx](ui/src/pages/chat/components/session-diff-chrome.tsx)
- [ui/src/pages/chat/components/session-diff-copy.tsx](ui/src/pages/chat/components/session-diff-copy.tsx)
- [ui/src/pages/chat/components/session-diff-file-view.tsx](ui/src/pages/chat/components/session-diff-file-view.tsx)
- [ui/src/pages/chat/components/session-diff-menus.tsx](ui/src/pages/chat/components/session-diff-menus.tsx)
- [ui/src/pages/chat/components/session-diff-panel.browser.test.ts](ui/src/pages/chat/components/session-diff-panel.browser.test.ts)
- [ui/src/pages/chat/components/session-diff-panel.test.ts](ui/src/pages/chat/components/session-diff-panel.test.ts)
- [ui/src/pages/chat/components/session-diff-panel.tsx](ui/src/pages/chat/components/session-diff-panel.tsx)
- [ui/src/pages/chat/components/session-diff-presentation.ts](ui/src/pages/chat/components/session-diff-presentation.ts)
- [ui/src/pages/chat/components/session-diff-result-view.tsx](ui/src/pages/chat/components/session-diff-result-view.tsx)
- [ui/src/pages/chat/components/session-diff-tree.tsx](ui/src/pages/chat/components/session-diff-tree.tsx)
- [ui/src/pages/chat/components/session-discussion-panel.open-flow.test.ts](ui/src/pages/chat/components/session-discussion-panel.open-flow.test.ts)
- [ui/src/pages/chat/components/session-discussion-panel.test-support.ts](ui/src/pages/chat/components/session-discussion-panel.test-support.ts)
- [ui/src/pages/chat/components/session-discussion-panel.test.ts](ui/src/pages/chat/components/session-discussion-panel.test.ts)
- [ui/src/pages/chat/components/session-discussion-panel.tsx](ui/src/pages/chat/components/session-discussion-panel.tsx)
- [ui/src/pages/chat/composer-capability-catalog.ts](ui/src/pages/chat/composer-capability-catalog.ts)
- [ui/src/pages/chat/composer-capability-types.ts](ui/src/pages/chat/composer-capability-types.ts)
- [ui/src/pages/chat/initial-turn-handoff.ts](ui/src/pages/chat/initial-turn-handoff.ts)
- [ui/src/pages/chat/pending-session-create.tsx](ui/src/pages/chat/pending-session-create.tsx)
- [ui/src/pages/chat/scroll.test.ts](ui/src/pages/chat/scroll.test.ts)
- [ui/src/pages/chat/scroll.ts](ui/src/pages/chat/scroll.ts)
- [ui/src/pages/chat/session-snapshot-database.test.ts](ui/src/pages/chat/session-snapshot-database.test.ts)
- [ui/src/pages/chat/session-snapshot-database.ts](ui/src/pages/chat/session-snapshot-database.ts)
- [ui/src/pages/new-session/capabilities.ts](ui/src/pages/new-session/capabilities.ts)
- [ui/src/pages/new-session/draft-place-state.test.ts](ui/src/pages/new-session/draft-place-state.test.ts)
- [ui/src/pages/workboard/workboard-distribution.e2e.test.ts](ui/src/pages/workboard/workboard-distribution.e2e.test.ts)
- [ui/src/plugins/control-ui-capability.ts](ui/src/plugins/control-ui-capability.ts)
- [ui/src/plugins/control-ui-runtime.test.ts](ui/src/plugins/control-ui-runtime.test.ts)
- [ui/src/plugins/control-ui-runtime.ts](ui/src/plugins/control-ui-runtime.ts)
- [ui/src/styles/agent-emoji-picker.css](ui/src/styles/agent-emoji-picker.css)
- [ui/src/styles/chat/sharing-mobile.css](ui/src/styles/chat/sharing-mobile.css)
- [ui/src/styles/chat/sidebar-panels.css](ui/src/styles/chat/sidebar-panels.css)
- [ui/src/styles/layout.mobile.css](ui/src/styles/layout.mobile.css)
- [ui/src/styles/session-menu.css](ui/src/styles/session-menu.css)
- [ui/src/styles/sessions.css](ui/src/styles/sessions.css)

</details>



## Purpose and Scope

The Chat Surface is the central interactive pane of the OpenClaw browser-based Control UI (`ui/`). It provides a high-performance, responsive chat environment that handles live transcript streaming, message composition, file and media attachments, markdown rendering with streaming support, structured tool cards, multi-session split views, dynamic model picking, offline resilience, and realtime voice input.

This document details the internal architecture, data flows, key classes, and reactive components governing the Chat Surface subsystem.

Sources: `[ui/src/pages/chat/chat-view.tsx:1-56]()`, `[docs/web/control-ui/chat.md:1-12]()`

---

## Chat Surface Architecture & Component Hierarchy

The chat interface is coordinated through `ChatView` and `ChatPane` abstractions (`[ui/src/pages/chat/chat-view.tsx:26-53]`). It manages reactive state updates from the Gateway WebSocket client, orchestrating sub-components for the composer, message thread projection (`ChatThread`), virtualized scroll hosts, and split-pane layout containers.

Title: Natural Language Space to Code Entity Mapping for Chat Architecture
```mermaid
graph TD
    UserInteraction[/"Operator Chat Interaction"/] --> ControlUiShell["ControlUiShell"]
    ControlUiShell --> ChatView["ChatView (chat-view.tsx)"]
    ChatView --> ChatPaneHeader["ChatPaneHeader (chat-pane-header.ts)"]
    ChatView --> ChatThread["ChatThread (chat-thread-view.tsx)"]
    ChatThread --> ProjectTranscript["projectChatTranscript (chat-transcript-projection.ts)"]
    ProjectTranscript --> BuildItems["buildCachedChatItems (chat-thread.ts)"]
    BuildItems --> MarkdownEngine["MarkdownEngine (markdown.ts)"]

    classDef default stroke:#333,fill:#fff;
    class UserInteraction,ControlUiShell,ChatView,ChatPaneHeader,ChatThread,ProjectTranscript,BuildItems,MarkdownEngine default;
```

Sources: `[ui/src/pages/chat/chat-view.tsx:26-53]`, `[ui/src/pages/chat/chat-pane-header.ts:63-145]`, `[ui/src/pages/chat/components/chat-thread-view.tsx:77-110]`

---

## Transcript Projection, Virtualization & Thread Grouping

The chat thread manages large histories and real-time streaming tokens by projecting raw Gateway message events into structured `MessageGroup` instances (`[ui/src/pages/chat/components/chat-transcript-projection.ts:61-84]`). Virtualization and pagination manage viewport limits across long running sessions.

### Key Functions and Data Flow
1. **Raw Ingestion & Projection**: The Gateway streams chat history snapshots and incremental patches processed by `projectChatTranscript` (`[ui/src/pages/chat/components/chat-transcript-projection.ts:61-70]`).
2. **Item Building & Caching**: Raw messages and tool states are compiled via `buildCachedChatItems` (`[ui/src/pages/chat/components/chat-transcript-projection.ts:140-140]`).
3. **Grouping**: Consecutive messages sharing the same role and run ID are coalesced into collapsible blocks via `groupMessages`, determining visible content classification (`text`, `non-text`, or `none`) (`[ui/src/pages/chat/chat-view.test.ts:111-125]`).

Title: Natural Language Space to Code Entity Mapping for Transcript Flow
```mermaid
graph TD
    GatewayEvent[/"WebSocket Gateway Event Stream"/] --> Projector["projectChatTranscript (chat-transcript-projection.ts)"]
    Projector --> Builder["buildCachedChatItems (chat-thread.ts)"]
    Builder --> Grouping["groupMessages (chat-view.test.ts)"]
    Grouping --> ThreadView["ChatThread (chat-thread-view.tsx)"]
    ThreadView --> TranscriptLayout["ChatTranscriptLayout (chat-transcript-layout-solid.tsx)"]

    classDef default stroke:#333,fill:#fff;
    class GatewayEvent,Projector,Builder,Grouping,ThreadView,TranscriptLayout default;
```

Sources: `[ui/src/pages/chat/components/chat-transcript-projection.ts:61-154]`, `[ui/src/pages/chat/chat-view.test.ts:111-125]`, `[ui/src/pages/chat/components/chat-thread-view.tsx:77-140]`

---

## Composer, Attachments & File Editing

The composer component manages multi-line text entry, markdown shortcuts, file drop handling, comment attachments, and outbox queue management. 

### Key Capabilities
- **State & Draft Persistence**: Composer drafts and queued submissions are managed locally with structured layout shells and pending input navigations (`[ui/src/pages/chat/chat-view.tsx:87-135]`).
- **Slash Commands**: Typing `/` triggers command resolution via `buildFallbackSlashCommands` and `replaceSlashCommands` (`[ui/src/pages/chat/chat-view.test.ts:15-15]`).
- **Attachment Handoff**: Files dropped or pasted into the composer are registered through the attachment payload store (`[ui/src/pages/chat/chat-view.test.ts:28-38]`). Workspace files are read and previewed via `openSessionWorkspaceFile` (`[ui/src/pages/chat/components/session-workspace.ts:160-180]`).

Sources: `[ui/src/pages/chat/chat-view.tsx:87-135]`, `[ui/src/pages/chat/chat-view.test.ts:15-38]`, `[ui/src/pages/chat/components/chat-session-workspace.ts:160-180]`, `[docs/web/control-ui/chat.md:14-42]`

---

## Message Rendering, Subagents & Markdown Pipeline

Chat bubbles support rich markdown, code block syntax highlighting, table expansion, session link resolution, and file references.

### Subagents and Working Indicators
- While a turn is working and subagents are active, its working indicator reflects counts such as **3 subagents running** and updates dynamically as they finish (`[docs/web/control-ui/chat.md:84-88]` -> `[ui/src/pages/chat/chat-subagent-wait.ts]`).
- Child subagents show their name and current activity headline, persisting in launch order until completion (`[docs/web/control-ui/chat.md:90-97]`).
- Tool activity rows show semantic icons (envelope for messages, calendar clock for scheduled jobs, image generation icons, and puzzle icons for unknown tools) (`[docs/web/control-ui/chat.md:58-72]`).

Sources: `[ui/src/pages/chat/components/chat-thread-view.tsx:1-52]`, `[docs/web/control-ui/chat.md:58-97]`

---

## Tool Cards, Interactive State & Model Picker

When agents invoke tools, the chat surface renders structured **Tool Cards** reflecting execution parameters, progress updates, and inline approval gates.

### Key Functions
- **Model Picker & Account Controls**: Dropdown catalogs and plan selections are managed via model controls and account hooks (`[ui/src/pages/chat/chat-view.test.ts:43-47]` -> `[ui/src/pages/chat/components/chat-model-picker.test.support.tsx]`).
- **Tool Completion**: A tool stops showing **Running** upon completion, displaying **Outcome unknown** if success or failure cannot be explicitly resolved (`[docs/web/control-ui/chat.md:74-82]`).

Sources: `[docs/web/control-ui/chat.md:58-82]`, `[ui/src/pages/chat/chat-view.test.ts:43-47]`

---

## Split View, Panels & Navigation

The chat surface integrates with a rich side panel ecosystem and split views (Files, Terminal, Browser, Desktop, and Session Diffs).

- **Header Management**: `ChatPaneHeader` coordinates session metadata, inline approvals, subagent cancellation, and quick actions (`[ui/src/pages/chat/chat-pane-header.ts:63-145]`).
- **Workspace Diffs & Files**: Session workspaces track file modifications and support inline diff views via `SessionDiffPanel` (`[ui/src/pages/chat/components/session-diff-panel.test.ts:47-84]`).

Sources: `[ui/src/pages/chat/chat-pane-header.ts:63-145]`, `[ui/src/pages/chat/components/session-diff-panel.test.ts:47-84]`

---

## Offline, Reconnect & Warm Reload Behavior

Chat state persistence and connection handling ensure continuity across WebSocket disconnects and page reloads.

### Mechanisms
- **Warm Reload**: After successful authentication, the browser reopens its cached shell, sidebar, conversation, and drafts while the Gateway is unreachable (`[docs/web/control-ui/offline-and-reconnect.md:111-120]`).
- **Queued Session Changes**: Offline changes to session names, metadata, and message reactions are queued in-memory and synchronized upon reconnection (`[docs/web/control-ui/offline-and-reconnect.md:53-76]`).
- **Error Handling**: Connection drops and busy server states present automated status banners and countdowns without requiring manual credential re-entry (`[docs/web/control-ui/offline-and-reconnect.md:13-35]`).

Sources: `[docs/web/control-ui/offline-and-reconnect.md:13-120]`

---

