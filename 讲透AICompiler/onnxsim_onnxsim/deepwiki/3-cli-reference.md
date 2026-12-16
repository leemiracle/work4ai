<!-- source: DeepWiki mcp.deepwiki.com · repo onnxsim/onnxsim · page 3 CLI Reference · fetched 2026-11-17 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onnxsim/bin/onnxsim_bin.cpp](onnxsim/bin/onnxsim_bin.cpp)
- [onnxsim/bin/onnxsim_option.cpp](onnxsim/bin/onnxsim_option.cpp)
- [onnxsim/bin/onnxsim_option.h](onnxsim/bin/onnxsim_option.h)

</details>



This page covers the `onnxsim` command-line tool: its arguments, flags, execution flow, and error handling. The CLI is a thin C++ wrapper around the same `Simplify()` core used by the Python API, but it does **not** perform output validation against the original model — that capability is exclusive to the Python API. For output validation details, see [Model Validation and Output Comparison](#2.2). For the full Python `simplify()` function, see [simplify() Function Reference](#2.1).

---

## Invocation

```
onnxsim <input-model> <output-model> [options]
```

Both positional arguments are required. Running `onnxsim` without them (or with `--help`) prints the help message and exits.

---

## Arguments and Flags

| Argument / Flag | Type | Required | Default | Description |
|---|---|---|---|---|
| `input-model` (`-i`) | string | Yes | — | Path to the input `.onnx` file |
| `output-model` (`-o`) | string | Yes | — | Path where the simplified `.onnx` file is written |
| `--no-opt` | bool flag | No | `false` | Disable onnx-optimizer passes |
| `--no-sim` | bool flag | No | `false` | Disable constant folding (simplification) |
| `--no-shape-inference` | bool flag | No | `false` | Disable ONNX shape inference |
| `-h`, `--help` | flag | No | — | Print help message and exit |

All three flags are independent and can be combined. For example, `--no-opt --no-shape-inference` disables optimizer passes and shape inference while keeping constant folding active.

Sources: [onnxsim/bin/onnxsim_option.cpp:1-36]()

---

## How Flags Map to `Simplify()` Parameters

The `main()` function translates the parsed flags into arguments for the C++ `Simplify()` call as follows:

**Execution Flow Diagram: `main()` to `Simplify()`**

```mermaid
flowchart TD
    A["main(argc, argv)"]
    B["InitEnv()\n(register ONNX opsets)"]
    C["OnnxsimOption(argc, argv)\n.Parse()"]
    D["onnx::LoadProtoFromPath\n(input_model_filename)"]
    E["Simplify(model, optimizer_passes, do_sim, do_shape_infer, SIZE_MAX)"]
    F["model.SerializeToOstream\n(output_model_filename)"]
    G["return 0"]

    A --> B --> C --> D --> E --> F --> G

    C -->|"--no-opt → std::nullopt\n(else empty vector)"| E
    C -->|"--no-sim → false\n(else true)"| E
    C -->|"--no-shape-inference → false\n(else true)"| E
```

Sources: [onnxsim/bin/onnxsim_bin.cpp:1-31]()

The exact mapping from flags to `Simplify()` parameters:

| Flag present | `Simplify()` argument | Effect |
|---|---|---|
| *(no --no-opt)* | `std::make_optional<std::vector<std::string>>({})` | Run all optimizer passes |
| `--no-opt` | `std::nullopt` | Skip all optimizer passes |
| *(no --no-sim)* | `true` | Enable constant folding |
| `--no-sim` | `false` | Disable constant folding |
| *(no --no-shape-inference)* | `true` | Enable shape inference |
| `--no-shape-inference` | `false` | Disable shape inference |

The tensor size threshold is always passed as `SIZE_MAX`, meaning there is no cap on foldable tensor size in the CLI. The Python API's `tensor_size_threshold` parameter has no CLI equivalent.

Sources: [onnxsim/bin/onnxsim_bin.cpp:20-23]()

---

## Code Entity Map

**Diagram: Source Files and Key Symbols**

```mermaid
graph TD
    subgraph "onnxsim/bin/onnxsim_bin.cpp"
        main["main()"]
        InitEnv["InitEnv()"]
        LoadProto["onnx::LoadProtoFromPath()"]
        SimplifyCall["Simplify()"]
        Serialize["model.SerializeToOstream()"]
    end

    subgraph "onnxsim/bin/onnxsim_option.h / .cpp"
        OnnxsimOption["OnnxsimOption (class)"]
        Parse["OnnxsimOption::Parse()"]
        Get["OnnxsimOption::Get<T>()"]
    end

    subgraph "onnxsim/onnxsim.cpp"
        SimplifyCore["Simplify() (C++ core)"]
    end

    subgraph "third_party / cxxopts"
        cxxopts_lib["cxxopts::Options\ncxxopts::ParseResult"]
    end

    main --> InitEnv
    main --> OnnxsimOption
    OnnxsimOption --> Parse
    Parse --> cxxopts_lib
    main --> Get
    main --> LoadProto
    main --> SimplifyCall
    SimplifyCall --> SimplifyCore
    main --> Serialize
```

Sources: [onnxsim/bin/onnxsim_bin.cpp:1-31](), [onnxsim/bin/onnxsim_option.h:1-21](), [onnxsim/bin/onnxsim_option.cpp:1-36]()

---

## `OnnxsimOption` Class

`OnnxsimOption` is declared in [onnxsim/bin/onnxsim_option.h:5-21]() and implemented in [onnxsim/bin/onnxsim_option.cpp:1-36](). It wraps the `cxxopts` library to parse command-line arguments.

- **Constructor** `OnnxsimOption(int argc, char** argv)` calls `Parse()` immediately.
- **`Parse()`** registers all options, calls `cxxopts::Options::parse()`, and handles two exit paths:
  - Prints help and exits `0` if `--help` is given.
  - Prints help and exits `1` if `input-model` or `output-model` are missing, or if parsing throws `cxxopts::OptionParseException`.
- **`Get<T>(key)`** is a thin template accessor over the internal `cxxopts::ParseResult`.

Sources: [onnxsim/bin/onnxsim_option.cpp:4-36](), [onnxsim/bin/onnxsim_option.h:1-21]()

---

## Error Handling

| Condition | Behavior |
|---|---|
| Missing `input-model` or `output-model` | Prints help, exits with code `1` |
| Unrecognized or malformed option | Prints `[Error] Can not parse your options`, prints help, exits with code `1` |
| `--help` / `-h` | Prints help, exits with code `0` |
| Input file unreadable / invalid | `onnx::LoadProtoFromPath` throws; unhandled, propagates to OS |
| Output file write failure | Throws `std::invalid_argument("save model error")` |

Sources: [onnxsim/bin/onnxsim_option.cpp:18-33](), [onnxsim/bin/onnxsim_bin.cpp:25-29]()

---

## Differences from the Python API

The CLI and Python API share the same `Simplify()` C++ core but differ in several respects:

| Feature | CLI | Python API |
|---|---|---|
| Output validation (`check_n`) | Not available | Available via `check_n` parameter |
| Tensor size threshold | Always `SIZE_MAX` (no limit) | Configurable via `tensor_size_threshold` |
| Dynamic input shapes | Not configurable | Configurable via `input_shapes` |
| Skip specific optimizers | Not configurable | Configurable via `skip_optimizers` |
| Subgraph simplification | Not configurable | Configurable via `include_subgraph` |
| Large model (> 2 GB) | Not handled | Handled via `SimplifyPath()` path |

For models requiring any of the Python-only features, use `python -m onnxsim` (which dispatches through `onnxsim/__main__.py` to the Python `simplify()`) or the Python API directly.

Sources: [onnxsim/bin/onnxsim_bin.cpp:1-31]()

---

