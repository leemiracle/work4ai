<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · extra page Google Workspace and Microsoft Connectors · fetched 2026-11-19 -->

# Google Workspace and Microsoft Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.secretsignore](.secretsignore)
- [backend/alembic/versions/c3e8a1f5d702_add_sync_attempt_error.py](backend/alembic/versions/c3e8a1f5d702_add_sync_attempt_error.py)
- [backend/ee/onyx/db/sync_attempt_error.py](backend/ee/onyx/db/sync_attempt_error.py)
- [backend/ee/onyx/external_permissions/google_drive/doc_sync.py](backend/ee/onyx/external_permissions/google_drive/doc_sync.py)
- [backend/ee/onyx/external_permissions/google_drive/group_sync.py](backend/ee/onyx/external_permissions/google_drive/group_sync.py)
- [backend/ee/onyx/external_permissions/microsoft_utils/entra_groups.py](backend/ee/onyx/external_permissions/microsoft_utils/entra_groups.py)
- [backend/ee/onyx/external_permissions/models.py](backend/ee/onyx/external_permissions/models.py)
- [backend/ee/onyx/external_permissions/perm_sync_types.py](backend/ee/onyx/external_permissions/perm_sync_types.py)
- [backend/ee/onyx/external_permissions/sharepoint/group_sync.py](backend/ee/onyx/external_permissions/sharepoint/group_sync.py)
- [backend/ee/onyx/external_permissions/sharepoint/permission_utils.py](backend/ee/onyx/external_permissions/sharepoint/permission_utils.py)
- [backend/onyx/connectors/google_drive/connector.py](backend/onyx/connectors/google_drive/connector.py)
- [backend/onyx/connectors/google_drive/doc_conversion.py](backend/onyx/connectors/google_drive/doc_conversion.py)
- [backend/onyx/connectors/google_drive/file_retrieval.py](backend/onyx/connectors/google_drive/file_retrieval.py)
- [backend/onyx/connectors/google_drive/models.py](backend/onyx/connectors/google_drive/models.py)
- [backend/onyx/connectors/google_utils/google_utils.py](backend/onyx/connectors/google_utils/google_utils.py)
- [backend/onyx/connectors/microsoft_utils/sharepoint_rest.py](backend/onyx/connectors/microsoft_utils/sharepoint_rest.py)
- [backend/onyx/connectors/onedrive/capability_checks.py](backend/onyx/connectors/onedrive/capability_checks.py)
- [backend/onyx/connectors/onedrive/connector.py](backend/onyx/connectors/onedrive/connector.py)
- [backend/onyx/connectors/outlook/capability_checks.py](backend/onyx/connectors/outlook/capability_checks.py)
- [backend/onyx/connectors/outlook/connector.py](backend/onyx/connectors/outlook/connector.py)
- [backend/onyx/connectors/outlook/errors.py](backend/onyx/connectors/outlook/errors.py)
- [backend/onyx/connectors/outlook/mailboxes.py](backend/onyx/connectors/outlook/mailboxes.py)
- [backend/onyx/connectors/outlook/models.py](backend/onyx/connectors/outlook/models.py)
- [backend/onyx/connectors/outlook/source_operations.py](backend/onyx/connectors/outlook/source_operations.py)
- [backend/onyx/connectors/outlook/threads.py](backend/onyx/connectors/outlook/threads.py)
- [backend/onyx/connectors/sharepoint/connector.py](backend/onyx/connectors/sharepoint/connector.py)
- [backend/onyx/connectors/sharepoint/connector_utils.py](backend/onyx/connectors/sharepoint/connector_utils.py)
- [backend/onyx/connectors/slack/capability_checks.py](backend/onyx/connectors/slack/capability_checks.py)
- [backend/onyx/connectors/slack/source_operations.py](backend/onyx/connectors/slack/source_operations.py)
- [backend/onyx/connectors/teams/connector.py](backend/onyx/connectors/teams/connector.py)
- [backend/onyx/connectors/teams/files.py](backend/onyx/connectors/teams/files.py)
- [backend/onyx/connectors/teams/listing.py](backend/onyx/connectors/teams/listing.py)
- [backend/onyx/connectors/teams/models.py](backend/onyx/connectors/teams/models.py)
- [backend/onyx/connectors/teams/organizers.py](backend/onyx/connectors/teams/organizers.py)
- [backend/onyx/connectors/teams/refusals.py](backend/onyx/connectors/teams/refusals.py)
- [backend/onyx/connectors/teams/session.py](backend/onyx/connectors/teams/session.py)
- [backend/onyx/connectors/teams/sources.py](backend/onyx/connectors/teams/sources.py)
- [backend/onyx/connectors/teams/threads.py](backend/onyx/connectors/teams/threads.py)
- [backend/onyx/connectors/teams/transcripts.py](backend/onyx/connectors/teams/transcripts.py)
- [backend/onyx/connectors/teams/utils.py](backend/onyx/connectors/teams/utils.py)
- [backend/tests/daily/connectors/google_drive/conftest.py](backend/tests/daily/connectors/google_drive/conftest.py)
- [backend/tests/daily/connectors/google_drive/consts_and_utils.py](backend/tests/daily/connectors/google_drive/consts_and_utils.py)
- [backend/tests/daily/connectors/google_drive/test_admin_oauth.py](backend/tests/daily/connectors/google_drive/test_admin_oauth.py)
- [backend/tests/daily/connectors/google_drive/test_drive_perm_sync.py](backend/tests/daily/connectors/google_drive/test_drive_perm_sync.py)
- [backend/tests/daily/connectors/google_drive/test_gdrive_shortcuts_daily.py](backend/tests/daily/connectors/google_drive/test_gdrive_shortcuts_daily.py)
- [backend/tests/daily/connectors/google_drive/test_link_visibility_filter.py](backend/tests/daily/connectors/google_drive/test_link_visibility_filter.py)
- [backend/tests/daily/connectors/google_drive/test_sections.py](backend/tests/daily/connectors/google_drive/test_sections.py)
- [backend/tests/daily/connectors/google_drive/test_service_acct.py](backend/tests/daily/connectors/google_drive/test_service_acct.py)
- [backend/tests/daily/connectors/google_drive/test_user_1_oauth.py](backend/tests/daily/connectors/google_drive/test_user_1_oauth.py)
- [backend/tests/daily/connectors/outlook/test_outlook_live_connector.py](backend/tests/daily/connectors/outlook/test_outlook_live_connector.py)
- [backend/tests/daily/connectors/sharepoint/test_sharepoint_connector.py](backend/tests/daily/connectors/sharepoint/test_sharepoint_connector.py)
- [backend/tests/daily/connectors/teams/models.py](backend/tests/daily/connectors/teams/models.py)
- [backend/tests/daily/connectors/teams/test_teams_connector.py](backend/tests/daily/connectors/teams/test_teams_connector.py)
- [backend/tests/daily/connectors/utils.py](backend/tests/daily/connectors/utils.py)
- [backend/tests/external_dependency_unit/connectors/google_drive/test_google_drive_hierarchy_walker.py](backend/tests/external_dependency_unit/connectors/google_drive/test_google_drive_hierarchy_walker.py)
- [backend/tests/unit/ee/onyx/external_permissions/google_drive/test_gdrive_domain_permission_scoping.py](backend/tests/unit/ee/onyx/external_permissions/google_drive/test_gdrive_domain_permission_scoping.py)
- [backend/tests/unit/ee/onyx/external_permissions/google_drive/test_get_all_folders_streaming.py](backend/tests/unit/ee/onyx/external_permissions/google_drive/test_get_all_folders_streaming.py)
- [backend/tests/unit/ee/onyx/external_permissions/google_drive/test_get_drive_members_admin_403.py](backend/tests/unit/ee/onyx/external_permissions/google_drive/test_get_drive_members_admin_403.py)
- [backend/tests/unit/ee/onyx/external_permissions/microsoft_utils/test_entra_groups.py](backend/tests/unit/ee/onyx/external_permissions/microsoft_utils/test_entra_groups.py)
- [backend/tests/unit/ee/onyx/external_permissions/sharepoint/test_permission_utils.py](backend/tests/unit/ee/onyx/external_permissions/sharepoint/test_permission_utils.py)
- [backend/tests/unit/onyx/background/indexing/test_checkpoint_size_budget.py](backend/tests/unit/onyx/background/indexing/test_checkpoint_size_budget.py)
- [backend/tests/unit/onyx/connectors/google_drive/test_drive_checkpoint_frontier.py](backend/tests/unit/onyx/connectors/google_drive/test_drive_checkpoint_frontier.py)
- [backend/tests/unit/onyx/connectors/google_drive/test_drive_conversion_batching.py](backend/tests/unit/onyx/connectors/google_drive/test_drive_conversion_batching.py)
- [backend/tests/unit/onyx/connectors/google_drive/test_drive_dedup_cap.py](backend/tests/unit/onyx/connectors/google_drive/test_drive_dedup_cap.py)
- [backend/tests/unit/onyx/connectors/google_drive/test_drive_phase_progress.py](backend/tests/unit/onyx/connectors/google_drive/test_drive_phase_progress.py)
- [backend/tests/unit/onyx/connectors/google_drive/test_drive_shortcut_following.py](backend/tests/unit/onyx/connectors/google_drive/test_drive_shortcut_following.py)
- [backend/tests/unit/onyx/connectors/google_drive/test_slim_retrieval.py](backend/tests/unit/onyx/connectors/google_drive/test_slim_retrieval.py)
- [backend/tests/unit/onyx/connectors/google_utils/test_google_retrieval_retry.py](backend/tests/unit/onyx/connectors/google_utils/test_google_retrieval_retry.py)
- [backend/tests/unit/onyx/connectors/google_utils/test_rate_limit_detection.py](backend/tests/unit/onyx/connectors/google_utils/test_rate_limit_detection.py)
- [backend/tests/unit/onyx/connectors/microsoft_utils/fake_sharepoint_reader.py](backend/tests/unit/onyx/connectors/microsoft_utils/fake_sharepoint_reader.py)
- [backend/tests/unit/onyx/connectors/microsoft_utils/test_sharepoint_rest.py](backend/tests/unit/onyx/connectors/microsoft_utils/test_sharepoint_rest.py)
- [backend/tests/unit/onyx/connectors/onedrive/test_onedrive_connector.py](backend/tests/unit/onyx/connectors/onedrive/test_onedrive_connector.py)
- [backend/tests/unit/onyx/connectors/outlook/outlook_api_shapes.py](backend/tests/unit/onyx/connectors/outlook/outlook_api_shapes.py)
- [backend/tests/unit/onyx/connectors/outlook/test_outlook_capability_checks.py](backend/tests/unit/onyx/connectors/outlook/test_outlook_capability_checks.py)
- [backend/tests/unit/onyx/connectors/outlook/test_outlook_connector.py](backend/tests/unit/onyx/connectors/outlook/test_outlook_connector.py)
- [backend/tests/unit/onyx/connectors/outlook/test_outlook_source_operations.py](backend/tests/unit/onyx/connectors/outlook/test_outlook_source_operations.py)
- [backend/tests/unit/onyx/connectors/outlook/test_outlook_threads.py](backend/tests/unit/onyx/connectors/outlook/test_outlook_threads.py)
- [backend/tests/unit/onyx/connectors/sharepoint/test_delta_checkpointing.py](backend/tests/unit/onyx/connectors/sharepoint/test_delta_checkpointing.py)
- [backend/tests/unit/onyx/connectors/sharepoint/test_drive_matching.py](backend/tests/unit/onyx/connectors/sharepoint/test_drive_matching.py)
- [backend/tests/unit/onyx/connectors/sharepoint/test_fetch_site_pages.py](backend/tests/unit/onyx/connectors/sharepoint/test_fetch_site_pages.py)
- [backend/tests/unit/onyx/connectors/sharepoint/test_hierarchy_helpers.py](backend/tests/unit/onyx/connectors/sharepoint/test_hierarchy_helpers.py)
- [backend/tests/unit/onyx/connectors/sharepoint/test_load_checkpoint_resilience.py](backend/tests/unit/onyx/connectors/sharepoint/test_load_checkpoint_resilience.py)
- [backend/tests/unit/onyx/connectors/sharepoint/test_site_host_validation.py](backend/tests/unit/onyx/connectors/sharepoint/test_site_host_validation.py)
- [backend/tests/unit/onyx/connectors/sharepoint/test_slim_and_validation.py](backend/tests/unit/onyx/connectors/sharepoint/test_slim_and_validation.py)
- [backend/tests/unit/onyx/connectors/slack/slack_check_helpers.py](backend/tests/unit/onyx/connectors/slack/slack_check_helpers.py)
- [backend/tests/unit/onyx/connectors/slack/test_slack_capability_checks.py](backend/tests/unit/onyx/connectors/slack/test_slack_capability_checks.py)
- [backend/tests/unit/onyx/connectors/slack/test_slack_source_operations.py](backend/tests/unit/onyx/connectors/slack/test_slack_source_operations.py)
- [backend/tests/unit/onyx/connectors/teams/helpers.py](backend/tests/unit/onyx/connectors/teams/helpers.py)
- [backend/tests/unit/onyx/connectors/teams/test_collect_teams.py](backend/tests/unit/onyx/connectors/teams/test_collect_teams.py)
- [backend/tests/unit/onyx/connectors/teams/test_execute_query_with_retry.py](backend/tests/unit/onyx/connectors/teams/test_execute_query_with_retry.py)
- [backend/tests/unit/onyx/connectors/teams/test_retry_request.py](backend/tests/unit/onyx/connectors/teams/test_retry_request.py)
- [backend/tests/unit/onyx/connectors/teams/test_teams_attachments.py](backend/tests/unit/onyx/connectors/teams/test_teams_attachments.py)
- [backend/tests/unit/onyx/connectors/teams/test_teams_channel_access.py](backend/tests/unit/onyx/connectors/teams/test_teams_channel_access.py)
- [backend/tests/unit/onyx/connectors/teams/test_teams_slim_walk.py](backend/tests/unit/onyx/connectors/teams/test_teams_slim_walk.py)
- [backend/tests/unit/onyx/connectors/teams/test_teams_thread_sections.py](backend/tests/unit/onyx/connectors/teams/test_teams_thread_sections.py)
- [backend/tests/unit/onyx/connectors/teams/test_teams_transcripts.py](backend/tests/unit/onyx/connectors/teams/test_teams_transcripts.py)

