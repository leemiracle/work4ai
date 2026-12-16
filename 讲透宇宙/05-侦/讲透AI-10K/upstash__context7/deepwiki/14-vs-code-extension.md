<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 14 VS Code Extension · fetched 2026-11-19 -->

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/clients/vscode.mdx](docs/clients/vscode.mdx)

</details>



The Context7 VS Code extension integrates the Context7 Model Context Protocol (MCP) server directly into VS Code's built-in MCP support for AI features like Copilot Chat. This allows AI assistants to access up-to-date library documentation, enhancing their ability to provide accurate and relevant code suggestions and answers by bypassing outdated training data [docs/clients/vscode.mdx:6-8]().

This page provides a high-level overview of the VS Code extension. For detailed instructions on installation, configuration, and usage, please refer to the child pages.

## Installation and Configuration

The Context7 VS Code extension registers the Context7 MCP server with VS Code, enabling seamless integration with Copilot Chat. The extension connects to the hosted Context7 server at `https://mcp.context7.com/mcp`, eliminating the need for a local server process or manual updates [docs/clients/vscode.mdx:8-8](). Users can install the extension from the Visual Studio Marketplace and configure an API key for higher rate limits and access to private repositories [docs/clients/vscode.mdx:10-17, docs/clients/vscode.mdx:22-25]().

For detailed installation steps, API key configuration via `settings.json`, and verification of server registration, see [Installation and Configuration](#14.1).

Sources: [docs/clients/vscode.mdx:10-17](), [docs/clients/vscode.mdx:22-47]()

## Usage with Copilot Chat

Once installed and configured, the Context7 extension allows you to leverage its documentation capabilities directly within VS Code's Copilot Chat. You can instruct Copilot Chat to use Context7 for documentation lookups by explicitly mentioning "use context7" in your prompts [docs/clients/vscode.mdx:50-58](). The extension exposes two primary tools to the VS Code environment: `resolve-library-id` and `query-docs` [docs/clients/vscode.mdx:71-76]().

For detailed examples on how to use Context7 with Copilot Chat, including specifying library IDs and configuring automatic usage via rules, see [Usage with Copilot Chat](#14.2).

Sources: [docs/clients/vscode.mdx:50-76]()

### VS Code Integration Architecture
The following diagram illustrates how the VS Code extension bridges the user's natural language intent in Copilot Chat to the specific code documentation tools provided by the MCP server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'How do I use Next.js 15 middleware? use context7'"]
        CopilotAgent["Copilot Chat Agent"]
    end

    subgraph "Code Entity Space (VS Code Extension)"
        VSCExt["Context7 VS Code Extension"]
        MCPReg["MCP Server Registration"]
        
        subgraph "Exported MCP Tools"
            RLI["resolve-library-id"]
            QD["query-docs"]
        end
    end

    subgraph "Remote Context7 Infrastructure"
        HostedServer["https://mcp.context7.com/mcp"]
        C7API["Context7 API /v2/context"]
    end

    UserPrompt --> CopilotAgent
    CopilotAgent -->|Invokes| RLI
    CopilotAgent -->|Invokes| QD
    RLI -.->|Internal Registration| VSCExt
    QD -.->|Internal Registration| VSCExt
    VSCExt -->|Remote Transport| HostedServer
    HostedServer --> C7API
```
Sources: [docs/clients/vscode.mdx:6-9](), [docs/clients/vscode.mdx:71-76]()

### Component Interaction Diagram
This diagram shows the relationship between the VS Code environment and the hosted Context7 services.

```mermaid
graph TD
    subgraph "VS Code Environment"
        VSC[("VS Code IDE")] -->|"Registers MCP Server"| VSC_EXT("Context7 VS Code Extension")
        VSC_EXT -->|"Exposes"| MCP_TOOLS("MCP Tools")
        COPILOT_CHAT("Copilot Chat") -->|"Calls Tools"| MCP_TOOLS
    end

    subgraph "Context7 Cloud"
        VSC_EXT -->|"HTTPS Connection"| CONTEXT7_MCP_SERVER["Hosted MCP Server"]
        CONTEXT7_MCP_SERVER -->|"Queries"| DOC_REPO[("Documentation Index")]
    end

    subgraph "User Configuration"
        SETTINGS["settings.json"] -->|"context7.apiKey"| VSC_EXT
    end
```
Sources: [docs/clients/vscode.mdx:6-8](), [docs/clients/vscode.mdx:31-37](), [docs/clients/vscode.mdx:71-76]()

---

