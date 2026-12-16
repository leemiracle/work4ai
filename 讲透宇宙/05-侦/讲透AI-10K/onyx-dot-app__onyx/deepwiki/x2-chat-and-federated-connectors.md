<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · extra page Chat and Federated Connectors · fetched 2026-11-19 -->

# Chat and Federated Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alembic/versions/0816326d83aa_add_federated_connector_tables.py](backend/alembic/versions/0816326d83aa_add_federated_connector_tables.py)
- [backend/alembic/versions/47a07e1a38f1_fix_invalid_model_configurations_state.py](backend/alembic/versions/47a07e1a38f1_fix_invalid_model_configurations_state.py)
- [backend/alembic/versions/7a70b7664e37_add_model_configuration_table.py](backend/alembic/versions/7a70b7664e37_add_model_configuration_table.py)
- [backend/alembic/versions/9a0296d7421e_add_is_auto_mode_to_llm_provider.py](backend/alembic/versions/9a0296d7421e_add_is_auto_mode_to_llm_provider.py)
- [backend/ee/onyx/external_permissions/confluence/doc_sync.py](backend/ee/onyx/external_permissions/confluence/doc_sync.py)
- [backend/ee/onyx/external_permissions/gmail/doc_sync.py](backend/ee/onyx/external_permissions/gmail/doc_sync.py)
- [backend/ee/onyx/external_permissions/slack/channel_access.py](backend/ee/onyx/external_permissions/slack/channel_access.py)
- [backend/ee/onyx/external_permissions/slack/doc_sync.py](backend/ee/onyx/external_permissions/slack/doc_sync.py)
- [backend/ee/onyx/external_permissions/slack/group_sync.py](backend/ee/onyx/external_permissions/slack/group_sync.py)
- [backend/ee/onyx/external_permissions/slack/utils.py](backend/ee/onyx/external_permissions/slack/utils.py)
- [backend/onyx/access/models.py](backend/onyx/access/models.py)
- [backend/onyx/configs/llm_configs.py](backend/onyx/configs/llm_configs.py)
- [backend/onyx/connectors/slack/access.py](backend/onyx/connectors/slack/access.py)
- [backend/onyx/connectors/slack/connector.py](backend/onyx/connectors/slack/connector.py)
- [backend/onyx/connectors/slack/models.py](backend/onyx/connectors/slack/models.py)
- [backend/onyx/connectors/slack/utils.py](backend/onyx/connectors/slack/utils.py)
- [backend/onyx/context/search/federated/models.py](backend/onyx/context/search/federated/models.py)
- [backend/onyx/context/search/federated/slack_search.py](backend/onyx/context/search/federated/slack_search.py)
- [backend/onyx/context/search/federated/slack_search_utils.py](backend/onyx/context/search/federated/slack_search_utils.py)
- [backend/onyx/context/search/retrieval/search_runner.py](backend/onyx/context/search/retrieval/search_runner.py)
- [backend/onyx/context/search/utils.py](backend/onyx/context/search/utils.py)
- [backend/onyx/db/federated.py](backend/onyx/db/federated.py)
- [backend/onyx/db/slack_channel_config.py](backend/onyx/db/slack_channel_config.py)
- [backend/onyx/federated_connectors/federated_retrieval.py](backend/onyx/federated_connectors/federated_retrieval.py)
- [backend/onyx/federated_connectors/slack/federated_connector.py](backend/onyx/federated_connectors/slack/federated_connector.py)
- [backend/onyx/file_processing/image_summarization.py](backend/onyx/file_processing/image_summarization.py)
- [backend/onyx/prompts/federated_search.py](backend/onyx/prompts/federated_search.py)
- [backend/onyx/prompts/search_prompts.py](backend/onyx/prompts/search_prompts.py)
- [backend/onyx/secondary_llm_flows/chat_session_naming.py](backend/onyx/secondary_llm_flows/chat_session_naming.py)
- [backend/onyx/secondary_llm_flows/document_filter.py](backend/onyx/secondary_llm_flows/document_filter.py)
- [backend/onyx/secondary_llm_flows/memory_update.py](backend/onyx/secondary_llm_flows/memory_update.py)
- [backend/onyx/secondary_llm_flows/query_expansion.py](backend/onyx/secondary_llm_flows/query_expansion.py)
- [backend/scripts/decrypt.py](backend/scripts/decrypt.py)
- [backend/tests/daily/connectors/slack/test_slack_connector.py](backend/tests/daily/connectors/slack/test_slack_connector.py)
- [backend/tests/external_dependency_unit/slack_bot/test_slack_bot_federated_search.py](backend/tests/external_dependency_unit/slack_bot/test_slack_bot_federated_search.py)
- [backend/tests/unit/ee/onyx/external_permissions/slack/__init__.py](backend/tests/unit/ee/onyx/external_permissions/slack/__init__.py)
- [backend/tests/unit/ee/onyx/external_permissions/slack/test_grid_perm_sync.py](backend/tests/unit/ee/onyx/external_permissions/slack/test_grid_perm_sync.py)
- [backend/tests/unit/federated_connector/test_reject_masked_credentials.py](backend/tests/unit/federated_connector/test_reject_masked_credentials.py)
- [backend/tests/unit/onyx/configs/test_image_extraction_setting_fail_closed.py](backend/tests/unit/onyx/configs/test_image_extraction_setting_fail_closed.py)
- [backend/tests/unit/onyx/connectors/slack/test_enterprise_grid.py](backend/tests/unit/onyx/connectors/slack/test_enterprise_grid.py)
- [backend/tests/unit/onyx/connectors/slack/test_lazy_workspace_metadata.py](backend/tests/unit/onyx/connectors/slack/test_lazy_workspace_metadata.py)
- [backend/tests/unit/onyx/context/search/federated/test_build_thread_text.py](backend/tests/unit/onyx/context/search/federated/test_build_thread_text.py)
- [backend/tests/unit/onyx/context/search/federated/test_url_override.py](backend/tests/unit/onyx/context/search/federated/test_url_override.py)
- [backend/tests/unit/onyx/onyxbot/test_slack_channel_config.py](backend/tests/unit/onyx/onyxbot/test_slack_channel_config.py)
- [backend/tests/unit/onyx/secondary_llm_flows/__init__.py](backend/tests/unit/onyx/secondary_llm_flows/__init__.py)
- [backend/tests/unit/onyx/secondary_llm_flows/test_document_filter.py](backend/tests/unit/onyx/secondary_llm_flows/test_document_filter.py)
- [backend/tests/unit/onyx/secondary_llm_flows/test_document_filter_marked_ids.py](backend/tests/unit/onyx/secondary_llm_flows/test_document_filter_marked_ids.py)
- [backend/tests/unit/onyx/server/features/mcp/test_oauth_credentials_resolver.py](backend/tests/unit/onyx/server/features/mcp/test_oauth_credentials_resolver.py)

