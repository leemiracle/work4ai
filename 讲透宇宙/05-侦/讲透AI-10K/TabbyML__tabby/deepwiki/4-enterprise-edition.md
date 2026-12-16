<!-- source: DeepWiki mcp.deepwiki.com · repo TabbyML/tabby · page 4 Enterprise Edition · fetched 2026-11-19 -->

# Enterprise Edition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.down.sql)
- [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql](ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql)
- [ee/tabby-db/schema.sqlite](ee/tabby-db/schema.sqlite)
- [ee/tabby-db/schema/schema.sql](ee/tabby-db/schema/schema.sql)
- [ee/tabby-db/schema/schema.svg](ee/tabby-db/schema/schema.svg)
- [ee/tabby-db/src/lib.rs](ee/tabby-db/src/lib.rs)
- [ee/tabby-db/src/threads.rs](ee/tabby-db/src/threads.rs)
- [ee/tabby-schema/graphql/schema.graphql](ee/tabby-schema/graphql/schema.graphql)
- [ee/tabby-schema/src/dao.rs](ee/tabby-schema/src/dao.rs)
- [ee/tabby-schema/src/schema/mod.rs](ee/tabby-schema/src/schema/mod.rs)
- [ee/tabby-schema/src/schema/thread.rs](ee/tabby-schema/src/schema/thread.rs)
- [ee/tabby-schema/src/schema/thread/inputs.rs](ee/tabby-schema/src/schema/thread/inputs.rs)
- [ee/tabby-schema/src/schema/thread/types.rs](ee/tabby-schema/src/schema/thread/types.rs)
- [ee/tabby-webserver/src/service/answer.rs](ee/tabby-webserver/src/service/answer.rs)
- [ee/tabby-webserver/src/service/answer/testutils/mod.rs](ee/tabby-webserver/src/service/answer/testutils/mod.rs)
- [ee/tabby-webserver/src/service/mod.rs](ee/tabby-webserver/src/service/mod.rs)
- [ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap](ee/tabby-webserver/src/service/snapshots/tabby_webserver__service__answer__tests__convert_messages_to_chat_completion_request.snap)
- [ee/tabby-webserver/src/service/thread.rs](ee/tabby-webserver/src/service/thread.rs)
- [ee/tabby-webserver/src/webserver.rs](ee/tabby-webserver/src/webserver.rs)

</details>



This document provides an overview of Tabby's Enterprise Edition features, which extend the core open-source functionality with authentication, GraphQL APIs, thread management, and advanced AI services. The enterprise edition is implemented in the `ee/` workspace and integrates with the core Tabby server through a service locator pattern.

For detailed information about specific enterprise components, see: Authentication and Authorization (4.1), GraphQL API and Services (4.2), Thread and Answer Services (4.3), Database Schema and Operations (4.4), Background Jobs and Indexing (4.5), and Enterprise Web Server (4.6). For core backend services, see Server Architecture (3).

## Architecture Overview

The enterprise edition operates through a `ServerContext` struct that aggregates all services and exposes them through a `ServiceLocator` trait. This architecture enables dependency injection and service composition across the enterprise features.

### ServerContext and Service Locator Pattern

The `ServerContext` struct in [ee/tabby-webserver/src/service/mod.rs:80-107]() holds references to all enterprise services:

