<!-- source: DeepWiki mcp.deepwiki.com · repo cheaper-inference/OmniRoute · page 7 Dashboard & Frontend · fetched 2026-11-19 -->

# Dashboard & Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/cli/commands/setup-codex.mjs](bin/cli/commands/setup-codex.mjs)
- [config/quality/dashboard-typecheck-baseline.json](config/quality/dashboard-typecheck-baseline.json)
- [docs/architecture/DESIGN_SYSTEM.md](docs/architecture/DESIGN_SYSTEM.md)
- [docs/guides/CODEX-CLI-CONFIGURATION.md](docs/guides/CODEX-CLI-CONFIGURATION.md)
- [docs/providers/CSV-IMPORT.md](docs/providers/CSV-IMPORT.md)
- [packages/ui-kit/src/ci-editions.css](packages/ui-kit/src/ci-editions.css)
- [packages/ui-kit/src/ci-tokens.css](packages/ui-kit/src/ci-tokens.css)
- [packages/ui-kit/src/tokens.ts](packages/ui-kit/src/tokens.ts)
- [scripts/docs/readme-diagram-theme.mjs](scripts/docs/readme-diagram-theme.mjs)
- [skills/config-codex-cli/SKILL.md](skills/config-codex-cli/SKILL.md)
- [src/app/(dashboard)/dashboard/combos/strategyPalette.ts](src/app/(dashboard)/dashboard/combos/strategyPalette.ts)
- [src/app/(dashboard)/dashboard/compression/studio/nodes/EngineNode.tsx](src/app/(dashboard)/dashboard/compression/studio/nodes/EngineNode.tsx)
- [src/app/(dashboard)/dashboard/providers/components/CategoryDot.tsx](src/app/(dashboard)/dashboard/providers/components/CategoryDot.tsx)
- [src/app/(dashboard)/dashboard/providers/components/CodexCliGuideModal.tsx](src/app/(dashboard)/dashboard/providers/components/CodexCliGuideModal.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ImportProvidersFromFileModal.tsx](src/app/(dashboard)/dashboard/providers/components/ImportProvidersFromFileModal.tsx)
- [src/app/(dashboard)/dashboard/providers/components/NoAuthProvidersSection.tsx](src/app/(dashboard)/dashboard/providers/components/NoAuthProvidersSection.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderCountBadge.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderCountBadge.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderDisplayModeControl.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderDisplayModeControl.tsx)
- [src/app/(dashboard)/dashboard/providers/components/ProviderSummaryCard.tsx](src/app/(dashboard)/dashboard/providers/components/ProviderSummaryCard.tsx)
- [src/app/(dashboard)/dashboard/providers/components/RiskNoticeModal.tsx](src/app/(dashboard)/dashboard/providers/components/RiskNoticeModal.tsx)
- [src/app/(dashboard)/dashboard/providers/components/__tests__/noAuthProvidersToggle.test.tsx](src/app/(dashboard)/dashboard/providers/components/__tests__/noAuthProvidersToggle.test.tsx)
- [src/app/(dashboard)/dashboard/providers/components/providerImportFeedback.ts](src/app/(dashboard)/dashboard/providers/components/providerImportFeedback.ts)
- [src/app/(dashboard)/dashboard/providers/components/useImportProvidersFromFile.ts](src/app/(dashboard)/dashboard/providers/components/useImportProvidersFromFile.ts)
- [src/app/(dashboard)/dashboard/providers/providerCategoryPalette.ts](src/app/(dashboard)/dashboard/providers/providerCategoryPalette.ts)
- [src/app/(dashboard)/dashboard/settings/components/FeatureFlagCard.tsx](src/app/(dashboard)/dashboard/settings/components/FeatureFlagCard.tsx)
- [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx](src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx)
- [src/app/(dashboard)/layout.tsx](src/app/(dashboard)/layout.tsx)
- [src/app/api/docs/codex-cli/route.ts](src/app/api/docs/codex-cli/route.ts)
- [src/app/globals.css](src/app/globals.css)
- [src/shared/components/FilterPills.tsx](src/shared/components/FilterPills.tsx)
- [src/shared/components/Sidebar.tsx](src/shared/components/Sidebar.tsx)
- [src/shared/components/SidebarPinButton.tsx](src/shared/components/SidebarPinButton.tsx)
- [src/shared/components/layouts/DashboardLayout.tsx](src/shared/components/layouts/DashboardLayout.tsx)
- [src/shared/components/layouts/DashboardShell.tsx](src/shared/components/layouts/DashboardShell.tsx)
- [src/shared/hooks/usePinnedSidebarItems.ts](src/shared/hooks/usePinnedSidebarItems.ts)
- [src/shared/utils/categoricalPalette.ts](src/shared/utils/categoricalPalette.ts)
- [tests/e2e/sidebar-navigation.spec.ts](tests/e2e/sidebar-navigation.spec.ts)
- [tests/e2e/sidebar-rtl.spec.ts](tests/e2e/sidebar-rtl.spec.ts)
- [tests/unit/categorical-palette-chart-tokens.test.ts](tests/unit/categorical-palette-chart-tokens.test.ts)
- [tests/unit/codex-provider-overlay-12782.test.ts](tests/unit/codex-provider-overlay-12782.test.ts)
- [tests/unit/dashboard-sidebar-desktop-visible.test.ts](tests/unit/dashboard-sidebar-desktop-visible.test.ts)
- [tests/unit/design-kit-bridge.test.ts](tests/unit/design-kit-bridge.test.ts)
- [tests/unit/docs/readme-diagram-theme.test.ts](tests/unit/docs/readme-diagram-theme.test.ts)
- [tests/unit/editions-warning-ink-contrast.test.ts](tests/unit/editions-warning-ink-contrast.test.ts)
- [tests/unit/noauth-blocked-partition-5183.test.ts](tests/unit/noauth-blocked-partition-5183.test.ts)
- [tests/unit/provider-import-feedback-12071.test.ts](tests/unit/provider-import-feedback-12071.test.ts)
- [tests/unit/radar-admin-sidebar.test.tsx](tests/unit/radar-admin-sidebar.test.tsx)
- [tests/unit/sidebar-accordion-header-click.test.tsx](tests/unit/sidebar-accordion-header-click.test.tsx)
- [tests/unit/sidebar-hierarchy-a11y-12869.test.tsx](tests/unit/sidebar-hierarchy-a11y-12869.test.tsx)
- [tests/unit/sidebar-pinned-items.test.tsx](tests/unit/sidebar-pinned-items.test.tsx)
- [tests/unit/ui/FeatureFlagCard.test.tsx](tests/unit/ui/FeatureFlagCard.test.tsx)
- [tests/unit/ui/feature-flags-pinning.test.tsx](tests/unit/ui/feature-flags-pinning.test.tsx)
- [tests/unit/ui/provider-summary-card-count-contrast.test.tsx](tests/unit/ui/provider-summary-card-count-contrast.test.tsx)
- [tests/unit/ui/rtl-logical-classes.test.tsx](tests/unit/ui/rtl-logical-classes.test.tsx)
- [tests/unit/ui/shell-single-trigger.test.tsx](tests/unit/ui/shell-single-trigger.test.tsx)
- [tests/unit/ui/sidebar-kit-render.test.tsx](tests/unit/ui/sidebar-kit-render.test.tsx)
- [tests/unit/ui/sidebar-search.test.tsx](tests/unit/ui/sidebar-search.test.tsx)

