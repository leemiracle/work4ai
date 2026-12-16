<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Performance Benchmarks & Perf Harnesses · fetched 2026-11-19 -->

# Performance Benchmarks & Perf Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/control-ui-e2e/references/interaction-performance.md](.agents/skills/control-ui-e2e/references/interaction-performance.md)
- [.agents/skills/solid/SKILL.md](.agents/skills/solid/SKILL.md)
- [.agents/skills/solid/references/idioms.md](.agents/skills/solid/references/idioms.md)
- [.agents/skills/solid/references/lessons.md](.agents/skills/solid/references/lessons.md)
- [.agents/skills/solid/references/performance.md](.agents/skills/solid/references/performance.md)
- [.agents/skills/solid/references/refactor-checklist.md](.agents/skills/solid/references/refactor-checklist.md)
- [.agents/skills/telegram-e2e-userbot/scripts/user-proof-ownership.test.py](.agents/skills/telegram-e2e-userbot/scripts/user-proof-ownership.test.py)
- [config/control-ui-flush-baseline.txt](config/control-ui-flush-baseline.txt)
- [config/control-ui-manualImport-baseline.txt](config/control-ui-manualImport-baseline.txt)
- [config/test-lines-allocations/control-ui-blink-checkpoint.txt](config/test-lines-allocations/control-ui-blink-checkpoint.txt)
- [config/test-lines-allocations/control-ui-media-errors.txt](config/test-lines-allocations/control-ui-media-errors.txt)
- [config/test-lines-allocations/control-ui-media-http.txt](config/test-lines-allocations/control-ui-media-http.txt)
- [config/test-lines-allocations/control-ui-media-window.txt](config/test-lines-allocations/control-ui-media-window.txt)
- [config/test-lines-allocations/readiness-transcript-witness.txt](config/test-lines-allocations/readiness-transcript-witness.txt)
- [config/test-lines-allocations/sandbox-warm-reuse.txt](config/test-lines-allocations/sandbox-warm-reuse.txt)
- [config/test-lines-allocations/session-members-profile-admission.txt](config/test-lines-allocations/session-members-profile-admission.txt)
- [config/test-lines-allocations/session-row-prepared-state.txt](config/test-lines-allocations/session-row-prepared-state.txt)
- [config/test-lines-allocations/session-search-sigma-matching.txt](config/test-lines-allocations/session-search-sigma-matching.txt)
- [config/test-lines-allocations/sidebar-all-row-facts.txt](config/test-lines-allocations/sidebar-all-row-facts.txt)
- [config/test-lines-allocations/stop-held-history.txt](config/test-lines-allocations/stop-held-history.txt)
- [extensions/canvas/package.json](extensions/canvas/package.json)
- [extensions/clawrouter/package.json](extensions/clawrouter/package.json)
- [extensions/nostr/package.json](extensions/nostr/package.json)
- [extensions/whatsapp/package.json](extensions/whatsapp/package.json)
- [extensions/workboard/package.json](extensions/workboard/package.json)
- [extensions/x/package.json](extensions/x/package.json)
- [scripts/README.md](scripts/README.md)
- [scripts/bench-control-ui-chat-actions.md](scripts/bench-control-ui-chat-actions.md)
- [scripts/bench-control-ui-cold-load.md](scripts/bench-control-ui-cold-load.md)
- [scripts/bench-control-ui-cold-load.ts](scripts/bench-control-ui-cold-load.ts)
- [scripts/bench-control-ui-engines.ts](scripts/bench-control-ui-engines.ts)
- [scripts/bench-control-ui-media.ts](scripts/bench-control-ui-media.ts)
- [scripts/bench-control-ui-reconnect.ts](scripts/bench-control-ui-reconnect.ts)
- [scripts/check-changed.mts](scripts/check-changed.mts)
- [scripts/check-control-ui-controllers.mts](scripts/check-control-ui-controllers.mts)
- [scripts/control-ui-solid-inventory.mts](scripts/control-ui-solid-inventory.mts)
- [scripts/lib/control-ui-bench-gateway-server.ts](scripts/lib/control-ui-bench-gateway-server.ts)
- [scripts/lib/control-ui-bench-warm-state.ts](scripts/lib/control-ui-bench-warm-state.ts)
- [scripts/lib/control-ui-chat-message-scenarios.ts](scripts/lib/control-ui-chat-message-scenarios.ts)
- [scripts/lib/control-ui-chat-panel-scenarios.ts](scripts/lib/control-ui-chat-panel-scenarios.ts)
- [scripts/lib/control-ui-cold-load-trace.ts](scripts/lib/control-ui-cold-load-trace.ts)
- [scripts/lib/control-ui-engine-action-timing.ts](scripts/lib/control-ui-engine-action-timing.ts)
- [scripts/lib/control-ui-engine-boot-scenarios.ts](scripts/lib/control-ui-engine-boot-scenarios.ts)
- [scripts/lib/control-ui-engine-streaming-scenarios.ts](scripts/lib/control-ui-engine-streaming-scenarios.ts)
- [scripts/lib/control-ui-interaction-trace.ts](scripts/lib/control-ui-interaction-trace.ts)
- [scripts/lib/control-ui-media-errors.ts](scripts/lib/control-ui-media-errors.ts)
- [scripts/lib/control-ui-media-observer.ts](scripts/lib/control-ui-media-observer.ts)
- [scripts/lib/control-ui-streaming-fixture.ts](scripts/lib/control-ui-streaming-fixture.ts)
- [scripts/lib/control-ui-streaming-reply.ts](scripts/lib/control-ui-streaming-reply.ts)
- [scripts/lib/control-ui-streaming-statistics.ts](scripts/lib/control-ui-streaming-statistics.ts)
- [scripts/lib/control-ui-warm-reload-probe.ts](scripts/lib/control-ui-warm-reload-probe.ts)
- [scripts/lib/gateway-bench-diagnostics.ts](scripts/lib/gateway-bench-diagnostics.ts)
- [scripts/lib/gateway-bench-profile-preload.ts](scripts/lib/gateway-bench-profile-preload.ts)
- [scripts/lib/gateway-bench-profile.ts](scripts/lib/gateway-bench-profile.ts)
- [scripts/perf/README.md](scripts/perf/README.md)
- [scripts/perf/session-array-encoding.ts](scripts/perf/session-array-encoding.ts)
- [scripts/perf/session-event-ancestors-measure.ts](scripts/perf/session-event-ancestors-measure.ts)
- [scripts/perf/session-event-envelope-measure.ts](scripts/perf/session-event-envelope-measure.ts)
- [scripts/perf/session-event-field-order.ts](scripts/perf/session-event-field-order.ts)
- [scripts/perf/session-involvement-measure.ts](scripts/perf/session-involvement-measure.ts)
- [scripts/perf/session-list-partition-measure.ts](scripts/perf/session-list-partition-measure.ts)
- [scripts/perf/session-list-search-measure.ts](scripts/perf/session-list-search-measure.ts)
- [scripts/perf/session-prepared-list-measure.ts](scripts/perf/session-prepared-list-measure.ts)
- [scripts/perf/session-row-churn-pair.py](scripts/perf/session-row-churn-pair.py)
- [scripts/perf/session-row-churn-probe.ts](scripts/perf/session-row-churn-probe.ts)
- [scripts/perf/session-row-churn-summary.py](scripts/perf/session-row-churn-summary.py)
- [scripts/perf/session-row-index-measure.ts](scripts/perf/session-row-index-measure.ts)
- [scripts/perf/session-row-lineage-measure.ts](scripts/perf/session-row-lineage-measure.ts)
- [scripts/perf/session-row-prepared-state-measure.ts](scripts/perf/session-row-prepared-state-measure.ts)
- [scripts/perf/session-row-retention-measure.ts](scripts/perf/session-row-retention-measure.ts)
- [scripts/perf/session-selection-facts-measure.ts](scripts/perf/session-selection-facts-measure.ts)
- [scripts/perf/sidebar-fact-sharing-measure.ts](scripts/perf/sidebar-fact-sharing-measure.ts)
- [scripts/perf/sidebar-presentation-measure.ts](scripts/perf/sidebar-presentation-measure.ts)
- [scripts/perf/subagent-liveness-measure.ts](scripts/perf/subagent-liveness-measure.ts)
- [scripts/perf/team-shape-extras.ts](scripts/perf/team-shape-extras.ts)
- [scripts/perf/team-shape-fixture.ts](scripts/perf/team-shape-fixture.ts)
- [scripts/perf/team-shape-restart-provider.ts](scripts/perf/team-shape-restart-provider.ts)
- [scripts/perf/team-shape-restart-report.ts](scripts/perf/team-shape-restart-report.ts)
- [scripts/perf/team-shape-restart-stress.ts](scripts/perf/team-shape-restart-stress.ts)
- [scripts/perf/team-shape-sessions.ts](scripts/perf/team-shape-sessions.ts)
- [scripts/perf/team-shape-stress-fixture.ts](scripts/perf/team-shape-stress-fixture.ts)
- [scripts/perf/team-shape-stress-loader.mjs](scripts/perf/team-shape-stress-loader.mjs)
- [scripts/perf/team-shape-stress-report.ts](scripts/perf/team-shape-stress-report.ts)
- [scripts/perf/team-shape-stress-telemetry.ts](scripts/perf/team-shape-stress-telemetry.ts)
- [scripts/perf/team-shape-stress.md](scripts/perf/team-shape-stress.md)
- [scripts/perf/team-shape-stress.ts](scripts/perf/team-shape-stress.ts)
- [scripts/perf/transcript-broadcast-measure.ts](scripts/perf/transcript-broadcast-measure.ts)
- [scripts/run-lint.mts](scripts/run-lint.mts)
- [src/agents/cli-credentials.test.ts](src/agents/cli-credentials.test.ts)
- [src/agents/cli-runner/history-boundary.incognito.test.ts](src/agents/cli-runner/history-boundary.incognito.test.ts)
- [src/agents/cli-runner/history-boundary.native-login.test.ts](src/agents/cli-runner/history-boundary.native-login.test.ts)
- [src/agents/cli-runner/prepare-native-history.test.ts](src/agents/cli-runner/prepare-native-history.test.ts)
- [src/agents/subagents/registry/subagent-liveness.owner-integration.test.ts](src/agents/subagents/registry/subagent-liveness.owner-integration.test.ts)
- [src/agents/subagents/registry/subagent-run-generation.ts](src/agents/subagents/registry/subagent-run-generation.ts)
- [src/agents/subagents/registry/subagent-run-liveness.test.ts](src/agents/subagents/registry/subagent-run-liveness.test.ts)
- [src/agents/subagents/registry/subagent-run-liveness.ts](src/agents/subagents/registry/subagent-run-liveness.ts)
- [src/agents/subagents/registry/subagent-session-metrics.ts](src/agents/subagents/registry/subagent-session-metrics.ts)
- [src/config/sessions/session-suggestion-store.test.ts](src/config/sessions/session-suggestion-store.test.ts)
- [src/gateway/control-ui-session-path-resolve.test.ts](src/gateway/control-ui-session-path-resolve.test.ts)
- [src/gateway/gateway.sessions-list-provider-reload.e2e.test.ts](src/gateway/gateway.sessions-list-provider-reload.e2e.test.ts)
- [src/gateway/server-chat-lifecycle-publication.ts](src/gateway/server-chat-lifecycle-publication.ts)
- [src/gateway/server-methods/models-session.test.ts](src/gateway/server-methods/models-session.test.ts)
- [src/gateway/server-methods/models.ts](src/gateway/server-methods/models.ts)
- [src/gateway/server-methods/session-placement-read-projection.ts](src/gateway/server-methods/session-placement-read-projection.ts)
- [src/gateway/server-methods/sessions-search-projected.ts](src/gateway/server-methods/sessions-search-projected.ts)
- [src/gateway/server-methods/sessions-sharing-identities.ts](src/gateway/server-methods/sessions-sharing-identities.ts)
- [src/gateway/server-methods/sessions-sharing.identities.test.ts](src/gateway/server-methods/sessions-sharing.identities.test.ts)
- [src/gateway/server-methods/sessions-sharing.ts](src/gateway/server-methods/sessions-sharing.ts)
- [src/gateway/server-session-lifecycle-events.ts](src/gateway/server-session-lifecycle-events.ts)
- [src/gateway/session-ancestor-references.test.ts](src/gateway/session-ancestor-references.test.ts)
- [src/gateway/session-ancestor-references.ts](src/gateway/session-ancestor-references.ts)
- [src/gateway/session-event-prepared-row.test.ts](src/gateway/session-event-prepared-row.test.ts)
- [src/gateway/session-event-prepared-row.ts](src/gateway/session-event-prepared-row.ts)
- [src/gateway/session-event-projection.ts](src/gateway/session-event-projection.ts)
- [src/gateway/session-list-filters.ts](src/gateway/session-list-filters.ts)
- [src/gateway/session-list-plugin-reload.test.ts](src/gateway/session-list-plugin-reload.test.ts)
- [src/gateway/session-list-retention-scale.test.ts](src/gateway/session-list-retention-scale.test.ts)
- [src/gateway/session-list-search.test.ts](src/gateway/session-list-search.test.ts)
- [src/gateway/session-list-serialization.test.ts](src/gateway/session-list-serialization.test.ts)
- [src/gateway/session-list-target.ts](src/gateway/session-list-target.ts)
- [src/gateway/session-list-view-cache.test.ts](src/gateway/session-list-view-cache.test.ts)
- [src/gateway/session-list-view-cache.ts](src/gateway/session-list-view-cache.ts)
- [src/gateway/session-model-revision.ts](src/gateway/session-model-revision.ts)
- [src/gateway/session-row-child-activity.ts](src/gateway/session-row-child-activity.ts)
- [src/gateway/session-row-child-visibility.ts](src/gateway/session-row-child-visibility.ts)
- [src/gateway/session-row-delta-audiences.test.ts](src/gateway/session-row-delta-audiences.test.ts)
- [src/gateway/session-row-delta-delivery.test.ts](src/gateway/session-row-delta-delivery.test.ts)
- [src/gateway/session-row-delta-fields.test.ts](src/gateway/session-row-delta-fields.test.ts)
- [src/gateway/session-row-delta-fields.ts](src/gateway/session-row-delta-fields.ts)
- [src/gateway/session-row-event-ancestor-placement.test.ts](src/gateway/session-row-event-ancestor-placement.test.ts)
- [src/gateway/session-row-model-facts.ts](src/gateway/session-row-model-facts.ts)
- [src/gateway/session-row-placement-projection.lifecycle.test.ts](src/gateway/session-row-placement-projection.lifecycle.test.ts)
- [src/gateway/session-row-placement-projection.ts](src/gateway/session-row-placement-projection.ts)
- [src/gateway/session-row-prepared-read.test.ts](src/gateway/session-row-prepared-read.test.ts)
- [src/gateway/session-row-prepared-read.ts](src/gateway/session-row-prepared-read.ts)
- [src/gateway/session-row-presentation.test.ts](src/gateway/session-row-presentation.test.ts)
- [src/gateway/session-row-presentation.ts](src/gateway/session-row-presentation.ts)
- [src/gateway/session-row-projection-ancestors.ts](src/gateway/session-row-projection-ancestors.ts)
- [src/gateway/session-row-projection-archive.ts](src/gateway/session-row-projection-archive.ts)
- [src/gateway/session-row-projection-catalog.test.ts](src/gateway/session-row-projection-catalog.test.ts)
- [src/gateway/session-row-projection-catalog.ts](src/gateway/session-row-projection-catalog.ts)
- [src/gateway/session-row-projection-context.ts](src/gateway/session-row-projection-context.ts)
- [src/gateway/session-row-projection-identities.ts](src/gateway/session-row-projection-identities.ts)
- [src/gateway/session-row-projection-materialize.ts](src/gateway/session-row-projection-materialize.ts)
- [src/gateway/session-row-projection-record.test.ts](src/gateway/session-row-projection-record.test.ts)
- [src/gateway/session-row-projection-record.ts](src/gateway/session-row-projection-record.ts)
- [src/gateway/session-row-projection-refresh.ts](src/gateway/session-row-projection-refresh.ts)
- [src/gateway/session-row-projection-revisions.ts](src/gateway/session-row-projection-revisions.ts)
- [src/gateway/session-row-projection.archived.test.ts](src/gateway/session-row-projection.archived.test.ts)
- [src/gateway/session-row-projection.category.test.ts](src/gateway/session-row-projection.category.test.ts)
- [src/gateway/session-row-projection.list-page.test.ts](src/gateway/session-row-projection.list-page.test.ts)
- [src/gateway/session-row-projection.runtime-ownership.test.ts](src/gateway/session-row-projection.runtime-ownership.test.ts)
- [src/gateway/session-row-projection.test-support.ts](src/gateway/session-row-projection.test-support.ts)
- [src/gateway/session-row-projection.test.ts](src/gateway/session-row-projection.test.ts)
- [src/gateway/session-row-projection.ts](src/gateway/session-row-projection.ts)
- [src/gateway/session-row-scope.ts](src/gateway/session-row-scope.ts)
- [src/gateway/session-row-selection-facts.ts](src/gateway/session-row-selection-facts.ts)
- [src/gateway/session-row-selection.retained.test.ts](src/gateway/session-row-selection.retained.test.ts)
- [src/gateway/session-row-selection.test.ts](src/gateway/session-row-selection.test.ts)
- [src/gateway/session-row-selection.ts](src/gateway/session-row-selection.ts)
- [src/gateway/session-row-serialization.ts](src/gateway/session-row-serialization.ts)
- [src/gateway/session-subagent-resume.test.ts](src/gateway/session-subagent-resume.test.ts)
- [src/gateway/session-utils-display.ts](src/gateway/session-utils-display.ts)
- [src/gateway/session-utils-list.ts](src/gateway/session-utils-list.ts)
- [src/gateway/session-utils-projection.ts](src/gateway/session-utils-projection.ts)
- [src/gateway/session-utils-row.ts](src/gateway/session-utils-row.ts)
- [src/gateway/session-utils.filters.test.ts](src/gateway/session-utils.filters.test.ts)
- [src/gateway/session-utils.search.test.ts](src/gateway/session-utils.search.test.ts)
- [src/gateway/session-utils.types.ts](src/gateway/session-utils.types.ts)
- [src/infra/gateway-work-metrics.selection.test.ts](src/infra/gateway-work-metrics.selection.test.ts)
- [src/infra/gateway-work-metrics.ts](src/infra/gateway-work-metrics.ts)
- [src/plugin-sdk/agent-core.outcomes.test.ts](src/plugin-sdk/agent-core.outcomes.test.ts)
- [src/plugin-sdk/provider-auth-claude-compat.test.ts](src/plugin-sdk/provider-auth-claude-compat.test.ts)
- [src/plugin-sdk/provider-auth-claude-compat.ts](src/plugin-sdk/provider-auth-claude-compat.ts)
- [src/shared/session-search-text.ts](src/shared/session-search-text.ts)
- [test/helpers/claude-managed-settings.ts](test/helpers/claude-managed-settings.ts)
- [test/scripts/check-changed-delegation.test.ts](test/scripts/check-changed-delegation.test.ts)
- [test/scripts/check-control-ui-controllers.test.ts](test/scripts/check-control-ui-controllers.test.ts)
- [test/scripts/ci-changed-lint.test.ts](test/scripts/ci-changed-lint.test.ts)
- [test/scripts/control-ui-bench-gateway-server.test.ts](test/scripts/control-ui-bench-gateway-server.test.ts)
- [test/scripts/control-ui-cold-load-cli.test.ts](test/scripts/control-ui-cold-load-cli.test.ts)
- [test/scripts/control-ui-cold-load-trace.test.ts](test/scripts/control-ui-cold-load-trace.test.ts)
- [test/scripts/control-ui-interaction-trace.test.ts](test/scripts/control-ui-interaction-trace.test.ts)
- [test/scripts/control-ui-media-errors.test.ts](test/scripts/control-ui-media-errors.test.ts)
- [test/scripts/control-ui-media-observer.test.ts](test/scripts/control-ui-media-observer.test.ts)
- [test/scripts/gateway-bench-diagnostics.test.ts](test/scripts/gateway-bench-diagnostics.test.ts)
- [test/scripts/gateway-bench-profile.test.ts](test/scripts/gateway-bench-profile.test.ts)
- [test/scripts/lint-suppressions.test.ts](test/scripts/lint-suppressions.test.ts)
- [test/scripts/team-shape-fixture.test.ts](test/scripts/team-shape-fixture.test.ts)
- [test/scripts/team-shape-restart-provider.test.ts](test/scripts/team-shape-restart-provider.test.ts)
- [test/scripts/team-shape-restart-report.test.ts](test/scripts/team-shape-restart-report.test.ts)
- [test/scripts/team-shape-stress.test.ts](test/scripts/team-shape-stress.test.ts)
- [ui/package.json](ui/package.json)
- [ui/src/components/agent-emoji-picker.tsx](ui/src/components/agent-emoji-picker.tsx)
- [ui/src/components/command-palette-session-search.test.ts](ui/src/components/command-palette-session-search.test.ts)
- [ui/src/components/command-palette-session-search.ts](ui/src/components/command-palette-session-search.ts)
- [ui/src/components/markdown-clipboard.browser.test.tsx](ui/src/components/markdown-clipboard.browser.test.tsx)
- [ui/src/components/session-progress-card.ts](ui/src/components/session-progress-card.ts)
- [ui/src/components/solid/menu-navigation.browser.test.tsx](ui/src/components/solid/menu-navigation.browser.test.tsx)
- [ui/src/components/solid/popover.tsx](ui/src/components/solid/popover.tsx)
- [ui/src/e2e/managed-image-actions.e2e.test.ts](ui/src/e2e/managed-image-actions.e2e.test.ts)
- [ui/src/e2e/team-scale-cold-load.e2e.test.ts](ui/src/e2e/team-scale-cold-load.e2e.test.ts)
- [ui/src/e2e/warm-history-subscription.e2e.test.ts](ui/src/e2e/warm-history-subscription.e2e.test.ts)
- [ui/src/lib/chat/participant-colors.ts](ui/src/lib/chat/participant-colors.ts)
- [ui/src/lib/motion/spring.test.ts](ui/src/lib/motion/spring.test.ts)
- [ui/src/lib/motion/spring.ts](ui/src/lib/motion/spring.ts)
- [ui/src/lib/reactive/overlay-anchor.ts](ui/src/lib/reactive/overlay-anchor.ts)
- [ui/src/lib/sessions/sidebar-list-churn.test.ts](ui/src/lib/sessions/sidebar-list-churn.test.ts)
- [ui/src/pages/activity/session-activity-media.css](ui/src/pages/activity/session-activity-media.css)
- [ui/src/pages/chat/chat-history-cursor.test.ts](ui/src/pages/chat/chat-history-cursor.test.ts)
- [ui/src/pages/chat/chat-history-held-gap.ts](ui/src/pages/chat/chat-history-held-gap.ts)
- [ui/src/pages/chat/chat-history-hydration.ts](ui/src/pages/chat/chat-history-hydration.ts)
- [ui/src/pages/chat/chat-history-state.ts](ui/src/pages/chat/chat-history-state.ts)
- [ui/src/pages/chat/chat-history-warm-startup.test.ts](ui/src/pages/chat/chat-history-warm-startup.test.ts)
- [ui/src/pages/chat/chat-history.inflight.test-support.ts](ui/src/pages/chat/chat-history.inflight.test-support.ts)
- [ui/src/pages/chat/chat-history.test.ts](ui/src/pages/chat/chat-history.test.ts)
- [ui/src/pages/chat/chat-page-snapshot-custody.test.ts](ui/src/pages/chat/chat-page-snapshot-custody.test.ts)
- [ui/src/pages/chat/chat-pane-snapshot-hydration.test.ts](ui/src/pages/chat/chat-pane-snapshot-hydration.test.ts)
- [ui/src/pages/chat/components/chat-composer-slash-menu-options.tsx](ui/src/pages/chat/components/chat-composer-slash-menu-options.tsx)
- [ui/src/pages/chat/components/chat-composer-width-ref.tsx](ui/src/pages/chat/components/chat-composer-width-ref.tsx)
- [ui/src/pages/chat/components/chat-image-actions.tsx](ui/src/pages/chat/components/chat-image-actions.tsx)
- [ui/src/pages/chat/components/chat-message-attachment-status-solid.tsx](ui/src/pages/chat/components/chat-message-attachment-status-solid.tsx)
- [ui/src/pages/chat/components/chat-message-media-lifecycle.test.tsx](ui/src/pages/chat/components/chat-message-media-lifecycle.test.tsx)
- [ui/src/pages/chat/components/chat-message.test.tsx](ui/src/pages/chat/components/chat-message.test.tsx)
- [ui/src/pages/chat/components/chat-position-rail-view.tsx](ui/src/pages/chat/components/chat-position-rail-view.tsx)
- [ui/src/pages/chat/components/youtube-video-card.css](ui/src/pages/chat/components/youtube-video-card.css)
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
- [ui/src/pages/cron/route-model.ts](ui/src/pages/cron/route-model.ts)
- [ui/src/pages/meetings/meeting-summary.tsx](ui/src/pages/meetings/meeting-summary.tsx)
- [ui/src/pages/meetings/meetings-download.test.ts](ui/src/pages/meetings/meetings-download.test.ts)
- [ui/src/pages/meetings/meetings-page.tsx](ui/src/pages/meetings/meetings-page.tsx)
- [ui/src/pages/meetings/meetings-summary.test.ts](ui/src/pages/meetings/meetings-summary.test.ts)
- [ui/src/pages/meetings/view-types.ts](ui/src/pages/meetings/view-types.ts)
- [ui/src/pages/meetings/view.browser.test.tsx](ui/src/pages/meetings/view.browser.test.tsx)
- [ui/src/pages/meetings/view.tsx](ui/src/pages/meetings/view.tsx)
- [ui/src/styles/chat/message-layout.css](ui/src/styles/chat/message-layout.css)
- [ui/src/styles/shimmer.browser.test.ts](ui/src/styles/shimmer.browser.test.ts)
- [ui/src/test-helpers/control-ui-cold-load-probe-init.ts](ui/src/test-helpers/control-ui-cold-load-probe-init.ts)
- [ui/src/test-helpers/control-ui-cold-load-probes.browser.test.ts](ui/src/test-helpers/control-ui-cold-load-probes.browser.test.ts)
- [ui/src/test-helpers/control-ui-cold-load-probes.ts](ui/src/test-helpers/control-ui-cold-load-probes.ts)
- [ui/src/test-helpers/control-ui-duplicate-read-fixture.ts](ui/src/test-helpers/control-ui-duplicate-read-fixture.ts)
- [ui/src/test-helpers/control-ui-e2e-controls.ts](ui/src/test-helpers/control-ui-e2e-controls.ts)
- [ui/src/test-helpers/control-ui-e2e.deferral.test.ts](ui/src/test-helpers/control-ui-e2e.deferral.test.ts)
- [ui/src/test-helpers/control-ui-mock-session-subscriptions.ts](ui/src/test-helpers/control-ui-mock-session-subscriptions.ts)
- [ui/src/test-helpers/control-ui-team-scale-config.ts](ui/src/test-helpers/control-ui-team-scale-config.ts)
- [ui/src/test-helpers/control-ui-team-scale-fixture.test.ts](ui/src/test-helpers/control-ui-team-scale-fixture.test.ts)
- [ui/src/test-helpers/control-ui-team-scale-fixture.ts](ui/src/test-helpers/control-ui-team-scale-fixture.ts)
- [ui/src/test-helpers/control-ui-team-scale-history-fixture.ts](ui/src/test-helpers/control-ui-team-scale-history-fixture.ts)
- [ui/src/test-helpers/control-ui-team-scale-inventory.ts](ui/src/test-helpers/control-ui-team-scale-inventory.ts)
- [ui/src/test-helpers/control-ui-transcript-paint.browser.test.ts](ui/src/test-helpers/control-ui-transcript-paint.browser.test.ts)

