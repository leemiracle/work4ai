<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · extra page Atlassian, Ticketing and CRM Connectors · fetched 2026-11-19 -->

# Atlassian, Ticketing and CRM Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/ee/onyx/external_permissions/jira/group_sync.py](backend/ee/onyx/external_permissions/jira/group_sync.py)
- [backend/ee/onyx/external_permissions/jira/page_access.py](backend/ee/onyx/external_permissions/jira/page_access.py)
- [backend/ee/onyx/external_permissions/salesforce/postprocessing.py](backend/ee/onyx/external_permissions/salesforce/postprocessing.py)
- [backend/ee/onyx/external_permissions/salesforce/utils.py](backend/ee/onyx/external_permissions/salesforce/utils.py)
- [backend/onyx/background/indexing/checkpointing_utils.py](backend/onyx/background/indexing/checkpointing_utils.py)
- [backend/onyx/connectors/atlassian_query.py](backend/onyx/connectors/atlassian_query.py)
- [backend/onyx/connectors/confluence/connector.py](backend/onyx/connectors/confluence/connector.py)
- [backend/onyx/connectors/confluence/utils.py](backend/onyx/connectors/confluence/utils.py)
- [backend/onyx/connectors/connector_runner.py](backend/onyx/connectors/connector_runner.py)
- [backend/onyx/connectors/github/capability_checks.py](backend/onyx/connectors/github/capability_checks.py)
- [backend/onyx/connectors/github/config.py](backend/onyx/connectors/github/config.py)
- [backend/onyx/connectors/github/connector.py](backend/onyx/connectors/github/connector.py)
- [backend/onyx/connectors/github/source_operations.py](backend/onyx/connectors/github/source_operations.py)
- [backend/onyx/connectors/github/utils.py](backend/onyx/connectors/github/utils.py)
- [backend/onyx/connectors/jira/access.py](backend/onyx/connectors/jira/access.py)
- [backend/onyx/connectors/jira/capability_checks.py](backend/onyx/connectors/jira/capability_checks.py)
- [backend/onyx/connectors/jira/connector.py](backend/onyx/connectors/jira/connector.py)
- [backend/onyx/connectors/jira/models.py](backend/onyx/connectors/jira/models.py)
- [backend/onyx/connectors/jira/source_operations.py](backend/onyx/connectors/jira/source_operations.py)
- [backend/onyx/connectors/jira/utils.py](backend/onyx/connectors/jira/utils.py)
- [backend/onyx/connectors/linear/capability_checks.py](backend/onyx/connectors/linear/capability_checks.py)
- [backend/onyx/connectors/mock_connector/connector.py](backend/onyx/connectors/mock_connector/connector.py)
- [backend/onyx/connectors/salesforce/auth.py](backend/onyx/connectors/salesforce/auth.py)
- [backend/onyx/connectors/salesforce/blacklist.py](backend/onyx/connectors/salesforce/blacklist.py)
- [backend/onyx/connectors/salesforce/connector.py](backend/onyx/connectors/salesforce/connector.py)
- [backend/onyx/connectors/salesforce/doc_conversion.py](backend/onyx/connectors/salesforce/doc_conversion.py)
- [backend/onyx/connectors/salesforce/models.py](backend/onyx/connectors/salesforce/models.py)
- [backend/onyx/connectors/salesforce/onyx_salesforce.py](backend/onyx/connectors/salesforce/onyx_salesforce.py)
- [backend/onyx/connectors/salesforce/salesforce_calls.py](backend/onyx/connectors/salesforce/salesforce_calls.py)
- [backend/onyx/connectors/salesforce/sqlite_functions.py](backend/onyx/connectors/salesforce/sqlite_functions.py)
- [backend/onyx/connectors/salesforce/utils.py](backend/onyx/connectors/salesforce/utils.py)
- [backend/onyx/connectors/web/connector.py](backend/onyx/connectors/web/connector.py)
- [backend/onyx/connectors/youtrack/capability_checks.py](backend/onyx/connectors/youtrack/capability_checks.py)
- [backend/onyx/connectors/zoom/client.py](backend/onyx/connectors/zoom/client.py)
- [backend/onyx/connectors/zoom/connector.py](backend/onyx/connectors/zoom/connector.py)
- [backend/onyx/connectors/zoom/endpoints.py](backend/onyx/connectors/zoom/endpoints.py)
- [backend/onyx/connectors/zoom/models.py](backend/onyx/connectors/zoom/models.py)
- [backend/onyx/connectors/zoom/recordings/discovery.py](backend/onyx/connectors/zoom/recordings/discovery.py)
- [backend/onyx/connectors/zoom/recordings/processing.py](backend/onyx/connectors/zoom/recordings/processing.py)
- [backend/onyx/connectors/zoom/recordings/session_types.py](backend/onyx/connectors/zoom/recordings/session_types.py)
- [backend/onyx/connectors/zoom/validation.py](backend/onyx/connectors/zoom/validation.py)
- [backend/onyx/utils/redaction.py](backend/onyx/utils/redaction.py)
- [backend/tests/daily/connectors/confluence/test_confluence_basic.py](backend/tests/daily/connectors/confluence/test_confluence_basic.py)
- [backend/tests/daily/connectors/confluence/test_confluence_permissions_basic.py](backend/tests/daily/connectors/confluence/test_confluence_permissions_basic.py)
- [backend/tests/daily/connectors/github/test_github_basic.py](backend/tests/daily/connectors/github/test_github_basic.py)
- [backend/tests/daily/connectors/github/test_github_capability_checks_live.py](backend/tests/daily/connectors/github/test_github_capability_checks_live.py)
- [backend/tests/daily/connectors/gmail/conftest.py](backend/tests/daily/connectors/gmail/conftest.py)
- [backend/tests/daily/connectors/gmail/test_gmail_connector.py](backend/tests/daily/connectors/gmail/test_gmail_connector.py)
- [backend/tests/daily/connectors/jira/test_jira_basic.py](backend/tests/daily/connectors/jira/test_jira_basic.py)
- [backend/tests/daily/connectors/jira/test_jira_capability_checks_live.py](backend/tests/daily/connectors/jira/test_jira_capability_checks_live.py)
- [backend/tests/daily/connectors/salesforce/test_salesforce_connector.py](backend/tests/daily/connectors/salesforce/test_salesforce_connector.py)
- [backend/tests/daily/connectors/salesforce/test_salesforce_data.json](backend/tests/daily/connectors/salesforce/test_salesforce_data.json)
- [backend/tests/daily/connectors/salesforce/test_salesforce_resolver.py](backend/tests/daily/connectors/salesforce/test_salesforce_resolver.py)
- [backend/tests/daily/connectors/slack/test_slack_perm_sync.py](backend/tests/daily/connectors/slack/test_slack_perm_sync.py)
- [backend/tests/daily/connectors/web/test_web_connector.py](backend/tests/daily/connectors/web/test_web_connector.py)
- [backend/tests/daily/connectors/zoom/test_zoom.py](backend/tests/daily/connectors/zoom/test_zoom.py)
- [backend/tests/external_dependency_unit/connectors/zoom/test_zoom_access_persistence.py](backend/tests/external_dependency_unit/connectors/zoom/test_zoom_access_persistence.py)
- [backend/tests/external_dependency_unit/permission_sync/test_github_group_sync_mixed_access.py](backend/tests/external_dependency_unit/permission_sync/test_github_group_sync_mixed_access.py)
- [backend/tests/external_dependency_unit/server/documents/test_salesforce_standard_oauth_real_dependencies.py](backend/tests/external_dependency_unit/server/documents/test_salesforce_standard_oauth_real_dependencies.py)
- [backend/tests/integration/common_utils/managers/cc_pair.py](backend/tests/integration/common_utils/managers/cc_pair.py)
- [backend/tests/integration/common_utils/managers/document_search.py](backend/tests/integration/common_utils/managers/document_search.py)
- [backend/tests/integration/connector_job_tests/github/test_github_empty_repository.py](backend/tests/integration/connector_job_tests/github/test_github_empty_repository.py)
- [backend/tests/integration/connector_job_tests/google/test_google_drive_permission_sync.py](backend/tests/integration/connector_job_tests/google/test_google_drive_permission_sync.py)
- [backend/tests/integration/connector_job_tests/slack/conftest.py](backend/tests/integration/connector_job_tests/slack/conftest.py)
- [backend/tests/integration/connector_job_tests/slack/slack_api_utils.py](backend/tests/integration/connector_job_tests/slack/slack_api_utils.py)
- [backend/tests/integration/connector_job_tests/slack/slack_channel_pool.py](backend/tests/integration/connector_job_tests/slack/slack_channel_pool.py)
- [backend/tests/integration/connector_job_tests/slack/test_permission_sync.py](backend/tests/integration/connector_job_tests/slack/test_permission_sync.py)
- [backend/tests/integration/connector_job_tests/slack/test_prune.py](backend/tests/integration/connector_job_tests/slack/test_prune.py)
- [backend/tests/integration/tests/pruning/test_pruning.py](backend/tests/integration/tests/pruning/test_pruning.py)
- [backend/tests/regression/search_quality/README.md](backend/tests/regression/search_quality/README.md)
- [backend/tests/regression/search_quality/run_search_eval.py](backend/tests/regression/search_quality/run_search_eval.py)
- [backend/tests/regression/search_quality/test_queries.json.template](backend/tests/regression/search_quality/test_queries.json.template)
- [backend/tests/unit/ee/onyx/external_permissions/jira/test_jira_group_sync.py](backend/tests/unit/ee/onyx/external_permissions/jira/test_jira_group_sync.py)
- [backend/tests/unit/ee/onyx/external_permissions/jira/test_jira_page_access.py](backend/tests/unit/ee/onyx/external_permissions/jira/test_jira_page_access.py)
- [backend/tests/unit/ee/onyx/external_permissions/salesforce/test_postprocessing.py](backend/tests/unit/ee/onyx/external_permissions/salesforce/test_postprocessing.py)
- [backend/tests/unit/ee/onyx/external_permissions/salesforce/test_salesforce_perm_cache_tenant_isolation.py](backend/tests/unit/ee/onyx/external_permissions/salesforce/test_salesforce_perm_cache_tenant_isolation.py)
- [backend/tests/unit/onyx/connectors/capability_checks/test_check_error_details.py](backend/tests/unit/onyx/connectors/capability_checks/test_check_error_details.py)
- [backend/tests/unit/onyx/connectors/confluence/test_confluence_checkpointing.py](backend/tests/unit/onyx/connectors/confluence/test_confluence_checkpointing.py)
- [backend/tests/unit/onyx/connectors/github/github_check_helpers.py](backend/tests/unit/onyx/connectors/github/github_check_helpers.py)
- [backend/tests/unit/onyx/connectors/github/test_github_base_url.py](backend/tests/unit/onyx/connectors/github/test_github_base_url.py)
- [backend/tests/unit/onyx/connectors/github/test_github_capability_checks.py](backend/tests/unit/onyx/connectors/github/test_github_capability_checks.py)
- [backend/tests/unit/onyx/connectors/github/test_github_checkpointing.py](backend/tests/unit/onyx/connectors/github/test_github_checkpointing.py)
- [backend/tests/unit/onyx/connectors/github/test_github_files.py](backend/tests/unit/onyx/connectors/github/test_github_files.py)
- [backend/tests/unit/onyx/connectors/github/test_github_perm_sync_checks.py](backend/tests/unit/onyx/connectors/github/test_github_perm_sync_checks.py)
- [backend/tests/unit/onyx/connectors/github/test_github_source_operations.py](backend/tests/unit/onyx/connectors/github/test_github_source_operations.py)
- [backend/tests/unit/onyx/connectors/gmail/thread.json](backend/tests/unit/onyx/connectors/gmail/thread.json)
- [backend/tests/unit/onyx/connectors/jira/conftest.py](backend/tests/unit/onyx/connectors/jira/conftest.py)
- [backend/tests/unit/onyx/connectors/jira/test_jira_capability_checks.py](backend/tests/unit/onyx/connectors/jira/test_jira_capability_checks.py)
- [backend/tests/unit/onyx/connectors/jira/test_jira_check_row_text.py](backend/tests/unit/onyx/connectors/jira/test_jira_check_row_text.py)
- [backend/tests/unit/onyx/connectors/jira/test_jira_checkpointing.py](backend/tests/unit/onyx/connectors/jira/test_jira_checkpointing.py)
- [backend/tests/unit/onyx/connectors/jira/test_jira_error_handling.py](backend/tests/unit/onyx/connectors/jira/test_jira_error_handling.py)
- [backend/tests/unit/onyx/connectors/jira/test_jira_large_ticket_handling.py](backend/tests/unit/onyx/connectors/jira/test_jira_large_ticket_handling.py)
- [backend/tests/unit/onyx/connectors/jira/test_jira_perm_sync_checks.py](backend/tests/unit/onyx/connectors/jira/test_jira_perm_sync_checks.py)
- [backend/tests/unit/onyx/connectors/jira/test_jira_permission_sync.py](backend/tests/unit/onyx/connectors/jira/test_jira_permission_sync.py)
- [backend/tests/unit/onyx/connectors/jira/test_jira_slim_retrieval.py](backend/tests/unit/onyx/connectors/jira/test_jira_slim_retrieval.py)
- [backend/tests/unit/onyx/connectors/jira/test_jira_source_operations.py](backend/tests/unit/onyx/connectors/jira/test_jira_source_operations.py)
- [backend/tests/unit/onyx/connectors/salesforce/test_salesforce_oauth_credentials.py](backend/tests/unit/onyx/connectors/salesforce/test_salesforce_oauth_credentials.py)
- [backend/tests/unit/onyx/connectors/salesforce/test_salesforce_reindex.py](backend/tests/unit/onyx/connectors/salesforce/test_salesforce_reindex.py)
- [backend/tests/unit/onyx/connectors/salesforce/test_salesforce_soql_url_budget.py](backend/tests/unit/onyx/connectors/salesforce/test_salesforce_soql_url_budget.py)
- [backend/tests/unit/onyx/connectors/salesforce/test_salesforce_sqlite.py](backend/tests/unit/onyx/connectors/salesforce/test_salesforce_sqlite.py)
- [backend/tests/unit/onyx/connectors/salesforce/test_yield_doc_batches.py](backend/tests/unit/onyx/connectors/salesforce/test_yield_doc_batches.py)
- [backend/tests/unit/onyx/connectors/utils.py](backend/tests/unit/onyx/connectors/utils.py)
- [backend/tests/unit/onyx/connectors/web/__init__.py](backend/tests/unit/onyx/connectors/web/__init__.py)
- [backend/tests/unit/onyx/connectors/web/test_doc_updated_at.py](backend/tests/unit/onyx/connectors/web/test_doc_updated_at.py)
- [backend/tests/unit/onyx/connectors/web/test_slim_retrieval.py](backend/tests/unit/onyx/connectors/web/test_slim_retrieval.py)
- [backend/tests/unit/onyx/connectors/web/test_web_validation_status_codes.py](backend/tests/unit/onyx/connectors/web/test_web_validation_status_codes.py)
- [backend/tests/unit/onyx/connectors/zoom/helpers.py](backend/tests/unit/onyx/connectors/zoom/helpers.py)
- [backend/tests/unit/onyx/connectors/zoom/test_zoom_client.py](backend/tests/unit/onyx/connectors/zoom/test_zoom_client.py)
- [backend/tests/unit/onyx/connectors/zoom/test_zoom_connector.py](backend/tests/unit/onyx/connectors/zoom/test_zoom_connector.py)
- [backend/tests/unit/onyx/connectors/zoom/test_zoom_discovery.py](backend/tests/unit/onyx/connectors/zoom/test_zoom_discovery.py)
- [backend/tests/unit/onyx/connectors/zoom/test_zoom_processing.py](backend/tests/unit/onyx/connectors/zoom/test_zoom_processing.py)
- [backend/tests/unit/onyx/connectors/zoom/test_zoom_reindex.py](backend/tests/unit/onyx/connectors/zoom/test_zoom_reindex.py)
- [backend/tests/unit/onyx/connectors/zoom/test_zoom_session_types.py](backend/tests/unit/onyx/connectors/zoom/test_zoom_session_types.py)
- [backend/tests/unit/onyx/connectors/zoom/zoom_api_shapes.py](backend/tests/unit/onyx/connectors/zoom/zoom_api_shapes.py)