</details>



## Purpose and scope

This page introduces the Next.js dashboard’s shared layout, navigation, visual system, and feature-page areas. It stays at the parent-page level; the linked child pages cover implementation details. [src/shared/components/layouts/DashboardLayout.tsx:3-15]()

Sources: [src/shared/components/layouts/DashboardLayout.tsx:3-15]()

## UI Kit, Layout & Design System

The dashboard shell is provided by `DashboardLayout`, which renders `DashboardShell`; the sidebar is built with `@omniroute/ui-kit/sidebar` and shared navigation components. Navigation sections and items are resolved from sidebar configuration and user preferences, with support for search, pins, visibility, ordering, and feature flags. [src/shared/components/layouts/DashboardLayout.tsx:3-15]() [src/shared/components/Sidebar.tsx:17-61]() [src/shared/components/Sidebar.tsx:130-174]()

`src/app/globals.css` imports the vendored UI-kit stylesheet and maps OmniRoute’s existing color and status tokens to kit tokens. The design-system documentation identifies Editions as the default appearance and Classic as an alternative; Switzer is the primary UI typeface, with script-specific fallbacks. [src/app/globals.css:7-11]() [src/app/globals.css:55-115]() [docs/architecture/DESIGN_SYSTEM.md:8-18]()

**Dashboard shell: natural-language concepts mapped to code entities**