</details>



## Purpose and Scope
This document specifies OpenClaw's performance evaluation and benchmarking suite located under `scripts/perf/` and `scripts/`. It documents synthetic fixture generation, stress testing frameworks, memory soak campaigns, gateway profiling, session event projection microbenchmarks, Control UI engine/cold-load benchmarks, and gateway startup recovery benchmarks.

---

## 1. Team-Shape Synthetic Fixtures and Stress Campaigns
OpenClaw uses deterministic synthetic data fixtures and differential stress harnesses to evaluate gateway performance across revisions. The team-shape synthetic generator (`scripts/perf/team-shape-fixture.ts`) and stress runner (`scripts/perf/team-shape-stress.ts`) construct balanced SQLite state directories containing thousands of sessions, subagents, and chat records [scripts/perf/README.md:1-13](), [scripts/perf/team-shape-stress.md:1-104]().

A stress campaign runs a fixed transaction workload against two already-built gateway revisions (`--base` and `--candidate`) in an isolated temporary directory [scripts/perf/team-shape-stress.md:1-26](). The campaign controller provisions loopback ports, executes the doctor command (`doctor --fix --non-interactive`) on each isolated fixture, and measures memory consumption, event loop lag, and transaction throughput without connecting to external network services or real AI providers [scripts/perf/team-shape-stress.md:1-35]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Team-Shape Synthetic Fixture Generator"] --> B["Differential Stress Campaign Controller"]
        B --> C["Base & Candidate Gateway Daemons"]
        C --> D["Main-Thread & Worker IO Metrics"]
    end
    subgraph "Code Entity Space"
        E["scripts/perf/team-shape-fixture.ts"] --> F["scripts/perf/team-shape-stress.ts"]
        F --> G["src/entry.ts"]
        G --> H["src/infra/worker-message-metrics.ts"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Figure 1: Natural Language to Code Entity Space Mapping for Team-Shape Stress Harnesses.*

Sources: `scripts/perf/README.md`, `scripts/perf/team-shape-stress.md`, `scripts/perf/team-shape-fixture.ts`, `scripts/perf/team-shape-stress.ts`, `src/entry.ts`, `src/infra/worker-message-metrics.ts`

---

## 2. Transcript Broadcast and Memory Soak Measurements
The transcript broadcast measurement harness (`scripts/perf/transcript-broadcast-measure.ts`) subjects a built gateway to concurrent WebSocket client connections while streaming simulated model outputs and rotating sidebar list queries [scripts/perf/transcript-broadcast-measure.ts:1-36]().

Key capabilities of the broadcast and soak harness include:
* **Memory Soak Rounds:** Exercises recurring sidebar poll queries, usage RPC refreshes, and list-filter churn over extended durations [scripts/perf/transcript-broadcast-measure.ts:1-77]().
* **Worktree & Tool Churn:** Simulates background Code Mode executions, loopback HTTP fetch tools, and managed worktree fanout [scripts/perf/transcript-broadcast-measure.ts:59-63]().
* **Heap Snapshot Capture:** Supports post-turn heap snapshot generation (`--heap-snapshot`) for analyzing retained object graphs in active sessions [scripts/perf/transcript-broadcast-measure.ts:50-54]().

Sources: `scripts/perf/transcript-broadcast-measure.ts`

---

## 3. Gateway Bench Profiling and Diagnostics
Gateway performance analysis leverages integrated V8 and inspector profiling primitives implemented in `scripts/lib/gateway-bench-profile.ts`, `scripts/lib/gateway-bench-profile-preload.ts`, and `scripts/lib/gateway-bench-diagnostics.ts` [scripts/lib/gateway-bench-profile-preload.ts:1-61]().

The preload module (`scripts/lib/gateway-bench-profile-preload.ts`) hooks into Node.js module loading when `OPENCLAW_BENCH_WORKER_ATTRIBUTION=1` or session projection tracing is enabled [scripts/lib/gateway-bench-profile-preload.ts:72-150](). It records:
* **CPU Usage Snapshots:** Tracks process-level and main-thread CPU usage via `process.cpuUsage()` and `process.threadCpuUsage()` [scripts/lib/gateway-bench-profile-preload.ts:29-43]().
* **Resource Monitoring:** Samples active resource descriptors (`process.getActiveResourcesInfo()`), V8 heap statistics (`getHeapSpaceStatistics()`), and session row selection metrics [scripts/lib/gateway-bench-profile-preload.ts:45-61]().

Sources: `scripts/lib/gateway-bench-profile.ts`, `scripts/lib/gateway-bench-profile-preload.ts`, `scripts/lib/gateway-bench-diagnostics.ts`

---

## 4. Session Event Projection Microbenchmarks
Session event projection microbenchmarks (`scripts/perf/session-event-envelope-measure.ts`) isolate the serialization and fanout mechanics of `src/gateway/session-event-projection.ts` and `src/gateway/session-row-presentation.ts` [scripts/perf/session-event-envelope-measure.ts:1-55](), [src/gateway/session-event-projection.ts:101-176](), [src/gateway/session-row-presentation.ts:98-148]().

The benchmark measures recipient audience partitioning, ancestry resolution, and delta preparation (`shareSidebarSessionRows`) across synthetic client connections without executing complete gateway RPC workflows [scripts/perf/session-event-envelope-measure.ts:1-37](), [src/gateway/session-row-presentation.ts:98-148](). Incremental caching rules and partition caching are handled via `selectSessionEntries` in `src/gateway/session-utils-list.ts` [src/gateway/session-utils-list.ts:64-141]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Session Event Publisher"] --> B["Audience Selector & Delta Planner"]
        B --> C["Cached Row Serialization & Field References"]
    end
    subgraph "Code Entity Space"
        D["src/gateway/session-event-projection.ts"] --> E["src/gateway/session-row-presentation.ts"]
        E --> F["src/gateway/session-row-serialization.ts"]
        F --> G["src/gateway/session-row-delta-fields.ts"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
    C -.-> G
```
*Figure 2: Natural Language to Code Entity Space Mapping for Session Event Projection.*

Sources: `scripts/perf/session-event-envelope-measure.ts`, `scripts/perf/session-event-field-order.ts`, `src/gateway/session-event-projection.ts`, `src/gateway/session-row-presentation.ts`, `src/gateway/session-row-serialization.ts`, `src/gateway/session-row-delta-fields.ts`, `src/gateway/session-utils-list.ts`

---

## 5. Control UI Engine and Cold-Load Benchmarks
Control UI performance is evaluated via Playwright-driven test automation suites (`scripts/bench-control-ui-cold-load.ts`, `scripts/bench-control-ui-css.ts`, `scripts/bench-control-ui-route-leaks.ts`, `scripts/bench-control-ui-engines.ts`) [scripts/bench-control-ui-cold-load.ts:1-40](), [scripts/bench-control-ui-cold-load.md:1-112](), [scripts/bench-control-ui-engines.ts:1-114]().

Key benchmarking tools include:
* **Cold-Load & Interaction Profiling:** `scripts/bench-control-ui-cold-load.ts` measures boot readiness, trace events, script parse/compile CPU overhead, and rendering metrics under simulated viewport conditions (desktop and mobile) [scripts/bench-control-ui-cold-load.ts:1-32](), [scripts/bench-control-ui-cold-load.md:1-19]().
* **Cross-Engine Comparison:** `scripts/bench-control-ui-engines.ts` provides multi-engine coverage (Chromium and WebKit) across scenario definitions, memory collectors, and action timings [scripts/bench-control-ui-engines.ts:1-114]().
* **CSS Coverage and Cost:** `scripts/bench-control-ui-css.ts` serves production bundles through the gateway HTTP handler to analyze stylesheet delivery sizes and Chromium computed coverage [scripts/bench-control-ui-cold-load.md:21-64]().
* **Route Leak Detection:** `scripts/bench-control-ui-route-leaks.ts` checks module evaluation counts and unexecuted bundle bytes across isolated route visits [scripts/bench-control-ui-cold-load.md:65-112]().

Sources: `scripts/bench-control-ui-cold-load.ts`, `scripts/bench-control-ui-cold-load.md`, `scripts/bench-control-ui-engines.ts`, `ui/src/test-helpers/control-ui-e2e.ts`

---

## 6. Gateway Startup Benchmarks
Gateway startup performance and recovery behavior are evaluated using `scripts/bench-gateway-startup.ts` and `scripts/lib/gateway-bench-runtime.ts` [scripts/bench-gateway-startup.ts:1-140](), [scripts/lib/gateway-bench-runtime.ts:1-75]().

The suite tests specific startup cases such as `teamBoot` (which exercises configuration health recovery reads and backup migrations) and `slowAgentDatabase` (which measures authenticated connection handling and `sessions.list` responsiveness while database integrity checks are active) [scripts/bench-gateway-startup.ts:1-11](). Probes validate HTTP health endpoints (`/healthz`, `/readyz`), trace startup phase durations, and monitor maximum resident set size (`maxRssMb`) [scripts/bench-gateway-startup.ts:101-140]().

Sources: `scripts/bench-gateway-startup.ts`, `scripts/lib/gateway-bench-runtime.ts`

---

