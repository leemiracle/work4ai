<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 8 AI Agent Skill (SKILL.md) · fetched 2026-11-16 -->

# AI Agent Skill (SKILL.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)

</details>



The `SKILL.md` file serves as a manifest and instruction set for Large Language Model (LLM) agents (such as Claude or GPT-4) to interact with the Substack API. Because Substack lacks a formal OAuth program, this skill defines the patterns required to use session-cookie authentication and the two-host architecture effectively while maintaining user safety.

## Purpose and Scope

The AI Agent Skill bridges the gap between natural language requests (e.g., "Post this to my Substack") and the technical requirements of the unofficial API. It provides a standardized set of trigger phrases, state requirements, and safety protocols to ensure agents do not perform irreversible actions—like emailing thousands of subscribers—without explicit intent.

For a detailed breakdown of the manifest structure, see [Skill Manifest Structure](#8.1).
For details on the safety protocols and error handling, see [Agent Safety Patterns](#8.2).

## Natural Language to API Mapping

The following diagram illustrates how an agent translates a user's natural language intent into specific code entities and API operations defined in the repository.

**Agent Intent Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["'Post to Substack'"] --> B["'Create a draft'"]
    A --> C["'Publish issue'"]
    end

    subgraph "Agent Skill Logic (SKILL.md)"
    B --> D["Validate Cookie"]
    D --> E["Discover Subdomain"]
    E --> F["POST /api/v1/drafts"]
    C --> G["Draft-and-Confirm Flow"]
    G --> H["PUT /api/v1/drafts/{id}/publish"]
    end

    subgraph "Code Entity Space"
    F --> I["examples/typescript/client.ts: createDraft()"]
    H --> J["examples/typescript/client.ts: publishDraft()"]
    D --> K["GET /api/v1/user/profile/self"]
    end
```
Sources: [SKILL.md:12-21](), [SKILL.md:43-96](), [examples/typescript/client.ts:60-105]()

## Core Requirements

To operate, an agent requires two specific pieces of state which must be retrieved from the user or discovered via the API:
1.  **Session Cookie**: The `connect.sid` (or `substack.sid`) value [SKILL.md:26-27]().
2.  **Publication Subdomain**: The unique identifier for the specific publication (e.g., `yournewsletter`) [SKILL.md:28-29]().

Agents are instructed to use a `User-Agent` of `Mozilla/5.0` to avoid 403 Forbidden errors triggered by Substack's WAF against default library headers [SKILL.md:38-41]().

## Operation Lifecycle

The skill defines five core operations that cover the majority of agent use cases.

| Operation | Method | Endpoint | Purpose |
| :--- | :--- | :--- | :--- |
| **Validate** | `GET` | `substack.com/api/v1/user/profile/self` | Verify cookie and list publications [SKILL.md:45-55](). |
| **Create** | `POST` | `{subdomain}.substack.com/api/v1/drafts` | Initialize a new draft issue [SKILL.md:56-72](). |
| **Update** | `PUT` | `{subdomain}.substack.com/api/v1/drafts/{id}` | Modify content of an existing draft [SKILL.md:73-84](). |
| **Publish** | `PUT` | `{subdomain}.substack.com/api/v1/drafts/{id}/publish` | **Irreversible:** Send email to subscribers [SKILL.md:85-96](). |
| **Delete** | `DELETE` | `{subdomain}.substack.com/api/v1/drafts/{id}` | Remove a draft [SKILL.md:97-103](). |

## System Constraints and Safety

The skill enforces strict "Hard Rules" to protect user data and publication integrity:
*   **Secret Handling**: Cookies must never be logged or echoed back to the user [SKILL.md:137-138]().
*   **Draft-and-Confirm**: Agents must create a draft and provide a preview URL (`https://{sub}.substack.com/publish/post/{id}`) before requesting final confirmation to publish [SKILL.md:107-115]().
*   **Rate Limiting**: Sustained requests must stay below 1 request per second [SKILL.md:143-144]().
*   **The tvOnly Trap**: Specific endpoints (like `/api/v1/subscriptions`) require the `?tvOnly=false` query parameter to avoid a 400 Bad Request [SKILL.md:146-148]().

**Agent Safety and State Flow**
```mermaid
flowchart TD
    Start["User Request"] --> Auth["Check connect.sid"]
    Auth --> Discovery["GET /api/v1/user/profile/self"]
    Discovery --> Draft["POST /api/v1/drafts"]
    Draft --> UI["Display Draft URL to User"]
    UI --> Confirm{User Confirms?}
    Confirm -- "Yes" --> Publish["PUT /api/v1/drafts/{id}/publish"]
    Confirm -- "No" --> End["End Session"]
    
    subgraph "Error Handling Logic"
    E401["401 Unauthorized"] --> ReAuth["Prompt for New Cookie"]
    E429["429 Rate Limit"] --> Wait["Back off 5s"]
    E400["400 tvOnly Trap"] --> Fix["Append ?tvOnly=false"]
    end
```
Sources: [SKILL.md:105-134](), [SKILL.md:146-163]()

## Sub-pages

### 8.1 [Skill Manifest Structure](#8.1)
Detailed documentation of the YAML front-matter, trigger phrases, and the canonical request shape used by LLMs to parse and execute the skill.

### 8.2 [Agent Safety Patterns](#8.2)
Deep dive into the safety constraints, including the draft-and-confirm flow, update-or-create fallback logic, and the error mapping table for status codes 401, 403, and 429.

---

