<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 9 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/runner/options.go](pkg/runner/options.go)

</details>



This document covers advanced usage scenarios and techniques for SubFinder, going beyond basic command-line invocation to optimize your subdomain enumeration processes. It focuses on features that help customize, filter, and enhance your enumeration results for more targeted and efficient reconnaissance workflows.

For basic installation and setup instructions, see [Installation](#1.1). For information about using SubFinder as a library in your Go projects, refer to [Building and Deployment](#7).

## Source Management

SubFinder offers powerful options to select, filter, and combine various passive enumeration sources according to your specific needs.

### Source Selection Options

SubFinder provides multiple ways to customize which sources to use for subdomain enumeration:

| Flag | Description |
|------|-------------|
| `-s, -sources` | Specify comma-separated sources to use (e.g., `-s crtsh,github`) |
| `-es, -exclude-sources` | Exclude specific sources (e.g., `-es alienvault,zoomeyeapi`) |
| `-recursive` | Use only sources that support recursive subdomain discovery |
| `-all` | Use all available sources (slower but more comprehensive) |
| `-ls, -list-sources` | List all available sources |

Sources marked with an asterisk (*) in the `-ls` output require API keys to function.

Sources: [README.md:66-70]()

### Source Selection Process

The following diagram illustrates how SubFinder selects and filters sources for enumeration:

```mermaid
flowchart TD
    Start["Start Selection"] --> SourceOptions{"Source Options"}
    
    SourceOptions -->|"-all"| UseAllSources["Use All Sources\n(AllSources array)"]
    SourceOptions -->|"-s specified"| SelectedSources["Use Specified Sources"]
    SourceOptions -->|"no options"| DefaultSources["Use Default Sources\n(IsDefault() == true)"]
    
    UseAllSources --> ExclusionFilter
    SelectedSources --> ExclusionFilter
    DefaultSources --> ExclusionFilter
    
    ExclusionFilter{"Apply Exclusions\n(-es flag)"} --> RecursiveFilter
    
    RecursiveFilter{"Apply Recursive Filter\n(-recursive flag)"}
    RecursiveFilter -->|"Yes"| RecursiveOnly["Keep sources with\nHasRecursiveSupport() == true"]
    RecursiveFilter -->|"No"| KeepAll["Keep All Selected Sources"]
    
    RecursiveOnly --> FinalSources["Final Source Selection"]
    KeepAll --> FinalSources
```

Sources: [pkg/runner/options.go:102-106]()

### Source Categories

SubFinder's passive enumeration sources are divided into several categories:

| Category | Description | Example Sources |
|----------|-------------|-----------------|
| Certificate Sources | Find subdomains from SSL/TLS certificates | crtsh, certspotter |
| Search Sources | Use search engines and services | github, securitytrails |
| Archive Sources | Historical web data archives | waybackarchive, commoncrawl |
| DNS Sources | DNS data aggregators | hackertarget, dnsdumpster |
| API Sources | Services requiring API keys | binaryedge, shodan, censys |

With over 40 implemented sources, you can tailor your enumeration approach based on your requirements.

## Rate Limiting

SubFinder provides robust rate-limiting capabilities to manage the frequency of requests made to passive sources. This prevents API abuse and ensures stable operation. For a detailed explanation of global and per-source rate limiting, default limits, and the underlying multi-limiter mechanism, see [Rate Limiting](#9.1).

Sources: [README.md:77-79](), [pkg/runner/options.go:63-64]()

## Advanced Filtering

SubFinder provides powerful options to filter and match subdomains, allowing you to focus on specific results.

### Match and Filter Options

| Flag | Description |
|------|-------------|
| `-m, -match` | Only include subdomains matching specified patterns |
| `-f, -filter` | Exclude subdomains matching specified patterns |

Both flags accept either comma-separated values or files containing patterns.

```mermaid
flowchart LR
    Subdomain["Discovered\nSubdomain"] --> FilterCheck{"Check Filters\n(-f flag)"}
    
    FilterCheck -->|"Matches filter pattern"| Exclude["Exclude\nSubdomain"]
    FilterCheck -->|"No match with filters"| MatchCheck{"Check Matches\n(-m flag)"}
    
    MatchCheck -->|"Match patterns specified\nand subdomain matches"| Include["Include\nSubdomain"]
    MatchCheck -->|"Match patterns specified\nbut subdomain doesn't match"| Exclude
    MatchCheck -->|"No match patterns\nspecified"| Include
```

These patterns are compiled as regular expressions, allowing for powerful pattern matching capabilities.

Sources: [README.md:71-76](), [pkg/runner/options.go:65-69]()

### Filtering Examples

1. Match only development subdomains:
   ```
   subfinder -d example.com -m dev,staging,test
   ```

2. Filter out wildcard subdomains:
   ```
   subfinder -d example.com -f "*.s3.amazonaws.com"
   ```

3. Use a file with subdomain patterns to match:
   ```
   subfinder -d example.com -m subdomains-to-match.txt
   ```

4. Combine match and filter for precise targeting:
   ```
   subfinder -d example.com -m api -f test,staging
   ```

## Working with Wildcards

Many domains implement wildcard DNS records that return an IP address for any subdomain. SubFinder provides functionality to handle wildcard domains.

### Wildcard Detection and Removal

The `-nW, -active` flag activates wildcard detection and removal, displaying only verified subdomains that resolve to unique IP addresses. This process works as follows:

```mermaid
sequenceDiagram
    participant Runner
    participant PassiveAgent
    participant ResolutionPool
    participant Sources
    
    Runner->>PassiveAgent: EnumerateSubdomainsWithCtx()
    PassiveAgent->>Sources: Query all sources
    Sources-->>PassiveAgent: Return discovered subdomains
    PassiveAgent-->>Runner: Return results
    
    Note over Runner: When -nW flag is used
    
    Runner->>ResolutionPool: InitWildcards(domain)
    ResolutionPool->>ResolutionPool: Detect wildcard pattern
    
    loop For each subdomain
        Runner->>ResolutionPool: Send subdomain for resolution
        ResolutionPool->>ResolutionPool: Resolve subdomain
        ResolutionPool->>ResolutionPool: Compare with wildcard pattern
        ResolutionPool-->>Runner: Return if not a wildcard match
    end
```

This process effectively filters out wildcard-generated subdomains, giving you cleaner results.

Sources: [README.md:98]()

## Output Customization

SubFinder provides multiple output options to integrate with your workflow:

### Output Flags

| Flag | Description |
|------|-------------|
| `-o, -output` | Write results to specified file |
| `-oJ, -json` | Output in JSONL (JSON Lines) format |
| `-oD, -output-dir` | Directory to write results when using domain list (`-dL`) |
| `-cs, -collect-sources` | Include all sources in JSON output (shows which sources found each subdomain) |
| `-oI, -ip` | Include host IP in output (only with `-nW` flag) |
| `-silent` | Show only subdomains in output (no banners or additional info) |

Sources: [README.md:87-92](), [README.md:104]()

### Output Examples

1. JSON output with source information:
   ```
   subfinder -d example.com -oJ -cs -o results.jsonl
   ```

2. Output to a directory when scanning multiple domains:
   ```
   subfinder -dL domains.txt -oD ./results/
   ```

3. Minimal output showing only subdomains:
   ```
   subfinder -d example.com -silent
   ```

## Performance Optimization

SubFinder offers several flags to optimize its performance based on your environment and requirements. These flags control concurrency, timeouts, and resource usage.

| Flag | Description |
|------|-------------|
| `-timeout` | Seconds to wait before timing out (default 30) |
| `-max-time` | Minutes to wait for enumeration results (default 10) |
| `-rsr, -response-size-read` | Max response body size to read in bytes from passive sources (0 = unlimited) |
| `-mr, -max-results` | Limit the number of results per source (0 = unlimited; honored by paginating sources) |

Sources: [README.md:111-114](), [README.md:101](), [pkg/runner/options.go:49-50](), [pkg/runner/options.go:74-81]()

The enumeration process flow can be optimized based on your time constraints and resource availability:

```mermaid
flowchart TD
    Start["Start Enumeration"] --> SourceSetup["Configure Sources"]
    
    SourceSetup --> ParallelExecution["Execute Sources in Parallel\nWith Goroutines"]
    
    ParallelExecution --> Throttling{"Apply Rate\nLimits"}
    Throttling -->|"Enforce limits"| ManagedExecution["Managed Request\nExecution"]
    
    ManagedExecution --> TimeCheck{"Check Timeout\n(-timeout, -max-time)"}
    TimeCheck -->|"Timeout reached"| ForceStop["Force Stop\nEnumeration"]
    TimeCheck -->|"Within time limit"| Continue["Continue\nEnumeration"]
    
    Continue --> Results["Process\nResults"]
    ForceStop --> PartialResults["Process\nPartial Results"]
    
    Results --> End["End Enumeration"]
    PartialResults --> End
```

### Optimization Strategies

1. **Time-constrained reconnaissance**: Use `-max-time` to limit the total enumeration time
   ```
   subfinder -d example.com -max-time 5
   ```

2. **Resource-constrained environments**: Limit response body size to prevent excessive memory usage.
   ```
   subfinder -d example.com -rsr 1048576 # Limit to 1MB
   ```

3. **Reduced API quotas**: Use `-max-results` to stop paginating sources early.
   ```
   subfinder -d example.com -max-results 100
   ```

## Using with Proxy and Network Configurations

SubFinder supports proxying requests and custom resolver configuration:

| Flag | Description |
|------|-------------|
| `-proxy` | HTTP proxy to use with subfinder |
| `-r` | Comma separated list of resolvers to use |
| `-rL, -rlist` | File containing list of resolvers to use |

Sources: [README.md:99-100](), [README.md:96-97]()

### Network Configuration Example

1. Using with Burp Suite proxy:
   ```
   subfinder -d example.com -proxy http://127.0.0.1:8080
   ```

2. Using custom resolvers:
   ```
   subfinder -d example.com -r 8.8.8.8,1.1.1.1
   ```

3. Using a resolvers list file with active scanning:
   ```
   subfinder -d example.com -rL resolvers.txt -nW
   ```

## Statistics and Debugging

SubFinder provides options to output statistics and control verbosity for debugging and monitoring purposes. For a detailed explanation of the `-stats` output, per-source `Statistics` struct, skipped sources, and verbose/silent modes, see [Statistics and Debugging](#9.2).

Sources: [pkg/runner/options.go:47]()

## Integration with Other Tools

SubFinder is designed to work well with other tools in reconnaissance workflows. Here are some common integration patterns:

### Unix Pipeline Integration

```bash
# Find subdomains and pipe to httpx to check for HTTP services
subfinder -d example.com -silent | httpx -silent

# Find subdomains and check for vulnerabilities
subfinder -d example.com -silent | nuclei -t cves/

# Combine multiple domains and find unique subdomains
cat domains.txt | subfinder -silent | sort -u > all-subdomains.txt
```

### Custom Workflow Integration

SubFinder can be used with rate limits and domain filtering in larger workflows:

```bash
# Run with custom rate limits on specific sources for multiple domains
subfinder -dL large-scope.txt -rls "securitytrails=1/s,shodan=1/s" -oD ./results/

# Find subdomains matching specific patterns in production environments
subfinder -d example.com -m api,gateway,prod -o apis.txt
```

## Conclusion

This advanced usage guide provides techniques to maximize SubFinder's capabilities for your subdomain enumeration needs. By leveraging source filtering, rate limiting, output customization, and performance optimization, you can create efficient and targeted reconnaissance workflows.

For further details on using SubFinder as a library in your own Go applications, see [Building and Deployment](#7).

---

