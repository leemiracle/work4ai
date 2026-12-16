<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Standard Library Modules · fetched 2026-11-25 -->

# Standard Library Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty-python/tests/test_re.py](crates/monty-python/tests/test_re.py)
- [crates/monty-typeshed/custom/base64.pyi](crates/monty-typeshed/custom/base64.pyi)
- [crates/monty-typeshed/vendor/typeshed/stdlib/base64.pyi](crates/monty-typeshed/vendor/typeshed/stdlib/base64.pyi)
- [crates/monty-typeshed/vendor/typeshed/stdlib/itertools.pyi](crates/monty-typeshed/vendor/typeshed/stdlib/itertools.pyi)
- [crates/monty/src/builtins/abs.rs](crates/monty/src/builtins/abs.rs)
- [crates/monty/src/builtins/any.rs](crates/monty/src/builtins/any.rs)
- [crates/monty/src/builtins/bin.rs](crates/monty/src/builtins/bin.rs)
- [crates/monty/src/builtins/chr.rs](crates/monty/src/builtins/chr.rs)
- [crates/monty/src/builtins/divmod.rs](crates/monty/src/builtins/divmod.rs)
- [crates/monty/src/builtins/enumerate.rs](crates/monty/src/builtins/enumerate.rs)
- [crates/monty/src/builtins/hex.rs](crates/monty/src/builtins/hex.rs)
- [crates/monty/src/builtins/min_max.rs](crates/monty/src/builtins/min_max.rs)
- [crates/monty/src/builtins/mod.rs](crates/monty/src/builtins/mod.rs)
- [crates/monty/src/builtins/oct.rs](crates/monty/src/builtins/oct.rs)
- [crates/monty/src/builtins/ord.rs](crates/monty/src/builtins/ord.rs)
- [crates/monty/src/builtins/pow.rs](crates/monty/src/builtins/pow.rs)
- [crates/monty/src/builtins/print.rs](crates/monty/src/builtins/print.rs)
- [crates/monty/src/builtins/round.rs](crates/monty/src/builtins/round.rs)
- [crates/monty/src/builtins/sorted.rs](crates/monty/src/builtins/sorted.rs)
- [crates/monty/src/builtins/sum.rs](crates/monty/src/builtins/sum.rs)
- [crates/monty/src/builtins/zip.rs](crates/monty/src/builtins/zip.rs)
- [crates/monty/src/bytecode/vm/format.rs](crates/monty/src/bytecode/vm/format.rs)
- [crates/monty/src/fstring.rs](crates/monty/src/fstring.rs)
- [crates/monty/src/modules/base64.rs](crates/monty/src/modules/base64.rs)
- [crates/monty/src/modules/binascii.rs](crates/monty/src/modules/binascii.rs)
- [crates/monty/src/modules/itertools.rs](crates/monty/src/modules/itertools.rs)
- [crates/monty/src/modules/json/dump.rs](crates/monty/src/modules/json/dump.rs)
- [crates/monty/src/modules/json/load.rs](crates/monty/src/modules/json/load.rs)
- [crates/monty/src/modules/json/mod.rs](crates/monty/src/modules/json/mod.rs)
- [crates/monty/src/modules/re.rs](crates/monty/src/modules/re.rs)
- [crates/monty/src/modules/time.rs](crates/monty/src/modules/time.rs)
- [crates/monty/src/percent_format.rs](crates/monty/src/percent_format.rs)
- [crates/monty/src/types/csv/dict.rs](crates/monty/src/types/csv/dict.rs)
- [crates/monty/src/types/csv/reader.rs](crates/monty/src/types/csv/reader.rs)
- [crates/monty/src/types/csv/writer.rs](crates/monty/src/types/csv/writer.rs)
- [crates/monty/src/types/date.rs](crates/monty/src/types/date.rs)
- [crates/monty/src/types/datetime.rs](crates/monty/src/types/datetime.rs)
- [crates/monty/src/types/itertools/mod.rs](crates/monty/src/types/itertools/mod.rs)
- [crates/monty/src/types/re_match.rs](crates/monty/src/types/re_match.rs)
- [crates/monty/src/types/re_pattern.rs](crates/monty/src/types/re_pattern.rs)
- [crates/monty/src/types/re_syntax.rs](crates/monty/src/types/re_syntax.rs)
- [crates/monty/src/types/timedelta.rs](crates/monty/src/types/timedelta.rs)
- [crates/monty/src/types/timezone.rs](crates/monty/src/types/timezone.rs)
- [crates/monty/test_cases/base64__all.py](crates/monty/test_cases/base64__all.py)
- [crates/monty/test_cases/binascii__all.py](crates/monty/test_cases/binascii__all.py)
- [crates/monty/test_cases/builtin__math_funcs.py](crates/monty/test_cases/builtin__math_funcs.py)
- [crates/monty/test_cases/bytes__percent_format.py](crates/monty/test_cases/bytes__percent_format.py)
- [crates/monty/test_cases/csv__writer.py](crates/monty/test_cases/csv__writer.py)
- [crates/monty/test_cases/datetime__core.py](crates/monty/test_cases/datetime__core.py)
- [crates/monty/test_cases/datetime__zone_default.py](crates/monty/test_cases/datetime__zone_default.py)
- [crates/monty/test_cases/datetime__zone_london.py](crates/monty/test_cases/datetime__zone_london.py)
- [crates/monty/test_cases/fstring__all.py](crates/monty/test_cases/fstring__all.py)
- [crates/monty/test_cases/json__dumps_errors.py](crates/monty/test_cases/json__dumps_errors.py)
- [crates/monty/test_cases/json__dumps_formatting.py](crates/monty/test_cases/json__dumps_formatting.py)
- [crates/monty/test_cases/json__loads_invalid_messages.py](crates/monty/test_cases/json__loads_invalid_messages.py)
- [crates/monty/test_cases/re__basic.py](crates/monty/test_cases/re__basic.py)
- [crates/monty/test_cases/re__grouping.py](crates/monty/test_cases/re__grouping.py)
- [crates/monty/test_cases/re__syntax.py](crates/monty/test_cases/re__syntax.py)
- [crates/monty/test_cases/str__format.py](crates/monty/test_cases/str__format.py)
- [crates/monty/test_cases/str__percent_format.py](crates/monty/test_cases/str__percent_format.py)
- [crates/monty/tests/resource_limits.rs](crates/monty/tests/resource_limits.rs)
- [docs/limitations/datetime.md](docs/limitations/datetime.md)
- [docs/limitations/json.md](docs/limitations/json.md)
- [docs/limitations/re.md](docs/limitations/re.md)

