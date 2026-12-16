<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · extra page Special Transformations and Intrinsics · fetched 2026-11-17 -->

# Special Transformations and Intrinsics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/compiler/error.cpp](codon/compiler/error.cpp)
- [codon/compiler/error.h](codon/compiler/error.h)
- [codon/parser/ast/error.h](codon/parser/ast/error.h)
- [codon/parser/visitors/typecheck/special.cpp](codon/parser/visitors/typecheck/special.cpp)
- [test/parser/typecheck/test_access.codon](test/parser/typecheck/test_access.codon)
- [test/parser/typecheck/test_call.codon](test/parser/typecheck/test_call.codon)
- [test/parser/typecheck/test_class.codon](test/parser/typecheck/test_class.codon)
- [test/parser/typecheck/test_infer.codon](test/parser/typecheck/test_infer.codon)
- [test/parser/typecheck/test_typecheck.codon](test/parser/typecheck/test_typecheck.codon)

</details>



## Purpose and Scope

This document describes special AST transformations and compiler intrinsics handled during type checking. These transformations enable advanced features like static type introspection, vtable generation for polymorphism, and compile-time evaluation of built-in functions. The transformations occur in the `TypecheckVisitor` and generate specialized ASTs or evaluate expressions statically.

For general type checking of expressions and statements, see [Expression and Statement Type Checking](#4.4.1). For class and function type checking, see [Class and Function Type Checking](#4.4.2).

## System Overview

```mermaid
graph TB
    subgraph "TypecheckVisitor Entry Points"
        TC["TypecheckVisitor"]
        PrepVT["prepareVTables()"]
        GenSpec["generateSpecialAst()"]
        TransBuiltin["transform*() methods"]
    end
    
    subgraph "VTable & Polymorphism"
        GenThunk["generateThunkAST()"]
        GenThunkID["generateGetThunkIDAst()"]
        PopVT["generateClassPopulateVTablesAST()"]
        BaseDist["generateBaseDerivedDistAST()"]
    end
    
    subgraph "Type Introspection"
        IsInstance["transformIsInstance()"]
        HasAttr["transformHasAttr()"]
        TypeFn["transformTypeFn()"]
        StaticLen["transformStaticLen()"]
        HasRTTI["transformHasRttiFn()"]
    end
    
    subgraph "Special Constructors"
        NamedTuple["transformNamedTuple()"]
        Partial["transformFunctoolsPartial()"]
        Ptr["transformPtr()"]
        Array["transformArray()"]
    end
    
    subgraph "Inheritance Helpers"
        Super["transformSuper()"]
        SuperF["transformSuperF()"]
    end
    
    subgraph "Union Operations"
        UnionNew["generateUnionNewAST()"]
        UnionTag["generateUnionTagAST()"]
    end
    
    subgraph "Static Operations"
        Realized["transformRealizedFn()"]
        StaticPrint["transformStaticPrintFn()"]
        FnCanCall["transformStaticFnCanCall()"]
        FnArgType["transformStaticFnArgGetType()"]
    end
    
    subgraph "Generated AST"
        FnCallInt["generateFunctionCallInternalAST()"]
        NamedKeys["generateNamedKeysAST()"]
        TupleMul["generateTupleMulAST()"]
    end
    
    TC --> PrepVT
    TC --> GenSpec
    TC --> TransBuiltin
    
    PrepVT --> GenThunk
    PrepVT --> GenThunkID
    PrepVT --> PopVT
    PrepVT --> BaseDist
    
    GenSpec --> FnCallInt
    GenSpec --> UnionNew
    GenSpec --> UnionTag
    GenSpec --> NamedKeys
    GenSpec --> TupleMul
    
    TransBuiltin --> IsInstance
    TransBuiltin --> HasAttr
    TransBuiltin --> TypeFn
    TransBuiltin --> StaticLen
    TransBuiltin --> NamedTuple
    TransBuiltin --> Partial
    TransBuiltin --> Ptr
    TransBuiltin --> Array
    TransBuiltin --> Super
    TransBuiltin --> SuperF
    TransBuiltin --> Realized
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:1-1161]()

## VTable Generation and Polymorphism

### Overview

VTable generation enables dynamic dispatch for polymorphic class hierarchies. When a derived class overrides methods from a base class, the compiler generates thunks that handle type conversions between base and derived types.

```mermaid
graph TB
    subgraph "VTable Preparation Flow"
        Start["prepareVTables()"]
        GetThunkID["class_get_thunk_id()"]
        PopVTables["class_populate_vtables()"]
        BaseDist["class_base_derived_dist()"]
    end
    
    subgraph "Per-Function Processing"
        GenThunkID["generateGetThunkIDAst()"]
        GenThunk["generateThunkAST()"]
        ThunkCache["ctx->cache->thunkIds"]
    end
    
    subgraph "Runtime Setup"
        SetRTTI["__internal__.class_set_rtti_vtable()"]
        SetVTFn["__internal__.class_set_rtti_vtable_fn()"]
    end
    
    Start --> GetThunkID
    Start --> PopVTables
    Start --> BaseDist
    
    GetThunkID --> GenThunkID
    GenThunkID --> GenThunk
    GenThunkID --> ThunkCache
    GenThunk --> ThunkCache
    
    PopVTables --> SetRTTI
    PopVTables --> SetVTFn
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:28-71]()

