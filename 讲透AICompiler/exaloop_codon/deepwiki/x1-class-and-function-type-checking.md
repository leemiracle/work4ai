<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · extra page Class and Function Type Checking · fetched 2026-11-17 -->

# Class and Function Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/error.cpp](codon/compiler/error.cpp)
- [codon/compiler/error.h](codon/compiler/error.h)
- [codon/parser/ast/error.h](codon/parser/ast/error.h)
- [codon/parser/visitors/typecheck/assign.cpp](codon/parser/visitors/typecheck/assign.cpp)
- [codon/parser/visitors/typecheck/class.cpp](codon/parser/visitors/typecheck/class.cpp)
- [codon/parser/visitors/typecheck/collections.cpp](codon/parser/visitors/typecheck/collections.cpp)
- [codon/parser/visitors/typecheck/loops.cpp](codon/parser/visitors/typecheck/loops.cpp)
- [codon/parser/visitors/typecheck/op.cpp](codon/parser/visitors/typecheck/op.cpp)
- [codon/parser/visitors/typecheck/special.cpp](codon/parser/visitors/typecheck/special.cpp)
- [test/parser/typecheck/test_access.codon](test/parser/typecheck/test_access.codon)
- [test/parser/typecheck/test_call.codon](test/parser/typecheck/test_call.codon)
- [test/parser/typecheck/test_class.codon](test/parser/typecheck/test_class.codon)
- [test/parser/typecheck/test_infer.codon](test/parser/typecheck/test_infer.codon)
- [test/parser/typecheck/test_typecheck.codon](test/parser/typecheck/test_typecheck.codon)

</details>



## Purpose and Scope

This page documents how the Codon compiler performs type checking for class and function definitions, including generic type parameters, inheritance hierarchies, method dispatch, and virtual table generation for polymorphic types. The type checking phase validates type annotations, resolves generic parameters, computes method resolution order (MRO), and generates magic methods.

For type checking of expressions and statements (including function and method calls), see [Expression and Statement Type Checking](#4.4.1). For special transformations and compiler intrinsics, see [Special Transformations and Intrinsics](#4.4.3).

## Class Type Checking Overview

Class type checking occurs in the `TypecheckVisitor::visit(ClassStmt*)` method, which processes class definitions in multiple phases:

```mermaid
graph TB
    Start["ClassStmt AST"] --> CheckExtend{"@extend attribute?"}
    CheckExtend -->|No| NewClass["Generate canonical name<br/>Create ClassType/UnionType"]
    CheckExtend -->|Yes| FindExisting["Find existing class<br/>Validate extension allowed"]
    
    NewClass --> AddGenerics["Process generic parameters<br/>Add to type context"]
    FindExisting --> AddGenerics
    
    AddGenerics --> ParseBases["Parse base classes<br/>Compute MRO"]
    ParseBases --> ProcessFields["Collect class fields<br/>Handle class variables"]
    ProcessFields --> NestedClasses["Transform nested classes"]
    NestedClasses --> GenerateMagics["Generate magic methods<br/>__new__, __init__, etc."]
    GenerateMagics --> InheritMethods["Add inherited methods<br/>Mark virtual methods"]
    InheritMethods --> ProcessMethods["Transform class methods<br/>Handle @property, @setter"]
    ProcessMethods --> Generalize["Generalize generic types<br/>Remove from context"]
    Generalize --> Done["ClassStmt typechecked<br/>Added to cache"]
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:22-388]()

### Class Registration and Context Management

When a new class is encountered, the compiler generates a canonical name and creates either a `ClassType` or `UnionType`. The class is added to the type context and made always visible to allow recursive references:

| Step | Action | Context Changes |
|------|--------|-----------------|
| 1. Generate canonical name | `ctx->generateCanonicalName(name, ...)` | Unique identifier created |
| 2. Create ClassType | `std::make_shared<ClassType>(...)` | Type object instantiated |
| 3. Instantiate type var | `instantiateTypeVar(classItem->getType())` | Wraps in type variable |
| 4. Add to context | `ctx->add(name, timedItem)` | Name binding created |
| 5. Add always visible | `ctx->addAlwaysVisible(classItem)` | Available in nested scopes |

**Sources:** [codon/parser/visitors/typecheck/class.cpp:36-62]()

## Generic Type Parameters

Generic parameters are processed before base classes and fields. Each generic becomes either a type generic or a static generic:

```mermaid
graph LR
    Param["Generic Parameter"] --> CheckStatic{"Static generic?"}
    CheckStatic -->|Yes| StaticVar["Create Unbound with staticKind<br/>Add as variable"]
    CheckStatic -->|No| CheckTrait{"TypeTrait?"}
    CheckTrait -->|Yes| TraitVar["Parse trait constraint<br/>Set trait on Link"]
    CheckTrait -->|No| TypeVar["Create Unbound<br/>Add as type"]
    
    StaticVar --> AddToClass["Add to ClassType.generics<br/>with LiteralKind"]
    TraitVar --> AddToClass
    TypeVar --> AddToClass
    
    AddToClass --> Generalize["Generalize at typecheckLevel"]
```

Generic parameters support:
- **Type generics**: `T`, `U`, etc. represented as `LinkType` with `kind=Unbound`
- **Static generics**: `Literal[int]`, `Literal[str]`, `Literal[bool]` for compile-time values
- **Trait constraints**: `CallableTrait[[T], R]`, `TypeTrait[T]` for constrained generics
- **Default types**: Optional default type for generic parameters

**Sources:** [codon/parser/visitors/typecheck/class.cpp:106-143]()

### Generic Parameter Storage

Each generic is stored in `ClassType::generics` as a tuple of `(name, type, id, staticKind)`:

```cpp
// From ClassType representation
struct Generic {
    std::string name;           // Canonical name (e.g., "T1")
    TypePtr type;               // The generic type (Link with Unbound)
    int id;                     // Unique identifier
    LiteralKind staticKind;     // Runtime, Int, Str, or Bool
};
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:139-141]()

