<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Control UI Testing, i18n & Performance · fetched 2026-11-19 -->

# Control UI Testing, i18n & Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/control-ui-manualImport-baseline.txt](config/control-ui-manualImport-baseline.txt)
- [config/control-ui-startup-budget-baseline.json](config/control-ui-startup-budget-baseline.json)
- [config/test-lines-allocations/control-ui-boot-precompression.txt](config/test-lines-allocations/control-ui-boot-precompression.txt)
- [config/test-lines-allocations/control-ui-compression-cost.txt](config/test-lines-allocations/control-ui-compression-cost.txt)
- [config/test-lines-allocations/control-ui-media-errors.txt](config/test-lines-allocations/control-ui-media-errors.txt)
- [config/test-lines-allocations/control-ui-media-http.txt](config/test-lines-allocations/control-ui-media-http.txt)
- [config/test-lines-allocations/control-ui-media-window.txt](config/test-lines-allocations/control-ui-media-window.txt)
- [config/test-lines-allocations/cron-one-shot-runtime-display.txt](config/test-lines-allocations/cron-one-shot-runtime-display.txt)
- [config/test-lines-allocations/readiness-transcript-witness.txt](config/test-lines-allocations/readiness-transcript-witness.txt)
- [config/test-lines-allocations/stop-held-history.txt](config/test-lines-allocations/stop-held-history.txt)
- [docs/web/control-ui/asset-delivery.md](docs/web/control-ui/asset-delivery.md)
- [docs/web/control-ui/development.md](docs/web/control-ui/development.md)
- [scripts/bench-control-ui-cold-load.md](scripts/bench-control-ui-cold-load.md)
- [scripts/bench-control-ui-cold-load.ts](scripts/bench-control-ui-cold-load.ts)
- [scripts/bench-control-ui-interactions.ts](scripts/bench-control-ui-interactions.ts)
- [scripts/bench-control-ui-media.ts](scripts/bench-control-ui-media.ts)
- [scripts/bench-control-ui-rich-boot.ts](scripts/bench-control-ui-rich-boot.ts)
- [scripts/check-control-ui-performance.mts](scripts/check-control-ui-performance.mts)
- [scripts/control-ui-mock-cron.ts](scripts/control-ui-mock-cron.ts)
- [scripts/lib/control-ui-bench-gateway-server.ts](scripts/lib/control-ui-bench-gateway-server.ts)
- [scripts/lib/control-ui-bench-proxy.ts](scripts/lib/control-ui-bench-proxy.ts)
- [scripts/lib/control-ui-bench-warm-state.ts](scripts/lib/control-ui-bench-warm-state.ts)
- [scripts/lib/control-ui-engine-action-scenarios.ts](scripts/lib/control-ui-engine-action-scenarios.ts)
- [scripts/lib/control-ui-engine-metrics.ts](scripts/lib/control-ui-engine-metrics.ts)
- [scripts/lib/control-ui-i18n-catalog.ts](scripts/lib/control-ui-i18n-catalog.ts)
- [scripts/lib/control-ui-interaction-scenarios.ts](scripts/lib/control-ui-interaction-scenarios.ts)
- [scripts/lib/control-ui-media-errors.ts](scripts/lib/control-ui-media-errors.ts)
- [scripts/lib/control-ui-media-observer.ts](scripts/lib/control-ui-media-observer.ts)
- [scripts/lib/control-ui-warm-reload-probe.ts](scripts/lib/control-ui-warm-reload-probe.ts)
- [scripts/perf/catalog-polling-measure.ts](scripts/perf/catalog-polling-measure.ts)
- [scripts/perf/control-ui-reload-fixture.ts](scripts/perf/control-ui-reload-fixture.ts)
- [src/gateway/control-ui-index.ts](src/gateway/control-ui-index.ts)
- [src/gateway/control-ui-route-preloads.ts](src/gateway/control-ui-route-preloads.ts)
- [src/gateway/control-ui.http.test.ts](src/gateway/control-ui.http.test.ts)
- [src/gateway/session-list-retention-scale.test.ts](src/gateway/session-list-retention-scale.test.ts)
- [test/scripts/control-ui-bench-gateway-server.test.ts](test/scripts/control-ui-bench-gateway-server.test.ts)
- [test/scripts/control-ui-cold-load-cli.test.ts](test/scripts/control-ui-cold-load-cli.test.ts)
- [test/scripts/control-ui-i18n.test.ts](test/scripts/control-ui-i18n.test.ts)
- [test/scripts/control-ui-media-errors.test.ts](test/scripts/control-ui-media-errors.test.ts)
- [test/scripts/control-ui-media-observer.test.ts](test/scripts/control-ui-media-observer.test.ts)
- [test/scripts/control-ui-performance.test.ts](test/scripts/control-ui-performance.test.ts)
- [test/test-audit-ledger.md](test/test-audit-ledger.md)
- [ui/config/control-ui-boot-modules.json](ui/config/control-ui-boot-modules.json)
- [ui/config/control-ui-chunking.ts](ui/config/control-ui-chunking.ts)
- [ui/config/control-ui-startup-assets.ts](ui/config/control-ui-startup-assets.ts)
- [ui/index.html](ui/index.html)
- [ui/scripts/bench-asset-compression.mts](ui/scripts/bench-asset-compression.mts)
- [ui/scripts/bench-gzip.mjs](ui/scripts/bench-gzip.mjs)
- [ui/src/app/control-ui-chunking.test.ts](ui/src/app/control-ui-chunking.test.ts)
- [ui/src/app/plugin-distributions.node.test.ts](ui/src/app/plugin-distributions.node.test.ts)
- [ui/src/app/theme-fonts.test.ts](ui/src/app/theme-fonts.test.ts)
- [ui/src/app/typography.ts](ui/src/app/typography.ts)
- [ui/src/app/vite-build.node.test.ts](ui/src/app/vite-build.node.test.ts)
- [ui/src/app/vite-config.node.test.ts](ui/src/app/vite-config.node.test.ts)
- [ui/src/app/vite-precompression.node.test.ts](ui/src/app/vite-precompression.node.test.ts)
- [ui/src/components/markdown-code-highlight-chunks.ts](ui/src/components/markdown-code-highlight-chunks.ts)
- [ui/src/components/session-progress-card.ts](ui/src/components/session-progress-card.ts)
- [ui/src/components/sidebar-attention-store.ts](ui/src/components/sidebar-attention-store.ts)
- [ui/src/components/solid/provider-usage.test.tsx](ui/src/components/solid/provider-usage.test.tsx)
- [ui/src/components/solid/provider-usage.tsx](ui/src/components/solid/provider-usage.tsx)
- [ui/src/components/solid/settings-select.test.tsx](ui/src/components/solid/settings-select.test.tsx)
- [ui/src/components/solid/settings-select.tsx](ui/src/components/solid/settings-select.tsx)
- [ui/src/e2e/chat-attachment-read-lifecycle.e2e.test.ts](ui/src/e2e/chat-attachment-read-lifecycle.e2e.test.ts)
- [ui/src/e2e/chat-composer-picker-layout.e2e.test.ts](ui/src/e2e/chat-composer-picker-layout.e2e.test.ts)
- [ui/src/e2e/chat-composer-redesign.e2e.test.ts](ui/src/e2e/chat-composer-redesign.e2e.test.ts)
- [ui/src/e2e/chat-model-controls.e2e.test.ts](ui/src/e2e/chat-model-controls.e2e.test.ts)
- [ui/src/e2e/command-palette-composition.e2e.test.ts](ui/src/e2e/command-palette-composition.e2e.test.ts)
- [ui/src/e2e/command-palette-images.e2e.test.ts](ui/src/e2e/command-palette-images.e2e.test.ts)
- [ui/src/e2e/control-ui-built-module.test-support.ts](ui/src/e2e/control-ui-built-module.test-support.ts)
- [ui/src/e2e/cron-one-shot-next-run.e2e.test.ts](ui/src/e2e/cron-one-shot-next-run.e2e.test.ts)
- [ui/src/e2e/cron-remove.e2e.test.ts](ui/src/e2e/cron-remove.e2e.test.ts)
- [ui/src/e2e/cron-run-feedback.e2e.test.ts](ui/src/e2e/cron-run-feedback.e2e.test.ts)
- [ui/src/e2e/cron-search.e2e.test.ts](ui/src/e2e/cron-search.e2e.test.ts)
- [ui/src/e2e/cron-validation-focus.e2e.test.ts](ui/src/e2e/cron-validation-focus.e2e.test.ts)
- [ui/src/e2e/team-scale-cold-load.e2e.test.ts](ui/src/e2e/team-scale-cold-load.e2e.test.ts)
- [ui/src/e2e/warm-history-subscription.e2e.test.ts](ui/src/e2e/warm-history-subscription.e2e.test.ts)
- [ui/src/i18n/.i18n/ar.meta.json](ui/src/i18n/.i18n/ar.meta.json)
- [ui/src/i18n/.i18n/ar.tm.jsonl](ui/src/i18n/.i18n/ar.tm.jsonl)
- [ui/src/i18n/.i18n/catalog-fallbacks.json](ui/src/i18n/.i18n/catalog-fallbacks.json)
- [ui/src/i18n/.i18n/de.meta.json](ui/src/i18n/.i18n/de.meta.json)
- [ui/src/i18n/.i18n/de.tm.jsonl](ui/src/i18n/.i18n/de.tm.jsonl)
- [ui/src/i18n/.i18n/es.meta.json](ui/src/i18n/.i18n/es.meta.json)
- [ui/src/i18n/.i18n/es.tm.jsonl](ui/src/i18n/.i18n/es.tm.jsonl)
- [ui/src/i18n/.i18n/fa.meta.json](ui/src/i18n/.i18n/fa.meta.json)
- [ui/src/i18n/.i18n/fa.tm.jsonl](ui/src/i18n/.i18n/fa.tm.jsonl)
- [ui/src/i18n/.i18n/fr.meta.json](ui/src/i18n/.i18n/fr.meta.json)
- [ui/src/i18n/.i18n/fr.tm.jsonl](ui/src/i18n/.i18n/fr.tm.jsonl)
- [ui/src/i18n/.i18n/hi.meta.json](ui/src/i18n/.i18n/hi.meta.json)
- [ui/src/i18n/.i18n/id.meta.json](ui/src/i18n/.i18n/id.meta.json)
- [ui/src/i18n/.i18n/it.meta.json](ui/src/i18n/.i18n/it.meta.json)
- [ui/src/i18n/.i18n/ja-JP.meta.json](ui/src/i18n/.i18n/ja-JP.meta.json)
- [ui/src/i18n/.i18n/ko.meta.json](ui/src/i18n/.i18n/ko.meta.json)
- [ui/src/i18n/.i18n/raw-copy-baseline.json](ui/src/i18n/.i18n/raw-copy-baseline.json)
- [ui/src/i18n/locales/en-chat-session-optional.ts](ui/src/i18n/locales/en-chat-session-optional.ts)
- [ui/src/i18n/locales/en-cron.ts](ui/src/i18n/locales/en-cron.ts)
- [ui/src/i18n/locales/en-session-people.ts](ui/src/i18n/locales/en-session-people.ts)
- [ui/src/i18n/locales/en.ts](ui/src/i18n/locales/en.ts)
- [ui/src/i18n/optional-english-loading.test.ts](ui/src/i18n/optional-english-loading.test.ts)
- [ui/src/lib/chat/chat-metadata-cache.ts](ui/src/lib/chat/chat-metadata-cache.ts)
- [ui/src/lib/chat/participant-colors.ts](ui/src/lib/chat/participant-colors.ts)
- [ui/src/lib/cron/action-feedback.test.ts](ui/src/lib/cron/action-feedback.test.ts)
- [ui/src/lib/cron/cron.test-support.ts](ui/src/lib/cron/cron.test-support.ts)
- [ui/src/lib/cron/decimal.ts](ui/src/lib/cron/decimal.ts)
- [ui/src/lib/cron/form-validation.test.ts](ui/src/lib/cron/form-validation.test.ts)
- [ui/src/lib/cron/form.ts](ui/src/lib/cron/form.ts)
- [ui/src/lib/cron/index.test.ts](ui/src/lib/cron/index.test.ts)
- [ui/src/lib/cron/index.ts](ui/src/lib/cron/index.ts)
- [ui/src/lib/cron/jobs-full.ts](ui/src/lib/cron/jobs-full.ts)
- [ui/src/lib/cron/jobs.ts](ui/src/lib/cron/jobs.ts)
- [ui/src/lib/cron/payload.ts](ui/src/lib/cron/payload.ts)
- [ui/src/lib/cron/read-retirement.test.ts](ui/src/lib/cron/read-retirement.test.ts)
- [ui/src/lib/cron/run-feedback.ts](ui/src/lib/cron/run-feedback.ts)
- [ui/src/lib/cron/state.ts](ui/src/lib/cron/state.ts)
- [ui/src/lib/cron/types.ts](ui/src/lib/cron/types.ts)
- [ui/src/lib/cron/webhook-url.test.ts](ui/src/lib/cron/webhook-url.test.ts)
- [ui/src/lib/motion/spring.test.ts](ui/src/lib/motion/spring.test.ts)
- [ui/src/lib/motion/spring.ts](ui/src/lib/motion/spring.ts)
- [ui/src/lib/session-pr-automation.ts](ui/src/lib/session-pr-automation.ts)
- [ui/src/lib/sessions/sidebar-list-churn.test.ts](ui/src/lib/sessions/sidebar-list-churn.test.ts)
- [ui/src/pages/agents/panel-cron.tsx](ui/src/pages/agents/panel-cron.tsx)
- [ui/src/pages/chat/chat-composer-height.browser.test.tsx](ui/src/pages/chat/chat-composer-height.browser.test.tsx)
- [ui/src/pages/chat/chat-composer-mobile.browser.test.tsx](ui/src/pages/chat/chat-composer-mobile.browser.test.tsx)
- [ui/src/pages/chat/chat-history-cursor.test.ts](ui/src/pages/chat/chat-history-cursor.test.ts)
- [ui/src/pages/chat/chat-history-held-gap.ts](ui/src/pages/chat/chat-history-held-gap.ts)
- [ui/src/pages/chat/chat-history-hydration.ts](ui/src/pages/chat/chat-history-hydration.ts)
- [ui/src/pages/chat/chat-history-state.ts](ui/src/pages/chat/chat-history-state.ts)
- [ui/src/pages/chat/chat-history-warm-startup.test.ts](ui/src/pages/chat/chat-history-warm-startup.test.ts)
- [ui/src/pages/chat/chat-history.inflight.test-support.ts](ui/src/pages/chat/chat-history.inflight.test-support.ts)
- [ui/src/pages/chat/chat-history.test.ts](ui/src/pages/chat/chat-history.test.ts)
- [ui/src/pages/chat/chat-metadata-session-facts.test.ts](ui/src/pages/chat/chat-metadata-session-facts.test.ts)
- [ui/src/pages/chat/chat-page-snapshot-custody.test.ts](ui/src/pages/chat/chat-page-snapshot-custody.test.ts)
- [ui/src/pages/chat/chat-pane-render.ts](ui/src/pages/chat/chat-pane-render.ts)
- [ui/src/pages/chat/chat-pane-sharing-operations.ts](ui/src/pages/chat/chat-pane-sharing-operations.ts)
- [ui/src/pages/chat/chat-pane-snapshot-hydration.test.ts](ui/src/pages/chat/chat-pane-snapshot-hydration.test.ts)
- [ui/src/pages/chat/components/chat-composer-dom.ts](ui/src/pages/chat/components/chat-composer-dom.ts)
- [ui/src/pages/chat/components/chat-composer-mobile-interaction.tsx](ui/src/pages/chat/components/chat-composer-mobile-interaction.tsx)
- [ui/src/pages/chat/components/chat-composer-types.ts](ui/src/pages/chat/components/chat-composer-types.ts)
- [ui/src/pages/chat/components/chat-composer-view.tsx](ui/src/pages/chat/components/chat-composer-view.tsx)
- [ui/src/pages/chat/components/chat-composer-width-ref.tsx](ui/src/pages/chat/components/chat-composer-width-ref.tsx)
- [ui/src/pages/chat/components/chat-message-media-lifecycle.test.tsx](ui/src/pages/chat/components/chat-message-media-lifecycle.test.tsx)
- [ui/src/pages/chat/components/chat-picker-overlay.ts](ui/src/pages/chat/components/chat-picker-overlay.ts)
- [ui/src/pages/chat/components/chat-session-sharing-content.tsx](ui/src/pages/chat/components/chat-session-sharing-content.tsx)
- [ui/src/pages/chat/components/chat-sidebar-editor-menu.test.tsx](ui/src/pages/chat/components/chat-sidebar-editor-menu.test.tsx)
- [ui/src/pages/chat/components/chat-sidebar-editor-menu.tsx](ui/src/pages/chat/components/chat-sidebar-editor-menu.tsx)
- [ui/src/pages/chat/components/chat-subagents-native.tsx](ui/src/pages/chat/components/chat-subagents-native.tsx)
- [ui/src/pages/chat/route-snapshot.test.ts](ui/src/pages/chat/route-snapshot.test.ts)
- [ui/src/pages/chat/session-message-cache.test.ts](ui/src/pages/chat/session-message-cache.test.ts)
- [ui/src/pages/chat/session-message-cache.ts](ui/src/pages/chat/session-message-cache.ts)
- [ui/src/pages/chat/session-prefetch-lifecycle.test.ts](ui/src/pages/chat/session-prefetch-lifecycle.test.ts)
- [ui/src/pages/chat/session-prefetch.test.ts](ui/src/pages/chat/session-prefetch.test.ts)
- [ui/src/pages/chat/session-prefetch.ts](ui/src/pages/chat/session-prefetch.ts)
- [ui/src/pages/chat/session-sidebar-snapshot.ts](ui/src/pages/chat/session-sidebar-snapshot.ts)
- [ui/src/pages/chat/session-snapshot-prewarm.test.ts](ui/src/pages/chat/session-snapshot-prewarm.test.ts)
- [ui/src/pages/chat/session-snapshot-prewarm.ts](ui/src/pages/chat/session-snapshot-prewarm.ts)
- [ui/src/pages/chat/session-snapshot-store.test.ts](ui/src/pages/chat/session-snapshot-store.test.ts)
- [ui/src/pages/chat/session-snapshot-store.ts](ui/src/pages/chat/session-snapshot-store.ts)
- [ui/src/pages/chat/session-snapshot-write.test.ts](ui/src/pages/chat/session-snapshot-write.test.ts)
- [ui/src/pages/cloud-workers/cloud-worker-snapshot-rows.tsx](ui/src/pages/cloud-workers/cloud-worker-snapshot-rows.tsx)
- [ui/src/pages/config/appearance-background-state.ts](ui/src/pages/config/appearance-background-state.ts)
- [ui/src/pages/config/appearance-background.browser.test.tsx](ui/src/pages/config/appearance-background.browser.test.tsx)
- [ui/src/pages/config/appearance-background.tsx](ui/src/pages/config/appearance-background.tsx)
- [ui/src/pages/config/meeting-capture.test.tsx](ui/src/pages/config/meeting-capture.test.tsx)
- [ui/src/pages/config/meeting-capture.tsx](ui/src/pages/config/meeting-capture.tsx)
- [ui/src/pages/config/session-storage.test.tsx](ui/src/pages/config/session-storage.test.tsx)
- [ui/src/pages/config/session-storage.tsx](ui/src/pages/config/session-storage.tsx)
- [ui/src/pages/config/settings-select-row.tsx](ui/src/pages/config/settings-select-row.tsx)
- [ui/src/pages/config/settings-status.ts](ui/src/pages/config/settings-status.ts)
- [ui/src/pages/config/view-appearance-background.browser.test.tsx](ui/src/pages/config/view-appearance-background.browser.test.tsx)
- [ui/src/pages/config/view-appearance-background.tsx](ui/src/pages/config/view-appearance-background.tsx)
- [ui/src/pages/cron/cron-page-presentation.ts](ui/src/pages/cron/cron-page-presentation.ts)
- [ui/src/pages/cron/cron-page-state.ts](ui/src/pages/cron/cron-page-state.ts)
- [ui/src/pages/cron/cron-page.catalog-notifications.test.ts](ui/src/pages/cron/cron-page.catalog-notifications.test.ts)
- [ui/src/pages/cron/cron-page.lifecycle.test.ts](ui/src/pages/cron/cron-page.lifecycle.test.ts)
- [ui/src/pages/cron/cron-page.test.ts](ui/src/pages/cron/cron-page.test.ts)
- [ui/src/pages/cron/cron-page.tsx](ui/src/pages/cron/cron-page.tsx)
- [ui/src/pages/cron/event-editor.ts](ui/src/pages/cron/event-editor.ts)
- [ui/src/pages/cron/event-source.test.ts](ui/src/pages/cron/event-source.test.ts)
- [ui/src/pages/cron/form-suggestions.test.ts](ui/src/pages/cron/form-suggestions.test.ts)
- [ui/src/pages/cron/route.tsx](ui/src/pages/cron/route.tsx)
- [ui/src/pages/cron/view-controls.tsx](ui/src/pages/cron/view-controls.tsx)
- [ui/src/pages/cron/view-detail.tsx](ui/src/pages/cron/view-detail.tsx)
- [ui/src/pages/cron/view-fields.tsx](ui/src/pages/cron/view-fields.tsx)
- [ui/src/pages/cron/view-job-status.tsx](ui/src/pages/cron/view-job-status.tsx)
- [ui/src/pages/cron/view-jobs-filter.tsx](ui/src/pages/cron/view-jobs-filter.tsx)
- [ui/src/pages/cron/view-list.tsx](ui/src/pages/cron/view-list.tsx)
- [ui/src/pages/cron/view-one-shot-runtime.test.tsx](ui/src/pages/cron/view-one-shot-runtime.test.tsx)
- [ui/src/pages/cron/view-props.ts](ui/src/pages/cron/view-props.ts)
- [ui/src/pages/cron/view-reactivity.test.tsx](ui/src/pages/cron/view-reactivity.test.tsx)
- [ui/src/pages/cron/view-runs.tsx](ui/src/pages/cron/view-runs.tsx)
- [ui/src/pages/cron/view-schedule.tsx](ui/src/pages/cron/view-schedule.tsx)
- [ui/src/pages/cron/view-types.ts](ui/src/pages/cron/view-types.ts)
- [ui/src/pages/cron/view.test-support.ts](ui/src/pages/cron/view.test-support.ts)
- [ui/src/pages/cron/view.test.ts](ui/src/pages/cron/view.test.ts)
- [ui/src/pages/cron/view.tsx](ui/src/pages/cron/view.tsx)
- [ui/src/pages/labs/labs-page.test.tsx](ui/src/pages/labs/labs-page.test.tsx)
- [ui/src/pages/labs/labs-page.tsx](ui/src/pages/labs/labs-page.tsx)
- [ui/src/pages/labs/labs-registry.ts](ui/src/pages/labs/labs-registry.ts)
- [ui/src/pages/model-providers/account-usage.test.tsx](ui/src/pages/model-providers/account-usage.test.tsx)
- [ui/src/pages/secrets/secrets.e2e.test.ts](ui/src/pages/secrets/secrets.e2e.test.ts)
- [ui/src/pages/workboard/workboard-native-bundle.e2e.test.ts](ui/src/pages/workboard/workboard-native-bundle.e2e.test.ts)
- [ui/src/pages/workboard/workboard-routing.e2e.test.ts](ui/src/pages/workboard/workboard-routing.e2e.test.ts)
- [ui/src/pages/workboard/workboard-status-persistence.e2e.test.ts](ui/src/pages/workboard/workboard-status-persistence.e2e.test.ts)
- [ui/src/pages/workboard/workboard.e2e.test-support.ts](ui/src/pages/workboard/workboard.e2e.test-support.ts)
- [ui/src/pages/workboard/workboard.e2e.test.ts](ui/src/pages/workboard/workboard.e2e.test.ts)
- [ui/src/styles/chat/composer-mobile.css](ui/src/styles/chat/composer-mobile.css)
- [ui/src/styles/cron.css](ui/src/styles/cron.css)
- [ui/src/styles/model-setup.css](ui/src/styles/model-setup.css)
- [ui/src/test-helpers/control-ui-cold-load-probe-init.ts](ui/src/test-helpers/control-ui-cold-load-probe-init.ts)
- [ui/src/test-helpers/control-ui-cold-load-probes.browser.test.ts](ui/src/test-helpers/control-ui-cold-load-probes.browser.test.ts)
- [ui/src/test-helpers/control-ui-cold-load-probes.ts](ui/src/test-helpers/control-ui-cold-load-probes.ts)
- [ui/src/test-helpers/control-ui-duplicate-read-fixture.ts](ui/src/test-helpers/control-ui-duplicate-read-fixture.ts)
- [ui/src/test-helpers/control-ui-e2e-controls.ts](ui/src/test-helpers/control-ui-e2e-controls.ts)
- [ui/src/test-helpers/control-ui-e2e.deferral.test.ts](ui/src/test-helpers/control-ui-e2e.deferral.test.ts)
- [ui/src/test-helpers/control-ui-instance-resource-fixture.ts](ui/src/test-helpers/control-ui-instance-resource-fixture.ts)
- [ui/src/test-helpers/control-ui-instance-resource-probe.ts](ui/src/test-helpers/control-ui-instance-resource-probe.ts)
- [ui/src/test-helpers/control-ui-mock-session-subscriptions.ts](ui/src/test-helpers/control-ui-mock-session-subscriptions.ts)
- [ui/src/test-helpers/control-ui-team-scale-config.ts](ui/src/test-helpers/control-ui-team-scale-config.ts)
- [ui/src/test-helpers/control-ui-team-scale-fixture.test.ts](ui/src/test-helpers/control-ui-team-scale-fixture.test.ts)
- [ui/src/test-helpers/control-ui-team-scale-fixture.ts](ui/src/test-helpers/control-ui-team-scale-fixture.ts)
- [ui/src/test-helpers/control-ui-team-scale-history-fixture.ts](ui/src/test-helpers/control-ui-team-scale-history-fixture.ts)
- [ui/src/test-helpers/control-ui-team-scale-inventory.ts](ui/src/test-helpers/control-ui-team-scale-inventory.ts)
- [ui/src/test-helpers/control-ui-transcript-paint.browser.test.ts](ui/src/test-helpers/control-ui-transcript-paint.browser.test.ts)
- [ui/vite.config.ts](ui/vite.config.ts)
- [ui/vitest.config.ts](ui/vitest.config.ts)