</details>



This page covers the technical architecture, implementation patterns, data flow, checkpointing strategies, and rate limiting mechanisms for Onyx's enterprise Atlassian, ticketing, CRM, developer platforms, and web connectors. These integrations extract structured entities, attachments, comments, and permissions from complex upstream systems and convert them into normalized `Document` models for vector indexing and semantic retrieval.

---

## 1. Confluence Connector Architecture

The Confluence connector (`ConfluenceConnector`) supports both Confluence Cloud and Confluence Server/Data Center via the `is_cloud` configuration flag [backend/onyx/connectors/confluence/connector.py:1-168](). It uses a specialized client (`OnyxConfluence`) to handle complex CQL queries, pagination quirks, and Atlassian API limitations such as `CONFCLOUD-77618` ancestor restriction issues [backend/onyx/connectors/confluence/connector.py:28-36]().

### Key Classes and Data Flow
- `ConfluenceConnector`: Implements `CheckpointedConnector`, `SlimConnector`, `CredentialsConnector`, and `Resolver` interfaces [backend/onyx/connectors/confluence/connector.py:56-68]().
- `OnyxConfluence`: Wraps the upstream `atlassian.Confluence` client to inject custom CQL handling, rate-limiting handlers, and multi-tenant cache separation for users and emails.
- Attachment Processing: `process_attachment()` validates file types against allowed extensions and mime types (`OnyxFileExtensions`), handles size thresholds (`CONFLUENCE_CONNECTOR_ATTACHMENT_SIZE_THRESHOLD`), and extracts document text using `extract_file_text` or stores images via `_process_image_attachment` [backend/onyx/connectors/confluence/utils.py:47-184]().

