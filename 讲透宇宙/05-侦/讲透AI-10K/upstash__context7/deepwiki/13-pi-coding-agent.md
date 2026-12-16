<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 13 Pi Coding Agent · fetched 2026-11-19 -->

# Pi Coding Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/pi/CHANGELOG.md](packages/pi/CHANGELOG.md)
- [packages/pi/package.json](packages/pi/package.json)

</details>



This page details the official `@upstash/context7-pi` extension, which integrates Context7 with the Pi coding agent. It enables Pi to access up-to-date documentation for various libraries and frameworks by registering native tools and skills. This is a parent page, providing a high-level overview. For detailed information on installation, authentication, and specific tools, please refer to the child pages.

The `@upstash/context7-pi` package [packages/pi/package.json:1-7]() provides the necessary components for the Pi coding agent to leverage Context7's documentation capabilities. This includes registering the `resolve-library-id` and `query-docs` tools, shipping the `context7-docs` skill, and exposing a `/c7-docs` slash command [packages/pi/CHANGELOG.md:19](). The integration ensures that the wire format, error messages, and tool descriptions are consistent with `@upstash/context7-mcp`, providing a uniform experience for LLMs [packages/pi/CHANGELOG.md:19]().

## Installation and Authentication

The `@upstash/context7-pi` extension can be easily installed into the Pi coding agent using the `pi install npm:@upstash/context7-pi` command [packages/pi/CHANGELOG.md:19](). Once installed, it operates with IP-based rate limits by default. For users requiring higher quotas, authentication via a `CONTEXT7_API_KEY` is supported by setting it as an environment variable [packages/pi/CHANGELOG.md:19]().

For details on how to install the extension and configure your API key, see [Installation and Authentication](#13.1).

Sources:
- [packages/pi/CHANGELOG.md:19]()

## Tools and Commands

The `@upstash/context7-pi` extension registers two core tools with the Pi coding agent: `resolve-library-id` and `query-docs` [packages/pi/CHANGELOG.md:19](). These tools enable the agent to first identify the correct Context7 library ID for a given package or product and then retrieve relevant documentation. Additionally, a `context7-docs` skill is provided to guide the agent on when to use these tools [packages/pi/CHANGELOG.md:19](), and a `/c7-docs` slash command offers a manual way to initiate documentation lookups [packages/pi/CHANGELOG.md:19]().

### Pi Agent Tool Integration

The `context7` extension function registers the `resolve-library-id` and `query-docs` tools with the Pi agent's `ExtensionAPI`.

#### Diagram: Pi Agent Tool Registration
```mermaid
graph TD
    subgraph "Pi Coding Agent"
        PiExtensionAPI["pi: ExtensionAPI"]
        PiRegisterTool["pi.registerTool()"]
    end

    subgraph "@upstash/context7-pi"
        Context7Extension["context7(pi: ExtensionAPI)"]
        ResolveLibraryIdTool["resolve-library-id Tool"]
        QueryDocsTool["query-docs Tool"]
    end

    Context7Extension --> PiRegisterTool
    PiRegisterTool --> ResolveLibraryIdTool
    PiRegisterTool --> QueryDocsTool
    ResolveLibraryIdTool --> "resolve-library-id"
    QueryDocsTool --> "query-docs"
```
Sources:
- [packages/pi/CHANGELOG.md:19]()

#### Diagram: Context7 API Interaction Flow
```mermaid
graph TD
    User["User Query (e.g., 'how to configure caching in Next.js 16?')"] --> PiAgent["Pi Coding Agent"]

    subgraph "Pi Internal Logic"
        PiAgent -- "Needs documentation" --> Context7DocsSkill["context7-docs Skill"]
        Context7DocsSkill -- "Call resolve-library-id" --> ResolveLibraryIdTool["resolve-library-id Tool"]
        ResolveLibraryIdTool -- "fetch(/v2/libs/search)" --> Context7API["Context7 API (context7.com)"]
        Context7API -- "Returns SearchResponse" --> ResolveLibraryIdTool
        ResolveLibraryIdTool -- "Returns Library ID (e.g. /vercel/next.js)" --> Context7DocsSkill
        Context7DocsSkill -- "Call query-docs" --> QueryDocsTool["query-docs Tool"]
        QueryDocsTool -- "fetch(/v2/context)" --> Context7API
        Context7API -- "Returns documentation text" --> QueryDocsTool
        QueryDocsTool -- "Returns documentation" --> PiAgent
    end

    PiAgent -- "Presents documentation and answer" --> User
```
Sources:
- [packages/pi/CHANGELOG.md:19]()
- [packages/pi/CHANGELOG.md:13]()
- [packages/pi/CHANGELOG.md:7]()

For a detailed explanation of each tool, the `context7-docs` skill, and the `/c7-docs` slash command, see [Tools and Commands](#13.2).

Sources:
- [packages/pi/CHANGELOG.md:19]()

---