</details>



This page documents the end-to-end (E2E) testing infrastructure, internationalization (i18n) localization catalogs, translation memory, cold-load and interaction benchmarks, and the startup performance budget enforcement mechanism utilized by the Control UI within OpenClaw.

---

## 1. Control UI End-to-End Harness & Browser Tests

The Control UI E2E testing framework uses Playwright coupled with custom test fixtures, mocking harnesses, and routing helpers defined in `ui/src/test-helpers/control-ui-e2e.ts` [scripts/bench-control-ui-cold-load.ts:40-59](). It provides deterministic navigation, cold fixture routing, session path construction, and router readiness polling across isolated test shards configured in `test/vitest/vitest.ui-e2e.config.ts` [test/vitest/vitest.ui-e2e.config.ts:1-125]().

### Key Test Helpers & Sharding Architecture

- `controlUiSessionPath(sessionKey, basePath, namespace)`: Constructs the canonical session path for chat or dashboard namespaces.
- `controlUiSessionUrl(baseUrl, sessionKey, namespace)`: Builds an absolute URL for cold fixture navigation without relying on warm client-side cache.
- `navigateToControlUiSession(page, sessionKey)`: Evaluates the `openclaw-app` runtime context on the page, drives programmatic navigation, and awaits visibility of the target `openclaw-chat-pane`.
- `waitForControlUiRoute(page, target)`: Waits for the single-page application router state (`openclaw-app`) to commit a specific route successfully, handling heavy Chromium CI host latencies via configurable timeouts.
- `uiE2ePrivateServerTestFiles`: Defines test files that own their isolated HTTP server instances instead of leasing the global production bundle worker cache [test/vitest/vitest.ui-e2e.config.ts:29-96]().