</details>



## Purpose and Scope
This page provides a deep technical dive into the Google Workspace (Google Drive, Gmail) and Microsoft (SharePoint, Teams, Outlook) connectors within the Onyx platform. These connectors implement complex document retrieval, specialized document conversion for native cloud formats, delta checkpointing, and fine-grained external permission synchronization.

---

## 1. Google Workspace Connector (Google Drive)

The Google Drive connector supports multi-tenant authorization (OAuth and Service Account impersonation), Shared Drives, My Drive, folder hierarchies, and link-visibility filters. It implements `CheckpointedConnectorWithPermSync`, `SlimConnector`, and `SlimConnectorWithPermSync` [backend/onyx/connectors/google_drive/connector.py:83-91]().

### Retrieval Architecture
File discovery is handled via paginated queries using Google Drive API v3 (`files().list`) [backend/onyx/connectors/google_drive/file_retrieval.py:130-137](). 
- **Shared Drives & My Drive**: The connector iterates through accessible shared drives and user folders, handling pagination checkpoints via `GoogleDriveCheckpoint` [backend/onyx/connectors/google_drive/models.py:54-64]().
- **Link-Only Permissions**: Files with domain or public sharing links where `allowFileDiscovery` is false are filtered or assigned specific external access tokens using `has_link_only_permission()` [backend/onyx/connectors/google_drive/file_retrieval.py:94-105]().

