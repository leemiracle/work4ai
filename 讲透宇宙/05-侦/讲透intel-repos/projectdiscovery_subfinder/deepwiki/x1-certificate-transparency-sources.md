<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · extra page Certificate Transparency Sources · fetched 2026-11-19 -->

# Certificate Transparency Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/subscraping/sources/censys/censys_maxresults_test.go](pkg/subscraping/sources/censys/censys_maxresults_test.go)
- [pkg/subscraping/sources/certspotter/certspotter.go](pkg/subscraping/sources/certspotter/certspotter.go)
- [pkg/subscraping/sources/certspotter/certspotter_test.go](pkg/subscraping/sources/certspotter/certspotter_test.go)
- [pkg/subscraping/sources/crtname/crtname.go](pkg/subscraping/sources/crtname/crtname.go)
- [pkg/subscraping/sources/crtname/crtname_test.go](pkg/subscraping/sources/crtname/crtname_test.go)
- [pkg/subscraping/sources/crtsh/crtsh.go](pkg/subscraping/sources/crtsh/crtsh.go)
- [pkg/subscraping/sources/dnsdumpster/dnsdumpster.go](pkg/subscraping/sources/dnsdumpster/dnsdumpster.go)
- [pkg/subscraping/sources/sitedossier/sitedossier.go](pkg/subscraping/sources/sitedossier/sitedossier.go)

</details>



## Purpose and Scope

This document details the Certificate Transparency (CT) log sources implemented in subfinder for passive subdomain enumeration. CT sources query public certificate transparency logs to discover subdomains from SSL/TLS certificates issued for target domains. This page focuses on the implementation details of CT-based sources, particularly the `crtsh` source which represents the primary CT data provider.

For general information about the source plugin architecture, see [Source Interface](#3.2). For an overview of all 46+ source implementations, see [Source Implementations](#3.3).

---

## Certificate Transparency Overview

Certificate Transparency logs are public, append-only repositories of SSL/TLS certificates. When Certificate Authorities issue certificates, they submit them to CT logs. These logs contain the Subject Alternative Names (SANs) and Common Names (CNs) from certificates, which often include subdomains. By querying CT logs, subfinder can discover subdomains without directly probing target infrastructure.

**Key characteristics of CT sources:**
- No authentication required (public data) for some sources (e.g., `crtsh`).
- High subdomain yield due to wildcard certificates.
- Historical data (certificates remain in logs after expiration).
- Passive enumeration (no direct interaction with target).

---

## Certificate Transparency Sources in Subfinder

The primary CT source implementation in subfinder is **crt.sh**, which queries the Comodo CT log aggregator. Other CT sources include `certspotter` and `crtname`.

| Source Name | Default | Recursive | API Key Required | Access Method |
|-------------|---------|-----------|------------------|---------------|
| crtsh       | Yes     | Yes       | No               | PostgreSQL + HTTP |
| certspotter | Yes     | Yes       | Yes              | HTTP          |
| crtname     | Yes     | No        | Optional         | HTTP          |

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:199-201](), [pkg/subscraping/sources/certspotter/certspotter.go:73-76](), [pkg/subscraping/sources/crtname/crtname.go:103-113]()

---

## crt.sh Source Implementation

The `crtsh` source is implemented in [pkg/subscraping/sources/crtsh/crtsh.go:1-201]() and provides dual access methods: direct PostgreSQL database queries and HTTP API requests. This redundancy ensures reliability when one method fails.

### Dual-Access Architecture

