<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · extra page In-IDA API Test Suites · fetched 2026-11-16 -->

# In-IDA API Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py](src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py](src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py](src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py](src/ida_pro_mcp/ida_mcp/tests/test_api_python.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py](src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py](src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py](src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py](src/ida_pro_mcp/ida_mcp/tests/test_api_types.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_discovery.py](src/ida_pro_mcp/ida_mcp/tests/test_discovery.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_installer.py](src/ida_pro_mcp/ida_mcp/tests/test_installer.py)

</details>



## Overview and Scope

The `src/ida_pro_mcp/ida_mcp/tests/` directory houses the in-IDA test suites for `ida-pro-mcp`. These suites execute inside the running IDA Pro environment or through `idalib` worker instances to validate core database querying, memory operations, structural modification, type management, stack frame parsing, arbitrary Python code execution, composite analysis workflows, MCP resources, and binary survey routines.

Tests utilize a custom test framework decorator (`@test`) and assertion helpers defined in `src/ida_pro_mcp/ida_mcp/framework.py` [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:3-23](). Test definitions target specific binary fixtures such as `crackme03.elf` and `typed_fixture.elf` to ensure deterministic execution paths across different instruction sets and architectural layouts [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:28-35]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:1-36`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:1-26`

---

## Memory and Modification API Test Suites

Memory and modification tests validate low-level byte and integer accessors alongside database mutation functions like patching, commenting, and renaming.

### Memory Operations (`test_api_memory.py`)
`test_api_memory.py` exercises read and write functions against mapped segments and global symbols [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:1-25](). Key test assertions include:
- `test_get_bytes_reads_valid_region`: Verifies `get_bytes` returns hex strings matching requested sizes across valid segments [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:37-50]().
- `test_patch_roundtrip_changes_and_restores_bytes`: Modifies bytes using `patch` and asserts original values are correctly restored via `get_bytes` [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:112-136]().
- `test_put_int_roundtrip_u64`: Asserts integer serialization and deserialization via `put_int` and `get_int` [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:161-184]().

### Modification Operations (`test_api_modify.py`)
`test_api_modify.py` tests comment persistence, instruction assembly patching, and function renaming [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:1-23](). Key test cases include:
- `test_set_comment_roundtrip`: Uses `set_comments` to write and remove disassembly comments [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:49-68]().
- `test_append_comment_function_dedupes`: Validates deduplication logic in `append_comments` for function scopes [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:90-113]().
- `test_patch_asm_roundtrip`: Assembles instructions via `patch_asm` and verifies modified opcode bytes [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:163-181]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:1-204`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:1-197`

---

## Types and Stack Frame Test Suites

Type parsing and stack frame manipulations are validated against structured fixtures containing defined local variables and C-like structures.

### Type Management (`test_api_types.py`)
`test_api_types.py` ensures local type declarations, struct lookups, and member resolution function correctly [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:1-26](). Important validations include:
- `test_declare_type_creates_searchable_struct`: Declares custom struct strings via `declare_type` and locates them using `search_structs` [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:75-84]().
- `test_read_struct_wrapper_values`: Reads typed global struct contents from `typed_fixture.elf` [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:115-125]().
- `test_read_struct_bss_members_are_zero`: Asserts that unloaded BSS members return zero values cleanly without unmapped memory faults [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:209-220]().

### Stack Frame Inspection (`test_api_stack.py`)
`test_api_stack.py` verifies function stack frame layouts, local variable additions, and deletions [src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:1-16](). Key validations include:
- `test_stack_frame_main_contains_expected_members`: Asserts standard frame entries such as `__return_address` and `__saved_registers` exist in `stack_frame` output [src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:23-36]().
- `test_declare_delete_stack_roundtrip`: Adds and removes stack variables using `declare_stack` and `delete_stack` [src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:52-70]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:1-220`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:1-147`

---

## Python Execution and Composite Analysis Test Suites

Higher-level abstractions, arbitrary execution capabilities, and multi-function composite analysis are covered under `test_api_python.py` and `test_api_composite.py`.

