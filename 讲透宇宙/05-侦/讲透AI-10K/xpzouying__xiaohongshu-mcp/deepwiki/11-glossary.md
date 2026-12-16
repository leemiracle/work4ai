<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DONATIONS.md](DONATIONS.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [donate/DONATIONS2025.md](donate/DONATIONS2025.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [mcp_server.go](mcp_server.go)
- [service.go](service.go)
- [xiaohongshu/comment_feed.go](xiaohongshu/comment_feed.go)
- [xiaohongshu/feed_detail.go](xiaohongshu/feed_detail.go)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for understanding the `xiaohongshu-mcp` project.

## Core Concepts & MCP Protocol

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol. A protocol that allows AI models to access external tools and data. | [go.mod:10-10]() |
| **Tool** | A function registered with the MCP server that an AI client can invoke. | [mcp_server.go:157-165]() |
| **MCP Server** | The backend process that implements the MCP protocol and exposes Xiaohongshu operations as tools. | [mcp_server.go:104-120]() |
| **ToolAnnotations** | Metadata for tools, such as `ReadOnlyHint` (for search/list) or `DestructiveHint` (for deleting). | [mcp_server.go:161-164]() |
| **Panic Recovery** | A wrapper used to catch runtime panics in tool handlers to prevent the entire server from crashing. | [mcp_server.go:122-152]() |

**Sources:** [mcp_server.go:10-152](), [go.mod:10-10]()

## Xiaohongshu (XHS) Platform Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Feed** | A "Note" or post on the platform. Can be image-based or video-based. | [service.go:85-85]() |
| **FeedID** | The unique identifier for a specific note. | [mcp_server.go:58-58]() |
| **xsec_token** | A security token required by Xiaohongshu's web interface for detail retrieval and interactions. | [mcp_server.go:59-59]() |
| **Interactions** | User engagement metrics: likes, favorites, shares, and comments. | [service.go:92-92]() |
| **Stagnation** | A state during comment loading where the page scroll no longer yields new data. | [xiaohongshu/feed_detail.go:23-23]() |

### Code Entity Mapping: Platform Concepts
The following diagram bridges the natural language platform concepts to the specific Go structs and functions used to manage them.

**Platform Concept to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Post/Note"]
        B["User Profile"]
        C["Security Token"]
        D["Comments"]
    end

    subgraph "Code Entity Space"
        A --> E["xiaohongshu.Feed (struct)"]
        B --> F["xiaohongshu.UserBasicInfo (struct)"]
        C --> G["xsecToken (string field)"]
        D --> H["xiaohongshu.CommentLoadConfig (struct)"]
        
        E -.-> I["xiaohongshu/feed_detail.go"]
        F -.-> J["xiaohongshu/user_profile.go"]
        H -.-> K["xiaohongshu/comment_feed.go"]
    end
```
**Sources:** [service.go:83-94](), [mcp_server.go:56-71](), [xiaohongshu/feed_detail.go:49-63]()

## Browser Automation Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Rod** | The underlying Go library used for DevTools Protocol automation. | [go.mod:8-8]() |
| **Stealth** | A plugin for Rod used to prevent browser fingerprinting and bot detection. | [go.mod:28-28]() |
| **Headless** | Running the browser without a visible GUI window. | [service.go:105-105]() |
| **DOM Stable** | A state where the Document Object Model is no longer changing, indicating the page has finished loading. | [xiaohongshu/feed_detail.go:91-91]() |
| **Action** | A pattern where complex browser interactions are encapsulated into a struct (e.g., `LoginAction`). | [service.go:111-111]() |

**Sources:** [go.mod:8-28](), [xiaohongshu/feed_detail.go:90-92](), [service.go:105-111]()

## Go Architecture Patterns

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AppServer** | The main application container that holds references to services and handles MCP/HTTP routing. | [mcp_server.go:104-104]() |
| **XiaohongshuService** | The high-level orchestration layer that validates inputs and manages browser lifecycles. | [service.go:21-22]() |
| **withPanicRecovery** | A Higher-Order Function (HOF) used to wrap MCP tool handlers with error handling. | [mcp_server.go:122-125]() |
| **respondSuccess** | A helper function used in the Gin HTTP API to standardize JSON responses. | [service.go:231-238]() |

### System Data Flow: Request to Browser
This diagram illustrates how a natural language request from an AI client flows through the system architecture into code entities.

**Request Flow: MCP to Browser Action**
```mermaid
graph LR
    subgraph "External Interface"
        Input["AI Client Request"]
    end

    subgraph "MCP Layer (mcp_server.go)"
        Handler["withPanicRecovery()"]
        Args["PublishContentArgs (struct)"]
    end

    subgraph "Service Layer (service.go)"
        Svc["XiaohongshuService.PublishContent()"]
        Val["xhsutil.CalcTitleLength()"]
    end

    subgraph "Automation Layer (xiaohongshu/)"
        Action["NewPublishImageAction()"]
        Page["rod.Page"]
    end

    Input --> Args
    Args --> Handler
    Handler --> Svc
    Svc --> Val
    Val --> Action
    Action --> Page
```
**Sources:** [mcp_server.go:19-28](), [mcp_server.go:122-152](), [service.go:175-239](), [xiaohongshu/publish_image.go]()

## CI/CD and Project Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CGO_ENABLED=0** | Environment variable used during build to ensure the binary is statically linked (no C dependencies). | [README.md:1-10]() |
| **cookies.json** | The local file where authenticated session data is stored after a successful login. | [service.go:98-101]() |
| **QR Login** | The process of generating a Xiaohongshu login QR code for the user to scan via the mobile app. | [service.go:127-145]() |
| **Donations** | The project's practice of donating all sponsorship funds to charity. | [DONATIONS.md:1-12]() |

**Sources:** [service.go:98-145](), [DONATIONS.md:1-12](), [README.md:1-10]()