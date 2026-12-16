# DeepWiki 索引 — pypy/pypy

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-11-17
> 结构 22 页 · 全文 661193 字符

- [1 PyPy Overview](1-pypy-overview.md)
- [2 Interpreter Core](2-interpreter-core.md)
  - [2.1 Object Space and Type System](2.1-object-space-and-type-system.md)
  - [2.2 Execution Model and Bytecode Dispatch](2.2-execution-model-and-bytecode-dispatch.md)
  - [2.3 Configuration System](2.3-configuration-system.md)
  - [2.4 Built-in Type Implementations](2.4-built-in-type-implementations.md)
- [3 Just-In-Time (JIT) Compiler](3-just-in-time-jit-compiler.md)
  - [3.1 JIT Driver and Meta-Tracing](3.1-jit-driver-and-meta-tracing.md)
  - [3.2 Trace Optimization Pipeline](3.2-trace-optimization-pipeline.md)
  - [3.3 Backend Code Generation](3.3-backend-code-generation.md)
  - [3.4 JIT Testing and Verification](3.4-jit-testing-and-verification.md)
- [4 Memory Management and Garbage Collection](4-memory-management-and-garbage-collection.md)
- [5 Standard Library Modules](5-standard-library-modules.md)
  - [5.1 MicroNumPy Array Implementation](5.1-micronumpy-array-implementation.md)
  - [5.2 POSIX and Operating System Interface](5.2-posix-and-operating-system-interface.md)
  - [5.3 SQLite Database Interface](5.3-sqlite-database-interface.md)
- [6 CPython Compatibility](6-cpython-compatibility.md)
  - [6.1 C API Compatibility Layer (CPyExt)](6.1-c-api-compatibility-layer-cpyext.md)
  - [6.2 Version and Release Management](6.2-version-and-release-management.md)
- [7 RPython Framework](7-rpython-framework.md)
  - [7.1 Foreign Function Interface (RFFI)](7.1-foreign-function-interface-rffi.md)
  - [7.2 Low-Level Type System and Primitives](7.2-low-level-type-system-and-primitives.md)

## 附：结构清单外的页
- [Dictionary and Set Objects](x1-dictionary-and-set-objects.md)
- [Heap Optimization and Object Virtualization](x2-heap-optimization-and-object-virtualization.md)
- [Integer Bound Analysis and Rewrite Rules](x3-integer-bound-analysis-and-rewrite-rules.md)
- [List Objects and List Strategies](x4-list-objects-and-list-strategies.md)
- [Loop Unrolling and Virtual State](x5-loop-unrolling-and-virtual-state.md)
- [Numeric Types and Arbitrary Precision Arithmetic](x6-numeric-types-and-arbitrary-precision-arithmetic.md)
- [SIMD Vectorization](x7-simd-vectorization.md)
- [String and Unicode Types](x8-string-and-unicode-types.md)
