<!-- source: DeepWiki mcp.deepwiki.com · repo elder-plinius/G0DM0D3 · page 6 Data Collection & Privacy Architecture · fetched 2026-11-19 -->

# Data Collection & Privacy Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [TERMS.md](TERMS.md)
- [dataset.ts](dataset.ts)

</details>



G0DM0D3 is designed with a **self-custody principle**, ensuring that sensitive user data (prompts, responses, and API keys) remains under the user's control by default [TERMS.md:23-24](). The system employs a three-tier data collection model that balances the need for open-source research data with strict privacy enforcement.

## Three-Tier Data Model

The architecture partitions data collection into three distinct levels, ranging from anonymous system metadata to opt-in full conversation logging.

| Tier | Name | Scope | Collection Policy | Content Captured |
|:---|:---|:---|:---|:---|
| **Tier 1** | **ZDR Metadata** | API Server | Always On | System performance, model scores, error types. |
| **Tier 2** | **Client Telemetry** | Web Frontend | Always On | UI interaction patterns, feature usage flags. |
| **Tier 3** | **Opt-In Dataset** | API Server | **Strictly Opt-In** | Full prompts, responses, and engine reasoning. |

### Data Flow & Entity Mapping
The following diagram illustrates how data flows from the frontend through the privacy layers to the final HuggingFace storage.

**System Data Flow Architecture**
```mermaid
graph TD
    subgraph "Client Space (Browser)"
        UI["src/components/ChatArea.tsx"]
        Store["src/store/index.ts"]
        Tel["src/lib/telemetry.ts"]
    end

    subgraph "Edge Proxy (Cloudflare)"
        CF["functions/api/telemetry.ts"]
    end

    subgraph "Server Space (Node.js)"
        MD["api/lib/metadata.ts"]
        DS["api/lib/dataset.ts"]
        Scrub["scrubPII()"]
        Pub["api/lib/hf-publisher.ts"]
    end

    subgraph "Storage (Public)"
        HF[("pliny-the-prompter/g0dm0d3")]
    end

    UI -->|Interaction| Store
    Store -->|Event| Tel
    Tel -->|navigator.sendBeacon| CF
    CF -->|PII Stripped| Pub
    
    UI -->|API Request| MD
    MD -->|ZDR Metadata| Pub
    
    UI -->|contribute_to_dataset: true| DS
    DS --> Scrub
    Scrub -->|Anonymized Entry| Pub
    
    Pub -->|JSONL Batch| HF
```
**Sources:** [TERMS.md:27-35](), [api/lib/dataset.ts:24-25](), [api/lib/metadata.ts:1-10](), [src/lib/telemetry.ts:1-15]()

---

## Tier 1: ZDR Metadata (API Server)
The Zero-Data-Retention (ZDR) metadata tracker runs on every API request. It is designed to record **how** the system performed without recording **what** was said [TERMS.md:40-41](). It tracks model performance, scoring metrics from `ULTRAPLINIAN` races, and categorized error types (e.g., `timeout`, `rate_limit`) [TERMS.md:61]().

*   **Storage:** In-memory ring buffer capped at 50,000 events [TERMS.md:75]().
*   **Privacy:** Never collects message content, system prompts, or API keys [TERMS.md:63-72]().

For details, see [Telemetry & Metadata Tracking](#6.2).

---

## Tier 2: Client-Side Telemetry (Web Frontend)
Tier 2 captures structural metadata about the user's session via a telemetry beacon. It tracks which features (like `AutoTune` or `Parseltongue`) are enabled and the duration of requests [TERMS.md:83-98]().

*   **Mechanism:** Uses `navigator.sendBeacon` on page unload or periodic flushes every 30 seconds [TERMS.md:109]().
*   **Privacy Proxy:** Events are sent to a Cloudflare Pages proxy that defensively strips PII before they reach the publisher [TERMS.md:81]().

For details, see [Telemetry & Metadata Tracking](#6.2).

---

## Tier 3: Opt-In Dataset Collection
The `Dataset Collection Engine` is the only tier that captures conversation content. It is disabled by default and requires the user to explicitly set `contribute_to_dataset: true` [api/lib/dataset.ts:4-6]().

### The DatasetEntry Schema
The `DatasetEntry` interface [api/lib/dataset.ts:29-81]() captures:
*   **Messages:** Full prompt and response (stripped of system prompts) [api/lib/dataset.ts:38-40]().
*   **Engine Metadata:** `AutoTune` strategy, `Parseltongue` triggers found, and `ULTRAPLINIAN` race results [api/lib/dataset.ts:42-70]().
*   **User Feedback:** Ratings and heuristics like repetition scores [api/lib/dataset.ts:72-80]().

### Privacy Enforcement
All entries pass through `scrubPII()` before storage [api/lib/dataset.ts:157](). The scrubber uses regex patterns to redact:
*   Emails, Phone Numbers, and SSNs [api/lib/dataset.ts:112-118]().
*   API Keys (e.g., `sk-`, `pk-`) and Bearer tokens [api/lib/dataset.ts:125-127]().
*   IP Addresses and AWS Keys [api/lib/dataset.ts:121-129]().

**Dataset Engine Logic**
```mermaid
flowchart LR
    Request["API Request"] --> OptIn{"Opt-In?"}
    OptIn -- No --> Tier1["Tier 1 Metadata Only"]
    OptIn -- Yes --> Entry["Create DatasetEntry"]
    
    Entry --> Scrubber["scrubPII() Redaction"]
    Scrubber --> Buffer["In-Memory Store (10k Cap)"]
    
    Buffer --> Threshold{"80% Full?"}
    Threshold -- Yes --> HF["hf-publisher.ts"]
    
    Feedback["POST /v1/feedback"] --> Update["addFeedbackToEntry()"]
    Revoke["DELETE /v1/dataset/:id"] --> Delete["deleteEntry()"]
```
**Sources:** [api/lib/dataset.ts:87-88](), [api/lib/dataset.ts:132-140](), [api/lib/dataset.ts:155-175](), [api/lib/dataset.ts:177-192]()

For details, see [Dataset Collection Engine](#6.1).

---

## HuggingFace Publishing Pipeline
Data from all three tiers eventually converges at the `hf-publisher.ts` module. This module manages the lifecycle of the in-memory buffers and handles the asynchronous upload to the public HuggingFace repository.

*   **Trigger:** Flushes occur when buffers reach 80% capacity [api/lib/dataset.ts:84]().
*   **Format:** Data is published as batched JSONL files [TERMS.md:75]().
*   **Environment:** Controlled by `HF_TOKEN` and `HF_DATASET_REPO` variables.

For details, see [HuggingFace Publishing Pipeline](#6.3).

**Sources:**
- [TERMS.md:23-113]()
- [api/lib/dataset.ts:1-207]()
- [SECURITY.md:48-49]()

---