```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] -->|Configures Space/CQL| ConfluenceConnector["ConfluenceConnector"]
    ConfluenceConnector -->|Uses Client| OnyxConfluence["OnyxConfluence"]
    OnyxConfluence -->|Queries REST/CQL API| AtlassianAPI["Atlassian Confluence Server/Cloud"]
    AtlassianAPI -->|Returns Pages/Attachments| OnyxConfluence
    OnyxConfluence -->|Processes HTML & Attachments| process_attachment["process_attachment()"]
    process_attachment -->|Extracts Text| Document["Document Object"]

    style ConfluenceConnector fill:#fff,stroke:#000,stroke-width:1px
    style OnyxConfluence fill:#fff,stroke:#000,stroke-width:1px
    style process_attachment fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Confluence Connector to Code Entity Mapping*

Sources: `backend/onyx/connectors/confluence/connector.py:1-168` [backend/onyx/connectors/confluence/connector.py:1-168](), `backend/onyx/connectors/confluence/utils.py:47-184` [backend/onyx/connectors/confluence/utils.py:47-184]()

---

## 2. Jira Connector Implementation

The Jira connector integrates with Jira Cloud (REST API v3) and Jira Server/DC (REST API v2) to ingest issues, epics, stories, tasks, bugs, attachments, and comments [backend/onyx/connectors/jira/connector.py:1-146]().

### JQL Execution and API Versioning
- `_perform_jql_search()` dynamically routes requests depending on whether the client is a cloud instance using `is_cloud_gateway()` [backend/onyx/connectors/jira/connector.py:96-146]().
- Jira Cloud (v3) uses enhanced search APIs supporting bulk ID fetching combined with cursor-based pagination tokens (`nextPageToken`), whereas older instances use legacy v2 search endpoints [backend/onyx/connectors/jira/connector.py:115-146]().
- Error parsing handles Jira REST error payloads through `jira_error_messages()` and maps HTTP status codes to Onyx connector exceptions like `ConnectorValidationError`, `CredentialExpiredError`, and `InsufficientPermissionsError` [backend/onyx/connectors/jira/connector.py:24-30]().

Sources: `backend/onyx/connectors/jira/connector.py:1-200` [backend/onyx/connectors/jira/connector.py:1-200]()

---

## 3. GitHub and GitLab Connectors

The GitHub connector (`GitHubConnector`) indexes repository file trees, pull requests, and issues with built-in rate-limit handling and file filtering [backend/onyx/connectors/github/connector.py:1-208]().

### File Filtering and Tree Indexing
- `is_indexable_path()` acts as a pure predicate to filter out non-documentation files [backend/onyx/connectors/github/connector.py:132-155](). It checks:
  1. Maximum file size (`GITHUB_MAX_FILE_SIZE_BYTES = 1_000_000`) [backend/onyx/connectors/github/connector.py:124-124]().
  2. Path segment denylists (`GITHUB_PATH_DENYLIST` containing `.git`, `node_modules`, `vendor`, `dist`, `build`, `.venv`, `__pycache__`) [backend/onyx/connectors/github/connector.py:114-122]().
  3. Indexable extensions (`GITHUB_INDEXABLE_FILE_EXTENSIONS` like `.md`, `.mdx`, `.markdown`, `.rst`, `.txt`) [backend/onyx/connectors/github/connector.py:89-95]().
  4. Extensionless documentation basenames (`GITHUB_INDEXABLE_FILENAMES` like `readme`, `license`, `changelog`, `contributing`, `codeowners`, `security`) [backend/onyx/connectors/github/connector.py:98-112]().
- Path safety validations via `is_safe_repo_path()` protect against directory traversal and malicious repository paths [backend/onyx/connectors/github/connector.py:177-190]().

Sources: `backend/onyx/connectors/github/connector.py:1-208` [backend/onyx/connectors/github/connector.py:1-208]()

---

## 4. Zendesk and Ticketing Connectors

The Zendesk connector utilizes specialized API clients to fetch Help Center articles and incremental tickets.

### Rate Limiting and Retry-After Handling
- Requests are wrapped with exponential backoff and retry mechanisms.
- When encountering HTTP `429 Too Many Requests`, it parses the `Retry-After` header and sleeps up to a capped threshold.
- Incremental ticket endpoints loop using pagination cursors and handle inactive support products gracefully.

Sources: `backend/onyx/connectors/zendesk/connector.py:1-204` []()

---

## 5. Salesforce and CRM Connectors

The Salesforce connector (`SalesforceConnector`) implements `LoadConnector`, `PollConnector`, and `CredentialsConnector` to index custom objects, accounts, contacts, opportunities, and attachments [backend/onyx/connectors/salesforce/connector.py:32-43]().

### SQLite Buffering and Custom Query Architecture
- Because Salesforce object hierarchies can be deeply nested and relational, `OnyxSalesforceSQLite` manages temporary SQLite databases (`backend/onyx/connectors/salesforce/sqlite_functions.py`) to buffer CSV dumps fetched in parallel via `fetch_all_csvs_in_parallel()` [backend/onyx/connectors/salesforce/connector.py:73-73]().
- SOQL queries are constructed with strict identifier validation and dynamic field packing (`_pack_for_url()`) to respect Salesforce URL length constraints (`SOQL_MAX_URL_ENCODED_LENGTH = 12_000`) [backend/onyx/connectors/salesforce/salesforce_calls.py:42-120]().
- `SalesforceCheckpoint` maintains `initial_sync_complete` status and `current_timestamp` to support incremental polling updates [backend/onyx/connectors/salesforce/connector.py:174-178]().

```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] -->|Configures Salesforce Objects| SalesforceConnector["SalesforceConnector"]
    SalesforceConnector -->|Authenticates via OAuth| build_salesforce_client["build_salesforce_client()"]
    build_salesforce_client -->|Executes Bulk CSV Queries| fetch_all_csvs_in_parallel["fetch_all_csvs_in_parallel()"]
    fetch_all_csvs_in_parallel -->|Buffers Data| OnyxSalesforceSQLite["OnyxSalesforceSQLite"]
    OnyxSalesforceSQLite -->|Converts Objects to Docs| convert_sf_object_to_doc["convert_sf_object_to_doc()"]
    convert_sf_object_to_doc -->|Emits Documents| DocumentIndexPipeline["Document Index Pipeline"]

    style SalesforceConnector fill:#fff,stroke:#000,stroke-width:1px
    style OnyxSalesforceSQLite fill:#fff,stroke:#000,stroke-width:1px
    style convert_sf_object_to_doc fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Salesforce Connector Entity Processing Architecture*