## Inheritance and Method Resolution Order

### Static Inheritance

Codon supports static inheritance using the `Static[BaseClass]` syntax, which copies fields and methods from the base class without runtime polymorphism:

```mermaid
graph TB
    ParseBases["parseBaseClasses()"] --> Validate{"Validate inheritance<br/>rules"}
    Validate -->|Tuple inherits Tuple| AllowTuple["Copy fields"]
    Validate -->|Reference inherits Reference| AllowRef["Copy fields & methods"]
    Validate -->|Invalid combination| Error["E(Error::CLASS_NO_INHERIT)"]
    
    AllowTuple --> AddHiddenGenerics["Add hidden generics<br/>from base classes"]
    AllowRef --> AddHiddenGenerics
    
    AddHiddenGenerics --> CopyFields["Copy base class fields<br/>with name deduplication"]
    CopyFields --> ComputeMRO["Compute MRO using C3<br/>linearization algorithm"]
    ComputeMRO --> MarkRTTI{"Dynamic inheritance?"}
    MarkRTTI -->|Yes| SetRTTI["Set rtti=true<br/>Enable vtables"]
    MarkRTTI -->|No| SkipRTTI["Static only"]
    SetRTTI --> Done["MRO computed"]
    SkipRTTI --> Done
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:395-480]()

### MRO Computation

The Method Resolution Order (MRO) is computed using the C3 linearization algorithm via `Cache::mergeC3()`:

| Input | Processing | Output |
|-------|------------|--------|
| Base class list | For each base: `getClass(base)->mro` | Ordered list of types |
| Current class | Insert as first element | Defines method lookup order |
| Merge conflicts | C3 algorithm resolution | Error if no consistent order |

The MRO determines:
1. Method lookup order for overriding
2. Field layout for memory allocation
3. Virtual method table organization

**Sources:** [codon/parser/visitors/typecheck/class.cpp:400-478]()

### Field Inheritance

Fields from base classes are copied with name deduplication:

```cpp
// Pseudo-code from parseBaseClasses
for (auto &field : baseClass->fields) {
    string fieldName = field.name;
    // Deduplicate: if "x" exists, rename to "x#1", "x#2", etc.
    int count = countSameName(args, fieldName);
    if (count > 0)
        fieldName = fmt::format("{}#{}", fieldName, count);
    
    cls->fields.emplace_back(
        fieldName,
        instantiateType(field.type, derivedClass),
        field.baseClass  // Track original class
    );
}
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:441-468]()

## Class Field Processing

### Field Types

Classes contain three types of fields:

```mermaid
graph LR
    Fields["Class Fields"] --> Regular["Regular Fields<br/>x: int = 10"]
    Fields --> ClassVar["Class Variables<br/>cx: ClassVar[str]"]
    Fields --> Static["Static Constants<br/>cx = 15"]
    
    Regular --> Instance["Stored in instances<br/>Each object has own copy"]
    ClassVar --> Shared["Stored globally<br/>Shared across instances"]
    Static --> Global["Module-level global<br/>Shared across instances"]
    
    Instance --> TypeCheck["Must be type-annotated<br/>or auto-deduced"]
    Shared --> GlobalVar["Registered as global<br/>in JIT mode"]
    Global --> GlobalVar
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:177-202]()

### Class Variable Handling

Class variables (marked with `ClassVar` or defined without type annotation at class level) are transformed into module-level globals:

```cpp
// For: class Foo: cx = 15
string varName = fmt::format("{}.{}", canonicalName, fieldName);
auto assign = N<AssignStmt>(N<IdExpr>(varName), fieldDefault, nullptr);
assign->setUpdate();
varStmts.push_back(assign);
cls.classVars[fieldName] = varName;  // Track mapping

// Register as global
auto val = ctx->forceFind(varName);
val->baseName = "";
val->scope = {0};
registerGlobal(val->canonicalName);
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:180-194]()

### Auto-Deduced Members

Classes with `@deduce` attribute automatically deduce member types from the first `__init__` method:

```mermaid
graph TB
    Deduce["@deduce attribute"] --> FindInit["Find first __init__<br/>with self parameter"]
    FindInit --> ExtractMembers["Extract self.x assignments<br/>from method body"]
    ExtractMembers --> CreateGenerics["Create generic T_x<br/>for each member x"]
    CreateGenerics --> AddFields["Add fields:<br/>x: T_x"]
    AddFields --> RemoveInit["Remove 'init' from<br/>magic method list"]
```

Example transformation:
```python
# Input:
@deduce
class Foo:
    def __init__(self):
        self.x = 1
        self.y = "s"

# Transformed to:
class Foo[T_x, T_y]:
    x: T_x
    y: T_y
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:494-518]()

## Method Processing

### Method Collection

Class methods are collected from nested `FunctionStmt` nodes within the class suite:

```mermaid
graph TB
    Suite["ClassStmt suite"] --> GetMethods["getClassMethods()"]
    GetMethods --> Filter{"Statement type?"}
    Filter -->|FunctionStmt| AddMethod["Add to fnStmts"]
    Filter -->|ClassStmt| AddNested["Process nested class"]
    Filter -->|ExprStmt| CheckDoc{"Docstring?"}
    Filter -->|Other| Error["E(Error::CLASS_BAD_ATTR)"]
    
    CheckDoc -->|StringExpr| Ignore["Ignore"]
    CheckDoc -->|Other| Error
    
    AddMethod --> CheckSetter{"@property.setter?"}
    CheckSetter -->|Yes| RenameSetter["Rename to __setter_name"]
    CheckSetter -->|No| KeepName["Keep original name"]
    
    RenameSetter --> Transform["transform(FunctionStmt)"]
    KeepName --> Transform
    AddNested --> Transform
    Transform --> AddToCache["Add to cls.methods"]
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:296-312](), [codon/parser/visitors/typecheck/class.cpp:523-537]()

### Virtual Method Marking

Methods are marked as virtual if they override a method from a base class:

```cpp
// Banned methods cannot be virtual
auto banned = std::set<std::string>{
    "__init__", "__new__", "__raw__",
    "__tuplesize__", "__repr_default__"
};

// Check each method against parent classes
for (const auto &method : cls.methods | std::views::keys) {
    for (size_t mi = 1; mi < cls.mro.size(); mi++) {
        auto baseClass = cls.mro[mi]->name;
        if (in(getClass(baseClass)->methods, method) && 
            !in(banned, method)) {
            cls.virtuals.insert(method);
            // Also mark in parent classes
            getClass(baseClass)->virtuals.insert(method);
        }
    }
}
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:323-340]()

### Property Setters

Property setters use special syntax `@property_name.setter`:

```python
class Foo:
    @property
    def x(self): return self._x
    
    @x.setter
    def x(self, v): self._x = v