```mermaid
graph TD
    A["GoogleDriveConnector"] --> B["get_drive_service"]
    B --> C["crawl_folders_for_files"]
    C --> D["execute_paginated_retrieval"]
    D --> E["convert_drive_item_to_document"]
```
Sources: [backend/onyx/connectors/google_drive/connector.py:30](), [backend/onyx/connectors/google_drive/file_retrieval.py:22]()

### Document Conversion and Parsing
Native Google Workspace types (Google Docs, Sheets, Slides) require export to binary formats (HTML, PDF, or XLSX) prior to text extraction. 
- **Tabular Extraction**: Spreadsheets are parsed using `extract_and_stage_tabular_file` [backend/onyx/connectors/google_drive/doc_conversion.py:13-16]().
- **Folder Path Construction**: Full hierarchical paths are built recursively using `build_folder_path()` with internal folder metadata caching (`_folder_cache`) [backend/onyx/connectors/google_drive/doc_conversion.py:74-78]().

```mermaid
graph TD
    A["RetrievedDriveFile"] --> B["convert_drive_item_to_document"]
    B --> C["IsNativeGoogleDoc"]
    C -->|Yes| D["ExportToMimeTypeOrBinary"]
    C -->|No| E["DownloadViaMediaIoBaseDownload"]
    D --> F["extract_file_text"]
    E --> F
    F --> G["TextSectionOrTabularSectionOrImageSection"]
```
Sources: [backend/onyx/connectors/google_drive/doc_conversion.py:1-60]()