Sources: `backend/onyx/connectors/salesforce/connector.py:32-178` [backend/onyx/connectors/salesforce/connector.py:32-178](), `backend/onyx/connectors/salesforce/salesforce_calls.py:42-120` [backend/onyx/connectors/salesforce/salesforce_calls.py:42-120]()

---

## 6. Zoom, Notion, and Web Connectors

### Zoom Connector
- The `ZoomConnector` indexes cloud recordings, meeting transcripts (VTT format), and webinar details.
- It enforces strict download security to prevent credential leakage on cross-host redirects.
- Rate-limiting is handled dynamically via account tier rate limiters.

### Notion Connector
- `NotionConnector` inherits from `LoadConnector`, `PollConnector`, and `SlimConnector`.
- It supports recursive block reading and maps hierarchical parent-child database relationships.

### Web Connector
- The web connector supports recursive, single, sitemap, and scrape indexing modes [backend/onyx/connectors/web/connector.py:1-35]().
- SSRF protection is strictly enforced via `protected_url_check()`, which resolves DNS entries and asserts that all returned IP addresses belong to global address blocks (`isaddress.ip_address(ip).is_global`) [backend/onyx/connectors/web/connector.py:153-184]().
- Dynamic pages are rendered using Playwright browser contexts managed through `ScrapeSessionContext` [backend/onyx/connectors/web/connector.py:87-130]().

