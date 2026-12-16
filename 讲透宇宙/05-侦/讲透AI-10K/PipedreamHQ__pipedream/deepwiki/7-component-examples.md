<!-- source: DeepWiki mcp.deepwiki.com · repo PipedreamHQ/pipedream · page 7 Component Examples · fetched 2026-11-19 -->

# Component Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/gmail/actions/add-label-to-email/add-label-to-email.mjs](components/gmail/actions/add-label-to-email/add-label-to-email.mjs)
- [components/gmail/actions/create-draft/create-draft.mjs](components/gmail/actions/create-draft/create-draft.mjs)
- [components/gmail/actions/download-attachment/download-attachment.mjs](components/gmail/actions/download-attachment/download-attachment.mjs)
- [components/gmail/actions/find-email/find-email.mjs](components/gmail/actions/find-email/find-email.mjs)
- [components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs](components/gmail/actions/remove-label-from-email/remove-label-from-email.mjs)
- [components/gmail/actions/send-email/send-email.mjs](components/gmail/actions/send-email/send-email.mjs)
- [components/gmail/actions/update-org-signature/update-org-signature.mjs](components/gmail/actions/update-org-signature/update-org-signature.mjs)
- [components/gmail/actions/update-primary-signature/update-primary-signature.mjs](components/gmail/actions/update-primary-signature/update-primary-signature.mjs)
- [components/gmail/gmail.app.mjs](components/gmail/gmail.app.mjs)
- [components/gmail/package.json](components/gmail/package.json)
- [components/gmail/sources/new-attachment-received/new-attachment-received.mjs](components/gmail/sources/new-attachment-received/new-attachment-received.mjs)
- [components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs](components/gmail/sources/new-email-matching-search/new-email-matching-search.mjs)
- [components/gmail/sources/new-email-received/new-email-received.mjs](components/gmail/sources/new-email-received/new-email-received.mjs)
- [components/gmail/sources/new-labeled-email/new-labeled-email.mjs](components/gmail/sources/new-labeled-email/new-labeled-email.mjs)
- [components/gmail/sources/new-sent-email/new-sent-email.mjs](components/gmail/sources/new-sent-email/new-sent-email.mjs)
- [components/notion/actions/append-block/append-block.mjs](components/notion/actions/append-block/append-block.mjs)
- [components/notion/actions/common/base-page-builder.mjs](components/notion/actions/common/base-page-builder.mjs)
- [components/notion/actions/common/base-search.mjs](components/notion/actions/common/base-search.mjs)
- [components/notion/actions/complete-file-upload/complete-file-upload.mjs](components/notion/actions/complete-file-upload/complete-file-upload.mjs)
- [components/notion/actions/create-database/create-database.mjs](components/notion/actions/create-database/create-database.mjs)
- [components/notion/actions/create-file-upload/create-file-upload.mjs](components/notion/actions/create-file-upload/create-file-upload.mjs)
- [components/notion/actions/create-page-from-database/create-page-from-database.mjs](components/notion/actions/create-page-from-database/create-page-from-database.mjs)
- [components/notion/actions/create-page/create-page.mjs](components/notion/actions/create-page/create-page.mjs)
- [components/notion/actions/delete-block/delete-block.mjs](components/notion/actions/delete-block/delete-block.mjs)
- [components/notion/actions/duplicate-page/duplicate-page.mjs](components/notion/actions/duplicate-page/duplicate-page.mjs)
- [components/notion/actions/list-file-uploads/list-file-uploads.mjs](components/notion/actions/list-file-uploads/list-file-uploads.mjs)
- [components/notion/actions/query-database/query-database.mjs](components/notion/actions/query-database/query-database.mjs)
- [components/notion/actions/retrieve-block/retrieve-block.mjs](components/notion/actions/retrieve-block/retrieve-block.mjs)
- [components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs](components/notion/actions/retrieve-file-upload/retrieve-file-upload.mjs)
- [components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs](components/notion/actions/retrieve-page-property-item/retrieve-page-property-item.mjs)
- [components/notion/actions/retrieve-page/retrieve-page.mjs](components/notion/actions/retrieve-page/retrieve-page.mjs)
- [components/notion/actions/search/search.mjs](components/notion/actions/search/search.mjs)
- [components/notion/actions/send-file-upload/send-file-upload.mjs](components/notion/actions/send-file-upload/send-file-upload.mjs)
- [components/notion/actions/update-page/update-page.mjs](components/notion/actions/update-page/update-page.mjs)
- [components/notion/common/notion-page-properties.mjs](components/notion/common/notion-page-properties.mjs)
- [components/notion/common/utils.mjs](components/notion/common/utils.mjs)
- [components/notion/notion.app.mjs](components/notion/notion.app.mjs)
- [components/notion/package.json](components/notion/package.json)
- [components/notion/sources/new-page/new-page.mjs](components/notion/sources/new-page/new-page.mjs)
- [components/notion/sources/updated-page-by-timestamp/test-event.mjs](components/notion/sources/updated-page-by-timestamp/test-event.mjs)
- [components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs](components/notion/sources/updated-page-by-timestamp/updated-page-by-timestamp.mjs)
- [components/notion/sources/updated-page-id/updated-page-id.mjs](components/notion/sources/updated-page-id/updated-page-id.mjs)
- [components/notion/sources/updated-page/updated-page.mjs](components/notion/sources/updated-page/updated-page.mjs)

