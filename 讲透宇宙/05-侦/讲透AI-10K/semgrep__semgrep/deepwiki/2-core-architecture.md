<!-- source: DeepWiki mcp.deepwiki.com · repo semgrep/semgrep · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/tests/default/e2e/rules/multi_config_fail/error.yaml](cli/tests/default/e2e/rules/multi_config_fail/error.yaml)
- [mypy.ini](mypy.ini)
- [perf/bench/dogfood/prep](perf/bench/dogfood/prep)
- [perf/bench/dogfood/semgrep_r_all.yml.gz](perf/bench/dogfood/semgrep_r_all.yml.gz)
- [src/core/Core_result.ml](src/core/Core_result.ml)
- [src/core/Core_result.mli](src/core/Core_result.mli)
- [src/core_cli/Core_CLI.ml](src/core_cli/Core_CLI.ml)
- [src/core_cli/Core_CLI.mli](src/core_cli/Core_CLI.mli)
- [src/core_scan/Core_scan.ml](src/core_scan/Core_scan.ml)
- [src/core_scan/Core_scan.mli](src/core_scan/Core_scan.mli)
- [src/core_scan/Core_scan_config.ml](src/core_scan/Core_scan_config.ml)
- [src/engine/Match_env.ml](src/engine/Match_env.ml)
- [src/engine/Match_rules.ml](src/engine/Match_rules.ml)
- [src/engine/Match_rules.mli](src/engine/Match_rules.mli)
- [src/engine/Match_search_mode.ml](src/engine/Match_search_mode.ml)
- [src/engine/Match_search_mode.mli](src/engine/Match_search_mode.mli)
- [src/metachecking/Check_rule.ml](src/metachecking/Check_rule.ml)
- [src/metachecking/Translate_rule.ml](src/metachecking/Translate_rule.ml)
- [src/osemgrep/cli_scan/Scan_subcommand.ml](src/osemgrep/cli_scan/Scan_subcommand.ml)
- [src/osemgrep/core_runner/Core_runner.ml](src/osemgrep/core_runner/Core_runner.ml)
- [src/osemgrep/core_runner/Core_runner.mli](src/osemgrep/core_runner/Core_runner.mli)
- [src/parsing/Parse_rule.ml](src/parsing/Parse_rule.ml)
- [src/parsing/Parse_rule_formula.ml](src/parsing/Parse_rule_formula.ml)
- [src/parsing/Parse_rule_formula.mli](src/parsing/Parse_rule_formula.mli)
- [src/parsing/Parse_rule_helpers.ml](src/parsing/Parse_rule_helpers.ml)
- [src/parsing/Parse_rule_helpers.mli](src/parsing/Parse_rule_helpers.mli)
- [src/reporting/Core_json_output.ml](src/reporting/Core_json_output.ml)
- [src/rule/Rule.ml](src/rule/Rule.ml)

</details>



## Purpose and Scope

This document provides an overview of Semgrep's OCaml-based analysis engine architecture, explaining how rules are parsed, targets are scanned, and matches are produced. The core engine is the computational heart of Semgrep, responsible for:

- Parsing and validating rule files ([Parse_rule.ml]())
- Orchestrating scans across multiple targets ([Core_scan.ml]())
- Dispatching to different analysis modes (search, taint, extract)
- Aggregating matches and errors into structured results

