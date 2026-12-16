<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · extra page Web Archive and Crawl Sources · fetched 2026-11-19 -->

# Web Archive and Crawl Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/subscraping/internal/archive/decode.go](pkg/subscraping/internal/archive/decode.go)
- [pkg/subscraping/internal/archive/decode_test.go](pkg/subscraping/internal/archive/decode_test.go)
- [pkg/subscraping/sources/archive_test.go](pkg/subscraping/sources/archive_test.go)
- [pkg/subscraping/sources/commoncrawl/commoncrawl.go](pkg/subscraping/sources/commoncrawl/commoncrawl.go)
- [pkg/subscraping/sources/domainsproject/domainsproject.go](pkg/subscraping/sources/domainsproject/domainsproject.go)
- [pkg/subscraping/sources/waybackarchive/waybackarchive.go](pkg/subscraping/sources/waybackarchive/waybackarchive.go)

</details>



This page details the `commoncrawl` and `waybackarchive` sources, which leverage web archives to discover subdomains. These sources query publicly available historical data to find mentions of a target domain. It also covers the internal `archive` package, which provides helpers for decoding URL-encoded data commonly found in archive responses.

## Common Crawl Source

The `commoncrawl` source [pkg/subscraping/sources/commoncrawl/commoncrawl.go]() queries the Common Crawl index to find subdomains. Common Crawl is a non-profit organization that crawls the web and provides its archives to the public.

### Implementation Details

The `commoncrawl.Source` struct [pkg/subscraping/sources/commoncrawl/commoncrawl.go:32-35]() implements the `subscraping.Source` interface.

```go
type Source struct {
	mu    sync.Mutex
	stats subscraping.Statistics
}
```

The `Run` method [pkg/subscraping/sources/commoncrawl/commoncrawl.go:38-96]() is the entry point for subdomain enumeration. It performs the following steps:
1.  Fetches the list of available Common Crawl indexes from `https://index.commoncrawl.org/collinfo.json` [pkg/subscraping/sources/commoncrawl/commoncrawl.go:52-53]().
2.  Parses the JSON response into a slice of `indexResponse` structs [pkg/subscraping/sources/commoncrawl/commoncrawl.go:60-67](). Each `indexResponse` contains an `ID` and an `APIURL` for a specific Common Crawl index [pkg/subscraping/sources/commoncrawl/commoncrawl.go:26-29]().
3.  Identifies relevant indexes for the last `maxYearsBack` (currently 5 years) [pkg/subscraping/sources/commoncrawl/commoncrawl.go:71-85]().
4.  For each identified index, it calls `getSubdomains` [pkg/subscraping/sources/commoncrawl/commoncrawl.go:87-91]() to query the index for subdomains.

The `getSubdomains` method [pkg/subscraping/sources/commoncrawl/commoncrawl.go:130-184]() makes HTTP GET requests to the Common Crawl CDX API (e.g., `https://index.commoncrawl.org/mock-index?url=*.example.com`) [pkg/subscraping/sources/commoncrawl/commoncrawl.go:141-141]().
The response body is a plain text list of URLs. Each line is processed:
1.  The line is decoded using `archive.DecodeLine` [pkg/subscraping/sources/commoncrawl/commoncrawl.go:161](). This helper handles URL-encoded characters.
2.  The `session.Extractor.Extract` method is used to extract potential subdomains from the decoded line [pkg/subscraping/sources/commoncrawl/commoncrawl.go:162]().
3.  Extracted subdomains are converted to lowercase and sent to the results channel [pkg/subscraping/sources/commoncrawl/commoncrawl.go:163-172]().

### Common Crawl Data Flow

```mermaid
graph TD
    A[Start commoncrawl.Run] --> B{Fetch indexURL: collinfo.json};
    B -- HTTP GET --> C[Common Crawl Index API];
    C -- JSON Response --> D{Parse indexResponse};
    D --> E{Filter indexes by year};
    E --> F{For each relevant index APIURL};
    F --> G[Call getSubdomains];
    G --> H{Construct searchURL: *.domain};
    H -- HTTP GET --> I[Common Crawl CDX API];
    I -- Plain Text Response --> J{Read line by line};
    J --> K[archive.DecodeLine];
    K --> L[session.Extractor.Extract];
    L -- Subdomains --> M[Results Channel];
    M --> N[End commoncrawl.Run];
```
Sources:
- [pkg/subscraping/sources/commoncrawl/commoncrawl.go:38-96]()
- [pkg/subscraping/sources/commoncrawl/commoncrawl.go:130-184]()

## Wayback Archive Source

The `waybackarchive` source [pkg/subscraping/sources/waybackarchive/waybackarchive.go]() queries the Wayback Machine's CDX API to find subdomains.

### Implementation Details

The `waybackarchive.Source` struct [pkg/subscraping/sources/waybackarchive/waybackarchive.go:17-20]() implements the `subscraping.Source` interface.

```go
type Source struct {
	mu    sync.Mutex
	stats subscraping.Statistics
}
```

The `Run` method [pkg/subscraping/sources/waybackarchive/waybackarchive.go:23-73]() performs the following:
1.  Constructs a query URL for the Wayback Machine CDX API: `http://web.archive.org/cdx/search/cdx?url=*.%s/*&output=txt&fl=original&collapse=urlkey` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:37](). This query requests original URLs for the target domain and its subdomains, collapsing duplicate entries.
2.  Makes an HTTP GET request using `session.SimpleGet` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:37-38]().
3.  The response body is read line by line using a `bufio.Scanner` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:47]().
4.  Each line is decoded using `archive.DecodeLine` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:58]().
5.  Subdomains are extracted from the decoded line using `session.Extractor.Extract` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:59]().
6.  Extracted subdomains are converted to lowercase and sent to the results channel [pkg/subscraping/sources/waybackarchive/waybackarchive.go:60-67]().

