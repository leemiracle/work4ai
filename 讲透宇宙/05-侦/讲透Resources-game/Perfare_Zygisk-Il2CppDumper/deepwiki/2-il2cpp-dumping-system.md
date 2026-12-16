<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Zygisk-Il2CppDumper · page 2 Il2Cpp Dumping System · fetched 2026-11-16 -->

# Il2Cpp Dumping System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [module/src/main/cpp/il2cpp_dump.cpp](module/src/main/cpp/il2cpp_dump.cpp)
- [module/src/main/cpp/il2cpp_dump.h](module/src/main/cpp/il2cpp_dump.h)

</details>



The Il2Cpp Dumping System is the core component of Zygisk-Il2CppDumper responsible for extracting metadata from IL2CPP-based Unity games. This subsystem interfaces with the IL2CPP runtime to extract detailed type information (classes, fields, methods, properties) and generates a C# representation stored in a dump.cs file. For information about how this system is integrated with Zygisk, see [Zygisk Module Implementation](#3).

## System Architecture

### Il2Cpp Dumping Workflow

```mermaid
flowchart TD
    A["il2cpp_api_init"] --> B["Wait for IL2CPP initialization"]
    B --> C["il2cpp_dump"]
    C --> D["Get assemblies from domain"]
    D --> E{"IL2CPP version check"}
    E -- ">= 2018.3" --> F["Direct class access"]
    E -- "< 2018.3" --> G["Reflection-based access"]
    F --> H["Extract metadata"]
    G --> H
    H --> I["Generate C# representation"]
    I --> J["Write to dump.cs"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:325-344](), [module/src/main/cpp/il2cpp_dump.cpp:346-429]()

### Component Relationships

```mermaid
classDiagram
    class "il2cpp_api_init()" {
        Initialize IL2CPP API functions
        Calculate IL2CPP base address
        Wait for VM initialization
    }
    class "il2cpp_dump()" {
        Extract metadata from IL2CPP
        Generate C# output
        Write to dump.cs file
    }
    class "dump_type()" {
        Extract class/struct/enum info
        Handle inheritance
        Generate type declarations
    }
    class "dump_field()" {
        Extract field metadata
        Handle access modifiers
        Generate field declarations
    }
    class "dump_property()" {
        Extract property metadata
        Handle get/set accessors
        Generate property declarations
    }
    class "dump_method()" {
        Extract method metadata
        Handle parameters
        Generate method declarations
    }
    
    "il2cpp_api_init()" --> "il2cpp_dump()" : enables
    "il2cpp_dump()" --> "dump_type()" : calls
    "dump_type()" --> "dump_field()" : calls
    "dump_type()" --> "dump_property()" : calls
    "dump_type()" --> "dump_method()" : calls
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:249-323](), [module/src/main/cpp/il2cpp_dump.cpp:197-247](), [module/src/main/cpp/il2cpp_dump.cpp:158-195](), [module/src/main/cpp/il2cpp_dump.cpp:95-156]()

## IL2CPP API Initialization

The system first initializes the IL2CPP API by loading function pointers from the Unity game's libil2cpp.so library. This is performed by the `il2cpp_api_init` function which:

1. Loads all IL2CPP API functions using the `xdl_sym` function
2. Calculates the IL2CPP base address for computing relative addresses
3. Waits until the IL2CPP VM is initialized
4. Attaches to the IL2CPP thread

```
void il2cpp_api_init(void *handle) {
    // Initialize the IL2CPP API
    // Calculate base address
    // Wait for VM initialization
    // Attach to IL2CPP thread
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:325-344]()

## Metadata Extraction Process

The metadata extraction is performed by the `il2cpp_dump` function, which orchestrates the entire extraction process:

### Version-Specific Handling

```mermaid
flowchart TD
    A["il2cpp_dump()"] --> B{"il2cpp_image_get_class exists?"}
    B -- "Yes" --> C["Version >= 2018.3"]
    C --> D["Direct class iteration"]
    B -- "No" --> E["Version < 2018.3"]
    E --> F["Reflection-based iteration"]
    D --> G["Process classes"]
    F --> G
    G --> H["Write dump.cs"]
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:346-429]()

The system handles different IL2CPP versions differently:

| Version | Method | Implementation Details |
|---------|--------|------------------------|
| >= 2018.3 | Direct class access | Uses `il2cpp_image_get_class` to iterate through classes directly |
| < 2018.3 | Reflection-based | Uses System.Reflection to load assemblies and access types |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:357-372](), [module/src/main/cpp/il2cpp_dump.cpp:373-418]()

### Type Information Extraction

The `dump_type` function extracts information about a type (class, struct, enum, or interface):

1. Extracts namespace information
2. Determines type modifiers (public, private, abstract, sealed, etc.)
3. Identifies the type kind (class, struct, enum, interface)
4. Extracts inheritance information (base class and implemented interfaces)
5. Calls `dump_field`, `dump_property`, and `dump_method` to extract member information

