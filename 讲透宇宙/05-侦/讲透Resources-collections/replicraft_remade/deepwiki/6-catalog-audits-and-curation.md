<!-- source: DeepWiki mcp.deepwiki.com · repo replicraft/remade · page 6 Catalog Audits and Curation · fetched 2026-11-16 -->

# Catalog Audits and Curation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/audits/2026-11-02-backlog.json](docs/audits/2026-11-02-backlog.json)
- [docs/audits/2026-11-02-catalog-links.json](docs/audits/2026-11-02-catalog-links.json)
- [docs/audits/2026-11-02-catalog.json](docs/audits/2026-11-02-catalog.json)
- [docs/audits/2026-11-02-review.md](docs/audits/2026-11-02-review.md)

</details>



The audit and curation system in Remade (`remade.wiki`) manages the long-term integrity, traceability, and validation of the open-source software catalog. Maintained under `docs/audits/`, this system combines automated data checks, external URL verification, issue backlog triage, and structured agent-driven audits to ensure catalog entries remain accurate, properly licensed, and up-to-date.

For detailed information on audit reports and agent curation skills, refer to the child pages:
- For audit data structures and metrics, see [Audit Snapshots and Reports](#6.1).
- For agent instructions and per-entry audit workflows, see [Audit Skill and Per-Entry Audits](#6.2).

```mermaid
graph TD
    A["NaturalLanguageReview"] --> B["AuditReportsDirectory"]
    B --> C["CatalogLedgerJSON"]
    B --> D["BacklogJSON"]
    B --> E["CatalogLinksJSON"]
    
    subgraph "Code Entity Space"
    C["docs/audits/2026-11-02-catalog.json"]
    D["docs/audits/2026-11-02-backlog.json"]
    E["docs/audits/2026-11-02-catalog-links.json"]
    F["docs/audits/2026-11-02-review.md"]
    end

    A --> F
```
*Sources: [docs/audits/2026-11-02-catalog.json:1-11](), [docs/audits/2026-11-02-review.md:1-5]()*, [docs/audits/2026-11-02-backlog.json:1-6]()

---

## 6.1 Audit Snapshots and Reports

Audit snapshots record point-in-time assessments of the catalog. Each audit pass generates dated ledger artifacts—such as `docs/audits/2026-11-02-catalog.json` and `docs/audits/2026-11-02-review.md`—tracking catalog coverage, schema validation status, review methodologies, and explicit maintainer holds [docs/audits/2026-11-02-catalog.json:1-54](). 

External references and URL integrity are validated across hundreds of entries, with results stored in audit link ledgers like `docs/audits/2026-11-02-catalog-links.json` [docs/audits/2026-11-02-catalog.json:29-32, docs/audits/2026-11-02-catalog-links.json:1-10](). Unresolved items (such as DNS failures or pre-release listing holds) are explicitly documented alongside resolved follow-ups [docs/audits/2026-11-02-catalog.json:55-121]().

For detailed coverage of validation metrics, schema checks, URL verification data, and maintainer dispositions, see [Audit Snapshots and Reports](#6.1).

```mermaid
graph TD
    AuditProcess["AuditSnapshotProcess"] --> CatalogLedger["docs/audits/2026-11-02-catalog.json"]
    AuditProcess --> LinkLedger["docs/audits/2026-11-02-catalog-links.json"]
    AuditProcess --> ReviewDoc["docs/audits/2026-11-02-review.md"]

    CatalogLedger --> Coverage["CoverageMetrics"]
    CatalogLedger --> Validation["SchemaValidation"]
    CatalogLedger --> Unresolved["UnresolvedHolds"]

    LinkLedger --> URLChecks["URLResponseCodes"]
    ReviewDoc --> PRDispositions["PullRequestReviews"]
```
*Sources: [docs/audits/2026-11-02-catalog.json:11-54](), [docs/audits/2026-11-02-catalog-links.json:1-20](), [docs/audits/2026-11-02-review.md:21-29]()*

---

## 6.2 Audit Skill and Per-Entry Audits

Curation workflows rely on structured backlog processing and maintainer oversight. Issue triage ledgers—such as `docs/audits/2026-11-02-backlog.json`—categorize community suggestions, questions regarding clean-room provenance (e.g., issue #120 regarding Warcraft III reimplementations), and duplicate requests [docs/audits/2026-11-02-backlog.json:6-27](). 

Per-entry audits evaluate metadata, features, and platform capabilities for individual projects (such as Zomello and UCS MailCraft), directly feeding validated updates back into the catalog YAML files [docs/audits/2026-11-02-review.md:26-28]().

For detailed guidance on agent skills, prompt configurations, issue dispositions, and per-entry audit execution, see [Audit Skill and Per-Entry Audits](#6.2).

```mermaid
graph TD
    IssueTriage["IssueBacklogTriage"] --> BacklogJSON["docs/audits/2026-11-02-backlog.json"]
    BacklogJSON --> QuestionDispositions["AwaitingAuthorOrSource"]
    BacklogJSON --> DuplicateHandling["ExistingRequestMatching"]

    PerEntryAudit["PerEntryAuditEvaluation"] --> ProjectUpdates["CatalogYAMLFiles"]
    PerEntryAudit --> MergeRecs["PullRequestDispositions"]
```
*Sources: [docs/audits/2026-11-02-backlog.json:6-46](), [docs/audits/2026-11-02-review.md:21-29]()*

---