</details>



This section provides detailed examples of well-architected Pipedream components, demonstrating key patterns and best practices for component development. Each example has been selected to illustrate specific architectural patterns that are reusable across different integrations.

The examples progress from basic patterns to more advanced implementations, covering the most common use cases in component development.

## Why These Examples

The six component examples in this section were selected based on their demonstration of essential patterns:

| Component | Primary Patterns Demonstrated | Complexity |
|-----------|------------------------------|------------|
| **Notion** | Dynamic schema-based props, property change detection, state compression, pagination | Advanced |
| **Gmail** | Dual-mode sources (polling/webhook), history API tracking, Pub/Sub integration | Advanced |
| **HubSpot** | CRM operations, dynamic prop generation, association handling, search patterns | Intermediate |
| **Mailgun** | Email operations, attachment handling, webhook sources, error handling | Intermediate |
| **PostgreSQL** | Database connections, SQL execution, schema introspection, change detection | Intermediate |
| **Klenty** | Webhook-based sources, common base pattern, simple CRUD operations | Basic |

**Pattern Coverage Across Examples**

```mermaid
graph TB
    subgraph "Core Patterns"
        PropDefs["propDefinitions<br/>Reusable Props"]
        DynamicOptions["Dynamic Options<br/>Async Data Loading"]
        BaseClasses["Base Classes<br/>common/*.mjs"]
        StateManagement["State Management<br/>$.service.db"]
    end
    
    subgraph "Advanced Patterns"
        SchemaGen["Schema-based Props<br/>Dynamic Form Generation"]
        PropertyChange["Property Change Detection<br/>Compressed State Storage"]
        DualMode["Dual-Mode Sources<br/>Polling + Webhook"]
        Pagination["Pagination Patterns<br/>Generators & Cursors"]
    end
    
    subgraph "Specialized Patterns"
        FileHandling["File Operations<br/>Upload & Streaming"]
        BatchOps["Batch Operations<br/>Chunking & Rate Limiting"]
        HistoryTracking["History Tracking<br/>Incremental Updates"]
        DBConnections["Database Connections<br/>Connection Pooling"]
    end
    
    PropDefs -.-> NotionApp["Notion"]
    PropDefs -.-> GmailApp["Gmail"]
    PropDefs -.-> HubSpotApp["HubSpot"]
    
    SchemaGen -.-> NotionApp
    SchemaGen -.-> HubSpotApp
    
    PropertyChange -.-> NotionApp
    PropertyChange -.-> HubSpotApp
    
    DualMode -.-> GmailApp
    
    Pagination -.-> NotionApp
    Pagination -.-> HubSpotApp
    
    FileHandling -.-> NotionApp
    FileHandling -.-> MailgunApp["Mailgun"]
    
    HistoryTracking -.-> GmailApp
    
    DBConnections -.-> PostgreSQLApp["PostgreSQL"]
    
    BaseClasses -.-> KlentyApp["Klenty"]
    
    style NotionApp fill:#f9f9f9
    style GmailApp fill:#f9f9f9
    style HubSpotApp fill:#f9f9f9
    style MailgunApp fill:#f9f9f9
    style PostgreSQLApp fill:#f9f9f9
    style KlentyApp fill:#f9f9f9
```

Sources: [components/notion/package.json:1-23](), [components/notion/sources/updated-page/updated-page.mjs:1-228](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-127]()

## Key Patterns Demonstrated

### Dynamic Property Generation

Components dynamically generate input fields based on API schema responses, providing type-safe, validated inputs without hardcoding field definitions.

**Pattern: Schema-based Dynamic Props (Notion, HubSpot)**

