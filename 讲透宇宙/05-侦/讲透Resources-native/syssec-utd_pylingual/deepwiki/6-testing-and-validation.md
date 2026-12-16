<!-- source: DeepWiki mcp.deepwiki.com · repo syssec-utd/pylingual · page 6 Testing and Validation · fetched 2026-11-16 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/editable_bytecode/bytecode_patches/__init__.py](pylingual/editable_bytecode/bytecode_patches/__init__.py)
- [pylingual/editable_bytecode/bytecode_patches/replace_firstlno.py](pylingual/editable_bytecode/bytecode_patches/replace_firstlno.py)
- [pylingual/equivalence_check.py](pylingual/equivalence_check.py)
- [test/Exception.py](test/Exception.py)
- [test/Loop.py](test/Loop.py)

</details>



The Testing and Validation system provides comprehensive verification of PyLingual's decompilation accuracy through systematic test cases and equivalence checking. This system ensures that decompiled Python code produces bytecode equivalent to the original, validating the correctness of the control flow reconstruction process across multiple Python versions.

For information about the core decompilation process being tested, see [Decompilation Pipeline](#2). For details about the control flow reconstruction templates being validated, see [Control Flow Reconstruction](#3).

## Test Framework Architecture

PyLingual employs a comprehensive test framework that systematically validates all major Python control flow constructs through carefully designed test cases and automated equivalence checking.

### Test Case Organization

The test framework organizes validation cases into specialized modules covering different control flow constructs:

```mermaid
graph TD
    subgraph "Test Modules"
        LOOP_TESTS["test/Loop.py<br/>Loop construct validation"]
        EXCEPTION_TESTS["test/Exception.py<br/>Exception handling validation"] 
        CONDITIONAL_TESTS["Conditional construct tests"]
        WITH_TESTS["Context manager tests"]
    end
    
    subgraph "Test Case Variants"
        FALLTHROUGH["*_nofallthru variants<br/>with trailing statements"]
        NO_FALLTHROUGH["Base variants<br/>ending at construct"]
        NESTED["Nested construct combinations"]
        EDGE_CASES["Edge cases and known issues"]
    end
    
    subgraph "Version Coverage"
        PY36["Python 3.6-3.8 specific cases"]
        PY39["Python 3.9-3.10 specific cases"] 
        PY311["Python 3.11+ specific cases"]
        PY312["Python 3.12+ specific cases"]
    end
    
    LOOP_TESTS --> FALLTHROUGH
    LOOP_TESTS --> NO_FALLTHROUGH
    EXCEPTION_TESTS --> NESTED
    EXCEPTION_TESTS --> EDGE_CASES
    
    FALLTHROUGH --> PY36
    NO_FALLTHROUGH --> PY39
    NESTED --> PY311
    EDGE_CASES --> PY312
```

*Sources: [test/Loop.py:1-488](), [test/Exception.py:1-647]()*

### Test Case Naming Convention

Test functions follow a systematic naming pattern that encodes construct type, variant, and execution flow:

| Pattern | Description | Example |
|---------|-------------|---------|
| `{letter}{number}_{construct}` | Base test case | `a0_for_over_list()` |
| `{letter}{number}_{construct}_nofallthru` | Variant with trailing code | `a1_for_over_list_nofallthru()` |
| `{letter}{number}_{construct}_{modifier}` | Specialized variants | `d0_for_with_break()` |

*Sources: [test/Loop.py:1-10](), [test/Exception.py:1-14]()*

## Equivalence Checking System

The equivalence checking system validates decompilation accuracy by comparing the original and reconstructed bytecode at multiple levels of granularity.

### Validation Pipeline Architecture

```mermaid
flowchart TD
    ORIGINAL_PYC["Original .pyc file"]
    DECOMPILED_PYC["Decompiled .pyc file"]
    
    subgraph "Bytecode Normalization"
        PATCH_A["apply_patches() on original"]
        PATCH_B["apply_patches() on decompiled"]
    end
    
    subgraph "Comparison Levels"
        CFG_COMPARE["is_control_flow_equivalent()<br/>Control flow graph comparison"]
        BYTECODE_COMPARE["compare_bytecode()<br/>Instruction-level comparison"]
        INSTRUCTION_COMPARE["compare_instruction()<br/>Individual instruction comparison"]
    end
    
    subgraph "Result Generation"
        TEST_RESULT["TestResult dataclass"]
        SUCCESS["Success: Equal bytecode"]
        FAILURE["Failure: Specific error details"]
    end
    
    ORIGINAL_PYC --> PATCH_A
    DECOMPILED_PYC --> PATCH_B
    
    PATCH_A --> CFG_COMPARE
    PATCH_B --> CFG_COMPARE
    
    CFG_COMPARE -->|Pass| BYTECODE_COMPARE
    CFG_COMPARE -->|Fail| FAILURE
    
    BYTECODE_COMPARE --> INSTRUCTION_COMPARE
    INSTRUCTION_COMPARE -->|All Match| SUCCESS
    INSTRUCTION_COMPARE -->|Mismatch| FAILURE
    
    SUCCESS --> TEST_RESULT
    FAILURE --> TEST_RESULT
```

*Sources: [pylingual/equivalence_check.py:180-226]()*

### Control Flow Graph Comparison

The `is_control_flow_equivalent()` function validates that control flow structure remains intact:

```mermaid
graph TD
    subgraph "CFG Equivalence Check"
        NODE_COUNT["Compare node counts"]
        NODE_MAPPING["Create offset-based node mapping"]
        EDGE_COMPARISON["Compare outgoing edges for each node"]
    end
    
    subgraph "Mapping Strategy"
        OFFSET_SORT["Sort nodes by bytecode offset"]
        ID_MAPPING["Map node IDs between graphs"]
        EDGE_MAPPING["Map edge destinations"]
    end
    
    NODE_COUNT --> NODE_MAPPING
    NODE_MAPPING --> OFFSET_SORT
    OFFSET_SORT --> ID_MAPPING
    ID_MAPPING --> EDGE_MAPPING
    EDGE_MAPPING --> EDGE_COMPARISON
```

*Sources: [pylingual/equivalence_check.py:14-43]()*

### Bytecode Instruction Comparison

The `compare_instruction()` function performs detailed instruction-level validation:

| Comparison Aspect | Implementation |
|------------------|----------------|
| Instruction attributes | `opname`, `opcode`, `optype`, `real_size`, `has_arg` |
| Jump handling | Special handling for unconditional jumps via `argval` |
| Code object handling | Recursive comparison for nested code objects |
| Argument values | Direct `argval` comparison with special cases |

*Sources: [pylingual/equivalence_check.py:46-66]()*

## Bytecode Normalization Patches

Before comparison, both bytecode versions undergo normalization through a series of patches that remove irrelevant differences:

```mermaid
graph LR
    subgraph "Normalization Pipeline"
        REMOVE_EXTENDED["remove_extended_arg<br/>Clean extended argument instructions"]
        REMOVE_NOP["remove_nop<br/>Remove NOP instructions"]
        FIX_INDIRECT["fix_indirect_jump<br/>Resolve indirect jumps"]
        FIX_UNREACHABLE["fix_unreachable<br/>Remove unreachable code"]
        REPLACE_FIRSTLNO["replace_firstlno<br/>Normalize line numbers"]
    end
    
    REMOVE_EXTENDED --> REMOVE_NOP
    REMOVE_NOP --> FIX_INDIRECT
    FIX_INDIRECT --> FIX_UNREACHABLE
    FIX_UNREACHABLE --> REMOVE_EXTENDED
    REMOVE_EXTENDED --> REPLACE_FIRSTLNO
```

*Sources: [pylingual/equivalence_check.py:194-195](), [pylingual/editable_bytecode/bytecode_patches/__init__.py:1-7]()*

## Test Result Reporting

The validation system provides detailed failure analysis through structured result objects:

### TestResult Structure

The `TestResult` dataclass captures comprehensive validation outcomes:

| Field | Purpose |
|-------|---------|
| `success` | Boolean validation result |
| `message` | Descriptive error or success message |
| `bc_a`, `bc_b` | References to compared bytecode objects |
| `failed_line_number` | Source line where failure detected |
| `failed_offset` | Bytecode offset where failure occurred |

*Sources: [pylingual/equivalence_check.py:102-143]()*

### Failure Analysis

The system provides specific failure modes:

| Failure Type | Detection Method | Example Message |
|-------------|------------------|-----------------|
| Extra bytecode | Missing counterpart in original | "Extra bytecode" |
| Missing bytecode | Missing counterpart in decompiled | "Missing bytecode" |
| Control flow mismatch | Graph structure differences | "Different control flow" |
| Instruction mismatch | Bytecode instruction differences | "Different bytecode" |

*Sources: [pylingual/equivalence_check.py:200-221]()*

## Python Version-Specific Testing

The test framework accounts for bytecode generation differences across Python versions through targeted test cases and version-specific annotations:

### Version-Specific Challenges

Test files include extensive comments documenting known issues per Python version:

```mermaid
graph TD
    subgraph "Python 3.6-3.8 Issues"
        V36_BREAK["Naive break detection"]
        V36_WHILE["While template issues"]
        V36_CONTINUE["No continue detection"]
    end
    
    subgraph "Python 3.9-3.10 Issues"
        V39_BUFFER["Unexpected buffer blocks"]
        V39_DUPLICATE["Duplicate blocks"]
        V39_DISCONNECTED["Disconnected MetaTemplate[end]"]
    end
    
    subgraph "Python 3.11+ Issues"
        V311_TEMPLATE["Template priority conflicts"]
        V311_RETURNS["Try return placement issues"]
        V311_MATCHING["No template match cases"]
    end
    
    V36_BREAK --> V39_BUFFER
    V39_DUPLICATE --> V311_TEMPLATE
    V36_CONTINUE --> V311_RETURNS
```

*Sources: [test/Loop.py:40-41](), [test/Loop.py:163-164](), [test/Exception.py:528](), [test/Exception.py:453]()*

### Version-Specific Test Annotations

Test cases include inline documentation of version-specific behaviors:

- `# 3.6/3.7 No else template` - Template missing for specific constructs
- `# 3.11 No continue` - Continue detection failures  
- `# 3.13 if statement putting code in the else block` - Incorrect code placement

*Sources: [test/Loop.py:23-24](), [test/Loop.py:209-210](), [test/Loop.py:389-390]()*

## Integration with Development Workflow

The validation system integrates with PyLingual's development and testing workflow through the `compare_pyc()` function, which provides the primary interface for automated testing:

```mermaid
graph TB
    subgraph "Development Integration"
        DECOMPILER["Decompiler output"]
        COMPARE_PYC["compare_pyc() function"]
        TEST_RESULTS["List[TestResult] output"]
        VALIDATION_REPORT["Detailed validation report"]
    end
    
    subgraph "Automated Testing"
        CI_PIPELINE["Continuous integration"]
        REGRESSION_TESTS["Regression test suite"]
        VERSION_MATRIX["Multi-version testing"]
    end
    
    DECOMPILER --> COMPARE_PYC
    COMPARE_PYC --> TEST_RESULTS
    TEST_RESULTS --> VALIDATION_REPORT
    
    COMPARE_PYC --> CI_PIPELINE
    CI_PIPELINE --> REGRESSION_TESTS
    REGRESSION_TESTS --> VERSION_MATRIX
```

*Sources: [pylingual/equivalence_check.py:180-226]()*

---

