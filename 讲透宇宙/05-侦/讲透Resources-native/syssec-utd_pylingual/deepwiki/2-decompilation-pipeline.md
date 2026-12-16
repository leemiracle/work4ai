<!-- source: DeepWiki mcp.deepwiki.com · repo syssec-utd/pylingual · page 2 Decompilation Pipeline · fetched 2026-11-16 -->

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_scripts/cflow.py](dev_scripts/cflow.py)
- [pylingual/control_flow_reconstruction/structure.py](pylingual/control_flow_reconstruction/structure.py)
- [pylingual/decompiler.py](pylingual/decompiler.py)
- [pylingual/main.py](pylingual/main.py)

</details>



The decompilation pipeline is the core orchestration system that transforms Python bytecode (.pyc files) into readable source code through a multi-stage machine learning and template-based process. This system coordinates bytecode masking, ML-based segmentation and translation, control flow reconstruction, and equivalence checking to produce high-fidelity decompiled Python source code.

For information about the control flow reconstruction subsystem specifically, see [Control Flow Reconstruction](#3). For ML model components, see [Machine Learning Components](#5). For testing and validation processes, see [Testing and Validation](#6).

## Pipeline Overview

The decompilation process consists of eight main stages executed sequentially by the `Decompiler` class. Each stage transforms the data representation, moving from raw bytecode to final Python source code.

### Pipeline Architecture

```mermaid
graph TD
    A["PYCFile"] --> B["mask_bytecode()"]
    B --> C["run_segmentation()"]
    C --> D["run_translation()"]
    D --> E["unmask_lines()"]
    E --> F["run_cflow_reconstruction()"]
    F --> G["reconstruct_source()"]
    G --> H["check_reconstruction()"]
    H --> I{"Equivalence Check"}
    I -->|"Pass"| J["DecompilerResult"]
    I -->|"Fail"| K["correct_failures()"]
    K --> L["check_reconstruction()"]
    L --> J
    
    subgraph "Data Transformations"
        M["Raw Bytecode"]
        N["Masked Instructions"]
        O["Segmented Boundaries"]
        P["Source Statements"]
        Q["Unmasked Lines"]
        R["Control Flow Templates"]
        S["Formatted Source"]
    end
    
    B --> N
    C --> O
    D --> P
    E --> Q
    F --> R
    G --> S
```

Sources: [pylingual/decompiler.py:89-484]()

### Key Components

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Main Pipeline | `Decompiler.__call__()` | Orchestrates entire decompilation process |
| Entry Point | `decompile()` | Public API for decompilation |
| Masking | `mask_bytecode()` | Prepares bytecode for ML models |
| Segmentation | `run_segmentation()` | Identifies statement boundaries |
| Translation | `run_translation()` | Converts bytecode to source statements |
| Control Flow | `run_cflow_reconstruction()` | Reconstructs Python control structures |
| Validation | `check_reconstruction()` | Verifies decompilation accuracy |
| Correction | `correct_failures()` | Fixes segmentation errors automatically |

Sources: [pylingual/decompiler.py:89-484]()

## Pipeline Stages

### Stage 1: Bytecode Masking

The `mask_bytecode()` method prepares bytecode instructions for machine learning model consumption by creating a `global_masker` that abstracts variable names, constants, and other context-specific elements.

```mermaid
graph LR
    A["PYCFile.iter_bytecodes()"] --> B["create_global_masker()"]
    B --> C["ordered_instructions"]
    C --> D["codeobj_instruction_lists"]
    D --> E["segmentation_requests"]
    
    F["Raw Instructions"] --> G["Masked Instructions"]
    F --> H["LOAD_FAST 'x'"] 
    G --> I["LOAD_FAST <VAR_0>"]
```

The masking process creates several key data structures:
- `ordered_instructions`: Lists of instructions grouped by code object
- `ordered_bytecodes`: EditableBytecode objects for each code object  
- `codeobj_instruction_lists`: Masked instruction representations
- `segmentation_requests`: Concatenated masked instructions for ML models

Sources: [pylingual/decompiler.py:203-214]()

### Stage 2: Segmentation

The `run_segmentation()` method identifies statement boundaries within bytecode sequences using either ML models or line number tables (`lnotab`).

#### ML-Based Segmentation

```mermaid
graph TD
    A["segmentation_requests"] --> B["sliding_window()"]
    B --> C["segmenter.tokenizer()"]
    C --> D["segmenter(TrackedDataset)"]
    D --> E["filter_subwords()"]
    E --> F["merge()"]
    F --> G["segmentation_results"]
    
    H["Window Processing"]
    I["MAX_WINDOW_LENGTH: 512"]
    J["STEP_SIZE: 128"]
```

The segmentation uses a sliding window approach to handle long instruction sequences, with results merged back into per-code-object boundary predictions. Each prediction contains entities like "B" (begin), "I" (inside), "E" (end).

#### LNOTAB-Based Segmentation

When `trust_lnotab=True`, the `update_segmentation_from_lnotab()` method uses existing line number information instead of ML models:

```mermaid
graph LR
    A["bc.get_lno_insts()"] --> B["Line Number Mapping"]
    B --> C["Boundary Generation"]
    C --> D["B + I*(n-2) + E"]
    D --> E["segmentation_results"]
```

Sources: [pylingual/decompiler.py:224-291]()

### Stage 3: Translation

The `run_translation()` method converts segmented bytecode into Python source statements using the translation model.

```mermaid
graph TD
    A["ordered_instructions"] --> B["make_translation_request()"]
    A --> C["segmentation_results"]
    C --> B
    B --> D["translation_requests"]
    D --> E["translator(flattened_requests)"]
    E --> F["unflatten()"]
    F --> G["translation_results"]
    G --> H["update_source_lines()"]
```

The translation process groups instructions based on segmentation boundaries, with "B" entities starting new translation requests and other entities extending the current request.

Sources: [pylingual/decompiler.py:292-305](), [pylingual/decompiler.py:334-349]()

### Stage 4: Control Flow Reconstruction

The `run_cflow_reconstruction()` method builds control flow templates for each code object using the template matching system.

```mermaid
graph LR
    A["ordered_bytecodes"] --> B["bc_to_cft()"]
    B --> C["Control Flow Templates"]
    C --> D["SourceContext()"]
    D --> E["Header Lines"]
    E --> F["source_context"]
```

This stage creates `SourceContext` with metadata headers including decompiler attribution, internal filename, bytecode version, and timestamp information.

Sources: [pylingual/decompiler.py:306-322](), [pylingual/control_flow_reconstruction/structure.py:20-32]()

### Stage 5: Source Reconstruction  

The `reconstruct_source()` method converts the control flow templates and source lines into formatted Python source code by calling `str(self.source_context)`.

Sources: [pylingual/decompiler.py:325-331]()

### Stage 6: Equivalence Checking

The `check_reconstruction()` method validates decompilation accuracy by compiling the generated source and comparing bytecode with the original.

```mermaid
graph TD
    A["Generated Source"] --> B["compile_version()"]
    B --> C["Temporary .pyc"]
    C --> D["compare_pyc()"]
    D --> E["TestResult List"]
    E --> F{"All Success?"}
    F -->|"No"| G["correct_failures()"]
    F -->|"Yes"| H["DecompilerResult"]
```

Sources: [pylingual/decompiler.py:355-365]()

## Error Correction System

The pipeline includes sophisticated error correction mechanisms that automatically fix segmentation issues when equivalence checking fails.

### Correction Strategy

```mermaid
graph TD
    A["equivalence_results"] --> B{"has_comp_error()"}
    B -->|"Yes"| C["find_comp_error_cause()"]
    B -->|"No"| D["Check Individual Failures"]
    C --> E["correct_segmentation()"]
    D --> E
    E --> F["get_top_k_predictions()"]
    F --> G["Try Alternative Segmentations"]
    G --> H{"Success?"}
    H -->|"Yes"| I["Update Results"]
    H -->|"No"| J["Try Next Prediction"]
    J --> G
```

The correction system uses a `m_deep_top_k` strategy with `naive_confidence_priority` to explore alternative segmentations up to `top_k` possibilities.

### Compile Error Handling

When compilation errors occur, the system can identify the problematic line using regex parsing and either correct the segmentation or purge the offending code object with a "pass" statement.

Sources: [pylingual/decompiler.py:141-202](), [pylingual/decompiler.py:367-418]()

## Data Structures

### DecompilerResult

The pipeline produces a `DecompilerResult` dataclass containing:

| Field | Type | Description |
|-------|------|-------------|
| `decompiled_source` | `str` | Final Python source code |
| `equivalence_results` | `list[TestResult]` | Bytecode comparison results |
| `original_pyc` | `PYCFile` | Original bytecode file |
| `version` | `PythonVersion` | Python version detected |

Sources: [pylingual/decompiler.py:67-87]()

### Internal State Management

The `Decompiler` class maintains several critical data structures throughout the pipeline:

| Structure | Purpose | Stage Used |
|-----------|---------|------------|
| `global_masker` | Variable/constant masking | Masking, Translation |
| `segmentation_results` | Statement boundary predictions | Segmentation, Correction |
| `translation_results` | Source statement lists | Translation |
| `source_context` | Control flow and source lines | Reconstruction |
| `equivalence_results` | Validation outcomes | Checking, Correction |

Sources: [pylingual/decompiler.py:102-113]()

## CLI Integration

The decompilation pipeline integrates with the command-line interface through the `main()` function, which handles multiple files, progress tracking, and result display.

```mermaid
graph TD
    A["CLI Arguments"] --> B["decompile()"]
    B --> C["load_models()"]
    C --> D["Decompiler()"]
    D --> E["TrackedList Progress"]
    E --> F["Live Display"]
    F --> G["print_result()"]
```

The CLI uses `TrackedList` objects to provide real-time progress updates for each pipeline stage: `SEGMENTATION_STEP`, `TRANSLATION_STEP`, `CFLOW_STEP`, and `CORRECTION_STEP`.

Sources: [pylingual/main.py:58-136](), [dev_scripts/cflow.py:143-224]()

---

