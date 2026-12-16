<!-- source: DeepWiki mcp.deepwiki.com · repo liyupi/ai-guide · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/sidebars/ai.ts](.vuepress/sidebars/ai.ts)
- [AI/README.md](AI/README.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-CODE](LICENSE-CODE)
- [README.md](README.md)

</details>



This page defines codebase-specific terminology, technical jargon, and domain concepts utilized within the `ai-guide` repository. It serves as a comprehensive reference for developers, maintainers, and content contributors to ensure consistency across the technical architecture, VuePress configuration, and the AI knowledge base.

---

## 1. Core Project Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Vibe Coding** | A coding philosophy emphasizing rapid prototyping and "vibing" with AI models to generate functional products without deep manual coding. | [README.md:33-40]() |
| **AI Guide (鱼皮的 AI 指南)** | The primary structured knowledge base containing core AI concepts, tools, and programming techniques. | [.vuepress/sidebars/ai.ts:5-14]() |
| **OpenClaw** | An open-source AI agent project featured in the tutorial ecosystem for building automated workflows. | [AI/README.md:1-58]() |
| **Industry News (AI 行业资讯)** | A temporal archive of AI developments organized by year and month. | [.vuepress/sidebars/ai.ts:46-55]() |
| **去AI味 (Removing AI-generated Tone)** | Practical copywriting and prompt engineering techniques used to make AI-generated text sound natural and human-like. | [README.md:102-102]() |

Sources: [README.md:33-40](), [.vuepress/sidebars/ai.ts:5-14](), [AI/README.md:1-58](), [.vuepress/sidebars/ai.ts:46-55](), [README.md:102-102]()

---

## 2. VuePress Technical Vocabulary

These terms refer to specific components, layout files, and configuration modules within the VuePress-based static site generator.

### Navigation and Sidebar Configuration
*   **`sidebars/ai.ts`**: The TypeScript configuration file that defines the hierarchical navigation tree and collapsible sections for the general AI knowledge base. [.vuepress/sidebars/ai.ts:1-14]()
*   **`extraSideBar.ts`**: A custom data structure and configuration script used to inject community-focused widgets (QR codes, WeChat groups, resource downloads) into the sidebar UI. [.vuepress/sidebars/ai.ts:1-171]()
*   **`defineConfig`**: The wrapper function used to define site-wide configurations including metadata, head tags, and plugins. [README.md:1-140]()

### TOC (Table of Contents) Components
The system uses a custom sidebar-based table of contents rather than default VuePress header lists:
*   **`PageSidebarToc`**: The main component responsible for rendering the table of contents for a specific page. [.vuepress/sidebars/ai.ts:1-171]()
*   **`PageSidebarTocLink`**: A functional component handling recursive rendering of header links and active states based on scroll position. [.vuepress/sidebars/ai.ts:1-171]()
*   **`toc-container-sidebar`**: The CSS class defining the right-hand sticky container for the table of contents. [.vuepress/sidebars/ai.ts:1-171]()

Sources: [.vuepress/sidebars/ai.ts:1-171](), [README.md:1-140]()

---

## 3. Automation and Deployment Terms

### Script-Based Content Management
The repository utilizes Node.js utility scripts to automate metadata synchronization and navigation generation across large volumes of Markdown files.
*   **`generate:sidebar`**: A command that triggers `generateSidebar.js` to scan the filesystem and update navigation structures. [README.md:1-140]()
*   **`generate:readme`**: A command that triggers `genReadme.js` to synchronize directory contents with local `README.md` files. [README.md:1-140]()
*   **`pre-docs:build`**: A lifecycle hook ensuring sidebar and README files are updated prior to production builds. [README.md:1-140]()

### Deployment Pipeline
*   **`coscmd`**: The Tencent Cloud CLI tool used to upload generated static assets to a Cloud Object Storage (COS) bucket. [AI/README.md:1-158]()
*   **`send-email.js`**: A utility script using `nodemailer` to notify administrators of deployment status. [AI/README.md:1-158]()

Sources: [README.md:1-140](), [AI/README.md:1-158]()

---

## 4. Domain Concepts (AI and Programming)

*   **GRPO (Group Relative Policy Optimization)**: An advanced reinforcement learning algorithm analyzed within DeepSeek technical documentation. [AI/README.md:29-36]()
*   **MoE (Mixture of Experts)**: A sparse neural network architecture utilized by modern frontier models like DeepSeek-V3 and Llama 4. [AI/README.md:135-135]()
*   **MCP (Model Context Protocol)**: An open standard protocol for connecting AI models securely to external data sources and developer tools. [AI/README.md:123-123](), [AI/README.md:161-161]()
*   **DeepSeek Harness**: Specialized tooling and integration wrappers designed to orchestrate DeepSeek models within coding environments. [AI/README.md:29-46]()
*   **Agent Skills**: Modular capabilities and tool definitions assigned to autonomous AI agents to execute specific tasks (e.g., file reading, web browsing, API calls). [AI/README.md:67-67]()

Sources: [AI/README.md:29-36](), [AI/README.md:135-135](), [AI/README.md:123-123](), [AI/README.md:161-161](), [AI/README.md:29-46](), [AI/README.md:67-67]()

---

## 5. Architectural Diagrams

### Content to Code Mapping
This diagram bridges conceptual knowledge base sections with their corresponding VuePress configuration and sidebar entities.

**Diagram: Knowledge Base Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (UI/Content)"
        A["Vibe Coding Tutorial"]
        B["AI Industry News"]
        C["DeepSeek Docs"]
        D["Community Widgets"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["/translations/ / vibe-coding /"]
        A2["generateSidebar.js (script)"]
        B1["/AI/AI行业资讯/"]
        B2["ai.ts (sidebar config)"]
        C1["/AI/关于DeepSeek/"]
        D1["extraSideBar.ts (config)"]
    end

    A --> A1
    A1 -.-> A2
    B --> B1
    B1 --> B2
    C --> C1
    D --> D1
```
Sources: [README.md:26-29](), [.vuepress/sidebars/ai.ts:46-55](), [AI/README.md:29-36]()

### Data Flow for Build and Deployment
This diagram maps the transition from local development commands to automated static site generation and deployment.

**Diagram: Build and Deployment Pipeline**
```mermaid
graph LR
    subgraph "Local Development"
        Dev["docs:dev"]
        Build["docs:build"]
        Gen["pre-docs:build"]
    end

    subgraph "Automation & Deployment"
        Workflow["GitHub Actions"]
        COS["coscmd upload"]
        Mail["send-email.js"]
    end

    Gen --> Build
    Build --> Workflow
    Workflow --> COS
    COS --> Mail
```
Sources: [README.md:1-140](), [AI/README.md:1-158]()