```mermaid
graph LR
    APISchema["API Schema Response<br/>retrieveDataSource()"]
    PropDefinition["propertyTypes<br/>propDefinition"]
    AdditionalProps["additionalProps()<br/>Dynamic Field Generation"]
    UserInput["User Input Fields<br/>Type-validated"]
    
    APISchema --> PropDefinition
    PropDefinition --> AdditionalProps
    AdditionalProps --> UserInput
```

The Notion component demonstrates this in [components/notion/actions/create-page-from-database/create-page-from-database.mjs:79-85](), where `additionalProps()` fetches database properties and generates corresponding input fields. The HubSpot component uses a similar pattern for CRM object properties.

Sources: [components/notion/actions/create-page-from-database/create-page-from-database.mjs:79-85](), [components/notion/notion.app.mjs:98-117](), [components/notion/actions/common/base-page-builder.mjs:19-34]()

### State Management and Change Detection

Sources track state across executions to detect changes and emit only new or modified data.

**Pattern: Compressed State Storage (Notion)**

```mermaid
graph TB
    InitialState["Activation Hook<br/>activate()"]
    FetchData["Fetch Current State<br/>getPages()"]
    CompressState["Compress with zlib<br/>deflateSync()"]
    StoreDB["Store in $.service.db<br/>propertyValues"]
    
    NextRun["run() Execution"]
    RetrieveState["Decompress State<br/>inflateSync()"]
    CompareChanges["JSON.stringify() Compare<br/>Detect Changes"]
    EmitEvents["Emit Changed Items<br/>$emit()"]
    UpdateState["Update Stored State"]
    
    InitialState --> FetchData
    FetchData --> CompressState
    CompressState --> StoreDB
    
    StoreDB --> NextRun
    NextRun --> RetrieveState
    RetrieveState --> CompareChanges
    CompareChanges --> EmitEvents
    EmitEvents --> UpdateState
```

The Notion source in [components/notion/sources/updated-page/updated-page.mjs:79-89]() uses zlib compression to store property values efficiently, enabling change detection across large datasets without exceeding state storage limits.

Sources: [components/notion/sources/updated-page/updated-page.mjs:79-89](), [components/notion/sources/updated-page/updated-page.mjs:156-213](), [components/notion/sources/updated-page/updated-page.mjs:47-65]()

### Pagination Patterns

Components handle API pagination using generator functions for memory-efficient streaming of large result sets.

**Pattern: Generator-based Pagination (Notion)**

```mermaid
graph LR
    Generator["async *getPages()"]
    FirstRequest["Initial API Call<br/>queryDataSource()"]
    YieldPages["yield page<br/>Stream Results"]
    CheckCursor["next_cursor?"]
    NextPage["Fetch Next Page"]
    
    Generator --> FirstRequest
    FirstRequest --> YieldPages
    YieldPages --> CheckCursor
    CheckCursor -->|"Yes"| NextPage
    NextPage --> YieldPages
    CheckCursor -->|"No"| Done["Complete"]
```

The `getPages()` generator in [components/notion/notion.app.mjs:352-372]() streams pages one at a time, preventing memory issues when processing thousands of database records.

Sources: [components/notion/notion.app.mjs:352-372](), [components/notion/sources/updated-page/updated-page.mjs:54-63](), [components/notion/sources/new-page/new-page.mjs:49-57]()

### Base Class Patterns

Common functionality is extracted into base classes that provide reusable methods and lifecycle hooks.

**Pattern: Common Base Source (Klenty, others)**

```mermaid
graph TB
    BaseClass["common/base.mjs"]
    LifecycleHooks["Lifecycle Methods<br/>activate(), deactivate()"]
    StateHelpers["State Helpers<br/>getLastTimestamp()"]
    MetaGeneration["Meta Generation<br/>generateMeta()"]
    
    ConcreteSource1["new-page.mjs<br/>Extends Base"]
    ConcreteSource2["updated-page.mjs<br/>Extends Base"]
    
    BaseClass --> LifecycleHooks
    BaseClass --> StateHelpers
    BaseClass --> MetaGeneration
    
    ConcreteSource1 --> BaseClass
    ConcreteSource2 --> BaseClass
```

Base classes in `common/` directories provide shared functionality that multiple sources or actions inherit, reducing code duplication and ensuring consistent behavior.

Sources: [components/notion/sources/new-page/new-page.mjs:1-80](), [components/notion/sources/updated-page/updated-page.mjs:1-228]()

## Using These Examples as References

### For Building Actions

When building a new action component, reference these examples:

| Pattern | Example Component | Key Files |
|---------|------------------|-----------|
| Basic CRUD operations | Notion, HubSpot, Klenty | `actions/create-*/`, `actions/update-*/` |
| Dynamic props from API schema | Notion | [create-page-from-database.mjs:79-85]() |
| File operations & uploads | Notion, Mailgun | [send-file-upload.mjs:40-66](), [append-block.mjs:94-151]() |
| Batch operations & chunking | Notion | [append-block.mjs:86-92]() |
| Property value conversion | Notion | [base-page-builder.mjs:99-116]() |

### For Building Sources

When building a new source component, reference these examples:

| Pattern | Example Component | Key Files |
|---------|------------------|-----------|
| Polling with timestamp tracking | Notion, HubSpot | [new-page.mjs:22-73]() |
| Property change detection | Notion, HubSpot | [updated-page.mjs:71-131]() |
| Webhook-based sources | Gmail, Klenty, Mailgun | Webhook configuration patterns |
| Dual-mode (polling + webhook) | Gmail | Both polling and Pub/Sub implementations |
| History API tracking | Gmail | Incremental update patterns |

### Common Code Patterns

**propDefinitions Pattern (App Definition)**

```mermaid
graph LR
    AppFile["notion.app.mjs"]
    PropDefs["propDefinitions<br/>dataSourceId, pageId, etc"]
    ActionUse["Action Component<br/>propDefinition: [notion, 'dataSourceId']"]
    SourceUse["Source Component<br/>propDefinition: [notion, 'pageId']"]
    
    AppFile --> PropDefs
    PropDefs --> ActionUse
    PropDefs --> SourceUse
```

The `propDefinitions` pattern in [components/notion/notion.app.mjs:9-212]() defines reusable properties once in the app file, then references them across all actions and sources. This ensures consistent input validation and option loading.

**additionalProps Pattern (Dynamic Fields)**

Actions and sources use `additionalProps()` to generate fields dynamically:

```javascript
async additionalProps() {
  const { properties } = await this.notion.retrieveDataSource(this.parentDataSource);
  return this.buildAdditionalProps({ properties });
}
```

This pattern appears in [components/notion/actions/create-page-from-database/create-page-from-database.mjs:79-85]() and [components/notion/actions/update-page/update-page.mjs:66-84]().

**State Management Helpers**

Sources use `$.service.db` for persistent state:

```javascript
_getPropertyValues() {
  const compressed = this.db.get("propertyValues");
  const buffer = Buffer.from(compressed, "base64");
  const decompressed = zlib.inflateSync(buffer).toString();
  return JSON.parse(decompressed);
}
```

This compression pattern from [components/notion/sources/updated-page/updated-page.mjs:79-84]() is essential when storing large state objects.

Sources: [components/notion/notion.app.mjs:9-212](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:79-85](), [components/notion/sources/updated-page/updated-page.mjs:79-89]()

## Component File Structure Reference

Each component follows a consistent directory structure:

**Standard Component Directory Layout**

```mermaid
graph TB
    ComponentRoot["components/notion/"]
    
    AppFile["notion.app.mjs<br/>App definition, auth, propDefs"]
    PackageJSON["package.json<br/>Dependencies, version"]
    
    ActionsDir["actions/<br/>Outbound operations"]
    SourcesDir["sources/<br/>Inbound event triggers"]
    CommonDir["common/<br/>Shared utilities"]
    
    CreateAction["actions/create-page-from-database/<br/>create-page-from-database.mjs"]
    UpdateAction["actions/update-page/<br/>update-page.mjs"]
    AppendAction["actions/append-block/<br/>append-block.mjs"]
    
    NewPageSource["sources/new-page/<br/>new-page.mjs"]
    UpdatedPageSource["sources/updated-page/<br/>updated-page.mjs"]
    
    BaseBuilder["common/base-page-builder.mjs<br/>Shared action logic"]
    BaseSource["common/base.mjs<br/>Shared source logic"]
    Utils["common/utils.mjs<br/>Helper functions"]
    
    ComponentRoot --> AppFile
    ComponentRoot --> PackageJSON
    ComponentRoot --> ActionsDir
    ComponentRoot --> SourcesDir
    ComponentRoot --> CommonDir
    
    ActionsDir --> CreateAction
    ActionsDir --> UpdateAction
    ActionsDir --> AppendAction
    
    SourcesDir --> NewPageSource
    SourcesDir --> UpdatedPageSource
    
    CommonDir --> BaseBuilder
    CommonDir --> BaseSource
    CommonDir --> Utils
```

**Key File Purposes**

