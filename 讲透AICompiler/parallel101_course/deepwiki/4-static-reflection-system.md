<!-- source: DeepWiki mcp.deepwiki.com · repo parallel101/course · page 4 Static Reflection System · fetched 2026-11-17 -->

# Static Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/neoreflect/CMakeLists.txt](slides/neoreflect/CMakeLists.txt)
- [slides/neoreflect/main.cpp](slides/neoreflect/main.cpp)
- [slides/neoreflect/offset.cpp](slides/neoreflect/offset.cpp)
- [slides/neoreflect/oldmain.cpp](slides/neoreflect/oldmain.cpp)
- [slides/neoreflect/reflect.hpp](slides/neoreflect/reflect.hpp)
- [slides/neoreflect/static_str.cpp](slides/neoreflect/static_str.cpp)
- [slides/reflect/CMakeLists.txt](slides/reflect/CMakeLists.txt)
- [slides/reflect/example_complex.cpp](slides/reflect/example_complex.cpp)
- [slides/reflect/example_jsoncpp.cpp](slides/reflect/example_jsoncpp.cpp)
- [slides/reflect/example_pybind.cpp](slides/reflect/example_pybind.cpp)
- [slides/reflect/foreachgen.py](slides/reflect/foreachgen.py)
- [slides/reflect/reflect.hpp](slides/reflect/reflect.hpp)
- [slides/reflect/reflect_json.hpp](slides/reflect/reflect_json.hpp)

</details>



## Purpose and Scope

The Static Reflection System is a compile-time reflection mechanism implemented in C++14 that enables introspection of class/struct members without requiring runtime type information (RTTI). It provides the ability to iterate over class members, access them by name, determine their types, and leverage this information for serialization purposes.

