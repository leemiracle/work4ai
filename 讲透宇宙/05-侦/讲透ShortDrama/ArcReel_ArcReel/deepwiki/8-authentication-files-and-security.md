<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 8 Authentication, Files, and Security · fetched 2026-11-12 -->

# Authentication, Files, and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/adr/0071-browser-native-request-credential-carrier.md
- docs/agents/project-migrations.md
- docs/security/threat-model.md
- server/auth.py
- server/error_handlers.py
- server/routers/end_frames.py
- server/routers/files.py
- server/routers/shot_uploads.py
- tests/integration/server/routers/test_files_router.py
- tests/integration/server/test_auth_enforcement.py
- tests/legacy_project_shapes.py
- tests/unit/server/test_auth.py
- website/docs/ops/deployment.md
- website/i18n/en/docusaurus-plugin-content-docs/current/ops/deployment.md

</details>



This page provides an overview of ArcReel's security posture, covering authentication mechanisms, API keys, credential handling, file serving safeguards, and the underlying threat model. As a self-hosted single-operator platform, ArcReel isolates operations through strict token validation, cryptographic password handling, secure file path confinement, and narrow public media endpoints.

For detailed technical documentation, refer to the child pages:
- [Authentication and API Keys](#8.1)
- [File Serving, Uploads, and Download Tokens](#8.2)

Sources: [server/auth.py:1-25](), [docs/security/threat-model.md:1-25]()

## Security Posture and Threat Model

ArcReel is designed as a single-operator administrative application [docs/security/threat-model.md:13-14](). The security model separates trusted administrative callers from unauthenticated clients while assuming a trusted deployment boundary (such as loopback or private network access). Key protective invariants include administrative authorization on protected endpoints, narrow public delivery for static media, path traversal confinement, and isolation of agent execution environments [docs/security/threat-model.md:88-95]().

**Security Architecture & Trust Boundaries**
```mermaid
graph TD
    subgraph "Client Tier"
        Browser["React SPA / Browser"]
        Client["Programmatic Client / MCP"]
    end
    subgraph "Gateway / Server Tier"
        FastAPI["FastAPI Server server/app.py"]
        Auth["Auth & JWT / server/auth.py"]
        PublicRouter["Public Media Router server/routers/files.py"]
        ProtectedRouter["Protected API Routers server/routers/"]
    end
    subgraph "Storage Tier"
        Files["Project Filesystem / projects/"]
        DB["SQLite / PostgreSQL DB .arcreel.db"]
    end

    Browser -->|Bearer Token / JWT| FastAPI
    Client -->|arc- API Key| FastAPI
    Browser -->|Anonymous Media src| PublicRouter
    FastAPI --> Auth
    Auth -->|Validate| ProtectedRouter
    PublicRouter -->|safe_join & Whitelist| Files
    ProtectedRouter --> DB
    ProtectedRouter --> Files
```
Sources: [docs/security/threat-model.md:21-34](), [server/auth.py:1-15](), [server/routers/files.py:64-111]()

## 8.1. Authentication and API Keys

ArcReel implements a dual-layer authentication architecture supporting browser sessions via HS256 JSON Web Tokens (JWT) and programmatic automation via `arc-` prefixed API keys [server/auth.py:1-15](). On first execution, if no administrative password is provided in the environment, the system automatically generates a strong credential and persists it back to the local `.env` file [server/auth.py:225-245](). 

The `CurrentUser` dependency enforces authentication across all protected API routes, while integration tests continuously audit OpenAPI specifications to ensure zero unauthorized leakage [tests/integration/server/test_auth_enforcement.py:1-45]().

For deep technical details, implementation specifics, hashing strategies, and the API keys management UI, see [Authentication and API Keys](#8.1).

Sources: [server/auth.py:1-50](), [server/auth.py:225-245](), [tests/integration/server/test_auth_enforcement.py:1-45]()

## 8.2. File Serving, Uploads, and Download Tokens

File handling encompasses source document ingestion, asset uploads, static media delivery, and archive exports. To accommodate browser limitations where media elements (`<img>`, `<video>`) cannot transmit `Authorization` headers, ArcReel implements ADR 0071, which maintains strict separation between anonymous public media routes and authenticated management endpoints [server/routers/files.py:64-111](), [docs/adr/0071-browser-native-request-credential-carrier.md:1-15](). 

Path traversal defenses utilize `safe_join` to ensure all filesystem operations remain securely confined within designated project boundaries [server/routers/files.py:35-36](), [server/routers/shot_uploads.py:80-85](). For exports and sensitive downloads, short-lived purpose-bound download tokens provide secure temporary access [server/auth.py:158-197]().

For detailed coverage of upload specifications, path safety, and error handling, see [File Serving, Uploads, and Download Tokens](#8.2).

Sources: [server/routers/files.py:20-111](), [server/routers/shot_uploads.py:49-86](), [server/auth.py:158-197](), [docs/adr/0071-browser-native-request-credential-carrier.md:1-25]()

## Code Entity Mapping

**Security and File Entity Mapping**
```mermaid
classDiagram
    class AuthModule["server.auth"] {
        +check_credentials(username, password)
        +create_token(username)
        +verify_token(token)
        +verify_download_token(token, project_name)
    }
    class FilesRouter["server.routers.files"] {
        +is_public_media_path(relative_parts)
        +public_router
    }
    class ShotUploadsRouter["server.routers.shot_uploads"] {
        +upload_shot_media()
    }
    class PathSafety["lib.infra.path_safety"] {
        +safe_join()
    }

    FilesRouter ..> PathSafety : "uses"
    ShotUploadsRouter ..> PathSafety : "uses"
    AuthModule ..> AuthRouter["server.routers.auth"] : "supports"
```
Sources: [server/auth.py:1-197](), [server/routers/files.py:64-111](), [server/routers/shot_uploads.py:49-86]()

---

