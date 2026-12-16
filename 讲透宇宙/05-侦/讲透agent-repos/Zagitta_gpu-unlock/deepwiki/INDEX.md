# DeepWiki 索引 — Zagitta/gpu-unlock

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-19
> 结构 26 页 · 全文 206396 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Usage](1.1-getting-started-and-usage.md)
  - [1.2 Licensing and Provenance](1.2-licensing-and-provenance.md)
  - [1.3 Background: How Ampere Was Unlocked](1.3-background-how-ampere-was-unlocked.md)
- [2 Kernel Module Architecture](2-kernel-module-architecture.md)
  - [2.1 Module Entry, Targeting and Resume](2.1-module-entry-targeting-and-resume.md)
  - [2.2 Device Recipes and Register Tables](2.2-device-recipes-and-register-tables.md)
  - [2.3 The Unlock Transaction Pipeline](2.3-the-unlock-transaction-pipeline.md)
  - [2.4 Firmware Loading in the Module](2.4-firmware-loading-in-the-module.md)
  - [2.5 Kernel Build Integration](2.5-kernel-build-integration.md)
- [3 Firmware Asset Pipeline](3-firmware-asset-pipeline.md)
  - [3.1 Pinned Artifact Fetching](3.1-pinned-artifact-fetching.md)
  - [3.2 GSP and Boot Asset Extraction](3.2-gsp-and-boot-asset-extraction.md)
- [4 Build, Packaging and Distribution](4-build-packaging-and-distribution.md)
  - [4.1 Makefile Targets and Install Layout](4.1-makefile-targets-and-install-layout.md)
  - [4.2 Distribution Packages](4.2-distribution-packages.md)
  - [4.3 Initramfs Integration](4.3-initramfs-integration.md)
  - [4.4 Unraid Plugin Packaging](4.4-unraid-plugin-packaging.md)
- [5 CI and Testing Infrastructure](5-ci-and-testing-infrastructure.md)
  - [5.1 GitHub Actions Workflows](5.1-github-actions-workflows.md)
  - [5.2 Module Build Verification](5.2-module-build-verification.md)
  - [5.3 Packaging and Install Tests](5.3-packaging-and-install-tests.md)
- [6 Project Meta and Contribution](6-project-meta-and-contribution.md)
  - [6.1 Contributor Conventions (AGENTS.md)](6.1-contributor-conventions-agents.md.md)
  - [6.2 Issue Templates and Funding](6.2-issue-templates-and-funding.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [Falcon Engines, Secure Boot and FWSEC/FRTS](x1-falcon-engines-secure-boot-and-fwsec-frts.md)
- [Memory Layout, DMA and Radix Mapping](x2-memory-layout-dma-and-radix-mapping.md)
- [SEC2 Payload Construction and Privileged Writes](x3-sec2-payload-construction-and-privileged-writes.md)
- [Speed Selectors, FLR and Driver Handoff](x4-speed-selectors-flr-and-driver-handoff.md)
- [VBIOS Parsing and GFW Boot Evaluation](x5-vbios-parsing-and-gfw-boot-evaluation.md)