```mermaid
flowchart TD
    Run["Run(ctx, domain, session)"]
    SQLAttempt["getSubdomainsFromSQL()"]
    HTTPFallback["getSubdomainsFromHTTP()"]
    SQLSuccess{"SQL returned<br/>results?"}
    Results["results channel"]
    
    Run --> SQLAttempt
    SQLAttempt --> SQLSuccess
    SQLSuccess -->|"count > 0"| Results
    SQLSuccess -->|"count == 0"| HTTPFallback
    HTTPFallback --> Results
    
    style Run fill:#f9f9f9
    style SQLAttempt fill:#f9f9f9
    style HTTPFallback fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:35-54]()

The `Run` method implements a fallback strategy:
1. Attempt PostgreSQL connection for fast, comprehensive results.
2. If SQL returns zero results (e.g., connection failed or no results found), fall back to HTTP API.
3. Return results via channel to the passive agent.

### PostgreSQL Database Access

#### Connection Details

The source connects directly to the crt.sh PostgreSQL database with read-only guest access:

```
Connection String: host=crt.sh user=guest dbname=certwatch sslmode=disable binary_parameters=yes
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:56-68]()

#### SQL Query Structure

The SQL query [pkg/subscraping/sources/crtsh/crtsh.go:77-102]() performs the following operations:

1. **Search for certificates** matching the target domain using full-text search.
2. **Extract identities** from certificates (SANs + CN).
3. **Filter by `NAME_VALUE ILIKE`** to ensure relevance.
4. **Apply optional limit** of 10,000 results (unless `-all` flag is set).

```mermaid
graph TD
    A[Start getSubdomainsFromSQL] --> B{Open PostgreSQL Connection};
    B --> C{Set Statement Timeout};
    C --> D{Check Context for "All" flag};
    D -- "All is false" --> E[Apply LIMIT 10000];
    D -- "All is true" --> F[No LIMIT];
    E --> G[Construct SQL Query];
    F --> G;
    G --> H{Execute Query: SELECT DISTINCT cai.NAME_VALUE FROM certificate_and_identities cai WHERE plainto_tsquery('certwatch', $1) @@ identities(cai.CERTIFICATE) AND cai.NAME_VALUE ILIKE ('%%' || $1 || '%%')};
    H --> I{Iterate Rows};
    I --> J{Extract and Process Subdomains};
    J --> K[Send to results channel];
    K --> I;
    I -- "No more rows or context done" --> L[Return count];
    
    style A fill:#f9f9f9
    style L fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:58-147]()

#### Result Processing

The SQL query returns newline-delimited subdomain lists in the `NAME_VALUE` field. The source processes these:

1. **Scan each row** from the result set.
2. **Split on newlines** using `strings.SplitSeq` to separate multiple SANs.
3. **Extract subdomains** using `session.Extractor.Extract()` to normalize and validate.
4. **Send to results channel** for deduplication by the passive agent.

```mermaid
flowchart LR
    Query["SQL Query Result"]
    Rows["rows.Next() loop"]
    Split["strings.SplitSeq(data, '\\n')"]
    Extract["session.Extractor.Extract()"]
    Validate{"subdomain != ''"}
    Channel["results channel"]
    
    Query --> Rows
    Rows --> Split
    Split --> Extract
    Extract --> Validate
    Validate -->|"valid"| Channel
    Validate -->|"invalid"| Extract
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:118-136]()

### HTTP API Fallback

When PostgreSQL access fails (network issues, database unavailable, or no results), the source falls back to the HTTP JSON API.

#### API Endpoint

```
URL: https://crt.sh/?q=%25.{domain}&output=json
Query Parameter: %25 is URL-encoded wildcard (%)
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:152-153]()

#### Response Structure

The API returns a JSON array of subdomain objects:

```go
type subdomain struct {
    ID        int    `json:"id"`
    NameValue string `json:"name_value"`
}
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:22-25]()

Each `NameValue` field may contain multiple newline-separated subdomains from the certificate's SANs.

#### Processing Logic

