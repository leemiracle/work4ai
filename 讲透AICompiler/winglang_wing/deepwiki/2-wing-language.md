<!-- source: DeepWiki mcp.deepwiki.com · repo winglang/wing · page 2 Wing Language · fetched 2026-11-17 -->

# Wing Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [tools/hangar/__snapshots__/invalid.ts.snap](tools/hangar/__snapshots__/invalid.ts.snap)
- [tools/hangar/__snapshots__/test_corpus/sdk_tests/util/env.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/util/env.test.w_test_sim.md)

</details>



Wing Language is a cloud-oriented programming language designed to simplify cloud application development. It provides a unique phase separation model (preflight/inflight) that distinguishes between infrastructure definition and runtime code. This page focuses on the language syntax, type system, and core concepts. For details about the Wing SDK and its cloud abstractions, see [Wing SDK](#3).

## Language Overview

Wing uses a modern, JavaScript-like syntax with strong typing to enable both infrastructure definition and application logic in a single, cohesive language. Files use the `.w` extension, with entry points typically ending in `.main.w` or `.test.w`.

```mermaid
flowchart TD
    subgraph "Wing Language"
        WingFile[".w File"]
        Syntax["Syntax"]
        Types["Type System"]
        
        subgraph "Core Features"
            Classes["Classes & OOP"]
            Functions["Functions"]
            Variables["Variables"]
            ControlFlow["Control Flow"]
            Imports["Bring Statements"]
        end
        
        subgraph "Phase Model"
            Preflight["Preflight Phase\n(Infrastructure Definition)"]
            Inflight["Inflight Phase\n(Runtime Code)"]
        end
        
        WingFile --> Syntax
        Syntax --> Types
        Syntax --> CoreFeatures
        Types --> CoreFeatures
        CoreFeatures --> PhaseModel
    end
    
    subgraph "Compiler"
        Parser["Parser"]
        TypeChecker["Type Checker"]
        PhaseValidator["Phase Validator"]
        CodeGen["Code Generator"]
    end
    
    WingFile --> Parser
    Parser --> TypeChecker
    TypeChecker --> PhaseValidator
    PhaseValidator --> CodeGen
```

Sources: 
- [tools/hangar/__snapshots__/invalid.ts.snap:1-2049]()

## Basic Syntax

Wing's syntax is familiar to developers who have worked with JavaScript, TypeScript, or similar languages, with some unique additions for cloud-specific constructs.

### Variables and Constants

Variables are declared using the `let` keyword, and must include a type annotation or an initial value.

```
let name: str = "Wing";
let count = 5;  // Type inferred as num
```

Variables can be reassigned unless they're in contexts that restrict mutation.

### Comments

Wing supports single-line comments with `//` and multi-line comments with `/* */`.

### Expressions and Operators

Wing supports standard arithmetic, comparison, and logical operators:

- Arithmetic: `+`, `-`, `*`, `/`
- Comparison: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Logical: `&&`, `||`, `!`

String interpolation uses curly braces:

```
let message = "Hello, {name}!";
```

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1002-1007]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1016-1023]()

## Type System

Wing has a strong, static type system that helps catch errors at compile time.

```mermaid
classDiagram
    class "Primitive Types" {
        num
        str
        bool
        nil
        Json
    }
    
    class "Container Types" {
        Array~T~
        Map~K,V~
        Set~T~
        MutArray~T~
        MutMap~K,V~
        MutSet~T~
    }
    
    class "User-Defined Types" {
        Class
        Interface
        Enum
        Struct
    }
    
    class "Function Types" {
        preflight
        inflight
        Parameters
        ReturnType
    }
    
    "Type System" --> "Primitive Types"
    "Type System" --> "Container Types"
    "Type System" --> "User-Defined Types"
    "Type System" --> "Function Types"
```

### Primitive Types

- `num`: Numeric values (e.g., `42`, `3.14`)
- `str`: String values (e.g., `"hello"`)
- `bool`: Boolean values (`true` or `false`)
- `nil`: Represents absence of a value
- `Json`: Represents JSON data

