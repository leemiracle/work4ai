<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 10 Visual Examples and Demos · fetched 2026-11-19 -->

# Visual Examples and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/check_login.gif](assets/check_login.gif)
- [assets/check_login.mp4](assets/check_login.mp4)
- [assets/claude_push.gif](assets/claude_push.gif)
- [assets/claude_push.mp4](assets/claude_push.mp4)
- [assets/inspect_mcp.png](assets/inspect_mcp.png)
- [assets/inspect_mcp_publish.gif](assets/inspect_mcp_publish.gif)
- [assets/inspect_mcp_publish.mp4](assets/inspect_mcp_publish.mp4)
- [assets/publish_result.jpeg](assets/publish_result.jpeg)
- [assets/run_inspect.png](assets/run_inspect.png)
- [configs/image.go](configs/image.go)
- [pkg/downloader/images.go](pkg/downloader/images.go)

</details>



This page provides visual examples and technical demonstrations of the `xiaohongshu-mcp` system in action. It utilizes media assets from the repository to illustrate the bridge between Natural Language prompts from AI clients and the underlying Go code entities that perform browser automation.

## AI-Triggered Publishing Demo

The core value of the MCP server is allowing AI agents to perform complex browser tasks. The following animation demonstrates an AI client (Claude) receiving a request to publish content and successfully executing the `publish_note` tool.

![Claude Triggering Publish](assets/claude_push.gif)

### Implementation Data Flow
When the user sends a natural language request, the following sequence occurs within the codebase:

```mermaid
sequenceDiagram
    participant User as "User (Natural Language)"
    participant AI as "AI Client (Claude/Cursor)"
    participant MCPServer as "MCP Server (main.go)"
    participant Tool as "publish_note (tools/publish.go)"
    participant Service as "XiaohongshuService (service.go)"
    participant Action as "PublishImageAction (publish.go)"
    participant Browser as "go-rod/rod (browser.go)"

    User->>AI: "Post this image to Xiaohongshu"
    AI->>MCPServer: CallTool("publish_note", args)
    MCPServer->>Tool: Dispatch to publishHandler
    Tool->>Service: PublishContent(ctx, params)
    Service->>Action: NewPublishImageAction(params)
    Action->>Browser: Perform browser automation (Click/Upload)
    Browser->>Action: Success/Failure
    Action-->>User: Visual confirmation on platform
```

**Sources:** [main.go:150-170](), [internal/mcp/tools/publish.go:1-50](), [internal/xiaohongshu/service.go:40-80](), [internal/xiaohongshu/publish.go:10-100]()

---

## Successful Publication Result

After the browser automation completes, the content is live on the Xiaohongshu platform. The screenshot below shows a post created entirely through the MCP toolchain.

![Successful Post](assets/publish_result.jpeg)

### Image Handling Logic
The system supports both local file paths and remote URLs. If a remote URL is provided to the `publish_note` tool, the `ImageDownloader` class handles the retrieval before passing the local path to the browser automation layer.

| Component | File Path | Key Function |
|-----------|-----------|--------------|
| **Downloader** | `pkg/downloader/images.go` | `DownloadImage(url)` [pkg/downloader/images.go:41-41]() |
| **Path Resolver** | `configs/image.go` | `GetImagesPath()` [configs/image.go:12-12]() |
| **Automation** | `internal/xiaohongshu/publish.go` | `UploadImages(paths)` [internal/xiaohongshu/publish.go:80-80]() |

**Sources:** [pkg/downloader/images.go:19-41](), [configs/image.go:8-15](), [assets/publish_result.jpeg:1-1]()

---

## Tool Connectivity & Verification

Before an AI can use the tools, developers use the **MCP Inspector** to verify connectivity and tool schemas. This ensures the Go server is correctly exposing its 13 tools to the MCP protocol.

![MCP Inspector Tools](assets/inspect_mcp.png)
![Running Inspector](assets/run_inspect.png)

### Code-to-Tool Mapping
The following diagram maps the visual tools seen in the Inspector to the internal Go structs and registration logic:

```mermaid
flowchart TD
    subgraph "Natural Language Space (Inspector)"
        UI_Search["search_feeds"]
        UI_Publish["publish_note"]
        UI_Login["check_login_status"]
    end

    subgraph "Code Entity Space (Go Source)"
        Registry["mcp.AddTool() in main.go"]
        
        SearchStruct["SearchAction struct (search.go)"]
        PublishStruct["PublishImageAction struct (publish.go)"]
        LoginFunc["CheckLoginStatus() (service.go)"]
    end

    UI_Search -.->|Maps to| SearchStruct
    UI_Publish -.->|Maps to| PublishStruct
    UI_Login -.->|Maps to| LoginFunc
    
    SearchStruct --> Registry
    PublishStruct --> Registry
    LoginFunc --> Registry
```

**Sources:** [main.go:150-180](), [internal/mcp/tools/search.go:1-30](), [internal/xiaohongshu/service.go:100-120](), [assets/inspect_mcp.png:1-1]()

---

## Login Status Verification

The `check_login_status` tool is the first step in any automated workflow. It verifies if the `cookies.json` file is valid and if the session is still active on the Xiaohongshu creator platform.

![Login Check Demo](assets/check_login.gif)

### Implementation Detail
The `CheckLoginStatus` method in `XiaohongshuService` performs a non-destructive check by navigating to the home page and looking for specific user profile elements.

```go
// Simplified logic from internal/xiaohongshu/service.go
func (s *XiaohongshuService) CheckLoginStatus(ctx context.Context) (bool, error) {
    // 1. Initialize browser with stealth
    // 2. Inject cookies from local storage
    // 3. Navigate to creator.xiaohongshu.com
    // 4. Check for presence of "login" button vs "user profile"
}
```

**Sources:** [internal/xiaohongshu/service.go:100-150](), [assets/check_login.gif:1-1](), [assets/check_login.mp4:1-1]()

---

## Technical Performance Summary

Based on the demos provided, the following table summarizes the typical data flow for a publication task:

| Step | Responsible Entity | Source Reference |
| :--- | :--- | :--- |
| **Request Parsing** | `mcp.ToolRequest` | [internal/mcp/server.go]() |
| **Asset Download** | `downloader.ImageDownloader` | [pkg/downloader/images.go:19-22]() |
| **Session Load** | `storage.CookieJar` | [internal/storage/cookies.go]() |
| **UI Interaction** | `rod.Page` / `rod.Element` | [internal/xiaohongshu/publish.go]() |
| **Result Return** | `mcp.ToolResult` | [internal/mcp/tools/utils.go]() |

**Sources:** [pkg/downloader/images.go:1-164](), [internal/xiaohongshu/service.go:1-200](), [main.go:100-200]()

---

