<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Arguments and Signatures · fetched 2026-11-25 -->

# Arguments and Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty-macros/README.md](crates/monty-macros/README.md)
- [crates/monty-macros/src/from_args.rs](crates/monty-macros/src/from_args.rs)
- [crates/monty/src/args/bind_native.rs](crates/monty/src/args/bind_native.rs)
- [crates/monty/src/args/bind_python.rs](crates/monty/src/args/bind_python.rs)
- [crates/monty/src/args/from_value.rs](crates/monty/src/args/from_value.rs)
- [crates/monty/src/args/mod.rs](crates/monty/src/args/mod.rs)
- [crates/monty/src/modules/unicodedata.rs](crates/monty/src/modules/unicodedata.rs)
- [crates/monty/test_cases/function__err_missing_simple.py](crates/monty/test_cases/function__err_missing_simple.py)
- [crates/monty/test_cases/function__err_too_many_simple.py](crates/monty/test_cases/function__err_too_many_simple.py)

</details>



This page documents Monty's implementation of Python's function call argument system. It covers how arguments are represented at compile-time and runtime (`ArgValues`), how function signatures encode parameter types (`Signature`), the Python binding algorithm, native function argument binding (`bind_native.rs`), and the `#[derive(FromArgs)]` macro.

For information about how functions are called and dispatched, see [Call Dispatch](). For details on closure captures and variable scoping, see [Namespaces and Scoping]().

## Overview

Monty implements Python's complete argument passing semantics, including positional-only parameters (`def f(a, /)`), positional-or-keyword parameters (`def f(a)`), variable positional parameters (`*args`), keyword-only parameters (`def f(*, a)`), variable keyword parameters (`**kwargs`), default values, and generalized argument unpacking. 

Runtime argument representations and bindings are split into native/Rust callables (`bind_native.rs`) and user-defined Python functions (`bind_python.rs`).

Sources: [crates/monty/src/args/mod.rs:1-40](), [crates/monty/src/args/bind_python.rs:1-17]()

---

## Runtime Argument Representation: `ArgValues`

At runtime, Monty represents function arguments using the `ArgValues` enum [crates/monty/src/args/mod.rs:28-40](). To optimize for calls with 0–2 positional arguments, `ArgValues` uses specialized variants to eliminate `Vec` heap allocation overhead for the vast majority of calls [crates/monty/src/args/mod.rs:30-32]().

Title: Runtime Argument Representation in ArgValues
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    PyCall["Python Call: f(1, 2)"]
    end

    subgraph "CodeEntitySpace"
    ArgValues["ArgValues (crates/monty/src/args/mod.rs)"]
    Empty["ArgValues::Empty"]
    One["ArgValues::One(Value)"]
    Two["Two(Value, Value)"]
    Kwargs["ArgValues::Kwargs(KwargsValues)"]
    ArgsKargs["ArgsKargs { args: Vec<Value>, kwargs: KwargsValues }"]
    
    ArgValues --> Empty
    ArgValues --> One
    ArgValues --> Two
    ArgValues --> Kwargs
    ArgValues --> ArgsKargs
    end

    PyCall --> ArgValues
