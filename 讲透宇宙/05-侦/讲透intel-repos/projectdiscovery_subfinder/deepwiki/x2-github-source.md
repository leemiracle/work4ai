<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · extra page GitHub Source · fetched 2026-11-19 -->

# GitHub Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/subscraping/discard_test.go](pkg/subscraping/discard_test.go)
- [pkg/subscraping/sources/github/github.go](pkg/subscraping/sources/github/github.go)
- [pkg/subscraping/sources/github/retry_budget_test.go](pkg/subscraping/sources/github/retry_budget_test.go)
- [pkg/subscraping/sources/github/tokenmanager.go](pkg/subscraping/sources/github/tokenmanager.go)
- [pkg/subscraping/sources/gitlab/gitlab.go](pkg/subscraping/sources/gitlab/gitlab.go)

</details>



## Purpose and Scope

This document provides a detailed technical deep dive into the GitHub and GitLab code-search source implementations within Subfinder (`pkg/subscraping/sources/github/` and `pkg/subscraping/sources/gitlab/`). These sources query external code search APIs to discover subdomains referenced within source code repositories, managing authentication, token rotation, rate-limiting retry budgets, pagination, and raw file content extraction.

For information about the general source interface that these sources implement, see [Source Interface](#3.2). For details on API key configuration, see [API Key Configuration](#4). For session management shared across all scrapers, see [Session Management](#3.4).

Sources: [pkg/subscraping/sources/github/github.go:1-25](), [pkg/subscraping/sources/gitlab/gitlab.go:1-40]()

---

## GitHub Source Architecture

The GitHub source implements the `subscraping.Source` interface using a concurrent architecture that coordinates authenticated search queries, token management pools, pagination link headers, and parallel raw file fetching.

```mermaid
graph TB
    subgraph "GitHub Source Entity"
        Source["Source struct<br/>- mu sync.Mutex<br/>- stats subscraping.Statistics<br/>- apiKeys []string"]
        Run["Run(ctx, domain, session)<br/>Entry point"]
    end
    
    subgraph "Token Management"
        TokenManager["NewTokenManager(apiKeys)<br/>pkg/subscraping/sources/github/tokenmanager.go"]
        Tokens["Tokens struct<br/>- current int<br/>- pool []Token"]
    end
    
    subgraph "Search & Enumeration Pipeline"
        enumerate["enumerate()<br/>Recursive search & retry loop"]
        processItems["processItems()<br/>Parallel item worker pool"]
        rawURL["rawURL()<br/>Convert to raw.githubusercontent.com"]
    end
    
    subgraph "Session & HTTP Layer"
        Session["subscraping.Session<br/>HTTP Client & Rate Limiter"]
        GitHubAPI["GitHub Code Search API<br/>api.github.com/search/code"]
        RawGitHub["Raw Content Server<br/>raw.githubusercontent.com"]
    end

    Source --> Run
    Run --> TokenManager
    TokenManager --> Tokens
    Run --> enumerate
    enumerate --> Session
    Session --> GitHubAPI
    enumerate --> processItems
    processItems --> rawURL
    rawURL --> Session
    Session --> RawGitHub
```

Sources: [pkg/subscraping/sources/github/github.go:43-90](), [pkg/subscraping/sources/github/tokenmanager.go:14-31]()

---

## GitHub Token Management & Retry Budget

### Token Pool and Rotation

The GitHub source uses a dedicated `Tokens` manager (`pkg/subscraping/sources/github/tokenmanager.go`) to distribute requests across multiple API keys in a round-robin fashion [pkg/subscraping/sources/github/tokenmanager.go:43-55](). Each `Token` holds its hash, error state, retry-after delay, and the timestamp when the limit was exceeded [pkg/subscraping/sources/github/tokenmanager.go:6-10]().

```mermaid
sequenceDiagram
    participant Source as enumerate()
    participant TM as Tokens (TokenManager)
    participant T as Token struct
    participant API as GitHub API

    Source->>TM: Get()
    TM->>TM: resetExceededTokens()
    TM-->>Source: *Token (round-robin)
    Source->>API: GET search/code (Authorization: token)
    API-->>Source: 403 Forbidden (X-Ratelimit-Remaining: 0)
    Source->>TM: setCurrentTokenExceeded(RetryAfter)
    Note over TM,T: Sets ExceededTime and RetryAfter duration
    Source->>Source: Check retry budget (retries < len(pool))
    Source->>TM: Get() (Next token)
    Source->>API: Retry request with new token
```

Sources: [pkg/subscraping/sources/github/tokenmanager.go:1-66](), [pkg/subscraping/sources/github/github.go:95-142]()

### Per-URL Retry Budget

When a `403 Forbidden` response is received with zero remaining rate limit, the source inspects the `Retry-After` header, marks the current token as exceeded, and recurses to retry the same URL with the next token [pkg/subscraping/sources/github/github.go:118-141](). 

As verified by `TestRateLimitRetryBudgetIsPerURL`, the retry budget is tracked *per URL*, not globally across the entire run [pkg/subscraping/sources/github/retry_budget_test.go:31-122](). A page that fails once due to an exhausted token but succeeds on the second attempt with a healthy token resets its retry counter for subsequent pagination pages [pkg/subscraping/sources/github/retry_budget_test.go:95-122](). If every token in the pool is exhausted for a given URL, an error result is emitted [pkg/subscraping/sources/github/github.go:130-137]().

Sources: [pkg/subscraping/sources/github/github.go:95-141](), [pkg/subscraping/sources/github/retry_budget_test.go:31-122]()

---

## GitHub Search and Raw File Extraction Flow

The enumeration process executes the following pipeline:
1. **Initial Search Query**: Constructs `https://api.github.com/search/code?per_page=100&q=%s&sort=created&order=asc` [pkg/subscraping/sources/github/github.go:85]().
2. **Headers**: Sets `"Accept": "application/vnd.github.v3.text-match+json"` and `"Authorization": "token " + token.Hash` [pkg/subscraping/sources/github/github.go:103-105]().
3. **Response Parsing**: Decodes JSON via `jsoniter` into `response` and `item` structs [pkg/subscraping/sources/github/github.go:37-40, 143-152]().
4. **Item Processing**: Spawns concurrent workers via `sync.WaitGroup` to fetch raw file content from `raw.githubusercontent.com` [pkg/subscraping/sources/github/github.go:184-213]() and scans line-by-line using `bufio.Scanner` to match subdomains [pkg/subscraping/sources/github/github.go:216-240]().
5. **Pagination**: Parses the `Link` header via `linkheader.Parse` and recursively calls `enumerate` for any `"next"` link relations [pkg/subscraping/sources/github/github.go:163-181]().

Sources: [pkg/subscraping/sources/github/github.go:83-182]()

---

## GitLab Code Search Source

In addition to GitHub, Subfinder provides a GitLab code-search source (`pkg/subscraping/sources/gitlab/gitlab.go`) that queries GitLab's blob search API (`https://gitlab.com/api/v4/search?scope=blobs`) [pkg/subscraping/sources/gitlab/gitlab.go:70]().

```mermaid
graph TB
    subgraph "GitLab Source"
        GitLabRun["Run(ctx, domain, session)<br/>Picks random API key"]
        GitLabEnum["enumerate()<br/>GET /api/v4/search?scope=blobs"]
        GitLabParse["Decode []item JSON"]
        GitLabWorkers["Concurrent Workers<br/>sync.WaitGroup"]
        GitLabRaw["GET /api/v4/projects/{id}/repository/files/{path}/raw"]
        GitLabExtract["Extract Subdomains<br/>bufio.Scanner + domainRegexp"]
    end

    GitLabRun --> GitLabEnum
    GitLabEnum --> GitLabParse
    GitLabParse --> GitLabWorkers
    GitLabWorkers --> GitLabRaw
    GitLabRaw --> GitLabExtract
```

Sources: [pkg/subscraping/sources/gitlab/gitlab.go:43-161]()

### GitLab Implementation Details

- **Authentication**: Requires a private token passed via the `PRIVATE-TOKEN` HTTP header [pkg/subscraping/sources/gitlab/gitlab.go:68, 181-187]().
- **Item Structure**: Decodes search items containing `data`, `project_id`, `path`, and `ref` [pkg/subscraping/sources/gitlab/gitlab.go:35-40]().
- **Raw File Retrieval**: Constructs the raw file URL using URL-escaped paths: `https://gitlab.com/api/v4/projects/%d/repository/files/%s/raw?ref=%s` [pkg/subscraping/sources/gitlab/gitlab.go:111]().
- **Pagination**: Parses standard RFC 5988 `Link` headers for `"next"` relations to continue multi-page blob enumeration [pkg/subscraping/sources/gitlab/gitlab.go:141-158]().

Sources: [pkg/subscraping/sources/gitlab/gitlab.go:68-158]()

---

## Session and Discard Error Handling

Both GitHub and GitLab sources rely on `subscraping.Session` to execute HTTP requests and manage response bodies [pkg/subscraping/sources/github/github.go:109](), [pkg/subscraping/sources/gitlab/gitlab.go:86](). To prevent connection leaks during failures or early returns, responses are consistently discarded and closed using `session.DiscardHTTPResponse(resp)` [pkg/subscraping/sources/github/github.go:114](), [pkg/subscraping/discard_test.go:34-42]().

Sources: [pkg/subscraping/sources/github/github.go:109-116](), [pkg/subscraping/sources/gitlab/gitlab.go:86-94](), [pkg/subscraping/discard_test.go:34-55]()

---

