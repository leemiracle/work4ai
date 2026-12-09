<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 8 Usage, Sessions & Observability · fetched 2026-11-28 -->

# Usage, Sessions & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/subsystems/gateway-sessions.md](docs/subsystems/gateway-sessions.md)
- [internal/agent/wsl_antigravity_test.go](internal/agent/wsl_antigravity_test.go)
- [internal/gui/sessions.go](internal/gui/sessions.go)
- [internal/gui/sessions_codex_test.go](internal/gui/sessions_codex_test.go)
- [internal/gui/sessions_manage.go](internal/gui/sessions_manage.go)
- [internal/gui/usage.go](internal/gui/usage.go)
- [internal/gui/warm_gc_test.go](internal/gui/warm_gc_test.go)
- [internal/provider/kiro_main_test.go](internal/provider/kiro_main_test.go)
- [internal/sessions/agy.go](internal/sessions/agy.go)
- [internal/sessions/agy_test.go](internal/sessions/agy_test.go)
- [internal/sessions/antigravity_app.go](internal/sessions/antigravity_app.go)
- [internal/sessions/antigravity_app_test.go](internal/sessions/antigravity_app_test.go)
- [internal/sessions/call_cache.go](internal/sessions/call_cache.go)
- [internal/sessions/call_cache_load_test.go](internal/sessions/call_cache_load_test.go)
- [internal/sessions/calls.go](internal/sessions/calls.go)
- [internal/sessions/calls_agy.go](internal/sessions/calls_agy.go)
- [internal/sessions/calls_agy_times_test.go](internal/sessions/calls_agy_times_test.go)
- [internal/sessions/calls_droid.go](internal/sessions/calls_droid.go)
- [internal/sessions/calls_droid_test.go](internal/sessions/calls_droid_test.go)
- [internal/sessions/calls_test.go](internal/sessions/calls_test.go)
- [internal/sessions/external.go](internal/sessions/external.go)
- [internal/sessions/manage.go](internal/sessions/manage.go)
- [internal/sessions/raft.go](internal/sessions/raft.go)
- [internal/sessions/sessions.go](internal/sessions/sessions.go)
- [internal/sessions/stats.go](internal/sessions/stats.go)
- [internal/sessions/stats_test.go](internal/sessions/stats_test.go)
- [internal/sessions/testdata/agy-sessions/brain/1fcab41f-d57c-4ef4-b4d3-6bcdb84853e5/.system_generated/logs/transcript_full.jsonl](internal/sessions/testdata/agy-sessions/brain/1fcab41f-d57c-4ef4-b4d3-6bcdb84853e5/.system_generated/logs/transcript_full.jsonl)
- [internal/sessions/testdata/agy-sessions/brain/2c228855-9d7d-4fba-b2a6-9c9af1d279f7/.system_generated/logs/transcript_full.jsonl](internal/sessions/testdata/agy-sessions/brain/2c228855-9d7d-4fba-b2a6-9c9af1d279f7/.system_generated/logs/transcript_full.jsonl)
- [internal/sessions/testdata/agy-sessions/brain/9c462bce-9709-47a1-9655-4ddd39f54270/.system_generated/logs/transcript_full.jsonl](internal/sessions/testdata/agy-sessions/brain/9c462bce-9709-47a1-9655-4ddd39f54270/.system_generated/logs/transcript_full.jsonl)
- [internal/sessions/testdata/agy-sessions/conversation_summaries.db](internal/sessions/testdata/agy-sessions/conversation_summaries.db)
- [internal/sessions/testdata/agy-times/steps.tsv](internal/sessions/testdata/agy-times/steps.tsv)
- [internal/sessions/testdata/agy-times/transcript_full.jsonl](internal/sessions/testdata/agy-times/transcript_full.jsonl)
- [internal/sessions/wsl_antigravity_test.go](internal/sessions/wsl_antigravity_test.go)
- [internal/testenv/offline.go](internal/testenv/offline.go)
- [internal/testenv/offline_test.go](internal/testenv/offline_test.go)
- [internal/usage/agy_match_test.go](internal/usage/agy_match_test.go)
- [internal/usage/block_price.go](internal/usage/block_price.go)
- [internal/usage/block_price_test.go](internal/usage/block_price_test.go)
- [internal/usage/codex_actors.go](internal/usage/codex_actors.go)
- [internal/usage/codex_actors_test.go](internal/usage/codex_actors_test.go)
- [internal/usage/codex_effort_shared_test.go](internal/usage/codex_effort_shared_test.go)
- [internal/usage/codex_fold_ids_test.go](internal/usage/codex_fold_ids_test.go)
- [internal/usage/codex_identity.go](internal/usage/codex_identity.go)
- [internal/usage/codex_identity_test.go](internal/usage/codex_identity_test.go)
- [internal/usage/codex_pairs_ids_test.go](internal/usage/codex_pairs_ids_test.go)
- [internal/usage/direct_test.go](internal/usage/direct_test.go)
- [internal/usage/ledger.go](internal/usage/ledger.go)
- [internal/usage/ledger_test.go](internal/usage/ledger_test.go)
- [internal/usage/main_test.go](internal/usage/main_test.go)
- [internal/usage/match_chunks.go](internal/usage/match_chunks.go)
- [internal/usage/match_chunks_test.go](internal/usage/match_chunks_test.go)
- [internal/usage/pack_archive_test.go](internal/usage/pack_archive_test.go)
- [internal/usage/pair_bench_test.go](internal/usage/pair_bench_test.go)
- [internal/usage/pair_scratch_test.go](internal/usage/pair_scratch_test.go)
- [internal/usage/refset.go](internal/usage/refset.go)
- [internal/usage/refset_test.go](internal/usage/refset_test.go)
- [internal/usage/request_build_share.go](internal/usage/request_build_share.go)
- [internal/usage/request_build_share_test.go](internal/usage/request_build_share_test.go)
- [internal/usage/request_day_test.go](internal/usage/request_day_test.go)
- [internal/usage/request_page.go](internal/usage/request_page.go)
- [internal/usage/request_page_test.go](internal/usage/request_page_test.go)
- [internal/usage/request_snapshot.go](internal/usage/request_snapshot.go)
- [internal/usage/row_shape_test.go](internal/usage/row_shape_test.go)
- [internal/usage/usage.go](internal/usage/usage.go)
- [internal/usage/usage_test.go](internal/usage/usage_test.go)