```

The setter decorator is transformed by renaming the method to `__setter_x`:

```cpp
// Check for @setter pattern
if (match(decorator, M<DotExpr>(M<IdExpr>(funcName), "setter")) &&
    fp->size() == 2) {
    fp->name = fmt::format("{}{}", FN_SETTER_SUFFIX, funcName);
    decorator = nullptr;  // Remove decorator
}
```

Assignment to `obj.x` becomes a call to `__setter_x(obj, value)`.

**Sources:** [codon/parser/visitors/typecheck/class.cpp:299-305]()

## Magic Method Generation

### Overview

The compiler automatically generates magic methods for classes based on attributes:

```mermaid
graph TB
    ClassStmt["ClassStmt with attributes"] --> CheckMagics{"Attr::ClassMagic?"}
    CheckMagics -->|Yes| GetList["Get magic method list<br/>from attribute"]
    CheckMagics -->|No| NoMagics["No auto-generation"]
    
    GetList --> IterateMagics["For each magic in list"]
    IterateMagics --> Generate["codegenMagic(magic, type, args)"]
    Generate --> Transform["transform(FunctionStmt)"]
    Transform --> AddMethod["Add to class methods"]
    
    Generate -->|"new"| NewMethod["__new__() -> T"]
    Generate -->|"init"| InitMethod["__init__(self, fields...)"]
    Generate -->|"eq/ne/lt/..."| CmpMethod["Comparison methods"]
    Generate -->|"hash"| HashMethod["__hash__() -> int"]
    Generate -->|"getitem"| GetItem["__getitem__(index)"]
    Generate -->|"iter"| Iter["__iter__()"]
    Generate -->|"pickle"| Pickle["Serialization methods"]
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:257-263](), [codon/parser/visitors/typecheck/class.cpp:578-711]()

### Magic Method Catalog

| Magic | Signature | Purpose |
|-------|-----------|---------|
| `new` | `__new__(fields...) -> T` | Construct instance (tuple) or allocate (class) |
| `init` | `__init__(self, fields...)` | Initialize instance fields |
| `raw` | `__raw__(self)` | Get raw pointer to object |
| `hash` | `__hash__(self) -> int` | Compute hash value |
| `eq`, `ne`, `lt`, `le`, `gt`, `ge` | `__op__(self, other: T) -> bool` | Comparison operators |
| `getitem` | `__getitem__(self, index: int)` | Tuple element access |
| `iter` | `__iter__(self)` | Iterate over tuple elements |
| `contains` | `__contains__(self, what) -> bool` | Membership test |
| `len` | `__len__(self) -> int` | Get length |
| `pickle` | `__pickle__(self, dest: Ptr[byte])` | Serialize to bytes |
| `unpickle` | `__unpickle__(src: Ptr[byte]) -> T` | Deserialize from bytes |
| `to_py`, `from_py` | Python interop | Convert to/from PyObject |
| `to_gpu`, `from_gpu` | GPU interop | Transfer to/from GPU memory |

**Sources:** [codon/parser/visitors/typecheck/class.cpp:578-711]()

### Constructor Generation

For reference classes, `__new__` allocates and `__init__` initializes:

```python
# Generated for: class Foo: x: int; y: str
def __new__() -> Foo:
    return __magic__.new(Foo)  # Allocates memory

def __init__(self: Foo, x: int, y: str) -> None:
    self.x = x
    self.y = y
```

For tuples, `__new__` directly constructs the value:

```python
# Generated for: @tuple class Foo: x: int; y: str
def __new__(x: int, y: str) -> Foo:
    return (x, y)  # Internal tuple construction
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:593-612]()

### Comparison Method Generation

All comparison methods delegate to `__magic__.op(self, other)`:

```python
# Generated comparison methods
def __eq__(self: T, obj: T) -> bool:
    return __magic__.eq(self, obj)

def __lt__(self: T, obj: T) -> bool:
    return __magic__.lt(self, obj)
```

The magic methods perform member-wise comparison:

**Sources:** [codon/parser/visitors/typecheck/class.cpp:637-643]()

## Virtual Tables and Polymorphism

### vtable Structure

When classes use dynamic inheritance (non-`Static` base classes), the compiler generates virtual tables for dynamic dispatch:

```mermaid
graph TB
    VirtualMethod["Virtual method identified"] --> GetThunkID["class_get_thunk_id(F, T)"]
    GetThunkID --> AssignID["Assign unique thunk ID"]
    AssignID --> BaseVTable["Add to base class vtable"]
    BaseVTable --> IterateDerived["For each derived class"]
    
    IterateDerived --> GenerateThunk["generateThunkAST(fp, base, derived)"]
    GenerateThunk --> ThunkBody["Create thunk function:<br/>_thunk.BASE.FN.ARGS"]
    ThunkBody --> CastSelf["Cast self from BASE to DERIVED<br/>via class_base_to_derived"]
    CastSelf --> CallMethod["Call actual derived method"]
    CallMethod --> RealizeThunk["Realize thunk function"]
    RealizeThunk --> AddToVTable["Add to derived vtable[key]"]
    
    AddToVTable --> PopulateVTables["class_populate_vtables()"]
    PopulateVTables --> SetRTTI["class_set_rtti_vtable(id, size)"]
    SetRTTI --> SetFns["class_set_rtti_vtable_fn(id, fnID, ptr)"]
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:24-71](), [codon/parser/visitors/typecheck/special.cpp:139-266]()

