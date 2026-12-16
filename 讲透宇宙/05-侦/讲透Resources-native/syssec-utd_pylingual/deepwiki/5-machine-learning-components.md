<!-- source: DeepWiki mcp.deepwiki.com · repo syssec-utd/pylingual · page 5 Machine Learning Components · fetched 2026-11-16 -->

# Machine Learning Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pylingual/decompiler_config.yaml](pylingual/decompiler_config.yaml)
- [pylingual/masking/global_masker.py](pylingual/masking/global_masker.py)

</details>



The machine learning components in PyLingual handle the preprocessing, segmentation, and translation of Python bytecode into source code statements. This system operates in the early stages of the decompilation pipeline, transforming raw bytecode sequences into intermediate representations that can be processed by the control flow reconstruction system.

For information about how these ML components integrate into the broader decompilation process, see [Decompilation Pipeline](#2). For details about the control flow reconstruction that occurs after ML processing, see [Control Flow Reconstruction](#3).

## Machine Learning Pipeline Overview

The ML system operates in three primary stages within the decompilation pipeline:

```mermaid
flowchart TD
    A["Raw Python Bytecode"] --> B["Masker.get_model_view()"]
    B --> C["Segmentation Model"]
    C --> D["Statement Boundaries"]
    D --> E["Translation Model"] 
    E --> F["Source Code Statements"]
    F --> G["Control Flow Reconstruction"]
    
    subgraph masking["Bytecode Masking"]
        B1["TypeSensitiveDict"] --> B2["Variable Masking"]
        B2 --> B3["Constant Masking"] 
        B3 --> B4["Model-Ready Bytecode"]
    end
    
    subgraph config["Model Configuration"]
        C1["decompiler_config.yaml"] --> C2["Version-Specific Models"]
        C2 --> C3["SEGMENTATION_MODEL"]
        C2 --> C4["STATEMENT_MODEL"]  
        C3 --> C5["Tokenizers"]
        C4 --> C5
    end
    
    B --> masking
    masking --> C
    config --> C
    config --> E
```

**Diagram: ML Pipeline Architecture**

Sources: [pylingual/masking/global_masker.py:140-264](), [pylingual/decompiler_config.yaml:1-88]()

## Model Configuration System

PyLingual supports multiple Python versions through version-specific ML models. The configuration system manages different model repositories and tokenizers for each Python version.

### Version-Specific Model Configuration

| Python Version | Segmentation Model | Statement Model | Tokenizer |
|---|---|---|---|
| 3.6 | `py36-pylingual-v1-segmenter` | `py36-pylingual-v1-statement` | `py36-pylingual-v1-tokenizer` |
| 3.7 | `py37-pylingual-v1-segmenter` | `py37-pylingual-v1-statement` | `py37-pylingual-v1-tokenizer` |
| 3.8 | `py38-pylingual-v1-segmenter` | `py38-pylingual-v1-statement` | `py38-pylingual-v1-tokenizer` |
| 3.9 | `py39-pylingual-v1-segmenter` | `py39-pylingual-v1-statement` | `py39-pylingual-v1-tokenizer` |
| 3.10 | `py310-pylingual-v1-segmenter` | `py310-pylingual-v1-statement` | `py310-pylingual-v1-tokenizer` |
| 3.11 | `py311-pylingual-v1-segmenter` | `py311-pylingual-v1-statement` | `py311-pylingual-v1-tokenizer` |
| 3.12 | `py312-pylingual-v1-segmenter` | `py312-pylingual-v1-statement` | `py312-pylingual-v1-tokenizer` |
| 3.13 | `py313-pylingual-v1.1-segmenter` | `py313-pylingual-v1.1-statement` | `py313-pylingual-v1.1-tokenizer` |

### Configuration Structure

```mermaid
graph TD
    A["decompiler_config.yaml"] --> B["v3.6"]
    A --> C["v3.7"] 
    A --> D["v3.8"]
    A --> E["v3.9"]
    A --> F["v3.10"]
    A --> G["v3.11"]
    A --> H["v3.12"]
    A --> I["v3.13"]
    
    B --> B1["SEGMENTATION_MODEL"]
    B --> B2["STATEMENT_MODEL"]
    B1 --> B3["REPO"]
    B1 --> B4["REVISION"] 
    B1 --> B5["TOKENIZER"]
    B2 --> B6["REPO"]
    B2 --> B7["REVISION"]
    B2 --> B8["TOKENIZER"]
    
    C --> C1["SEGMENTATION_MODEL"]
    C --> C2["STATEMENT_MODEL"]
    
    style B1 fill:#f9f9f9
    style B2 fill:#f9f9f9
    style C1 fill:#f9f9f9
    style C2 fill:#f9f9f9
```

**Diagram: Model Configuration Hierarchy**

Each version configuration contains:
- `SEGMENTATION_MODEL`: Repository and tokenizer for identifying statement boundaries
- `STATEMENT_MODEL`: Repository and tokenizer for bytecode-to-source translation
- `REPO`: HuggingFace model repository identifier
- `REVISION`: Model version/branch (typically `main`)
- `TOKENIZER`: Associated tokenizer repository

Sources: [pylingual/decompiler_config.yaml:1-88]()

## Bytecode Masking System

The `Masker` class preprocesses bytecode instructions to create model-ready input by replacing variable names, constants, and other identifiers with standardized tokens.

### Core Masking Components

```mermaid
classDiagram
    class TypeSensitiveDict {
        +store: dict
        +_key_transform(key)
        +_key_restore(key)
        +__getitem__(key)
        +__setitem__(key, value)
    }
    
    class Masker {
        +blacklist: list
        +global_tab: TypeSensitiveDict
        +mask(tok)
        +unmask(value)
        +get_model_view(inst)
        +parse_MAKE_FUNCTION_info(inst)
    }
    
    class Inst {
        +opname: str
        +argval: any
        +optype: str
        +is_jump: bool
        +is_jump_target: bool
    }
    
    Masker --> TypeSensitiveDict
    Masker --> Inst
    TypeSensitiveDict --> UnicodeForPython3
    TypeSensitiveDict --> LongTypeForPython3
```

**Diagram: Masking System Class Structure**

### TypeSensitiveDict Implementation

The `TypeSensitiveDict` class handles type-aware token mapping, differentiating between values that are identical but have different types (e.g., `True` vs `1`, `False` vs `0`).

Key features:
- `_key_transform()`: Converts keys to `(value, type)` tuples [pylingual/masking/global_masker.py:43-48]()
- `_key_restore()`: Extracts original values from transformed keys [pylingual/masking/global_masker.py:50-51]()
- Special handling for `UnicodeForPython3` and `LongTypeForPython3` types [pylingual/masking/global_masker.py:44-47]()

### Masker Class Functionality

The `Masker` class provides the core masking functionality:

#### Blacklisted Tokens
```python
blacklist = [
    "__doc__", "__annotations__", "__qualname__", "__class__",
    "return", True, False, None
]
```

These tokens are never masked to preserve essential Python semantics.

#### Key Methods

- `mask(tok)`: Converts tokens to masked representations [pylingual/masking/global_masker.py:70-72]()
- `unmask(value)`: Reverses masking process [pylingual/masking/global_masker.py:74-77]()
- `get_model_view(inst)`: Generates model-ready instruction representation [pylingual/masking/global_masker.py:140-264]()

### Model View Generation

The `get_model_view()` method transforms bytecode instructions into standardized representations for ML model consumption:

```mermaid
flowchart TD
    A["Instruction"] --> B{"Instruction Type"}
    
    B -->|"MAKE_FUNCTION"| C["Parse Function Info"]
    B -->|"nargs/vargs/compare"| D["Use argrepr"]
    B -->|"name"| E["Mask Variable Names"]
    B -->|"const/local"| F["Process Constants"]
    B -->|"jump"| G["Simplified Jump Format"]
    B -->|"no_arg"| H["OpName Only"]
    
    C --> I["Function Details Extraction"]
    E --> J["Import Context Detection"] 
    F --> K["Recursive List Processing"]
    G --> L["Direction Indicators"]
    
    I --> M["Model View String"]
    D --> M
    J --> M  
    K --> M
    L --> M
    H --> M
    
    M --> N["Jump Target Annotation"]
    N --> O["Exception Table Info"]
    O --> P["Final Model View"]
```

**Diagram: Model View Generation Process**

#### Instruction Type Processing

1. **MAKE_FUNCTION Instructions**: Extracts function signature information including:
   - Default values, keyword-only defaults, annotations
   - Closure variables, coroutine/async generator flags
   - Argument lists (positional, keyword-only, varargs, kwargs) [pylingual/masking/global_masker.py:79-138]()

2. **Name Instructions**: Masks variable names with special context for:
   - Import statements with dot notation (`IMPORT_NAME-DOT`)
   - Future annotations (`LOAD_NAME-FUTURE`) [pylingual/masking/global_masker.py:164-170]()

3. **Constant Instructions**: Handles various constant types:
   - Code objects (comprehensions vs regular functions)
   - String constants in global table
   - Recursive processing of list/tuple/set constants [pylingual/masking/global_masker.py:172-214]()

4. **Jump Instructions**: Simplified format with direction indicators:
   - `v~>` for forward jumps
   - `^~>` for backward jumps [pylingual/masking/global_masker.py:218-221]()

#### Jump Target and Exception Annotations

The model view includes additional metadata:
- Jump target markers with offset information [pylingual/masking/global_masker.py:237-245]()
- Exception table boundaries (`E->`, `E-END`) [pylingual/masking/global_masker.py:247-263]()

Sources: [pylingual/masking/global_masker.py:55-264]()

## Integration with Decompilation Pipeline

The ML components integrate into the broader decompilation pipeline through several key interfaces:

### Pipeline Integration Points

```mermaid
sequenceDiagram
    participant BC as "Bytecode Input"
    participant GM as "global_masker"
    participant SM as "Segmentation Model"
    participant TM as "Translation Model"
    participant CFR as "Control Flow Reconstruction"
    
    BC->>GM: Raw bytecode instructions
    GM->>GM: Initialize TypeSensitiveDict
    GM->>GM: Process each instruction
    
    loop For each instruction
        GM->>GM: get_model_view(inst)
        GM->>GM: Apply masking rules
        GM->>GM: Add contextual annotations
    end
    
    GM->>SM: Masked instruction sequence
    SM->>SM: Identify statement boundaries
    SM->>TM: Segmented bytecode
    TM->>TM: Generate source statements
    TM->>CFR: Source statements + structure hints
    CFR->>CFR: Reconstruct control flow
```

**Diagram: ML Integration Sequence**

### Model Loading and Version Selection

The system selects appropriate models based on the target Python version:

1. Configuration lookup in `decompiler_config.yaml`
2. Model repository and tokenizer selection
3. Dynamic model loading for segmentation and translation tasks

### Output Format

The ML components produce intermediate representations that bridge bytecode and source code:

- **Segmentation Output**: Statement boundary markers
- **Translation Output**: Python source code statements  
- **Masking Context**: Global symbol table for post-processing

These outputs feed directly into the control flow reconstruction system, which assembles the final decompiled source code.

Sources: [pylingual/masking/global_masker.py:1-265](), [pylingual/decompiler_config.yaml:1-88]()

---

