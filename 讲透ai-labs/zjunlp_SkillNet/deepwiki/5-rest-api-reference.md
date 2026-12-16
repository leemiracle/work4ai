<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillNet · page 5 REST API Reference · fetched 2026-11-19 -->

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/science.gif](images/science.gif)
- [reports/SkillNet_report.pdf](reports/SkillNet_report.pdf)
- [skillnet-ai/README.md](skillnet-ai/README.md)
- [skillnet-ai/src/skillnet_ai/models.py](skillnet-ai/src/skillnet_ai/models.py)
- [skillnet-ai/src/skillnet_ai/searcher.py](skillnet-ai/src/skillnet_ai/searcher.py)
- [skills/skillnet/references/api-reference.md](skills/skillnet/references/api-reference.md)

</details>



This page documents the public SkillNet search REST API hosted at `api-skillnet.openkg.cn`. It covers the single public endpoint (`GET /v1/search`), all query parameters, the JSON response schema, and usage examples.

This API is called internally by the `SkillNetSearcher` class in `skillnet-ai/src/skillnet_ai/searcher.py`. If you are using the Python SDK or CLI rather than making raw HTTP calls, see [Python SDK](#3) or [CLI Reference](#4).

---

## Overview

The API is **free, public, and requires no authentication**. It supports two distinct search modes:

| Mode | Mechanism | Best For |
|:---|:---|:---|
| `keyword` | Fuzzy text match against name, description, author | Exact or partial term lookup |
| `vector` | Semantic embedding similarity | Natural language queries, concept search |

The response schema is the same for both modes. The `meta` object in the response contains mode-specific fields that may be `null` for the other mode.

**Base URL:** `http://api-skillnet.openkg.cn/v1`

Sources: [README.md:99-146](), [skills/skillnet/references/api-reference.md:1-52]()

---

## Endpoint

### `GET /v1/search`

Searches the SkillNet skill registry. Returns a paginated list of `SkillModel` objects and associated `MetaModel` metadata.

**Request flow diagram:**

**Diagram: Request Routing by Mode**

```mermaid
flowchart TD
    CLIENT["HTTP Client"]
    ENDPOINT["GET /v1/search"]
    MODEPARAMS{"mode param"}
    KW["Keyword Engine\nfuzzy match"]
    VEC["Vector Engine\nsemantic similarity"]
    REGISTRY["Skill Registry\n150,000+ skills"]
    VECIDX["Vector Index"]
    RESP["JSON Response\nSearchResponse"]

    CLIENT --> ENDPOINT
    ENDPOINT --> MODEPARAMS
    MODEPARAMS -->|"mode=keyword (default)"| KW
    MODEPARAMS -->|"mode=vector"| VEC
    KW --> REGISTRY
    VEC --> VECIDX
    REGISTRY --> RESP
    VECIDX --> RESP
```

Sources: [README.md:99-146](), [skillnet-ai/src/skillnet_ai/searcher.py:54-74]()

---

## Query Parameters

### Common Parameters (both modes)

| Parameter | Type | Default | Required | Description |
|:---|:---|:---|:---|:---|
| `q` | string | — | **Yes** | Search query. Keywords or natural language phrase. |
| `mode` | string | `"keyword"` | No | `"keyword"` or `"vector"`. Selects the search engine. |
| `category` | string | — | No | Filter results to a specific category (e.g., `Development`, `AIGC`, `Research`, `Science`). |
| `limit` | integer | `10` | No | Maximum number of results to return. Max: `50`. |

### Keyword Mode Parameters

These parameters are **ignored** when `mode=vector`.

| Parameter | Type | Default | Description |
|:---|:---|:---|:---|
| `page` | integer | `1` | Page number for paginated results. |
| `min_stars` | integer | `0` | Filter to skills with at least this many stars. |
| `sort_by` | string | `"stars"` | Sort order. Accepts `"stars"` or `"recent"`. |

### Vector Mode Parameters

These parameters are **ignored** when `mode=keyword`.

| Parameter | Type | Default | Description |
|:---|:---|:---|:---|
| `threshold` | float | `0.8` | Minimum cosine similarity score (0.0–1.0). Higher values return fewer, more precise results. |

> **Note on `limit`:** The README documents a default of `10` for the API, while the SDK's `SkillNetSearcher` defaults to `20` at [skillnet-ai/src/skillnet_ai/searcher.py:26](). The API-level default is `10`; the SDK overrides this when constructing requests.

Sources: [README.md:116-126](), [skillnet-ai/src/skillnet_ai/searcher.py:21-75](), [skills/skillnet/references/api-reference.md:10-20]()

---

## Response Schema

**Diagram: Response Object Model**

```mermaid
classDiagram
    class SearchResponse {
        +List~SkillModel~ data
        +MetaModel meta
        +bool success
    }

    class SkillModel {
        +str skill_name
        +Optional~str~ skill_description
        +Optional~str~ author
        +int stars
        +Optional~str~ skill_url
        +Optional~str~ category
        +Optional~Dict~ evaluation
    }

    class MetaModel {
        +Optional~str~ query
        +str search_mode
        +Optional~str~ category
        +int limit
        +int total
        +Optional~int~ page
        +Optional~int~ min_stars
        +Optional~str~ sort_by
        +Optional~str~ sort_order
        +Optional~float~ threshold
    }

    SearchResponse "1" --> "many" SkillModel : data
    SearchResponse "1" --> "1" MetaModel : meta
```

Sources: [skillnet-ai/src/skillnet_ai/models.py:1-42]()

### Top-Level Fields

| Field | Type | Description |
|:---|:---|:---|
| `success` | boolean | `true` if the request succeeded; `false` on backend error. |
| `data` | array of `SkillModel` | The matched skills. Empty array `[]` if no matches. |
| `meta` | `MetaModel` | Query metadata and pagination info. |

### `SkillModel` Fields

Each object in `data` conforms to the `SkillModel` Pydantic model defined at [skillnet-ai/src/skillnet_ai/models.py:4-12]().

| Field | Type | Description |
|:---|:---|:---|
| `skill_name` | string | Unique skill identifier / display name. |
| `skill_description` | string \| null | Human-readable description of what the skill does. |
| `author` | string \| null | GitHub username or organization of the skill author. |
| `stars` | integer | GitHub star count. Defaults to `0`. |
| `skill_url` | string \| null | GitHub URL for the skill package directory. Use this with `client.download()`. |
| `category` | string \| null | Skill category label (e.g., `"Productivity"`, `"Development"`). |
| `evaluation` | object \| null | Pre-computed evaluation scores. See structure below. |

#### `evaluation` Sub-Object

When present, `evaluation` contains one key per dimension, each with `level` and `reason` fields:

```json
{
  "safety":          { "level": "Good",    "reason": "No destructive operations." },
  "completeness":    { "level": "Average", "reason": "Missing error handling." },
  "executability":   { "level": "Good",    "reason": "Scripts are runnable." },
  "maintainability": { "level": "Average", "reason": "Minimal inline comments." },
  "cost_awareness":  { "level": "Good",    "reason": "No LLM calls at runtime." }
}
```

`level` is one of `"Good"`, `"Average"`, or `"Poor"`.

### `MetaModel` Fields

Defined at [skillnet-ai/src/skillnet_ai/models.py:14-36]().

| Field | Type | Modes | Description |
|:---|:---|:---|:---|
| `query` | string \| null | Both | The `q` value from the request. |
| `search_mode` | string | Both | `"keyword"` or `"vector"`. |
| `category` | string \| null | Both | The `category` filter applied, if any. |
| `limit` | integer | Both | The `limit` applied to the query. |
| `total` | integer | Both | Total number of matching results (before limit). |
| `page` | integer \| null | Keyword only | Current page number. `null` in vector mode. |
| `min_stars` | integer \| null | Keyword only | Star filter applied. `null` in vector mode. |
| `sort_by` | string \| null | Keyword only | Sort field used. `null` in vector mode. |
| `sort_order` | string \| null | Keyword only | Sort direction (e.g., `"desc"`). `null` in vector mode. |
| `threshold` | float \| null | Vector only | Similarity threshold applied. `null` in keyword mode. |

> `MetaModel` uses `extra = "ignore"` ([skillnet-ai/src/skillnet_ai/models.py:35-36]()), so unrecognized fields from the API are silently dropped.

Sources: [skillnet-ai/src/skillnet_ai/models.py:1-42](), [skills/skillnet/references/api-reference.md:22-52]()

---

## Full Response Example

**Keyword search response:**

```json
{
  "success": true,
  "data": [
    {
      "skill_name": "pdf-extractor-v1",
      "skill_description": "Extracts text and tables from PDF documents.",
      "author": "openkg-team",
      "stars": 128,
      "skill_url": "https://github.com/openkg-team/skills/tree/main/skills/pdf-extractor-v1",
      "category": "Productivity",
      "evaluation": {
        "safety":          { "level": "Good",    "reason": "No system calls." },
        "completeness":    { "level": "Good",    "reason": "Full SKILL.md and scripts." },
        "executability":   { "level": "Good",    "reason": "Dependencies listed." },
        "maintainability": { "level": "Average", "reason": "Limited inline docs." },
        "cost_awareness":  { "level": "Good",    "reason": "No LLM calls." }
      }
    }
  ],
  "meta": {
    "query": "pdf",
    "search_mode": "keyword",
    "category": null,
    "limit": 10,
    "total": 42,
    "page": 1,
    "min_stars": 0,
    "sort_by": "stars",
    "sort_order": "desc",
    "threshold": null
  }
}
```

Sources: [README.md:128-144](), [skills/skillnet/references/api-reference.md:22-52]()

---

## SDK Integration

**Diagram: How `SkillNetSearcher` Maps to the API**

```mermaid
flowchart LR
    subgraph SDK["skillnet_ai package"]
        CLIENT["SkillNetClient\nclient.py"]
        SEARCHER["SkillNetSearcher\nsearcher.py"]
        SEARCHRESP["SearchResponse\nmodels.py"]
        SKILLMODEL["SkillModel\nmodels.py"]
        METAMODEL["MetaModel\nmodels.py"]
    end

    subgraph API["REST API"]
        ENDPOINT["GET /v1/search\napi-skillnet.openkg.cn"]
    end

    CLIENT -->|"delegates to search()"| SEARCHER
    SEARCHER -->|"requests.Session.get()\nparams dict"| ENDPOINT
    ENDPOINT -->|"JSON body"| SEARCHRESP
    SEARCHRESP -->|"data list"| SKILLMODEL
    SEARCHRESP -->|"meta object"| METAMODEL
    SEARCHER -->|"returns List[SkillModel]"| CLIENT
```

The `SkillNetSearcher.__init__` sets the base URL to `http://api-skillnet.openkg.cn` by default and appends `/v1/search` for all search calls ([skillnet-ai/src/skillnet_ai/searcher.py:14-19]()). The session sets a `User-Agent` header of `SkillNet-Python-SDK/0.1.0`.

Parameter construction logic in `SkillNetSearcher.search()` [skillnet-ai/src/skillnet_ai/searcher.py:56-77]() builds a base `params` dict with `q`, `mode`, `category`, and `limit`, then appends mode-specific parameters. `None` values are stripped before the request is sent, so unset optional parameters are not included in the query string.

Sources: [skillnet-ai/src/skillnet_ai/searcher.py:1-101](), [skillnet-ai/src/skillnet_ai/models.py:1-42]()

---

## `curl` Examples

### Keyword Search (default)

```bash
curl "http://api-skillnet.openkg.cn/v1/search?q=pdf&sort_by=stars&limit=5"
```

### Keyword Search with Filters

```bash
curl "http://api-skillnet.openkg.cn/v1/search?q=visualization&category=Development&min_stars=10&sort_by=stars&limit=10&page=1"
```

### Semantic / Vector Search

```bash
curl "http://api-skillnet.openkg.cn/v1/search?q=reading%20charts%20and%20interpreting%20graphs&mode=vector&threshold=0.8&limit=10"
```

### Vector Search — High Precision

```bash
curl "http://api-skillnet.openkg.cn/v1/search?q=analyze%20financial%20PDF%20reports&mode=vector&threshold=0.9"
```

Sources: [README.md:103-109](), [skillnet-ai/README.md:74-84]()

---

## Error Handling

The API returns HTTP status codes to indicate request-level failures. The `success` field in the body may be `false` even on an HTTP 200 response in the case of a backend processing error.

The `SkillNetSearcher` handles this in two ways ([skillnet-ai/src/skillnet_ai/searcher.py:79-100]()):

1. `response.raise_for_status()` raises a `requests.exceptions.RequestException` for 4xx/5xx HTTP responses.
2. If `success` is `false` in a 200 response, the searcher logs a warning and returns an empty list `[]`.

| Scenario | HTTP Status | SDK Behavior |
|:---|:---|:---|
| Invalid query string (missing `q`) | 4xx | `RequestException` raised |
| Backend error | 200, `success: false` | Returns `[]`, logs warning |
| Network timeout (>15s) | — | `RequestException` raised |
| Malformed JSON response | 200 | `Exception` raised during Pydantic validation |

Sources: [skillnet-ai/src/skillnet_ai/searcher.py:79-100]()

---

## Privacy and Security

The search API operates in **read-only** mode with no authentication required. The following network boundaries apply:

- **No credentials are sent to this endpoint.** `API_KEY` and `GITHUB_TOKEN` are never forwarded to `api-skillnet.openkg.cn`.
- Only the query string (`q`) and filter parameters are transmitted — no local file content, no personal data.
- The endpoint is contacted exclusively for search and discovery. All skill downloads go directly to `raw.githubusercontent.com` via the `SkillDownloader` component (see [SDK Internals — SkillDownloader and SkillNetSearcher](#8.4)).

Sources: [skills/skillnet/references/api-reference.md:214-231]()

---

