<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Query Execution and Filtering · fetched 2026-11-19 -->

# Query Execution and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/core/src/exec/QueryContext.h](internal/core/src/exec/QueryContext.h)
- [internal/core/src/exec/expression/BinaryArithOpEvalRangeExpr.cpp](internal/core/src/exec/expression/BinaryArithOpEvalRangeExpr.cpp)
- [internal/core/src/exec/expression/BinaryArithOpEvalRangeExpr.h](internal/core/src/exec/expression/BinaryArithOpEvalRangeExpr.h)
- [internal/core/src/exec/expression/BinaryRangeExpr.cpp](internal/core/src/exec/expression/BinaryRangeExpr.cpp)
- [internal/core/src/exec/expression/BinaryRangeExpr.h](internal/core/src/exec/expression/BinaryRangeExpr.h)
- [internal/core/src/exec/expression/ColumnExpr.cpp](internal/core/src/exec/expression/ColumnExpr.cpp)
- [internal/core/src/exec/expression/ColumnExpr.h](internal/core/src/exec/expression/ColumnExpr.h)
- [internal/core/src/exec/expression/CompareExpr.cpp](internal/core/src/exec/expression/CompareExpr.cpp)
- [internal/core/src/exec/expression/CompareExpr.h](internal/core/src/exec/expression/CompareExpr.h)
- [internal/core/src/exec/expression/ExistsExpr.cpp](internal/core/src/exec/expression/ExistsExpr.cpp)
- [internal/core/src/exec/expression/Expr.cpp](internal/core/src/exec/expression/Expr.cpp)
- [internal/core/src/exec/expression/Expr.h](internal/core/src/exec/expression/Expr.h)
- [internal/core/src/exec/expression/GISFunctionFilterExpr.cpp](internal/core/src/exec/expression/GISFunctionFilterExpr.cpp)
- [internal/core/src/exec/expression/JsonContainsExpr.cpp](internal/core/src/exec/expression/JsonContainsExpr.cpp)
- [internal/core/src/exec/expression/JsonContainsExpr.h](internal/core/src/exec/expression/JsonContainsExpr.h)
- [internal/core/src/exec/expression/TermExpr.cpp](internal/core/src/exec/expression/TermExpr.cpp)
- [internal/core/src/exec/expression/TermExpr.h](internal/core/src/exec/expression/TermExpr.h)
- [internal/core/src/exec/expression/UnaryExpr.cpp](internal/core/src/exec/expression/UnaryExpr.cpp)
- [internal/core/src/exec/expression/UnaryExpr.h](internal/core/src/exec/expression/UnaryExpr.h)
- [internal/core/src/exec/operator/VectorSearchNode.cpp](internal/core/src/exec/operator/VectorSearchNode.cpp)
- [internal/core/src/query/ExecPlanNodeVisitor.cpp](internal/core/src/query/ExecPlanNodeVisitor.cpp)
- [internal/core/src/segcore/SegmentChunkReader.cpp](internal/core/src/segcore/SegmentChunkReader.cpp)
- [internal/core/src/segcore/SegmentChunkReader.h](internal/core/src/segcore/SegmentChunkReader.h)
- [internal/core/unittest/test_offsets_eval_correctness.cpp](internal/core/unittest/test_offsets_eval_correctness.cpp)

</details>



This document describes how query execution and filtering work in Segcore, the C++ core engine that processes search and retrieval operations on segment data. It covers the visitor pattern used for plan execution, expression evaluation (including Unary, Term, and Range expressions), bitset-based filtering mechanisms, and the bulk data retrieval patterns used to fetch target fields.

## Query Execution Architecture

### ExecPlanNodeVisitor Pattern

Milvus uses the **Visitor pattern** to execute query plans on segments. The `ExecPlanNodeVisitor` class [internal/core/src/query/ExecPlanNodeVisitor.cpp:48]() traverses plan nodes and executes them against segment data. It utilizes `milvus::exec::Task` to manage the lifecycle of query execution [internal/core/src/query/ExecPlanNodeVisitor.cpp:60-61]().