</details>



## Purpose and Scope
This page provides full technical documentation for Onyx's messaging and chat data connectors, focusing primarily on the **Slack connector**, **federated Slack search**, and enterprise messaging **permission synchronization**. It details how channels, messages, and threads are ingested, how live federated queries bypass or complement batch indexing via real-time Slack API integration, and how access control lists (ACLs) are synchronized across public and private channels.

---

## 1. Slack Connector Architecture & Indexing

The Slack connector is implemented as a checkpointed, permission-syncing connector (`CheckpointedConnectorWithPermSync`) that walks through Slack channels, extracts messages and thread replies, resolves user mentions and avatars, and produces structured `Document` objects for vector and keyword indexing.

### Core Data Structures and Checkpointing

Indexing state is preserved across runs using `SlackCheckpoint`, which tracks channel completion maps, current channel contexts, and seen thread timestamps [backend/onyx/connectors/slack/connector.py:74-88]().

Title: "Slack Checkpoint Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["SlackWorkspaceChannelsAndThreads"]
    end
    subgraph "Code Entity Space"
        CE["SlackConnectorAndSlackCheckpoint"]
        S1["channel_ids"]
        S2["channel_completion_map"]
        S3["current_channel"]
        S4["seen_thread_ts"]
    end
    NL --> CE
    CE --> S1
    CE --> S2
    CE --> S3
    CE --> S4

    style NL fill:#fff,stroke:#333,stroke-width:1px
    style CE fill:#fff,stroke:#333,stroke-width:1px
    style S1 fill:#fff,stroke:#333,stroke-width:1px
    style S2 fill:#fff,stroke:#333,stroke-width:1px
    style S3 fill:#fff,stroke:#333,stroke-width:1px
    style S4 fill:#fff,stroke:#333,stroke-width:1px