```mermaid
graph TB
    subgraph "ServerContext Fields"
        db_conn["db_conn: DbConn"]
        auth["auth: Arc&lt;dyn AuthenticationService&gt;"]
        chat["chat: Option&lt;Arc&lt;dyn ChatCompletionStream&gt;&gt;"]
        completion["completion: Option&lt;Arc&lt;dyn CompletionStream&gt;&gt;"]
        thread["thread: Arc&lt;dyn ThreadService&gt;"]
        page["page: Option&lt;Arc&lt;dyn PageService&gt;&gt;"]
        answer["answer: Option&lt;Arc&lt;AnswerService&gt;&gt;"]
        context["context: Arc&lt;dyn ContextService&gt;"]
        license["license: Arc&lt;dyn LicenseService&gt;"]
        setting["setting: Arc&lt;dyn SettingService&gt;"]
        user_group["user_group: Arc&lt;dyn UserGroupService&gt;"]
        access_policy["access_policy: Arc&lt;dyn AccessPolicyService&gt;"]
    end
    
    subgraph "ServiceLocator Trait"
        auth_method["auth() -> Arc&lt;dyn AuthenticationService&gt;"]
        chat_method["chat() -> Option&lt;Arc&lt;dyn ChatCompletionStream&gt;&gt;"]
        thread_method["thread() -> Arc&lt;dyn ThreadService&gt;"]
        context_method["context() -> Arc&lt;dyn ContextService&gt;"]
    end
    
    subgraph "Context Creation"
        juniper_context["Context struct<br/>claims: Option&lt;JWTPayload&gt;<br/>locator: Arc&lt;dyn ServiceLocator&gt;"]
    end
    
    db_conn --> ServerContext
    auth --> ServerContext
    thread --> ServerContext
    answer --> ServerContext
    
    ServerContext -->|implements| ServiceLocator
    ServiceLocator -->|used in| juniper_context
```

Sources: [ee/tabby-webserver/src/service/mod.rs:80-107](), [ee/tabby-schema/src/schema/mod.rs:102-126](), [ee/tabby-schema/src/schema/mod.rs:128-134]()

### Enterprise Service Architecture

```mermaid
graph TB
    subgraph "GraphQL Layer"
        Query["Query struct<br/>GraphQL queries"]
        Mutation["Mutation struct<br/>GraphQL mutations"]
        Subscription["Subscription struct<br/>GraphQL subscriptions"]
    end
    
    subgraph "Service Layer"
        AuthenticationService["AuthenticationService<br/>JWT, OAuth, LDAP"]
        ThreadService["ThreadService<br/>conversation management"]
        AnswerService["AnswerService<br/>RAG pipeline"]
        ContextService["ContextService<br/>source access control"]
        RepositoryService["RepositoryService<br/>Git repository management"]
        IntegrationService["IntegrationService<br/>GitHub/GitLab sync"]
    end
    
    subgraph "Data Access Layer"
        DbConn["DbConn<br/>SQLite connection pool"]
        UserDAO["users table"]
        ThreadDAO["threads table"]
        MessageDAO["thread_messages table"]
        RepositoryDAO["repositories table"]
    end
    
    Query --> AuthenticationService
    Query --> ThreadService
    Query --> ContextService
    Mutation --> AuthenticationService
    Mutation --> ThreadService
    Subscription --> AnswerService
    
    AuthenticationService --> DbConn
    ThreadService --> DbConn
    AnswerService --> ContextService
    AnswerService --> ThreadService
    
    DbConn --> UserDAO
    DbConn --> ThreadDAO
    DbConn --> MessageDAO
    DbConn --> RepositoryDAO
    
    ThreadService --> AnswerService
    RepositoryService --> IntegrationService
```

Sources: [ee/tabby-schema/src/schema/mod.rs:320-1296](), [ee/tabby-webserver/src/service/mod.rs:1-553]()

### Authentication and Authorization Flow

Enterprise edition uses JWT tokens with multiple authentication providers and enforces access policies:

```mermaid
graph TB
    subgraph "Authentication Methods"
        password["Password Login<br/>Argon2 hashing"]
        oauth["OAuth Providers<br/>OAUTH_GITHUB, OAUTH_GOOGLE, OAUTH_GITLAB"]
        ldap["LDAP Integration<br/>LdapCredential"]
    end
    
    subgraph "Token Management"
        access_token["JWT Access Token<br/>verify_access_token()"]
        refresh_token["Refresh Token<br/>stored in refresh_tokens table"]
        auth_token["Auth Token<br/>stored in users.auth_token"]
    end
    
    subgraph "Authorization"
        authorize_request["authorize_request(uri, headers)<br/>returns (bool, Option&lt;ID&gt;)"]
        check_admin["check_admin(ctx)<br/>validates user.is_admin"]
        check_user["check_user(ctx)<br/>validates JWT claims"]
        access_policy["AccessPolicy<br/>per-user permissions"]
    end
    
    password --> access_token
    oauth --> access_token
    ldap --> access_token
    
    access_token --> authorize_request
    refresh_token --> access_token
    auth_token --> authorize_request
    
    authorize_request --> check_user
    check_user --> check_admin
    check_admin --> access_policy
```

