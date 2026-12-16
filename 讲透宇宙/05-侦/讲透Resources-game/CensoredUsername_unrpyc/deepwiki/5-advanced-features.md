<!-- source: DeepWiki mcp.deepwiki.com · repo CensoredUsername/unrpyc · page 5 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/astdump.py](decompiler/astdump.py)
- [decompiler/magic.py](decompiler/magic.py)
- [decompiler/renpycompat.py](decompiler/renpycompat.py)
- [deobfuscate.py](deobfuscate.py)

</details>



This document outlines the advanced features of the unrpyc decompiler that extend its capabilities beyond basic script decompilation. These features enhance the tool's robustness, security, and diagnostic capabilities when working with complex or protected Ren'Py script files.

## Overview of Advanced Features

The unrpyc decompiler includes several sophisticated features designed to handle special scenarios and provide additional functionality:

```mermaid
flowchart TD
    A["RPYC File"] --> B["Core Decompilation Process"]
    
    subgraph "Advanced Features"
        C["AST Dumping\n(Debug & Inspection)"]
        D["Deobfuscation\n(Protected Scripts)"]
        E["Safe Unpickling\n(Security)"]
    end
    
    B <--> C
    B <--> D
    B <--> E
    
    B --> F["Human-readable .rpy Files"]
```

Sources:
- [decompiler/astdump.py:1-310]()
- [deobfuscate.py:1-346]()
- [decompiler/magic.py:1-725]()
- [decompiler/renpycompat.py:1-218]()

## AST Dumping

AST (Abstract Syntax Tree) dumping provides a way to visualize and inspect the internal structure of compiled Ren'Py scripts, which is particularly useful for debugging and understanding complex scripts.

### Implementation and Functionality

The AST dumping functionality is implemented in the `AstDumper` class, which traverses the AST and creates a human-readable representation of its structure:

```mermaid
flowchart LR
    A["AST Object"] --> B["AstDumper.dump()"]
    
    subgraph "AstDumper Methods"
        C["print_ast()"]
        D["print_list()"]
        E["print_dict()"]
        F["print_object()"]
        G["print_pyexpr()"]
        H["print_string()"]
    end
    
    B --> C
    C --> D & E & F & G & H
    
    D & E & F & G & H --> I["Formatted Output"]
```

Sources:
- [decompiler/astdump.py:25-29]()
- [decompiler/astdump.py:30-49]()
- [decompiler/astdump.py:55-85]()

### Usage and Configuration

The AST dumping system can be accessed through the `pprint` function, which accepts several configuration options:

- `out_file`: The file where the output will be written
- `comparable`: Normalizes volatile attributes like line numbers for comparison
- `no_pyexpr`: Controls display of Python expressions

The dumper intelligently handles various Python data types, including lists, dictionaries, strings, and custom Ren'Py objects, properly detecting and avoiding circular references.

```python
# Example usage within the decompiler
from decompiler.astdump import pprint
pprint(output_file, ast_tree, comparable=True)
```

Sources:
- [decompiler/astdump.py:25-29]()
- [decompiler/astdump.py:128-207]()

## Deobfuscation

The deobfuscation system allows unrpyc to process Ren'Py script files that have been intentionally protected against decompilation using various obfuscation techniques.

### Extraction Strategies

The deobfuscator implements several strategies to extract data from obfuscated RPYC files:

```mermaid
flowchart TD
    A["Obfuscated RPYC File"] --> B{"Apply Extractors"}
    
    B --> C["extract_slot_rpyc\n(Standard Format)"]
    B --> D["extract_slot_legacy\n(Legacy Format)"]
    B --> E["extract_slot_headerscan\n(Modified Headers)"]
    B --> F["extract_slot_zlibscan\n(Hidden Chunks)"]
    
    C & D & E & F --> G{"Successful?"}
    
    G -->|"Yes"| H["Raw Data"]
    G -->|"No"| I["Try Next Extractor"]
    
    H --> J["Decryption Process"]
```

Sources:
- [deobfuscate.py:43-47]()
- [deobfuscate.py:62-92]()
- [deobfuscate.py:94-111]()
- [deobfuscate.py:113-148]()
- [deobfuscate.py:150-181]()

### Decryption Techniques

After extracting raw data, the system applies multiple decryption methods to decode obfuscated content:

```mermaid
flowchart TD
    A["Raw Data"] --> B{"Apply Decryptors"}
    
    B --> C["decrypt_zlib\n(Compression)"]
    B --> D["decrypt_hex\n(Hex Encoding)"]
    B --> E["decrypt_base64\n(Base64 Encoding)"]
    B --> F["decrypt_string_escape\n(Escape Sequences)"]
    
    C & D & E & F --> G{"Decodable?"}
    
    G -->|"Yes"| H["Decoded Layer"]
    G -->|"No"| I["Try Next Decryptor"]
    
    H --> J{"Is Pickle?"}
    J -->|"Yes"| K["Load AST"]
    J -->|"No"| L["Apply More Decryptors"]
```

