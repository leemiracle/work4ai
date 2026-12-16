<!-- source: DeepWiki mcp.deepwiki.com · repo google/bloaty · page 5 Custom Data Sources · fetched 2026-11-16 -->

# Custom Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/using.md](doc/using.md)
- [regen-readme.py](regen-readme.py)
- [src/bloaty.cc](src/bloaty.cc)
- [src/bloaty.proto](src/bloaty.proto)
- [src/bloaty_package.bloaty](src/bloaty_package.bloaty)
- [tests/README.md](tests/README.md)

</details>



Custom data sources in Bloaty McBloatface allow you to define specialized views of binary size data by transforming the output from built-in data sources. While Bloaty provides several built-in data sources (like sections, segments, symbols, etc.), custom data sources let you transform these using regular expressions to create more meaningful categorizations for your specific analysis needs.

## Purpose and Mechanism

Custom data sources transform the labels of existing data sources using regular expression patterns and replacements. This is particularly useful when you want to:

1. Group related elements together (like grouping files by library/package)
2. Simplify complex labels for better readability
3. Extract specific components from verbose labels
4. Create domain-specific views of the binary size data

The diagram below illustrates how custom data sources work:

```mermaid
flowchart TD
    subgraph "Input Data"
        BS["Built-in Data Source\ne.g. compileunits"]
    end
    
    subgraph "Custom Data Source Definition"
        NAME["name: 'custom_name'"]
        BASE["base_data_source: 'compileunits'"]
        R1["rewrite: { pattern, replacement }"]
        R2["rewrite: { pattern, replacement }"]
        R3["rewrite: { pattern, replacement }"]
    end
    
    subgraph "Processing"
        NM["NameMunger\napplies regex transformations"]
    end
    
    subgraph "Output"
        CS["Custom Data Source\ntransformed labels"]
    end
    
    BS --> NM
    NAME --> CS
    BASE --> NM
    R1 --> NM
    R2 --> NM
    R3 --> NM
    NM --> CS
```

Sources: [src/bloaty.cc:203-222](), [src/bloaty.proto:83-106]()

## How Custom Data Sources Work

When you define a custom data source, you're creating a new view that:

1. Takes input from a built-in data source
2. Applies a series of regex transformations to the labels
3. Presents the transformed results in Bloaty's output

The following diagram shows the detailed flow of data through a custom data source:

```mermaid
sequenceDiagram
    participant User
    participant Options as "Options\nProto"
    participant Bloaty as "BloatyMain"
    participant Base as "Base Data Source"
    participant NameMunger as "NameMunger"
    participant Custom as "Custom Data Source"
    participant Output as "RollupOutput"
    
    User->>Options: Define custom_data_source
    Options->>Bloaty: Load configuration
    Bloaty->>Base: Collect raw data
    Base->>Bloaty: Return raw labels
    
    loop For each label
        Bloaty->>NameMunger: Munge(label)
        NameMunger->>NameMunger: Try each regex in order
        NameMunger->>Custom: Return transformed label
    end
    
    Custom->>Output: Rollup transformed data
    Output->>User: Display hierarchical results
```

Sources: [src/bloaty.cc:1080-1195]()

## Defining Custom Data Sources

Custom data sources are defined using Protocol Buffers format, either in a configuration file or using the API. Each custom data source requires three components:

1. **name**: A unique identifier for the new data source
2. **base_data_source**: The built-in data source to transform (must be a built-in source, not another custom source)
3. **rewrite rules**: One or more regex pattern/replacement pairs

Here's the structure of a custom data source definition:

```
custom_data_source: {
  name: "your_custom_source"
  base_data_source: "built_in_source"
  
  rewrite: {
    pattern: "regex_pattern"
    replacement: "replacement_text"
  }
  
  rewrite: {
    pattern: "another_pattern"
    replacement: "another_replacement"
  }
  
  // More rewrite rules as needed
}
```

