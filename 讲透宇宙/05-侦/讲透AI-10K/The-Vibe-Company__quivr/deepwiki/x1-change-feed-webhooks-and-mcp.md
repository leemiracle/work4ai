<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · extra page Change Feed, Webhooks and MCP · fetched 2026-11-19 -->

# Change Feed, Webhooks and MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/adapters/postgres/changes.go](internal/adapters/postgres/changes.go)
- [internal/adapters/postgres/changes_measurement_test.go](internal/adapters/postgres/changes_measurement_test.go)
- [internal/adapters/postgres/changes_test.go](internal/adapters/postgres/changes_test.go)
- [internal/adapters/postgres/delivery_batch.go](internal/adapters/postgres/delivery_batch.go)
- [internal/adapters/postgres/match_batch.go](internal/adapters/postgres/match_batch.go)
- [internal/changes/changes.go](internal/changes/changes.go)
- [internal/online/mcp.go](internal/online/mcp.go)
- [internal/online/mcp_catalogue.go](internal/online/mcp_catalogue.go)
- [internal/online/mcp_stdio.go](internal/online/mcp_stdio.go)
- [internal/online/online.go](internal/online/online.go)
- [internal/online/search.go](internal/online/search.go)
- [internal/online/search_test.go](internal/online/search_test.go)
- [internal/transport/httpapi/changes.go](internal/transport/httpapi/changes.go)
- [internal/transport/httpapi/changes_test.go](internal/transport/httpapi/changes_test.go)
- [scripts/contracts.sh](scripts/contracts.sh)
- [tests/acceptance/catalog_test.go](tests/acceptance/catalog_test.go)
- [tests/acceptance/changes_test.go](tests/acceptance/changes_test.go)
- [tests/acceptance/ingestion_batch_test.go](tests/acceptance/ingestion_batch_test.go)
- [tests/acceptance/search_mcp_test.go](tests/acceptance/search_mcp_test.go)
- [tests/acceptance/upload_test.go](tests/acceptance/upload_test.go)

</details>



This page covers the technical implementation of Quivr's real-time and online integration surfaces: the durable change feed via `/v0/changes` polling and Server-Sent Events (SSE) streaming, cursor lifecycle management (expiry, resync, and pruning), webhook delivery mechanics with outbox leasing and signatures, and the Model Context Protocol (MCP) surface enabling AI agents to interact with running Quivr engines.

---

## 1. Change Feed Polling and SSE Streaming

The change feed exposes a commit-ordered event journal (`internal/changes/changes.go`) via HTTP endpoints managed by `internal/transport/httpapi/changes.go`. Clients consume either by polling paginated results (`pollChanges`) or by maintaining a persistent Server-Sent Events stream (`streamChanges`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Client Polls Changes"] --> B["Client Opens SSE Stream"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        C["httpapi.(*API).pollChanges"] --> D["changes.Service.Poll"]
        E["httpapi.(*API).streamChanges"] --> F["changes.Service.Start"]
        F --> G["changes.Service.Read"]
    end
    A --> C
    B --> E

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/transport/httpapi/changes.go:72-191]`, `[internal/changes/changes.go:119-193]()`

When an HTTP request hits `/v0/changes`, `changeRequest` validates query parameters (`corpus_id`, `cursor`, `limit`) and authorizes the operation against the caller's `corpus.Scope` (`[internal/transport/httpapi/changes.go:52-70]()`). 

For SSE streaming (`streamChanges`), the connection bypasses standard request timeouts, registers read/write deadlines (`streamWriteTimeout = 10 * time.Second`, `streamKeepalive = 15 * time.Second`), and flushes frames (`event: checkpoint`, `event: change`, `: keepalive`, `event: stream_error`) using `http.NewResponseController` (`[internal/transport/httpapi/changes.go:101-191]()`).

Sources: `[internal/transport/httpapi/changes.go:30-191]`, `[internal/changes/changes.go:119-193]()`

---

## 2. Cursor Expiry, Resync, and Journal Pruning

Durability and synchronization over large spans of time require managing cursor state. The PostgreSQL adapter (`internal/adapters/postgres/changes.go`) implements `changes.SnapshotJournal`, managing short-lived snapshot references (`change_feed_starts`) and prunes (`change_journal_prunes`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        H["Cursor Expires Due to Age"] --> I["Resynchronize via Catalog"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        J["postgres.ChangeStore.ReadChangesResume"] --> K["Table: change_feed_starts"]
        J --> L["Table: change_journal_prunes"]
        I --> M["changes.ResyncURL"]
    end
    H --> J
    I --> M

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/adapters/postgres/changes.go:22-153]`, `[internal/changes/changes.go:34-36]()`

