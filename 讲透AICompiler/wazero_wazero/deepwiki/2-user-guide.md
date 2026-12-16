<!-- source: DeepWiki mcp.deepwiki.com · repo wazero/wazero · page 2 User Guide · fetched 2026-11-17 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RATIONALE.md](RATIONALE.md)
- [builder.go](builder.go)
- [builder_test.go](builder_test.go)
- [config.go](config.go)
- [config_test.go](config_test.go)
- [examples/README.md](examples/README.md)
- [examples/concurrent-instantiation/README.md](examples/concurrent-instantiation/README.md)
- [examples/concurrent-instantiation/main.go](examples/concurrent-instantiation/main.go)
- [examples/concurrent-instantiation/main_test.go](examples/concurrent-instantiation/main_test.go)
- [examples/concurrent-instantiation/testdata/add.wasm](examples/concurrent-instantiation/testdata/add.wasm)
- [examples/concurrent-instantiation/testdata/add.wat](examples/concurrent-instantiation/testdata/add.wat)
- [internal/platform/time.go](internal/platform/time.go)
- [internal/platform/time_test.go](internal/platform/time_test.go)
- [internal/wasm/host_test.go](internal/wasm/host_test.go)
- [runtime.go](runtime.go)
- [runtime_test.go](runtime_test.go)
- [sys/clock.go](sys/clock.go)

</details>





This guide provides practical information for users who want to run WebAssembly modules using wazero. It covers both command-line usage and programmatic usage as a Go library.