### Thunk Generation

A thunk is a wrapper function that adjusts the `self` pointer and dispatches to the correct method:

```cpp
// Thunk for: class Base; class Derived(Base)
// When calling base.method() on a Derived instance:

def _thunk.Base.method.Base.int(self: Base, arg: int):
    // Debug call
    __internal__.class_thunk_debug("Base", "method", "Base.int", 
                                   self, arg)
    
    // Cast self from Base to Derived
    derived_self = __internal__.class_base_to_derived(
        self, Base, Derived)
    
    // Call actual Derived.method
    return Derived.method(derived_self, arg)
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:139-197]()

### vtable Population

After all thunks are generated, `class_populate_vtables()` fills the runtime vtables:

```cpp
// Generated AST in generateClassPopulateVTablesAST()
for each realized class:
    if class.vtable.empty(): continue
    
    // Set up vtable structure
    __internal__.class_set_rtti_vtable(
        class.id, thunkIds.size() + 2, class.type)
    
    // Fill each vtable slot
    for (key, function) in class.vtable:
        thunkID = thunkIds[key]
        fnPtr = Function[Args, Ret](function).__raw__()
        __internal__.class_set_rtti_vtable_fn(
            class.id, thunkID, fnPtr, class.type)
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:73-108]()

### Base-to-Derived Distance

For pointer adjustment during casting, the compiler computes field offsets:

```cpp
// class_base_derived_dist(Base, Derived) returns:
// Tuple[<types before Base in Derived>].__elemsize__

// Example: class Derived(Base)
//   Base fields: x: int, y: int
//   Derived adds: z: str before Base fields
// Distance = sizeof(str) = offset to Base fields in Derived
```

This allows the runtime to correctly adjust pointers when casting between base and derived classes.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:110-137]()

## Tuple Type Special Handling

### Tuple Generation

Tuples are handled specially with compile-time size constraints:

```cpp
ClassType* generateTuple(size_t n, bool generateNew) {
    if (n > MAX_TUPLE)  // MAX_TUPLE = 16
        E(Error::CUSTOM, "tuple too large");
    
    string key = fmt::format("{}.{}", TYPE_TUPLE, n);
    auto val = getImport(STDLIB_IMPORT)->ctx->find(key);
    
    if (!val) {
        // Create Tuple type with n generics
        auto t = std::make_shared<ClassType>(ctx->cache, TYPE_TUPLE);
        t->isTuple = true;
        
        // Add generics: T1, T2, ..., Tn
        for (size_t i = 0; i < n; i++) {
            t->generics.emplace_back(
                fmt::format("T{}", i + 1),
                fieldType, linkId, LiteralKind::Runtime);
        }
        val = getImport(STDLIB_IMPORT)->ctx->addType(key, key, t);
    }
    
    // Generate __new__ method if needed
    if (generateNew && !in(ctx->cache->generatedTuples, n)) {
        // Create: def __new__(item1: T1, ..., itemN: TN) -> Tuple[T1,...,TN]
        ctx->cache->generatedTuples.insert(n);
        // ... generate and transform __new__ function
    }
    
    return val->getType()->getClass();
}
```

**Sources:** [codon/parser/visitors/typecheck/class.cpp:731-782]()

### Heterogeneous Tuple Iteration

Heterogeneous tuples cannot be iterated with normal for loops, but special static iteration is supported:

