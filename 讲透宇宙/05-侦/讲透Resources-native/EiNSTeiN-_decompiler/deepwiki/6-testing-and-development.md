<!-- source: DeepWiki mcp.deepwiki.com · repo EiNSTeiN-/decompiler · page 6 Testing and Development · fetched 2026-11-16 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [requirements.txt](requirements.txt)
- [tests/data/Makefile](tests/data/Makefile)
- [tests/data/calls.c](tests/data/calls.c)
- [tests/data/conditionals.c](tests/data/conditionals.c)
- [tests/data/fib.c](tests/data/fib.c)
- [tests/run.py](tests/run.py)
- [tests/unit/__init__.py](tests/unit/__init__.py)
- [tests/unit/test_helper.py](tests/unit/test_helper.py)

</details>



This section covers the testing infrastructure, validation framework, and development tools that support the decompiler system. The testing framework provides comprehensive utilities for validating decompilation steps, supporting multiple disassembler backends, and ensuring code quality through automated testing.

For information about the core decompilation algorithms being tested, see [Core Architecture](#2). For details about the specific transformation systems under test, see [Transformation Systems](#3).

## Testing Framework Architecture

The decompiler's testing infrastructure is built around a comprehensive framework that allows systematic validation of each decompilation step and supports multiple disassembler backends.

### Core Testing Infrastructure

```mermaid
classDiagram
    class TestHelper {
        +disasm: str
        +calling_convention: str
        +maxDiff: None
        +setUp()
        +unindent(text)
        +deep_tokenize(function, input)
        +decompile_until(input, last_step)
        +tokenize(function)
        +objdump_to_hex(input)
        +objdump_load(filename)
        +assert_step(step, input, expected)
        +print_step(step, input)
        +assert_uninitialized(input, expected)
    }
    
    class callconv {
        +callconv: str
        +__call__(test_func)
    }
    
    class disasm {
        +disasm: str
        +__call__(test_func)
    }
    
    class unittest_TestCase {
        +maxDiff
        +assertEqual()
        +assertMultiLineEqual()
    }
    
    TestHelper --|> unittest_TestCase
    TestHelper --> callconv : "uses decorator"
    TestHelper --> disasm : "uses decorator"
    
    TestHelper --> parser_disassembler : "creates"
    TestHelper --> decompiler_t : "creates"
    TestHelper --> c_tokenizer : "uses"
```

**Test Framework Components:**

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `TestHelper` | Base test class providing decompilation utilities | `decompile_until()`, `assert_step()`, `tokenize()` |
| `@callconv` decorator | Sets calling convention for test methods | Applied to test functions |
| `@disasm` decorator | Configures disassembler backend for tests | Supports 'ir-parser', 'capstone-x86', 'capstone-x86-64' |

Sources: [tests/unit/test_helper.py:45-145]()

### Test Execution Flow

```mermaid
flowchart TD
    A["test_run.py"] --> B["unittest.TestLoader"]
    B --> C["discover tests/unit/"]
    C --> D["TestHelper.setUp()"]
    D --> E{"Disassembler Selection"}
    
    E -->|"ir-parser"| F["parser_disassembler"]
    E -->|"capstone-x86"| G["capstone x86-32"]
    E -->|"capstone-x86-64"| H["capstone x86-64"]
    
    F --> I["decompiler_t.step_until()"]
    G --> I
    H --> I
    
    I --> J["c.tokenizer"]
    J --> K["assert_step() comparison"]
    K --> L["Test Result"]
    
    L -->|"Success"| M["Continue"]
    L -->|"Failure"| N["Error Report"]
    
    N --> O["sys.exit(1)"]
    M --> P["Next Test"]
```

Sources: [tests/run.py:1-30](), [tests/unit/test_helper.py:90-145]()

## Test Infrastructure Components

### Disassembler Backend Support

The testing framework supports multiple disassembler backends through a unified interface:

```mermaid
graph TB
    subgraph "Test Configuration"
        A["@disasm decorator"]
        B["TestHelper.disasm"]
    end
    
    subgraph "Backend Selection"
        C["ir-parser"]
        D["capstone-x86"]
        E["capstone-x86-64"]
    end
    
    subgraph "Disassembler Instances"
        F["parser_disassembler"]
        G["capstone.Cs(CS_ARCH_X86, CS_MODE_32)"]
        H["capstone.Cs(CS_ARCH_X86, CS_MODE_64)"]
    end
    
    subgraph "Integration Points"
        I["host.dis.available_disassemblers"]
        J["decompiler.decompiler_t"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    
    C --> F
    D --> G
    E --> H
    
    F --> I
    G --> I
    H --> I
    
    I --> J
```

**Backend Configuration:**

| Backend | Mode | Usage |
|---------|------|-------|
| `ir-parser` | Default | Uses internal parser for simple IR testing |
| `capstone-x86` | 32-bit | Capstone disassembler for x86 validation |
| `capstone-x86-64` | 64-bit | Capstone disassembler for x64 validation |

Sources: [tests/unit/test_helper.py:94-103]()

### Test Data Processing

The framework includes utilities for processing different input formats and generating test data:

**Input Format Support:**

- **Raw bytes**: Direct machine code input for testing
- **objdump output**: Parses objdump disassembly with `objdump_load()` method
- **Hex strings**: Converts hex representations with `objdump_to_hex()`

**Output Processing:**

- **Tokenization**: `deep_tokenize()` method handles complex expression trees
- **Formatting**: `unindent()` normalizes indentation for comparison
- **C code generation**: `tokenize()` produces formatted C-like output

Sources: [tests/unit/test_helper.py:57-89](), [tests/unit/test_helper.py:111-127]()

## Test Data and Examples

The test suite includes comprehensive C test cases that cover various decompilation scenarios:

### Test Case Categories

```mermaid
graph LR
    subgraph "Test Data Structure"
        A["tests/data/"]
        A --> B["C Source Files"]
        A --> C["Compiled Binaries"]
        A --> D["Build System"]
    end
    
    subgraph "Test Categories"
        E["Function Calls"]
        F["Control Flow"]
        G["Algorithms"]
        H["Increments"]
    end
    
    subgraph "File Organization"
        I["calls.c / calls-x32 / calls-x64"]
        J["conditionals.c / conditionals-x32 / conditionals-x64"]
        K["fib.c / fib-x32 / fib-x64"]
        L["loops.c / loops-x32 / loops-x64"]
        M["increments.c / increments-x32 / increments-x64"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
    
    E --> I
    F --> J
    G --> K
    F --> L
    H --> M
    
    C --> N["x86-32 binaries"]
    C --> O["x86-64 binaries"]
    
    D --> P["Makefile"]
    P --> N
    P --> O
```

### Test Case Examples

**Function Call Testing** (`calls.c`):
- Basic return values (`call0()`)
- Void functions (`call1()`)
- Multiple arguments and stack spills (`call2()`)
- No-return function calls (`call3()`)
- Tail recursion patterns (`call4()`)

**Control Flow Testing** (`conditionals.c`):
- Basic if statements (`if0()`)
- If-else constructs (`if1()`)
- Multiple else-if chains (`if2()`)
- Logical operators (`if3()`, `if4()`, `if5()`)
- Signed/unsigned comparisons (`if6()`, `if7()`)

**Algorithm Testing** (`fib.c`):
- Recursive function calls
- Mathematical computations
- Loop constructs with function calls

Sources: [tests/data/calls.c:1-54](), [tests/data/conditionals.c:1-120](), [tests/data/fib.c:1-30]()

### Build System Integration

The test data includes a build system that generates test binaries for multiple architectures:

```mermaid
flowchart LR
    A["Makefile"] --> B["gcc -m32"]
    A --> C["gcc -m64"]
    
    B --> D["x86-32 binaries"]
    C --> E["x86-64 binaries"]
    
    D --> F["calls-x32"]
    D --> G["conditionals-x32"]
    D --> H["fib-x32"]
    D --> I["loops-x32"]
    D --> J["increments-x32"]
    
    E --> K["calls-x64"]
    E --> L["conditionals-x64"]
    E --> M["fib-x64"]
    E --> N["loops-x64"]
    E --> O["increments-x64"]
```

Sources: [tests/data/Makefile:1-14]()

## Development Workflow

### Step-by-Step Testing

The framework supports granular testing of individual decompilation steps:

**Key Testing Methods:**

| Method | Purpose | Parameters |
|--------|---------|------------|
| `assert_step()` | Validates output at specific decompilation step | `step`, `input`, `expected` |
| `print_step()` | Debug output for specific step | `step`, `input` |
| `decompile_until()` | Runs decompilation up to specified step | `input`, `last_step` |
| `assert_uninitialized()` | Validates uninitialized variable detection | `input`, `expected` |

**Example Usage Pattern:**
```python
def test_example(self):
    self.assert_step(
        decompiler.step_propagated,
        input_bytes,
        expected_c_output
    )
```

Sources: [tests/unit/test_helper.py:129-144]()

### Decorator-Based Configuration

Test methods can be configured using decorators:

**Calling Convention Configuration:**
```python
@callconv('stdcall')
def test_stdcall_function(self):
    # Test runs with stdcall convention
```

**Disassembler Backend Configuration:**
```python
@disasm('capstone-x86-64')
def test_x64_function(self):
    # Test runs with Capstone x64 backend
```

Sources: [tests/unit/test_helper.py:25-44]()

## Continuous Integration

The project includes automated testing through Travis CI:

### CI Configuration

```mermaid
flowchart TD
    A["GitHub Push"] --> B[".travis.yml"]
    B --> C["Python 2.7 Environment"]
    C --> D["pip install -r requirements.txt"]
    D --> E["Install capstone + ply"]
    E --> F["python tests/run.py"]
    F --> G["unittest.TextTestRunner"]
    G --> H{"Test Results"}
    H -->|"Success"| I["Build Passes"]
    H -->|"Failure"| J["Build Fails"]
    J --> K["Error/Failure Reports"]
```

**CI Environment:**
- **Language**: Python 2.7
- **Dependencies**: Installed via `requirements.txt` (capstone, ply)
- **Test Command**: `python tests/run.py`
- **Result Handling**: Detailed error and failure reporting

Sources: [.travis.yml:1-6](), [tests/run.py:12-29]()

### Dependency Management

**Core Dependencies:**

| Package | Purpose | Usage |
|---------|---------|-------|
| `capstone` | Disassembly engine | Alternative to internal parser |
| `ply` | Python Lex-Yacc | Parser generation for IR |

**Development Files:**
- `.gitignore`: Excludes Python bytecode, parser artifacts, IDA databases
- `requirements.txt`: Specifies runtime dependencies

Sources: [requirements.txt:1-3](), [.gitignore:1-7]()

---