The system can handle multiple layers of obfuscation, applying decryptors recursively until it can successfully extract the AST.

Sources:
- [deobfuscate.py:50-54]()
- [deobfuscate.py:184-220]()
- [deobfuscate.py:317-345]()

### Integration with Decompilation Process

The deobfuscation system is integrated with the main decompilation workflow:

```python
# Overview of deobfuscation flow
def read_ast(f, context):
    # Try various extraction strategies
    for extractor in EXTRACTORS:
        try:
            data = extractor(f, 1)
            # If successful, proceed to decryption
            data, stmts, diagnosis = try_decrypt_section(raw_data)
            return stmts
        except ValueError:
            # Log failure and try next strategy
            continue
```

Sources:
- [deobfuscate.py:279-314]()

## Safe Unpickling

The safe unpickling system addresses security concerns with Python's pickle format, which Ren'Py uses to store compiled scripts. It enables unpickling of data without the risk of executing arbitrary code.

### Architecture

The safe unpickling system uses a hierarchical approach to handle serialized data securely:

```mermaid
classDiagram
    class SafeUnpickler {
        +file
        +class_factory
        +safe_modules
        +find_class()
        +load()
    }
    
    class FakeClassFactory {
        +special_cases
        +default_class
        +__call__(name, module)
    }
    
    class FakeClass {
        +__module__
        +__name__
    }
    
    class FakeModule {
        +__name__
        +__getattr__()
        +_remove()
    }
    
    FakeClass <|-- FakeStrict
    FakeClass <|-- FakeWarning
    FakeClass <|-- FakeIgnore
    
    SafeUnpickler --> FakeClassFactory : uses
    FakeClassFactory --> FakeClass : creates
    SafeUnpickler --> FakeModule : creates when needed
```

Sources:
- [decompiler/magic.py:55-126]()
- [decompiler/magic.py:212-268]()
- [decompiler/magic.py:450-554]()

### Fake Classes and Modules

The system creates safe substitutes for potentially dangerous classes:

1. **FakeClassType**: Metaclass for creating synthetic class definitions
2. **Fake class variants**:
   - `FakeStrict`: Raises errors on unexpected data
   - `FakeWarning`: Issues warnings but continues
   - `FakeIgnore`: Silently accepts any data
3. **FakeModule/FakePackage**: Safe module substitutes

This approach allows the decompiler to handle references to classes that may not exist in the current environment.

Sources:
- [decompiler/magic.py:129-211]()
- [decompiler/magic.py:272-373]()

### Ren'Py Compatibility

Special handling is provided for Ren'Py-specific classes and constructs:

```python
# Examples of Ren'Py-specific classes handled
SPECIAL_CLASSES = [set, frozenset]

class PyExpr(magic.FakeStrict, str):
    __module__ = "renpy.ast"
    # Implementation that safely handles PyExpr objects

class PyCode(magic.FakeStrict):
    __module__ = "renpy.ast"
    # Implementation that safely handles PyCode objects
```

The system also includes compatibility functions to handle differences between Python 2 and Python 3 pickle formats.

Sources:
- [decompiler/renpycompat.py:34-66]()
- [decompiler/renpycompat.py:67-76]()
- [decompiler/renpycompat.py:171-186]()

### Usage API

The safe unpickling system provides a simple API for handling pickled data:

```python
# Load pickled data safely
def pickle_safe_loads(buffer: bytes):
    return magic.safe_loads(
        buffer, CLASS_FACTORY, {"collections"}, encoding="ASCII", errors="strict")

# Detect pickle format version
def pickle_detect_python2(buffer: bytes):
    # Analyze pickle opcodes to determine format
    # ...
```

Sources:
- [decompiler/renpycompat.py:171-174]()
- [decompiler/renpycompat.py:189-217]()

## Integration with Core Decompilation

These advanced features integrate seamlessly with the main decompilation process, enhancing its capabilities:

```mermaid
flowchart TD
    A["RPYC File"] --> B{"Obfuscated?"}
    
    B -->|"Yes"| C["Deobfuscation\n(deobfuscate.py)"]
    B -->|"No"| D["Standard Extraction"]
    
    C & D --> E["Safe Unpickling\n(magic.py/renpycompat.py)"]
    
    E --> F["AST Processing"]
    
    F --> G{"Debug Mode?"}
    
    G -->|"Yes"| H["AST Dumping\n(astdump.py)"]
    G -->|"No"| I["Generate Code"]
    
    H --> I
    
    I --> J["Human-readable .rpy Files"]
```

When used together, these advanced features allow unrpyc to handle a wide range of scenarios, from obfuscated scripts to complex debugging tasks, providing a robust and flexible decompilation solution.

Sources:
- [deobfuscate.py:279-314]()
- [decompiler/renpycompat.py:171-174]()
- [decompiler/astdump.py:25-29]()

---

