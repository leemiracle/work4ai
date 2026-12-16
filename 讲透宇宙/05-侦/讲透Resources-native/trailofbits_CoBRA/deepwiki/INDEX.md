# DeepWiki 索引 — trailofbits/CoBRA

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 27 页 · 全文 230232 字符

- [1 CoBRA Overview](1-cobra-overview.md)
  - [1.1 Getting Started: Building and Usage](1.1-getting-started-building-and-usage.md)
  - [1.2 MBA Expression Classes and Classification](1.2-mba-expression-classes-and-classification.md)
  - [1.3 Build System, Dependencies, and CI](1.3-build-system-dependencies-and-ci.md)
- [2 Core Architecture](2-core-architecture.md)
  - [2.1 Orchestrator and Worklist Scheduler](2.1-orchestrator-and-worklist-scheduler.md)
  - [2.2 Pass Registry and Pass Descriptors](2.2-pass-registry-and-pass-descriptors.md)
  - [2.3 Competition Groups and Continuations](2.3-competition-groups-and-continuations.md)
  - [2.4 Expression Representation (Expr, ExprCost, Evaluator)](2.4-expression-representation-expr-exprcost-evaluator.md)
  - [2.5 Pass Contracts and Diagnostic Framework](2.5-pass-contracts-and-diagnostic-framework.md)
- [3 Simplification Techniques](3-simplification-techniques.md)
  - [3.1 AST Processing Passes](3.1-ast-processing-passes.md)
  - [3.2 Signature-Based Techniques](3.2-signature-based-techniques.md)
  - [3.3 Semilinear Techniques](3.3-semilinear-techniques.md)
  - [3.4 Decomposition Engine](3.4-decomposition-engine.md)
  - [3.5 Lifting Passes](3.5-lifting-passes.md)
- [4 Verification and Correctness](4-verification-and-correctness.md)
  - [4.1 Spot-Check and Full-Width Verification](4.1-spot-check-and-full-width-verification.md)
  - [4.2 Z3 Formal Equivalence Verification](4.2-z3-formal-equivalence-verification.md)
- [5 LLVM Pass Plugin](5-llvm-pass-plugin.md)
  - [5.1 CobraPass: LLVM Function Pass](5.1-cobrapass-llvm-function-pass.md)
  - [5.2 MBADetector and IRReconstructor](5.2-mbadetector-and-irreconstructor.md)
- [6 Testing Infrastructure](6-testing-infrastructure.md)
  - [6.1 Unit Tests](6.1-unit-tests.md)
  - [6.2 Dataset Benchmarks](6.2-dataset-benchmarks.md)
  - [6.3 Forensic and Diagnostic Tools](6.3-forensic-and-diagnostic-tools.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [Ghost Residual Solving and WeightedPolyFit](x1-ghost-residual-solving-and-weightedpolyfit.md)
- [Template Decomposer](x2-template-decomposer.md)
