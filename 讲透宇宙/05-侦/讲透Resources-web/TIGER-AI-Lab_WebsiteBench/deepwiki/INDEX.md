# DeepWiki 索引 — TIGER-AI-Lab/WebsiteBench

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 26 页 · 全文 891654 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Running Benchmarks](1.1-getting-started-and-running-benchmarks.md)
  - [1.2 The websitebench CLI and Task Download](1.2-the-websitebench-cli-and-task-download.md)
  - [1.3 Repository Conventions and Task Catalog](1.3-repository-conventions-and-task-catalog.md)
- [2 Task Anatomy](2-task-anatomy.md)
  - [2.1 task.toml Configuration](2.1-task.toml-configuration.md)
  - [2.2 instruction.md and Task Requirements](2.2-instruction.md-and-task-requirements.md)
  - [2.3 Reference Solutions](2.3-reference-solutions.md)
- [3 Candidate Environment](3-candidate-environment.md)
  - [3.1 Container Images and Compose Topology](3.1-container-images-and-compose-topology.md)
  - [3.2 Compile and Runtime ABI (candidate-abi)](3.2-compile-and-runtime-abi-candidate-abi.md)
  - [3.3 Browser Contract and Agent Browser Gateway](3.3-browser-contract-and-agent-browser-gateway.md)
  - [3.4 Reference Site Images and TLS Proxy](3.4-reference-site-images-and-tls-proxy.md)
  - [3.5 Mailbox Sidecar](3.5-mailbox-sidecar.md)
  - [3.6 Dependency Pinning and Reproducibility](3.6-dependency-pinning-and-reproducibility.md)
- [4 Verifier and Harbor Evaluation Engine](4-verifier-and-harbor-evaluation-engine.md)
  - [4.1 Evaluation, Runtime and Network Contracts](4.1-evaluation-runtime-and-network-contracts.md)
  - [4.2 Verifier Entrypoints and Containers](4.2-verifier-entrypoints-and-containers.md)
  - [4.3 Harbor Verifier Package](4.3-harbor-verifier-package.md)
  - [4.4 Oracle Runtime](4.4-oracle-runtime.md)
  - [4.5 Result Schemas and Viewer](4.5-result-schemas-and-viewer.md)
- [5 Test Fixtures and Business Laws](5-test-fixtures-and-business-laws.md)
  - [5.1 CI/CD Check Scripts](5.1-ci-cd-check-scripts.md)
  - [5.2 Business Law Case Data](5.2-business-law-case-data.md)
  - [5.3 Hidden Site Fixtures, Impact Scopes and Interaction Runners](5.3-hidden-site-fixtures-impact-scopes-and-interaction-runners.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Browser Capture, Visual Checks and Runtime Plumbing](x1-browser-capture-visual-checks-and-runtime-plumbing.md)
- [Case Protocol, DSL and Manifests](x2-case-protocol-dsl-and-manifests.md)
- [Formal Checks, Invariants and Qualification](x3-formal-checks-invariants-and-qualification.md)