### Thunk Generation

Thunks are adapter functions that convert a base class pointer to a derived class pointer and call the appropriate overridden method.

**Thunk Structure:**
```
def _thunk.<BASE>.<FN>.<ARGS>(self, <ARGS...>):
    return <FN>(
        __internal__.class_base_to_derived(self, <BASE>, <DERIVED>),
        <ARGS...>)
```

The thunk generation process:

1. **Identify virtual methods** - Methods that can be overridden in derived classes
2. **Create unique thunk ID** - Stored in `ctx->cache->thunkIds` using signature `(baseCls, fnSig)`
3. **Generate thunk for each derived class** - Creates adapter for each class in the MRO
4. **Store in vtable** - Each class realization maintains `vtable` mapping thunk keys to functions

**Implementation Details:**

| Function | Purpose | Key Operations |
|----------|---------|---------------|
| `prepareVTables()` | Main entry point | Iterates all functions, realizes special vtable functions |
| `generateGetThunkIDAst()` | Generate thunk ID getter | Creates thunks for all derived classes, returns unique ID |
| `generateThunkAST()` | Create individual thunk | Generates adapter function with base-to-derived conversion |
| `generateClassPopulateVTablesAST()` | Populate runtime vtables | Generates calls to `class_set_rtti_vtable_fn` |
| `generateBaseDerivedDistAST()` | Calculate offset | Returns byte offset from base to derived class fields |

**Sources:** [codon/parser/visitors/typecheck/special.cpp:139-266]()

### Example Usage

From test file showing polymorphism with vtables:

```python
class A:
    def foo(self, a: int): return (f'A({self.a})', a)
    
class B(A):
    def foo(self, a): return (f'B({self.a},{self.b})', a + self.b)

def foo(i: A):  # polymorphic call
    x = i.foo(1)
    print(*x)

l = [A(1), B(2,3)]
for i in l: foo(i)  # vtable dispatch occurs here
```

**Sources:** [test/parser/typecheck/test_call.codon:793-821]()

## Type Introspection Functions

### isinstance() Transformation

The `isinstance()` function is evaluated at compile time, returning a static boolean expression.

**Special Cases:**

| Check | Meaning | Example |
|-------|---------|---------|
| `isinstance(obj, ByVal)` | Is tuple type? | `isinstance((1,2), ByVal)` → `True` |
| `isinstance(obj, ByRef)` | Is reference type? | `isinstance([1], ByRef)` → `True` |
| `isinstance(obj, Union)` | Is union type? | `isinstance(x, Union)` where `x: Union[int,str]` |
| `isinstance(obj, (T1, T2, ...))` | Check multiple types | `isinstance(x, (int, float))` |

**Union Type Handling:**

For union types, `isinstance` generates a runtime tag check:
```python
# isinstance(u, int) where u: Union[int, str]
# Transforms to:
__internal__.union_get_tag(u) == 0  # if int is at index 0
```

**Implementation Flow:**

