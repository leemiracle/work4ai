<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/tantivy · page 5 Query System · fetched 2026-11-19 -->

# Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/query/boolean_query/boolean_weight.rs](src/query/boolean_query/boolean_weight.rs)
- [src/query/boolean_query/mod.rs](src/query/boolean_query/mod.rs)
- [src/query/mod.rs](src/query/mod.rs)
- [src/query/term_query/mod.rs](src/query/term_query/mod.rs)
- [src/query/term_query/term_scorer.rs](src/query/term_query/term_scorer.rs)
- [src/query/term_query/term_weight.rs](src/query/term_query/term_weight.rs)
- [src/query/weight.rs](src/query/weight.rs)

</details>



## Purpose and Scope

The Query System is responsible for transforming user search requests into executable scoring computations over document segments. This page describes the core query processing architecture, focusing on the `Query` → `Weight` → `Scorer` hierarchy, the role of `EnableScoring`, and how queries are distributed across segments for parallel execution.

For information about parsing user query strings into `Query` objects, see [Query Grammar and Parsing](#5.1). For details on specific query execution strategies and scorer implementations, see [Query Execution](#5.2). For specialized query types like fuzzy matching and phrase queries, see [Specialized Query Types](#5.3).

## Query Processing Architecture

Tantivy's query system is built around a three-level abstraction that separates query representation from execution:

1. **Query**: A logical representation of a search request, independent of any particular segment
2. **Weight**: A segment-specific specialization of a query that encapsulates scoring parameters
3. **Scorer**: An iterator over matching documents in a segment that can compute relevance scores

This separation enables query reuse across segments, parallel execution, and optimization at each level.

```mermaid
graph TB
    subgraph "Query Construction"
        UserInput["User Query String"]
        QP["QueryParser"]
        QueryObj["Box&lt;dyn Query&gt;"]
    end
    
    subgraph "Weight Creation Per Segment"
        QueryObj --> Weight1["Weight (Segment 1)"]
        QueryObj --> Weight2["Weight (Segment 2)"]
        QueryObj --> WeightN["Weight (Segment N)"]
        
        EnableScoring["EnableScoring"]
        EnableScoring -.-> Weight1
        EnableScoring -.-> Weight2
        EnableScoring -.-> WeightN
    end
    
    subgraph "Scorer Creation"
        Weight1 --> Scorer1["Scorer (Segment 1)"]
        Weight2 --> Scorer2["Scorer (Segment 2)"]
        WeightN --> ScorerN["Scorer (Segment N)"]
        
        SR1["SegmentReader 1"]
        SR2["SegmentReader 2"]
        SRN["SegmentReader N"]
        
        SR1 --> Scorer1
        SR2 --> Scorer2
        SRN --> ScorerN
    end
    
    subgraph "Document Iteration"
        Scorer1 --> DocSet1["DocSet::advance()"]
        Scorer1 --> Score1["Scorer::score()"]
        
        DocSet1 --> Doc1["doc: DocId"]
        Score1 --> ScoreVal["score: Score"]
    end
    
    UserInput --> QP
    QP --> QueryObj
```

**Diagram 1: Query Processing Flow from User Input to Document Scoring**

Sources: [src/query/query.rs](), [src/query/weight.rs:66-133](), [src/query/scorer.rs:8-24]()

## The Query Trait

The `Query` trait represents a logical search operation. It is the primary entry point for search requests and defines how a query is transformed into executable weights for each segment.

| Method | Purpose | Returns |
|--------|---------|---------|
| `weight()` | Creates a segment-independent `Weight` | `Box<dyn Weight>` |
| `query_terms()` | Extracts terms used by the query | Calls callback with terms |
| `count()` | Counts matching documents across all segments | `u32` |
| `explain()` | Explains score for a specific document | `Explanation` |

The `Query` trait is defined in [src/query/query.rs]() and implemented by numerous concrete types exported in [src/query/mod.rs:37-69]().

### Query Type Hierarchy

```mermaid
graph TB
    Query["Query Trait<br/>(src/query/query.rs)"]
    
    Query --> TermQuery["TermQuery<br/>Single term match"]
    Query --> BooleanQuery["BooleanQuery<br/>Boolean combinations"]
    Query --> PhraseQuery["PhraseQuery<br/>Ordered term sequences"]
    Query --> RangeQuery["RangeQuery<br/>Value ranges"]
    Query --> FuzzyQuery["FuzzyTermQuery<br/>Edit distance matching"]
    Query --> RegexQuery["RegexQuery<br/>Pattern matching"]
    Query --> AllQuery["AllQuery<br/>Match all documents"]
    Query --> EmptyQuery["EmptyQuery<br/>Match no documents"]
    Query --> BoostQuery["BoostQuery<br/>Score multiplier wrapper"]
    Query --> ConstScoreQuery["ConstScoreQuery<br/>Fixed score wrapper"]
    Query --> DisjunctionMaxQuery["DisjunctionMaxQuery<br/>Best clause score"]
    Query --> PhrasePrefixQuery["PhrasePrefixQuery<br/>Phrase with prefix"]
    Query --> ExistsQuery["ExistsQuery<br/>Field presence"]
    Query --> MoreLikeThisQuery["MoreLikeThisQuery<br/>Similar documents"]
    Query --> TermSetQuery["TermSetQuery<br/>Term set membership"]
    
    BooleanQuery --> SubQueries["Vec&lt;(Occur, Box&lt;dyn Query&gt;)&gt;"]
    SubQueries --> Must["Occur::Must<br/>AND logic"]
    SubQueries --> Should["Occur::Should<br/>OR logic"]
    SubQueries --> MustNot["Occur::MustNot<br/>NOT logic"]
```

**Diagram 2: Query Type Hierarchy with Concrete Implementations**

Sources: [src/query/mod.rs:37-69](), [src/query/boolean_query/mod.rs](), [src/query/term_query/mod.rs]()

## The Weight Trait

A `Weight` is a query specialized for a particular set of segments. It contains precomputed statistics (like term frequencies and document counts) needed for scoring, and can create `Scorer` instances for individual segments.

**Key Responsibilities:**

- Store scoring parameters (e.g., BM25 weights computed from term statistics)
- Create `Scorer` instances for specific segments
- Provide optimized iteration methods (`for_each`, `for_each_no_score`, `for_each_pruning`)
- Generate score explanations for debugging

```mermaid
graph TB
    Weight["Weight Trait<br/>(src/query/weight.rs:66-133)"]
    
    Weight --> scorer["scorer(reader, boost)<br/>Returns Box&lt;dyn Scorer&gt;"]
    Weight --> explain["explain(reader, doc)<br/>Returns Explanation"]
    Weight --> count["count(reader)<br/>Returns u32"]
    Weight --> for_each["for_each(reader, callback)<br/>Iterate with scores"]
    Weight --> for_each_no_score["for_each_no_score(reader, callback)<br/>Iterate without scores"]
    Weight --> for_each_pruning["for_each_pruning(threshold, reader, callback)<br/>Iterate with pruning"]
    
    subgraph "Concrete Weight Types"
        TermWeight["TermWeight<br/>(term_query/term_weight.rs)"]
        BooleanWeight["BooleanWeight&lt;TScoreCombiner&gt;<br/>(boolean_query/boolean_weight.rs)"]
        Bm25Weight["Bm25Weight<br/>(bm25.rs)"]
    end
    
    Weight -.implements.- TermWeight
    Weight -.implements.- BooleanWeight
    
    TermWeight --> Bm25Weight
```

**Diagram 3: Weight Trait and Key Implementations**

Sources: [src/query/weight.rs:66-133](), [src/query/term_query/term_weight.rs:13-144](), [src/query/boolean_query/boolean_weight.rs:100-378]()

### Weight Creation Process

The transformation from `Query` to `Weight` happens through the `Query::weight()` method, which accepts an `EnableScoring` parameter:

```mermaid
graph LR
    Query["Query::weight(enable_scoring)"]
    
    Query --> CheckScoring{"EnableScoring?"}
    
    CheckScoring -->|"enabled"| ComputeStats["Compute BM25 Statistics<br/>- Term frequencies<br/>- Document counts<br/>- Average field norms"]
    CheckScoring -->|"disabled"| SkipStats["Skip scoring setup<br/>Use constant weights"]
    
    ComputeStats --> CreateWeight["Create Weight<br/>with scoring_enabled=true"]
    SkipStats --> CreateWeight2["Create Weight<br/>with scoring_enabled=false"]
    
    CreateWeight --> Return["Box&lt;dyn Weight&gt;"]
    CreateWeight2 --> Return
```

**Diagram 4: Weight Creation with EnableScoring**

Sources: [src/query/query.rs](), [src/query/term_query/term_weight.rs:95-107](), [src/query/boolean_query/boolean_weight.rs:108-136]()

## The Scorer Trait

A `Scorer` is a segment-specific iterator over matching documents that can compute relevance scores. It extends the `DocSet` trait with scoring capabilities.

**Core Trait Definition:**

[src/query/scorer.rs:11-16]() defines the `Scorer` trait:

```
pub trait Scorer: Downcast + DocSet + 'static {
    fn score(&mut self) -> Score;
}
```

The `Scorer` inherits document iteration capabilities from `DocSet`:
- `doc()`: Returns the current document ID
- `advance()`: Moves to the next matching document
- `seek(target)`: Jumps to a document >= target
- `size_hint()`: Estimates the number of remaining documents

### Scorer Execution Flow

```mermaid
graph TB
    Weight["Weight"]
    SR["SegmentReader"]
    
    Weight --> scorer_method["weight.scorer(reader, boost)"]
    SR --> scorer_method
    
    scorer_method --> Scorer["Box&lt;dyn Scorer&gt;"]
    
    Scorer --> doc["scorer.doc()<br/>Get current DocId"]
    Scorer --> advance["scorer.advance()<br/>Move to next doc"]
    Scorer --> seek["scorer.seek(target)<br/>Jump to target"]
    Scorer --> score["scorer.score()<br/>Compute relevance"]
    
    subgraph "Iteration Pattern"
        Start["doc = scorer.doc()"]
        Check{"doc != TERMINATED?"}
        Process["Process doc<br/>score = scorer.score()"]
        Next["doc = scorer.advance()"]
        
        Start --> Check
        Check -->|"Yes"| Process
        Process --> Next
        Next --> Check
        Check -->|"No"| End["Done"]
    end
```

**Diagram 5: Scorer Creation and Iteration Pattern**

Sources: [src/query/scorer.rs:8-24](), [src/query/weight.rs:72-96](), [src/query/term_query/term_scorer.rs:100-124]()

### Concrete Scorer Implementations

| Scorer Type | Purpose | Implementation |
|-------------|---------|----------------|
| `TermScorer` | Iterates over postings for a single term | [term_query/term_scorer.rs:9-124]() |
| `Intersection<T>` | AND logic - documents matching all sub-scorers | [intersection.rs]() |
| `Disjunction<T>` | OR logic with minimum_match_required | [disjunction.rs]() |
| `BufferedUnionScorer<T>` | Optimized OR with block-based processing | [union.rs]() |
| `RequiredOptionalScorer<T>` | Required + optional clause combination | [reqopt_scorer.rs]() |
| `Exclude<T>` | Filters out documents matching exclusion scorer | [exclude.rs]() |
| `AllScorer` | Matches all documents in segment | [all_query.rs]() |
| `EmptyScorer` | Matches no documents | [empty_query.rs]() |

Sources: [src/query/mod.rs:37-69](), [src/query/term_query/term_scorer.rs](), [src/query/boolean_query/boolean_weight.rs:17-83]()

## EnableScoring Mechanism

The `EnableScoring` struct controls whether queries compute relevance scores or simply iterate over matching documents. This optimization is critical for operations like counting or filtering that don't need scores.

**EnableScoring Modes:**

| Mode | When Used | Impact |
|------|-----------|--------|
| Enabled | TopDocs, aggregations with scoring | Full BM25 computation, fieldnorm reads |
| Disabled | Count collector, existence checks | Constant scores, skip fieldnorm I/O |

**Creation Methods:**

- `EnableScoring::enabled_from_searcher(searcher)`: Enables scoring with searcher statistics
- `EnableScoring::disabled_from_schema(schema)`: Disables scoring

When scoring is disabled, weights skip expensive operations:
- No BM25 statistics computation
- No fieldnorm reads from disk
- Constant score values (typically 1.0)
- Simpler scorer implementations (e.g., `TermScorer` without scoring becomes pure posting iteration)

[src/query/boolean_query/boolean_weight.rs:260-283]() shows how `BooleanWeight` adapts based on `scoring_enabled`:

```
if self.scoring_enabled {
    self.complex_scorer(reader, boost, &self.score_combiner_fn)
} else {
    self.complex_scorer(reader, boost, DoNothingCombiner::default)
}
```

Sources: [src/query/query.rs](), [src/query/term_query/term_weight.rs:95-107](), [src/query/boolean_query/boolean_weight.rs:260-283]()

## Query Execution Across Segments

Queries execute independently on each segment, with results merged by collectors. This enables parallelization and allows each segment to use its local statistics.

```mermaid
graph TB
    subgraph "Searcher Context"
        Searcher["Searcher<br/>(Immutable Snapshot)"]
        SR1["SegmentReader 1"]
        SR2["SegmentReader 2"]
        SRN["SegmentReader N"]
        
        Searcher --> SR1
        Searcher --> SR2
        Searcher --> SRN
    end
    
    subgraph "Query Execution"
        Query["Box&lt;dyn Query&gt;"]
        Query --> weight_call["query.weight(enable_scoring)"]
        weight_call --> Weight["Weight (shared)"]
        
        Weight --> scorer1["weight.scorer(SR1, 1.0)"]
        Weight --> scorer2["weight.scorer(SR2, 1.0)"]
        Weight --> scorerN["weight.scorer(SRN, 1.0)"]
        
        scorer1 --> S1["Scorer 1"]
        scorer2 --> S2["Scorer 2"]
        scorerN --> SN["Scorer N"]
    end
    
    subgraph "Parallel Processing"
        Executor["Executor Thread Pool"]
        
        S1 --> Collector1["SegmentCollector 1"]
        S2 --> Collector2["SegmentCollector 2"]
        SN --> CollectorN["SegmentCollector N"]
        
        Executor -.distributes.- Collector1
        Executor -.distributes.- Collector2
        Executor -.distributes.- CollectorN
    end
    
    subgraph "Result Aggregation"
        Collector1 --> Fruit1["Segment Fruit 1"]
        Collector2 --> Fruit2["Segment Fruit 2"]
        CollectorN --> FruitN["Segment Fruit N"]
        
        Fruit1 --> merge["Collector::merge_fruits()"]
        Fruit2 --> merge
        FruitN --> merge
        
        merge --> Final["Final Result"]
    end
```

**Diagram 6: Query Execution Flow Across Multiple Segments**

Sources: [src/query/weight.rs:66-133](), [src/collector/mod.rs](), Diagram 3 from high-level overview

### Per-Segment Independence

Each segment maintains:
- Its own inverted index with term dictionaries and posting lists
- Independent fast fields for numeric/date access
- Segment-local document IDs (0 to max_doc)
- Optional delete bitsets

Scorers read from these segment-local data structures without coordination. The `SegmentReader` provides access:

```mermaid
graph LR
    Scorer["Scorer"]
    
    Scorer --> InvIndex["inverted_index(field)<br/>SegmentPostings"]
    Scorer --> FastFields["fast_fields()<br/>Columnar access"]
    Scorer --> FieldNorms["fieldnorms_readers()<br/>FieldNormReader"]
    Scorer --> DeleteBitset["alive_bitset()<br/>Optional&lt;AliveBitSet&gt;"]
    
    InvIndex --> Postings["SegmentPostings<br/>Iterator over (doc, freq)"]
    FastFields --> Column["Column&lt;T&gt;<br/>Random access to values"]
    FieldNorms --> NormValue["Field length normalization"]
    DeleteBitset --> Filter["Filter deleted docs"]
```

**Diagram 7: Scorer Access to Segment Data Structures**

Sources: [src/query/term_query/term_weight.rs:113-143](), [src/query/term_query/term_scorer.rs:15-26](), [src/index/segment_reader.rs]()

## Optimization Methods on Weight

The `Weight` trait provides three specialized iteration methods beyond basic `scorer()` creation:

### for_each

Standard iteration with scores: `for_each(reader, callback: &mut dyn FnMut(DocId, Score))`

Used when all matching documents need processing with their scores. The callback receives each `(doc_id, score)` pair.

Implementation in [src/query/weight.rs:89-97]():

```
fn for_each(&self, reader: &SegmentReader, callback: &mut dyn FnMut(DocId, Score))
```

### for_each_no_score

Iteration without score computation: `for_each_no_score(reader, callback: &mut dyn FnMut(&[DocId]))`

Used when only document IDs are needed (e.g., counting, existence checks). Documents are delivered in buffered batches for efficiency.

Implementation in [src/query/weight.rs:101-111]() uses block buffering:

```
let mut buffer = [0u32; COLLECT_BLOCK_BUFFER_LEN];
for_each_docset_buffered(&mut docset, &mut buffer, callback);
```

### for_each_pruning

Iteration with score thresholding: `for_each_pruning(threshold, reader, callback)`

Used for top-k retrieval where only documents scoring above a threshold matter. The callback returns updated thresholds, enabling dynamic pruning. This method enables critical optimizations like BlockWAND.

**BlockWAND Optimization:**

For `BooleanQuery` with OR clauses containing only `TermQuery` instances, [src/query/boolean_query/boolean_weight.rs:361-377]() uses specialized block-level pruning:

```
fn for_each_pruning(&self, threshold, reader, callback) -> Result<()> {
    let scorer = self.complex_scorer(reader, 1.0, &self.score_combiner_fn)?;
    match scorer {
        SpecializedScorer::TermUnion(term_scorers) => {
            block_wand(term_scorers, threshold, callback);
        }
        SpecializedScorer::Other(mut scorer) => {
            for_each_pruning_scorer(scorer.as_mut(), threshold, callback);
        }
    }
}
```

The `block_wand` function uses precomputed block maximum scores to skip entire blocks of documents that cannot exceed the threshold, dramatically reducing score computations for top-k queries.

Sources: [src/query/weight.rs:89-133](), [src/query/boolean_query/boolean_weight.rs:305-377](), [src/query/term_query/term_weight.rs:82-91]()

## Query Composition with BooleanQuery

`BooleanQuery` enables complex query construction by combining sub-queries with `Occur` clauses:

**Occur Types:**

| Occur | Semantics | Scoring Impact |
|-------|-----------|----------------|
| `Occur::Must` | Document must match (AND) | Score contributes to total |
| `Occur::Should` | Document may match (OR) | Score contributes to total |
| `Occur::MustNot` | Document must not match (NOT) | No score contribution |

**Construction Pattern:**

```
BooleanQuery::new(vec![
    (Occur::Must, term_query_a),
    (Occur::Should, term_query_b),
    (Occur::MustNot, term_query_c),
])
```

### Boolean Weight Scorer Selection

[src/query/boolean_query/boolean_weight.rs:138-258]() implements sophisticated scorer selection based on clause combinations:

```mermaid
graph TB
    Start["BooleanWeight::scorer()"]
    
    Start --> PerOccur["Group clauses by Occur type"]
    
    PerOccur --> Must["Must clauses"]
    PerOccur --> Should["Should clauses"]
    PerOccur --> MustNot["MustNot clauses"]
    
    Must --> MustScorer["intersect_scorers()<br/>Intersection scorer"]
    
    Should --> CheckMinMatch{"minimum_number<br/>_should_match"}
    CheckMinMatch -->|"= 0"| ShouldOptional["Optional scorer<br/>RequiredOptionalScorer"]
    CheckMinMatch -->|"= 1"| ShouldRequired["Union scorer<br/>BufferedUnionScorer"]
    CheckMinMatch -->|"> 1"| ShouldDisjunction["Disjunction scorer<br/>with min_match"]
    
    MustNot --> ExcludeScorer["Union of exclusions"]
    
    MustScorer --> Combine["Combine Must + Should"]
    ShouldOptional --> Combine
    ShouldRequired --> Combine
    ShouldDisjunction --> Combine
    
    Combine --> CheckExclude{"Have MustNot?"}
    CheckExclude -->|"Yes"| Exclude["Exclude scorer"]
    CheckExclude -->|"No"| Final["Final scorer"]
    
    ExcludeScorer --> Exclude
    Exclude --> Final
```

**Diagram 8: BooleanWeight Scorer Selection Logic**

**Special Optimizations:**

1. **Term-only unions**: When all OR clauses are `TermQuery` instances, uses `SpecializedScorer::TermUnion` for BlockWAND optimization [boolean_query/boolean_weight.rs:56-76]()

2. **Single clause elimination**: Single `Must` clauses skip wrapper overhead [boolean_query/boolean_weight.rs:264-271]()

3. **Score combiner selection**: Uses `DoNothingCombiner` when `scoring_enabled=false` [boolean_query/boolean_weight.rs:272-282]()

Sources: [src/query/boolean_query/boolean_weight.rs:138-258](), [src/query/boolean_query/mod.rs:1-7](), [src/query/mod.rs:35]()

## Integration with Collectors

Queries don't directly produce results—they produce `Scorer` instances that collectors consume. The separation enables flexible result aggregation strategies:

```mermaid
graph LR
    Weight["Weight"]
    Scorer["Scorer"]
    Collector["Collector"]
    
    Weight -->|"scorer(reader, boost)"| Scorer
    Collector -->|"for_segment(reader)"| SC["SegmentCollector"]
    
    Scorer -->|"doc(), score()"| SC
    
    SC -->|"collect(doc, score)"| Process["Process matches"]
    SC -->|"harvest()"| Fruit["SegmentFruit"]
    
    Fruit -->|"merge_fruits()"| Final["Final Result"]
```

**Diagram 9: Query and Collector Integration**

The collector determines which `Weight` method gets called:
- `TopDocs` → `for_each_pruning()` with BlockWAND
- `Count` → `for_each_no_score()` without scoring
- `FacetCollector` → `for_each()` with scores for ranking within facets

For more on collectors, see [Collector System](#6).

Sources: [src/query/weight.rs:66-133](), [src/collector/mod.rs]()

---