### Python API Execution (`test_api_python.py`)
`test_api_python.py` validates sandboxed evaluation and file execution interfaces [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:1-10](). Key test suites verify:
- `test_py_eval_expression_result`: Evaluates inline expressions and captures results via `py_eval` [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:23-29]().
- `test_py_eval_stdout_capture`: Separates standard output and standard error streams during execution [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:40-46]().
- `test_py_exec_file_runs_script_and_captures_stdout`: Executes temporary python scripts via `py_exec_file` with shared globals and `__main__` guards [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:76-84]().

### Composite Analysis (`test_api_composite.py`)
`test_api_composite.py` tests batched and aggregated analysis helpers like `analyze_function` and `analyze_component` [src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py:1-25](). Key test patterns verify:
- `test_analyze_function_returns_required_keys`: Asserts presence of name, prototype, decompiled pseudocode, strings, and cross-references [src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py:33-57]().
- `test_analyze_function_basic_blocks_structure`: Validates block counts and cyclomatic complexity computations [src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py:73-86]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:1-128`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py:1-225`

---

## Resources and Survey Test Suites

MCP resource serialization and database survey routines are tested in `test_api_resources.py` and `test_api_survey.py`.

### Resources Inspection (`test_api_resources.py`)
`test_api_resources.py` tests MCP resource endpoints including metadata, segments, entrypoints, and structure name resolvers [src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py:1-23](). Key assertions include:
- `test_resource_idb_metadata`: Validates path, module hash calculations (`md5`, `sha256`), and base addresses [src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py:31-41]().
- `test_resource_idb_segments`: Asserts non-empty segment definitions with sorted memory boundaries [src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py:44-54]().

### Survey Diagnostics (`test_api_survey.py`)
`test_api_survey.py` exercises `survey_binary` to ensure automated triage extraction functions correctly across metadata, statistics, interesting strings, and import categorization [src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py:1-16](). Key validations include:
- `test_survey_binary_returns_required_keys`: Checks top-level diagnostic keys [src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py:24-29]().
- `test_survey_binary_interesting_strings_structure`: Verifies sorting order by cross-reference counts [src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py:105-119]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py:1-177`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py:1-205`

---

## Test Infrastructure Mapping

The following diagrams illustrate the relationship between the test suites and the underlying IDA API implementation modules, bridging natural language test concepts to concrete code entities.

Diagram 1: Test Suite to API Module Mapping (Code Entity Space)

```mermaid
graph TD
    TestRunner["TestRunnerFramework"] --> MemoryTest["test_api_memory.py"]
    TestRunner --> ModifyTest["test_api_modify.py"]
    TestRunner --> TypesTest["test_api_types.py"]
    TestRunner --> StackTest["test_api_stack.py"]
    TestRunner --> PythonTest["test_api_python.py"]
    TestRunner --> CompositeTest["test_api_composite.py"]
    TestRunner --> ResourceTest["test_api_resources.py"]
    TestRunner --> SurveyTest["test_api_survey.py"]

    MemoryTest --> ApiMemory["api_memory.py"]
    ModifyTest --> ApiModify["api_modify.py"]
    TypesTest --> ApiTypes["api_types.py"]
    StackTest --> ApiStack["api_stack.py"]
    PythonTest --> ApiPython["api_python.py"]
    CompositeTest --> ApiComposite["api_composite.py"]
    ResourceTest --> ApiResources["api_resources.py"]
    SurveyTest --> ApiSurvey["api_survey.py"]
```
Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:1-30`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:1-25`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:1-27`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:1-17`

Diagram 2: Test Fixture Execution Data Flow

```mermaid
graph TD
    FixtureLoader["framework.py"] --> BinarySelection["Binary Selection"]
    BinarySelection --> Crackme["crackme03.elf"]
    BinarySelection --> TypedFixture["typed_fixture.elf"]
    Crackme --> TestExecution["Test Execution Engine"]
    TypedFixture --> TestExecution
    TestExecution --> AssertionCheck["Assertion Validation"]
    AssertionCheck --> ReportResult["Test Result Report"]
```
Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:28-35`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:31-40`

---

