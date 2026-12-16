<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 6 Matching Engine · fetched 2026-11-16 -->

# Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sourceimp_core.py](sourceimp_core.py)

</details>



The Matching Engine is the core component of Pigaios that identifies correspondences between functions in source code and compiled binaries. It implements a sophisticated multi-stage algorithm combining SQL-based queries, callgraph analysis, heuristic scoring, and optional machine learning to progressively discover and verify function matches with high accuracy.

For details on how features are extracted from source code, see [Source Code Processing](#4). For binary feature extraction, see [Binary Analysis with IDA Pro](#5). For ML enhancement of the matching process, see [Machine Learning Enhancement](#7).

---

## Core Architecture

The matching engine is implemented in the `CBinaryToSourceImporter` class, which serves as the central orchestrator for the entire matching process.

### CBinaryToSourceImporter Class Structure

```mermaid
graph TB
    subgraph Initialization["Initialization"]
        INIT["__init__(db_path)"]
        DB[(SQLite Database<br/>Binary: main schema<br/>Source: src schema)]
        CACHES["Initialize Caches:<br/>source_names_cache<br/>source_callees_cache<br/>binary_callees_cache<br/>source_callers_cache<br/>binary_callers_cache<br/>compare_ratios<br/>binary_funcs_cache"]
        ML["ML Model<br/>ml_classifier<br/>ml_model"]
    end
    
    subgraph State["Matching State"]
        BEST["best_matches<br/>dict[src_id] = (ea, name, heur, score, reasons, ml, qr)"]
        DUBIOUS["dubious_matches<br/>dict[src_id] = match_data"]
        COMPARED["being_compared<br/>list[src_id]"]
    end
    
    subgraph Config["Configuration"]
        MINLVL["min_level<br/>Minimum score for calculations"]
        MINDIS["min_display_level<br/>Minimum score to show results"]
        MAXCART["max_cartesian_product<br/>= 10000"]
        PSEUDO["pseudo<br/>Decompiled code cache"]
    end
    
    INIT --> DB
    INIT --> CACHES
    INIT --> ML
    INIT --> State
    INIT --> Config
```

**Sources:** [sourceimp_core.py:157-186]()

The class maintains several critical data structures:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `best_matches` | `dict[int, tuple]` | Maps source function IDs to their best binary match (ea, name, heuristic, score, reasons, ml_score, quick_ratio) |
| `dubious_matches` | `dict[int, tuple]` | Debug information for matches that were discarded during refinement |
| `being_compared` | `list[int]` | Prevents infinite recursion during function comparison |
| `compare_ratios` | `dict[str, tuple]` | Cache of comparison results indexed by "src_id-bin_id" |
| `source_names_cache` | `dict[int, str]` | Cache mapping source function IDs to names |
| `source_callees_cache` | `dict[int, list]` | Cache of callees for each source function |
| `binary_callees_cache` | `dict[int, list]` | Cache of callees for each binary function |
| `source_callers_cache` | `dict[int, list]` | Cache of callers for each source function |
| `binary_callers_cache` | `dict[int, list]` | Cache of callers for each binary function |
| `binary_funcs_cache` | `dict[int, int]` | Cache mapping binary EAs to function IDs |

**Sources:** [sourceimp_core.py:171-182]()

---

## Three-Stage Matching Process

The matching algorithm operates in three distinct stages that progressively discover and refine function matches.

### Process Flow Diagram

```mermaid
flowchart TD
    START["Start Matching"]
    
    subgraph Stage1["Stage 1: Initial SQL-Based Matches"]
        S1A["Attributes Matching<br/>HEUR: ATTRIBUTES_MATCHING"]
        S1B["Rare Constants<br/>HEUR: SAME_RARE_CONSTANT"]
        S1C["Guessed Function Names<br/>HEUR: SAME_GUESSED_FUNCTION"]
        S1D["Source File Hints<br/>HEUR: SAME_SOURCE_FILE"]
        
        S1A --> COMPARE1["compare_functions()"]
        S1B --> COMPARE1
        S1C --> COMPARE1
        S1D --> COMPARE1
    end
    
    subgraph Stage2["Stage 2: Callgraph Expansion"]
        ITER["Iteration Loop<br/>while new_matches > 0"]
        NEARBY["find_nearby_functions()<br/>HEUR: NEARBY_FUNCTION"]
        CALLGRAPH["find_one_callgraph_match()<br/>HEUR: CALLGRAPH_MATCH"]
        CALLEE["Specific Callee Search<br/>HEUR: SPECIFIC_CALLEE_SEARCH"]
        
        ITER --> NEARBY
        ITER --> CALLGRAPH
        NEARBY --> COMPARE2["compare_functions()"]
        CALLGRAPH --> COMPARE2
        COMPARE2 --> CALLEE
        CALLEE --> COMPARE2
    end
    
    subgraph Stage3["Stage 3: Refinement"]
        CHOOSE["choose_best_matches()<br/>Resolve conflicts"]
        FILTER["Filter by min_level<br/>Remove false positives"]
    end
    
    START --> Stage1
    Stage1 --> CALCMIN["Calculate min_level<br/>and min_display_level"]
    CALCMIN --> Stage2
    Stage2 --> Stage3
    Stage3 --> CONVERGE{"Converged?<br/>No new matches"}
    CONVERGE -->|No| ITER
    CONVERGE -->|Yes| FINAL["choose_best_matches(is_final=True)"]
    FINAL --> END["Return best_matches"]
```

**Sources:** [sourceimp_core.py:493-624](), [sourceimp_core.py:839-878](), [sourceimp_core.py:879-927]()

---

## Stage 1: Initial SQL-Based Matches

Stage 1 uses carefully crafted SQL queries to find high-confidence seed matches with minimal false positives. The method `find_initial_rows()` implements this stage.

### Attributes Matching Query

The primary query looks for functions with matching structural attributes:

```sql
select bin.ea, src.name, src.id, bin.id
  from functions bin,
       src.functions src
 where (bin.conditions between src.conditions and src.conditions + 3
    or bin.name = src.name)
   and bin.constants = src.constants
   and bin.constants_json = src.constants_json
   and (select count(*) from src.functions x where x.constants_json = src.constants_json) < THRESHOLD
   and src.constants_json != '[]'
   and src.constants > 0
   and src.conditions > 1
   and bin.loops = src.loops
```

This query finds functions where:
- Conditions count is within 3 of the source (allowing for minor compiler variations) OR names match exactly
- Constants count and JSON arrays match exactly
- The constant pattern is rare (appears in < threshold% of functions)
- Both have non-trivial complexity (conditions > 1, constants > 0)
- Loop count matches exactly

**Sources:** [sourceimp_core.py:495-520]()

### Additional Heuristic Queries

```mermaid
graph TB
    subgraph Heuristics["Initial Match Heuristics"]
        H1["SAME_RARE_CONSTANT<br/>Functions sharing rare constants<br/>Weight: 1.0"]
        H2["SAME_GUESSED_FUNCTION<br/>bin.guessed_name = src.name<br/>Weight: 1.0"]
        H3["SAME_SOURCE_FILE<br/>Same source file basename<br/>Weight: 1.0"]
        
        Q1["SELECT from functions/constants<br/>WHERE constant appears <= 3 times"]
        Q2["SELECT from functions<br/>WHERE guessed_name matches"]
        Q3["SELECT from functions/source_files<br/>WHERE basename matches"]
        
        H1 --> Q1
        H2 --> Q2
        H3 --> Q3
        
        Q1 --> ADD["add_match() if score >= 0.3"]
        Q2 --> ADD
        Q3 --> ADD
    end
```

**Sources:** [sourceimp_core.py:552-603]()

The rare constant heuristic is particularly powerful - it joins functions through shared constants that appear in 3 or fewer functions:

```sql
select distinct bin_func.ea, src_func.name, src_func.id, bin_func.id
  from functions bin_func,
       constants bin_const,
       src.functions src_func,
       src.constants src_const
 where bin_const.constant = src_const.constant
   and bin_func.id = bin_const.func_id
   and src_func.id = src_const.func_id
   and (select count(*) from src.constants sc where sc.constant = src_const.constant) <= 3
```

**Sources:** [sourceimp_core.py:553-565]()

After Stage 1 completes, the system calculates adaptive thresholds based on the minimum and maximum scores observed:

**Sources:** [sourceimp_core.py:604-622]()

---

## Stage 2: Callgraph Expansion

Stage 2 iteratively expands matches by analyzing the callgraph relationships around known matches. This is implemented in `find_callgraph_matches()`.

### Callgraph Expansion Algorithm

```mermaid
flowchart TD
    START["For each match in best_matches"]
    
    NEARBY["find_nearby_functions()<br/>Compare id+1, id+2, ... and id-1, id-2, ..."]
    CALLEES["find_one_callgraph_match(call_type='callee')<br/>Match called functions"]
    CALLERS["find_one_callgraph_match(call_type='caller')<br/>Match calling functions"]
    
    START --> CHECK{"score >= min_level<br/>or ml == 1.0?"}
    CHECK -->|Yes| NEARBY
    CHECK -->|No| SKIP["Skip this match"]
    
    NEARBY --> CALLEES
    CALLEES --> CALLERS
    CALLERS --> REFINE["choose_best_matches()<br/>Remove conflicts"]
    
    REFINE --> CONVERGE{"New matches<br/>found?"}
    CONVERGE -->|Yes| NEXTITER["Next iteration<br/>min_level += 0.1"]
    CONVERGE -->|No| END["Convergence reached"]
    NEXTITER --> START
```

**Sources:** [sourceimp_core.py:839-878]()

### Nearby Function Matching

The `find_nearby_functions()` method exploits spatial locality - functions defined near each other in source code are often compiled near each other in the binary:

**Sources:** [sourceimp_core.py:794-837]()

The algorithm:
1. For a matched source function ID `src_id` and binary function ID `bin_id`
2. Compares `src_id+1` with `bin_id+1`, `src_id+2` with `bin_id+2`, etc.
3. Also compares `src_id-1` with `bin_id-1`, `src_id-2` with `bin_id-2`, etc.
4. Stops when the score falls below `min_level`

### Callgraph Matching

The `find_one_callgraph_match()` method performs callgraph-based matching:

**Sources:** [sourceimp_core.py:764-792]()

For a matched pair (source function, binary function):
1. Retrieves all callees (or callers) from both
2. Computes Cartesian product (limited to `max_cartesian_product = 10000` to avoid performance issues)
3. Compares each pair using `compare_functions()`
4. Adds matches that score above `min_level`

This creates a cascading effect where matching a single function can lead to discovering many related functions through their call relationships.

---

## Function Comparison Logic

The `compare_functions()` method is the heart of the scoring system, computing similarity between a source and binary function pair.

### Comparison Flow

```mermaid
flowchart TD
    START["compare_functions(src_id, bin_id, heuristic)"]
    
    CACHE{"Check cache<br/>compare_ratios"}
    CACHE -->|Hit| RETURN1["Return cached result"]
    CACHE -->|Miss| RECUR{"src_id in<br/>being_compared?"}
    
    RECUR -->|Yes| RETURN2["Return 0.0<br/>Prevent recursion"]
    RECUR -->|No| MARK["Add to being_compared"]
    
    MARK --> ML{"ML model<br/>available?"}
    ML -->|Yes| MLCALC["get_compare_functions_data()<br/>ml_model.predict_proba()"]
    ML -->|No| MLSKIP["ml = 0.0"]
    
    MLCALC --> FETCH["Fetch rows from DB<br/>Binary: ea, guessed_name, all_guessed_names, COMPARE_FIELDS<br/>Source: source, COMPARE_FIELDS"]
    MLSKIP --> FETCH
    
    FETCH --> SCORE["Initialize score = 0<br/>Initialize reasons = []"]
    
    SCORE --> LOOP["For each field in COMPARE_FIELDS"]
    
    LOOP --> NAME{"field == 'name'?"}
    NAME -->|Yes| NAMELOGIC["Check name matching<br/>+5*len(fields) if exact match<br/>+4*len(fields) if guessed match<br/>+2 if similar"]
    NAME -->|No| INTEGER{"field is INTEGER_TYPE?"}
    
    INTEGER -->|Yes| INTLOGIC["If equal: +1.1, increment non_zero_num_matches<br/>If different but both > 0: +min/max/2"]
    INTEGER -->|No| JSON{"field.endswith('_json')?"}
    
    JSON -->|Yes| JSONLOGIC["Compare JSON arrays<br/>Calculate intersection/difference<br/>Apply field-specific scoring"]
    JSON -->|No| SIMPLE["If equal: +1.5"]
    
    NAMELOGIC --> NEXT
    INTLOGIC --> NEXT
    JSONLOGIC --> NEXT
    SIMPLE --> NEXT
    
    NEXT --> MORE{"More fields?"}
    MORE -->|Yes| LOOP
    MORE -->|No| ADJUST["Adjust score:<br/>score = score / len(fields)<br/>score *= HEURISTICS[heuristic]"]
    
    ADJUST --> DECOMP{"Decompiler<br/>available?"}
    DECOMP -->|Yes| QR["qr = quick_ratio(decomp, source_code)"]
    DECOMP -->|No| NOQR["qr = 0.0"]
    
    QR --> MLADJUST["Adjust with ML:<br/>if ml > score: score += ml/ML_HEURISTICS[heuristic]<br/>if qr available: score += qr"]
    NOQR --> MLADJUST
    
    MLADJUST --> CLAMP["score = min(score, 1.0)"]
    CLAMP --> CACHE2["Store in compare_ratios"]
    CACHE2 --> UNMARK["Remove from being_compared"]
    UNMARK --> RETURN3["Return (score, reasons, ml, qr)"]
```

**Sources:** [sourceimp_core.py:266-484]()

### Comparison Fields

The comparison operates on these fields defined in `COMPARE_FIELDS`:

```python
COMPARE_FIELDS = ["name", "conditions", "constants_json", "loops", "switchs",
                  "switchs_json", "calls", "externals", "recursive", "globals",
                  "callees_json"]
```

**Sources:** [sourceimp_core.py:73-75]()

### Field-Specific Scoring Logic

| Field Type | Scoring Logic | Example |
|------------|---------------|---------|
| `name` | Exact match: +5×|fields|<br/>Guessed match: +4×|fields|<br/>Partial match in guesses: +2 | If `src.name == "inflate"` and `bin.guessed_name == "inflate"` → +44 points |
| Integer fields | Exact match: +1.1<br/>Partial match: +min/(max×2) if ≥ 0.25<br/>Otherwise: -min/(max×2) | If src.loops=3, bin.loops=3 → +1.1<br/>If src.loops=4, bin.loops=6 → +0.33 |
| `constants_json` | Per match: +20 points<br/>Per miss: -3 points | If 2 constants match and 5 total → 2×20 - (5+2)×3 = 19 |
| `callees_json` | Per match: +8 points<br/>Per miss: -2 points<br/>Also triggers recursive callee matching | If 3 callees match and 7 total → 3×8 - (7+3)×2 = 4 |
| Other strings | Exact match: +1.5 | If switchs match → +1.5 |
| `switchs_json` | Exact match: +|fields| | If switch case lists identical → +11 |

**Sources:** [sourceimp_core.py:310-401]()

### Special Logic: Recursive Callee Matching

When comparing `callees_json`, the engine performs recursive matching for unidentified callees:

**Sources:** [sourceimp_core.py:402-445]()

This creates a tree of comparisons where matching a parent function triggers attempts to match its unidentified callees, potentially discovering perfect matches that boost the parent's score.

### Quick Ratio Integration

If decompiled pseudo-code is available (in IDA with Hex-Rays), the engine computes a text similarity ratio:

**Sources:** [sourceimp_core.py:463-468]()

The `quick_ratio()` function uses Python's `difflib.SequenceMatcher`:

**Sources:** [sourceimp_core.py:119-127]()

---

## Heuristics and Scoring System

Each match is associated with a heuristic that determines its weight in the final score calculation.

### Heuristic Definitions and Weights

```mermaid
graph TB
    subgraph Heuristics["Heuristic Weights"]
        H0["ATTRIBUTES_MATCHING = 0<br/>Weight: 1.0<br/>ML Weight: 1.0"]
        H1["SAME_RARE_CONSTANT = 1<br/>Weight: 1.0<br/>ML Weight: 2.0"]
        H2["NEARBY_FUNCTION = 2<br/>Weight: 0.8<br/>ML Weight: 4.0"]
        H3["CALLGRAPH_MATCH = 3<br/>Weight: 0.7<br/>ML Weight: 9.0"]
        H4["SPECIFIC_CALLEE_SEARCH = 4<br/>Weight: 0.7<br/>ML Weight: 5.0"]
        H5["SAME_SOURCE_FILE = 5<br/>Weight: 1.0<br/>ML Weight: 2.0"]
        H6["SAME_GUESSED_FUNCTION = 6<br/>Weight: 1.0<br/>ML Weight: 2.0"]
    end
    
    subgraph Scoring["Score Adjustment"]
        BASE["Base score from field comparison"]
        HEUR["score *= HEURISTICS[heuristic]"]
        ML["if ml > score:<br/>score += ml / ML_HEURISTICS[heuristic]"]
        QR["if decompiler available:<br/>score += quick_ratio"]
        FINAL["score = min(score, 1.0)"]
    end
    
    BASE --> HEUR
    HEUR --> ML
    ML --> QR
    QR --> FINAL
```

**Sources:** [sourceimp_core.py:88-116]()

The heuristic weights are defined in two dictionaries:

```python
HEURISTICS = {
  ATTRIBUTES_MATCHING     : 1.0,
  SAME_RARE_CONSTANT      : 1.0,
  SAME_SOURCE_FILE        : 1.0,
  SAME_GUESSED_FUNCTION   : 1.0,
  NEARBY_FUNCTION         : 0.8,
  CALLGRAPH_MATCH         : 0.7,
  SPECIFIC_CALLEE_SEARCH  : 0.7,
}

ML_HEURISTICS = {
  ATTRIBUTES_MATCHING     : 1.,
  SAME_RARE_CONSTANT      : 2.,
  SAME_SOURCE_FILE        : 2.,
  SAME_GUESSED_FUNCTION   : 2.,
  NEARBY_FUNCTION         : 4.,
  CALLGRAPH_MATCH         : 9,
  SPECIFIC_CALLEE_SEARCH  : 5.
}
```

**Sources:** [sourceimp_core.py:98-116]()

The regular `HEURISTICS` weights are multiplied into the base score. The `ML_HEURISTICS` weights control how much ML predictions boost the score - higher weights mean ML has less influence (the score is divided by the ML weight).

### Score Adjustment Formula

The final score is computed as:

1. **Base Score**: Sum of points from field comparisons, divided by number of fields
2. **Non-zero Penalty**: If fewer than 4 numeric fields matched with non-zero values, subtract 0.2
3. **Heuristic Weight**: Multiply by `HEURISTICS[heuristic]`
4. **ML Boost**: If `ml > score` and `score < min_display_level`, add `ml / ML_HEURISTICS[heuristic]`
5. **Quick Ratio Boost**: If decompiled code available, add `quick_ratio(decomp, source)`
6. **Clamp**: Final score capped at 1.0

**Sources:** [sourceimp_core.py:456-480]()

---

## Stage 3: Refinement and Conflict Resolution

The `choose_best_matches()` method resolves conflicts where multiple source functions match the same binary function or vice versa.

### Conflict Resolution Algorithm

```mermaid
flowchart TD
    START["choose_best_matches(is_final)"]
    
    LEVEL{"is_final?"}
    LEVEL -->|Yes| USEDISP["Use min_display_level"]
    LEVEL -->|No| USEMIN["Use min_level"]
    
    USEDISP --> LOOP["For each src_id in best_matches"]
    USEMIN --> LOOP
    
    LOOP --> GET["Get (ea, func, heur, score, reasons, ml, qr)"]
    GET --> FILTER{"score <= level<br/>OR seems_false_positive()?"}
    
    FILTER -->|Yes| DELETE1["Delete from best_matches<br/>Move to dubious_matches"]
    FILTER -->|No| SRCCHECK{"src_id already<br/>in src_d?"}
    
    SRCCHECK -->|No| ADDSRC["src_d[src_id] = (ea, score)"]
    SRCCHECK -->|Yes| CMPSRC{"score >=<br/>old_score?"}
    
    CMPSRC -->|Yes| UPDATESRC["Update src_d[src_id]"]
    CMPSRC -->|No| DELETE2["Delete from best_matches<br/>Move to dubious_matches"]
    
    ADDSRC --> BINCHECK{"ea already<br/>in bin_d?"}
    UPDATESRC --> BINCHECK
    
    BINCHECK -->|No| ADDBIN["bin_d[ea] = (src_id, score)"]
    BINCHECK -->|Yes| CMPBIN{"score >=<br/>old_score?"}
    
    CMPBIN -->|Yes| UPDATEBIN["Update bin_d[ea]"]
    CMPBIN -->|No| DELETE3["Delete from best_matches<br/>Move to dubious_matches"]
    
    ADDBIN --> NEXT
    UPDATEBIN --> NEXT
    DELETE1 --> NEXT
    DELETE2 --> NEXT
    DELETE3 --> NEXT
    
    NEXT --> MORE{"More matches?"}
    MORE -->|Yes| LOOP
    MORE -->|No| VERIFY["Verify consistency:<br/>For each match, check bin_d[ea][0] == src_id"]
    
    VERIFY --> INCONSIST{"Inconsistent?"}
    INCONSIST -->|Yes| DELETE4["Delete from best_matches"]
    INCONSIST -->|No| KEEP["Keep match"]
    
    DELETE4 --> END
    KEEP --> END["Return"]
```

**Sources:** [sourceimp_core.py:879-927]()

The algorithm maintains two dictionaries:
- `src_d`: Maps each source function ID to its best (ea, score)
- `bin_d`: Maps each binary function EA to its best (src_id, score)

A match is kept only if:
1. Its score exceeds the threshold (`min_level` or `min_display_level`)
2. It's not detected as a false positive by `seems_false_positive()`
3. It has the highest score for that source function ID among all candidates
4. It has the highest score for that binary EA among all candidates
5. The final `src_id` in `bin_d[ea]` matches the current `src_id` (consistency check)

### False Positive Detection

The `seems_false_positive()` function performs basic sanity checking:

**Sources:** [sourceimp_core.py:130-136]()

It returns `False` (not a false positive) if the binary name starts with auto-generated prefixes like `sub_`, `j_`, `unknown`, or `nullsub_`. Otherwise, it checks if the source name appears anywhere in the binary name.

---

## Machine Learning Integration

When ML support is available, the engine loads a pre-trained classifier to enhance match scoring.

### ML Model Loading and Inference

```mermaid
flowchart LR
    COMPARE["compare_functions()"]
    
    CHECK{"has_ml == True?"}
    COMPARE --> CHECK
    
    CHECK -->|Yes| LOADCHECK{"ml_model<br/>loaded?"}
    CHECK -->|No| SKIP["ml = 0.0"]
    
    LOADCHECK -->|No| LOAD["ml_classifier = CPigaiosClassifier()<br/>ml_model = load_model()"]
    LOADCHECK -->|Yes| USEMODEL
    
    LOAD --> EXTRACT["get_compare_functions_data()<br/>Extract ML_FIELDS_ORDER features"]
    EXTRACT --> PREDICT["ml_model.predict_proba(features)"]
    PREDICT --> USEMODEL["Use ml score in adjustment"]
    
    SKIP --> RETURN["Return (score, reasons, 0.0, qr)"]
    USEMODEL --> RETURN
```

**Sources:** [sourceimp_core.py:280-289]()

### Feature Vector Extraction

The `get_compare_functions_data()` method extracts a feature vector for ML classification:

**Sources:** [sourceimp_core.py:190-264]()

It generates features in `ML_FIELDS_ORDER`:

```python
ML_FIELDS_ORDER = ['bin_calls', 'bin_conditions', 'bin_externals',
  'bin_globals', 'bin_loops', 'bin_recursive', 'bin_switchs',
  'callees_json_bin_total', 'callees_json_matched', 'callees_json_non_matched',
  'callees_json_src_total', 'calls_diff', 'conditions_diff',
  'constants_json_bin_total', 'constants_json_matched',
  'constants_json_non_matched', 'constants_json_src_total', 'externals_diff',
  'globals_diff', 'heuristic', 'loops_diff', 'recursive_diff', 'src_calls',
  'src_conditions', 'src_externals', 'src_globals', 'src_loops',
  'src_recursive', 'src_switchs', 'switchs_diff', 'switchs_json',
  'guessed_name', 'name_in_guesses', 'name_maybe_in_guesses']
```

**Sources:** [sourceimp_core.py:77-86]()

For each comparison field:
- **Integer fields**: Extract `src_<field>`, `bin_<field>`, and `<field>_diff = abs(src - bin)`
- **JSON fields**: Extract `<field>_src_total`, `<field>_bin_total`, `<field>_matched`, `<field>_non_matched`
- **Name field**: Extract boolean features `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses`

This creates a comprehensive feature vector that the ML model uses to predict match probability.

---

## Configuration and Thresholds

The matching engine uses two key threshold parameters:

### Adaptive Threshold Calculation

```mermaid
graph TB
    STAGE1["Stage 1 completes<br/>Track min_score and max_score"]
    
    CHECK{"min_level == 0.0?"}
    STAGE1 --> CHECK
    
    CHECK -->|Yes| CALC1["min_level = min(abs(min_score - 0.2), 0.01)"]
    CHECK -->|No| KEEP1["Keep configured min_level"]
    
    CALC1 --> DISPCHECK{"min_display_level == 0.0?"}
    KEEP1 --> DISPCHECK
    
    DISPCHECK -->|Yes| CALC2["min_display_level = max(abs(min_score - 0.2), 0.2)"]
    DISPCHECK -->|No| KEEP2["Keep configured min_display_level"]
    
    CALC2 --> LOG["Log thresholds<br/>Log 'Minimum score for calculations'<br/>Log 'Minimum score to show results'"]
    KEEP2 --> LOG
    
    LOG --> STAGE2["Proceed to Stage 2"]
```

**Sources:** [sourceimp_core.py:614-622]()

| Threshold | Purpose | Default Calculation |
|-----------|---------|---------------------|
| `min_level` | Minimum score for internal calculations and match propagation | `min(abs(min_score - 0.2), 0.01)` where `min_score` is from Stage 1 |
| `min_display_level` | Minimum score to display results to the user | `max(abs(min_score - 0.2), 0.2)` |
| `max_cartesian_product` | Maximum size of Cartesian product in callgraph matching | `10000` (hard-coded) |

**Sources:** [sourceimp_core.py:167-169](), [sourceimp_core.py:614-621]()

---

## Caching and Performance Optimization

The matching engine implements extensive caching to avoid redundant database queries and comparisons.

### Cache Architecture

```mermaid
graph TB
    subgraph Caches["Performance Caches"]
        C1["compare_ratios<br/>dict[src_id-bin_id] = (score, reasons, ml, qr)"]
        C2["source_names_cache<br/>dict[src_id] = name"]
        C3["source_callees_cache<br/>dict[src_id] = [callee_ids]"]
        C4["binary_callees_cache<br/>dict[bin_ea] = [callee_eas]"]
        C5["source_callers_cache<br/>dict[src_id] = [caller_ids]"]
        C6["binary_callers_cache<br/>dict[bin_ea] = [caller_eas]"]
        C7["binary_funcs_cache<br/>dict[bin_ea] = bin_id"]
    end
    
    subgraph Access["Cache Access Patterns"]
        CMP["compare_functions()"]
        CG["find_one_callgraph_match()"]
        NEARBY["find_nearby_functions()"]
    end
    
    CMP -.-> C1
    CMP -.-> C2
    
    CG -.-> C3
    CG -.-> C4
    CG -.-> C5
    CG -.-> C6
    CG -.-> C7
    
    NEARBY -.-> C2
```

**Sources:** [sourceimp_core.py:174-180]()

Each cache method follows this pattern:

1. Check if the key exists in the cache dictionary
2. If hit, return cached value
3. If miss, execute SQL query
4. Store result in cache
5. Return result

Example for `get_source_func_name()`:

**Sources:** [sourceimp_core.py:670-683]()

The most critical cache is `compare_ratios`, which prevents re-comparing the same function pair:

**Sources:** [sourceimp_core.py:269-273]()

This is essential because function comparison is expensive (requires database queries, field comparisons, potential ML inference, and decompilation).

---

## Match Storage and Retrieval

### Match Data Structure

Each match is stored as a tuple in `best_matches`:

```python
best_matches[src_id] = (ea, name, heuristic, score, reasons, ml, qr)
```

Where:
- `src_id` (int): Source function ID (key)
- `ea` (long): Binary function effective address
- `name` (str): Source function name
- `heuristic` (str): Human-readable heuristic name (e.g., "Attributes matching", "Callgraph match")
- `score` (float): Final computed score (0.0 to 1.0)
- `reasons` (list[str]): Human-readable reasons for the match
- `ml` (float): ML probability score
- `qr` (float): Quick ratio (decompiler similarity)

**Sources:** [sourceimp_core.py:637]()

### Adding Matches

The `add_match()` method controls match insertion:

**Sources:** [sourceimp_core.py:626-637]()

A match is added only if:
1. Either `score >= min_level` OR `ml >= min_level`
2. If the source ID already has a match, the new score must be higher

This ensures that each source function maps to at most one binary function (the best match), though multiple source functions might initially map to the same binary function (conflicts resolved in Stage 3).

---

## Summary

The Matching Engine implements a sophisticated three-stage algorithm:

1. **Stage 1** uses SQL queries with multiple heuristics to find high-confidence seed matches
2. **Stage 2** iteratively expands these matches using callgraph analysis and spatial proximity
3. **Stage 3** resolves conflicts to ensure one-to-one mappings

The core `compare_functions()` method computes similarity scores by:
- Comparing structural features (conditions, loops, switches, calls)
- Matching constants and function names
- Analyzing callgraph relationships recursively
- Optionally using ML predictions to boost scores
- Optionally using decompiler pseudo-code similarity

The system adapts its thresholds based on observed score distributions and uses extensive caching to maintain performance. The result is a robust matching system capable of identifying function correspondences between source code and compiled binaries with high accuracy.

**Sources:** [sourceimp_core.py:1-927]()

---