Sources: [ee/tabby-webserver/src/service/mod.rs:199-232](), [ee/tabby-schema/src/schema/mod.rs:215-262](), [ee/tabby-schema/graphql/schema.graphql:7-18]()

## GraphQL API Schema

The enterprise edition exposes a GraphQL API defined in [ee/tabby-schema/graphql/schema.graphql:1-1403](). The API is organized into queries, mutations, and subscriptions:

### GraphQL Entry Points

| Operation Type | Key Operations | Purpose |
|----------------|----------------|---------|
| `Query` | `me`, `users`, `threads`, `contextInfo` | Read operations for user data and system state |
| `Mutation` | `register`, `tokenAuth`, `createThreadAndRun`, `updateThreadMessage` | Create/update operations for users, threads, settings |
| `Subscription` | `createThreadAndRun`, `createThreadRun` | Real-time streaming for chat responses |

### GraphQL Types and Enums

The schema defines comprehensive types for enterprise features:

```mermaid
graph TB
    subgraph "Core Types"
        UserSecured["UserSecured<br/>id, email, name, isAdmin, authToken"]
        Thread["Thread<br/>id, userId, isEphemeral, createdAt"]
        Message["Message<br/>id, threadId, role, content, attachment"]
    end
    
    subgraph "Enum Types"
        AuthProviderKind["AuthProviderKind<br/>OAUTH_GITHUB, OAUTH_GOOGLE, OAUTH_GITLAB, LDAP"]
        Role["Role<br/>USER, ASSISTANT"]
        LicenseType["LicenseType<br/>COMMUNITY, TEAM, ENTERPRISE"]
    end
    
    subgraph "Input Types"
        CreateThreadAndRunInput["CreateThreadAndRunInput<br/>thread, options"]
        ThreadRunOptionsInput["ThreadRunOptionsInput<br/>modelName, docQuery, codeQuery"]
        MessageAttachmentInput["MessageAttachmentInput<br/>code attachments"]
    end
    
    subgraph "Union Types"
        ThreadRunItem["ThreadRunItem<br/>ThreadCreated | ThreadUserMessageCreated | ThreadAssistantMessageContentDelta"]
        MessageAttachmentDoc["MessageAttachmentDoc<br/>Web | Issue | Pull | Commit | Page | Ingested"]
    end
    
    CreateThreadAndRunInput --> Thread
    Thread --> Message
    Message --> MessageAttachmentDoc
    ThreadRunOptionsInput --> ThreadRunItem
```

Sources: [ee/tabby-schema/graphql/schema.graphql:1-100](), [ee/tabby-schema/graphql/schema.graphql:830-1403]()

## Thread and Answer Services

The enterprise edition provides advanced chat capabilities through the `ThreadService` and `AnswerService` implementations.

### Thread Service Implementation

The `ThreadServiceImpl` in [ee/tabby-webserver/src/service/thread.rs:22-115]() manages conversation state:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `create()` | `async fn create(&self, user_id: &ID, input: &CreateThreadInput) -> Result<ID>` | Creates new ephemeral thread |
| `create_run()` | `async fn create_run(&self, user: &UserSecured, thread_id: &ID, options: &ThreadRunOptionsInput, ...) -> Result<ThreadRunStream>` | Starts answer generation |
| `append_user_message()` | `async fn append_user_message(&self, id: &ID, message: &CreateMessageInput) -> Result<()>` | Adds user message to thread |
| `get_thread_messages()` | `async fn get_thread_messages(&self, thread_id: &ID) -> Result<Vec<Message>>` | Retrieves conversation history |