The regex patterns follow [RE2 syntax](https://github.com/google/re2/wiki/Syntax), and the replacement can reference capture groups using `\1`, `\2`, etc. The rules are applied in order, and processing stops at the first matching rule.

Sources: [src/bloaty.proto:83-106](), [doc/using.md:644-686]()

## Rewrite Rule Processing

The core of custom data sources is the `NameMunger` class, which applies regex transformations to labels:

```mermaid
classDiagram
    class NameMunger {
        -vector~pair~ReImpl*,string~~ regexes_
        +AddRegex(string regex, string replacement)
        +Munge(string_view name) const: string
    }
    
    class RangeSink {
        -vector~pair~DualMap*,NameMunger*~~ outputs_
        +AddOutput(DualMap* map, NameMunger* munger)
        +AddFileRange(const char* analyzer, string_view name, uint64_t offset, uint64_t size)
    }
    
    NameMunger --> RangeSink: Used by
```

When processing a label:
1. Each regex is tried in order
2. When a match is found, the pattern is replaced with the replacement text
3. Capture groups from the pattern can be referenced in the replacement
4. If no pattern matches, the original label is used

Sources: [src/bloaty.cc:203-222]()

## Example: Grouping by Package

A common use case is grouping compile units by package or library. For example, the `bloaty_package` custom data source groups source files into packages:

```
custom_data_source: {
  name: "bloaty_package"
  base_data_source: "compileunits"

  rewrite: {
    pattern: "^(\\.\\./)?src"
    replacement: "src"
  }
  rewrite: {
    pattern: "^(\\.\\./)?(third_party/\\w+)"
    replacement: "\\2"
  }
}
```

This transforms compile unit paths like:
- `third_party/protobuf/src/google/protobuf/descriptor.cc` → `third_party/protobuf`
- `src/bloaty.cc` → `src`

When applied, this gives a much clearer breakdown by dependency:

Before (raw compileunits):
```
  17.2%  5.08Mi   4.3%   295Ki    third_party/protobuf/src/google/protobuf/descriptor.cc
   7.3%  2.14Mi   2.6%   179Ki    third_party/protobuf/src/google/protobuf/descriptor.pb.cc
   4.6%  1.36Mi   1.1%  78.4Ki    third_party/protobuf/src/google/protobuf/text_format.cc
   ...
```

After (with bloaty_package):
```
  56.6%  16.7Mi  16.6%  1.11Mi    third_party/protobuf
  24.9%  7.35Mi  68.5%  4.58Mi    third_party/capstone
   9.4%  2.77Mi   3.2%   221Ki    third_party/re2
   4.6%  1.36Mi   4.1%   280Ki    src
   ...
```

Sources: [src/bloaty_package.bloaty:1-13](), [doc/using.md:687-732]()

## Using Custom Data Sources

You can use custom data sources in two ways:

1. **Configuration file**: Define custom sources in a config file and load with `-c`:
   ```
   $ bloaty -c your_config.bloaty -d your_custom_source binary
   ```

2. **Hierarchical analysis**: Combine custom sources with other sources for deeper insight:
   ```
   $ bloaty -c your_config.bloaty -d your_custom_source,symbols binary
   ```

The configuration file is a Protocol Buffer text format file containing the `Options` message defined in `src/bloaty.proto`.

Custom data sources are particularly useful for:
- Grouping code by team or component
- Identifying third-party contributions to binary size
- Creating organizational views of your codebase
- Focusing on specific parts of your binary

Sources: [doc/using.md:333-345](), [doc/using.md:706-785]()

## Implementation Details

Internally, Bloaty implements custom data sources using the following components:

1. **Options Proto**: Defines the custom data source structure
2. **NameMunger**: Applies regex patterns to labels
3. **RangeSink**: Collects and transforms the data
4. **Rollup**: Aggregates the transformed data

When a range is added:
1. The original label comes from the base data source
2. Each custom data source has a NameMunger with its rewrite rules
3. The label is transformed by the NameMunger's `Munge()` method
4. The transformed label is used when adding the range to the output

```mermaid
flowchart LR
    subgraph "RangeSink"
        direction TB
        AR["AddFileRange()"]
        AV["AddVMRange()"]
    end
    
    subgraph "For each output"
        direction TB
        NM["NameMunger"]
        DM["DualMap"]
    end
    
    AR --> NM
    AV --> NM
    NM -->|"transformed\nlabel"| DM
    
    subgraph "Label transformation"
        direction TB
        L1["Original: third_party/protobuf/src/descriptor.cc"]
        L2["Transformed: third_party/protobuf"]
    end
    
    NM --> L1
    L1 -->|"Apply regex\nrules"| L2
```

Sources: [src/bloaty.cc:1080-1195](), [src/bloaty.cc:203-222]()

## Best Practices

When creating custom data sources, consider these best practices:

1. **Start with the right base source**: Choose a base data source that contains the information you need (e.g., `compileunits` for file grouping, `symbols` for function grouping)

2. **Test your regexes**: Regex patterns can be tricky; test them separately before using in Bloaty

3. **Order matters**: Patterns are tried in order, so put more specific patterns first

4. **Use capture groups**: Use `\1`, `\2` etc. in replacements to preserve parts of the original label

5. **Keep it simple**: Too many complex rewrite rules can be hard to maintain

6. **Document your custom sources**: Add comments to explain the purpose of each source and pattern

7. **Combine with hierarchical analysis**: For deeper insights, use your custom source with another data source, like `-d custom_source,symbols`

Sources: [doc/using.md:644-785]()

## See Also

For information about built-in data sources that can serve as the base for your custom data sources, see [Data Sources](#3) in the Bloaty documentation.

For an example of how to use configuration files for larger Bloaty analyses, see [Configuration Files](#8) in the command-line interface documentation.

---

