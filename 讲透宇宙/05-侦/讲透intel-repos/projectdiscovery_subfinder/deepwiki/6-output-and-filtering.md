<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 6 Output and Filtering · fetched 2026-11-19 -->

# Output and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/resolve/client.go](pkg/resolve/client.go)
- [pkg/resolve/resolve.go](pkg/resolve/resolve.go)
- [pkg/runner/initialize.go](pkg/runner/initialize.go)
- [pkg/runner/outputter.go](pkg/runner/outputter.go)

</details>



This document provides an overview of subfinder's output customization and result filtering capabilities. It explains how discovered subdomains can be filtered during enumeration and how results are formatted before being written to output destinations.

For detailed documentation on specific output format options (JSON, IP inclusion, source collection), see [Output Formats](#6.1). For in-depth coverage of pattern-based filtering and matching capabilities, see [Filtering and Matching](#6.2).

## Purpose and Scope

Subfinder provides two primary mechanisms for controlling enumeration results:

1.  **Filtering**: Controls which subdomains are included or excluded during enumeration based on patterns
2.  **Output Formatting**: Controls how results are structured and where they are written

These mechanisms operate at different stages of the enumeration pipeline, with filtering occurring during subdomain discovery and output formatting occurring after deduplication and optional resolution.

## Output and Filtering Pipeline

The following diagram illustrates how filtering and output formatting integrate into subfinder's enumeration workflow:

```mermaid
flowchart TB
    PassiveResults["Passive Results<br/>subscraping.Result"]
    Filter["filterAndMatchSubdomain()<br/>Match/Filter Logic"]
    UniqueMap["uniqueMap<br/>map[string]resolve.HostEntry"]
    SourceMap["sourceMap<br/>map[string]map[string]struct{}"]
    OptionalResolution{"RemoveWildcard?"}
    ResolutionPool["resolve.ResolutionPool<br/>DNS Resolution"]
    FoundResults["foundResults<br/>map[string]resolve.Result"]
    
    OutputWriter["OutputWriter<br/>runner.NewOutputWriter()"]
    FormatChoice{"Output Format?"}
    WriteHostIP["WriteHostIP()<br/>-oI flag"]
    WriteHostNoWildcard["WriteHostNoWildcard()<br/>-nW flag"]
    WriteSourceHost["WriteSourceHost()<br/>-cs flag"]
    WriteHost["WriteHost()<br/>default"]
    
    OutputDest["Output Destinations<br/>io.Writer[]<br/>stdout, file, directory"]
    
    PassiveResults --> Filter
    Filter -->|"pass"| UniqueMap
    Filter -->|"pass"| SourceMap
    Filter -->|"reject"| Skip["Skipped<br/>skippedCounts"]
    
    UniqueMap --> OptionalResolution
    OptionalResolution -->|"Yes"| ResolutionPool
    OptionalResolution -->|"No"| OutputWriter
    ResolutionPool --> FoundResults
    FoundResults --> OutputWriter
    
    OutputWriter --> FormatChoice
    FormatChoice -->|"HostIP=true"| WriteHostIP
    FormatChoice -->|"RemoveWildcard=true"| WriteHostNoWildcard
    FormatChoice -->|"CaptureSources=true"| WriteSourceHost
    FormatChoice -->|"default"| WriteHost
    
    WriteHostIP --> OutputDest
    WriteHostNoWildcard --> OutputDest
    WriteSourceHost --> OutputDest
    WriteHost --> OutputDest
```

**Diagram: Output and Filtering Pipeline** - Shows the flow from passive results through filtering, optional resolution, and output formatting stages. Filtering occurs early to reject unwanted subdomains, while output formatting determines the final structure and destination of results.

Sources: [pkg/runner/outputter.go:78-245]()

## Filtering Stage

Subdomain filtering occurs during the passive enumeration phase, as each subdomain is discovered from external sources. The `filterAndMatchSubdomain` function applies two types of regex-based filters:

| Filter Type | Flag | Behavior |
|-------------|------|----------|
| **Filter** | `-f`, `-filter` | Excludes subdomains matching the pattern (blacklist) |
| **Match** | `-m`, `-match` | Includes only subdomains matching the pattern (whitelist) |

### Filter Processing Logic

The filtering logic operates with the following precedence:

```mermaid
flowchart TD
    Start["Subdomain Input"]
    HasFilter{"filterRegexes<br/>exists?"}
    FilterMatch{"Matches<br/>filter pattern?"}
    Reject["Return false<br/>Subdomain rejected"]
    
    HasMatch{"matchRegexes<br/>exists?"}
    MatchCheck{"Matches<br/>match pattern?"}
    Accept["Return true<br/>Subdomain accepted"]
    
    Start --> HasFilter
    HasFilter -->|"Yes"| FilterMatch
    HasFilter -->|"No"| HasMatch
    FilterMatch -->|"Yes"| Reject
    FilterMatch -->|"No"| HasMatch
    
    HasMatch -->|"Yes"| MatchCheck
    HasMatch -->|"No"| Reject
    MatchCheck -->|"Yes"| Accept
    MatchCheck -->|"No"| Reject
```

**Diagram: Filtering Decision Logic** - Filter regexes take precedence and immediately reject matching subdomains. If no filters reject the subdomain, match regexes (if present) determine acceptance. Without match regexes, all non-filtered subdomains are accepted.

The implementation is found in the `filterAndMatchSubdomain` function.

Sources: [pkg/runner/outputter.go:78-245]()

## Output Formatting Stage

After filtering and optional resolution, the `OutputWriter` component formats results based on configuration flags. The output format is determined by a combination of boolean flags. The `runner.OutputWriter` struct [pkg/runner/outputter.go:17-19]() handles the various output formats.

### Output Format Decision Tree

```mermaid
flowchart TD
    Start["OutputWriter<br/>NewOutputWriter(JSON)"]
    CheckHostIP{"options.HostIP<br/>(-oI flag)?"}
    CheckWildcard{"options.RemoveWildcard<br/>(-nW flag)?"}
    CheckSources{"options.CaptureSources<br/>(-cs flag)?"}
    
    WriteHostIP["WriteHostIP()<br/>domain + IP + host"]
    WriteHostNoWildcard["WriteHostNoWildcard()<br/>domain + host<br/>from foundResults"]
    WriteSourceHost["WriteSourceHost()<br/>domain + host + sources"]
    WriteHost["WriteHost()<br/>domain + host<br/>from uniqueMap"]
    
    Start --> CheckHostIP
    CheckHostIP -->|"true"| WriteHostIP
    CheckHostIP -->|"false"| CheckWildcard
    CheckWildcard -->|"true"| WriteHostNoWildcard
    CheckWildcard -->|"false"| CheckSources
    CheckSources -->|"true"| WriteSourceHost
    CheckSources -->|"false"| WriteHost
```

**Diagram: Output Format Selection** - The `OutputWriter` selects an appropriate write method based on flag configuration. Priority: HostIP → RemoveWildcard → CaptureSources → Default.

Sources: [pkg/runner/outputter.go:78-245]()

### Output Method Comparison

The `OutputWriter` struct provides methods for writing different output formats:

| Method | Conditions | Input Data | Output Fields |
|--------|------------|------------|---------------|
| `WriteHostIP` | `-oI` flag set | `map[string]resolve.Result` | Host, IP, Input, Source, WildcardCertificate |
| `WriteHostNoWildcard` | `-nW` flag set, no `-oI` | `map[string]resolve.Result` | Host, Input, Source, WildcardCertificate |
| `WriteSourceHost` | `-cs` flag set, passive mode | `map[string]map[string]struct{}` | Host, Input, Sources |
| `WriteHost` | Default (passive mode) | `map[string]resolve.HostEntry` | Host, Input, Source, WildcardCertificate |

The output format (plain text vs JSON) is controlled by the `JSON` field of the `OutputWriter` struct [pkg/runner/outputter.go:18](), which is set based on the `-oJ` flag. The `NewOutputWriter` function [pkg/runner/outputter.go:44-46]() initializes this.

Sources: [pkg/runner/outputter.go:17-46](), [pkg/runner/outputter.go:78-245]()

## Data Structures for Output

The enumeration process maintains multiple data structures that serve different output scenarios:

```mermaid
graph TB
    subgraph "Enumeration Phase"
        PassiveResult["subscraping.Result<br/>{Type, Source, Value, Error}"]
        
        UniqueMap["uniqueMap<br/>map[string]resolve.HostEntry<br/>Key: subdomain<br/>Value: {Domain, Host, Source}"]
        
        SourceMap["sourceMap<br/>map[string]map[string]struct{}<br/>Key: subdomain<br/>Value: set of source names"]
        
        SkippedCounts["skippedCounts<br/>map[string]int<br/>Key: source name<br/>Value: skip count"]
    end
    
    subgraph "Resolution Phase (Optional)"
        ResolutionTask["resolve.HostEntry<br/>{Domain, Host, Source}"]
        
        ResolutionResult["resolve.Result<br/>{Type, Host, IP, Source, Error}"]
        
        FoundResults["foundResults<br/>map[string]resolve.Result<br/>Key: host<br/>Value: resolved result"]
    end
    
    PassiveResult -->|"filtered"| UniqueMap
    PassiveResult -->|"track sources"| SourceMap
    PassiveResult -->|"duplicates"| SkippedCounts
    
    UniqueMap -->|"RemoveWildcard=true"| ResolutionTask
    ResolutionTask -->|"resolves"| ResolutionResult
    ResolutionResult -->|"store"| FoundResults
```

**Diagram: Output Data Structures** - Shows the key maps that store enumeration results. `uniqueMap` and `sourceMap` are used for passive-only output, while `foundResults` is populated when active resolution is enabled.

Sources: [pkg/resolve/resolve.go:28-34](), [pkg/resolve/resolve.go:36-44]()

### Data Structure Usage

| Structure | Type | Purpose | Used By |
|-----------|------|---------|---------|
| `resolve.HostEntry` | `struct` | Defines a host with its source | Used in `ResolutionPool` tasks [pkg/resolve/resolve.go:29-34]() |
| `resolve.Result` | `struct` | Contains the result for a host resolution | Used in `ResolutionPool` results [pkg/resolve/resolve.go:36-44]() |
| `jsonSourceResult` | `struct` | JSON output format for host and source | `writeJSONHost` [pkg/runner/outputter.go:176-188]() |
| `jsonSourceIPResult` | `struct` | JSON output format for host, IP, and source | `writeJSONHostIP` [pkg/runner/outputter.go:113-130]() |
| `jsonSourcesResult` | `struct` | JSON output format for host and multiple sources | `writeSourceJSONHost` [pkg/runner/outputter.go:201-221]() |

The `skippedCounts` map is used to adjust source statistics to exclude subdomains that were filtered out or duplicated.

Sources: [pkg/resolve/resolve.go:28-44](), [pkg/runner/outputter.go:21-41]()

## Output Destinations

Results are written to one or more `io.Writer` destinations. The `OutputWriter` methods, such as `WriteHostIP` [pkg/runner/outputter.go:78-87](), `WriteHostNoWildcard` [pkg/runner/outputter.go:132-140](), `WriteSourceHost` [pkg/runner/outputter.go:190-198](), and `WriteHost` [pkg/runner/outputter.go:143-151](), take an `io.Writer` as an argument.

Common destinations include:

-   **stdout**: Default output for CLI usage
-   **File**: Single file specified with `-o` flag
-   **Directory**: Per-domain files when using `-oD` with `-dL`

The `createFile` method [pkg/runner/outputter.go:48-75]() handles creating and opening files for output, supporting appending to existing files.

Sources: [pkg/runner/outputter.go:48-75](), [pkg/runner/outputter.go:78-245]()

## Key Components Reference

| Component | Location | Purpose |
|-----------|----------|---------|
| `OutputWriter` | [pkg/runner/outputter.go:17-19]() | Struct to manage output formatting |
| `NewOutputWriter()` | [pkg/runner/outputter.go:44-46]() | Creates a new `OutputWriter` instance |
| `WriteHostIP()` | [pkg/runner/outputter.go:78-87]() | Writes host and IP results |
| `WriteHostNoWildcard()` | [pkg/runner/outputter.go:132-140]() | Writes host results without wildcards |
| `WriteHost()` | [pkg/runner/outputter.go:143-151]() | Writes host results |
| `WriteSourceHost()` | [pkg/runner/outputter.go:190-198]() | Writes host results with source attribution |
| `jsonSourceIPResult` | [pkg/runner/outputter.go:28-34]() | JSON structure for host and IP output |
| `jsonSourceResult` | [pkg/runner/outputter.go:21-26]() | JSON structure for host output |
| `jsonSourcesResult` | [pkg/runner/outputter.go:37-41]() | JSON structure for host and multiple sources output |
| `ResolutionPool` | [pkg/resolve/resolve.go:15-26]() | Manages concurrent DNS resolution tasks |
| `HostEntry` | [pkg/resolve/resolve.go:29-34]() | Defines a host with its source for resolution tasks |
| `Result` | [pkg/resolve/resolve.go:36-44]() | Contains the result of a host resolution |

Sources: [pkg/runner/outputter.go:17-46](), [pkg/runner/outputter.go:78-245](), [pkg/resolve/resolve.go:15-44]()

---