### Answer Service RAG Pipeline

The `AnswerService` in [ee/tabby-webserver/src/service/answer.rs:39-327]() implements a Retrieval Augmented Generation pipeline:

```mermaid
graph TB
    subgraph "Answer Service Pipeline"
        input["answer(user, messages, options, user_attachment_input)"]
        
        subgraph "1. Code Context Collection"
            decide_need["pipeline_decide_need_codebase_context()<br/>determines if code context needed"]
            collect_files["collect_file_list()<br/>lists repository files"]
            collect_code["collect_relevant_code()<br/>searches code snippets"]
        end
        
        subgraph "2. Document Context Collection"
            collect_docs["collect_relevant_docs()<br/>searches documentation"]
            filter_sources["filter by source_ids<br/>access control"]
        end
        
        subgraph "3. Question Generation"
            generate_questions["generate_relevant_questions()<br/>pipeline_related_questions()"]
        end
        
        subgraph "4. LLM Request"
            build_prompt["convert_messages_to_chat_completion_request()<br/>formats chat history"]
            stream_response["chat.chat_stream(request)<br/>streams completion"]
        end
    end
    
    input --> decide_need
    decide_need -->|snippet=true| collect_code
    decide_need -->|fileList=true| collect_files
    input --> collect_docs
    collect_docs --> filter_sources
    input --> generate_questions
    collect_code --> build_prompt
    collect_docs --> build_prompt
    build_prompt --> stream_response
```

Sources: [ee/tabby-webserver/src/service/answer.rs:67-327]()

### Message Attachment Structure

Threads store rich attachments in the `MessageAttachment` struct with code and document context:

```mermaid
graph TB
    subgraph "MessageAttachment Structure"
        attachment["MessageAttachment"]
        
        subgraph "Code Attachments"
            client_code["client_code: Vec&lt;MessageAttachmentClientCode&gt;<br/>from IDE"]
            server_code["code: Vec&lt;MessageAttachmentCode&gt;<br/>from server search"]
            code_file_list["code_file_list: Option&lt;MessageAttachmentCodeFileList&gt;<br/>repository file listing"]
        end
        
        subgraph "Document Attachments"
            doc_web["MessageAttachmentWebDoc<br/>web search results"]
            doc_issue["MessageAttachmentIssueDoc<br/>GitHub/GitLab issues"]
            doc_pull["MessageAttachmentPullDoc<br/>pull requests"]
            doc_commit["MessageAttachmentCommitDoc<br/>commit messages"]
            doc_page["MessageAttachmentPageDoc<br/>documentation pages"]
        end
    end
    
    attachment --> client_code
    attachment --> server_code
    attachment --> code_file_list
    attachment --> doc_web
    attachment --> doc_issue
    attachment --> doc_pull
```

Sources: [ee/tabby-schema/src/schema/thread/types.rs:59-220](), [ee/tabby-db/src/attachment.rs:1-60]()

## Database Schema

The enterprise edition uses SQLite with the `DbConn` connection pool defined in [ee/tabby-db/src/lib.rs:75-79](). The schema includes tables for users, threads, repositories, and settings.

### Core Database Tables

| Table Name | Primary Key | Key Columns | Purpose |
|------------|-------------|-------------|---------|
| `users` | `id` | `email`, `password_encrypted`, `is_admin`, `auth_token`, `active` | User accounts and authentication |
| `threads` | `id` | `user_id`, `is_ephemeral`, `relevant_questions` | Conversation threads |
| `thread_messages` | `id` | `thread_id`, `role`, `content`, `attachment`, `code_source_id` | Messages in threads |
| `repositories` | `id` | `name`, `git_url` | Git repository configuration |
| `integrations` | `id` | `kind`, `display_name`, `access_token`, `synced` | GitHub/GitLab integrations |
| `oauth_credential` | `id` | `provider`, `client_id`, `client_secret` | OAuth provider credentials |
| `ldap_credential` | `id` | `host`, `port`, `bind_dn`, `user_filter` | LDAP server configuration |
| `user_groups` | `id` | `name` | User groups for access control |
| `user_group_memberships` | `id` | `user_group_id`, `user_id`, `is_group_admin` | Group membership relations |