Title: Control UI Test Navigation Concepts to Code Entities
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
      A["Test Client Navigation"] --> B["Session Route Resolver"]
      B --> C["Router State Verification"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
      D["ui/src/test-helpers/control-ui-e2e.ts:navigateToControlUiSession"] --> E["ui/src/test-helpers/control-ui-e2e.ts:controlUiSessionPath"]
      E --> F["ui/src/test-helpers/control-ui-e2e.ts:waitForControlUiRoute"]
    end

    Natural_Language_Space ==> Code_Entity_Space
```

Sources: `ui/src/test-helpers/control-ui-e2e.ts`, `test/vitest/vitest.ui-e2e.config.ts`, `scripts/bench-control-ui-cold-load.ts`

---

## 2. Localization Catalogs & Translation Memory (i18n)

Control UI multi-language support is driven by a localized catalog and translation memory system residing under `ui/src/i18n/.i18n/`. Each locale maintains metadata files (`*.meta.json`) and translation memory line-delimited JSON files (`*.tm.jsonl`). Startup English strings and namespace anchors are structured in `ui/src/i18n/locales/en.ts` [ui/src/i18n/locales/en.ts:1-2005]().

### Catalog Structure & Metadata

Metadata files track synchronization against source strings via a cryptographic `sourceHash`, total key counts, and active translation workflows:

- `ui/src/i18n/.i18n/de.meta.json` [ui/src/i18n/.i18n/de.meta.json:1-9]()
- `ui/src/i18n/.i18n/es.meta.json` []()
- `ui/src/i18n/.i18n/ar.meta.json` [ui/src/i18n/.i18n/ar.meta.json:1-9]()
- `ui/src/i18n/.i18n/it.meta.json` [ui/src/i18n/.i18n/it.meta.json:1-9]()
- `ui/src/i18n/.i18n/fa.meta.json` []()
- `ui/src/i18n/.i18n/fr.meta.json` []()
- `ui/src/i18n/.i18n/hi.meta.json` []()
- `ui/src/i18n/.i18n/id.meta.json` [ui/src/i18n/.i18n/id.meta.json:1-9]()
- `ui/src/i18n/.i18n/ja-JP.meta.json` [ui/src/i18n/.i18n/ja-JP.meta.json:1-9]()
- `ui/src/i18n/.i18n/ko.meta.json` [ui/src/i18n/.i18n/ko.meta.json:1-9]()
- `ui/src/i18n/.i18n/catalog-fallbacks.json` []()

Each locale JSON metadata file conforms to the following schema structure:

```json
{
  "fallbackKeys": [],
  "generatedAt": "2026-10-31T07:21:25.244Z",
  "locale": "ja-JP",
  "sourceHash": "2f27ed190813a98bd5a17e67a0c40350c4750488655f55096d70ce894f22edaf",
  "totalKeys": 11592,
  "translatedKeys": 11592,
  "workflow": 1
}
```[ui/src/i18n/.i18n/ja-JP.meta.json:1-9]()

Translation memory is serialized in `*.tm.jsonl` files, mapping segment IDs and cache keys to translated source strings, text hashes, and update timestamps.

Title: Localization Pipeline Mapping to i18n Metadata Entities
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
      L1["Source String Extract"] --> L2["Translation Memory Match"]
      L2 --> L3["Locale Catalog Generation"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
      M1["ui/src/i18n/locales/en.ts"] --> M2["ui/src/i18n/.i18n/ja-JP.meta.json"]
      M2 --> M3["ui/src/i18n/.i18n/de.tm.jsonl"]
    end

    Natural_Language_Space ==> Code_Entity_Space
```

Sources: `ui/src/i18n/locales/en.ts`, `ui/src/i18n/.i18n/ja-JP.meta.json`, `ui/src/i18n/.i18n/ar.meta.json`, `ui/src/i18n/.i18n/it.meta.json`, `ui/src/i18n/.i18n/id.meta.json`, `ui/src/i18n/.i18n/ko.meta.json`

---

## 3. Cold-Load & Interaction Benchmarks

Performance validation relies on rigorous benchmarking scripts under `scripts/bench-control-ui-cold-load.ts` and documentation in `scripts/bench-control-ui-cold-load.md` [scripts/bench-control-ui-cold-load.md:1-112]().

### Benchmark Modes & Profiling Features

- **Low-Memory Profile (`--low-memory`)**: Starts Chromium in low-end-device mode with a 128 MiB V8 old-generation heap limit to simulate constraint devices [scripts/bench-control-ui-cold-load.md:3-9]().
- **Network & CPU Throttling**: Supports `--network-latency-ms`, `--download-kbps`, and `--cpu-throttle` flags to isolate bundle transport from execution overhead [scripts/bench-control-ui-cold-load.md:5-9]().
- **Matrix Coverage**: Evaluates routes (`chat`, `new`, `sessions`, `settings`), themes (`light`, `dark`), and viewports (`desktop`, `mobile`) [scripts/bench-control-ui-cold-load.md:22-34]().
- **CPU Profiling (`--cpu-profile`)**: Employs Playwright CDP sessions to record source-mapped V8 CPU profiles, distinguishing renderer descheduling from task CPU via `--thread-cpu-time` [scripts/bench-control-ui-cold-load.ts:1-18]().

Sources: `scripts/bench-control-ui-cold-load.ts`, `scripts/bench-control-ui-cold-load.md`

---

## 4. Startup Performance Budget Checks

To prevent bundle bloat in the browser-facing asset delivery chain, OpenClaw enforces strict startup performance budget checks via `scripts/check-control-ui-performance.mts`, `ui/config/control-ui-boot-modules.json`, and `ui/config/control-ui-chunking.ts` [scripts/check-control-ui-performance.mts:1-83]().

### Budget Thresholds & Chunk Partitioning

The `controlUiPerformanceBudgets` object defines explicit ceilings for JavaScript/CSS request counts, raw sizes, and gzip compressed asset footprints [scripts/check-control-ui-performance.mts:41-83]().

| Metric Key | Budget Limit | Description |
| :--- | :--- | :--- |
| `startupJsRequests` | 7 requests | Eager/route initial request partition over HTTP/1.1 [scripts/check-control-ui-performance.mts:44]() |
| `chatBootJsRequests` | 20 requests | Total requests required to bootstrap Chat route [scripts/check-control-ui-performance.mts:45]() |
| `startupJsGzipBytes` | 325,131 B | Maximum gzip size for startup JS bundle [scripts/check-control-ui-performance.mts:59]() |
| `largestJsGzipBytes` | 571,274 B | Ceiling for the largest single application JS chunk [scripts/check-control-ui-performance.mts:65]() |
| `totalCssGzipBytes` | 309,366 B | Aggregate CSS gzip size across all sheets [scripts/check-control-ui-performance.mts:78]() |

Module partitioning and stable chunk naming are managed by `controlUiStableChunkName` in `ui/config/control-ui-chunking.ts` [ui/config/control-ui-chunking.ts:78-143](), ensuring that shared sandbox runtimes, dialogs, and route-specific components load lazily without inflating the core bundle [ui/config/control-ui-chunking.ts:81-92]().

Sources: `scripts/check-control-ui-performance.mts`, `ui/config/control-ui-boot-modules.json`, `ui/config/control-ui-chunking.ts`

---

