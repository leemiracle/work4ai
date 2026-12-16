# DeepWiki 索引 — java-decompiler/jd-core

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-16
> 结构 30 页 · 全文 278271 字符

- [1 Overview](1-overview.md)
  - [1.1 Getting Started and Build](1.1-getting-started-and-build.md)
  - [1.2 Public API: Loader, Printer, Decompiler](1.2-public-api-loader-printer-decompiler.md)
  - [1.3 Message Pipeline Architecture](1.3-message-pipeline-architecture.md)
- [2 Class File Deserialization](2-class-file-deserialization.md)
  - [2.1 ClassFileDeserializer and Constant Pool](2.1-classfiledeserializer-and-constant-pool.md)
  - [2.2 Attribute Model](2.2-attribute-model.md)
- [3 Java Syntax Model (AST)](3-java-syntax-model-ast.md)
  - [3.1 Expression Nodes](3.1-expression-nodes.md)
  - [3.2 Declaration and Statement Nodes](3.2-declaration-and-statement-nodes.md)
  - [3.3 Type System Model](3.3-type-system-model.md)
  - [3.4 Visitor Infrastructure and Collections](3.4-visitor-infrastructure-and-collections.md)
- [4 Class File to Java Syntax Conversion](4-class-file-to-java-syntax-conversion.md)
  - [4.1 Declaration Conversion](4.1-declaration-conversion.md)
  - [4.2 Control Flow Graph Construction and Reduction](4.2-control-flow-graph-construction-and-reduction.md)
  - [4.3 Bytecode Parsing to Expressions](4.3-bytecode-parsing-to-expressions.md)
  - [4.4 Statement Generation](4.4-statement-generation.md)
  - [4.5 Local Variables and Frames](4.5-local-variables-and-frames.md)
  - [4.6 Type Resolution: TypeMaker](4.6-type-resolution-typemaker.md)
  - [4.7 Generics: Type Parameter to Type Argument Binding](4.7-generics-type-parameter-to-type-argument-binding.md)
  - [4.8 AST Update Passes (Steps 0–2)](4.8-ast-update-passes-steps-0-2.md)
- [5 Source Generation Backend](5-source-generation-backend.md)
  - [5.1 Java Syntax to Fragments](5.1-java-syntax-to-fragments.md)
  - [5.2 Layout and Line Number Realignment](5.2-layout-and-line-number-realignment.md)
  - [5.3 Tokenizer and Token Writer](5.3-tokenizer-and-token-writer.md)
- [6 Testing Infrastructure](6-testing-infrastructure.md)
  - [6.1 Language Feature Test Suites](6.1-language-feature-test-suites.md)
  - [6.2 Test Utilities: Loaders, Printers, Compiler](6.2-test-utilities-loaders-printers-compiler.md)
  - [6.3 Test Fixtures and JDK Data Archives](6.3-test-fixtures-and-jdk-data-archives.md)
- [7 Glossary](7-glossary.md)

## 附：结构清单外的页
- [BasicBlock and Loop Models](x1-basicblock-and-loop-models.md)
- [ControlFlowGraphReducer and Loop Reducer](x2-controlflowgraphreducer-and-loop-reducer.md)
