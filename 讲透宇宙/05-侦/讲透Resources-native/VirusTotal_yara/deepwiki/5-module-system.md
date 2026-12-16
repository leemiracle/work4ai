<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara · page 5 Module System · fetched 2026-11-16 -->

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/modules.rst](docs/modules.rst)
- [docs/modules/pe.rst](docs/modules/pe.rst)
- [docs/writingmodules.rst](docs/writingmodules.rst)
- [docs/writingrules.rst](docs/writingrules.rst)
- [libyara/include/yara/modules.h](libyara/include/yara/modules.h)
- [libyara/include/yara/object.h](libyara/include/yara/object.h)
- [libyara/include/yara/pe.h](libyara/include/yara/pe.h)
- [libyara/include/yara/pe_utils.h](libyara/include/yara/pe_utils.h)
- [libyara/modules.c](libyara/modules.c)
- [libyara/modules/pe/pe.c](libyara/modules/pe/pe.c)
- [libyara/modules/pe/pe_utils.c](libyara/modules/pe/pe_utils.c)
- [libyara/object.c](libyara/object.c)
- [tests/data/6c2abf4b80a87e63eee2996e5cea8f004d49ec0c1806080fa72e960529cba14c](tests/data/6c2abf4b80a87e63eee2996e5cea8f004d49ec0c1806080fa72e960529cba14c)
- [tests/data/e3d45a2865818756068757d7e319258fef40dad54532ee4355b86bc129f27345](tests/data/e3d45a2865818756068757d7e319258fef40dad54532ee4355b86bc129f27345)
- [tests/test-pe.c](tests/test-pe.c)

</details>



The Module System in YARA provides a powerful extension mechanism that allows developers to add specialized functionality for analyzing specific file formats or performing complex operations. Modules are written in C and compiled into YARA, providing functions and data structures that can be accessed from within YARA rules using the `import` directive.

## Purpose and Scope

The Module System serves as the foundation for extending YARA's capabilities beyond basic pattern matching. It enables developers to write modules that can analyze various file formats (like PE, ELF, Mach-O), perform calculations (such as hashes), and provide additional utilities to enhance YARA's detection capabilities.