</details>



## Overview and Purpose

Monty implements a secure, sandboxed subset of Python's built-in functions and standard library modules directly in Rust. These modules bridge Python's high-level semantics with Rust performance, enforcing strict memory, recursion, and time budgets via `ResourceTracker` [crates/monty/src/types/datetime.rs:16-18, crates/monty/src/fstring.rs:12]. 

This page details the implementation, data flow, and key structures for Monty's built-in namespace, regular expressions (`re`), JSON serialization (`json`), temporal types (`datetime`, `date`), and utility/encoding modules.

---

## 1. Built-in Functions and Global Namespace

Python built-in functions and type constructors are defined in `crates/monty/src/builtins/mod.rs` and executed directly by the virtual machine without requiring imports [crates/monty/src/builtins/mod.rs:1-67].

### Dispatch and Execution
The `Builtins` enum categorizes built-ins into functions, exception constructors, and native types [crates/monty/src/builtins/mod.rs:59-67]. The dispatch trait `BuiltinsFunctionsExt` routes calls to specialized submodules [crates/monty/src/builtins/mod.rs:135-137]:

```rust
pub(crate) trait BuiltinsFunctionsExt: Sized {
    fn call(self, vm: &mut VM<'_>, args: ArgValues) -> RunResult<CallResult>;
}
```
*   `sorted()`: Converts iterables into owned vectors and delegates sorting to `parse_and_sort` [crates/monty/src/builtins/sorted.rs:23-47].
*   `pow()`: Binds base, exponent, and optional modulus using the `FromArgs` derive macro [crates/monty/src/builtins/pow.rs:15-42].
*   `open()`: Yields an OS file operation rather than returning an immediate value [crates/monty/src/builtins/mod.rs:165-166].

```mermaid
graph TD
    A["Python Call: sorted() / pow() / open()"] --> B["Builtins::call() [crates/monty/src/builtins/mod.rs:85-93]"]
    B --> C["BuiltinsFunctionsExt::call() [crates/monty/src/builtins/mod.rs:140-178]"]
    C --> D1["builtin_sorted() [crates/monty/src/builtins/sorted.rs:23]"]
    C --> D2["builtin_pow() [crates/monty/src/builtins/pow.rs:15]"]
    C --> D3["builtin_open() [crates/monty/src/builtins/open.rs]"]
    D1 --> E["VM Heap & Stack"]
    D2 --> E
    D3 --> F["OsFunctionCall::Open / Suspension"]

    sub:Sources["Sources: crates/monty/src/builtins/mod.rs, crates/monty/src/builtins/sorted.rs, crates/monty/src/builtins/pow.rs"]
```

Sources: [crates/monty/src/builtins/mod.rs:1-186](), [crates/monty/src/builtins/sorted.rs:1-47](), [crates/monty/src/builtins/pow.rs:1-42]()

---

## 2. Regular Expressions (`re`)

The `re` module wraps the Rust `fancy_regex` crate, supporting backreferences, lookarounds, and advanced pattern matching while mitigating ReDoS via resource limits [crates/monty/src/types/re_pattern.rs:1-14, crates/monty/src/modules/re.rs:1-32].

### `RePattern` and Compilation
Patterns are translated from CPython syntax via `re_syntax::translate` before compilation [crates/monty/src/types/re_pattern.rs:9-10, 106].

