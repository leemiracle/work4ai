<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · page 8 Deployment and Operations · fetched 2026-11-13 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [deploy/README.md](deploy/README.md)
- [deploy/api-switch.sh](deploy/api-switch.sh)
- [deploy/deploy.sh](deploy/deploy.sh)

</details>



This page provides a high-level overview of how PixelRAG runs in production environments. It covers the self-hosted continuous deployment pipeline, containerization and release processes, and the integration of client-side agent plugins (`pixelbrowse` and `opencode`). 

As a PARENT page, this document outlines the high-level architecture and workflows. For comprehensive instructions and deep technical details, refer to the child pages:
- Continuous deployment and blue-green switching: See [Continuous Deployment](#8.1).
- Container images, CI pipelines, and release management: See [Containerization, CI and Releases](#8.2).
- Claude Code and OpenCode client plugins: See [Agent Plugins (pixelbrowse & opencode)](#8.3).

---

## Continuous Deployment

PixelRAG uses a self-hosted continuous deployment workflow designed to update production services on push to `main` while protecting heavy resources like the 216GB FAISS search index from accidental reloads [deploy/README.md:1-28](). 

The GitHub Actions workflow [.github/workflows/deploy.yml:1-49]() invokes `deploy/deploy.sh` [deploy/deploy.sh:1-63](), which inspects changed files to selectively execute tasks:
- Changes to `uv.lock` trigger `uv sync --extra all` [deploy/deploy.sh:38-45]().
- Changes to `web/agent-server.mjs` or related modules trigger a restart of `pixelrag-agent.service` [deploy/deploy.sh:47-53]().
- Changes under `serve/` are flagged for manual handling due to the multi-minute index reload penalty [deploy/deploy.sh:55-59]().

```mermaid
graph TD
    subgraph "GitHub Actions"
        A["Push to main"] --> B["workflow: .github/workflows/deploy.yml"]
    end

    subgraph "Production Host"
        B --> C["Self-hosted Runner"]
        C --> D["script: deploy/deploy.sh"]
        D --> E{"Check changed files"}
        E -- "uv.lock" --> F["uv sync --extra all"]
        E -- "web/agent-server.mjs" --> G["systemctl restart pixelrag-agent.service"]
        E -- "serve/**" --> H["Log NOTICE: manual restart needed"]
    end
```
Sources:
- `deploy/deploy.sh` [deploy/deploy.sh:1-63]()
- `.github/workflows/deploy.yml` [.github/workflows/deploy.yml:1-49]()
- `deploy/README.md` [deploy/README.md:1-28]()

For details on systemd service units, uptime monitoring, and the blue-green `api-switch.sh` script, see [Continuous Deployment](#8.1).

---

## Blue-Green Search API Architecture

To achieve zero downtime during model updates or index rollouts, the search API (`serve/`) runs behind an Nginx upstream configuration (`pixelrag-api-upstream.conf`) [deploy/README.md:29-51]() across two independent slots:
- **Blue slot**: Port `30001` running `pixelrag-api.service` [deploy/api-switch.sh:16-16]()
- **Green slot**: Port `30002` running `pixelrag-api-green.service` [deploy/api-switch.sh:17-17]()

The script `deploy/api-switch.sh` [deploy/api-switch.sh:1-63]() verifies health endpoints [deploy/api-switch.sh:27-29](), runs a smoke query against the candidate port [deploy/api-switch.sh:31-37](), updates the Nginx upstream configuration with a graceful reload [deploy/api-switch.sh:39-41](), and repoints the local chat agent [deploy/api-switch.sh:43-47]().

```mermaid
graph TD
    subgraph "Public Entry"
        A["Traffic: api.pixelrag.ai"] --> B["Nginx: pixelrag_api upstream"]
    end

    subgraph "SystemD Service Space"
        B -- "Port 30001" --> C["pixelrag-api.service (Blue)"]
        B -- "Port 30002" --> D["pixelrag-api-green.service (Green)"]
    end

    subgraph "Operation Space"
        E["script: deploy/api-switch.sh"] -- "Rewrites Upstream" --> B
        E -- "Restarts Agent" --> F["pixelrag-agent.service"]
    end
```
Sources:
- `deploy/README.md` [deploy/README.md:29-51]()
- `deploy/api-switch.sh` [deploy/api-switch.sh:1-63]()

For full details on upstream rewriting and ingress hooks, see [Continuous Deployment](#8.1).

---

## Containerization, CI, and Releases

In addition to bare-metal production setups, PixelRAG supports containerized execution via Docker and automated testing workflows via GitHub Actions [ci.yml, Dockerfile]. 

- **Containerization**: The project supplies Docker configurations to run `pixelrag serve` inside isolated containers.
- **Continuous Integration**: The `ci.yml` workflow runs test suites, linting via `ruff`, and pre-commit checks.
- **Release Management**: Automated publishing workflows handle release artifacts and packages.

For details on `Dockerfile`, `docker-compose.yml`, release scripts, and security policies, see [Containerization, CI and Releases](#8.2).

---

## Agent Plugins (`pixelbrowse` & `opencode`)

PixelRAG integrates with developer environments and AI coding assistants through specialized plugins:
- **`pixelbrowse`**: A Claude Code plugin that exposes visual browsing capabilities and a `/screenshot` command via `SKILL.md` [plugin/README.md, plugin/SKILL.md].
- **`opencode`**: An editor plugin (`plugin/opencode/index.js`) that facilitates visual retrieval interactions.

Both plugins invoke `pixelshot` directly to render web page tiles without requiring a heavy Model Context Protocol (MCP) server layer [plugin/README.md].

```mermaid
graph TD
    subgraph "Client Plugins"
        A["Claude Code: pixelbrowse plugin"] --> C["pixelshot Render CLI"]
        B["OpenCode plugin: index.js"] --> C["pixelshot Render CLI"]
    end

    subgraph "Rendering Core"
        C --> D["Headless Chrome / CDP"]
    end
```
Sources:
- `plugin/README.md`
- `plugin/SKILL.md`

For implementation details, plugin installation instructions, and command configurations, see [Agent Plugins (pixelbrowse & opencode)](#8.3).

---