```
Sources: [backend/onyx/connectors/slack/connector.py:74-88]()

### Channel Discovery and Enterprise Grid Support

Channels are discovered via paginated API calls using `_collect_paginated_channels` and `get_channels` [backend/onyx/connectors/slack/connector.py:92-154](). For Slack Enterprise Grid deployments, `get_channels_across_teams` enumerates organizations across multiple member workspaces, deduplicating channels by ID and injecting workspace team identifiers [backend/onyx/connectors/slack/connector.py:182-205]().

Sources: [backend/onyx/connectors/slack/connector.py:92-205]()

### Text Cleaning & Mention Resolution

Message contents are processed via `SlackTextCleaner` [backend/onyx/connectors/slack/utils.py:137-186](). This utility caches user profile lookups and replaces raw user IDs (e.g., `<@U12345>`) with human-readable display names while stripping defanged control characters.

Title: "Slack Text Cleaning and Mention Resolution"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NS1["RawSlackMessagesWithMentions"]
        NS2["UserIDsLike_at_U12345"]
    end
    subgraph "Code Entity Space"
        CS1["SlackTextCleaner"]
        CS2["_replace_user_ids_with_names"]
    end
    NS1 --> CS1
    NS2 --> CS2

    style NS1 fill:#fff,stroke:#333,stroke-width:1px
    style NS2 fill:#fff,stroke:#333,stroke-width:1px
    style CS1 fill:#fff,stroke:#333,stroke-width:1px
    style CS2 fill:#fff,stroke:#333,stroke-width:1px
```
Sources: [backend/onyx/connectors/slack/connector.py:92-205](), [backend/onyx/connectors/slack/utils.py:137-186]()

---

## 2. Federated Slack Search

Federated search allows Onyx to query live Slack workspaces directly at search-time without requiring prior full-index synchronization. This is managed via `backend/onyx/context/search/federated/slack_search.py` and invoked through search routing logic [backend/onyx/context/search/retrieval/search_runner.py:89-161]().

### Channel Metadata Caching

To avoid exhausting rate limits via repetitive `conversations.info` calls, channel lists and visibility flags are fetched in bulk and cached in Redis with a 24-hour TTL using `fetch_and_cache_channel_metadata` [backend/onyx/context/search/federated/slack_search.py:63-96]().

Title: "Federated Slack Search and Channel Caching"
```mermaid
graph TD
    subgraph "Natural Language Space"
        FS1["LiveSearchQueryString"]
        FS2["RealTimeSlackChannelResults"]
    end
    subgraph "Code Entity Space"
        FC1["backend/onyx/context/search/federated/slack_search.py"]
        FC2["fetch_and_cache_channel_metadata"]
        FC3["WebClient.conversations_list"]
    end
    FS1 --> FC1
    FS2 --> FC2
    FC2 --> FC3

    style FS1 fill:#fff,stroke:#333,stroke-width:1px
    style FS2 fill:#fff,stroke:#333,stroke-width:1px
    style FC1 fill:#fff,stroke:#333,stroke-width:1px
    style FC2 fill:#fff,stroke:#333,stroke-width:1px
    style FC3 fill:#fff,stroke:#333,stroke-width:1px
```
Sources: [backend/onyx/context/search/federated/slack_search.py:63-96](), [backend/onyx/context/search/retrieval/search_runner.py:89-161]()

---

## 3. Messaging Permission Synchronization

Enterprise permission synchronization for Slack evaluates channel memberships and workspace restrictions, mapping them to Onyx `ExternalAccess` structures.

### Permission Sync Implementation

The permission synchronization pipeline (`_fetch_channel_permissions`) distinguishes between public and private channels [backend/ee/onyx/external_permissions/slack/doc_sync.py:87-183](). Private channel members are explicitly enumerated via `conversations.members` and mapped to member email addresses.

| Channel Type | Access Evaluation Rule | Implementation Reference |
| :--- | :--- | :--- |
| **Public Channel** | Inherits workspace user visibility or team scoping rules | [backend/ee/onyx/external_permissions/slack/doc_sync.py:137-150]() |
| **Private Channel** | Strictly restricted to members returned by `conversations.members` | [backend/ee/onyx/external_permissions/slack/doc_sync.py:152-183]() |

Title: "Messaging Permission Synchronization Flow"
```mermaid
graph TD
    subgraph "Permission Sync Pipeline"
        PS1["ConnectorCredentialPair"] --> PS2["_fetch_channel_permissions"]
        PS2 --> PS3["PublicChannelsEvaluation"]
        PS2 --> PS4["PrivateChannelsConversationsMembers"]
        PS4 --> PS5["ExternalAccessMapping"]
    end

    style PS1 fill:#fff,stroke:#333,stroke-width:1px
    style PS2 fill:#fff,stroke:#333,stroke-width:1px
    style PS3 fill:#fff,stroke:#333,stroke-width:1px
    style PS4 fill:#fff,stroke:#333,stroke-width:1px
    style PS5 fill:#fff,stroke:#333,stroke-width:1px
```
Sources: [backend/ee/onyx/external_permissions/slack/doc_sync.py:87-183]()

---

