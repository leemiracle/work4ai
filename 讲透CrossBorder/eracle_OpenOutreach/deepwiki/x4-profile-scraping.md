<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · extra page Profile Scraping · fetched 2026-11-17 -->

# Profile Scraping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/actions/profile.py](linkedin/actions/profile.py)
- [linkedin/actions/search.py](linkedin/actions/search.py)
- [linkedin/api/client.py](linkedin/api/client.py)
- [linkedin/api/voyager.py](linkedin/api/voyager.py)
- [linkedin/exceptions.py](linkedin/exceptions.py)
- [linkedin/pipeline/search.py](linkedin/pipeline/search.py)
- [tests/api/test_voyager.py](tests/api/test_voyager.py)
- [tests/db/test_lazy_enrichment.py](tests/db/test_lazy_enrichment.py)

</details>



## Purpose and Scope

This document explains the **profile scraping** subsystem within OpenOutreach, which extracts structured data from LinkedIn profiles using the Voyager API. Profile scraping is the enrichment phase that occurs after profile discovery (see [Profile Search](#4.2.1)) and before qualification or connection actions.

The scraping process transforms a raw LinkedIn profile URL into structured JSON containing:
- Full name, headline, summary, and public identifier.
- Work positions, companies, and education history.
- Connection distance (e.g., `DISTANCE_2`) and numerical degree (e.g., `2`).
- Geographic metadata and industry information.

**Sources:** [linkedin/actions/profile.py:1-27](), [linkedin/api/voyager.py:1-76]()

---

## System Architecture

The profile scraping system consists of three primary layers:

```mermaid
graph TB
    subgraph "Action Layer"
        SCRAPE["scrape_profile()<br/>linkedin/actions/profile.py"]
    end
    
    subgraph "API Client Layer"
        API["PlaywrightLinkedinAPI<br/>linkedin/api/client.py"]
        GET_PROFILE["get_profile()"]
    end
    
    subgraph "Parsing Layer"
        VOYAGER["parse_linkedin_voyager_response()<br/>linkedin/api/voyager.py"]
        DATACLASS["LinkedInProfile<br/>Internal validation"]
    end
    
    subgraph "Session & Browser"
        SESSION["AccountSession"]
        PAGE["Playwright Page"]
    end
    
    subgraph "LinkedIn API"
        ENDPOINT["/voyager/api/identity/dash/profiles<br/>decorationId=FullProfileWithEntities-91"]
    end
    
    SCRAPE --> SESSION
    SCRAPE --> API
    API --> GET_PROFILE
    API --> PAGE
    
    GET_PROFILE --> ENDPOINT
    ENDPOINT --> VOYAGER
    VOYAGER --> DATACLASS
    
    DATACLASS --> SCRAPE
    
    SESSION --> PAGE
```

**Diagram: Profile Scraping Architecture - Code Entity Mapping**

The scraping flow begins when `scrape_profile()` is called with an `AccountSession` and a profile dictionary. The function ensures the browser is ready and instantiates a `PlaywrightLinkedinAPI` client. The client executes a `fetch()` call inside the browser context to LinkedIn's Voyager API endpoint, receives a complex JSON response, and passes it to `parse_linkedin_voyager_response()`.

**Sources:** [linkedin/actions/profile.py:13-27](), [linkedin/api/client.py:39-152](), [linkedin/api/voyager.py:194-211]()

---

## The scrape_profile Function

The primary entry point for profile enrichment is `scrape_profile()` in `linkedin/actions/profile.py`.

### Function Signature

```python
def scrape_profile(session: AccountSession, profile: dict)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `session` | `AccountSession` | The active browser session for the LinkedIn account |
| `profile` | `dict` | Dictionary containing at least a `"url"` key |

**Returns:** Tuple of `(profile, data)` where `profile` is the parsed dictionary and `data` is the raw Voyager JSON.

### Execution Flow

The function performs the following steps:
1. **Browser Check**: Calls `session.ensure_browser()` to confirm the Playwright context is alive [linkedin/actions/profile.py:17]().
2. **Throttling**: Executes `session.wait()` to maintain human-like interaction timing [linkedin/actions/profile.py:18]().
3. **API Client**: Instantiates `PlaywrightLinkedinAPI` using the session [linkedin/actions/profile.py:20]().
4. **Enrichment**: Calls `api.get_profile(profile_url=url)` which handles the network request and initial parsing [linkedin/actions/profile.py:23]().

**Sources:** [linkedin/actions/profile.py:13-27]()

---

## PlaywrightLinkedinAPI Client

The `PlaywrightLinkedinAPI` class in `linkedin/api/client.py` manages HTTP requests to LinkedIn's internal Voyager API by executing them *inside* the browser context.

### Transport Mechanism

Unlike standard HTTP libraries, the client uses `page.evaluate()` to run a `fetch()` command within the LinkedIn page [linkedin/api/client.py:79-93](). This ensures:
- All browser-injected headers (e.g., `x-li-track`, `user-agent`) are included.
- Cookies are automatically handled by the browser.
- The request appears to originate from a real user action.

### Header Construction

The client manually extracts the `JSESSIONID` from the browser context to populate the `csrf-token` header, required for Voyager API validation [linkedin/api/client.py:51-63]().

### get_profile Method

The `get_profile()` method constructs the request to the Voyager identity endpoint:
- **Endpoint**: `https://www.linkedin.com/voyager/api/identity/dash/profiles` [linkedin/api/client.py:144]().
- **Decoration**: `FullProfileWithEntities-91` is used to retrieve comprehensive profile data [linkedin/api/client.py:137]().
- **Retries**: Uses `tenacity` to retry on `IOError` with exponential backoff [linkedin/api/client.py:121-126]().

### Connection Degree Detection

A specialized method `get_connection_degree()` uses a lightweight decoration (`TopCardSupplementary-120`) to specifically fetch the relationship status (1st, 2nd, or 3rd degree) when full profile data is not required [linkedin/api/client.py:154-182]().

**Sources:** [linkedin/api/client.py:39-183]()

---

## Voyager API Response Parsing

The `parse_linkedin_voyager_response()` function in `linkedin/api/voyager.py` transforms LinkedIn's URN-heavy JSON into a clean dictionary.

### Parsing Logic

LinkedIn's Voyager API returns a "normalized" response where entities are stored in an `included` array and referenced by URNs.

1. **Reference Resolution**: `_resolve_references()` builds a map of `urn -> entity` for O(1) lookup [linkedin/api/voyager.py:82-88]().
2. **Dereferencing**: `_resolve_star_field()` resolves fields prefixed with `*` (e.g., `*company`) into their full objects [linkedin/api/voyager.py:91-98]().
3. **Entity Extraction**:
    - **Positions**: `_enrich_position()` resolves company names and URNs [linkedin/api/voyager.py:116-127]().
    - **Education**: `_enrich_education()` resolves school entities [linkedin/api/voyager.py:130-139]().
    - **Relationship**: `_extract_connection_info()` parses the `memberRelationshipUnion` to determine connection distance [linkedin/api/voyager.py:155-168]().

### Data Structures

The parser uses internal dataclasses (`LinkedInProfile`, `Position`, `Education`) to enforce structure before converting to a final JSON-serializable dictionary using `asdict()` [linkedin/api/voyager.py:21-76](), [linkedin/api/voyager.py:258-262]().

**Sources:** [linkedin/api/voyager.py:1-263]()

---

## Error Handling and Redirects

### HTTP Status Handling

The client maps HTTP status codes to specific exceptions in `_check_profile_response()`:
- **401**: `AuthenticationError` (Session expired) [linkedin/api/client.py:109-111]().
- **403/404**: `ProfileInaccessibleError` (Private or deleted profile) [linkedin/api/client.py:112-115]().
- **Other failures**: `IOError` to trigger retries [linkedin/api/client.py:116-119]().

### Profile Redirects

During navigation in `linkedin/actions/search.py`, the system detects if LinkedIn redirects a public ID (slug) to a new one (e.g., if a user changed their URL). `_detect_profile_redirect()` compares the target ID with the current URL and updates the database via `update_lead_slug()` if a mismatch is found [linkedin/actions/search.py:37-46]().

**Sources:** [linkedin/api/client.py:107-120](), [linkedin/actions/search.py:18-46](), [linkedin/exceptions.py:1-25]()

---

## Auto-Enrichment during Navigation

OpenOutreach performs "opportunistic" enrichment. Whenever the browser navigates to a search page or a profile page, the system extracts all visible LinkedIn URLs using `extract_in_urls()` [linkedin/actions/search.py:64-65](). These URLs are passed to `discover_and_enrich()`, which adds new leads to the CRM and attempts to fetch their basic metadata if they are not yet known [linkedin/actions/search.py:105-106]().

**Sources:** [linkedin/actions/search.py:49-66](), [linkedin/actions/search.py:98-107]()

---

## Summary of Key Entities

| Code Entity | Role |
|-------------|------|
| `scrape_profile` | High-level action to enrich a profile dictionary [linkedin/actions/profile.py:13](). |
| `PlaywrightLinkedinAPI` | Client that executes Voyager requests inside the browser [linkedin/api/client.py:39](). |
| `parse_linkedin_voyager_response` | Logic for dereferencing URNs and building the profile dict [linkedin/api/voyager.py:194](). |
| `LinkedInProfile` | Dataclass defining the structured schema for profile data [linkedin/api/voyager.py:54](). |
| `visit_profile` | Navigates to a profile and triggers opportunistic discovery [linkedin/actions/search.py:49](). |

**Sources:** [linkedin/actions/profile.py:1-27](), [linkedin/api/client.py:39-152](), [linkedin/api/voyager.py:1-76](), [linkedin/actions/search.py:49-66]()

---

