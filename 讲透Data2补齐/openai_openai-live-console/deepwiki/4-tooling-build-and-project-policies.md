<!-- source: DeepWiki mcp.deepwiki.com · repo openai/openai-live-console · page 4 Tooling, Build, and Project Policies · fetched 2026-11-22 -->

# Tooling, Build, and Project Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)

</details>



This page provides an overview of the build systems, development tooling, diagnostic utilities, and project contribution policies governing the `openai-live-console` repository. 

As a local-only voice application handling sensitive API credentials, the project enforces strict configuration rules, dependency constraints, and validation checks. For detailed deep dives into specific sub-topics, refer to the following child pages:
- [Build and Dev Tooling](#4.1)
- [Diagnostics: npm run doctor](#4.2)
- [Contributing, Security, and Licensing](#4.3)

---

## 4.1. Build and Dev Tooling

The development and production workflows rely on a modern JavaScript/TypeScript stack anchored by Vite, TypeScript, and Node.js. Node is pinned via `engines` in `package.json:7-9` to enforce compatibility (Node `>=24.15.0 <25`), ensuring stable execution of native modules and built-in environment file parsing (`--env-file-if-exists`).

Key tooling components include:
- **Build & Bundling**: Vite compiles the React frontend (`client/`) while the Node backend executes directly via TypeScript or runtime compilation (`package.json:10-19`).
- **Type Safety**: Enforced across the codebase via `tsconfig.json` compiler options and checked via `npm run typecheck` [package.json:14].
- **Formatting**: Prettier ensures consistent code formatting (`.prettierrc`, `package.json:17-18`).
- **Dependencies**: Managed via `package.json` and `package-lock.json`, with automated updates tracked via Dependabot.

For detailed information on Vite dev-server wiring, middleware configurations, TypeScript compiler flags, and `.gitignore` conventions, see [Build and Dev Tooling](#4.1).

Sources: `package.json:1-39`

### Diagram: Build and Dev Workflow Architecture

```mermaid
graph TD
    sub5[""DeveloperInput""] -->|"npm run dev"| sub6[""ViteDevServer""]
    sub6 -->|"middleware"| sub7[""NodeServer""]
    sub5 -->|"npm run check"| sub8[""PrettierCheck""]
    sub8 -->|"typecheck"| sub9[""TypeScriptCompiler""]
    sub9 -->|"build"| sub10[""ViteProductionBuild""]
    
    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: `package.json:10-19`

---

## 4.2. Diagnostics: `npm run doctor`

To verify environment readiness without incurring accidental API usage, connection charges, or audio device allocations, the repository provides a diagnostic script executed via `npm run doctor` [package.json:16]. 

The diagnostic utility (`scripts/doctor.ts`) performs static and network-level sanity checks:
- Verifies that required environment variables (such as `OPENAI_API_KEY`) are present and syntactically valid [package.json:16].
- Inspects model metadata and connectivity against OpenAI endpoints without initializing WebRTC audio streams or generating billed model inference completions.
- Provides actionable error codes and diagnostics if configuration parameters are missing or network restrictions block outbound HTTPS requests.

For a full breakdown of check routines, failure interpretation, and execution logic, see [Diagnostics: npm run doctor](#4.2).

Sources: `package.json:16`

---

## 4.3. Contributing, Security, and Licensing

Contributions to `openai-live-console` must adhere to strict operational constraints designed to protect user security and prevent unintended billing or remote exposure [CONTRIBUTING.md:24]. 

Core project policies include:
- **Hard Constraints**: The application must remain local-only. Prohibited changes include public hosting, arbitrary shell execution (`exec`), automatic reconnection logic that could cause retry storms, and hidden billable retries [CONTRIBUTING.md:24].
- **Workflow**: Contributors are required to run `npm ci`, `npm run dev`, and `npm run check` before submitting pull requests [CONTRIBUTING.md:6-9]. Code changes must be accompanied by manual verification steps using fictional product prompts [CONTRIBUTING.md:26-38].
- **Security & Licensing**: Security vulnerabilities must be reported privately rather than via public issues [CONTRIBUTING.md:43]. The repository is licensed under the MIT License (`package.json:5`), accompanied by third-party dependency notices.

For comprehensive guidelines on pull request workflows, manual verification matrices, and security reporting policies, see [Contributing, Security, and Licensing](#4.3).

Sources: `CONTRIBUTING.md:1-44`, `package.json:5`

### Diagram: Policy and Contribution Verification Pipeline

```mermaid
graph TD
    sub11[""ContributorWorkflow""] -->|"npm ci"| sub12[""DependencyInstall""]
    sub12 -->|"npm run check"| sub13[""FormatAndTypeCheck""]
    sub13 -->|"npm run doctor"| sub14[""EnvironmentDiagnostics""]
    sub14 -->|"manual verification"| sub15[""FictionalCatalogPrompt""]
    sub15 -->|"PR submission"| sub16[""SecurityPolicyReview""]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: `CONTRIBUTING.md:1-12`, `package.json:10-19`

---