```mermaid
graph TB
    IsInst["transformIsInstance()"]
    
    subgraph "Static Evaluation Path"
        CheckType["Check target type"]
        EvalByVal["ByVal/ByRef check?"]
        EvalUnion["Union type check?"]
        EvalStatic["Static type match?"]
    end
    
    subgraph "Dynamic Path"
        GenTag["Generate union tag check"]
        GenMRO["Check MRO for inheritance"]
    end
    
    subgraph "Result"
        BoolTrue["N<BoolExpr>(true)"]
        BoolFalse["N<BoolExpr>(false)"]
        TagCheck["N<BinaryExpr>(tag == id)"]
    end
    
    IsInst --> CheckType
    CheckType --> EvalByVal
    CheckType --> EvalUnion
    CheckType --> EvalStatic
    
    EvalByVal --> BoolTrue
    EvalByVal --> BoolFalse
    EvalUnion --> GenTag
    GenTag --> TagCheck
    EvalStatic --> GenMRO
    GenMRO --> BoolTrue
    GenMRO --> BoolFalse
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:572-649]()

### hasattr() Transformation

The `hasattr()` function checks for attribute or method existence at compile time, with optional argument type checking.

**Extended Syntax:**
```python
hasattr(obj, "method")                    # Basic attribute check
hasattr(obj, "method", int)               # Check method with specific arg type
hasattr(obj, "method", int, key=str)      # Check with named arguments
```

**For Union Types:**

```python
# hasattr generates disjunction over all union members
hasattr(u, "method")  # where u: Union[int, str]
# Transforms to:
isinstance(u, int) and hasattr(int, "method") or 
isinstance(u, str) and hasattr(str, "method")
```

**For NamedTuple:**

The check looks up field names in `ctx->cache->generatedTupleNames`:
```python
NT = namedtuple("NT", ["a", "b"])
hasattr(NT, "a")  # → True (compile-time)
hasattr(NT, "c")  # → False (compile-time)
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:679-736]()

### staticlen() Transformation

Returns the compile-time length of tuple types or static strings.

```python
static.len((1, 2, 3))     # → 3
static.len("hello")       # → 5
static.len(Union[int,str]) # → 2 (number of union members)
```

**Supported Types:**

| Type | Result |
|------|--------|
| Tuple types | Number of elements |
| Static strings | String length |
| Union types | Number of union members |

**Sources:** [codon/parser/visitors/typecheck/special.cpp:651-674]()

### type() Function

The `type()` function returns a type identifier that can be used in type contexts.

```python
a = 5
T = type(a)              # T is 'int' type
l: List[type(a)] = []    # List[int]
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:809-819]()

## Special Constructor Transformations

### namedtuple() Constructor

Transforms `namedtuple()` calls into tuple class definitions with named fields.

**Syntax:**
```python
namedtuple("Name", ["field1", ("field2", Type)])
```

**Transformation:**

```mermaid
graph LR
    Input["namedtuple('NT', ['a', ('b', int)])"]
    Parse["Extract name and fields"]
    GenClass["@tuple class NT:<br/>  a: T1<br/>  b: int"]
    Realize["Transform and realize"]
    Output["Type identifier: NT"]
    
    Input --> Parse
    Parse --> GenClass
    GenClass --> Realize
    Realize --> Output
```

**Generated Class Structure:**

```python
# namedtuple("NT", ["a", ("b", int)])
# Generates:
@tuple
class NT[T1]:
    a: T1
    b: int
```

**Named Keys Access:**

The generated tuple names are stored in `ctx->cache->generatedTupleNames` and accessed via `__internal__.namedkeys()`.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:375-414](), [codon/parser/visitors/typecheck/special.cpp:320-329]()

### partial() Constructor

Transforms `functools.partial()` calls into partial function applications.

**Syntax:**
```python
partial(func, arg1, kwarg1=val1)
```

**Transformation:**

```python
# partial(foo, 1, a=2)
# Transforms to:
foo(1, a=2, ...)  # Ellipsis marks partial application
```

The ellipsis `...` indicates unfilled arguments, creating a new function type that captures provided arguments.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:416-425]()

### __ptr__() Intrinsic

Creates a pointer to a variable. Validates that the target is a valid lvalue.

**Validation Rules:**

1. Target must be an identifier or tuple field access
2. For tuple fields, all intermediate types must be tuples (records)
3. Final target must be a variable binding

**Valid Examples:**
```python
v = 5
p = __ptr__(v)              # Ptr[int]