```mermaid
flowchart TD
    Request["session.SimpleGet(ctx, url)"]
    Decode["jsoniter.NewDecoder().Decode()"]
    Array["[]subdomain array"]
    Iterate["for each subdomain"]
    Split["strings.SplitSeq(NameValue, '\\n')"]
    Extract["session.Extractor.Extract()"]
    Send["results channel"]
    
    Request --> Decode
    Decode --> Array
    Array --> Iterate
    Iterate --> Split
    Split --> Extract
    Extract --> Send
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:150-189]()

The HTTP method mirrors the SQL processing pipeline: split on newlines, extract valid subdomains, send to channel.

---

## certspotter Source Implementation

The `certspotter` source is implemented in [pkg/subscraping/sources/certspotter/certspotter.go:1-180](). It queries the CertSpotter API to retrieve certificate issuances for a given domain.

### API Access and Pagination

The `certspotter` source uses an HTTP API and requires an API key. It supports pagination using an `after` parameter to retrieve all available results.

```mermaid
graph TD
    A[Start certspotter.Run] --> B{Pick Random API Key};
    B -- "No API Key" --> C[Skip Source];
    B -- "API Key Present" --> D[Make Initial API Request: /v1/issuances?domain=%s&include_subdomains=true&expand=dns_names];
    D --> E{Decode JSON Response};
    E --> F{Extract DNS Names};
    F --> G[Send Subdomains to Results Channel];
    G --> H{Check MaxResults Limit};
    H -- "Limit Reached" --> I[Return];
    H -- "Limit Not Reached" --> J{Check for more results (len(response) == 0)};
    J -- "More Results" --> K[Get 'id' from last result];
    K --> L[Make Paginated API Request: /v1/issuances?domain=%s&include_subdomains=true&expand=dns_names&after=%s];
    L --> E;
    J -- "No More Results" --> I;
    
    style A fill:#f9f9f9
    style I fill:#f9f9f9
    style C fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/certspotter/certspotter.go:29-146]()

The `certspotterObject` struct defines the expected JSON response structure:
```go
type certspotterObject struct {
	ID       string   `json:"id"`
	DNSNames []string `json:"dns_names"`
}
```

**Sources:** [pkg/subscraping/sources/certspotter/certspotter.go:16-19]()

### Source Interface Implementation

| Method | Return Value | Behavior |
|--------|-------------|----------|
| `Name()` | `"certspotter"` | Identifies the source |
| `IsDefault()` | `true` | Enabled by default |
| `HasRecursiveSupport()` | `true` | Supports recursive enumeration |
| `NeedsKey()` | `true` | Requires an API key |
| `AddApiKeys(keys)` | Stores keys | Adds API keys for use |
| `Statistics()` | `{Errors, Results, TimeTaken}` | Reports performance metrics |

**Sources:** [pkg/subscraping/sources/certspotter/certspotter.go:149-180]()

---

## crtname Source Implementation

The `crtname` source is implemented in [pkg/subscraping/sources/crtname/crtname.go:1-130](). It queries the crt.name API, which provides certificate transparency data.

### API Access

The `crtname` source uses an HTTP API. It supports an optional API key for potentially higher rate limits or access to more data.

