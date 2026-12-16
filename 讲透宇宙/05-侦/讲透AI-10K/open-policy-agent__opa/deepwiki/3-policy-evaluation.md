<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 3 Policy Evaluation · fetched 2026-11-19 -->

# Policy Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rego/rego.go](rego/rego.go)
- [rego/rego_test.go](rego/rego_test.go)
- [topdown/builtins.go](topdown/builtins.go)
- [topdown/cache/cache.go](topdown/cache/cache.go)
- [topdown/copypropagation/copypropagation.go](topdown/copypropagation/copypropagation.go)
- [topdown/http.go](topdown/http.go)
- [topdown/query.go](topdown/query.go)
- [topdown/trace.go](topdown/trace.go)
- [v1/rego/rego.go](v1/rego/rego.go)
- [v1/rego/rego_bench_test.go](v1/rego/rego_bench_test.go)
- [v1/rego/rego_test.go](v1/rego/rego_test.go)
- [v1/server/authorizer/authorizer_test.go](v1/server/authorizer/authorizer_test.go)
- [v1/server/types/types.go](v1/server/types/types.go)
- [v1/topdown/copypropagation/copypropagation.go](v1/topdown/copypropagation/copypropagation.go)
- [v1/topdown/eval.go](v1/topdown/eval.go)
- [v1/topdown/eval_bench_test.go](v1/topdown/eval_bench_test.go)
- [v1/topdown/query.go](v1/topdown/query.go)
- [v1/topdown/save.go](v1/topdown/save.go)
- [v1/topdown/topdown_bench_test.go](v1/topdown/topdown_bench_test.go)
- [v1/topdown/topdown_partial_test.go](v1/topdown/topdown_partial_test.go)
- [v1/topdown/topdown_test.go](v1/topdown/topdown_test.go)
- [v1/topdown/trace_test.go](v1/topdown/trace_test.go)

</details>



This page provides an overview of OPA's policy evaluation system: how compiled Rego policies are executed against input and data to produce results. It covers the high-level `rego` API, the `topdown` evaluator, the built-in function system, partial evaluation, and query tracing.