Chart Title: Query Plan Execution Flow in Code Entity Space
```mermaid
graph TB
    ClientReq["Client Request"] --> Plan["query::Plan"]
    Plan --> PlanNode["query::PlanNode"]
    PlanNode --> Visitor["query::ExecPlanNodeVisitor"]
    Visitor --> Task["milvus::exec::Task"]
    Task --> ExprSet["milvus::exec::ExprSet"]
    ExprSet --> Segment["segcore::SegmentInternalInterface"]
    Segment -.implements.-> SealedSeg["ChunkedSegmentSealedImpl"]
    Segment -.implements.-> GrowingSeg["SegmentGrowingImpl"]
    Task --> SearchResult["SearchResult"]
    Task --> RetrieveResult["RetrieveResults"]
    
    subgraph "Plan Execution"
        Visitor --> VectorSearch["vector_search()"]
        Visitor --> Filter["Bitset Filtering"]
        Visitor --> BulkSub["bulk_subscript()"]
    end
    
    VectorSearch --> SearchResult
    Filter --> SearchResult
    BulkSub --> RetrieveResult
```
Sources: [internal/core/src/query/ExecPlanNodeVisitor.cpp:48-111](), [internal/core/src/exec/expression/Expr.h:170-195]()

### Search and Retrieve Entry Points

The segment interface provides two main query execution entry points: `Search()` and `Retrieve()`. Both delegate to `ExecPlanNodeVisitor` which walks the plan tree. The execution flow involves creating a `QueryContext` [internal/core/src/exec/QueryContext.h:25]() to hold segment metadata and query parameters.

Chart Title: Execution Sequence for Search and Retrieve
```mermaid
sequenceDiagram
    participant Client
    participant Segment as SegmentInternalInterface
    participant Visitor as ExecPlanNodeVisitor
    participant Task as milvus::exec::Task
    participant ExprSet as milvus::exec::ExprSet
    
    Client->>Segment: Search(plan, timestamp)
    Segment->>Visitor: ExecuteTask(plan, query_context)
    Visitor->>Task: Create(plan, query_context)
    loop For each batch
        Task->>ExprSet: Eval()
        ExprSet->>Segment: Evaluate Predicates
        Segment-->>Task: TargetBitmap (Bitset)
    end
    Task-->>Visitor: RowVectorPtr
    Visitor-->>Segment: SearchResult/RetrieveResults
```
Sources: [internal/core/src/query/ExecPlanNodeVisitor.cpp:48-111](), [internal/core/src/exec/expression/Expr.cpp:83-98]()

## Filtering Mechanisms

### Bitset-Based Filtering

Query filtering in Segcore uses **bitsets** where each bit represents whether a row should be included (0) or excluded (1) from results. The visitor operators evaluate relational and logical expressions, yielding `TargetBitmap` containers that represent the filtered bitset [internal/core/src/query/ExecPlanNodeVisitor.cpp:64-83]().

Chart Title: Expression Evaluation Path Resolution
```mermaid
graph LR
    EvalCtx["milvus::exec::EvalCtx"] --> ExprEval["milvus::exec::Expr::Eval()"]
    ExprEval --> ExecPath{"ExprExecPath"}
    ExecPath -->|RawData| BruteForce["Sequential/Random Scan"]
    ExecPath -->|ScalarIndex| IndexScan["index::ScalarIndex"]
    ExecPath -->|PkIndex| PkScan["ExecPkTermImpl"]
    ExecPath -->|JsonStats| StatsScan["JsonStats Exists"]
    BruteForce --> ApplyValid["milvus::exec::ApplyValidMask()"]
    IndexScan --> ApplyValid
    ApplyValid --> TargetBitmap["bitset::TargetBitmap"]
```
Sources: [internal/core/src/exec/expression/Expr.h:53-121](), [internal/core/src/exec/expression/TermExpr.cpp:60-72]()

### Expression Evaluation

Scalar filtering is handled by `milvus::exec::Expr` [internal/core/src/exec/expression/Expr.h:170]() and its physical implementations. The system determines an execution path via `ExprExecPath` [internal/core/src/exec/expression/Expr.h:54-60]():

| Path | Description | Code Reference |
| :--- | :--- | :--- |
| `RawData` | Brute-force scan of raw data | [internal/core/src/exec/expression/Expr.h:55]() |
| `ScalarIndex` | Pinned scalar index | [internal/core/src/exec/expression/Expr.h:56]() |
| `PkIndex` | Primary Key range/term optimization | [internal/core/src/exec/expression/Expr.h:57]() |
| `TextIndex` | Inverted text index | [internal/core/src/exec/expression/Expr.h:58]() |
| `JsonStats` | JSON key statistics for Exists queries | [internal/core/src/exec/expression/Expr.h:59]() |

#### 1. Term Expressions (`PhyTermFilterExpr`)
Evaluates `IN` and `Equality` filters. It supports skipping segments using `CanSkipSegment` [internal/core/src/exec/expression/TermExpr.cpp:177]() by checking min/max values against the segment's `SkipIndex`. For Primary Keys, it uses `ExecPkTermImpl` [internal/core/src/exec/expression/TermExpr.cpp:68-71]().