@tuple
class A:
    n: int
x = A(1)
p = __ptr__(x.n)           # Ptr[int]
```

**Invalid Examples:**
```python
__ptr__(1)                  # Error: not a variable
__ptr__(foo().x)           # Error: not a variable

class B:                    # Reference type
    a: A                    # Tuple type inside
@tuple
class C:
    b: B
x = C(B(A(1)))
__ptr__(x.b.a.n)           # Error: b is reference type
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:529-559]()

### __array__() Intrinsic

Creates a stack-allocated array using LLVM's `alloca` instruction.

```python
a = __array__[int](10)  # Array[int] with 10 elements
a[0] = 5
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:562-570]()

## Inheritance Helpers

### super() Transformation

Transforms `super()` calls to access parent class methods or cast to parent type.

**For Reference Types:**

```python
class A:
    def foo(self): return 'A'
class B(A):
    def foo(self): return super().foo()  # Call parent method

# Transforms to:
__internal__.class_super(self, A)
```

**For Tuple Types:**

```python
@tuple
class A:
    a: int
@tuple
class B(A):
    b: int
    def get_base(self):
        return super()  # Get base tuple

# Transforms to:
tuple(self.a)  # Reconstruct base tuple from fields
```

**MRO Handling:**

For dynamic inheritance, `super()` uses the Method Resolution Order (MRO) to find the next class:

```mermaid
graph TB
    Super["super() call"]
    CheckMRO["Check cls.mro"]
    Static["Static parent?"]
    Dynamic["Dynamic MRO"]
    
    subgraph "Static Path"
        GetFirst["Get first inherited class"]
        CastTuple["Tuple: reconstruct"]
        CastRef["Reference: class_super()"]
    end
    
    subgraph "Dynamic Path"
        GetNext["Get next in MRO"]
        GenCast["Generate cast"]
    end
    
    Super --> CheckMRO
    CheckMRO --> Static
    CheckMRO --> Dynamic
    
    Static --> GetFirst
    GetFirst --> CastTuple
    GetFirst --> CastRef
    
    Dynamic --> GetNext
    GetNext --> GenCast
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:476-525]()

### superf() Transformation

The `superf()` function calls the previous matching overload of the current function.

**Use Case:**
```python
class Foo:
    def foo(a):
        print('foo-1', a)
    def foo(a: int):
        superf(a)        # Call previous foo
        print('foo-2', a)
    def foo(a: str):
        superf(a)        # Call previous int overload
        print('foo-3', a)
```

**Resolution:**

1. Find current function in overload list
2. Collect all previous overloads (excluding dispatch functions)
3. Find best matching overload for given arguments
4. Generate call to that overload

**Sources:** [codon/parser/visitors/typecheck/special.cpp:437-471]()

## Union Type Operations

### Union.__new__() Generation

Creates new union values by wrapping a value with its type tag.

**Generated AST:**
```python
# Union.__new__(value)
# Generates:
__internal__.new_union(value, UnionType)
```

The runtime function `new_union` allocates a union object and sets the appropriate tag based on the value's type.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:295-303]()

### Union Tag Access

Retrieves the value from a union given a static tag index.

**Generated AST:**
```python
# __internal__.get_union_tag[N](union_value)
# Generates:
__internal__.union_get_data(union_value, UnionTypes[N])
```

This performs a runtime check and extracts the value if the tag matches.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:305-318]()

## Static Analysis Functions

### static.realized()

Returns a fully realized (monomorphized) type identifier for a generic function.

```python
def foo[T](x: T): return x

# Get realized version with specific types
fn = static.realized(foo, (int,))  # Returns identifier for foo[int]
```

**Process:**

1. Extract function type
2. Unify with provided argument tuple types
3. Realize (instantiate) the function
4. Return type identifier

**Sources:** [codon/parser/visitors/typecheck/special.cpp:822-846]()

### static.has_rtti()

Returns whether a type has Runtime Type Information (RTTI) enabled.