```rust
pub(crate) struct RePattern {
    pattern: String,
    flags: u16,
    compiled: Regex,
    compiled_match: OnceCell<Regex>,
    compiled_fullmatch: OnceCell<Regex>,
    delegate_size_limit: Option<usize>,
}
```

*   `compile_bounded()`: Caps the compiled regex size (`RegexBuilder::delegate_size_limit`) to enforce per-entry memory ceilings in pattern caches [crates/monty/src/types/re_pattern.rs:115-128].
*   Lazy Anchors: `compiled_match` and `compiled_fullmatch` are compiled on-demand using absolute anchors (`\A` and `\z`) to correctly handle multiline flags and alternations [crates/monty/src/types/re_pattern.rs:55-70].

```mermaid
graph TD
    A["Python re.compile()"] --> B["re_syntax::translate() [crates/monty/src/types/re_pattern.rs:106]"]
    B --> C["RePattern::compile_bounded() [crates/monty/src/types/re_pattern.rs:115]"]
    C --> D["fancy_regex::RegexBuilder"]
    D --> E["RePattern struct [crates/monty/src/types/re_pattern.rs:47]"]
    E --> F["Lazy OnceCell: match / fullmatch / search"]

    sub:Sources["Sources: crates/monty/src/types/re_pattern.rs, crates/monty/src/modules/re.rs"]
```

Sources: [crates/monty/src/types/re_pattern.rs:1-146](), [crates/monty/src/modules/re.rs:1-90]()

---

## 3. JSON Serialization and Parsing (`json`)

The `json` module implements `loads`, `load`, `dumps`, and `dump` [crates/monty/src/modules/json/dump.rs:1-21, crates/monty/src/modules/json/load.rs:1-26].

### Parsing (`json.loads` / `json.load`)
*   Uses `jiter` for high-performance JSON tokenization and stream parsing [crates/monty/src/modules/json/load.rs:9-10].
*   `call_load` checks if `fp` is an unread `open()` handle, suspending for the host's full-file read with `PostConversionEffect::JsonLoad` armed [crates/monty/src/modules/json/load.rs:118-137].

### Serialization (`json.dumps` / `json.dump`)
*   `JsonDumpsConfig` parses keyword arguments (`indent`, `sort_keys`, `ensure_ascii`, `allow_nan`, `skipkeys`) in CPython's exact validation order [crates/monty/src/modules/json/dump.rs:28-114].
*   Recursively traverses Monty dicts, lists, and scalars, formatting floats and escaping non-ASCII strings when `ensure_ascii=True`.

Sources: [crates/monty/src/modules/json/dump.rs:1-179](), [crates/monty/src/modules/json/load.rs:1-158]()

---

## s4. Temporal Modules (`datetime`, `date`, `time`, `timedelta`)

Monty implements Python's temporal types using Rust's `chrono` library, ensuring exact CPython-compatible validation rules and arithmetic [crates/monty/src/types/datetime.rs:1-19, crates/monty/src/types/date.rs:1-15].

```rust
pub(crate) struct DateTime {
    naive: NaiveDateTime,
    offset_seconds: Option<i32>,
    timezone_name: Option<String>,
    tzinfo_ref: Option<HeapId>,
}
```

*   `DateTime`: Stores `NaiveDateTime` alongside an optional timezone offset and a stable `tzinfo_ref` Heap ID to preserve CPython object identity (`dt.tzinfo is tz`) [crates/monty/src/types/datetime.rs:43-55].
*   `Date`: Wraps `chrono::NaiveDate` with civil component validation enforcing proleptic Gregorian calendar years between `1` and `9999` [crates/monty/src/types/date.rs:36-65].
*   `date.today()` / `date.fromtimestamp()`: Query sandbox clocks or session-local wall-clock policies via OS function dispatch [crates/monty/src/types/date.rs:152-175].

Sources: [crates/monty/src/types/datetime.rs:1-179](), [crates/monty/src/types/date.rs:1-175]()

---

## 5. Iterators, Collections, CSV, and Utilities

### `itertools` and `collections`
Bundled iterable helpers provide high-performance Rust implementations of combinatorial iterators (`product`, `permutations`, `combinations`) and container types (such as `deque` and `namedtuple`).

### `csv` Module
Implements `csv.reader`, `csv.writer`, and `csv.DictReader` [crates/monty/src/builtins/mod.rs:88-92]. Unread file targets suspend execution to load buffer chunks via host IO before parsing rows.

### Binary and Encoding (`base64`, `binascii`, `hashlib`, `random`, `math`, `typing`)
*   `base64` / `binascii`: Standard base64 and hexadecimal encoding/decoding routines.
*   `hashlib`: Secure hash algorithms (MD5, SHA-1, SHA-256).
*   `math`: Direct wrappers around Rust floating-point mathematical intrinsics.
*   `typing`: Container for static type stubs, `ForwardRef`, and runtime type checking annotations.

Sources: [crates/monty/src/builtins/mod.rs:85-93](), [crates/monty/src/modules/re.rs:1-174]()

---