```

- `Empty`, `One`, and `Two` cover zero, one, or two positional arguments inline without heap allocations [crates/monty/src/args/mod.rs:35-37]().
- `Kwargs` holds keyword arguments [crates/monty/src/args/mod.rs:38]().
- `ArgsKargs` holds both a positional `Vec<Value>` and `KwargsValues` [crates/monty/src/args/mod.rs:39]().

`ArgValues` provides helper methods like `check_zero_args`, `get_one_arg`, `get_two_args`, `get_one_two_args`, `get_zero_one_arg`, `from_parts`, and `prepend` to manipulate arguments while ensuring reference counts are maintained via `drop_with` on error paths [crates/monty/src/args/mod.rs:46-178]().

Sources: [crates/monty/src/args/mod.rs:28-178]()

---

## Function Signatures: `Signature` and Python Binding

User-defined Python functions (`def` / `lambda`) use the `Signature` struct in `bind_python.rs` to track parameter layout, defaults counts, and binding execution [crates/monty/src/args/bind_python.rs:1-117]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
    Signature["Signature (crates/monty/src/args/bind_python.rs)"]
    PosArgs["pos_args: Option<Vec<StringId>>"]
    PosDefaults["pos_defaults_count: usize"]
    Args["args: Option<Vec<StringId>>"]
    ArgDefaults["arg_defaults_count: usize"]
    VarArgs["var_args: Option<StringId>"]
    Kwargs["kwargs: Option<Vec<StringId>>"]
    VarKwargs["var_kwargs: Option<StringId>"]
    BindMode["bind_mode: OnceCell<BindMode>"]

    Signature --> PosArgs
    Signature --> PosDefaults
    Signature --> Args
    Signature --> ArgDefaults
    Signature --> VarArgs
    Signature --> Kwargs
    Signature --> VarKwargs
    Signature --> BindMode
    end
```

`Signature` utilizes a `BindMode` (`Simple`, `SimpleWithDefaults`, or `Complex`) to optimize binding execution paths [crates/monty/src/args/bind_python.rs:119-142](). Namespace slots are structured in declaration order:
`[pos_args][args][*args_slot?][kwargs][**kwargs_slot?]` [crates/monty/src/args/bind_python.rs:54-60]().

Sources: [crates/monty/src/args/bind_python.rs:1-142]()

---

## Native Argument Binding and `#[derive(FromArgs)]`

Rust-implemented callables use the native binder in `crates/monty/src/args/bind_native.rs` driven by the `#[derive(FromArgs)]` procedural macro (`crates/monty-macros/src/from_args.rs`) [crates/monty/src/args/bind_native.rs:1-33]().

Title: Native Argument Binding Pipeline
```mermaid
graph LR
    subgraph "CodeEntitySpace"
    AV["ArgValues (args/mod.rs)"] --> Bind["bind() / bind_slow() (bind_native.rs)"]
    Bind --> Spec["ParamSpec"]
    Spec --> FromVal["FromValue::extract_into() (from_value.rs)"]
    FromVal --> Struct["Derived Struct (FromArgs)"]
    end

    subgraph "ErrorHandling"
    FromVal -- "WrongType" --> BadArg["ArgErrCtx / _PyArg_BadArgument"]
    FromVal -- "Raise" --> RunErr["RunError Propagation"]
    end
```

The macro emits a `static ParamSpec` describing the function signature and a call to `bind`, which performs arity pre-checks, positional slot filling, keyword matching, duplicate/conflict detection, unknown keyword handling, and reference count cleanup (`defer_drop_mut!`) as ordinary Rust code [crates/monty/src/args/bind_native.rs:1-114](). 

The `style` attribute selects the CPython argument parser family (`Def`, `Clinic`, `C`, `CNamed`, `Unpack`, `ParseTuple`), dictating error wording and validation ordering (`ErrorFamily`) [crates/monty-macros/src/from_args.rs:69-96]().

Sources: [crates/monty/src/args/bind_native.rs:1-114](), [crates/monty-macros/src/from_args.rs:1-120]()

---

## Value Coercion and Safety: `FromValue`

The `FromValue` trait handles coercing raw Python `Value` instances into native Rust types during argument extraction [crates/monty/src/args/from_value.rs:1-78](). 

- **Error Wording**: Failures are structured via `FromValueFail` (`WrongType` vs `Raise(RunError)`), allowing extraction sites to apply CPython-compatible `_PyArg_BadArgument` error messages using `ArgErrCtx` [crates/monty/src/args/from_value.rs:35-62]().
- **Refcount Safety**: Implementations consume input values on every path via `from_value` and provide `drop_extracted` to release heap references if a subsequent field extraction fails mid-struct construction [crates/monty/src/args/from_value.rs:77-130]().

Sources: [crates/monty/src/args/from_value.rs:1-130]()

---