For details on the Python-OCaml boundary, see [Python-OCaml Interop](#3). For information about command-line interfaces, see [CLI and Commands](#4). For the Pro engine extensions, see [Platform Integration](#5).

**Sources:** [src/core_scan/Core_scan.ml:1-110]()

## High-Level Architecture

The core architecture follows a pipeline design where data flows through distinct transformation stages:

```mermaid
graph LR
    RuleFiles["Rule Files<br/>(YAML/JSON)"]
    TargetFiles["Target Files<br/>(Source Code)"]
    
    ParseRule["Parse_rule.ml<br/>parse()"]
    ParseTarget["Parse_target.ml<br/>parse_and_resolve_name()"]
    
    CoreScan["Core_scan.ml<br/>scan()"]
    MatchRules["Match_rules.ml<br/>check()"]
    
    SearchMode["Match_search_mode.ml<br/>check_rule()"]
    TaintMode["Match_tainting_mode.ml<br/>check_rules()"]
    
    CoreResult["Core_result.t<br/>{matches, errors}"]
    JsonOutput["Core_json_output.ml<br/>core_output_of_matches_and_errors()"]
    
    RuleFiles --> ParseRule
    TargetFiles --> ParseTarget
    
    ParseRule --> CoreScan
    ParseTarget --> CoreScan
    
    CoreScan --> MatchRules
    MatchRules --> SearchMode
    MatchRules --> TaintMode
    
    SearchMode --> CoreResult
    TaintMode --> CoreResult
    
    CoreResult --> JsonOutput
```

The `Core_scan.scan()` function serves as the main orchestrator, coordinating between rule parsing, target processing, and result aggregation. It accepts a `Core_scan_config.t` configuration object and returns a `Core_result.result_or_exn`.

**Sources:** [src/core_scan/Core_scan.ml:360-450](), [src/engine/Match_rules.ml:256-330](), [README.md:27-108]()

## Main Pipeline Stages

### Stage 1: Rule Parsing and Validation

Rules are parsed from YAML/JSON/Jsonnet files into internal `Rule.t` data structures. The parser handles:

| Component | Responsibility | Key Type |
|-----------|---------------|----------|
| `Parse_rule.ml` | Parse YAML to `Rule.t` | `Rule.t` |
| `Parse_rule_formula.ml` | Parse pattern formulas | `Rule.formula` |
| `Check_rule.ml` | Validate rule semantics | `Core_error.t list` |

```mermaid
graph TB
    YamlFile["YAML Rule File"]
    
    ParseYaml["Parse_rule.parse()"]
    ValidateRule["Check_rule.check_files()"]
    
    RuleT["Rule.t<br/>{id, mode, formula}"]
    
    InvalidRules["Rule_error.invalid_rule list"]
    ValidRules["Rule.t list"]
    
    YamlFile --> ParseYaml
    ParseYaml --> RuleT
    RuleT --> ValidateRule
    ValidateRule --> ValidRules
    ValidateRule --> InvalidRules
```

Rules contain a `Rule.formula` which represents the boolean composition of patterns (e.g., `pattern-either`, `pattern-inside`, `pattern-not`). Each formula is recursively defined and can contain:
- `P` (pattern) - A concrete pattern using `Xpattern.t`
- `And` / `Or` / `Not` - Boolean operators
- `Inside` / `Anywhere` - Structural operators

**Sources:** [src/parsing/Parse_rule.ml:433-457](), [src/parsing/Parse_rule_formula.ml:1-50](), [src/rule/Rule.ml:52-70]()

### Stage 2: Target Discovery and Filtering

Targets are discovered using `Find_targets.ml` which respects gitignore patterns and file size limits. The discovered files are wrapped in `Target.t` structures that associate each file with its applicable rules.

```mermaid
graph LR
    ScanRoots["Scanning_root.t list<br/>(directories to scan)"]
    
    FindTargets["Find_targets.get_targets()"]
    
    TargetPaths["Fppath.t list<br/>(file paths with ppath)"]
    
    CoreTargeting["Core_targeting.targets_for_files_and_rules()"]
    
    TargetList["Target.t list<br/>{path, analyzer, rules}"]
    
    FilterExisting["Core_scan.filter_existing_targets()"]
    
    ValidTargets["Valid Target.t list"]
    SkippedTargets["Skipped_target list"]
    
    ScanRoots --> FindTargets
    FindTargets --> TargetPaths
    TargetPaths --> CoreTargeting
    CoreTargeting --> TargetList
    TargetList --> FilterExisting
    FilterExisting --> ValidTargets
    FilterExisting --> SkippedTargets
```

The `Target.t` type associates each file with:
- `internal_path_to_content: Fpath.t` - Path to the actual file contents
- `origin: Origin.t` - Whether from filesystem, git blob, etc.
- `analyzer: Analyzer.t` - The language analyzer to use
- Applicable rules for this target

**Sources:** [src/core_scan/Core_scan.ml:342-379](), [src/core_scan/Core_scan.ml:258-286]()

### Stage 3: Analysis Execution

The core analysis is performed by `Match_rules.check()`, which dispatches to different analysis modes based on the rule type:

```mermaid
graph TB
    MatchRulesCheck["Match_rules.check()<br/>(main dispatcher)"]
    
    GroupRules["group_rules()<br/>Separate by mode"]
    
    SearchRules["Search Mode Rules<br/>Rule.search list"]
    TaintRules["Taint Mode Rules<br/>Rule.taint list"]
    
    SearchMode["Match_search_mode.check_rule()<br/>(per rule)"]
    TaintMode["Match_tainting_mode.check_rules()<br/>(all taint rules)"]
    
    ParseAST["Parse_target.parse_and_resolve_name()<br/>Returns AST_generic.program"]
    
    MatchPatterns["Match_patterns.check()<br/>Pattern matching on AST"]
    
    Matches["Core_match.t list"]
    Errors["Core_error.ErrorSet.t"]
    
    MatchResult["Core_result.matches_single_file<br/>{matches, errors, profiling}"]
    
    MatchRulesCheck --> GroupRules
    GroupRules --> SearchRules
    GroupRules --> TaintRules
    
    SearchRules --> SearchMode
    TaintRules --> TaintMode
    
    SearchMode --> ParseAST
    TaintMode --> ParseAST
    
    ParseAST --> MatchPatterns
    MatchPatterns --> Matches
    MatchPatterns --> Errors
    
    Matches --> MatchResult
    Errors --> MatchResult
```

The `Match_rules.check()` function:
1. Groups rules by relevance using prefiltering
2. Separates taint rules from non-taint rules
3. Dispatches each rule type to its appropriate matcher
4. Collects matches and errors into `Core_result.matches_single_file`

**Sources:** [src/engine/Match_rules.ml:256-330](), [src/engine/Match_rules.ml:173-213]()

### Stage 4: Parallel Execution

For efficiency, `Core_scan.scan()` processes targets in parallel using either Parmap (fork-based) or Eio (multicore OCaml):

```mermaid
graph TB
    TargetList["Target.t list<br/>(all targets)"]
    
    ParallelConfig["Core_scan_config.t<br/>{num_jobs, par_conf}"]
    
    DispatchChoice{"Parallelism?"}
    
    Parmap["Parmap_targets.map_targets<br/>(fork-based)"]
    Eio["Concurrent_map_targets.map_targets<br/>(multicore domains)"]
    
    HandleTarget["handle_target()<br/>per target function"]
    
    MatchRules["Match_rules.check()"]
    
    MatchResult["matches_single_file_with_time list"]
    
    TargetList --> DispatchChoice
    ParallelConfig --> DispatchChoice
    
    DispatchChoice -->|use_parmap=true| Parmap
    DispatchChoice -->|use_parmap=false| Eio
    
    Parmap --> HandleTarget
    Eio --> HandleTarget
    
    HandleTarget --> MatchRules
    MatchRules --> MatchResult
```

The parallelization happens in `Core_scan.iter_targets_and_get_matches_and_exn_to_errors()`, which:
- Wraps each target processing in timeout and memory limit handlers
- Converts exceptions to `Core_error.t` 
- Tracks which targets were actually scanned vs skipped
- Returns both matches and scanned target lists

**Sources:** [src/core_scan/Core_scan.ml:665-785](), [src/core_scan/Core_scan.ml:652-663]()

### Stage 5: Post-Processing

After matches are collected, they undergo several post-processing steps:

```mermaid
graph LR
    RawMatches["Core_match.t list"]
    
    FilterTooMany["filter_files_with_too_many_matches<br/>(limit per file)"]
    
    Nosemgrep["post_nosemgrep<br/>(respect ignore comments)"]
    
    Autofix["post_autofix<br/>(generate edit suggestions)"]
    
    ProcessedMatch["processed_match<br/>{pm, is_ignored, autofix_edit}"]
    
    Deduplicate["Core_json_output.dedup_and_sort<br/>(remove duplicates)"]
    
    CoreOutput["Semgrep_output_v1.core_output"]
    
    RawMatches --> FilterTooMany
    FilterTooMany --> Nosemgrep
    Nosemgrep --> Autofix
    Autofix --> ProcessedMatch
    ProcessedMatch --> Deduplicate
    Deduplicate --> CoreOutput
```

Post-processing transformations:
1. **Too Many Matches Filter** - Limits matches per file to prevent performance issues
2. **Nosemgrep Handling** - Marks matches that should be ignored based on `nosemgrep` comments
3. **Autofix Generation** - Computes text edits if the rule has a `fix:` clause
4. **Deduplication** - Removes duplicate findings using `core_unique_key()`

**Sources:** [src/core_scan/Core_scan.ml:163-245](), [src/reporting/Core_json_output.ml:103-190]()

## Core Data Structures

The analysis pipeline transforms data through several key types:

### Rule Representation

```mermaid
graph TB
    RuleT["Rule.t<br/>(Complete rule)"]
    
    RuleFields["Fields:<br/>- id: Rule_ID.t<br/>- mode: rule_mode<br/>- target_analyzer: Analyzer.t<br/>- formula: formula<br/>- severity: severity"]
    
    FormulaTypes["formula_kind:<br/>- P (pattern)<br/>- And/Or/Not<br/>- Inside/Anywhere"]
    
    RuleModes["rule_mode:<br/>- Search _<br/>- Taint _<br/>- Extract _<br/>- SCA _"]
    
    MiniRule["Mini_rule.t<br/>(Simplified for matching)"]
    
    XPattern["Xpattern.t<br/>{pat, pstr, pid}"]
    
    RuleT --> RuleFields
    RuleFields --> FormulaTypes
    RuleFields --> RuleModes
    
    RuleT -->|"simplifies to"| MiniRule
    FormulaTypes --> XPattern
```

Key rule-related types:
- `Rule.t` - Full rule with all metadata, defined in [src/rule/Rule.ml:85-150]()
- `Rule.formula` - Boolean composition of patterns, [src/rule/Rule.ml:52-70]()
- `Mini_rule.t` - Simplified rule for the matching engine
- `Xpattern.t` - Individual pattern (Semgrep, regex, spacegrep, aliengrep)

**Sources:** [src/rule/Rule.ml:85-150](), [src/rule/Rule.ml:52-70]()

### Target and Match Flow

```mermaid
graph LR
    Fppath["Fppath.t<br/>{fpath, ppath}"]
    
    Target["Target.t<br/>{path, origin, analyzer}"]
    
    Xtarget["Xtarget.t<br/>{path, lazy_ast_and_errors,<br/>lazy_content, analyzer}"]
    
    CoreMatch["Core_match.t<br/>{rule_id, path, range_loc,<br/>env (metavars), taint_trace}"]
    
    ProcessedMatch["processed_match<br/>{pm, is_ignored, autofix_edit}"]
    
    MatchResult["matches_single_file<br/>{matches, errors, profiling}"]
    
    CoreResult["Core_result.t<br/>{processed_matches, errors,<br/>scanned, skipped_targets}"]
    
    Fppath --> Target
    Target --> Xtarget
    Xtarget -->|"Match_rules.check()"| CoreMatch
    CoreMatch --> ProcessedMatch
    CoreMatch --> MatchResult
    ProcessedMatch --> CoreResult
```

The data flow:
1. **Fppath.t** - File path with project path, from file targeting
2. **Target.t** - Associates path with analyzer and rules
3. **Xtarget.t** - Enriched target with lazy-loaded AST
4. **Core_match.t** - A single match with location and metavariables
5. **processed_match** - Match plus post-processing info (ignored, autofix)
6. **Core_result.t** - Aggregated results for entire scan

**Sources:** [src/core/Core_result.ml:60-76](), [src/core_scan/Core_scan.ml:342-379]()

### Configuration Object

The `Core_scan_config.t` type controls all aspects of the scan:

| Field | Type | Purpose |
|-------|------|---------|
| `rule_source` | `rule_source` | Rules from file or pre-parsed list |
| `target_source` | `target_source` | Targets from file or list |
| `output_format` | `output_format` | Text, JSON, or NoOutput |
| `timeout` | `float` | Seconds per rule per file |
| `max_memory_mb` | `int` | Memory limit in MiB |
| `num_jobs` | `num_jobs` | Parallelism (Default/Force) |
| `filter_irrelevant_rules` | `bool` | Enable prefiltering optimization |
| `file_match_hook` | `Fpath.t -> ... -> unit` | Incremental output callback |

**Sources:** [src/core_scan/Core_scan_config.ml:89-128]()

## Analysis Mode Dispatch

The matching engine supports multiple analysis modes, each with different algorithms:

### Search Mode

Search mode handles rules with boolean pattern formulas:

```mermaid
graph TB
    SearchRule["Rule.search<br/>(mode = Search formula)"]
    
    ExtractXpatterns["xpatterns_in_formula()<br/>Extract all patterns"]
    
    PartitionXpat["partition_xpatterns()<br/>By pattern type"]
    
    SemgrepPat["Semgrep Patterns<br/>(AST-based)"]
    SpacegrepPat["Spacegrep Patterns<br/>(whitespace-aware)"]
    RegexpPat["Regexp Patterns<br/>(text-based)"]
    
    MatchPatterns["Match_patterns.check()<br/>Returns matches per pattern"]
    
    EvalFormula["evaluate_formula()<br/>Boolean composition"]
    
    RangeSet["Range_with_metavars.ranges<br/>(set of matched regions)"]
    
    SearchRule --> ExtractXpatterns
    ExtractXpatterns --> PartitionXpat
    
    PartitionXpat --> SemgrepPat
    PartitionXpat --> SpacegrepPat
    PartitionXpat --> RegexpPat
    
    SemgrepPat --> MatchPatterns
    SpacegrepPat --> MatchPatterns
    RegexpPat --> MatchPatterns
    
    MatchPatterns --> EvalFormula
    EvalFormula --> RangeSet
```

The formula evaluation uses set semantics:
- `And` → intersection of ranges
- `Or` → union of ranges  
- `Not` → removal from ranges
- `Inside` → ranges must be contained within context

**Sources:** [src/engine/Match_search_mode.ml:246-340](), [src/engine/Match_search_mode.ml:421-580]()

### Taint Mode

Taint mode performs dataflow analysis to track tainted data flow:

```mermaid
graph TB
    TaintRule["Rule.taint<br/>(mode = Taint spec)"]
    
    TaintSpec["Taint_spec<br/>{sources, sinks, propagators,<br/>sanitizers}"]
    
    DataflowAnalysis["Dataflow_tainting.check_rules()<br/>IL-based dataflow"]
    
    IL["IL.program<br/>(intermediate language)"]
    
    TaintMatches["Taint_trace.t<br/>{source_trace, tokens,<br/>sink_trace}"]
    
    CoreMatch["Core_match.t<br/>with taint_trace field"]
    
    TaintRule --> TaintSpec
    TaintSpec --> DataflowAnalysis
    
    DataflowAnalysis --> IL
    IL --> TaintMatches
    TaintMatches --> CoreMatch
```

Taint analysis:
1. Converts rules to taint specifications with sources/sinks/sanitizers
2. Translates AST to intermediate language (IL) 
3. Performs dataflow analysis on IL
4. Generates `Taint_trace.t` showing data flow path
5. Attaches traces to `Core_match.t` objects

**Sources:** [src/engine/Match_tainting_mode.ml:1-50](), [src/tainting/Dataflow_tainting.ml:98-150]()

### Extract Mode

Extract mode is a specialized search mode that extracts data rather than finding bugs:

```mermaid
graph LR
    ExtractRule["Rule.extract<br/>(mode = Extract spec)"]
    
    ExtractSpec["Extract_spec<br/>{formula, extract, reduce}"]
    
    SearchLike["Treated as Search mode<br/>(reuses Match_search_mode)"]
    
    Metavars["Extracted metavariables"]
    
    Reduction["Optional reduction<br/>(concat, separate)"]
    
    ExtractOutput["Extracted data output"]
    
    ExtractRule --> ExtractSpec
    ExtractSpec --> SearchLike
    SearchLike --> Metavars
    Metavars --> Reduction
    Reduction --> ExtractOutput
```

Extract mode reuses the search mode infrastructure but focuses on extracting metavariable bindings rather than reporting security issues.

**Sources:** [src/engine/Match_search_mode.ml:320-340](), [src/rule/Rule.ml:85-150]()

## Error Handling and Timeouts

The core engine has robust error handling to prevent individual file failures from aborting the scan:

```mermaid
graph TB
    HandleTarget["handle_target()"]
    
    TryBlock["try { Match_rules.check() }"]
    
    Success["Matches + Errors"]
    
    TimeoutExn["File_timeout exception"]
    OutOfMem["Out_of_memory exception"]
    ParseError["Parse error exception"]
    
    ErrorConversion["E.exn_to_error()"]
    
    CoreError["Core_error.t<br/>{rule_id, loc, typ, msg}"]
    
    EmptyMatch["Empty matches<br/>with error"]
    
    HandleTarget --> TryBlock
    TryBlock --> Success
    TryBlock --> TimeoutExn
    TryBlock --> OutOfMem
    TryBlock --> ParseError
    
    TimeoutExn --> ErrorConversion
    OutOfMem --> ErrorConversion
    ParseError --> ErrorConversion
    
    ErrorConversion --> CoreError
    CoreError --> EmptyMatch
```

Exception handling:
- **Timeout** - Caught per-rule with configurable threshold
- **Out of Memory** - Triggers memory limit handler
- **Parse Errors** - Converted to `Core_error.t` with `PartialParsing` type
- **Generic Exceptions** - Caught and logged, converted to errors

The `Core_error.t` type classifies errors by `error_type` (defined in `semgrep_output_v1.atd`): `Timeout`, `OutOfMemory`, `ParseError`, `PatternParseError`, etc.

**Sources:** [src/core_scan/Core_scan.ml:565-598](), [src/core_scan/Core_scan.ml:690-752]()

## Entry Point and Orchestration

The main entry point is `Core_scan.scan()`:

```mermaid
graph TB
    ScanEntry["Core_scan.scan()<br/>(main entry point)"]
    
    Config["Core_scan_config.t"]
    
    ParseRules["rules_of_config()<br/>Parse YAML rules"]
    
    TargetDiscovery["targets_of_config()<br/>Discover target files"]
    
    FilterRules["filter_rules_by_targets_analyzers()<br/>Remove irrelevant rules"]
    
    LogInputs["log_scan_inputs()<br/>Record metrics"]
    
    IterTargets["iter_targets_and_get...<br/>Parallel execution"]
    
    PostProcess["Post-processing:<br/>- filter_files_with_too_many_matches<br/>- post_nosemgrep<br/>- post_autofix"]
    
    BuildResult["Build Core_result.t<br/>{processed_matches, errors,<br/>scanned, skipped_targets}"]
    
    LogResults["log_scan_results()<br/>Record output metrics"]
    
    ReturnResult["result_or_exn"]
    
    ScanEntry --> Config
    Config --> ParseRules
    Config --> TargetDiscovery
    
    ParseRules --> FilterRules
    TargetDiscovery --> FilterRules
    
    FilterRules --> LogInputs
    LogInputs --> IterTargets
    
    IterTargets --> PostProcess
    PostProcess --> BuildResult
    BuildResult --> LogResults
    LogResults --> ReturnResult
```

The full scan flow in `Core_scan.ml`:
1. Parse rules from config ([lines 433-457]())
2. Discover and filter targets ([lines 342-379]())
3. Filter rules by target languages ([lines 425-430]())
4. Log scan inputs for metrics ([lines 499-522]())
5. Execute parallel matching ([lines 665-785]())
6. Apply post-processing filters ([lines 163-245]())
7. Build final `Core_result.t` 
8. Log results ([lines 524-541]())

**Sources:** [src/core_scan/Core_scan.ml:360-450](), [src/core_scan/Core_scan.ml:1-110]()

---

