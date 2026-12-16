<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 2 Authentication · fetched 2026-11-16 -->

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTH.md](AUTH.md)

</details>



Substack does not provide a formal API key program or OAuth2 flows for third-party integrations. Instead, the API relies entirely on **session-cookie authentication**, leveraging the same identifiers used by the web application to maintain user state [AUTH.md:3-5]().

## System Overview

Authentication is achieved by passing browser-generated session cookies in the `Cookie` header of every request. Because Substack uses a standard Express-based session management system, these cookies are long-lived and grant full administrative access to the associated account [AUTH.md:11-12, 85-90]().

### Authentication Flow
The following diagram illustrates how a client (browser or script) transitions from a standard login to an authenticated API state.

**Auth State Transition**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User logs in via Web UI"]
        Script["Server-side Script / SDK"]
    end

    subgraph "Code Entity Space"
        Browser["Browser Storage"]
        Cookie1["connect.sid"]
        Cookie2["substack.sid"]
        Request["fetch() / requests.get()"]
        UA["User-Agent Header"]
    end

    User --> Browser
    Browser -- "Extract via DevTools" --> Script
    Script -- "Injects into" --> Request
    Cookie1 -.-> Request
    Cookie2 -.-> Request
    UA -- "Mozilla/5.0" --> Request
    Request -- "HTTPS with Cookie Header" --> SubstackAPI["Substack API"]
```
Sources: [AUTH.md:3-22](), [AUTH.md:102-120]()

## Key Authentication Components

### Session Cookies
Substack utilizes two primary cookie identifiers. While `connect.sid` is the modern standard for Express-signed cookies, older accounts or specific legacy endpoints may still reference `substack.sid` [AUTH.md:9-12]().

For more details on cookie formats, the `s%3A` prefix, and security flags, see **[Session Cookies: connect.sid & substack.sid](#2.1)**.

### Extraction Methods
Since cookies are marked as `HttpOnly`, they cannot be accessed via standard client-side JavaScript (`document.cookie`). Developers must use manual or elevated-permission methods to retrieve them [AUTH.md:24-26]().

| Method | Tooling | Effort |
| :--- | :--- | :--- |
| **Browser Extension** | `chrome.cookies` API | Low (Automated) |
| **DevTools** | Application Tab | Medium (Manual) |
| **Network Inspection** | Request Headers | Medium (Manual) |

For step-by-step guides on these methods, see **[Extracting the Cookie](#2.2)**.

### Implementation & Constraints
When using these cookies in server-side environments (Node.js, Python), specific headers like `User-Agent` must be spoofed to avoid 403 Forbidden errors triggered by Substack’s Web Application Firewall (WAF) [AUTH.md:107, 118]().

**Client-Side Entity Mapping**
```mermaid
graph LR
    subgraph "Client Entities"
        SDK["examples/typescript/client.ts"]
        Curl["examples/curl/01-validate-cookie.sh"]
    end

    subgraph "Auth Requirements"
        Header["'Cookie' Header"]
        Value["'connect.sid=s%3A...'"]
        Spoof["'User-Agent': 'Mozilla/5.0'"]
    end

    SDK --> Header
    Curl --> Header
    Header --> Value
    SDK --> Spoof
    Curl --> Spoof
```
Sources: [AUTH.md:102-120](), [examples/typescript/client.ts:1-10](), [examples/curl/01-validate-cookie.sh:1-5]()

For implementation examples and a diagnostic table for common status codes (like the `400 {tvOnly}` error), see **[Sending Cookies from Server-Side Code](#2.3)**.

## Security and Rate Limits

*   **Scope:** A single session cookie grants the ability to create/delete drafts, modify publication settings, and access subscriber lists [AUTH.md:85-90]().
*   **Persistence:** Cookies typically remain valid for **months** and persist through Multi-Factor Authentication (MFA) challenges [AUTH.md:30-31]().
*   **Rate Limiting:** While not officially documented, the API supports sustained traffic at **<1 request per second**. Exceeding this threshold results in `429 Too Many Requests` [AUTH.md:79-81]().

Sources: [AUTH.md:30-33](), [AUTH.md:79-81](), [AUTH.md:85-92]()

---

