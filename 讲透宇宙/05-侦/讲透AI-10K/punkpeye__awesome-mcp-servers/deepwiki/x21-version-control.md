<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Version Control · fetched 2026-11-19 -->

# Version Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



This document covers MCP server implementations that integrate with version control systems (VCS) and code hosting platforms. Version control servers enable AI models to interact with Git repositories, manage pull requests, track issues, and perform code review operations through standardized APIs.

**Scope**: This page focuses on servers that provide version control functionality. For developer tooling like IDEs and CI/CD systems, see [Developer Tools](#3.4.3). For coding agents that perform autonomous code modifications, see [Coding Agents](#3.3.4).

---

## Overview

Version control MCP servers bridge AI models with source code management platforms, enabling programmatic access to repositories, commits, branches, pull requests, and issues. These servers fall into three primary categories:

### Server Categories

| Category | Platform Examples | Transport | Key Capabilities |
|----------|------------------|-----------|------------------|
| **Cloud Platform Servers** | GitHub, GitLab, Azure DevOps, Bitbucket | ☁️ SSE/HTTP | Remote repository access, PR/MR operations, issue tracking, webhooks |
| **Local Repository Servers** | Git (native) | 🏠 stdio | Direct file operations, commit history, branch management, local diffs |
| **Hybrid Analysis Servers** | git-ingest, code analyzers | 🏠 ☁️ | Clone/analyze remote repos locally, extract metadata, semantic search |

**Common Capabilities**:
- Repository browsing and file retrieval
- Commit history and diff viewing
- Pull request/merge request creation and review
- Issue and project management
- Branch and tag operations
- Code search and blame tracking
- CI/CD status monitoring

Sources: [README.md:1-1000]()

---

## Architecture Patterns

### Pattern 1: Cloud API Gateway

Version control servers that integrate with cloud platforms act as API gateways, translating MCP tool calls into platform-specific REST API requests.

```mermaid
graph TB
    subgraph "AI Client Layer"
        Claude["Claude Desktop<br/>or MCP Client"]
    end
    
    subgraph "MCP Server Layer"
        GitHubServer["@modelcontextprotocol/server-github<br/>TypeScript • stdio"]
        GitLabServer["@modelcontextprotocol/server-gitlab<br/>TypeScript • stdio/SSE"]
        AzureServer["mcp-server-azure-devops<br/>TypeScript • SSE"]
    end
    
    subgraph "Authentication Layer"
        PAT["Personal Access Tokens"]
        OAuth["OAuth 2.0 Flows"]
        APIKeys["API Keys"]
    end
    
    subgraph "Cloud Platform APIs"
        GitHubAPI["GitHub REST API<br/>github.com/api/v3"]
        GitLabAPI["GitLab REST API<br/>gitlab.com/api/v4"]
        AzureAPI["Azure DevOps API<br/>dev.azure.com"]
    end
    
    subgraph "Resources"
        Repos["Repositories"]
        PRs["Pull Requests"]
        Issues["Issues"]
        Commits["Commits"]
    end
    
    Claude -->|"MCP Protocol<br/>tools.list<br/>tools.call"| GitHubServer
    Claude -->|"MCP Protocol"| GitLabServer
    Claude -->|"MCP Protocol"| AzureServer
    
    GitHubServer -->|"Authenticate"| PAT
    GitLabServer -->|"Authenticate"| OAuth
    AzureServer -->|"Authenticate"| APIKeys
    
    GitHubServer -->|"HTTPS Requests"| GitHubAPI
    GitLabServer -->|"HTTPS Requests"| GitLabAPI
    AzureServer -->|"HTTPS Requests"| AzureAPI
    
    GitHubAPI --> Repos
    GitHubAPI --> PRs
    GitLabAPI --> Issues
    AzureAPI --> Commits
```

**Key Implementation Details**:
- **Authentication**: Most servers require platform-specific tokens stored in environment variables or configuration files
- **Rate Limiting**: Servers must handle API rate limits (e.g., GitHub: 5000 requests/hour for authenticated users)
- **Pagination**: Large result sets require cursor-based or page-based pagination handling
- **Caching**: Aggressive caching reduces API calls for frequently accessed data like repository structures

Sources: [README.md:1-500]()

---

### Pattern 2: Local Git Operations

Servers that operate on local repositories use Git's native CLI or libraries (libgit2) to perform operations without network calls.

```mermaid
graph LR
    subgraph "MCP Client"
        AI["AI Model"]
    end
    
    subgraph "Local Git Server"
        GitServer["@modelcontextprotocol/server-git<br/>Python • stdio"]
        Tools["MCP Tools:<br/>read_file<br/>search_code<br/>git_log<br/>git_diff<br/>git_show"]
    end
    
    subgraph "Git Layer"
        GitCLI["Git CLI Commands<br/>git log<br/>git diff<br/>git show<br/>git blame"]
        LibGit["libgit2<br/>(optional)"]
    end
    
    subgraph "Local Filesystem"
        WorkTree[".git/objects/<br/>Working Directory<br/>Index/Staging"]
        History["Commit History<br/>Branches<br/>Tags"]
    end
    
    AI -->|"list_repositories<br/>read_commit<br/>analyze_diff"| GitServer
    GitServer --> Tools
    Tools -->|"subprocess.run"| GitCLI
    Tools -.->|"pygit2 binding"| LibGit
    GitCLI --> WorkTree
    LibGit --> History
```

**Advantages of Local Servers**:
- **No Rate Limits**: Direct filesystem access avoids API quotas
- **Offline Operation**: Works without network connectivity
- **Full History Access**: Can analyze entire commit graphs efficiently
- **Performance**: Native Git operations are faster than API calls for bulk operations

**Limitations**:
- **Local Only**: Cannot access remote repositories without cloning first
- **No PR/Issue Management**: Platform-specific features require API access
- **Clone Size**: Large repositories require significant disk space

Sources: [README.md:1-500]()

---

### Pattern 3: Hybrid Repository Analysis

These servers clone remote repositories locally, then perform analysis operations using local Git tools combined with language servers and static analysis.

```mermaid
graph TB
    subgraph "Analysis Pipeline"
        direction TB
        Clone["Clone Repository<br/>git clone --depth=1"]
        Index["Index Codebase<br/>Build AST<br/>Extract Symbols"]
        Analyze["Analyze:<br/>Dependencies<br/>Call Graphs<br/>Metrics"]
        Store["Store in Vector DB<br/>or Graph DB"]
    end
    
    subgraph "Query Interface"
        MCPServer["mcp-git-ingest<br/>Python • stdio"]
        SemanticSearch["Semantic Code Search"]
        DependencyQuery["Dependency Analysis"]
    end
    
    subgraph "Data Stores"
        VectorDB["Vector Embeddings<br/>Code Chunks"]
        GraphDB["Dependency Graph<br/>Call Hierarchy"]
        Metadata["Metadata Store<br/>Commits, Authors"]
    end
    
    Clone --> Index
    Index --> Analyze
    Analyze --> Store
    
    Store --> VectorDB
    Store --> GraphDB
    Store --> Metadata
    
    MCPServer --> SemanticSearch
    MCPServer --> DependencyQuery
    
    SemanticSearch --> VectorDB
    DependencyQuery --> GraphDB
```

**Use Cases**:
- **Code Understanding**: AI models can ask "where is function X defined?" or "what calls this method?"
- **Impact Analysis**: Identify all files affected by changing a specific module
- **Architecture Mapping**: Generate dependency diagrams from actual code structure
- **Security Audits**: Find all usages of deprecated or vulnerable APIs

Sources: [README.md:1-1000]()

---

## Common MCP Tool Patterns

Version control servers typically implement these standardized tool categories:

### Repository Management Tools

```mermaid
graph LR
    subgraph "Repository Discovery"
        ListRepos["list_repositories"]
        GetRepo["get_repository_info"]
        SearchRepos["search_repositories"]
    end
    
    subgraph "File Operations"
        ReadFile["read_file"]
        ListFiles["list_directory"]
        GetBlob["get_file_content"]
        SearchCode["search_code"]
    end
    
    subgraph "Commit Operations"
        GetCommit["get_commit"]
        ListCommits["list_commits"]
        GetDiff["get_diff"]
        Blame["git_blame"]
    end
    
    ListRepos -->|"returns"| GetRepo
    GetRepo -->|"repo_path"| ReadFile
    ReadFile -->|"file_path"| GetBlob
    ListCommits -->|"commit_sha"| GetCommit
    GetCommit -->|"parent_sha"| GetDiff
```

**Tool Implementation Pattern**:

```
Tool: read_file
Input Schema:
  - repository: string (owner/repo or local path)
  - path: string (file path within repo)
  - ref: string? (branch/tag/commit, defaults to HEAD)
Output:
  - content: string (file contents)
  - encoding: string (utf-8, base64)
  - size: integer (bytes)
```

Sources: [README.md:1-1000]()

---

### Pull Request & Code Review Tools

```mermaid
graph TB
    subgraph "PR Lifecycle"
        CreatePR["create_pull_request"]
        ListPRs["list_pull_requests"]
        GetPR["get_pull_request"]
        UpdatePR["update_pull_request"]
        MergePR["merge_pull_request"]
        ClosePR["close_pull_request"]
    end
    
    subgraph "Review Operations"
        AddComment["add_review_comment"]
        RequestReview["request_review"]
        ApproveReview["approve_pull_request"]
        ListReviews["list_reviews"]
    end
    
    subgraph "PR Metadata"
        GetFiles["get_pr_files"]
        GetDiff["get_pr_diff"]
        GetStatus["get_pr_status"]
        GetChecks["get_ci_checks"]
    end
    
    CreatePR --> ListPRs
    ListPRs --> GetPR
    GetPR --> UpdatePR
    UpdatePR --> MergePR
    
    GetPR --> AddComment
    GetPR --> RequestReview
    RequestReview --> ApproveReview
    
    GetPR --> GetFiles
    GetFiles --> GetDiff
    GetPR --> GetStatus
    GetStatus --> GetChecks
```

**Typical Tool Signatures**:

| Tool Name | Input Parameters | Output | Cloud Only |
|-----------|-----------------|--------|------------|
| `create_pull_request` | base_branch, head_branch, title, body | pr_number, url | ✓ |
| `list_pull_requests` | state (open/closed/all), limit, offset | pr_list[] | ✓ |
| `get_pull_request` | pr_number | pr_details, files[], reviews[] | ✓ |
| `merge_pull_request` | pr_number, merge_method, commit_message | merge_status | ✓ |
| `add_review_comment` | pr_number, body, path, line | comment_id | ✓ |
| `get_pr_diff` | pr_number | unified_diff, changed_files[] | ✓ |

Sources: [README.md:1-1000]()

---

### Issue Tracking Tools

```mermaid
graph LR
    subgraph "Issue Management"
        CreateIssue["create_issue"]
        ListIssues["list_issues"]
        GetIssue["get_issue"]
        UpdateIssue["update_issue"]
        CloseIssue["close_issue"]
    end
    
    subgraph "Issue Metadata"
        AddLabel["add_labels"]
        SetAssignee["set_assignee"]
        SetMilestone["set_milestone"]
        AddComment["add_comment"]
    end
    
    subgraph "Search & Filter"
        SearchIssues["search_issues"]
        FilterByLabel["filter_by_label"]
        FilterByMilestone["filter_by_milestone"]
    end
    
    CreateIssue --> ListIssues
    ListIssues --> GetIssue
    GetIssue --> UpdateIssue
    GetIssue --> AddLabel
    GetIssue --> SetAssignee
    GetIssue --> AddComment
    
    SearchIssues --> FilterByLabel
    SearchIssues --> FilterByMilestone
```

Sources: [README.md:1-1000]()

---

## Platform-Specific Capabilities

### GitHub Integration

**Official Server**: `@modelcontextprotocol/server-github`
- **Language**: TypeScript
- **Transport**: stdio
- **Authentication**: GitHub Personal Access Token (PAT)

**Unique Features**:
- **GitHub Actions**: Query workflow runs, job logs, artifact downloads
- **GitHub Pages**: Deploy status and build logs
- **Releases**: Create/publish releases, upload assets
- **Webhooks**: Configure repository webhooks (requires server hosting)
- **Projects**: Access GitHub Projects (beta API)
- **Code Scanning**: SARIF results, CodeQL alerts
- **Dependabot**: Security advisories, dependency updates

**Rate Limiting Strategy**:
```
Primary Rate Limit: 5000 requests/hour (authenticated)
Secondary Rate Limit: <100 requests/minute to same endpoint
Conditional Requests: Use ETag/If-None-Match for 304 responses
GraphQL API: 5000 points/hour (alternative to REST)
```

Sources: [README.md:1-1000]()

---

### GitLab Integration

**Official Server**: `@modelcontextprotocol/server-gitlab`
- **Language**: TypeScript  
- **Transport**: stdio, SSE
- **Authentication**: GitLab Personal Access Token or OAuth

**Unique Features**:
- **CI/CD Pipelines**: Trigger pipelines, view job logs, download artifacts
- **Merge Request Approvals**: Required approvers, approval rules
- **Wiki Pages**: Read/write project wikis
- **Snippets**: Code snippet management
- **Package Registry**: Access NPM, Maven, Docker registries
- **Kubernetes Integration**: Deploy to k8s clusters
- **Security Scanning**: SAST, DAST, container scanning results

**Server Configuration Pattern**:
```
MCP Server: gitlab-mr-mcp
Capabilities:
  - list_merge_requests(project_id, state, labels)
  - get_merge_request(project_id, mr_iid)
  - create_merge_request(project_id, source_branch, target_branch, title)
  - approve_merge_request(project_id, mr_iid)
  - merge_merge_request(project_id, mr_iid, should_remove_source_branch)
```

Sources: [README.md:1-1000]()

---

### Azure DevOps Integration

**Community Server**: `mcp-server-azure-devops`
- **Language**: TypeScript
- **Transport**: SSE (cloud-hosted)
- **Authentication**: Azure DevOps PAT

**Unique Features**:
- **Work Items**: Full CRUD for tasks, bugs, user stories (supports custom fields)
- **Test Plans**: Test case management, test runs
- **Artifacts Feed**: NuGet, npm, Maven package management
- **Build Pipelines**: YAML pipeline execution, build validation
- **Release Pipelines**: Multi-stage deployments, approvals
- **Boards**: Sprint planning, Kanban boards
- **Wiki**: Markdown-based documentation

**Azure DevOps URL Structure**:
```
Organization: https://dev.azure.com/{organization}
Project: https://dev.azure.com/{organization}/{project}
Repository: https://dev.azure.com/{organization}/{project}/_git/{repository}
Work Item: https://dev.azure.com/{organization}/{project}/_workitems/edit/{id}
```

Sources: [README.md:1-1000]()

---

### Local Git Server

**Official Server**: `@modelcontextprotocol/server-git`
- **Language**: Python
- **Transport**: stdio
- **Requirements**: Git CLI installed

**Core Operations**:
```python
# Conceptual tool signatures (not actual code)

Tool: git_log
Arguments:
  - repo_path: str
  - max_count: int = 100
  - since: datetime? 
  - author: str?
  - grep: str?  # commit message search
Returns:
  - commits: List[Commit]
    - sha: str
    - author: str
    - date: datetime
    - message: str
    - parents: List[str]

Tool: git_diff
Arguments:
  - repo_path: str
  - ref_a: str  # commit, branch, or tag
  - ref_b: str
  - path_filter: str?  # limit to specific files
Returns:
  - unified_diff: str
  - stats: DiffStats
    - files_changed: int
    - insertions: int
    - deletions: int

Tool: git_blame
Arguments:
  - repo_path: str
  - file_path: str
  - start_line: int?
  - end_line: int?
Returns:
  - blame_lines: List[BlameLine]
    - line_number: int
    - content: str
    - commit_sha: str
    - author: str
    - timestamp: datetime
```

**Performance Characteristics**:
- `git log`: O(n) where n = number of commits (fast with `--max-count`)
- `git diff`: O(m) where m = number of changed lines
- `git blame`: O(m) where m = file size (slow for large files)
- `git show`: O(1) per commit (uses Git's object database)

Sources: [README.md:1-1000]()

---

## Security Considerations

### Authentication & Authorization

```mermaid
graph TB
    subgraph "Token Management"
        EnvVars["Environment Variables<br/>GITHUB_TOKEN<br/>GITLAB_TOKEN<br/>AZURE_DEVOPS_PAT"]
        ConfigFile["Config Files<br/>~/.config/mcp/servers.json"]
        SecretStore["Secret Stores<br/>macOS Keychain<br/>Windows Credential Manager"]
    end
    
    subgraph "Permission Scopes"
        RepoRead["repo:read<br/>Read repository contents"]
        RepoWrite["repo:write<br/>Create branches, commits"]
        PRManage["pull_request:write<br/>Create/merge PRs"]
        IssueManage["issues:write<br/>Create/edit issues"]
        AdminAccess["admin:org<br/>Organization settings"]
    end
    
    subgraph "Security Best Practices"
        LeastPrivilege["Principle of Least Privilege<br/>Only grant required scopes"]
        TokenRotation["Regular Token Rotation<br/>Expire tokens after 90 days"]
        AuditLogs["Audit Logging<br/>Track all API calls"]
        RateLimit["Rate Limit Monitoring<br/>Prevent abuse"]
    end
    
    EnvVars --> RepoRead
    ConfigFile --> RepoWrite
    SecretStore --> PRManage
    
    RepoRead --> LeastPrivilege
    RepoWrite --> TokenRotation
    PRManage --> AuditLogs
    IssueManage --> RateLimit
```

**Token Scope Guidelines**:

| Server Type | Minimum Scopes | Recommended Scopes | Administrative Scopes |
|-------------|----------------|-------------------|----------------------|
| **GitHub** | `repo:read`, `user:read` | `repo`, `workflow` | `admin:org`, `delete_repo` |
| **GitLab** | `read_api`, `read_repository` | `api`, `write_repository` | `admin_mode`, `sudo` |
| **Azure DevOps** | `Code (Read)`, `Work Items (Read)` | `Code (Full)`, `Build (Execute)` | `Project (Manage)` |
| **Local Git** | Filesystem read access | Filesystem read/write | N/A (no remote permissions) |

**Common Security Risks**:
1. **Token Exposure**: Tokens in logs, error messages, or client-side code
2. **Over-Privileged Access**: Using `admin` tokens when `read` would suffice
3. **Stale Tokens**: Never-rotated tokens remain valid indefinitely
4. **Insufficient Logging**: Cannot audit who accessed what repositories

Sources: [README.md:1-1000]()

---

## Implementation Patterns

### Error Handling

Version control servers must handle common failure modes:

**Network Errors**:
```
Connection Timeout → Retry with exponential backoff
HTTP 5xx → Retry up to 3 times
HTTP 429 (Rate Limited) → Wait for X-RateLimit-Reset header
DNS Resolution Failure → Check network connectivity
```

**API Errors**:
```
404 Not Found → Repository/resource doesn't exist or no access
401 Unauthorized → Invalid/expired token
403 Forbidden → Insufficient permissions for operation
422 Unprocessable Entity → Invalid request parameters
409 Conflict → Resource state conflict (e.g., PR already merged)
```

**Git Errors**:
```
fatal: not a git repository → Invalid repository path
fatal: ambiguous argument → Invalid ref/branch name
fatal: bad object → Corrupted Git database
error: Your local changes would be overwritten → Uncommitted changes
```

Sources: [README.md:1-1000]()

---

### Caching Strategy

```mermaid
graph LR
    subgraph "Cache Layers"
        L1["L1: In-Memory Cache<br/>TTL: 60 seconds<br/>Size: 100 MB"]
        L2["L2: Filesystem Cache<br/>TTL: 1 hour<br/>Size: 1 GB"]
        L3["L3: Persistent Store<br/>TTL: 24 hours<br/>SQLite/Redis"]
    end
    
    subgraph "Cacheable Data"
        RepoMetadata["Repository Metadata<br/>name, description, stars"]
        FileContents["File Contents<br/>by commit SHA"]
        CommitHistory["Commit History<br/>log, tree"]
        DiffCache["Computed Diffs<br/>expensive operations"]
    end
    
    subgraph "Cache Invalidation"
        WebhookInvalidate["Webhook Events<br/>push, PR merge"]
        TTLExpiry["Time-based Expiry<br/>different per data type"]
        ManualInvalidate["Manual Purge<br/>user-triggered"]
    end
    
    L1 --> L2
    L2 --> L3
    
    RepoMetadata --> L1
    FileContents --> L2
    CommitHistory --> L2
    DiffCache --> L3
    
    WebhookInvalidate --> RepoMetadata
    TTLExpiry --> FileContents
    ManualInvalidate --> DiffCache
```

**Cache Key Strategies**:
- **Content-Addressable**: Use commit SHA for immutable data (files, commits)
- **Composite Keys**: `{platform}:{org}:{repo}:{ref}:{path}` for file reads
- **Invalidation Tags**: Tag cached entries by repository to bulk-invalidate on updates

Sources: [README.md:1-1000]()

---

## Common Workflows

### AI-Assisted Code Review Workflow

```mermaid
sequenceDiagram
    participant AI as AI Model
    participant MCP as GitHub MCP Server
    participant API as GitHub API
    participant Repo as Repository
    
    AI->>MCP: list_pull_requests(state="open")
    MCP->>API: GET /repos/{owner}/{repo}/pulls
    API-->>MCP: [{pr_number: 123, ...}]
    MCP-->>AI: Pull requests with metadata
    
    AI->>MCP: get_pull_request(pr_number=123)
    MCP->>API: GET /repos/{owner}/{repo}/pulls/123
    API-->>MCP: PR details + files changed
    MCP-->>AI: Full PR context
    
    AI->>MCP: get_pr_diff(pr_number=123)
    MCP->>API: GET /repos/{owner}/{repo}/pulls/123/files
    API-->>MCP: Unified diff for each file
    MCP-->>AI: Consolidated diff
    
    Note over AI: AI analyzes code changes<br/>Identifies issues, suggests improvements
    
    AI->>MCP: add_review_comment(pr_number=123,<br/>path="src/main.py",<br/>line=42,<br/>body="Consider null check here")
    MCP->>API: POST /repos/{owner}/{repo}/pulls/123/comments
    API-->>Repo: Comment added to PR
    API-->>MCP: comment_id=789
    MCP-->>AI: Comment posted successfully
    
    AI->>MCP: request_review(pr_number=123,<br/>reviewers=["senior-dev"])
    MCP->>API: POST /repos/{owner}/{repo}/pulls/123/requested_reviewers
    API-->>MCP: Review requested
    MCP-->>AI: Human review requested
```

Sources: [README.md:1-1000]()

---

### Repository Analysis Workflow

```mermaid
sequenceDiagram
    participant AI as AI Model
    participant MCP as git-ingest MCP Server
    participant Git as Local Git
    participant Analysis as Analysis Engine
    
    AI->>MCP: clone_and_analyze(repo_url="https://github.com/org/repo")
    MCP->>Git: git clone --depth=1 {repo_url}
    Git-->>MCP: Repository cloned to /tmp/repo
    
    MCP->>Analysis: extract_structure(/tmp/repo)
    Analysis->>Analysis: Walk directory tree<br/>Parse source files<br/>Build symbol table
    Analysis-->>MCP: {files: [], symbols: [], dependencies: []}
    
    MCP->>Analysis: compute_metrics(/tmp/repo)
    Analysis->>Analysis: Count lines of code<br/>Cyclomatic complexity<br/>Dependency depth
    Analysis-->>MCP: {loc: 5000, complexity: {...}}
    
    MCP-->>AI: Repository analysis complete
    
    AI->>MCP: search_code(query="function authenticate")
    MCP->>Analysis: semantic_search("function authenticate")
    Analysis->>Analysis: Query vector embeddings<br/>Rank results by relevance
    Analysis-->>MCP: [{file: "auth.py", line: 42, ...}]
    MCP-->>AI: Search results with context
    
    AI->>MCP: get_call_hierarchy(symbol="authenticate")
    MCP->>Analysis: build_call_graph("authenticate")
    Analysis-->>MCP: {callers: [...], callees: [...]}
    MCP-->>AI: Call hierarchy graph
```

Sources: [README.md:1-1000]()

---

## Integration with Other MCP Servers

Version control servers are frequently used in conjunction with other server types to enable complex workflows:

```mermaid
graph TB
    subgraph "Developer Workflow"
        GitServer["Version Control Server<br/>Get code, track changes"]
        LinterServer["Code Analysis Server<br/>Run linters, security scans"]
        BuildServer["CI/CD Server<br/>Trigger builds, deploy"]
        NotifyServer["Communication Server<br/>Slack notifications"]
    end
    
    subgraph "Example Flow: PR Creation"
        Step1["1. Read files from repository"]
        Step2["2. Make code modifications"]
        Step3["3. Run static analysis"]
        Step4["4. Create pull request"]
        Step5["5. Trigger CI pipeline"]
        Step6["6. Notify team in Slack"]
    end
    
    GitServer --> Step1
    Step1 --> Step2
    Step2 --> LinterServer
    LinterServer --> Step3
    Step3 --> GitServer
    GitServer --> Step4
    Step4 --> BuildServer
    BuildServer --> Step5
    Step5 --> NotifyServer
    NotifyServer --> Step6
```

**Common Combinations**:
- **Git + Filesystem**: Read local files, commit to repository
- **Git + Code Execution**: Run tests on checked-out code
- **GitHub + CI/CD**: Create PR → trigger build → merge if green
- **Git + Database**: Export data → commit to repo → track schema changes
- **GitLab + Kubernetes**: Deploy application → update manifest → commit

Sources: [README.md:1-1000]()

---

## Performance Optimization

### Repository Cloning Optimization

**Shallow Clones**:
```bash
# Full clone: Downloads entire history
git clone https://github.com/org/repo.git
# 1.2 GB, 50,000 commits

# Shallow clone: Only recent history
git clone --depth=1 https://github.com/org/repo.git
# 25 MB, 1 commit

# Shallow clone with limited branches
git clone --depth=1 --single-branch --branch=main https://github.com/org/repo.git
# 15 MB, 1 commit on main
```

**Partial Clone (Git 2.19+)**:
```bash
# Blobless clone: Download commits and trees, but not blobs
git clone --filter=blob:none https://github.com/org/repo.git
# 100 MB, all commits/trees, blobs fetched on-demand

# Treeless clone: Only commit metadata
git clone --filter=tree:0 https://github.com/org/repo.git
# 10 MB, trees and blobs fetched on-demand
```

### API Request Batching

**Naive Approach** (100 API calls):
```
For each of 100 files in PR:
  GET /repos/{owner}/{repo}/contents/{file}?ref={sha}
```

**Optimized Approach** (1 API call):
```
GET /repos/{owner}/{repo}/pulls/{pr_number}/files
Returns all files with diffs in single response
```

**GraphQL Optimization** (1 API call):
```graphql
query {
  repository(owner: "org", name: "repo") {
    pullRequest(number: 123) {
      files(first: 100) {
        nodes {
          path
          additions
          deletions
          changes
        }
      }
      commits(last: 1) {
        nodes {
          commit {
            tree {
              entries {
                name
                type
                object {
                  ... on Blob { text }
                }
              }
            }
          }
        }
      }
    }
  }
}
```

Sources: [README.md:1-1000]()

---

## Troubleshooting

### Common Issues

| Issue | Symptom | Resolution |
|-------|---------|------------|
| **Token expired** | `401 Unauthorized` | Regenerate token, update environment variable |
| **Rate limit exceeded** | `429 Too Many Requests` | Wait for reset time (check `X-RateLimit-Reset` header) or use secondary token |
| **Repository not found** | `404 Not Found` | Verify repository exists, token has access, correct org/repo name |
| **Merge conflict** | `409 Conflict` | Cannot auto-merge, requires manual resolution |
| **Large file** | Slow downloads, timeout | Use `--filter=blob:none` or stream large files |
| **Detached HEAD** | Git operations fail | Checkout a branch: `git checkout main` |
| **Corrupted Git database** | `fatal: bad object` | Run `git fsck --full`, may need to re-clone |

### Debug Logging

Most servers support verbose logging via environment variables:

```bash
# GitHub MCP Server
DEBUG=modelcontextprotocol:* node server.js

# GitLab MCP Server  
LOG_LEVEL=debug node server.js

# Local Git Server
PYTHONLOGGING=debug python server.py
```

**Useful Log Patterns**:
- API request/response logging (sanitize tokens!)
- Git command execution with stdout/stderr
- Cache hit/miss rates
- Rate limit consumption tracking

Sources: [README.md:1-1000]()

---