Sources: `backend/onyx/connectors/web/connector.py:1-184` [backend/onyx/connectors/web/connector.py:1-184]()

---

## 7. Checkpointing and Rate Limiting Summary

| Connector | Checkpoint Model | Rate Limiting Strategy | Key Error Handling / Fallback |
| :--- | :--- | :--- | :--- |
| **Confluence** | `ConfluenceCheckpoint` (`next_page_url`) | Exponential backoff wrapper | `CONFCLOUD-77618` ancestor expand fallback to per-page lookups [backend/onyx/connectors/confluence/connector.py:104-122](). |
| **Jira** | `ConnectorCheckpoint` (JQL pagination token) | Built-in HTTP retry decorators | V3 bulk batch fetch limits [backend/onyx/connectors/jira/connector.py:138-150](). |
| **GitHub** | `ConnectorCheckpoint` (Cursor / timestamp) | Rate limit exception catchers | Fallback from standard to cursor pagination [backend/onyx/connectors/github/connector.py:174-208](). |
| **Salesforce** | `SalesforceCheckpoint` (`current_timestamp`) [backend/onyx/connectors/salesforce/connector.py:174-178]() | Parallel batch chunking | SQLite temporary buffer offloading [backend/onyx/connectors/salesforce/sqlite_functions.py:1-100]() |
| **Zoom** | `ZoomConnectorCheckpoint` | Tier-based pacing | Error translation for token refusal & entitlements. |

Sources: `backend/onyx/connectors/confluence/connector.py:104-122` [backend/onyx/connectors/confluence/connector.py:104-122](), `backend/onyx/connectors/jira/connector.py:138-150` [backend/onyx/connectors/jira/connector.py:138-150](), `backend/onyx/connectors/github/connector.py:1-208` [backend/onyx/connectors/github/connector.py:1-208](), `backend/onyx/connectors/salesforce/connector.py:174-178` [backend/onyx/connectors/salesforce/connector.py:174-178]()

---