Sources: [ee/tabby-db/schema/schema.sql:1-300]()

### Thread and Message Storage

The thread storage schema supports rich message attachments stored as JSON:

```mermaid
graph TB
    subgraph "threads table"
        thread_id["id: INTEGER PRIMARY KEY"]
        thread_user["user_id: INTEGER"]
        thread_ephemeral["is_ephemeral: BOOLEAN"]
        thread_questions["relevant_questions: JSON"]
    end
    
    subgraph "thread_messages table"
        msg_id["id: INTEGER PRIMARY KEY"]
        msg_thread["thread_id: INTEGER<br/>FOREIGN KEY -> threads.id"]
        msg_role["role: TEXT<br/>'user' or 'assistant'"]
        msg_content["content: TEXT"]
        msg_attachment["attachment: BLOB<br/>JSON(Attachment)"]
        msg_code_source["code_source_id: TEXT<br/>nullable"]
    end
    
    subgraph "Attachment JSON Structure"
        att_code["code: Vec&lt;AttachmentCode&gt;"]
        att_client["client_code: Vec&lt;AttachmentClientCode&gt;"]
        att_doc["doc: Vec&lt;AttachmentDoc&gt;"]
        att_filelist["code_file_list: AttachmentCodeFileList"]
    end
    
    thread_id --> msg_thread
    msg_attachment --> att_code
    msg_attachment --> att_client
    msg_attachment --> att_doc
    msg_attachment --> att_filelist
```

Sources: [ee/tabby-db/src/threads.rs:13-41](), [ee/tabby-db/migrations/0042_add-file-list-attachment.up.sql:1-7]()

### Database Operations and DAO Pattern

The `DbConn` struct provides async methods for database operations:

```rust
// Key DbConn methods from ee/tabby-db/src/lib.rs and ee/tabby-db/src/threads.rs
impl DbConn {
    // Thread operations
    pub async fn create_thread(&self, user_id: i64, is_ephemeral: bool) -> Result<i64>
    pub async fn list_threads(&self, ids: Option<&[i64]>, user_id: Option<i64>, ...) -> Result<Vec<ThreadDAO>>
    
    // Message operations
    pub async fn create_thread_message(&self, thread_id: i64, role: &str, content: &str, ...) -> Result<i64>
    pub async fn list_thread_messages(&self, thread_id: i64, ...) -> Result<Vec<ThreadMessageDAO>>
    pub async fn append_thread_message_content(&self, message_id: i64, content: &str) -> Result<()>
    
    // User operations
    pub async fn create_user(&self, email: String, password_encrypted: Option<String>, ...) -> Result<i64>
    pub async fn get_user(&self, id: i64) -> Result<Option<UserDAO>>
    pub async fn verify_auth_token(&self, token: &str, requires_owner: bool) -> Result<i64>
}
```

Sources: [ee/tabby-db/src/threads.rs:44-201](), [ee/tabby-db/src/lib.rs:119-268]()

## Enterprise Features

The enterprise backend enables several advanced capabilities not available in the core open-source version:

- **Multi-user Authentication**: JWT, OAuth, LDAP integration with session management
- **Team Management**: User roles, permissions, and organizational structure
- **Repository Integration**: Automated syncing with GitHub, GitLab, and other Git providers  
- **Background Job System**: Scheduled tasks for indexing, cleanup, and data synchronization
- **Web-based Administration**: GraphQL API powering a React-based management interface
- **Rate Limiting**: Per-user API quotas and resource management
- **Enterprise Compliance**: Audit logging, user management, and security controls

The enterprise backend is designed to run alongside the core Tabby server, proxying standard API requests while adding enterprise-specific functionality through additional endpoints and background services.

Sources: [ee/tabby-webserver/Cargo.toml:8-65](), [ee/tabby-webserver/src/lib.rs:18-31]()

---