```python
static.has_rtti(List[int])  # → True (reference types have RTTI)
static.has_rtti((int, int)) # → False (tuples don't have RTTI)
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:860-868]()

### internal.static Function Introspection

These intrinsics enable reflection on function signatures:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `fn_can_call(fn, args, kwargs)` | Check if function callable with types | `bool` |
| `fn_arg_has_type(fn, index)` | Check if argument at index has type | `bool` |
| `fn_arg_get_type(fn, index)` | Get type of argument at index | `type` |
| `fn_args(fn)` | Get tuple of argument names | `Tuple[str,...]` |
| `fn_has_default(fn, name)` | Check if argument has default | `bool` |

**Example Usage:**
```python
def foo(x: int, y: str = "hi"): pass

internal.static.fn_can_call(foo, (int, str), ())     # → True
internal.static.fn_arg_has_type(foo, 0)               # → True
internal.static.fn_arg_get_type(foo, 0)               # → int
internal.static.fn_args(foo)                          # → ("x", "y")
internal.static.fn_has_default(foo, "y")              # → True
```

**Sources:** [codon/parser/visitors/typecheck/special.cpp:871-958]()

## Dynamic AST Generation

### Function.__call_internal__

Generates LLVM IR for calling function pointers stored in `Function` objects.

**Generated LLVM Pattern:**
```llvm
%0 = extractvalue {tuple_type} %args, 0
%1 = extractvalue {tuple_type} %args, 1
...
%N = call {return_type} %self({arg_types})
ret {return_type} %N
```

This enables dynamic function dispatch through function objects.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:268-293]()

### Tuple Multiplication

Generates AST for tuple repetition: `tuple * N`.

```python
# (1, 2) * 3
# Generates:
(1, 2, 1, 2, 1, 2)
```

**Implementation:**

For `tuple * N`, generates a new tuple expression with the tuple elements repeated N times.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:331-343]()

### tuple() Function

Converts classes to tuple types or values.

**Type Conversion:**
```python
class Foo:
    a: int
    b: str

tuple(Foo)  # → Type: Tuple[int, str]
```

**Value Conversion:**
```python
f = Foo(1, "hi")
tuple(f)    # → Value: (1, "hi")
```

**Process:**

1. Extract class field types
2. Realize all field types
3. Generate `InstantiateExpr` for tuple type
4. For values, generate field access expressions

**Sources:** [codon/parser/visitors/typecheck/special.cpp:774-806]()

## Error Handling

### compile_error()

Raises a compile-time error with a custom message.

```python
compile_error("This code path is not supported")
```

This function is evaluated during type checking and immediately throws a `ParserException` with the provided message, halting compilation.

**Sources:** [codon/parser/visitors/typecheck/special.cpp:768-772]()

## Summary Table: Transform Functions

| Transform | Input | Output | Evaluation |
|-----------|-------|--------|-----------|
| `transformNamedTuple` | `namedtuple(name, fields)` | Class definition | Compile-time |
| `transformFunctoolsPartial` | `partial(fn, args)` | Partial call expr | Compile-time |
| `transformSuperF` | `superf(args)` | Call to previous overload | Compile-time |
| `transformSuper` | `super()` | Base class cast | Compile-time |
| `transformPtr` | `__ptr__(var)` | Pointer type | Compile-time |
| `transformArray` | `__array__[T](n)` | Array type | Compile-time |
| `transformIsInstance` | `isinstance(obj, T)` | Boolean constant | Compile-time |
| `transformStaticLen` | `static.len(x)` | Integer constant | Compile-time |
| `transformHasAttr` | `hasattr(obj, attr)` | Boolean constant | Compile-time |
| `transformGetAttr` | `getattr(obj, attr)` | Dot expression | Compile-time |
| `transformSetAttr` | `setattr(obj, attr, val)` | Assignment | Compile-time |
| `transformCompileError` | `compile_error(msg)` | Exception | Compile-time |
| `transformTupleFn` | `tuple(x)` | Tuple expr or type | Compile-time |
| `transformTypeFn` | `type(x)` | Type identifier | Compile-time |
| `transformRealizedFn` | `static.realized(fn, args)` | Type identifier | Compile-time |
| `transformHasRttiFn` | `static.has_rtti(T)` | Boolean constant | Compile-time |

**Sources:** [codon/parser/visitors/typecheck/special.cpp:375-958]()

---