For information about specific modules, see [PE Module](#5.2), [ELF Module](#5.3), and [Other File Format Modules](#5.3), or refer to the module-specific documentation.

## Module Architecture

```mermaid
graph TD
    subgraph "Module System Core"
        ModSystem["Module System<br>(modules.c)"] --- ModDef["Module Definition<br>(YR_MODULE)"]
        ModDef --- ModDecl["module_declarations()"]
        ModDef --- ModLife["Module Lifecycle"]
        ModSystem --- ModObj["Module Objects<br>(object.c)"]
    end
    
    subgraph "Module Lifecycle"
        Init["module_initialize()"] --> Load["module_load()"]
        Load --> Unload["module_unload()"]
        Unload --> Final["module_finalize()"]
    end
    
    subgraph "Data Types"
        ModObj --- Integer["Integer"]
        ModObj --- String["String"]
        ModObj --- Float["Float"]
        ModObj --- Structure["Structure"]
        ModObj --- Array["Array"]
        ModObj --- Dictionary["Dictionary"]
        ModObj --- Function["Function"]
    end
    
    subgraph "Modules"
        ModSystem --- PE["PE Module<br>(pe.c)"]
        ModSystem --- ELF["ELF Module<br>(elf.c)"]
        ModSystem --- Hash["Hash Module<br>(hash.c)"]
        ModSystem --- Magic["Magic Module<br>(magic.c)"]
        ModSystem --- Other["Other Modules..."]
    end
    
    YaraRule["YARA Rule"] -->|"import \"module\""| ModSystem
```

Sources: [libyara/modules.c](), [libyara/include/yara/modules.h](), [libyara/object.c]()

## Module Registration and Lifecycle

Modules are registered with YARA through the `modules/module_list` file and are managed through a well-defined lifecycle:

```mermaid
sequenceDiagram
    participant YaraCore as "YARA Core"
    participant ModSys as "Module System"
    participant Module as "Specific Module"
    
    Note over YaraCore, Module: Initialization Phase
    YaraCore->>ModSys: yr_modules_initialize()
    ModSys->>Module: module_initialize()
    Module-->>ModSys: Return ERROR_SUCCESS
    
    Note over YaraCore, Module: Rule Import Phase
    YaraCore->>ModSys: yr_modules_do_declarations("module", obj)
    ModSys->>Module: module_declarations(obj)
    Module-->>ModSys: Populate object structure
    
    Note over YaraCore, Module: Scanning Phase
    YaraCore->>ModSys: yr_modules_load("module", context)
    ModSys->>Module: module_load(context, obj, data, size)
    Module-->>ModSys: Analyze file and populate objects
    
    Note over YaraCore, Module: Cleanup Phase
    YaraCore->>ModSys: yr_modules_unload_all(context)
    ModSys->>Module: module_unload(obj)
    Module-->>ModSys: Release resources
    
    Note over YaraCore, Module: Termination Phase
    YaraCore->>ModSys: yr_modules_finalize()
    ModSys->>Module: module_finalize()
    Module-->>ModSys: Release global resources
```

Sources: [libyara/modules.c:63-194](), [docs/writingmodules.rst:46-172]()

### Module Initialization

Each module must implement an `initialize` function that sets up any global resources needed by the module:

```c
int module_initialize(YR_MODULE* module)
{
  // Initialize global resources
  return ERROR_SUCCESS;
}
```

This function is called once when YARA starts up.

### Module Declarations

The declaration section defines the data structures and functions that the module exposes to YARA rules:

```c
begin_declarations;
  declare_integer("example_integer");
  declare_string("example_string");
  
  begin_struct("example_structure");
    declare_integer("field1");
    declare_string("field2");
  end_struct("example_structure");
  
  declare_function("example_function", "i", "i", example_function_impl);
end_declarations;
```

### Module Loading and Unloading

The `load` function is called for each file scanned with a rule that imports the module:

```c
int module_load(
    YR_SCAN_CONTEXT* context,
    YR_OBJECT* module_object,
    void* module_data,
    size_t module_data_size)
{
  // Analyze the file and populate module_object
  yr_set_integer(42, module_object, "example_integer");
  yr_set_string("example value", module_object, "example_string");
  return ERROR_SUCCESS;
}
```

The corresponding `unload` function releases resources:

```c
int module_unload(YR_OBJECT* module_object)
{
  // Release resources allocated during load
  return ERROR_SUCCESS;
}
```

Sources: [docs/writingmodules.rst:110-171](), [libyara/modules.c:105-194]()

## Object System

The Module System relies heavily on YARA's object system to represent and manipulate data. Objects have types, identifiers, and can be organized in hierarchies.

```mermaid
graph TD
    subgraph "Object Hierarchy"
        YRObject["YR_OBJECT"] --> YRStructure["YR_OBJECT_STRUCTURE"]
        YRObject --> YRArray["YR_OBJECT_ARRAY"]
        YRObject --> YRDictionary["YR_OBJECT_DICTIONARY"]
        YRObject --> YRFunction["YR_OBJECT_FUNCTION"]
        YRObject --> YRSimple["Simple Types<br>(INTEGER, FLOAT, STRING)"]
        
        YRStructure -->|"has_members"| StructMembers["Structure Members"]
        YRArray -->|"has_prototype"| ArrayPrototype["Array Prototype Item"]
        YRArray -->|"has_items"| ArrayItems["Array Items"]
        YRDictionary -->|"has_prototype"| DictPrototype["Dictionary Prototype Item"]
        YRDictionary -->|"has_items"| DictItems["Dictionary Items"]
        YRFunction -->|"has_return"| ReturnObj["Return Object"]
        YRFunction -->|"has_prototypes"| FuncPrototypes["Function Prototypes"]
    end
```

Sources: [libyara/object.c:46-628](), [libyara/include/yara/object.h:51-152]()

### Object Types and Creation

YARA supports several object types:

- **OBJECT_TYPE_INTEGER**: For integer values
- **OBJECT_TYPE_FLOAT**: For floating-point values
- **OBJECT_TYPE_STRING**: For string values
- **OBJECT_TYPE_STRUCTURE**: For structured data with named fields
- **OBJECT_TYPE_ARRAY**: For indexed collections of objects
- **OBJECT_TYPE_DICTIONARY**: For key-value collections
- **OBJECT_TYPE_FUNCTION**: For callable functions

Objects are created using the `yr_object_create` function:

```c
YR_OBJECT* structure;
yr_object_create(
    OBJECT_TYPE_STRUCTURE, 
    "example", 
    parent_object, 
    &structure);
```

### Setting and Getting Values

Modules set values in objects using functions like:

```c
// Set integer value
yr_set_integer(42, module_object, "example_integer");

// Set string value
yr_set_string("example", module_object, "example_string");

// Set nested values
yr_set_integer(123, module_object, "example_structure.field1");
```

Within rules, these values can be accessed directly:

```yara
import "example"

rule ExampleRule
{
    condition:
        example.example_integer == 42 and
        example.example_string == "example" and
        example.example_structure.field1 == 123
}
```

Sources: [libyara/object.c:395-751](), [docs/writingmodules.rst:249-414]()

## Creating a New Module

To create a new module for YARA, follow these steps:

1. Create a source file in the `libyara/modules` directory (e.g., `mymodule.c`)
2. Implement the required functions and declarations
3. Add your module to the `module_list` file in the `libyara/modules` directory
4. Update the `Makefile.am` to include your module
5. Build YARA with your new module

Here's a minimal example of a module that provides a greeting:

```c
#include <yara/modules.h>

#define MODULE_NAME greeting

begin_declarations;
  declare_string("message");
end_declarations;

int module_initialize(YR_MODULE* module)
{
  return ERROR_SUCCESS;
}

int module_finalize(YR_MODULE* module)
{
  return ERROR_SUCCESS;
}

int module_load(
    YR_SCAN_CONTEXT* context,
    YR_OBJECT* module_object,
    void* module_data,
    size_t module_data_size)
{
  yr_set_string("Hello from YARA module!", module_object, "message");
  return ERROR_SUCCESS;
}

int module_unload(YR_OBJECT* module_object)
{
  return ERROR_SUCCESS;
}

#undef MODULE_NAME
```

After adding to `module_list` and `Makefile.am`, you can use your module in YARA rules:

```yara
import "greeting"

rule GreetingRule
{
    condition:
        greeting.message contains "Hello"
}
```

Sources: [docs/writingmodules.rst:173-246](), [docs/writingmodules.rst:414-556]()

## Integration with YARA

The following diagram illustrates how modules are integrated into YARA's scanning process:

```mermaid
flowchart TD
    subgraph "YARA Scanning Process"
        Rule["YARA Rule with<br>import \"module\""] --> Scanner["YARA Scanner"]
        Scanner --> ScanFile["Scan File"]
        ScanFile --> LoadMod["Load Required Modules"]
        LoadMod --> Process["Process Rules"]
        Process --> Report["Report Matches"]
    end
    
    subgraph "Module Loading Process"
        LoadMod --> CheckImport["Check if module<br>is imported"]
        CheckImport --> CheckLoaded["Check if module<br>is already loaded"]
        CheckLoaded -->|"Not loaded"| CreateObj["Create module object"]
        CreateObj --> DoDecl["Call module_declarations"]
        DoDecl --> CallLoad["Call module_load"]
        CallLoad --> StoreObj["Store module object"]
    end
    
    subgraph "Rule Evaluation"
        Process --> EvalCond["Evaluate Rule Conditions"]
        EvalCond --> AccessMod["Access Module Objects"]
        AccessMod --> CallFunc["Call Module Functions"]
    end
```

Sources: [libyara/modules.c:90-194](), [docs/writingmodules.rst:32-110]()

## Built-in Modules

YARA includes several built-in modules for various purposes:

| Module | Purpose | Key Features |
|--------|---------|--------------|
| PE | Analyze Portable Executable files | Sections, imports, exports, resources |
| ELF | Analyze ELF files | Sections, segments, dynamic entries |
| Dotnet | Analyze .NET assemblies | Metadata, streams, tables |
| Hash | Calculate file hashes | MD5, SHA1, SHA256, etc. |
| Magic | Identify file types | Similar to Unix `file` command |
| Math | Mathematical operations | Routines for mathematics |
| String | String operations | Manipulation functions |
| Time | Time-related operations | Current time, formatting |
| Cuckoo | Integration with Cuckoo Sandbox | Behavioral analysis |

Each module provides specialized functionality that can be accessed from YARA rules to perform more complex detection logic.

Sources: [docs/modules.rst:1-28](), [docs/modules/pe.rst:1-1106]()

## Internal Implementation

The Module System is implemented in several key files:

- `libyara/modules.c`: Core implementation of the module system
- `libyara/include/yara/modules.h`: Public API and macros for module development
- `libyara/object.c`: Implementation of the object system
- `libyara/include/yara/object.h`: Object system API

The module system uses a macro-based approach to simplify module development. The core of this system is in `modules.h`, which defines macros like `begin_declarations`, `end_declarations`, `declare_integer`, etc., that expand to C code that creates and manipulates objects.

When YARA initializes, it populates a table of modules (`yr_modules_table`) and calls each module's `initialize` function. When a rule imports a module, YARA calls the module's `declarations` function to set up the object structure, and then calls the `load` function to populate the objects with data from the scanned file.

Sources: [libyara/modules.c:30-199](), [libyara/include/yara/modules.h:29-102]()

## Conclusion

The Module System is a fundamental component of YARA that enables it to go beyond simple pattern matching. By providing a flexible and extensible architecture for analyzing files and performing specialized operations, modules significantly enhance YARA's detection capabilities.

Whether you're using built-in modules like PE and ELF, or developing your own custom modules, understanding the Module System is essential for leveraging YARA's full potential.

---