### Optional Types

Any type can be made optional by adding a question mark (`?`):

```
let maybeNumber: num?;
```

### Container Types

Wing provides several container types:

- **Arrays**: Ordered collections of values of the same type
  ```
  let numbers: Array<num> = [1, 2, 3];
  ```

- **Maps**: Key-value collections
  ```
  let scores: Map<str, num> = {"Alice" => 95, "Bob" => 87};
  ```

- **Sets**: Collections of unique values
  ```
  let uniqueNumbers = Set<num>[1, 2, 3];
  ```

- **Mutable variants**: `MutArray`, `MutMap`, and `MutSet` for mutable collections

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1166-1317]()

## Control Flow

### Conditionals

Wing supports standard if-else statements:

```
if condition {
  // code executed when condition is true
} else if anotherCondition {
  // code executed when anotherCondition is true
} else {
  // code executed otherwise
}
```

### Loops

Wing supports `for` loops for iterating over collections:

```
for item in collection {
  // process each item
}
```

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1818-1830]()

## Functions and Methods

Functions are first-class citizens in Wing and can be declared as standalone functions or as methods inside classes.

### Function Declaration

```
let greet = (name: str): str => {
  return "Hello, {name}!";
};
```

### Parameters

Functions can have required parameters, optional parameters (marked with `?`), and variadic parameters:

```
// Required parameter
let add = (a: num, b: num): num => a + b;

// Optional parameter
let greet = (name: str, greeting: str?): str => {
  return "{greeting ?? "Hello"}, {name}!";
};

// Variadic parameters
let sum = (...numbers: Array<num>): num => {
  // Add all numbers
};
```

Optional parameters must come after required parameters, and variadic parameters must be last.

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1838-1932]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1935-1966]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1996-2048]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1969-1993]()

## Classes and Object-Oriented Programming

Wing supports object-oriented programming with classes, inheritance, interfaces, and access modifiers.

```mermaid
flowchart TD
    subgraph "Classes and OOP"
        ClassDef["Class\nDefinition"]
        Constructor["Constructor\n(new method)"]
        Fields["Fields"]
        Methods["Methods"]
        
        Inheritance["Inheritance\n(extends)"]
        Interfaces["Interfaces\n(impl)"]
        
        AccessControl["Access Control\n- public (default)\n- protected\n- private"]
        
        Static["Static Members"]
        Instance["Instance Members"]
        
        PhaseSpecific["Phase-Specific\nMembers\n- preflight\n- inflight"]
    end
    
    ClassDef --> Constructor
    ClassDef --> Fields
    ClassDef --> Methods
    ClassDef --> Inheritance
    ClassDef --> Interfaces
    
    Fields --> AccessControl
    Methods --> AccessControl
    
    Fields --> Static
    Fields --> Instance
    Methods --> Static
    Methods --> Instance
    
    Fields --> PhaseSpecific
    Methods --> PhaseSpecific
```

### Class Declaration

```
class Person {
  name: str;
  age: num;
  
  new(name: str, age: num) {
    this.name = name;
    this.age = age;
  }
  
  greet(): str {
    return "Hello, I'm {this.name}!";
  }
}
```

### Inheritance

Classes can inherit from other classes using the `extends` keyword:

```
class Employee extends Person {
  role: str;
  
  new(name: str, age: num, role: str) {
    super(name, age);
    this.role = role;
  }
}
```

### Access Modifiers

Wing supports three access levels:
- `pub` (public): Accessible from anywhere (default)
- `protected`: Accessible within the class and its subclasses
- `private`: Accessible only within the defining class

### Interfaces

Interfaces define contracts that classes can implement:

```
interface Greeter {
  greet(): str;
}

class FriendlyPerson impl Greeter {
  greet(): str {
    return "Hello, friend!";
  }
}
```

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:724-1081]()
- [tools/hangar/__snapshots__/invalid.ts.snap:16-291]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1325-1407]()

## Preflight and Inflight Phases

A core concept in Wing is the separation between "preflight" and "inflight" phases. This distinction separates infrastructure definition from runtime code.