```python
# Heterogeneous tuple: (int, str, float)
t = (1, "s", 3.14)

# Static iteration (unrolled at compile time)
for i in statictuple(t):
    print(i)  # Type of i varies: int, str, float
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:351-357]()

## Nested Classes

### Nested Class Naming

Nested classes have their names qualified with the parent class name:

```cpp
void transformNestedClasses(const ClassStmt *stmt, ...) {
    for (const auto &sp : getClassMethods(stmt->suite)) {
        if (auto cp = cast<ClassStmt>(sp)) {
            auto origName = cp->getName();
            auto parentName = stmt->getName();
            
            // Rename: class A.B instead of just B
            cp->name = fmt::format("{}.{}", parentName, origName);
            
            auto tsp = transform(cp);
            // Process transformed class
            
            // Add short name alias in context
            ctx->add(origName, ctx->forceFind(fullName));
        }
    }
}
```

This ensures nested classes can be referenced as `Outer.Inner` while still allowing short name `Inner` within the outer class scope.

**Sources:** [codon/parser/visitors/typecheck/class.cpp:540-565]()

## Function Type Checking Integration

Function type checking (covered in detail in [Expression and Statement Type Checking](#4.4.1)) integrates with class type checking through:

### Method Realization

Methods are realized with class generics in scope:

```cpp
// When realizing class methods
withClassGenerics(baseClass, [&]() {
    return transform(clean_clone(functionAST));
});
```

This ensures method generic parameters properly reference class generics.

**Sources:** [codon/parser/visitors/typecheck/class.cpp:272-289]()

### Overload Resolution

Method overloads are stored per method name in `cls.methods`:

```cpp
// Storage: map<methodName, list<overload_canonical_names>>
cls.methods[methodName].push_back(methodCanonicalName);

// Lookup during call resolution:
auto overloads = findMethod(classType, methodName);
for (auto &overload : overloads) {
    // Try to unify call with this overload
    if (canUnify(callArgs, overload->args))
        return overload;
}
```

**Sources:** References in method lookup throughout typecheck/

## Named Tuples

Named tuples are synthetic classes generated from `namedtuple()` calls:

```mermaid
graph LR
    Call["namedtuple('Foo', ['x', ('y', int)])"] --> Extract["Extract name and fields"]
    Extract --> CreateGenerics["Create T1, T2, ...<br/>for untyped fields"]
    CreateGenerics --> CreateParams["Create field params:<br/>x: T1, y: int"]
    CreateParams --> GenerateClass["Generate ClassStmt:<br/>@tuple class Foo[T1]"]
    GenerateClass --> InheritTuple["Base: tuple"]
    InheritTuple --> Transform["Transform to add to cache"]
```

Example transformation:
```python
# Input:
Foo = namedtuple('Foo', ['x', ('y', int)])

# Transformed to:
@tuple
class Foo[T1]:
    x: T1
    y: int
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:381-414]()

## Error Handling

### Common Type Checking Errors

| Error Code | Condition | Example |
|------------|-----------|---------|
| `CLASS_ID_NOT_FOUND` | Base class not found | `class Foo(Bar): pass` where `Bar` undefined |
| `CLASS_NO_INHERIT` | Invalid inheritance | Tuple inheriting from reference class |
| `CLASS_TUPLE_INHERIT` | Reference inheriting tuple | `class Foo(Tuple): pass` |
| `CLASS_BAD_MRO` | Inconsistent hierarchy | Diamond inheritance without valid C3 order |
| `CLASS_NO_EXTEND` | Extending forbidden class | `@extend class Tuple: ...` |
| `CLASS_ARG_TWICE` | Duplicate field | `class Foo: x: int; x: str` |
| `CLASS_BAD_ATTR` | Invalid class member | Statement other than def/class/docstring |
| `GENERICS_MISMATCH` | Wrong generic count | `List[int, str]` (List takes 1 generic) |

**Sources:** [codon/compiler/error.h:63-75](), [codon/parser/visitors/typecheck/class.cpp:66-75]()

### Error Context

Type checking errors include full realization context:

```
'float' does not match expected type 'int'
during the realization of Foo[float].method(x: float, y: int)
during the realization of Bar[float]
```

**Sources:** Test files showing error messages

---

**Primary Sources:**
- [codon/parser/visitors/typecheck/class.cpp:1-785]()
- [codon/parser/visitors/typecheck/special.cpp:24-373]()
- [codon/parser/visitors/typecheck/op.cpp:1-200]()
- [codon/parser/visitors/typecheck/assign.cpp:1-507]()
- [codon/compiler/error.h:1-223]()
- [test/parser/typecheck/test_class.codon:1-572]()
- [test/parser/typecheck/test_call.codon:1-480]()
- [test/parser/typecheck/test_infer.codon:1-400]()

---