```
std::string dump_type(const Il2CppType *type) {
    // Extract namespace
    // Extract type attributes and modifiers
    // Determine inheritance
    // Call dump_field, dump_property, dump_method
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:249-323]()

### Field Extraction

The `dump_field` function extracts information about fields:

1. Determines field modifiers (public, private, static, readonly, etc.)
2. Extracts field type and name
3. Handles enum constants by extracting their values
4. Records field offset information

```mermaid
flowchart TD
    A["dump_field(klass)"] --> B["Get field iterator"]
    B --> C["For each field"]
    C --> D["Extract field flags"]
    D --> E["Determine access modifiers"]
    E --> F["Extract field type"]
    F --> G["Extract field name"]
    G --> H{"Is enum constant?"}
    H -- "Yes" --> I["Extract constant value"]
    H -- "No" --> J["Record field offset"]
    I --> K["Format field declaration"]
    J --> K
    K --> C
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:197-247]()

### Property Extraction

The `dump_property` function extracts information about properties:

1. Gets getter and setter methods
2. Determines property type from the getter/setter
3. Extracts property name
4. Records getter and setter accessibility

Sources: [module/src/main/cpp/il2cpp_dump.cpp:158-195]()

### Method Extraction

The `dump_method` function extracts information about methods:

1. Determines method modifiers (public, private, virtual, abstract, etc.)
2. Extracts return type and method name
3. Records method address information (RVA and VA)
4. Extracts parameter information (name, type, ref/out/in modifiers)

Sources: [module/src/main/cpp/il2cpp_dump.cpp:95-156]()

## Output Format

The system generates a C# representation of the IL2CPP metadata in the following format:

```csharp
// Namespace: ExampleNamespace
public class ExampleClass : BaseClass, IExampleInterface
{
    // Fields
    public int exampleField; // 0x10
    private static readonly string staticField; // 0x0

    // Properties
    public string ExampleProperty { get; set; }
    
    // Methods
    // RVA: 0x12345 VA: 0x7FFFF12345
    public virtual void ExampleMethod(int param1, ref string param2) { }
}
```

The dump.cs file contains several sections:

| Section | Description |
|---------|-------------|
| Image list | List of all assemblies in the IL2CPP application |
| Type declarations | Class, struct, enum, and interface definitions |
| Field declarations | Field definitions with modifiers, types, and memory offsets |
| Property declarations | Property definitions with accessors |
| Method declarations | Method definitions with parameters and memory addresses |

Sources: [module/src/main/cpp/il2cpp_dump.cpp:419-428]()

## Implementation Details

### API Function Loading

The system uses a macro-based approach to load IL2CPP API functions dynamically:

```cpp
#define DO_API(r, n, p) {                      \
    n = (r (*) p)xdl_sym(handle, #n, nullptr); \
    if(!n) {                                   \
        LOGW("api not found %s", #n);          \
    }                                          \
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:28-38]()

### Base Address Calculation

To calculate relative addresses for methods (RVA), the system determines the IL2CPP base address:

```cpp
Dl_info dlInfo;
if (dladdr((void *) il2cpp_domain_get_assemblies, &dlInfo)) {
    il2cpp_base = reinterpret_cast<uint64_t>(dlInfo.dli_fbase);
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:329-333]()

### Method Modifier Extraction

The system extracts method modifiers using bitmasking operations:

```cpp
std::string get_method_modifier(uint32_t flags) {
    std::stringstream outPut;
    auto access = flags & METHOD_ATTRIBUTE_MEMBER_ACCESS_MASK;
    // Extract access modifiers
    // Extract virtual/abstract/override modifiers
    // Extract other modifiers
    return outPut.str();
}
```

Sources: [module/src/main/cpp/il2cpp_dump.cpp:41-85]()

## Integration with Other Components

The Il2Cpp Dumping System is used by the [Architecture Handling](#4) component, which calls `il2cpp_api_init` and `il2cpp_dump` after the target application has been detected and libil2cpp.so has been loaded.

```mermaid
sequenceDiagram
    participant ZM as "Zygisk Module"
    participant AH as "Architecture Handler"
    participant DS as "Il2Cpp Dumping System"
    participant IL as "IL2CPP Runtime"
    
    ZM->>AH: Detect target application
    AH->>AH: Load libil2cpp.so
    AH->>DS: il2cpp_api_init(handle)
    DS->>IL: Load API functions
    DS->>IL: Wait for VM initialization
    AH->>DS: il2cpp_dump(outDir)
    DS->>IL: Extract metadata
    DS->>ZM: Write dump.cs to output directory
```

Sources: [module/src/main/cpp/il2cpp_dump.h:8-10]()

The Il2Cpp Dumping System provides a powerful mechanism for extracting detailed metadata from IL2CPP-based Unity games, enabling further analysis and reverse engineering of Unity applications.

---

