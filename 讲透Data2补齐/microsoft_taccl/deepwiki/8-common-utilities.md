<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/taccl · page 8 Common Utilities · fetched 2026-11-22 -->

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taccl/cli/common.py](taccl/cli/common.py)

</details>



This page documents the common utility functions used throughout the TACCL codebase. These utilities provide reusable functionality for handling file I/O, command-line arguments, topology processing, and matrix manipulations that support TACCL's core operations.

For information about how these utilities are used in specific CLI commands, see [Command-Line Interface](#4).

## Utility Categories

The common utilities in TACCL can be categorized into several functional groups:

```mermaid
graph TD
    U["Common Utilities"]
    NH["Name Handling"]
    FD["File and Directory Operations"]
    CLA["Command-line Argument Handling"]
    VP["Value Parsing"]
    MM["Matrix Manipulation"]
    TP["Topology Processing"]
    
    U --> NH
    U --> FD
    U --> CLA
    U --> VP
    U --> MM
    U --> TP
    
    NH --> LN["_legalize_sccl_name()"]
    NH --> NSO["name_sccl_object()"]
    
    FD --> VOD["_validate_output_directory()"]
    FD --> HWTD["_handle_write_to_directory()"]
    
    CLA --> AOF["add_output_file()"]
    CLA --> AOA["add_output_algorithm()"]
    CLA --> AOT["add_output_topology()"]
    CLA --> AOSO["add_output_sccl_objects()"]
    CLA --> AIA["add_input_algorithm()"]
    CLA --> AI["add_instance()"]
    CLA --> MCC["make_cmd_category()"]
    
    VP --> PF["parse_fraction()"]
    
    MM --> MLM["_multiply_link_matrix()"]
    MM --> DBAA["_div_beta_add_alpha()"]
    MM --> FL["_filter_links()"]
    MM --> FI["_filter_invbws()"]
    
    TP --> PAGT["parse_and_get_topo()"]
```

Sources: [taccl/cli/common.py:1-364]()

## Name Handling Utilities

These utilities manage the naming conventions used for TACCL serialized objects.

### _legalize_sccl_name()

Transforms a name into a valid format for SCCL object filenames by replacing problematic characters:
- Replaces parentheses with periods
- Removes equals signs
- Replaces commas with periods

Sources: [taccl/cli/common.py:15-20]()

### name_sccl_object()

Generates a standardized filename for an SCCL object based on its name and an optional file ending.

Sources: [taccl/cli/common.py:22-23]()

## File and Directory Utilities

These utilities handle file system operations for TACCL outputs.

### _validate_output_directory()

Checks if a specified directory exists and is actually a directory. If the validation fails, it exits with an error message.

Sources: [taccl/cli/common.py:25-31]()

### _handle_write_to_directory()

Writes content to a file in a specified directory with the following features:
- Checks if the output file already exists
- Supports force overwriting with a flag
- Handles error conditions (e.g., output path is a directory)
- Provides user feedback about write operations

Sources: [taccl/cli/common.py:33-47]()

## Command-line Argument Handling Utilities

These utilities provide standardized argument parsing for TACCL's CLI commands.

```mermaid
graph TD
    PARSER["ArgumentParser"]
    
    PARSER --> AOF["add_output_file()"]
    PARSER --> AIA["add_input_algorithm()"]
    PARSER --> AI["add_instance()"]
    
    AOF --> |"Returns"| VAL_FUNC["validate_args Function"]
    AOF --> |"Returns"| HANDLE_FUNC["handle Function"]
    
    AIA --> |"Returns"| READ_FUNC["read_algorithm Function"]
    
    AI --> |"Returns"| INST_FUNC["handle_instance Function"]
    
    ARGS["Parsed Arguments"] --> VAL_FUNC
    ARGS --> READ_FUNC
    ARGS --> INST_FUNC
    ARGS --> HANDLE_FUNC
    
    ALG["Algorithm Result"] --> HANDLE_FUNC
    
    READ_FUNC --> |"Returns"| INPUT_ALG["Input Algorithm"]
    INST_FUNC --> |"Returns"| INSTANCE["Configuration Instance"]
    
    HANDLE_FUNC --> |"Writes"| OUTPUT["Output File"]
```

Sources: [taccl/cli/common.py:49-192]()

The following table summarizes the command-line argument utilities:

| Utility Function | Purpose | Returns |
|------------------|---------|---------|
| `add_output_file()` | Adds arguments for specifying output files or directories | `(validate_args, handle)` functions |
| `add_output_algorithm()` | Extends file output for algorithm objects | `(validate_args, handle)` functions |
| `add_output_topology()` | Extends file output for topology objects | `(validate_args, handle)` functions |
| `add_output_sccl_objects()` | Adds arguments for directory output of multiple objects | `(validate_args, handle)` functions |
| `add_input_algorithm()` | Adds arguments for specifying input algorithm files | Read function |
| `add_instance()` | Adds arguments for execution instance parameters | Instance creation function |
| `make_cmd_category()` | Creates a category of subcommands | Command handler function |

Sources: [taccl/cli/common.py:49-192]()

### add_instance()

This particularly important utility adds standardized command-line arguments for configuring execution instances:
- `--steps`: Number of execution steps
- `--rounds`: Total number of rounds (must be ≥ steps)
- `--chunks`: Number of data chunks
- `--pipeline`: Pipeline depth (optional)
- `--extra-memory`: Additional memory buffers (optional)
- `--allow-exchange`: Flag to allow data exchange operations

Sources: [taccl/cli/common.py:135-162]()

## Value Parsing Utilities

### parse_fraction()

Parses a string that represents either an integer or a fraction (in the format "numerator/denominator") into a numeric value:
- Returns an integer if the input can be parsed as one
- Returns a `Fraction` object if the input is in fraction format

Sources: [taccl/cli/common.py:164-173]()

## Matrix Manipulation Utilities

These utilities handle matrix operations needed for topology processing.

```mermaid
graph TD
    LINKS["Link Matrix"]
    FACTOR["Factor Matrix"]
    ALPHA["Alpha Value"]
    BETAS["Beta Matrix"]
    CONN["Connection Map"]
    INVBWS["Inverse Bandwidth Matrix"]
    
    LINKS --> MLM["_multiply_link_matrix()"]
    FACTOR --> MLM
    MLM --> NEW_LINKS["New Link Matrix"]
    
    ALPHA --> DBAA["_div_beta_add_alpha()"]
    BETAS --> DBAA
    FACTOR --> DBAA
    DBAA --> NEW_BETAS["New Beta Matrix"]
    DBAA --> NEW_INVBWS["New Inverse BW Matrix"]
    
    LINKS --> FL["_filter_links()"]
    CONN --> FL
    FL --> FILTERED_LINKS["Filtered Link Matrix"]
    
    INVBWS --> FI["_filter_invbws()"]
    CONN --> FI
    FI --> SCALED_INVBWS["Scaled Inverse BW Matrix"]
```

Sources: [taccl/cli/common.py:194-223]()

The following table summarizes these utilities:

| Utility Function | Purpose | Input | Output |
|------------------|---------|-------|--------|
| `_multiply_link_matrix()` | Element-wise multiplication of matrices | `links`, `factor_matrix` | New link matrix |
| `_div_beta_add_alpha()` | Divide beta values and add alpha | `alpha`, `betas`, `factor_matrix` | `(new_betas, new_invbws)` |
| `_filter_links()` | Filter links based on connection map | `links`, `conn` | Filtered link matrix |
| `_filter_invbws()` | Filter and scale inverse bandwidths | `invbws`, `conn` | Scaled invbw matrix |

Sources: [taccl/cli/common.py:194-223]()

## Topology Processing Utilities

### parse_and_get_topo()

This is one of the most complex and important utility functions in TACCL. It parses a communication sketch file and combines it with a node topology to produce a complete TACCL topology and route sketch.

```mermaid
graph TD
    NT["NodeTopology Input"]
    CSF["Communication Sketch File Input"]
    
    NT --> PAGT["parse_and_get_topo()"]
    CSF --> PAGT
    
    PAGT --> PARSE["Parse Sketch JSON"]
    PARSE --> |"Extract"| COPIES["Number of Nodes"]
    PARSE --> |"Extract"| NGPUS["GPUs per Node"]
    
    PARSE --> STRAT["Determine Intranode Strategy"]
    
    STRAT --> |"switch"| SWITCH["Process Switch Strategy"]
    STRAT --> |"maxmin/minmax"| MAXMIN["Process MaxMin Strategy"]
    STRAT --> |"none"| NONE["No Intranode Strategy"]
    
    SWITCH --> |"Update"| LINKS["Link Matrix"]
    SWITCH --> |"Update"| BW["Bandwidth Values"]
    
    COPIES --> |"multi-node"| INTER["Setup Internode Communication"]
    INTER --> |"Update"| REMOTE["Remote Communication Parameters"]
    
    REMOTE --> RS["Create RouteSketch"]
    LINKS --> TT["Create TACCLTopology"]
    BW --> TT
    
    RS --> RETURN["Return Topology, RouteSketch"]
    TT --> RETURN
```

The function performs the following key operations:
1. Loads and processes the communication sketch JSON
2. Handles different intranode communication strategies:
   - `switch`: Processes switch-based communication with bandwidth splitting
   - `maxmin`/`minmax`: Uses min/max-based strategies
   - `none`: No specific intranode strategy
3. Configures internode communication for multi-node setups
4. Adjusts bandwidth parameters based on connection patterns
5. Creates appropriate `TACCLTopology` and `RouteSketch` objects

Sources: [taccl/cli/common.py:227-364]()

## Integration with TACCL Commands

The common utilities are integrated into the TACCL CLI commands as shown below:

```mermaid
graph TD
    TM["TACCL Main __main__.py"]
    TS["taccl solve cli/solve.py"]
    TN["taccl ncclize cli/ncclize.py"]
    TC["taccl combine cli/combine.py"]
    
    CU["Common Utilities cli/common.py"]
    
    TM --> TS
    TM --> TN
    TM --> TC
    
    CU --> TS
    CU --> TN
    CU --> TC
    
    TS --> |"Uses"| AOF1["add_output_file()"]
    TS --> |"Uses"| PAGT["parse_and_get_topo()"]
    
    TN --> |"Uses"| AIA1["add_input_algorithm()"]
    TN --> |"Uses"| AOF2["add_output_file()"]
    
    TC --> |"Uses"| AIA2["add_input_algorithm()"]
    TC --> |"Uses"| AOF3["add_output_file()"]
```

Sources: [taccl/cli/common.py:49-192]()

## Example Usage Patterns

### Command-line Argument Handling

Example of how command-line argument utilities are used in a TACCL command:

```python
# Create a parser for the command
parser = subparsers.add_parser('example')

# Add output file handling
validate_output, handle_output = add_output_algorithm(parser)

# Add input algorithm handling
read_algorithm = add_input_algorithm(parser)

# Add instance configuration
handle_instance = add_instance(parser)

def handle_command(args):
    # Validate output arguments
    validate_output(args)
    
    # Read input algorithm
    algorithm = read_algorithm(args)
    
    # Create instance
    instance = handle_instance(args)
    
    # Process algorithm with instance
    result = process_algorithm(algorithm, instance)
    
    # Handle output
    handle_output(args, result)
```

### Topology Processing

Example of how `parse_and_get_topo()` is typically used:

```python
# Load node topology
node_topology = load_node_topology(topology_file)

# Open communication sketch file
with open(sketch_file, 'r') as f:
    # Parse topology and get route sketch
    topology, route_sketch = parse_and_get_topo(node_topology, f)

# Use the topology and route sketch for algorithm generation
```

## Conclusion

The common utilities in TACCL provide essential, reusable functionality across the codebase. By centralizing these utilities, TACCL maintains consistency in its interface and behavior while reducing code duplication. These utilities handle tasks ranging from simple file operations to complex topology processing, making them a critical foundation for TACCL's operation.

---

