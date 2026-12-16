<!-- source: DeepWiki mcp.deepwiki.com · repo github/copilot-cli · page 4 GitHub Integration · fetched 2026-11-19 -->

# GitHub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)

</details>



This page outlines how GitHub Copilot CLI connects its terminal-native assistant experience to GitHub services and organization-level access controls. The README describes natural-language access to repositories, issues, and pull requests, authentication with a GitHub account, and a built-in GitHub MCP server. [README.md:5-5]()

**Scope**: This is a parent page. For details, see [Authentication Methods](#4.1), [GitHub MCP Server & Tools](#4.2), and [Organization & Enterprise Policies](#4.3).

Sources: [README.md:5-5](), [README.md:14-20]()

---

## Integration Architecture

At a high level, users interact with Copilot CLI in the terminal; authentication connects that experience to a GitHub account, and the built-in GitHub MCP server provides GitHub workflow capabilities. The README identifies repositories, issues, and pull requests as examples, but this page does not specify individual API calls or tool implementations. [README.md:14-20]()

### System Interaction: User Requests and GitHub Access

```mermaid
flowchart LR
    User["User request in natural language"] --> CopilotCLI["GitHub Copilot CLI"]
    CopilotCLI --> Auth["GitHub account authentication"]
    CopilotCLI --> MCP["Built-in GitHub MCP server"]
    MCP --> Resources["Repositories, issues, and pull requests"]
```

Sources: [README.md:14-20]()

### System Interaction: Authentication and CLI Entry Points

The documented entry points connect the `copilot` command to GitHub authentication: an unauthenticated user is prompted to use `/login`, while a fine-grained PAT can be supplied through `GH_TOKEN` or `GITHUB_TOKEN`. [README.md:99-117]()

```mermaid
flowchart LR
    User["User"] --> Copilot["copilot"]
    Copilot --> Login["/login"]
    Login --> Account["GitHub account"]
    Token["GH_TOKEN or GITHUB_TOKEN"] --> Copilot
    PAT["Fine-grained PAT with Copilot Requests permission"] --> Token
```

Sources: [README.md:99-117]()

---

## 4.1 Authentication Methods

The README describes an interactive `/login` flow for users who are not logged in and an alternative using a fine-grained PAT with the **Copilot Requests** permission. It specifies `GH_TOKEN` or `GITHUB_TOKEN` as the environment variables for the PAT, in that order of precedence. [README.md:105-117]()

For details, see [Authentication Methods](#4.1).

Sources: [README.md:105-117]()

---

## 4.2 GitHub MCP Server & Tools

GitHub Copilot CLI includes GitHub’s MCP server by default. The README presents this integration as a way to work with repositories, issues, and pull requests using natural language; it does not enumerate the server’s individual tools here. [README.md:14-19]()

For details, see [GitHub MCP Server & Tools](#4.2).

Sources: [README.md:14-19]()

---

## 4.3 Organization & Enterprise Policies

An active Copilot subscription is a prerequisite. Users whose access comes through an organization or enterprise cannot use Copilot CLI if an organization owner or enterprise administrator has disabled it in the relevant settings. [README.md:32-38]()

For details, see [Organization & Enterprise Policies](#4.3).

Sources: [README.md:32-38]()

---