```mermaid
flowchart LR
  Dashboard["Dashboard chrome"] --> DashboardLayout["DashboardLayout"]
  DashboardLayout --> DashboardShell["DashboardShell"]
  DashboardShell --> SidebarProvider["SidebarProvider"]
  SidebarProvider --> Sidebar["Sidebar"]
  Sidebar --> SidebarSections["SIDEBAR_SECTIONS"]
  Sidebar --> Visibility["resolveRuntimeSidebarSections"]
  Sidebar --> Search["filterSidebarSectionsByQuery"]
  Sidebar --> Pins["usePinnedSidebarItems"]
```

Sources: [src/shared/components/layouts/DashboardLayout.tsx:3-15]() [src/shared/components/Sidebar.tsx:7-14]() [src/shared/components/Sidebar.tsx:17-31]() [src/shared/components/Sidebar.tsx:43-61]()

For details, see [UI Kit, Layout & Design System](#7.1).

Sources: [src/shared/components/layouts/DashboardLayout.tsx:3-15]() [src/shared/components/Sidebar.tsx:7-14]() [src/shared/components/Sidebar.tsx:17-31]() [src/shared/components/Sidebar.tsx:43-61]() [src/shared/components/Sidebar.tsx:130-174]() [src/app/globals.css:7-11]() [src/app/globals.css:55-115]() [docs/architecture/DESIGN_SYSTEM.md:8-18]()

## Provider & Combo Management Pages

Provider-management UI includes provider cards and provider detail pages. `ProviderCard` presents provider identity and service-kind information and uses shared UI components; the dashboard’s provider detail and combo-builder areas are separate feature-page families. [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:13-23]() [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:51-100]() [config/quality/dashboard-typecheck-baseline.json:39-59]() [config/quality/dashboard-typecheck-baseline.json:82-83]()

**Provider management: natural-language concepts mapped to code entities**

```mermaid
flowchart LR
  ProviderList["Provider list"] --> ProviderCard["ProviderCard"]
  ProviderCard --> ProviderIcon["ProviderIcon"]
  ProviderCard --> ProviderTest["ProviderTestSlideOver"]
  ProviderCard --> SharedUI["Badge / Button / Card / Modal / Toggle"]
  ProviderDetail["Provider detail page"] --> ProviderDetailClient["ProviderDetailPageClient"]
  ProviderDetailClient --> Connections["ConnectionsListPanel"]
  ProviderDetailClient --> Models["ProviderModelsSection"]
  ComboManagement["Combo management"] --> BuilderDraft["builderDraft"]
```

Sources: [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:13-23]() [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:73-100]() [config/quality/dashboard-typecheck-baseline.json:39-59]() [config/quality/dashboard-typecheck-baseline.json:82-83]()

For details, see [Provider & Combo Management Pages](#7.2).

Sources: [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:13-23]() [src/app/(dashboard)/dashboard/providers/components/ProviderCard.tsx:51-100]() [config/quality/dashboard-typecheck-baseline.json:39-59]() [config/quality/dashboard-typecheck-baseline.json:82-83]()

## Settings, Endpoint & Proxy Pages

Settings pages expose configuration through feature-specific screens. For example, `FeatureFlagsGrid` loads flag data from `/api/settings/feature-flags` and supports search and category filtering. The broader settings, endpoint/playground, and proxy areas are covered in the child page. [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx:73-106]() [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx:166-181]()

For details, see [Settings, Endpoint & Proxy Pages](#7.3).

Sources: [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx:73-106]() [src/app/(dashboard)/dashboard/settings/components/FeatureFlagsGrid.tsx:166-181]()

## Internationalization

Dashboard components use `next-intl`’s `useTranslations` hook; for example, `Sidebar` uses the `sidebar` and `common` namespaces. The sidebar also determines its position from the document’s text direction, placing it on the right for RTL locales. Catalogs, translation tooling, and locale parity are detailed in the child page. [src/shared/components/Sidebar.tsx:38-38]() [src/shared/components/Sidebar.tsx:63-76]() [src/shared/components/Sidebar.tsx:144-146]()

For details, see [Internationalization](#7.4).

Sources: [src/shared/components/Sidebar.tsx:38-38]() [src/shared/components/Sidebar.tsx:63-76]() [src/shared/components/Sidebar.tsx:144-146]()

---