---

## 2. Microsoft SharePoint Connector

The `SharepointConnector` integrates with Microsoft Graph API and SharePoint REST APIs to index document libraries, lists, and site pages [backend/onyx/connectors/sharepoint/connector.py:24-33]().

### Site and Library Discovery
- **`SiteDescriptor`**: Defines the base site URL, specific drive names (e.g., `"Shared Documents"`), and optional folder filters [backend/onyx/connectors/sharepoint/connector.py:126-141]().
- **Token Refresh & Client Context**: Due to MSAL token lifetimes (~60–75 minutes), client sessions handle automatic retries and authentication refreshing via shared utilities [backend/onyx/connectors/sharepoint/connector.py:34-38]().

### Permission Synchronization
SharePoint permissions are resolved via role assignments on securable objects (`RoleAssignments`) and mapped to Onyx `ExternalAccess` structures [backend/ee/onyx/external_permissions/sharepoint/permission_utils.py:61-64]().
- **Principal Types**: Distinguishes user accounts, Azure AD security groups (`SharepointPrincipalType.ENTRA_GROUP`), and site-local SharePoint groups (`SharepointPrincipalType.SHAREPOINT_GROUP`) [backend/ee/onyx/external_permissions/sharepoint/permission_utils.py:91-100]().
- **Recursive Group Expansion**: Groups and membership nested structures are fully expanded via `_get_groups_and_members_recursively` to map granular team permissions [backend/ee/onyx/external_permissions/sharepoint/permission_utils.py:162-167]().

