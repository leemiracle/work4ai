# DeepWiki 索引 — MeteorNOX/DeepSeek-Balance-Whale-Widget

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-13
> 结构 19 页 · 全文 100290 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Installation](1.1-getting-started-installation.md)
  - [1.2 Plugin Packaging & Cordis Integration](1.2-plugin-packaging-cordis-integration.md)
- [2 Host Plugin (lib/index.js)](2-host-plugin-lib-index.js.md)
  - [2.1 HTTP API: /dsh-whale/* Routes](2.1-http-api-dsh-whale-routes.md)
  - [2.2 Session Event Tracking & Turn Cost](2.2-session-event-tracking-turn-cost.md)
  - [2.3 Providers, Pricing & Balance Fetching](2.3-providers-pricing-balance-fetching.md)
  - [2.4 Persistence & Security](2.4-persistence-security.md)
- [3 Accounting Kernel (lib/accounting.mjs)](3-accounting-kernel-lib-accounting.mjs.md)
  - [3.1 Money Math & Beijing-Day Model](3.1-money-math-beijing-day-model.md)
  - [3.2 Balance Observation & Reconciliation](3.2-balance-observation-reconciliation.md)
- [4 Frontend Widget (assets/whale-widget.js)](4-frontend-widget-assets-whale-widget.js.md)
  - [4.1 Rendering, Drag, Snapping & Animation](4.1-rendering-drag-snapping-animation.md)
  - [4.2 Bubble System & Click Sequences](4.2-bubble-system-click-sequences.md)
  - [4.3 Sound & Custom Roles](4.3-sound-custom-roles.md)
- [5 Project Operations](5-project-operations.md)
  - [5.1 CI/CD: npm Publish Workflow](5.1-ci-cd-npm-publish-workflow.md)
  - [5.2 Licensing, Provenance & Asset Hygiene](5.2-licensing-provenance-asset-hygiene.md)
- [6 Glossary](6-glossary.md)