`ReadChangesResume` evaluates cursor validity within a single transaction snapshot (`[internal/adapters/postgres/changes.go:87-153]()`). A cursor is marked `Expired` if:
1. It precedes the organization's pruned watermark (`change_journal_prunes`).
2. The events immediately following the cursor are older than the retention window (`changes.DefaultRetention = 7 * 24 * time.Hour`).
3. Its associated short-lived snapshot reference (`start_id` in `change_feed_starts`) has expired (`expires_at`).

When a cursor expires, the client must resynchronize by querying the record catalog using `changes.ResyncURL(corpusID)` (`[internal/changes/changes.go:34-36]()`).

Sources: `[internal/adapters/postgres/changes.go:22-153]`, `[internal/changes/changes.go:20-117]()`

---

## 3. Webhook Delivery and Retries

Outbound webhook execution relies on an outbox pattern implemented in `internal/adapters/postgres/delivery_batch.go`. Deliveries are queued, leased, and admitted in batches to guarantee atomicity and ordering across worker pools.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N["Lease Due Deliveries"] --> O["Admit Batch & Dispatch"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        P["postgres.DeliveryStore.ClaimDeliveries"] --> Q["Table: delivery_outbox"]
        R["postgres.DeliveryStore.AdmitDeliveries"] --> S["Table: deliveries"]
        R --> T["Table: monitoring_notices"]
    end
    N --> P
    O --> R

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/adapters/postgres/delivery_batch.go:21-147]()`

`ClaimDeliveries` queries `delivery_outbox` using `FOR UPDATE SKIP LOCKED` ordered by `available_at` and organization (`[internal/adapters/postgres/delivery_batch.go:21-35]()`). Leased delivery items are processed, signed according to Standard Webhooks conventions, and retried upon failure with exponential backoff.

Sources: `[internal/adapters/postgres/delivery_batch.go:14-147]()`

---

## 4. Model Context Protocol (MCP) and Online Search Surface

Quivr provides an MCP server interface via `quivr mcp` (`internal/online/mcp.go`) which exposes an AI-agent-friendly tool surface over standard input/output using JSON-RPC.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        U["AI Agent Invokes Tool"] --> V["Receive Tool Error / Payload"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        W["online.serveMCP"] --> X["mcp.NewServer"]
        Y["online.newMCPServer"] --> Z["online.searchTool"]
        Y --> AA["online.readRecordTool"]
        AB["client.ClientWithResponses"] --> AC["Public HTTP API /v0/*"]
    end
    U --> W
    Z --> AB
    AA --> AB

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
Sources: `[internal/online/mcp.go:59-185]`, `[internal/online/online.go:137-167]()`

The MCP command reads connection parameters from `QUIVR_API_URL` and `QUIVR_API_KEY` (`[internal/online/online.go:29-34]()`), configuring a generated client (`client.ClientWithResponses`) to communicate strictly through the public HTTP API (`[internal/online/online.go:137-167]()`). Profiles such as `read` restrict available tools to non-destructive actions (`list_corpora`, `search`, `read_record`) (`[internal/online/mcp.go:111-147]()`).

Sources: `[internal/online/mcp.go:19-185]`, `[internal/online/online.go:29-167]()`

---