For information about JSON serialization built on top of this system, see [JSON Serialization](#4.2).

Sources: [slides/reflect/reflect.hpp:1-376]()

## Overview

The Static Reflection System allows developers to add reflection capabilities to any class or struct through simple macro declarations. Once enabled, the system provides compile-time introspection that can be used for serialization, validation, debugging, and other meta-programming tasks.

```mermaid
flowchart TD
    subgraph "Static Reflection System"
        direction TB
        ReflectMacros["Reflection Macros<br>REFLECT, REFLECT_TYPE, REFLECT_TYPE_TEMPLATED"]
        ReflectTrait["reflect::reflect_trait<T>"]
        ForEachMember["reflect::foreach_member()"]
        MemberAccess["Member Access Functions<br>get_member, try_get_member"]
        MemberDetection["Member Detection<br>has_member, is_member_kind"]
    end

    subgraph "Applications"
        direction TB
        JSONSerialization["JSON Serialization"]
        Validation["Validation"]
        Debugging["Debugging"]
        CustomMeta["Custom Metaprogramming"]
    end

    ReflectMacros --> ReflectTrait
    ReflectTrait --> ForEachMember
    ReflectTrait --> MemberAccess
    ReflectTrait --> MemberDetection

    ForEachMember --> JSONSerialization
    MemberAccess --> Validation
    MemberDetection --> Debugging
    ForEachMember --> CustomMeta
```

Sources: [slides/reflect/reflect.hpp:9-15](), [slides/reflect/reflect.hpp:112-115](), [slides/reflect/reflect.hpp:80-89](), [slides/reflect/reflect.hpp:94-103]()

## Core Components

### Registration Macros

The system provides three primary macros for registering types with the reflection system:

1. **REFLECT** - Used inside class/struct definition
2. **REFLECT_TYPE** - Used outside class/struct definition 
3. **REFLECT_TYPE_TEMPLATED** - Used for template classes outside their definition

```mermaid
classDiagram
    class "User Code" {
        +struct Student
        +name: string
        +age: int
        +REFLECT(name, age)
    }
    
    class "reflect::reflect_trait~Student~" {
        +has_member(): bool
        +foreach_member_ptr(Func)
    }
    
    class "reflect" {
        +foreach_member()
        +get_member()
        +has_member()
        +is_member_kind()
    }
    
    "User Code" --> "reflect::reflect_trait~Student~" : Generates
    "reflect::reflect_trait~Student~" --> "reflect" : Enables
```

Sources: [slides/reflect/reflect.hpp:80-103](), [slides/reflect/reflect.hpp:111-115](), [slides/reflect/example_complex.cpp:10-43]()

### Member Kind Detection

The system can detect different types of members through template specialization:

| Member Kind | Description |
|-------------|-------------|
| `member_variable` | Regular member variables |
| `member_function` | Member functions (including const, &, &&) |
| `static_variable` | Static class variables |
| `static_function` | Static class functions |

Sources: [slides/reflect/reflect.hpp:117-208]()

### Member Access Functions

The system provides several functions to access and query members:

| Function | Purpose |
|----------|---------|
| `foreach_member()` | Iterates over each member, applying a callback |
| `get_member()` | Gets a member by name and type |
| `try_get_member()` | Tries to get a member by name and type (returns nullptr on failure) |
| `has_member()` | Checks if a class has a specific member |
| `is_member_kind()` | Checks if a member is of a specific kind |

Sources: [slides/reflect/reflect.hpp:228-284]()

## Registration Process

The reflection system operates by registering types and their members during compilation using macros.

```mermaid
sequenceDiagram
    participant UserCode as "User Code"
    participant Macros as "Reflection Macros"
    participant Traits as "reflect_trait<T>"
    participant ReflectionAPI as "Reflection API"
    
    UserCode->>Macros: REFLECT(field1, field2, ...)
    Note over Macros: Processes member list
    Macros->>Traits: Generates specialized template
    Note over Traits: Implements foreach_member_ptr
    UserCode->>ReflectionAPI: foreach_member(obj, callback)
    ReflectionAPI->>Traits: Calls trait implementation
    Traits->>ReflectionAPI: Iterates and applies callback
    ReflectionAPI-->>UserCode: Returns result
```

**Example Registration:**

For in-class registration:
```cpp
struct Address {
    std::string country;
    std::string province;
    std::string city;
    
    REFLECT(country, province, city);
};
```

For external registration:
```cpp
struct Student {
    std::string name;
    int age;
};
REFLECT_TYPE(Student, name, age);
```

For templated classes:
```cpp
template <class T, class N>
struct Baby {
    N name;
    T hungry;
};
REFLECT_TYPE_TEMPLATED(((Baby<T, N>), class T, class N), name, hungry);
```

Sources: [slides/reflect/example_complex.cpp:10-43](), [slides/reflect/reflect.hpp:80-103]()

## Usage Patterns

### Basic Member Iteration

The most common usage pattern is to iterate over all members of an object:

```cpp
Student student = {...};
reflect::foreach_member(student, [](const char* name, auto& value) {
    std::cout << name << ": " << value << std::endl;
});
```

### Accessing Members by Name

Members can be accessed by name at runtime:

```cpp
Student student = {...};
auto& name = reflect::get_member<std::string>(student, "name");
auto* age = reflect::try_get_member<int>(student, "age");
```

### Member Type and Existence Checks

The system provides utilities to check member existence and types:

```cpp
bool has_name = reflect::has_member<Student>("name");
bool is_string = reflect::is_member_type<Student, std::string>("name");
```

Sources: [slides/reflect/example_complex.cpp:73-115](), [slides/reflect/reflect.hpp:244-273]()

## Implementation Details

### Preprocessor Magic

The system uses preprocessor metaprogramming to handle variadic arguments and generate code for different numbers of members. This is implemented through a series of macros:

1. `REFLECT__PP_FOREACH_N` macros (generated by `foreachgen.py`)
2. `REFLECT__PP_NARGS` to count variadic arguments
3. Helper macros for template expansion

Sources: [slides/reflect/reflect.hpp:12-53](), [slides/reflect/foreachgen.py:1-20]()

### Type Traits

The core of the system is the `reflect_trait` template specialization:

```cpp
template <class T>
struct reflect_trait {
    static constexpr bool has_member() {
        return reflect::_has_member_test<T>(0);
    }

    template <class Func>
    static constexpr void foreach_member_ptr(Func &&func) {
        T::template foreach_member_ptr<T>(func);
    }
};
```

The macros generate specializations of this trait for each reflected type.

Sources: [slides/reflect/reflect.hpp:55-75]()

## Integration with JSON Serialization

The reflection system integrates with JSON serialization through the `reflect_json` namespace, enabling automatic conversion between C++ objects and JSON:

```mermaid
flowchart LR
    subgraph "C++ Objects"
        CPPObj["C++ Object"]
    end
    
    subgraph "Reflection System"
        ForEach["reflect::foreach_member()"]
    end
    
    subgraph "JSON Serialization"
        ObjToJson["objToJson()"]
        JsonToObj["jsonToObj()"]
        Serialize["serialize()"]
        Deserialize["deserialize()"]
    end
    
    subgraph "JSON Objects"
        JsonValue["Json::Value"]
        JsonString["JSON String"]
    end
    
    CPPObj --> ForEach
    ForEach --> ObjToJson
    ObjToJson --> JsonValue
    JsonValue --> JsonToString["jsonToStr()"]
    JsonToString --> JsonString
    
    JsonString --> StrToJson["strToJson()"]
    StrToJson --> JsonValue
    JsonValue --> JsonToObj
    JsonToObj --> ForEach
    ForEach --> CPPObj
    
    CPPObj --> Serialize --> JsonString
    JsonString --> Deserialize --> CPPObj
```

The JSON serialization uses the reflection system to:
1. Iterate over object members
2. Convert each member to a JSON value 
3. Construct a complete JSON representation
4. Perform the reverse process for deserialization

Sources: [slides/reflect/reflect_json.hpp:1-123](), [slides/reflect/example_jsoncpp.cpp:1-63]()

## Special Cases and Extensions

### Container Support

The JSON serialization component adds special support for containers through template specializations:

- `std::vector<T>` - Converted to JSON arrays
- `std::map<K, V>` - Converted to JSON objects

Sources: [slides/reflect/reflect_json.hpp:72-111]()

### Custom Type Handling

Special traits can be added for custom types by specializing the `special_traits` template:

```cpp
template <class T>
struct special_traits {
    static constexpr bool value = false;
};
```

Sources: [slides/reflect/reflect_json.hpp:28-41]()

## CMake Integration

The reflection system can be easily integrated into CMake projects:

```cmake
add_executable(my_app main.cpp)
# For JSON serialization support:
target_link_libraries(my_app PRIVATE jsoncpp)
```

Sources: [slides/reflect/CMakeLists.txt:1-21]()

## Example Use Cases

### Basic Reflection

```cpp
struct Student {
    std::string name;
    int age;
    
    REFLECT(name, age);
};

Student student = {...};
reflect::foreach_member(student, [](const char* name, auto& value) {
    std::cout << name << ": " << value << std::endl;
});
```

### JSON Serialization

```cpp
struct Address {
    std::string country;
    std::string city;
    
    REFLECT(country, city);
};

struct Student {
    std::string name;
    int age;
    Address address;
    
    REFLECT(name, age, address);
};

Student student = {...};
std::string json = reflect_json::serialize(student);
Student deserialized = reflect_json::deserialize<Student>(json);
```

Sources: [slides/reflect/example_jsoncpp.cpp:1-63](), [slides/reflect/example_complex.cpp:1-118]()

## Limitations

1. **C++14 Requirement**: The system requires C++14 or later.
2. **Macro-Based Registration**: Reflection capabilities require explicit registration through macros.
3. **No Anonymous Structs**: Cannot reflect anonymous structs or unions.
4. **Limited Function Reflection**: While member functions can be reflected, calling them through reflection is more limited.

Sources: [slides/reflect/reflect.hpp:1-9](), [slides/reflect/CMakeLists.txt:3]()

---

