# DeepWiki 索引 — storytold/craft-launcher

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 30 页 · 全文 221641 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Development Workflow](1.1-getting-started-development-workflow.md)
  - [1.2 Workspace Layout & Dependencies](1.2-workspace-layout-dependencies.md)
- [2 Core Library (artcraft-launcher-core)](2-core-library-artcraft-launcher-core.md)
  - [2.1 Backend Protocol: Commands, Events, Models](2.1-backend-protocol-commands-events-models.md)
  - [2.2 App Catalog & Release Metadata](2.2-app-catalog-release-metadata.md)
  - [2.3 Platform & Asset Selection](2.3-platform-asset-selection.md)
- [3 Native Backend (artcraft-launcher-native)](3-native-backend-artcraft-launcher-native.md)
  - [3.1 NativeBackend Orchestration](3.1-nativebackend-orchestration.md)
  - [3.2 Install, Uninstall, and Launch](3.2-install-uninstall-and-launch.md)
  - [3.3 Detection & Local Installations](3.3-detection-local-installations.md)
  - [3.4 Networking: HTTP, Proxy, TLS](3.4-networking-http-proxy-tls.md)
  - [3.5 Launcher Self-Update](3.5-launcher-self-update.md)
- [4 User Interface (artcraft-launcher-ui-egui)](4-user-interface-artcraft-launcher-ui-egui.md)
  - [4.1 LauncherUi State Machine](4.1-launcherui-state-machine.md)
  - [4.2 Views: Grid, Table, Header & Footer](4.2-views-grid-table-header-footer.md)
  - [4.3 Widgets & Design System](4.3-widgets-design-system.md)
  - [4.4 Dialogs & Settings UI](4.4-dialogs-settings-ui.md)
  - [4.5 Internationalization](4.5-internationalization.md)
- [5 Applications (Shells)](5-applications-shells.md)
  - [5.1 Desktop Shell: Window & Tray Lifecycle](5.1-desktop-shell-window-tray-lifecycle.md)
  - [5.2 Web (WASM) Shell](5.2-web-wasm-shell.md)
- [6 Packaging, Release & CI](6-packaging-release-ci.md)
  - [6.1 Platform Packaging Scripts](6.1-platform-packaging-scripts.md)
  - [6.2 CI & Release Workflows](6.2-ci-release-workflows.md)
  - [6.3 Assets, Branding & Attribution](6.3-assets-branding-attribution.md)
- [7 Testing](7-testing.md)
  - [7.1 UI Integration & Snapshot Tests](7.1-ui-integration-snapshot-tests.md)
  - [7.2 Localization & Core Tests](7.2-localization-core-tests.md)
- [8 Glossary](8-glossary.md)

## 附：结构清单外的页
- [Translation Catalogs & CJK Fonts](x1-translation-catalogs-cjk-fonts.md)
- [i18n Engine: Catalogs, Plurals, Detection](x2-i18n-engine-catalogs-plurals-detection.md)