```mermaid
graph TD
    A[Start crtname.Run] --> B[Construct API URL: https://crt.name/v1/search?apex=%s];
    B --> C{Check for API Keys};
    C -- "API Key Present" --> D[Add Authorization Header: Bearer <key>];
    C -- "No API Key" --> E[No Authorization Header];
    D --> F[Make API Request];
    E --> F;
    F --> G{Read Response Line by Line};
    G --> H{Trim and Filter Line};
    H -- "Valid Line" --> I[Extract Subdomains];
    I --> J[Send Subdomains to Results Channel];
    J --> K{Check MaxResults Limit};
    K -- "Limit Reached" --> L[Return];
    K -- "Limit Not Reached" --> G;
    G -- "End of Response" --> L;
    
    style A fill:#f9f9f9
    style L fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/crtname/crtname.go:27-87]()

The `fetch` method handles the API request, including adding the optional API key:
```go
func (s *Source) fetch(ctx context.Context, domain string, session *subscraping.Session, apiKeys []string) (*http.Response, error) {
	endpoint := searchURL + url.QueryEscape(domain)
	headers := map[string]string{"User-Agent": "subfinder"}
	if len(apiKeys) > 0 {
		headers["Authorization"] = "Bearer " + subscraping.PickRandom(apiKeys, s.Name())
	}
	return session.Get(ctx, endpoint, "", headers)
}
```

**Sources:** [pkg/subscraping/sources/crtname/crtname.go:89-96]()

### Source Interface Implementation

| Method | Return Value | Behavior |
|--------|-------------|----------|
| `Name()` | `"crtname"` | Identifies the source |
| `IsDefault()` | `true` | Enabled by default |
| `HasRecursiveSupport()` | `false` | Does not support recursive enumeration |
| `NeedsKey()` | `false` | API key is optional, not required |
| `AddApiKeys(keys)` | Stores keys | Adds API keys for use |
| `Statistics()` | `{Errors, Results, TimeTaken}` | Reports performance metrics |

**Sources:** [pkg/subscraping/sources/crtname/crtname.go:99-130]()

---

## Source Interface Implementation (General)

The `Source` structs for `crtsh`, `certspotter`, and `crtname` implement the `subscraping.Source` interface with the following characteristics:

### Source Type Implementation

```go
type Source struct {
    mu    sync.Mutex
    stats subscraping.Statistics
    // apiKeys []string (for certspotter, crtname)
}
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:28-32](), [pkg/subscraping/sources/certspotter/certspotter.go:22-26](), [pkg/subscraping/sources/crtname/crtname.go:20-24]()

### Interface Methods

| Method | Return Value | Behavior |
|--------|-------------|----------|
| `Name()` | Source name (e.g., `"crtsh"`) | Identifies the source in logs and output |
| `IsDefault()` | `true` | Enabled by default (runs without `-sources` flag) |
| `HasRecursiveSupport()` | `true` (crtsh, certspotter), `false` (crtname) | Indicates if the source supports the `-recursive` flag |
| `KeyRequirement()` | `NoKey` (crtsh), `RequiredKey` (certspotter), `OptionalKey` (crtname) | Specifies API key necessity |
| `NeedsKey()` | `false` (crtsh, crtname), `true` (certspotter) | Convenience method based on `KeyRequirement()` |
| `AddApiKeys(keys)` | Stores keys (certspotter, crtname), No-op (crtsh) | Adds API keys for use by the source |
| `Statistics()` | `{Errors, Results, TimeTaken}` | Reports performance metrics |

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:173-220](), [pkg/subscraping/sources/certspotter/certspotter.go:149-180](), [pkg/subscraping/sources/crtname/crtname.go:99-130]()

### Statistics Tracking

Each source tracks three metrics during execution:

```mermaid
graph LR
    Start["Run() starts"]
    Timer["time.Now()"]
    Errors["stats.Errors++<br/>on each error"]
    Results["stats.Results++<br/>on each subdomain"]
    End["defer calculates<br/>stats.TimeTaken"]
    Stats["Statistics() returns<br/>aggregated metrics"]
    
    Start --> Timer
    Timer --> Errors
    Timer --> Results
    Results --> End
    Errors --> End
    End --> Stats
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:35-54](), [pkg/subscraping/sources/crtsh/crtsh.go:194-200](), [pkg/subscraping/sources/certspotter/certspotter.go:36-42](), [pkg/subscraping/sources/certspotter/certspotter.go:176-180](), [pkg/subscraping/sources/crtname/crtname.go:34-40](), [pkg/subscraping/sources/crtname/crtname.go:126-130]()

- **Errors:** Incremented on API request failures, JSON decoding errors, etc.
- **Results:** Incremented for each unique subdomain extracted.
- **TimeTaken:** Calculated using deferred function measuring total execution time.

---

## Context-Based Configuration

The `crtsh` source respects the `All` context argument to control result limits:

```mermaid
flowchart TD
    Context["Context Argument"]
    Check{"All == true?"}
    NoLimit["LIMIT clause<br/>empty string"]
    WithLimit["LIMIT clause<br/>'LIMIT 10000'"]
    Query["SQL query built<br/>with limit"]
    
    Context --> Check
    Check -->|"yes"| NoLimit
    Check -->|"no or not set"| WithLimit
    NoLimit --> Query
    WithLimit --> Query
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:91-94]()

