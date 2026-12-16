# DeepWiki 索引 — cloudflare/security-audit-skill

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-19
> 结构 25 页 · 全文 197614 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started](1.1-getting-started.md)
  - [1.2 Design Principles](1.2-design-principles.md)
  - [1.3 Run Profiles, Budgets & Execution Safety](1.3-run-profiles-budgets-execution-safety.md)
- [2 Six-Phase Audit Pipeline](2-six-phase-audit-pipeline.md)
  - [2.1 Phase 1: Reconnaissance](2.1-phase-1-reconnaissance.md)
  - [2.2 Phase 2: Coverage-Led Vulnerability Hunting](2.2-phase-2-coverage-led-vulnerability-hunting.md)
  - [2.3 Phase 3: Candidate Validation](2.3-phase-3-candidate-validation.md)
  - [2.4 Phases 4–6: Structured Output, Record Verification & Reporting](2.4-phases-4-6-structured-output-record-verification-reporting.md)
- [3 Attack Class Library](3-attack-class-library.md)
  - [3.1 Core Attack Classes](3.1-core-attack-classes.md)
  - [3.2 Web, Auth & Client-Side Modules](3.2-web-auth-client-side-modules.md)
  - [3.3 Memory Safety & Binary Module](3.3-memory-safety-binary-module.md)
  - [3.4 AI, LLM & Agent Module](3.4-ai-llm-agent-module.md)
  - [3.5 Infrastructure, Supply-Chain & Platform Modules](3.5-infrastructure-supply-chain-platform-modules.md)
- [4 Structured Output: Schemas & Validators](4-structured-output-schemas-validators.md)
  - [4.1 findings.json Schema Reference](4.1-findings.json-schema-reference.md)
  - [4.2 validate-findings.cjs](4.2-validate-findings.cjs.md)
  - [4.3 validate-coverage-ledger.cjs](4.3-validate-coverage-ledger.cjs.md)
  - [4.4 Validator Test Suites](4.4-validator-test-suites.md)
- [5 Agent Roles & Output Artifacts](5-agent-roles-output-artifacts.md)
  - [5.1 Agent Types and Independence Boundaries](5.1-agent-types-and-independence-boundaries.md)
  - [5.2 Multi-Run Coverage Strategy](5.2-multi-run-coverage-strategy.md)
  - [5.3 Output Artifacts Reference](5.3-output-artifacts-reference.md)
- [6 Glossary](6-glossary.md)

## 附：结构清单外的页
- [Coverage Ledger Model](x1-coverage-ledger-model.md)