#### 2. Range Expressions (`PhyUnaryRangeFilterExpr` & `PhyBinaryRangeFilterExpr`)
Handles comparison operators (`>`, `<`, `>=`, `<=`). `PhyUnaryRangeFilterExpr::Eval` [internal/core/src/exec/expression/UnaryExpr.cpp:183]() handles single-bound ranges, while `PhyBinaryRangeFilterExpr::Eval` [internal/core/src/exec/expression/BinaryRangeExpr.cpp:54]() handles two-bound ranges (e.g., `a < x < b`).

#### 3. JSON and Array Expressions
- **`PhyJsonContainsFilterExpr`**: Evaluates `JSON_CONTAINS` and `JSON_CONTAINS_ALL/ANY` [internal/core/src/exec/expression/JsonContainsExpr.cpp:128](). It uses a `ContainsAllMatcher` [internal/core/src/exec/expression/JsonContainsExpr.cpp:54]() for efficient set-based matching.
- **`PhyExistsFilterExpr`**: Checks for the existence of a key in a JSON field [internal/core/src/exec/expression/ExistsExpr.cpp:57](). It can use `ExprExecPath::JsonStats` to avoid scanning data if statistics indicate the key is missing [internal/core/src/exec/expression/ExistsExpr.cpp:48-52]().

#### 4. Arithmetic Range Expressions (`PhyBinaryArithOpEvalRangeExpr`)
Evaluates expressions involving arithmetic, such as `a + 1 > 10`. It supports various operators like `Add`, `Sub`, `Mul`, `Div`, `Mod`, and Bitwise operations [internal/core/src/exec/expression/BinaryArithOpEvalRangeExpr.cpp:41-110]().

Sources: [internal/core/src/exec/expression/Expr.h:53-121](), [internal/core/src/exec/expression/TermExpr.cpp:59-172](), [internal/core/src/exec/expression/UnaryExpr.cpp:183](), [internal/core/src/exec/expression/BinaryRangeExpr.cpp:54-106](), [internal/core/src/exec/expression/JsonContainsExpr.cpp:54-125](), [internal/core/src/exec/expression/ExistsExpr.cpp:48-82](), [internal/core/src/exec/expression/BinaryArithOpEvalRangeExpr.cpp:41-110]()

## Filter Application and Caching

### Filter Bits Node and Caching
The physical execution of filter expressions compiles nodes into an executable set handled by `ExprSet::Eval` [internal/core/src/exec/expression/Expr.cpp:83-98](). Expression caching mechanisms can bypass redundant evaluations across segments using cache slots [internal/core/src/exec/expression/Expr.h:36]().

### Validity Masking
Milvus handles nullable columns by maintaining a validity bitset. `ApplyValidMask` [internal/core/src/exec/expression/Expr.h:96-121]() is used to clear result bits for rows where the input data is null. It uses `std::countr_zero` to efficiently iterate over null bits in 64-row blocks [internal/core/src/exec/expression/Expr.h:105-115]().

Sources: [internal/core/src/exec/expression/Expr.h:36-121](), [internal/core/src/exec/expression/Expr.cpp:83-98]()

## Primary Key Management Strategies

Primary keys are handled with high performance optimization paths. The `PkIndex` execution path allows direct lookup in the segment's PK index or range check [internal/core/src/exec/expression/Expr.h:57]().

- **Term Filtering**: `ExecPkTermImpl` [internal/core/src/exec/expression/TermExpr.cpp:68-71]() retrieves offsets directly from the segment's PK metadata.
- **Range Filtering**: For sealed segments, PK ranges are optimized using the segment's sorted PK index if available.

Sources: [internal/core/src/exec/expression/Expr.h:57](), [internal/core/src/exec/expression/TermExpr.cpp:68-71]()

## Bulk Data Retrieval

Retrieval of non-vector fields (target entries) is performed after the filtering/search stage. The `fillDataArrayFromColumnVector` function [internal/core/src/query/ExecPlanNodeVisitor.cpp:136-184]() converts internal `ColumnVector` data into the `DataArray` protobuf format returned to the proxy. This includes copying validity data bit-by-bit or in bytes for better performance [internal/core/src/query/ExecPlanNodeVisitor.cpp:144-173]().

Sources: [internal/core/src/query/ExecPlanNodeVisitor.cpp:136-184]()

---