For implementation details about the runtime architecture, see [Core Runtime](#3). For details on WASI support and filesystem operations, see [WASI and System Interface](#5). For advanced topics like compilation internals, see [Wazevo Compiler](#4).

## Overview

wazero is a zero-dependency WebAssembly runtime for Go that can be used in two ways:

1. **As a CLI tool** - Run WebAssembly binaries directly from the command line
2. **As a Go library** - Embed WebAssembly modules in Go applications

Both approaches support the same core features:
- Two execution modes: interpreter (universal) and compiler (high-performance on amd64/arm64)
- WASI (WebAssembly System Interface) support for filesystem, environment, and I/O operations
- Custom host functions to expose Go functionality to WebAssembly
- Module compilation caching for improved performance

Sources: [runtime.go:1-400](), [config.go:1-147](), [RATIONALE.md:1-130]()

## Basic Concepts

### Runtime and Module Lifecycle

```mermaid
graph TB
    Source["WebAssembly Binary<br/>(*.wasm file)"]
    Compile["CompileModule()<br/>Decode & Validate"]
    Compiled["CompiledModule<br/>(Reusable)"]
    Instantiate["InstantiateModule()<br/>with ModuleConfig"]
    Module["api.Module<br/>(Running Instance)"]
    Execute["Call Exported Functions"]
    Close["Close()<br/>Release Resources"]
    
    Source --> Compile
    Compile --> Compiled
    Compiled --> Instantiate
    Instantiate --> Module
    Module --> Execute
    Execute --> Module
    Module --> Close
    
    style Compiled fill:#f9f9f9
    style Module fill:#f9f9f9
```

**Core Types:**

| Type            | Purpose                                | File Reference           |
|-----------------|--------------------------------------|--------------------------|
| `Runtime`       | Top-level runtime managing modules   | [runtime.go:36-144]()    |
| `CompiledModule`| Validated, compiled module (reusable)| [config.go:307-358]()    |
| `api.Module`    | Running module instance               | [api/wasm.go:132-217]()  |
| `api.Function`  | Exported function callable from Go   | [api/wasm.go:356-422]()  |
| `api.Memory`    | Module's linear memory                | [api/wasm.go:552-703]()  |

Sources: [runtime.go:21-144](), [config.go:307-431](), [api/wasm.go:132-703]()

## CLI Usage

Using the `wazero` command-line tool is ideal for running WebAssembly modules without embedding in Go code. The CLI provides commands like `run`, `compile`, and `version` with flags to control runtime behavior.

### Running WebAssembly Modules

You can run a `.wasm` file directly from the CLI:

```bash
wazero run module.wasm
```

Arguments for the module can be passed after the module path:

```bash
wazero run module.wasm arg1 arg2
```

To separate wazero flags from module arguments, use `--`:

```bash
wazero run --env=FOO=bar module.wasm -- --module-flag
```

### Common Flags for `wazero run`

| Flag            | Purpose                         | Example                         |
|-----------------|--------------------------------|--------------------------------|
| `--interpreter` | Use the interpreter instead of compiler engine | `--interpreter`                 |
| `--env=KEY=VALUE` | Set environment variable        | `--env=PATH=/usr/bin`           |
| `--env-inherit`  | Inherit host environment        | `--env-inherit`                 |
| `--mount=PATH:GUEST` | Mount host directory to guest | `--mount=/tmp:/scratch`          |
| `--mount=PATH:GUEST:ro` | Mount readonly             | `--mount=/data:/data:ro`         |
| `--timeout=DURATION` | Timeout execution             | `--timeout=30s`                 |
| `--cachedir=DIR` | Use compilation cache directory | `--cachedir=/tmp/cache`          |
| `--hostlogging=SCOPE` | Enable logging for host functions | `--hostlogging=filesystem`       |

Sources: [runtime.go:21-144](), [cmd/wazero/wazero.go:160-380]() (not provided here but referenced in source)

### Filesystem Mounting

Mount host directories for guest Wasm filesystem access:

```bash
# Mount root filesystem (rw)
wazero run --mount=/:/host module.wasm

# Mount directory as read-only
wazero run --mount=/var/log:/data:ro module.wasm

# Multiple mounts
wazero run --mount=/tmp:/scratch --mount=/etc:/config:ro module.wasm
```

If guest path is omitted, it defaults to the host path:

```bash
# Mount /tmp to /tmp in guest
wazero run --mount=/tmp module.wasm
```

Sources: [runtime.go:21-144](), [cmd/wazero/wazero.go:180-188]() (not provided here but referenced)

### Pre-compilation

The CLI allows compilation to be cached to speed up repeated runs:

```bash
# Compile the module ahead-of-time
wazero compile module.wasm

# Run with cached compilation
wazero run --cachedir=/tmp/cache module.wasm
```

Compile once to skip decoding and validation on repeated instantiations.

Sources: [runtime.go:21-144]()

### Host Function Logging

You can log host function activity:

```bash
# Log all host calls
wazero run --hostlogging=all module.wasm

# Log specific scopes
wazero run --hostlogging=filesystem module.wasm

# Multiple scopes
wazero run --hostlogging=filesystem,random module.wasm
```

Supported scopes include `all`, `clock`, `filesystem`, `memory`, `proc`, `poll`, `random`, `sock`.

Sources: [runtime.go:21-144]()

## Go API Usage

wazero can be embedded in Go applications for enhanced control over module instantiation, execution, and integration.

### Creating a Runtime

The `Runtime` manages WebAssembly modules and their lifecycles.

```mermaid
graph LR
    NewRuntime["wazero.NewRuntime(ctx)"]
    NewRuntimeWithConfig["wazero.NewRuntimeWithConfig(ctx, config)"]
    RuntimeConfig["wazero.NewRuntimeConfig()"]
    
    ConfigOptions["RuntimeConfig Options:<br/>- WithCoreFeatures()<br/>- WithMemoryLimitPages()<br/>- WithCompilationCache()<br/>- WithCloseOnContextDone()"]
    
    Runtime["Runtime Instance"]
    
    NewRuntime --> Runtime
    RuntimeConfig --> ConfigOptions
    ConfigOptions --> NewRuntimeWithConfig
    NewRuntimeWithConfig --> Runtime
    
    style Runtime fill:#f9f9f9
```

Basic usage:

```go
import (
    "context"
    "github.com/tetratelabs/wazero"
)

ctx := context.Background()
r := wazero.NewRuntime(ctx)
defer r.Close(ctx)
```

To customize the runtime features and behavior, use `RuntimeConfig`:

```go
config := wazero.NewRuntimeConfig().
    WithCoreFeatures(api.CoreFeaturesV2).
    WithMemoryLimitPages(100)  // Limit max memory to ~6MB

r := wazero.NewRuntimeWithConfig(ctx, config)
defer r.Close(ctx)
```

Sources: [runtime.go:146-191](), [config.go:24-153]()

### Instantiating Modules

You can directly instantiate WebAssembly binaries with default or custom module configurations.

**Simple instantiation:**

```go
wasmBinary, _ := os.ReadFile("module.wasm")
mod, err := r.Instantiate(ctx, wasmBinary)
if err != nil {
    log.Fatal(err)
}
defer mod.Close(ctx)
```

**Instantiation with configuration:**

```go
config := wazero.NewModuleConfig().
    WithName("my-module").
    WithArgs("arg1", "arg2").
    WithEnv("KEY", "value").
    WithStdout(os.Stdout).
    WithStderr(os.Stderr).
    WithFS(os.DirFS("/tmp"))

mod, err := r.InstantiateWithConfig(ctx, wasmBinary, config)
```

Sources: [runtime.go:290-312](), [config.go:434-843]()

### Reusable Compilation

To improve performance when instantiating the same module multiple times, compile once and instantiate repeatedly:

```go
compiled, err := r.CompileModule(ctx, wasmBinary)
if err != nil {
    log.Fatal(err)
}

mod1, _ := r.InstantiateModule(ctx, compiled,
    wazero.NewModuleConfig().WithName("instance1"))

mod2, _ := r.InstantiateModule(ctx, compiled,
    wazero.NewModuleConfig().WithName("instance2"))

mod1.Close(ctx)
mod2.Close(ctx)
compiled.Close(ctx)
```

Sources: [runtime.go:228-266]()

### Calling Exported Functions

After instance creation, retrieve and call exported functions:

```mermaid
graph TB
    Module["api.Module"]
    GetFunc["ExportedFunction(name)"]
    Function["api.Function"]
    
    Call1["Call(ctx, params...)"]
    Call2["CallWithStack(ctx, stack)"]
    
    Results["Results []uint64"]
    Error["error"]
    
    Module --> GetFunc
    GetFunc --> Function
    Function --> Call1
    Function --> Call2
    Call1 --> Results
    Call1 --> Error
    Call2 --> Error
    
    style Function fill:#f9f9f9
```

Example using `Call()`:

```go
add := mod.ExportedFunction("add")
if add == nil {
    log.Fatal("function not exported")
}

results, err := add.Call(ctx, 10, 20)
if err != nil {
    log.Fatal(err)
}

sum := api.DecodeI32(results[0])
```

For better performance, `CallWithStack()` allows reusing a stack buffer:

```go
stack := make([]uint64, 2)
for i := 0; i < 1000; i++ {
    stack[0] = uint64(i)
    stack[1] = uint64(i + 1)
    
    if err := add.CallWithStack(ctx, stack); err != nil {
        log.Fatal(err)
    }
    
    result := api.DecodeI32(stack[0])
    fmt.Println(result)
}
```

Sources: [runtime.go:306-376](), [api/wasm.go:356-422]()

### Encoding and Decoding WebAssembly Values

WebAssembly numeric values are 64-bit `uint64`. Helper functions convert between Go types and encoded WebAssembly values:

| Go Type   | Encode            | Decode            |
|-----------|-------------------|-------------------|
| `int32`   | `api.EncodeI32(v)` | `api.DecodeI32(v)` |
| `uint32`  | `api.EncodeU32(v)` | `api.DecodeU32(v)` |
| `int64`   | `uint64(v)`       | `int64(v)`        |
| `uint64`  | `v`               | `v`               |
| `float32` | `api.EncodeF32(v)` | `api.DecodeF32(v)` |
| `float64` | `api.EncodeF64(v)` | `api.DecodeF64(v)` |

Example:

```go
x := api.EncodeF32(3.14)
y := api.EncodeF32(2.71)
results, _ := multiply.Call(ctx, x, y)

product := api.DecodeF32(results[0])
```

Sources: [api/wasm.go:54-80]()

## Working with Memory

### Reading Memory

Access guest WebAssembly memory safely:

```go
mem := mod.Memory()
if mem == nil {
    log.Fatal("no memory exported")
}

b, ok := mem.ReadByte(offset)
u32, ok := mem.ReadUint32Le(offset)
u64, ok := mem.ReadUint64Le(offset)
f32, ok := mem.ReadFloat32Le(offset)
buf, ok := mem.Read(offset, length)
if !ok {
    log.Fatal("read out of bounds")
}
```

Note: `Read()` returns a zero-copy slice backed by Wasm memory.

Sources: [api/wasm.go:590-648](), [internal/wasm/memory.go:116-166]()

### Writing Memory

Write values and slices into guest memory:

```go
ok := mem.WriteByte(offset, 42)
ok := mem.WriteUint32Le(offset, 12345)
ok := mem.WriteFloat64Le(offset, 3.14159)

data := []byte("hello")
ok := mem.Write(offset, data)
ok := mem.WriteString(offset, "hello")
```

Sources: [api/wasm.go:649-682](), [internal/wasm/memory.go:168-222]()

### Growing Memory

Grow the Wasm linear memory:

```go
size := mem.Size()          // bytes
pages := mem.Pages()        // 64KB pages
prevPages, ok := mem.Grow(1) // attempts grow by 1 page
if !ok {
    log.Fatal("grow failed")
}
```

Sources: [api/wasm.go:576-589](), [internal/wasm/memory.go:229-281]()

## Configuration Options

### RuntimeConfig Options

The runtime configuration controls supported features, memory constraints, caching, and debugging:

```mermaid
graph TB
    RuntimeConfig["wazero.NewRuntimeConfig()"]
    
    Features["WithCoreFeatures(features)<br/>Enable/disable Wasm features"]
    MemLimit["WithMemoryLimitPages(pages)<br/>Limit maximum memory"]
    MemCap["WithMemoryCapacityFromMax(bool)<br/>Pre-allocate max memory"]
    Debug["WithDebugInfoEnabled(bool)<br/>DWARF-based stack traces"]
    Cache["WithCompilationCache(cache)<br/>Share compiled code"]
    Custom["WithCustomSections(bool)<br/>Parse custom sections"]
    Context["WithCloseOnContextDone(bool)<br/>Terminate on context done"]
    
    RuntimeConfig --> Features
    RuntimeConfig --> MemLimit
    RuntimeConfig --> MemCap
    RuntimeConfig --> Debug
    RuntimeConfig --> Cache
    RuntimeConfig --> Custom
    RuntimeConfig --> Context
    
    style RuntimeConfig fill:#f9f9f9
```

Examples:

```go
// Use WebAssembly 1.0 features only
config := wazero.NewRuntimeConfig().
    WithCoreFeatures(api.CoreFeaturesV1)

// Limit memory to 1MB (16 pages)
config = config.WithMemoryLimitPages(16)

// Enable DWARF debug info for better stack traces
config = config.WithDebugInfoEnabled(true)

// Share compilation cache between runtimes
cache := wazero.NewCompilationCache()
defer cache.Close()
config = config.WithCompilationCache(cache)

// Enable termination if context is canceled
config = config.WithCloseOnContextDone(true)
```

Sources: [config.go:24-150]()

### ModuleConfig Options

The module configuration specifies instance-specific options such as name, environment variables, args, standard I/O, filesystem mounts, clocks, and random sources:

```mermaid
graph TB
    ModuleConfig["wazero.NewModuleConfig()"]
    
    Name["WithName(name)<br/>Instance name"]
    Args["WithArgs(args...)<br/>Command-line arguments"]
    Env["WithEnv(key, value)<br/>Environment variables"]
    FS["WithFS(fs) / WithFSConfig(config)<br/>Filesystem access"]
    Stdio["WithStdin/Stdout/Stderr<br/>Standard I/O"]
    Time["WithWalltime/Nanotime<br/>Clock access"]
    Sleep["WithNanosleep()<br/>Sleep capability"]
    Random["WithRandSource(reader)<br/>Randomness source"]
    Start["WithStartFunctions(names...)<br/>Override start functions"]
    
    ModuleConfig --> Name
    ModuleConfig --> Args
    ModuleConfig --> Env
    ModuleConfig --> FS
    ModuleConfig --> Stdio
    ModuleConfig --> Time
    ModuleConfig --> Sleep
    ModuleConfig --> Random
    ModuleConfig --> Start
    
    style ModuleConfig fill:#f9f9f9
```

Standard configuration example:

```go
config := wazero.NewModuleConfig().
    WithName("app").
    WithArgs("app", "arg1", "arg2").
    WithEnv("HOME", "/home/user").
    WithStdin(os.Stdin).
    WithStdout(os.Stdout).
    WithStderr(os.Stderr).
    WithFS(os.DirFS("/tmp")).
    WithSysWalltime().
    WithSysNanotime().
    WithSysNanosleep().
    WithRandSource(rand.Reader)
```

Advanced configuration using custom clocks:

```go
config := wazero.NewModuleConfig().
    WithWalltime(
        func(context.Context) (int64, int32) {
            return customClock.Now()
        },
        sys.ClockResolution(time.Microsecond.Nanoseconds()),
    ).
    WithNanotime(
        func(context.Context) int64 {
            return customTimer.Elapsed()
        },
        sys.ClockResolution(1),
    )
```

Filesystem mounts can be configured via `FSConfig` for granular control.

Sources: [config.go:433-843]()

## Host Functions

Host functions expose Go functions to be callable in WebAssembly modules, enabling rich interaction between host and guest.

### Defining Host Functions

```mermaid
graph TB
    Runtime["Runtime"]
    Builder["NewHostModuleBuilder(name)"]
    HostModule["HostModuleBuilder"]
    
    FuncBuilder["NewFunctionBuilder()"]
    HostFunc["HostFunctionBuilder"]
    
    WithFunc["WithFunc(goFunc)"]
    WithGo["WithGoFunction(fn, params, results)"]
    WithGoMod["WithGoModuleFunction(fn, params, results)"]
    
    Export["Export(name)"]
    Instantiate["Instantiate(ctx)"]
    Module["api.Module"]
    
    Runtime --> Builder
    Builder --> HostModule
    HostModule --> FuncBuilder
    FuncBuilder --> HostFunc
    
    HostFunc --> WithFunc
    HostFunc --> WithGo
    HostFunc --> WithGoMod
    
    WithFunc --> Export
    WithGo --> Export
    WithGoMod --> Export
    Export --> HostModule
    HostModule --> Instantiate
    Instantiate --> Module
    
    style HostModule fill:#f9f9f9
    style Module fill:#f9f9f9
```

Using reflection (`WithFunc`) makes defining host functions simple:

```go
logger := func(ctx context.Context, msg uint32, len uint32) {
    mod := api.GetModule(ctx)
    buf, _ := mod.Memory().Read(msg, len)
    fmt.Println(string(buf))
}

env, _ := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().
    WithFunc(logger).
    Export("log").
    Instantiate(ctx)
```

If accessing guest memory or module state is needed, `api.Module` can be passed as a parameter:

```go
readString := func(ctx context.Context, mod api.Module, offset uint32) string {
    mem := mod.Memory()
    buf, _ := mem.Read(offset, 1024)
    end := bytes.IndexByte(buf, 0)
    return string(buf[:end])
}

env, _ := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().
    WithFunc(readString).
    Export("read_string").
    Instantiate(ctx)
```

Sources: [builder.go:10-138]()

### High-Performance Host Functions

For performance-critical scenarios, use `WithGoFunction` or `WithGoModuleFunction` which operate on raw stacks of `uint64`:

```go
// Without module access
add := api.GoFunc(func(ctx context.Context, stack []uint64) {
    x := api.DecodeU32(stack[0])
    y := api.DecodeU32(stack[1])
    stack[0] = api.EncodeU32(x + y)
})

env, _ := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().
    WithGoFunction(add, 
        []api.ValueType{api.ValueTypeI32, api.ValueTypeI32},
        []api.ValueType{api.ValueTypeI32}).
    Export("add").
    Instantiate(ctx)
```

```go
// With module access
readMem := api.GoModuleFunc(func(ctx context.Context, mod api.Module, stack []uint64) {
    offset := api.DecodeU32(stack[0])
    length := api.DecodeU32(stack[1])
    
    mem := mod.Memory()
    buf, ok := mem.Read(offset, length)
    if !ok {
        stack[0] = 1 // error
        return
    }
    // Process buf...
    stack[0] = 0 // success
})

env, _ := r.NewHostModuleBuilder("env").
    NewFunctionBuilder().
    WithGoModuleFunction(readMem,
        []api.ValueType{api.ValueTypeI32, api.ValueTypeI32},
        []api.ValueType{api.ValueTypeI32}).
    Export("read_memory").
    Instantiate(ctx)
```

Sources: [builder.go:40-138](), [api/wasm.go:424-500]()

## Error Handling

### Exit Errors

Modules can signal programmatic exits via WASI's `proc_exit`. This typically results in an error of type `sys.ExitError`.

```go
mod, err := r.Instantiate(ctx, wasmBinary)
if err != nil {
    if exitErr, ok := err.(*sys.ExitError); ok {
        fmt.Printf("Module exited with code: %d\n", exitErr.ExitCode())
        os.Exit(int(exitErr.ExitCode()))
    }
    log.Fatal(err)
}
```

Sources: [runtime.go:306-376]()

### Context Cancellation

With `RuntimeConfig.WithCloseOnContextDone(true)`, executing modules will be terminated when the associated Go context is cancelled or times out, avoiding blocking goroutines or leaking OS threads.

```go
config := wazero.NewRuntimeConfig().
    WithCloseOnContextDone(true)

r := wazero.NewRuntimeWithConfig(ctx, config)

// Create a context with timeout
ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
defer cancel()

mod, err := r.Instantiate(ctx, wasmBinary)
if err != nil {
    if exitErr, ok := err.(*sys.ExitError); ok {
        if exitErr.ExitCode() == sys.ExitCodeDeadlineExceeded {
            fmt.Println("Module timed out")
        }
    }
}
```

Sources: [config.go:149-172]()

### Validation Errors

Invalid WebAssembly binaries, feature mismatches, or memory limit violations cause compilation or instantiation errors at the API boundary:

```go
compiled, err := r.CompileModule(ctx, wasmBinary)
if err != nil {
    // Could be:
    // - Invalid WebAssembly binary
    // - Unsupported features
    // - Memory limits exceeded
    log.Fatal(err)
}
```

Sources: [runtime.go:228-266]()

## Engine Selection

wazero supports two WebAssembly execution engines:

```mermaid
graph TB
    Source["WebAssembly Source"]
    
    Auto["NewRuntimeConfig()<br/>(Auto-detect engine)"]
    Compiler["NewRuntimeConfigCompiler()<br/>(Explicit compiler)"]
    Interpreter["NewRuntimeConfigInterpreter()<br/>(Explicit interpreter)"]
    
    PlatformCheck{Platform Supported?}
    
    CompilerEngine["Wazevo Compiler<br/>High Performance<br/>amd64/arm64 only"]
    InterpreterEngine["Interpreter<br/>Universal<br/>All platforms"]
    
    Source --> Auto
    Source --> Compiler
    Source --> Interpreter
    
    Auto --> PlatformCheck
    Compiler --> PlatformCheck
    Interpreter --> InterpreterEngine
    
    PlatformCheck -->|Yes| CompilerEngine
    PlatformCheck -->|No| InterpreterEngine
    
    style CompilerEngine fill:#f9f9f9
    style InterpreterEngine fill:#f9f9f9
```

- **Auto** (default): chooses compiler on supported platforms (amd64, arm64), else interpreter.
- **Compiler**: use Wazevo compiler exclusively (panics on unsupported platforms).
- **Interpreter**: use interpreter exclusively (supported everywhere, slower).

Example:

```go
config := wazero.NewRuntimeConfigCompiler()
r := wazero.NewRuntimeWithConfig(ctx, config)
```

Sources: [config.go:173-246](), [runtime.go:146-191]()

## Common Patterns

### WASI Module Execution

WASI support enables POSIX-like functionality for Wasm modules:

```go
import (
    "github.com/tetratelabs/wazero"
    "github.com/tetratelabs/wazero/imports/wasi_snapshot_preview1"
)

ctx := context.Background()
r := wazero.NewRuntime(ctx)
defer r.Close(ctx)

// Instantiate WASI
wasi_snapshot_preview1.MustInstantiate(ctx, r)

// Configure module with stdio and filesystem
config := wazero.NewModuleConfig().
    WithStdout(os.Stdout).
    WithStderr(os.Stderr).
    WithFS(os.DirFS(".")).
    WithArgs("app", "arg1", "arg2")

wasmBinary, _ := os.ReadFile("app.wasm")
mod, err := r.InstantiateWithConfig(ctx, wasmBinary, config)
if err != nil {
    log.Fatal(err)
}
defer mod.Close(ctx)
```

Sources: [runtime.go:290-312]()

### Multiple Module Instances

Reuse compiled modules with different configurations:

```go
compiled, _ := r.CompileModule(ctx, wasmBinary)
defer compiled.Close(ctx)

var instances []api.Module
for i := 0; i < 10; i++ {
    config := wazero.NewModuleConfig().WithName("")
    mod, _ := r.InstantiateModule(ctx, compiled, config)
    instances = append(instances, mod)
}

for _, mod := range instances {
    mod.Close(ctx)
}
```

Sources: [config.go:499-509]()

### Shared Compilation Cache

Share compiled code across multiple runtimes using a `CompilationCache`:

```go
cache := wazero.NewCompilationCache()
defer cache.Close()

config := wazero.NewRuntimeConfig().
    WithCompilationCache(cache)

r1 := wazero.NewRuntimeWithConfig(ctx, config)
r2 := wazero.NewRuntimeWithConfig(ctx, config)

defer r1.Close(ctx)
defer r2.Close(ctx)

mod1, _ := r1.Instantiate(ctx, wasmBinary)
mod2, _ := r2.Instantiate(ctx, wasmBinary)
```

Sources: [config.go:115-137]()

---

This concludes the high-level user guide for wazero. For complete CLI flags and usage, see [CLI Usage](#2.1). For in-depth Go API usage, see [Go API](#2.2). For detailed configuration, see [Configuration](#2.3). For comprehensive host function implementation and patterns, see [Host Functions](#2.4).

Sources: [runtime.go](), [config.go](), [builder.go](), [api/wasm.go]()

---

