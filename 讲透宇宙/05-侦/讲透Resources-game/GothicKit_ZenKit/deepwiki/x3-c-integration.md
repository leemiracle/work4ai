<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page C++ Integration · fetched 2026-11-16 -->

# C++ Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [changelog.md](changelog.md)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [include/zenkit/DaedalusScript.hh](include/zenkit/DaedalusScript.hh)
- [include/zenkit/DaedalusVm.hh](include/zenkit/DaedalusVm.hh)
- [readme.md](readme.md)
- [src/DaedalusScript.cc](src/DaedalusScript.cc)
- [src/DaedalusVm.cc](src/DaedalusVm.cc)

</details>



This document explains how to integrate C++ code with Daedalus scripts in ZenKit. The Daedalus VM provides three bidirectional mechanisms for interoperability: external functions (scripts calling C++), function overrides (C++ replacing script implementations), and member bindings (shared data structures between C++ objects and script instances).

For information about the Daedalus VM execution model and instruction set, see [Virtual Machine](#3.4.2). For details on the script file format and symbol table, see [Script Format](#3.4.1).

## Integration Architecture

The VM provides three distinct pathways for C++/Script integration:

```mermaid
graph TB
    subgraph "Daedalus Script"
        ScriptFunc["Script Functions"]
        ScriptExt["External Declarations"]
        ScriptInst["Script Instances"]
    end
    
    subgraph "DaedalusVm"
        VM["VM Core<br/>Instruction Execution"]
        ExternalMap["_m_externals<br/>External Registry"]
        OverrideMap["_m_function_overrides<br/>Override Registry"]
        MemberReg["Member Registration<br/>Offset Mapping"]
    end
    
    subgraph "C++ Code"
        ExtFunc["External Functions<br/>register_external"]
        OvrFunc["Override Functions<br/>override_function"]
        CppInst["DaedalusInstance<br/>Derived Classes"]
    end
    
    ScriptExt -->|"BE opcode"| ExternalMap
    ExternalMap -->|"callback"| ExtFunc
    
    ScriptFunc -->|"BL opcode"| OverrideMap
    OverrideMap -->|"callback"| OvrFunc
    
    ScriptInst <-->|"read/write"| MemberReg
    MemberReg <-->|"data()"| CppInst
    
    VM --> ExternalMap
    VM --> OverrideMap
    VM --> MemberReg
```

**Sources:** [src/DaedalusVm.cc:233-279](), [include/zenkit/DaedalusVm.hh:334-632]()

## Type System Mappings

The VM enforces strict type compatibility between Daedalus and C++. The following tables show valid type mappings:

### Parameter Types (Script → C++)

| Daedalus Type | C++ Type Options | Notes |
|---------------|------------------|-------|
| `int` | `int32_t`, `bool` | |
| `func` | `int32_t`, `DaedalusFunction` | Function index or wrapper |
| `float` | `float` | |
| `string` | `std::string_view` | Read-only reference |
| `instance` | `std::shared_ptr<T>`, `T*` | Where `T` derives from `DaedalusInstance` |

### Return Types (C++ → Script)

| C++ Type | Daedalus Type | Notes |
|----------|---------------|-------|
| `int8_t`, `int16_t`, `int32_t`, `int64_t` | `int`/`func` | All integer types |
| `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` | `int`/`func` | All unsigned types |
| `bool` | `int`/`func` | Converted to 0/1 |
| `float`, `double` | `float` | |
| `std::string` | `string` | Must return by value |
| `std::shared_ptr<T>` | `instance` | Where `T` derives from `DaedalusInstance` |
| `void` | `void` | No return value |

**Sources:** [include/zenkit/DaedalusVm.hh:343-398](), [readme.md:130-162]()

## External Functions

External functions allow Daedalus scripts to invoke C++ implementations. The VM validates function signatures at registration time and throws exceptions if types don't match.

### Registration Process

```mermaid
graph LR
    Register["register_external<R, P...>"]
    FindSym["find_symbol_by_name"]
    Validate["Validate Signature<br/>check return type<br/>check parameters"]
    Store["Store in _m_externals"]
    
    Register --> FindSym
    FindSym --> Validate
    Validate --> Store
    
    Validate -->|"Type Mismatch"| ExcRet["DaedalusIllegalExternalReturnType"]
    Validate -->|"Param Mismatch"| ExcParam["DaedalusIllegalExternalParameter"]
```

### Usage Example

The following example shows registering an external function declared in a script:

```cpp
// Script declaration:
// FUNC INT MyExternalFunction(STRING param1, INT param2, C_NPC param3)

bool MyExternalFunction(std::string_view param1, 
                        int param2, 
                        std::shared_ptr<MyScriptClass> param3) {
    std::cout << "Called with: " << param1 << ", " << param2 << "\n";
    return true;
}

vm.register_external("MyExternalFunction", &MyExternalFunction);
```

When the script executes `MyExternalFunction(...)`, the VM:
1. Encounters a `BE` (Branch External) opcode with the symbol index
2. Looks up the callback in `_m_externals`
3. Pops parameters from the stack in reverse order
4. Invokes the C++ callback
5. Pushes the return value onto the stack

**Sources:** [include/zenkit/DaedalusVm.hh:414-474](), [src/DaedalusVm.cc:253-279](), [readme.md:146-162]()

### Default External Handler

Register a fallback handler for unregistered externals:

```cpp
vm.register_default_external([](std::string_view name) {
    std::cerr << "Unregistered external: " << name << "\n";
});
```

The VM automatically pops parameters and pushes default return values to prevent stack corruption.

**Sources:** [src/DaedalusVm.cc:805-836](), [include/zenkit/DaedalusVm.hh:603-616]()

## Function Overrides

Function overrides replace script function implementations with C++ code. Unlike externals, overridden functions:
- Must exist as regular script functions (not external declarations)
- Can be called from C++ using `call_function`
- Maintain proper call stack frames

### Registration Process

```mermaid
graph LR
    Override["override_function<R, P...>"]
    FindFunc["find_symbol_by_name"]
    CheckExt["Verify not external"]
    Validate["Validate Signature"]
    Store["Store in _m_function_overrides<br/>keyed by address"]
    
    Override --> FindFunc
    FindFunc --> CheckExt
    CheckExt --> Validate
    Validate --> Store
    
    CheckExt -->|"Already external"| ExcExt["DaedalusVmException"]
```

### Usage Example

```cpp
// Script function:
// FUNC STRING MyInternalFunction(INT param1)

std::string MyInternalFunction(int param1) {
    return std::to_string(param1 * 2);
}

vm.override_function("MyInternalFunction", &MyInternalFunction);

// Now when scripts call MyInternalFunction, the C++ version runs
auto result = vm.call_function<std::string>("MyInternalFunction", 10);
// result == "20"
```

When the VM encounters a `BL` (Branch Local) to an overridden function:
1. Checks `_m_function_overrides` by address
2. If found, invokes the C++ callback instead of jumping to script code
3. Maintains call stack frames via `push_call`/`pop_call`

**Sources:** [include/zenkit/DaedalusVm.hh:502-563](), [src/DaedalusVm.cc:233-251](), [readme.md:199-201]()

### Naked Overrides

For advanced use cases, register a "naked" override that directly manipulates the VM:

```cpp
vm.override_function("MyFunction", [](DaedalusVm& vm) -> DaedalusNakedCall {
    // Manually pop arguments, manipulate state, push return values
    int arg = vm.pop_int();
    vm.push_int(arg * 2);
    return {};
});
```

**Sources:** [include/zenkit/DaedalusVm.hh:572-578]()

## Member Bindings

Member bindings share data between C++ objects and script instances. A C++ class inherits from `DaedalusInstance` and registers its members to corresponding script class members.

### DaedalusInstance Hierarchy

```mermaid
graph TB
    Base["DaedalusInstance<br/>_m_symbol_index<br/>_m_type<br/>data()"]
    
    Opaque["DaedalusOpaqueInstance<br/>_m_storage<br/>Plain memory backing"]
    
    Transient["DaedalusTransientInstance<br/>Virtual getters/setters<br/>No memory backing"]
    
    Custom["Custom Classes<br/>C++ members<br/>register_member()"]
    
    Base --> Opaque
    Base --> Transient
    Base --> Custom
```

### Registration Process

1. Define a C++ class inheriting from `DaedalusInstance`
2. Register the class name to establish type binding
3. Register individual member variables using `register_member`

```cpp
struct MyScriptClass : public DaedalusInstance {
    std::string myStringVar;
    int someIntegers[10];
    float aFloat;
    MyScriptEnum anEnum;
};

// In script:
// CLASS MyScriptClass {
//     VAR STRING myStringVar;
//     VAR INT someIntegers[10];
//     VAR FLOAT aFloat;
//     VAR INT anEnum;
// };

vm.register_member("MyScriptClass.myStringVar", &MyScriptClass::myStringVar);
vm.register_member("MyScriptClass.someIntegers", &MyScriptClass::someIntegers);
vm.register_member("MyScriptClass.aFloat", &MyScriptClass::aFloat);
vm.register_member("MyScriptClass.anEnum", &MyScriptClass::anEnum);
```

The VM validates:
- Member exists in the script class
- Types match (e.g., `std::string` for `VAR STRING`)
- Array dimensions match for array members

**Sources:** [readme.md:130-144](), [readme.md:180-185]()

### Member Access

When script code reads/writes members:
1. VM pushes a reference to the symbol and current instance context
2. `DaedalusSymbol::get_*`/`set_*` methods call `get_member_ptr<T>`
3. This computes the memory address using `_m_member_offset` and `instance->data()`
4. Reads/writes occur directly to C++ member variables

**Sources:** [src/DaedalusScript.cc:412-507](), [include/zenkit/DaedalusScript.hh:273-306]()

### Instance Initialization

Create and initialize instances using `init_instance`:

```cpp
auto myNpc = vm.init_instance<MyScriptClass>("MyNpcInstance");
// VM calls the script initialization function and returns the populated object

// Or allocate without initializing:
auto myNpc = vm.allocate_instance<MyScriptClass>("MyNpcInstance");
// VM only sets up the instance binding, no script function called
```

**Sources:** [include/zenkit/DaedalusVm.hh:174-229](), [include/zenkit/DaedalusVm.hh:241-318]()

## Global Instance Variables

The VM maintains five global instance variables that scripts use to reference game objects:

| Global | Symbol Name | Purpose |
|--------|-------------|---------|
| `_m_self_sym` | `SELF` | Current object context |
| `_m_other_sym` | `OTHER` | Interaction target |
| `_m_victim_sym` | `VICTIM` | Combat target |
| `_m_hero_sym` | `HERO` | Player character |
| `_m_item_sym` | `ITEM` | Current item context |

### Accessing Globals

```cpp
auto oldValue = vm.global_other()->get_instance();
vm.global_other()->set_instance(myNpc);

// Other accessors:
// vm.global_self()
// vm.global_victim()
// vm.global_hero()
// vm.global_item()
```

These symbols are located during VM initialization:

```cpp
_m_self_sym = find_symbol_by_name("SELF");
_m_other_sym = find_symbol_by_name("OTHER");
_m_victim_sym = find_symbol_by_name("VICTIM");
_m_hero_sym = find_symbol_by_name("HERO");
_m_item_sym = find_symbol_by_name("ITEM");
```

**Sources:** [src/DaedalusVm.cc:78-87](), [readme.md:222-232]()

## Error Handling

### Exception Types

The VM throws typed exceptions when C++/Script integration fails:

```mermaid
graph TB
    Base["DaedalusScriptError"]
    
    ExtDef["DaedalusIllegalExternalDefinition"]
    ExtRet["DaedalusIllegalExternalReturnType"]
    ExtParam["DaedalusIllegalExternalParameter"]
    
    MemberReg["DaedalusMemberRegistrationError"]
    InvalidType["DaedalusInvalidRegistrationDataType"]
    
    IllegalAcc["DaedalusIllegalAccess"]
    TypeAcc["DaedalusIllegalTypeAccess"]
    IndexAcc["DaedalusIllegalIndexAccess"]
    ConstAcc["DaedalusIllegalConstAccess"]
    InstAcc["DaedalusIllegalInstanceAccess"]
    NoCtx["DaedalusNoContextError"]
    CtxType["DaedalusIllegalContextType"]
    
    Base --> ExtDef
    ExtDef --> ExtRet
    ExtDef --> ExtParam
    
    Base --> MemberReg
    MemberReg --> InvalidType
    
    Base --> IllegalAcc
    IllegalAcc --> TypeAcc
    IllegalAcc --> IndexAcc
    IllegalAcc --> ConstAcc
    IllegalAcc --> InstAcc
    IllegalAcc --> NoCtx
    IllegalAcc --> CtxType
```

**Sources:** [include/zenkit/DaedalusVm.hh:32-53](), [include/zenkit/DaedalusScript.hh:355-453]()

### Exception Handler

Register a custom exception handler to recover from VM errors:

```cpp
vm.register_exception_handler(
    [](DaedalusVm& vm, 
       DaedalusScriptError const& exc, 
       DaedalusInstruction const& instr) -> DaedalusVmExceptionStrategy {
        
        ZKLOGW("VM", "Exception: %s", exc.what());
        
        return DaedalusVmExceptionStrategy::CONTINUE;  // Try to continue
        // return DaedalusVmExceptionStrategy::RETURN;   // Return from function
        // return DaedalusVmExceptionStrategy::FAIL;     // Re-throw
    }
);
```

The VM includes a lenient handler (`lenient_vm_exception_handler`) that attempts to recover by pushing default values onto the stack.

**Sources:** [src/DaedalusVm.cc:988-1058](), [include/zenkit/DaedalusVm.hh:620-632](), [src/DaedalusVm.cc:428-452]()

### Stack Trace Debugging

When exceptions occur, use `print_stack_trace()` to inspect VM state:

```cpp
vm.print_stack_trace();
// Outputs:
// - Call stack (most recent first)
// - Stack contents (values and references)
// - Global instance variables (HERO, SELF, etc.)
```

**Sources:** [src/DaedalusVm.cc:854-967](), [include/zenkit/DaedalusVm.hh:641]()

---