When the `-all` flag is set, the context carries `All=true`, and the SQL query omits the `LIMIT 10000` clause, allowing retrieval of all matching certificates. This is useful for comprehensive enumeration but increases query time and memory usage.

Additionally, `certspotter` and `crtname` sources respect the `session.MaxResults` field, which can be set via CLI flags like `-max-results`. This limits the number of subdomains returned by a single source to prevent excessive API usage.

**Sources:** [pkg/subscraping/sources/certspotter/certspotter.go:53](), [pkg/subscraping/sources/certspotter/certspotter_test.go:125-147](), [pkg/subscraping/sources/crtname/crtname.go:54](), [pkg/subscraping/sources/crtname/crtname_test.go:131-144]()

---

## Error Handling and Reliability

All Certificate Transparency sources implement robust error handling:

1. **API Request Errors:** Network issues, invalid responses, etc., are caught and reported as `subscraping.Error`.
2. **JSON Decoding Errors:** Problems parsing the API response are reported.
3. **Context Cancellation:** The `context.Context` is checked periodically, allowing early termination if the user cancels the operation.

All errors are sent as `subscraping.Result` objects with `Type: subscraping.Error` to the passive agent for centralized error handling and logging.

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:63-65](), [pkg/subscraping/sources/crtsh/crtsh.go:105-107](), [pkg/subscraping/sources/crtsh/crtsh.go:154-156](), [pkg/subscraping/sources/certspotter/certspotter.go:61-63](), [pkg/subscraping/sources/certspotter/certspotter.go:69-71](), [pkg/subscraping/sources/crtname/crtname.go:45-47](), [pkg/subscraping/sources/crtname/crtname.go:80-83]()

---

## Integration with Passive Agent

Each Certificate Transparency source integrates with the passive agent through the standard `subscraping.Source` interface:

```mermaid
flowchart LR
    Agent["passive.Agent"]
    Session["subscraping.Session"]
    Source["CT Source (e.g., crtsh.Source)"]
    Channel["results chan"]
    Collector["Result Collector"]
    
    Agent -->|"provides"| Session
    Agent -->|"calls Run()"| Source
    Source -->|"uses HTTP client<br/>and Extractor"| Session
    Source -->|"sends results"| Channel
    Channel --> Collector
    
    style Agent fill:#f9f9f9
    style Source fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:35-54](), [pkg/subscraping/sources/certspotter/certspotter.go:29-43](), [pkg/subscraping/sources/crtname/crtname.go:27-41]()

The passive agent provides the `Session` object containing:
- HTTP client for API requests.
- Subdomain extractor for normalizing results.
- Rate limiter (used by `certspotter` and `crtname` if configured, `crtsh` does not have per-source rate limiting).

The source returns a channel immediately and performs enumeration asynchronously, allowing the agent to query multiple sources in parallel.

---

## Summary

Certificate Transparency sources provide a rich, passive subdomain enumeration method by querying public CT logs. The `crtsh`, `certspotter`, and `crtname` sources demonstrate robust implementations:

- **Dual access methods** for `crtsh` for reliability (PostgreSQL + HTTP).
- **Efficient query design** with configurable result limits.
- **Proper error handling** with fallback mechanisms.
- **Standard interface implementation** for seamless integration.
- **Flexible API key handling** (required, optional, or none).
- **Recursive support** for `crtsh` and `certspotter`.

This implementation pattern can be followed when adding additional CT log sources to expand subfinder's enumeration capabilities.

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:1-201](), [pkg/subscraping/sources/certspotter/certspotter.go:1-180](), [pkg/subscraping/sources/crtname/crtname.go:1-130]()

---

