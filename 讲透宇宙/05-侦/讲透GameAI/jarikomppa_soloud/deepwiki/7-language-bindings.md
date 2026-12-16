<!-- source: DeepWiki mcp.deepwiki.com · repo jarikomppa/soloud · page 7 Language Bindings · fetched 2026-11-12 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/glue/python/test_python.py
- include/soloud_c.h
- include/soloud_sfxr.h
- scripts/checkapidoc.py
- scripts/compile_gamemaker_dll.bat
- scripts/gen_autoit.py
- scripts/gen_blitzmax.py
- scripts/gen_cs.py
- scripts/gen_d.py
- scripts/gen_gamemaker.py
- scripts/gen_python.py
- scripts/gen_rpgmaker.py
- scripts/gen_ruby.py
- scripts/make_gmez.bat
- scripts/makeglue.py
- src/audiosource/sfxr/soloud_sfxr.cpp
- src/c_api/soloud.def
- src/c_api/soloud_c.cpp
- src/tools/codegen/main.cpp

</details>



This document covers SoLoud's language binding system, which provides access to the audio engine from multiple programming languages beyond C++. The binding system uses automatic code generation to create consistent APIs across languages like Python, C#, D, Ruby, and others.

For information about the core C++ API, see [Core Engine](#3). For platform-specific implementations, see [Platform Support](#6).

## Architecture Overview

SoLoud's language binding system is built on a layered architecture that starts with the C++ core and generates language-specific wrappers through an automated process.

### Binding System Architecture

```mermaid
graph TB
    subgraph "C++ Core Engine"
        HEADERS["C++ Header Files<br/>include/*.h"]
        CORE["C++ Implementation<br/>src/core/"]
    end
    
    subgraph "Code Generation Layer"
        CODEGEN["Code Generator<br/>src/tools/codegen/main.cpp"]
        PARSER["Header Parser<br/>AST Analysis"]
    end
    
    subgraph "C API Foundation"
        CAPI_H["Generated C Header<br/>include/soloud_c.h"]
        CAPI_CPP["Generated C Wrapper<br/>src/c_api/soloud_c.cpp"]
        CAPI_DEF["Export Definitions<br/>src/c_api/soloud.def"]
    end
    
    subgraph "Generated Data"
        CODEGEN_PY["API Metadata<br/>scripts/soloud_codegen.py"]
    end
    
    subgraph "Language Generators"
        GEN_PY["Python Generator<br/>scripts/gen_python.py"]
        GEN_CS["C# Generator<br/>scripts/gen_cs.py"]
        GEN_D["D Generator<br/>scripts/gen_d.py"]
        GEN_RUBY["Ruby Generator<br/>scripts/gen_ruby.py"]
        GEN_OTHER["Other Generators<br/>GameMaker, BlitzMax, etc."]
    end
    
    subgraph "Target Language Bindings"
        BIND_PY["Python Module<br/>glue/soloud.py"]
        BIND_CS["C# Assembly<br/>glue/soloud.cs"]
        BIND_D["D Module<br/>glue/soloud.d"]
        BIND_RUBY["Ruby Module<br/>glue/soloud.rb"]
        BIND_OTHER["Other Language<br/>Bindings"]
    end
    
    HEADERS --> CODEGEN
    CODEGEN --> PARSER
    PARSER --> CAPI_H
    PARSER --> CAPI_CPP
    PARSER --> CAPI_DEF
    PARSER --> CODEGEN_PY
    
    CODEGEN_PY --> GEN_PY
    CODEGEN_PY --> GEN_CS
    CODEGEN_PY --> GEN_D
    CODEGEN_PY --> GEN_RUBY
    CODEGEN_PY --> GEN_OTHER
    
    GEN_PY --> BIND_PY
    GEN_CS --> BIND_CS
    GEN_D --> BIND_D
    GEN_RUBY --> BIND_RUBY
    GEN_OTHER --> BIND_OTHER
    
    CAPI_CPP --> BIND_PY
    CAPI_CPP --> BIND_CS
    CAPI_CPP --> BIND_D
    CAPI_CPP --> BIND_RUBY
    CAPI_CPP --> BIND_OTHER
```

Sources: [src/tools/codegen/main.cpp:1-1143](), [scripts/gen_python.py:1-254](), [scripts/gen_cs.py:1-248](), [include/soloud_c.h:1-579](), [src/c_api/soloud_c.cpp:1-3939]()

## Code Generation System

The binding generation process uses a custom C++ parser that extracts API information from header files and generates both the C API wrapper and language-specific bindings.

### Code Generation Flow

```mermaid
flowchart TD
    START["Build Process Starts"]
    
    subgraph "Header Analysis"
        LOAD["Load C++ Headers<br/>gIncludeFile array"]
        PARSE["Parse C++ Syntax<br/>token() function"]
        AST["Build Class/Method<br/>Data Structures"]
    end
    
    subgraph "C API Generation"
        EMIT_H["Generate C Header<br/>emit functions"]
        EMIT_CPP["Generate C Wrapper<br/>emit_func()"]
        EMIT_DEF["Generate Export Def<br/>Windows DLL"]
    end
    
    subgraph "Metadata Generation"
        EMIT_PY["Generate Python Data<br/>soloud_codegen.py"]
        ENUMS["Extract Enumerations<br/>soloud_enum"]
        TYPES["Extract Type Info<br/>soloud_type"]
        FUNCS["Extract Functions<br/>soloud_func"]
    end
    
    subgraph "Language Binding Generation"
        LANG_GEN["Run Language Generators<br/>gen_*.py scripts"]
        TYPE_MAP["Map C Types to<br/>Target Language Types"]
        WRAP_GEN["Generate Wrapper<br/>Classes/Functions"]
    end
    
    START --> LOAD
    LOAD --> PARSE
    PARSE --> AST
    
    AST --> EMIT_H
    AST --> EMIT_CPP
    AST --> EMIT_DEF
    
    AST --> EMIT_PY
    EMIT_PY --> ENUMS
    EMIT_PY --> TYPES
    EMIT_PY --> FUNCS
    
    ENUMS --> LANG_GEN
    TYPES --> LANG_GEN
    FUNCS --> LANG_GEN
    
    LANG_GEN --> TYPE_MAP
    TYPE_MAP --> WRAP_GEN
```

Sources: [src/tools/codegen/main.cpp:300-656](), [src/tools/codegen/main.cpp:838-1063](), [scripts/gen_python.py:17-38]()

### Header Parsing Process

The code generator includes a custom C++ parser that processes specific header files to extract class and method information:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `token()` | Lexical analysis of C++ source | [src/tools/codegen/main.cpp:175-219]() |
| `parse()` | Syntax analysis and AST building | [src/tools/codegen/main.cpp:300-656]() |
| `parse_params()` | Function parameter extraction | [src/tools/codegen/main.cpp:232-298]() |
| `is_banned()` | Filter internal/unsuitable classes | [src/tools/codegen/main.cpp:125-136]() |

The parser processes these key header files to extract the public API:
- `soloud.h` - Main engine class
- `soloud_*.h` - Audio sources and filters
- Excludes internal headers like `soloud_internal.h`

Sources: [src/tools/codegen/main.cpp:40-78](), [src/tools/codegen/main.cpp:125-136]()

## C API Foundation

The C API serves as the foundation layer for all language bindings, providing a C-compatible interface to the C++ engine. This layer handles object lifetime management and type conversions.

### C API Structure

```mermaid
classDiagram
    class SoloudEngine {
        +void* Soloud_create()
        +void Soloud_destroy(void* ptr)
        +int Soloud_init(void* ptr)
        +unsigned int Soloud_play(void* ptr, AudioSource* sound)
        +void Soloud_setGlobalVolume(void* ptr, float volume)
    }
    
    class AudioSourceWrapper {
        +void* Wav_create()
        +void Wav_destroy(void* ptr)
        +int Wav_load(void* ptr, const char* filename)
        +void Wav_setVolume(void* ptr, float volume)
    }
    
    class FilterWrapper {
        +void* BassboostFilter_create()
        +void BassboostFilter_destroy(void* ptr)
        +int BassboostFilter_setParams(void* ptr, float boost)
    }
    
    SoloudEngine --> AudioSourceWrapper : manages
    SoloudEngine --> FilterWrapper : applies
```

### Type System and Conventions

The C API uses consistent naming and type mapping conventions:

| C++ Type | C API Type | Purpose |
|----------|------------|---------|
| `Soloud*` | `void*` | Opaque engine handle |
| `AudioSource*` | `void*` | Opaque audio source handle |
| `Filter*` | `void*` | Opaque filter handle |
| `bool` | `int` | Boolean values (0/1) |
| `handle` | `unsigned int` | Voice handles |
| `time` | `double` | Time values in seconds |

Function naming follows the pattern: `ClassName_methodName(void* aClassPtr, ...parameters)`

Sources: [include/soloud_c.h:131-163](), [src/c_api/soloud_c.cpp:66-74](), [src/tools/codegen/main.cpp:116-123]()

### Memory Management

The C API provides constructor/destructor pairs for each class:

```c
// Creation functions
Soloud* Soloud_create();
Wav* Wav_create();
BassboostFilter* BassboostFilter_create();

// Destruction functions  
void Soloud_destroy(Soloud* aSoloud);
void Wav_destroy(Wav* aWav);
void BassboostFilter_destroy(BassboostFilter* aBassboostFilter);
```

Language bindings handle object lifetime using their native patterns (RAII, garbage collection, etc.).

Sources: [src/tools/codegen/main.cpp:710-727](), [include/soloud_c.h:168-169]()

## Language-Specific Bindings

Each supported language has its own generator that creates idiomatic wrappers around the C API.

### Python Bindings

The Python bindings provide object-oriented wrappers with automatic memory management using context managers:

```mermaid
graph LR
    subgraph "Python Layer"
        PY_CLASS["Python Classes<br/>Soloud(), Wav(), etc."]
        PY_CTYPES["ctypes Declarations<br/>Function Prototypes"]
    end
    
    subgraph "Generated Components"
        RAW_FUNCS["Raw DLL Functions<br/>Function Mapping"]
        TYPE_MAP["C to Python Types<br/>ctypes Type Mapping"]
        OOP_WRAP["OOP Wrappers<br/>Class Definitions"]
    end
    
    PY_CLASS --> RAW_FUNCS
    RAW_FUNCS --> TYPE_MAP
    TYPE_MAP --> OOP_WRAP
```

Key features of Python bindings:
- Automatic DLL loading with fallback paths
- Context manager support (`with` statements)
- Pythonic naming (`camelCase` → `underscore_style`)
- Automatic string encoding for Unicode support

Sources: [scripts/gen_python.py:65-104](), [scripts/gen_python.py:152-249](), [scripts/gen_python.py:40-52]()

### C# Bindings

The C# bindings use P/Invoke for native interop with automatic marshalling:

| Feature | Implementation |
|---------|----------------|
| Object Model | Classes inherit from `SoloudObject` |
| Memory Management | `IDisposable` pattern with finalizers |
| Marshalling | Automatic string conversion via `MarshalAs` |
| Constants | Static readonly fields in classes |

Example C# class structure:
```csharp
public class Soloud : SoloudObject, IDisposable
{
    public const int CLIP_ROUNDOFF = 1;
    
    [DllImport("soloud_x86.dll", CallingConvention = CallingConvention.Cdecl)]
    internal static extern IntPtr Soloud_create();
    
    public void Dispose() { /* cleanup */ }
}
```

Sources: [scripts/gen_cs.py:129-242](), [scripts/gen_cs.py:40-55](), [scripts/gen_cs.py:122-127]()

### D Language Bindings

The D bindings provide a struct-based interface with compile-time safety annotations:

```d
public struct Soloud
{
    pure @safe nothrow @nogc:
    public enum CLIP_ROUNDOFF = 1;
    
    public SoloudObject soloudObject;
    alias soloudObject this;
    
    public static create() { return Soloud(SoloudObject(Soloud_create())); }
}
```

Sources: [scripts/gen_d.py:120-202](), [scripts/gen_d.py:39-51]()

### Specialized Bindings

SoLoud also provides bindings for game development environments:

| Platform | Generator | Target Use Case |
|----------|-----------|-----------------|
| GameMaker | `gen_gamemaker.py` | GameMaker Studio games |
| BlitzMax | `gen_blitzmax.py` | BlitzMax applications |
| RPGMaker | `gen_rpgmaker.py` | RPGMaker games |
| AutoIt | `gen_autoit.py` | AutoIt scripting |

Sources: [scripts/gen_gamemaker.py:1-376](), [scripts/gen_blitzmax.py:1-66](), [scripts/gen_rpgmaker.py:1-706]()

## Usage Examples

### Python Example

```python
from soloud import *

# Context manager automatically handles cleanup
with Soloud() as audiolib:
    audiolib.init()
    audiolib.set_global_volume(10)
    
    # Create and configure audio source
    speech = Speech()
    speech.set_text("Hello Python World!")
    
    # Apply effects
    flanger = FlangerFilter()
    speech.set_filter(0, flanger)
    
    # Play audio
    audiolib.play(speech)
```

### Error Handling and Validation

The binding system includes several validation mechanisms:

| Tool | Purpose | Location |
|------|---------|----------|
| `checkapidoc.py` | Verify API documentation coverage | [scripts/checkapidoc.py:1-46]() |
| Parameter validation | Check unsupported types in GameMaker | [scripts/gen_gamemaker.py:31-49]() |
| Type safety | Compile-time checking in D bindings | [scripts/gen_d.py:45]() |

The validation tools help ensure binding quality and completeness across all supported languages.

Sources: [demos/glue/python/test_python.py:1-28](), [scripts/checkapidoc.py:24-44](), [scripts/gen_gamemaker.py:36-49]()

---