```mermaid
graph TD
    A["SharepointConnector"] --> B["ClientContext"]
    B --> C["SecurableObjectRoleAssignments"]
    C --> D["_get_sharepoint_groups"]
    D --> E["ExternalAccess"]
```
Sources: [backend/onyx/connectors/sharepoint/connector.py:22-33](), [backend/ee/onyx/external_permissions/sharepoint/permission_utils.py:61-128]()

---

## 3. Microsoft Teams Connector

The `TeamsConnector` inherits from `TeamsSession` and implements checkpointed channel traversal, meeting transcript ingestion, and chat extraction [backend/onyx/connectors/teams/connector.py:129-140]().

### Crawling Strategy
- **`TeamsCheckpoint`**: Stores `todo_team_ids`, `todo_channels`, `active` cursors, and pagination tokens to allow safe interruption and resume [backend/onyx/connectors/teams/connector.py:106-127]().
- **Sources**: Modular extraction handlers process distinct content types:
  - `ThreadSource`: Channel conversations and message threads [backend/onyx/connectors/teams/threads.py:1]()
  - `FileSource`: SharePoint-backed channel attachments [backend/onyx/connectors/teams/files.py:1]()
  - `TranscriptSource` & `ChatSource`: Meeting records organized by organizer stages [backend/onyx/connectors/teams/connector.py:90-93]()

```mermaid
graph TD
    A["TeamsConnector"] --> B["TeamsCheckpoint"]
    B --> C["ThreadSource"]
    B --> D["FileSource"]
    B --> E["OrganizerStage"]
    E --> F["TranscriptSource"]
    E --> G["ChatSource"]
```
Sources: [backend/onyx/connectors/teams/connector.py:106-127]()

---

## 4. Microsoft Outlook Connector

The Outlook connector handles mailbox, message, and calendar event extraction. It utilizes Microsoft Graph API endpoints wrapped in standardized capability checks and retry policies to index email messages and attachments into searchable document chunks [backend/onyx/connectors/outlook/connector.py:1]().

Sources: [backend/onyx/connectors/outlook/connector.py:1]()

---

## 5. Cross-Connector Execution and Code Entity Mapping

The following diagrams map high-level natural language connector abstractions to concrete code entities across the Google and Microsoft integrations.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_GD["Google Drive Connector"]
        NL_SP["SharePoint Connector"]
        NL_TE["Teams Connector"]
    end

    subgraph CodeEntitySpace
        GDC["GoogleDriveConnector"] -->|Uses| GFR["file_retrieval.py"]
        GDC -->|Uses| GDCV["doc_conversion.py"]
        SPC["SharepointConnector"] -->|Uses| SPU["graph_auth.py"]
        SPC -->|Uses| SPUIL["permission_utils.py"]
        TC["TeamsConnector"] -->|Inherits| TSS["TeamsSession"]
        TC -->|Uses| TTH["ThreadSource"]
    end

    NL_GD --> GDC
    NL_SP --> SPC
    NL_TE --> TC
```
Sources: [backend/onyx/connectors/google_drive/connector.py:83-91](), [backend/onyx/connectors/sharepoint/connector.py:22-33](), [backend/onyx/connectors/teams/connector.py:129-140]()

```mermaid
graph TD
    subgraph PermissionSyncPipeline
        PS_ROOT["CheckpointedConnectorWithPermSync"] --> PS_GD["GoogleDriveConnector.retrieve_all_slim_docs_perm_sync"]
        PS_ROOT --> PS_SP["SharepointPermissionReader"]
        PS_GD --> DOC_SYNC["ee/onyx/external_permissions/google_drive/doc_sync.py"]
        PS_SP --> PERM_UTIL["ee/onyx/external_permissions/sharepoint/permission_utils.py"]
    end
```
Sources: [backend/onyx/connectors/google_drive/connector.py:83-91](), [backend/ee/onyx/external_permissions/sharepoint/permission_utils.py:32-34]()

---

