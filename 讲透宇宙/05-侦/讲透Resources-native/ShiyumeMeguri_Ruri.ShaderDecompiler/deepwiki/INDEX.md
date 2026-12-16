# DeepWiki 索引 — ShiyumeMeguri/Ruri.ShaderDecompiler

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 23 页 · 全文 248220 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started & Build Setup](1.1-getting-started-build-setup.md)
  - [1.2 Public API Contracts](1.2-public-api-contracts.md)
  - [1.3 Command-Line Interface](1.3-command-line-interface.md)
- [2 Decompilation Pipeline](2-decompilation-pipeline.md)
  - [2.1 Pipeline Orchestration](2.1-pipeline-orchestration.md)
  - [2.2 Frontend & Native Conversion](2.2-frontend-native-conversion.md)
  - [2.3 Backend Emission](2.3-backend-emission.md)
  - [2.4 Batch Decompilation & Concurrency](2.4-batch-decompilation-concurrency.md)
- [3 SPIR-V Infrastructure](3-spir-v-infrastructure.md)
  - [3.1 Module Model & Opcode Tables](3.1-module-model-opcode-tables.md)
  - [3.2 Module Analysis](3.2-module-analysis.md)
  - [3.3 Layout & Interstage Transforms](3.3-layout-interstage-transforms.md)
  - [3.4 Constant Buffer Structuring](3.4-constant-buffer-structuring.md)
  - [3.5 Symbol Injection into SPIR-V](3.5-symbol-injection-into-spir-v.md)
- [4 Symbols & Naming](4-symbols-naming.md)
  - [4.1 Symbol Table Model](4.1-symbol-table-model.md)
  - [4.2 Name Planning](4.2-name-planning.md)
- [5 Unity Integration](5-unity-integration.md)
  - [5.1 Unity Metadata & SMOL-V](5.1-unity-metadata-smol-v.md)
  - [5.2 ShaderLab Writer](5.2-shaderlab-writer.md)
  - [5.3 Variant Chains & File Splitting](5.3-variant-chains-file-splitting.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [EmissionPlan & Language Selection](x1-emissionplan-language-selection.md)
- [SpirvCrossDriver](x2-spirvcrossdriver.md)
- [Structuring Models & Access Analysis](x3-structuring-models-access-analysis.md)
- [Structuring Stage Pipeline](x4-structuring-stage-pipeline.md)