For details on how policies are parsed and compiled before evaluation, see the [Core Language System](#2) and [Compilation Process](#2.4) pages. For the server-side REST endpoints that invoke evaluation, see [REST API](#4.4).

---

## Evaluation Pipeline

When OPA evaluates a policy, it moves data through a pipeline: raw configuration and policy strings are parsed, compiled, and handed off to the topdown evaluator, which resolves the query against the data store and returns a `ResultSet`.

**Evaluation Pipeline: rego API to ResultSet**

```mermaid
flowchart TD
    opts["rego.New(v1.Rego)"] --> regoObj["rego.Rego"]
    regoObj --> pfe["rego.PrepareForEval(ctx)\n→ rego.PreparedEvalQuery"]
    regoObj --> pfpe["rego.PrepareForPartialEval(ctx)\n→ rego.PreparedPartialQuery"]
    pfe --> eval["rego.PreparedEvalQuery.Eval(ctx, ...rego.EvalOption)"]
    pfpe --> peval["rego.PreparedPartialQuery.PartialEval(ctx, ...rego.EvalOption)"]
    eval --> rs["rego.ResultSet\n([]rego.Result)"]
    peval --> pq["rego.PartialQueries\n(Queries + Support)"]
    rs --> result["rego.Result\n  rego.Vars (Bindings)\n  []rego.ExpressionValue"]
    pq --> residual["Residual Rego queries\nfor downstream evaluation"]
```

Sources: [rego/rego.go:1-193](), [v1/rego/rego.go:50-128]()

At the core, the topdown evaluator resolves queries by working top-down through rule bodies, unifying variables with values from the `data` document, the `input` document, and built-in function results.

---

## The `rego` Package: High-Level API

The `rego` package ([rego/rego.go]()) is the primary API for embedding policy evaluation into Go programs. It provides a simplified wrapper around the underlying `v1/rego` implementation.

### Construction and Preparation

The `Rego` object is constructed by `New()` with functional options and then prepared for one of two evaluation modes:

| Method | Returns | Use case |
|---|---|---|
| `PrepareForEval(ctx)` | `PreparedEvalQuery` | Full evaluation with known inputs |
| `PrepareForPartialEval(ctx)` | `PreparedPartialQuery` | Partial evaluation with unknown inputs |

`PreparedEvalQuery` and `PreparedPartialQuery` cache compiled state so that repeated evaluations against changing inputs avoid re-compiling policies.

### Configuration Options

Options are passed to `rego.New()` as functional arguments. Key categories include policy sources (e.g., `rego.Module`, `rego.Load`), data sources (`rego.Input`, `rego.Store`), and diagnostic tools (`rego.Metrics`, `rego.Instrument`).

Sources: [rego/rego.go:192-200](), [v1/rego/rego.go:197-225]()

### Evaluation Options (`EvalOption`)

At evaluation time, `PreparedEvalQuery.Eval()` accepts `EvalOption` arguments that override certain options without rebuilding the prepared query:

| EvalOption | Purpose | File Reference |
|---|---|---|
| `EvalInput` | Set the input document | [rego/rego.go:46-48]() |
| `EvalMetrics` | Collect timing and counter metrics | [rego/rego.go:55-58]() |
| `EvalTransaction` | Specify storage transaction | [rego/rego.go:60-63]() |
| `EvalQueryTracer` | Attach a query tracer | [rego/rego.go:77-80]() |
| `EvalTime` | Override wall clock time for `time.now_ns()` | [rego/rego.go:119-123]() |
| `EvalInterQueryBuiltinCache` | Shared cache across queries | [rego/rego.go:131-135]() |
| `EvalRuleIndexing` | Enable/disable rule indexing optimization | [rego/rego.go:107-111]() |
| `EvalEarlyExit` | Enable/disable early-exit optimization | [rego/rego.go:113-117]() |

### Result Types

An empty `ResultSet` (length 0) means the query was **undefined** — no rule produced a result. A non-empty `ResultSet` contains one `Result` per successful evaluation path, containing variable bindings and expression values.

Sources: [rego/rego.go:175-184](), [v1/rego/rego.go:50-61]()

---

## Topdown Evaluator

The topdown evaluator lives in the `topdown` package. It is the engine that resolves Rego queries by recursively evaluating rule bodies.

**Topdown Package: Core Types**

```mermaid
flowchart LR
    body["ast.Body\n(query)"] --> nq["topdown.NewQuery(ast.Body)\n→ *topdown.Query"]
    nq --> run["topdown.Query.Run(ctx)\n→ topdown.QueryResultSet, error"]
    run --> qrs["topdown.QueryResultSet\n([]topdown.QueryResult)"]
    qrs --> qr["topdown.QueryResult\n  map[ast.Var]*ast.Term"]
```

Sources: [topdown/query.go:1-24](), [v1/topdown/eval.go:73-127]()

The `topdown.Query` type (via `NewQuery`) is the lower-level API used internally by the `rego` package. It operates directly on `ast.Body` objects and returns `QueryResultSet` containing variable bindings as `ast.Term` values. The core execution loop is managed by the internal `eval` struct.

For details on the evaluation algorithm, bindings, and evaluation modes, see [Evaluation Engine](#3.1).

---

## Built-in Functions

OPA ships a large library of built-in functions. Their implementation is managed via the `BuiltinFunc` interface and a registration system.

**Built-in Function Registration Flow**

```mermaid
flowchart TD
    impl["topdown.BuiltinFunc\nfunc(BuiltinContext, []*ast.Term, func(*ast.Term) error) error"] --> rg["topdown.RegisterBuiltinFunc(name, BuiltinFunc)"]
    rg --> v1rg["v1.RegisterBuiltinFunc(name, f)"]
    v1rg --> eval["v1.topdown.eval.builtinFunc(name)\n(dispatches calls at runtime)"]
```

Sources: [topdown/builtins.go:28-39](), [v1/topdown/eval.go:207-222]()

### `BuiltinFunc` Interface

The interface that all built-in implementations satisfy is defined in [topdown/builtins.go:33-33]():

```go
type BuiltinFunc = v1.BuiltinFunc
```

- `BuiltinContext` provides access to the request `context.Context`, inter-query cache, and other evaluator state.
- `operands` are the plugged (unified) argument terms at the call site.
- `iter` is called once per output value; returning without calling `iter` means the built-in is undefined for those inputs.

For a full treatment of built-in registration, caching, and categories, see [Built-in Functions](#3.3).

---

## Partial Evaluation

Partial evaluation allows OPA to evaluate a query against partially-known inputs, producing residual queries.

**Partial Evaluation Flow**

```mermaid
flowchart TD
    ppeq["rego.PreparedPartialQuery"] --> pe["PartialEval(ctx, ...EvalOption)\n→ rego.PartialQueries"]
    pe --> pq["rego.PartialQueries\n  Queries []ast.Body\n  Support []*ast.Module"]
    pq --> cp["copypropagation.CopyPropagator\n→ optimized residual query"]
```

Sources: [rego/rego.go:30-36](), [topdown/copypropagation/copypropagation.go:12-34]()

`CopyPropagator` (in `topdown/copypropagation`) performs a post-processing pass on the partial evaluation result, removing intermediate variables where possible. For example, a residual query `input.x = a; a > 1` is simplified to `input.x > 1`.

For the full treatment of partial evaluation, see [Partial Evaluation](#3.5).

---

## Tracing and Debugging

The topdown evaluator emits structured trace events during evaluation. These events can be consumed by any implementation of the `QueryTracer` interface.

**Trace Event Types**

| Event Op | Description | File Reference |
|---|---|---|
| `EnterOp` | Emitted when a new query is about to be evaluated | [topdown/trace.go:18-18]() |
| `ExitOp` | Emitted when a query has evaluated to true | [topdown/trace.go:21-21]() |
| `EvalOp` | Emitted when an expression is about to be evaluated | [topdown/trace.go:24-24]() |
| `FailOp` | Emitted when an expression evaluates to false | [topdown/trace.go:34-34]() |
| `RedoOp` | Emitted when an expression is being re-evaluated | [topdown/trace.go:27-27]() |

Sources: [topdown/trace.go:13-56]()

### Inter-Query Cache

Built-in functions can use a shared `InterQueryCache` to avoid redundant calls across multiple evaluations. This is configured via `EvalInterQueryBuiltinCache`.

Sources: [topdown/cache/cache.go:32-45](), [rego/rego.go:131-135]()

For full details on tracing, profiling, and coverage, see [Tracing and Debugging](#3.6).

---

## Subpages

| Page | Topic |
|---|---|
| [Evaluation Engine](#3.1) | Topdown evaluator internals: `eval.go` execution loop, bindings, and evaluation modes. |
| [Rego API](#3.2) | Full `rego.New()` high-level API reference, `PreparedEvalQuery`, and `ResultSet`. |
| [Built-in Functions](#3.3) | Built-in registry, `BuiltinFunc` interface, and inter-query caching. |
| [Query Execution](#3.4) | `topdown.NewQuery`, query result sets, and interaction with the data store. |
| [Partial Evaluation](#3.5) | Unknowns, residual queries, and the `CopyPropagator`. |
| [Tracing and Debugging](#3.6) | `QueryTracer`, event types, and pretty-printing traces. |

---