```mermaid
flowchart LR
    subgraph "Wing Program"
        PreflightCode["Preflight Code\n(Infrastructure Definition)"]
        InflightCode["Inflight Code\n(Runtime Logic)"]
    end
    
    subgraph "Compilation Process"
        Parser["Parser"]
        TypeChecker["Type Checker"]
        PhaseChecker["Phase Checker"]
        CodeGen["Code Generator"]
    end
    
    subgraph "Deployment"
        InfrastructureAsCode["Infrastructure as Code\n(Terraform, etc.)"]
        RuntimeCode["Runtime Code\n(JavaScript Functions)"]
    end
    
    PreflightCode --> Parser
    InflightCode --> Parser
    Parser --> TypeChecker --> PhaseChecker --> CodeGen
    CodeGen --> InfrastructureAsCode
    CodeGen --> RuntimeCode
```

### Preflight Phase

The preflight phase runs at compile time and defines infrastructure. Code in this phase:
- Creates and configures cloud resources
- Sets up connections between resources
- Establishes permissions and security

### Inflight Phase

The inflight phase runs at runtime in the cloud. Code in this phase:
- Handles events and requests
- Processes data
- Interacts with cloud resources

### Phase Qualification

Functions and methods can be explicitly qualified with their phase:

```
// Preflight function (default)
let preflightFunction = (): num => 42;

// Inflight function (runs at runtime)
let inflightFunction = inflight (): num => 42;

class MyClass {
  // Preflight method
  preflightMethod(): void {
    // Infrastructure definition
  }
  
  // Inflight method
  inflight inflightMethod(): void {
    // Runtime code
  }
}
```

### Phase Crossover

Wing provides mechanisms to access preflight-defined resources from inflight code:

```
// Preflight (compile-time)
let bucket = new cloud.Bucket();

// Inflight (runtime)
let handler = inflight () => {
  // Access the bucket defined in preflight
  bucket.put("key", "value");
};
```

The compiler enforces phase separation rules to prevent invalid phase crossover.

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1639-1750]()
- [tools/hangar/__snapshots__/invalid.ts.snap:677-693]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1083-1109]()

## Modules and Imports

Wing uses a module system with the `bring` statement to import code from other files and libraries.

### Basic Imports

```
// Import from the standard library (automatically available)
bring cloud;

// Import from a specific location
bring "./path/to/module.w" as myModule;

// Import from a trusted library
bring "@winglibs/regex";
```

### Module Files vs. Entry Points

Wing distinguishes between module files (which can only contain declarations) and entry point files (which can contain top-level statements):

- Module files: Normal `.w` files
- Entry point files: Files ending with `.main.w` or `.test.w`

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:422-467]()
- [tools/hangar/__snapshots__/invalid.ts.snap:470-497]()
- [tools/hangar/__snapshots__/invalid.ts.snap:500-517]()
- [tools/hangar/__snapshots__/invalid.ts.snap:520-543]()
- [tools/hangar/__snapshots__/invalid.ts.snap:546-578]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1784-1813]()

## Additional Language Features

### Enumerations

Wing supports enumerations for defining a set of named constants:

```
enum Color {
  RED,
  GREEN,
  BLUE
}

let color = Color.RED;
```

### Structs

Structs are for simple data structures without methods:

```
struct Point {
  x: num;
  y: num;
}

let p = Point { x: 10, y: 20 };
```

### Error Handling

Wing uses exceptions for error handling:

```
try {
  // Code that might fail
} catch e {
  // Handle error
}
```

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1499-1523]()

## Conclusion

Wing Language combines familiar programming patterns with cloud-specific constructs to provide a powerful and expressive environment for cloud application development. The preflight/inflight phase separation forms the core of Wing's approach to cloud programming, enabling developers to define both infrastructure and runtime behavior in a single, cohesive codebase.

For more detailed information on the preflight and inflight concepts, see [Preflight and Inflight](#2.1). For a complete language reference, see [Language Reference](#2.3).

---