</details>



This page provides an overview of Magpie's usage accounting, cost estimation, agent session transcript readers, and OpenTelemetry (OTEL) export capabilities [internal/usage/usage.go:1-5](), [internal/sessions/sessions.go:1-12](). Magpie tracks every token consumed across requests served by the local gateway and reads native session files directly from agent directories [internal/sessions/sessions.go:1-7]() to maintain comprehensive audit trails, usage metrics, and cost rollups without leaking metadata externally unless explicitly configured [internal/usage/usage.go:1-5]().

For deep technical details, see the child pages:
- [Usage Ledger & Cost Accounting](#8.1)
- [Sessions & Transcripts](#8.2)
- [OpenTelemetry Export](#8.3)

---

## 8.1 Usage Ledger & Cost Accounting

Magpie records every HTTP request served by the proxy into a local JSON-lines ledger file [internal/usage/usage.go:1-5](). Each `Record` tracks input/output tokens, cache reads/writes (`cache_read`, `cache_write`), reasoning effort, latency metrics (`TTFT`, processing time), and status codes [internal/usage/usage.go:30-106](). 

The `internal/usage` package provides filtering (`Filter`), period summaries (`Period`), cost calculation using dynamic model pricing from catalog syncs, and request page pagination cache (`RequestPage`) [internal/usage/ledger.go:22-120](), [internal/usage/request_page.go:36-67](). HTTP APIs under `internal/gui/usage.go` expose these metrics for the graphical dashboard [internal/gui/usage.go:178-189]().

```mermaid
---
title: "Usage Ledger & Cost Accounting Pipeline"
---
graph TD
    HttpReq["http.Request"] --> RecordAlloc["internal/usage.Record"]
    RecordAlloc --> LedgerAppend["internal/usage.Append"]
    LedgerAppend --> JSONLines["usage.jsonl"]
    JSONLines --> LedgerQuery["internal/usage.LedgerOf"]
    LedgerQuery --> PageCache["internal/usage.RequestPage"]
    
    subgraph NaturalLanguageSpace
        NL1["Natural Language: Request Audit & Cost Ledger"] --> CE1["Code Entities: internal/usage package structures"]
    end
```
*Figure 1: Request logging and ledger aggregation flow bridging Natural Language Space to Code Entity Space.*

Sources: [internal/usage/usage.go:1-130](), [internal/usage/ledger.go:22-120](), [internal/usage/request_page.go:36-67](), [internal/gui/usage.go:178-189]()

For details, see [Usage Ledger & Cost Accounting](#8.1).

---

## 8.2 Sessions & Transcripts

Magpie inspects native session logs stored by various coding agents—such as Claude Code (`projects/*/*.jsonl`), Codex rollout logs, Pi, Droid, Cursor, and WorkBuddy—to extract conversation metadata, token usage, and working directory state [internal/sessions/sessions.go:1-7](). 

The `sessions` package parses these files incrementally, caching state to handle files hundreds of megabytes in size [internal/sessions/sessions.go:9-11]() and exposing structured summaries (`Session`, `Summary`, `Stats`) via the GUI and CLI [internal/sessions/sessions.go:118-160](), [internal/sessions/stats.go:19-42](). Gateway sessions can also be projected independently via `MergeExternal` [internal/sessions/external.go:36-43]().

```mermaid
---
title: "Session Files & Transcript Aggregation Pipeline"
---
graph TD
    AgentFiles["agent.Client Session Files"] --> SessionsRead["internal/sessions.List"]
    SessionsRead --> SessionStruct["internal/sessions.Session"]
    SessionStruct --> TranscriptView["internal/sessions.TranscriptOf"]
    SessionStruct --> StatsAggregation["internal/sessions.StatsFor"]
    
    subgraph NaturalLanguageSpace
        NL2["Natural Language: Agent Conversations & Sessions"] --> CE2["Code Entities: internal/sessions package structures"]
    end
```
*Figure 2: Agent session file ingestion and transcript parsing bridging Natural Language Space to Code Entity Space.*

Sources: [internal/sessions/sessions.go:1-160](), [internal/sessions/stats.go:19-42](), [internal/sessions/external.go:36-43]()

For details, see [Sessions & Transcripts](#8.2).

---

## 8.3 OpenTelemetry Export

When telemetry export is enabled, Magpie translates ledger records and gateway routing attempts into OpenTelemetry (OTEL) spans and metrics. This allows operators to export request metadata, traces, and identity wiring to external collectors without sacrificing privacy for local-only logs [internal/usage/usage.go:3-4](), [internal/usage/usage.go:126-129]().

Sources: [internal/usage/usage.go:1-130]()

For details, see [OpenTelemetry Export](#8.3).

---