### Wayback Archive Data Flow

```mermaid
graph TD
    A[Start waybackarchive.Run] --> B{Construct searchURL: web.archive.org/cdx/search/cdx?url=*.domain/*};
    B -- HTTP GET --> C[Wayback Machine CDX API];
    C -- Plain Text Response --> D{Read line by line};
    D --> E[archive.DecodeLine];
    E --> F[session.Extractor.Extract];
    F -- Subdomains --> G[Results Channel];
    G --> H[End waybackarchive.Run];
```
Sources:
- [pkg/subscraping/sources/waybackarchive/waybackarchive.go:23-73]()

## Archive Decoding Helpers

The `pkg/subscraping/internal/archive` package [pkg/subscraping/internal/archive/decode.go:1-2]() provides utility functions for decoding URL-encoded strings, which are frequently encountered in responses from web archive services.

### `DecodeLine` Function

The `DecodeLine` function [pkg/subscraping/internal/archive/decode.go:11-34]() is the primary entry point for decoding. Its purpose is to handle multiple layers of URL encoding (up to three) and to sanitize any remaining ambiguous percent-encoded sequences that might not represent valid URL escapes but could be misinterpreted as part of a hostname.

The function iteratively calls `decodeLayer` up to three times [pkg/subscraping/internal/archive/decode.go:11-17](). This handles cases where a string might be double or triple URL-encoded. If a `decodeLayer` call doesn't change the string, further iterations are skipped.

After multi-layer decoding, `DecodeLine` checks for any remaining '%' characters [pkg/subscraping/internal/archive/decode.go:19](). If found, it iterates through the string, replacing any '%' followed by hostname-like characters with spaces [pkg/subscraping/internal/archive/decode.go:22-32](). This prevents malformed or ambiguous percent-encoded sequences from being treated as part of a hostname by the subdomain extractor.

### `decodeLayer` Function

The `decodeLayer` function [pkg/subscraping/internal/archive/decode.go:36-63]() performs a single pass of URL decoding. It handles two main types of encoding:
*   `+` characters are replaced with spaces [pkg/subscraping/internal/archive/decode.go:43]().
*   `%XX` sequences (where XX are hexadecimal digits) are decoded into their corresponding byte [pkg/subscraping/internal/archive/decode.go:44-49]().
    *   If the hexadecimal digits are invalid, the sequence is replaced with `%'` followed by `_` [pkg/subscraping/internal/archive/decode.go:50-55](). This marks it as a malformed escape that will be handled by the final ambiguity filter in `DecodeLine`.

### `unhex` Function

The `unhex` function [pkg/subscraping/internal/archive/decode.go:65-77]() is a helper for `decodeLayer`. It converts a hexadecimal character (0-9, a-f, A-F) into its integer value. It returns -1 for invalid hexadecimal characters.

### `hostnameByte` Function

The `hostnameByte` function [pkg/subscraping/internal/archive/decode.go:79-81]() checks if a given byte is a valid character within a hostname. This is used by `DecodeLine` to identify sequences that might be part of a hostname after decoding.

### Decoding Process

```mermaid
graph TD
    A[Input Line] --> B{strings.ContainsAny(line, "%+")?};
    B -- No --> C[Return Line];
    B -- Yes --> D[Iterate through line];
    D -- Character is '+' --> E[Append ' ' to buffer];
    D -- Character is '%XX' --> F{Valid Hex?};
    F -- Yes --> G[Append decoded byte];
    F -- No --> H[Append '%_' (malformed marker)];
    D -- Other Character --> I[Append character];
    D --> J{End of line?};
    J -- No --> D;
    J -- Yes --> K[Return decoded string (one layer)];
```
Sources:
- [pkg/subscraping/internal/archive/decode.go:11-34]()
- [pkg/subscraping/internal/archive/decode.go:36-63]()
- [pkg/subscraping/internal/archive/decode.go:65-77]()
- [pkg/subscraping/internal/archive/decode.go:79-81]()

### Test Cases

The `archive_test.go` [pkg/subscraping/sources/archive_test.go]() and `decode_test.go` [pkg/subscraping/internal/archive/decode_test.go]() files contain extensive tests for the archive sources and the decoding logic. These tests cover:
*   Preservation of hostname prefixes with varying encoding depths and casing [pkg/subscraping/sources/archive_test.go:21-55]().
*   Handling of mixed encoding types [pkg/subscraping/sources/archive_test.go:104-115]().
*   Preservation of literal percent signs in paths [pkg/subscraping/sources/archive_test.go:117-129]().
*   Rejection of ambiguous percent spans and synthesized escapes [pkg/subscraping/sources/archive_test.go:131-173]().
*   Specific `DecodeLine` function tests [pkg/subscraping/internal/archive/decode_test.go:5-21]().

These tests ensure the robust and correct extraction of subdomains from potentially complex and multi-encoded archive data.

Sources:
- [pkg/subscraping/sources/archive_test.go]()
- [pkg/subscraping/internal/archive/decode_test.go]()

---

