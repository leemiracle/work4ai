<!-- source: DeepWiki mcp.deepwiki.com · repo Jon-Becker/heimdall-rs · page 4 CLI Interface · fetched 2026-11-16 -->

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/decompile/src/core/mod.rs](crates/decompile/src/core/mod.rs)

</details>



## Purpose and Scope

The CLI Interface serves as the primary user interaction layer for heimdall-rs, providing command-line access to all analysis tools and utilities. This document covers the command-line interface architecture, command structure, argument processing, and output management. 

For detailed information about the underlying analysis engines that the CLI invokes, see [Core Components](#2). For configuration management details, see [Configuration System](#3.3). For installation and setup procedures, see [Installation & Setup](#1.2).

## CLI Architecture Overview

The heimdall CLI is implemented as a unified command-line interface that orchestrates access to all analysis modules through a subcommand-based architecture.

### High-Level CLI Architecture

```mermaid
graph TB
    subgraph "CLI Entry Point"
        main["main()<br/>crates/cli/src/main.rs"]
        args["Arguments<br/>clap::Parser"]
        subcommands["Subcommands<br/>enum variants"]
    end
    
    subgraph "Configuration Layer"
        config["Configuration::load()<br/>heimdall-config"]
        rpc_config["RPC URL Config"]
        api_keys["API Key Config<br/>OpenAI, Transpose"]
    end
    
    subgraph "Command Dispatch"
        match_cmd["Command Matcher<br/>args.sub match"]
        cmd_processors["Command Processors"]
    end
    
    subgraph "Analysis Modules"
        disassemble["heimdall_disassembler::disassemble"]
        decompile["heimdall_decompiler::decompile"] 
        decode["heimdall_decoder::decode"]
        cfg["heimdall_cfg::cfg"]
        dump["heimdall_dump::dump"]
        inspect["heimdall_inspect::inspect"]
    end
    
    subgraph "Output Management"
        output_path["build_output_path()"]
        print_less["print_with_less()"]
        file_write["write_file()"]
    end
    
    subgraph "Utility Commands"
        config_cmd["heimdall_config::config"]
        cache_cmd["heimdall_cache::cache"]
    end
    
    main --> args
    args --> subcommands
    main --> config
    
    subcommands --> match_cmd
    match_cmd --> cmd_processors
    
    cmd_processors --> disassemble
    cmd_processors --> decompile
    cmd_processors --> decode
    cmd_processors --> cfg
    cmd_processors --> dump
    cmd_processors --> inspect
    cmd_processors --> config_cmd
    cmd_processors --> cache_cmd
    
    cmd_processors --> output_path
    cmd_processors --> print_less
    cmd_processors --> file_write
    
    config --> rpc_config
    config --> api_keys
    rpc_config --> cmd_processors
    api_keys --> cmd_processors
```

Sources: [crates/cli/src/main.rs:1-317]()

## Command Structure

The CLI implements a subcommand-based interface where each major analysis function is accessible through dedicated subcommands.

### Subcommand Architecture

```mermaid
graph TB
    subgraph "Main Command"
        heimdall["heimdall<br/>Primary Binary"]
    end
    
    subgraph "Analysis Commands"
        disassemble["disassemble<br/>Subcommands::Disassemble"]
        decompile["decompile<br/>Subcommands::Decompile"]  
        decode["decode<br/>Subcommands::Decode"]
        cfg["cfg<br/>Subcommands::Cfg"]
        dump["dump<br/>Subcommands::Dump"]
        inspect["inspect<br/>Subcommands::Inspect"]
    end
    
    subgraph "Utility Commands"
        config["config<br/>Subcommands::Config"]
        cache["cache<br/>Subcommands::Cache"]
    end
    
    subgraph "Common Arguments"
        target["--target<br/>Contract address/bytecode"]
        rpc_url["--rpc-url<br/>Blockchain RPC endpoint"]
        output["--output<br/>Output destination"]
        name["--name<br/>Output file prefix"]
    end
    
    subgraph "Specialized Arguments"
        api_keys["API Keys<br/>--openai-api-key<br/>--transpose-api-key"]
        analysis_opts["Analysis Options<br/>--include-sol<br/>--include-yul<br/>--skip-resolving"]
        output_opts["Output Options<br/>--color-edges<br/>--llm-postprocess"]
    end
    
    heimdall --> disassemble
    heimdall --> decompile
    heimdall --> decode
    heimdall --> cfg
    heimdall --> dump
    heimdall --> inspect
    heimdall --> config
    heimdall --> cache
    
    disassemble --> target
    decompile --> target
    decode --> target
    cfg --> target
    dump --> target
    inspect --> target
    
    disassemble --> rpc_url
    decompile --> rpc_url
    decode --> rpc_url
    cfg --> rpc_url
    dump --> rpc_url
    inspect --> rpc_url
    
    disassemble --> output
    decompile --> output
    decode --> output
    cfg --> output
    dump --> output
    inspect --> output
    
    decompile --> api_keys
    decode --> api_keys
    inspect --> api_keys
    
    decompile --> analysis_opts
    cfg --> output_opts
```

Sources: [crates/cli/src/main.rs:42-305]()

## Command Processing Flow

Each subcommand follows a consistent processing pattern with configuration loading, argument validation, analysis execution, and output handling.

### Command Processing Pipeline

```mermaid
graph TD
    subgraph "Initialization"
        parse_args["Arguments::parse()<br/>clap parsing"]
        init_tracing["args.logs.init_tracing()<br/>Logging setup"]
        version_check["Remote version check<br/>tokio spawn"]
    end
    
    subgraph "Configuration Loading"
        load_config["Configuration::load()<br/>Load user config"]
        merge_config["Merge CLI args with config<br/>RPC URL, API keys"]
    end
    
    subgraph "Command Matching"
        match_sub["match args.sub<br/>Subcommand dispatch"]
    end
    
    subgraph "Per-Command Processing"
        validate_args["Argument validation<br/>Target, options"]
        call_analysis["Call analysis function<br/>await analysis_fn(cmd)"]
        handle_result["Process analysis result"]
    end
    
    subgraph "Output Processing"
        check_output["Check cmd.output<br/>'print' vs file path"]
        build_path["build_output_path()<br/>Generate file path"]
        print_output["print_with_less()<br/>Terminal output"]
        write_file["write_file()<br/>Save to disk"]
    end
    
    subgraph "Post-Processing"
        version_notify["Version update notification<br/>Bifrost integration"]
    end
    
    parse_args --> init_tracing
    init_tracing --> version_check
    version_check --> load_config
    
    load_config --> merge_config
    merge_config --> match_sub
    
    match_sub --> validate_args
    validate_args --> call_analysis
    call_analysis --> handle_result
    
    handle_result --> check_output
    check_output --> build_path
    check_output --> print_output
    build_path --> write_file
    
    print_output --> version_notify
    write_file --> version_notify
```

Sources: [crates/cli/src/main.rs:26-41](), [crates/cli/src/main.rs:42-305](), [crates/cli/src/main.rs:306-317]()

## Configuration Management

The CLI integrates with the configuration system to provide default values for common parameters and API keys.

### Configuration Integration Pattern

Each subcommand follows this pattern for configuration integration:

| Configuration Field | CLI Override | Default Behavior |
|---------------------|--------------|------------------|
| `rpc_url` | `--rpc-url` | Use config value if CLI arg is empty |
| `openai_api_key` | `--openai-api-key` | Use config value if CLI arg is empty |
| `transpose_api_key` | `--transpose-api-key` | Use config value if CLI arg is empty |

**Example Configuration Loading Pattern:**
```rust
// Pattern used across all subcommands
if cmd.rpc_url.as_str() == "" {
    cmd.rpc_url = configuration.rpc_url;
}
```

Sources: [crates/cli/src/main.rs:44-47](), [crates/cli/src/main.rs:77-85](), [crates/cli/src/main.rs:152-160]()

## Output Management

The CLI provides flexible output handling supporting both terminal display and file output with automatic path generation.

### Output Handling Architecture

```mermaid
graph TB
    subgraph "Output Decision Logic"
        check_output_mode["Check cmd.output value"]
        print_mode["output == 'print'"]
        file_mode["output != 'print'"]
    end
    
    subgraph "Print Mode Pipeline"
        format_output["Format output<br/>JSON, assembly, source"]
        print_with_less["print_with_less()<br/>Terminal pager"]
    end
    
    subgraph "File Mode Pipeline"
        build_filename["Generate filename<br/>name prefix + default"]
        build_output_path["build_output_path()<br/>target + rpc + filename"]
        write_to_file["write_file()<br/>Disk persistence"]
    end
    
    subgraph "File Output Examples"
        asm_file["disassembled.asm<br/>Assembly output"]
        abi_file["abi.json<br/>Contract ABI"]
        sol_file["decompiled.sol<br/>Solidity source"]
        yul_file["decompiled.yul<br/>Yul source"]
        cfg_file["cfg.dot<br/>GraphViz DOT"]
        dump_file["dump.csv<br/>Storage CSV"]
        trace_file["decoded_trace.json<br/>Transaction trace"]
    end
    
    check_output_mode --> print_mode
    check_output_mode --> file_mode
    
    print_mode --> format_output
    format_output --> print_with_less
    
    file_mode --> build_filename
    build_filename --> build_output_path
    build_output_path --> write_to_file
    
    write_to_file --> asm_file
    write_to_file --> abi_file
    write_to_file --> sol_file
    write_to_file --> yul_file
    write_to_file --> cfg_file
    write_to_file --> dump_file
    write_to_file --> trace_file
```

### Output Path Generation

The `build_output_path` function creates organized directory structures based on target and RPC URL:

**Filename Generation Pattern:**
```rust
// Example from decompile command
let mut abi_filename: String = "abi.json".to_string();
let given_name = cmd.name.as_str();

if !given_name.is_empty() {
    abi_filename = format!("{given_name}-{abi_filename}");
}
```

Sources: [crates/cli/src/main.rs:61-73](), [crates/cli/src/main.rs:102-148](), [crates/cli/src/main.rs:165-175]()

## Command-Specific Processing

Each analysis command has specialized processing logic while following the common patterns:

### Analysis Command Processing Table

| Command | Primary Function | Input Processing | Output Formats |
|---------|-----------------|------------------|----------------|
| `disassemble` | `heimdall_disassembler::disassemble()` | Bytecode target | `.asm` assembly |
| `decompile` | `heimdall_decompiler::decompile()` | Contract/bytecode | `.json` ABI, `.sol`/`.yul` source |
| `decode` | `heimdall_decoder::decode()` | Calldata/transaction | `.json` decoded data |
| `cfg` | `heimdall_cfg::cfg()` | Contract/bytecode | `.dot` GraphViz |
| `dump` | `heimdall_dump::dump()` | Contract address | `.csv` storage dump |
| `inspect` | `heimdall_inspect::inspect()` | Transaction hash | `.json` trace analysis |

### Error Handling Pattern

All commands follow this error handling pattern:
```rust
let result = analysis_function(cmd.clone())
    .await
    .map_err(|e| eyre!("failed to {}: {}", operation, e))?;
```

Sources: [crates/cli/src/main.rs:57-59](), [crates/cli/src/main.rs:98-100](), [crates/cli/src/main.rs:162-163](), [crates/cli/src/main.rs:190](), [crates/cli/src/main.rs:221-222](), [crates/cli/src/main.rs:267-269]()

---

