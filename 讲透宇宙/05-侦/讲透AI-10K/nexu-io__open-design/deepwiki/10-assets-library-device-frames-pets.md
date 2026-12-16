<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 10 Assets Library — Device Frames & Pets · fetched 2026-11-19 -->

# Assets Library — Device Frames & Pets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/AGENTS.md](apps/AGENTS.md)
- [apps/daemon/src/design-systems/github-import.ts](apps/daemon/src/design-systems/github-import.ts)
- [apps/daemon/src/library-install.ts](apps/daemon/src/library-install.ts)
- [apps/daemon/src/media/prompt-templates.ts](apps/daemon/src/media/prompt-templates.ts)
- [apps/daemon/src/route-context-contract.ts](apps/daemon/src/route-context-contract.ts)
- [apps/daemon/src/routes/daemon.ts](apps/daemon/src/routes/daemon.ts)
- [apps/daemon/src/routes/open-design-public-metadata.ts](apps/daemon/src/routes/open-design-public-metadata.ts)
- [apps/daemon/src/routes/project/comments.ts](apps/daemon/src/routes/project/comments.ts)
- [apps/daemon/src/routes/static-resource.ts](apps/daemon/src/routes/static-resource.ts)
- [apps/daemon/src/runtimes/amr-model-probe.ts](apps/daemon/src/runtimes/amr-model-probe.ts)
- [apps/daemon/src/server-context.ts](apps/daemon/src/server-context.ts)
- [apps/daemon/tests/library-install.test.ts](apps/daemon/tests/library-install.test.ts)
- [apps/daemon/tests/project-preview-containment.test.ts](apps/daemon/tests/project-preview-containment.test.ts)
- [apps/daemon/tests/prompt-templates.test.ts](apps/daemon/tests/prompt-templates.test.ts)
- [apps/daemon/tests/server-bootstrap-regression.test.ts](apps/daemon/tests/server-bootstrap-regression.test.ts)
- [apps/daemon/tests/static-resource-routes.test.ts](apps/daemon/tests/static-resource-routes.test.ts)
- [apps/daemon/tests/telemetry-message-finalization.test.ts](apps/daemon/tests/telemetry-message-finalization.test.ts)
- [apps/web/src/components/DesignSystemsSection.tsx](apps/web/src/components/DesignSystemsSection.tsx)
- [apps/web/src/components/project-readonly-claim.ts](apps/web/src/components/project-readonly-claim.ts)
- [apps/web/tests/components/project-readonly-claim.test.ts](apps/web/tests/components/project-readonly-claim.test.ts)

</details>



The Assets Library provides bundled runtime resources under the `assets/` directory, containing pixel-accurate hardware device chrome frames for multi-device composition and community pet sprite assets that power the interactive desktop companion system. This parent page outlines both subsystems at a high level and links to their respective child pages for detailed technical reference.

Sources: [apps/daemon/src/server-context.ts:26](), [apps/daemon/src/routes/static-resource.ts:129]()

---

### System Architecture Overview

The following diagram maps the high-level natural language concepts of the asset library to their corresponding code entities in the monorepo, covering both the device frame rendering path and the pet companion registry subsystem.

**Assets Library Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DF[Device Frames]
        PCS[Pet Companion System]
    end

    subgraph "CodeEntitySpace — Frames"
        FV[FileViewer] --> BS["buildSrcdoc()"]
        BS --> FC[FrameController]
        BS --> PR[Project Preview Routes]
    end

    subgraph "CodeEntitySpace — Pets"
        SRR[StaticResourceRoutes] --> LCP["listCodexPets()"]
        SRR --> SCP["syncCommunityPets()"]
        LCP --> BPD[BUNDLED_PETS_DIR]
        SCP --> BPD
        PO[PetOverlay] --> CAS[Codex Atlas Spritesheet]
    end

    DF --> FV
    PCS --> SRR

    style FV fill:#fff,stroke:#333,stroke-width:2px
    style BS fill:#fff,stroke:#333,stroke-width:2px
    style FC fill:#fff,stroke:#333,stroke-width:2px
    style PR fill:#fff,stroke:#333,stroke-width:2px
    style SRR fill:#fff,stroke:#333,stroke-width:2px
    style LCP fill:#fff,stroke:#333,stroke-width:2px
    style SCP fill:#fff,stroke:#333,stroke-width:2px
    style BPD fill:#fff,stroke:#333,stroke-width:2px
    style PO fill:#fff,stroke:#333,stroke-width:2px
    style CAS fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [apps/daemon/src/server-context.ts:26](), [apps/daemon/src/server-context.ts:49](), [apps/daemon/src/routes/static-resource.ts:38](), [apps/daemon/src/routes/static-resource.ts:39](), [apps/daemon/src/routes/static-resource.ts:129](), [apps/daemon/tests/project-preview-containment.test.ts:95-125]()

---

### Device Frames

The `assets/frames/` directory contains pixel-accurate mobile (iPhone, Pixel, iPad) and desktop (MacBook, browser chrome) HTML frames. These frames wrap generated artifact screens via the `?screen=` query parameter interface, allowing skills and multi-device preview layouts to compose realistic hardware mockups. The daemon's project preview routes handle the serving of these framed artifacts, ensuring proper sandboxing and token management [apps/daemon/tests/project-preview-containment.test.ts:95-125]().

For comprehensive details on viewport scaling, postMessage token APIs, sandbox configurations, and prompt support, see [Device Frames](#10.1).

Sources: [apps/daemon/src/server-context.ts:49](), [apps/daemon/tests/project-preview-containment.test.ts:95-125]()

---

### Pet Companion System

The pet subsystem integrates community-contributed sprite animations into the Open Design workspace. The daemon exposes routes for listing and reading these pet assets [apps/daemon/src/routes/static-resource.ts:38](). The `BUNDLED_PETS_DIR` [apps/daemon/src/server-context.ts:26]() specifies the location of these assets. Automated synchronization scripts, such as `syncCommunityPets` [apps/daemon/src/routes/static-resource.ts:39](), ensure the catalog is up-to-date.

For detailed information on spritesheet parsing, component lifecycles, and backend sync handlers, see [Pet Companion System](#10.2).

Sources: [apps/daemon/src/server-context.ts:26](), [apps/daemon/src/routes/static-resource.ts:38](), [apps/daemon/src/routes/static-resource.ts:39]()

---

### Child Pages

*   **[Device Frames](#10.1)** — Deep dive into `assets/frames/`, mobile and desktop hardware frames, the `?screen=` query interface, sandbox options, and prompt integration.
*   **[Pet Companion System](#10.2)** — Technical reference for the pet subsystem, `assets/community-pets/`, Codex Atlas format, and daemon registry integration.

---