| File | Purpose | Key Exports |
|------|---------|-------------|
| `app.mjs` | App definition, authentication, API client, propDefinitions | `type: "app"`, `propDefinitions`, `methods` |
| `package.json` | Dependencies, versioning, metadata | `dependencies`, `version`, `description` |
| `actions/*.mjs` | Synchronous operations that modify external state | `type: "action"`, `run()`, `props` |
| `sources/*.mjs` | Event triggers that emit data to workflows | `type: "source"`, `run()`, `hooks` |
| `common/*.mjs` | Base classes and shared utilities | Exported objects/functions for inheritance |

Sources: [components/notion/package.json:1-23](), [components/notion/notion.app.mjs:1-469](), [components/notion/actions/create-page-from-database/create-page-from-database.mjs:1-127](), [components/notion/sources/updated-page/updated-page.mjs:1-228]()

## Example: Slack Integration

The Slack integration serves as a comprehensive example of service integration architecture:

### Package Structure

```mermaid
graph TB
    subgraph "Slack Integration Package"
        SlackApp["slack.app.mjs<br/>Main App Definition"]
        ActionsDir["actions/<br/>50+ Action Components"]
        SourcesDir["sources/<br/>15+ Source Components"]
        CommonDir["common/<br/>Shared Utilities"]
        PackageJSON["package.json<br/>Dependencies"]
    end
    
    subgraph "Key Actions"
        SendMessage["send-block-kit-message<br/>Block Kit UI"]
        SendLarge["send-large-message<br/>3000+ Characters"]
        ReplyThread["reply-to-a-message<br/>Thread Replies"]
        FindMessage["find-message<br/>Message Search"]
    end
    
    subgraph "Key Sources"
        NewMessages["new-message-in-channels<br/>Channel Messages"]
        NewReactions["new-reaction-added<br/>Emoji Reactions"]
        NewDMs["new-direct-message<br/>Direct Messages"]
        NewUsers["new-user-added<br/>Workspace Members"]
    end
    
    SlackApp --> ActionsDir
    SlackApp --> SourcesDir
    SlackApp --> CommonDir
    
    ActionsDir --> SendMessage
    ActionsDir --> SendLarge
    ActionsDir --> ReplyThread
    ActionsDir --> FindMessage
    
    SourcesDir --> NewMessages
    SourcesDir --> NewReactions
    SourcesDir --> NewDMs
    SourcesDir --> NewUsers
```

### Dependencies & SDK Integration

The Slack integration utilizes the official Slack Web API SDK along with platform-specific dependencies:

| Dependency | Purpose | Version |
|------------|---------|---------|
| `@pipedream/platform` | Core platform SDK | ^3.1.0 |
| `@slack/web-api` | Official Slack SDK | ^7.9.0 |
| `async-retry` | Retry logic | ^1.3.3 |
| `lodash` | Utility functions | ^4.17.21 |

### Real-time Event Processing

The Slack integration implements sophisticated real-time event processing through the Slack Events API:

```mermaid
graph TB
    subgraph "Event Processing Pipeline"
        SlackEvents["Slack Events API<br/>Real-time Webhooks"]
        AppHook["slackApphook<br/>Event Subscription"]
        EventFilter["Event Filtering<br/>Message Types"]
        EventProcess["processEvent()<br/>Data Transformation"]
        EventEmit["Event Emission<br/>Workflow Trigger"]
    end
    
    subgraph "Event Types"
        MessageEvents["message<br/>Channel Messages"]
        ReactionEvents["reaction_added<br/>Emoji Reactions"]
        UserEvents["team_join<br/>New Users"]
        InteractionEvents["interaction_events<br/>UI Interactions"]
    end
    
    subgraph "Event Handling"
        Deduplication["Event Deduplication<br/>unique ID"]
        NameResolution["Name Resolution<br/>User/Channel Names"]
        Caching["Response Caching<br/>Performance"]
    end
    
    SlackEvents --> AppHook
    AppHook --> EventFilter
    EventFilter --> EventProcess
    EventProcess --> EventEmit
    
    EventFilter --> MessageEvents
    EventFilter --> ReactionEvents
    EventFilter --> UserEvents
    EventFilter --> InteractionEvents
    
    EventProcess --> Deduplication
    EventProcess --> NameResolution
    EventProcess --> Caching
```

Sources: [components/slack/sources/new-message-in-channels/new-message-in-channels.mjs:26-34](), [components/slack/sources/common/base.mjs:163-184](), [components/slack/sources/common/constants.mjs:1-59]()

---

