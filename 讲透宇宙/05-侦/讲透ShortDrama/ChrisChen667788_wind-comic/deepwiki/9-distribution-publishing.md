<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 9 Distribution & Publishing · fetched 2026-11-12 -->

# Distribution & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/cron/run-scheduled-publishes/route.ts
- [app/api/projects/[id]/covers/choose/route.ts](app/api/projects/[id]/covers/choose/route.ts)
- [app/api/projects/[id]/publish/route.ts](app/api/projects/[id]/publish/route.ts)
- [app/api/series/[id]/drama-package/route.ts](app/api/series/[id]/drama-package/route.ts)
- app/dashboard/usage/page.tsx
- components/project/distribution-panel.tsx
- components/project/drama-package-button.tsx
- db/schema.pg.sql
- docs/stage22-distribution-plan.md
- hooks/use-locale.ts
- lib/cover-title-burn.ts
- lib/create-pipeline.ts
- lib/db.ts
- lib/drama-package.ts
- lib/i18n.ts
- lib/publish-adapters/douyin.ts
- lib/publish-adapters/index.ts
- lib/publish-adapters/types.ts
- lib/publish-adapters/youtube.ts
- lib/repos/project-repo.ts
- services/cover-title-service.ts
- tests/v12-186-i18n-locale.test.ts
- tests/v12-189-douyin-adapter.test.ts
- tests/v12-209-i18n-batch.test.ts
- tests/v12-213-4k-koru.test.ts
- tests/v12-3-2-cover-title.test.ts
- tests/v5-0-i18n.test.ts

</details>



The Distribution & Publishing system handles the "last mile" of the video production lifecycle, transforming generated assets into platform-ready packages and facilitating automated or manual distribution to social media and drama platforms.

## Overview

The pipeline transitions from a creative "Production Layer" to a "Monetization/Distribution Layer." It consolidates fragmented assets (videos, AI-generated covers, and LLM-written copy) into unified bundles.

### System Architecture: From Production to Post

```mermaid
graph TD
    subgraph "Production Space"
        A["final_video (MP4)"]
        B["cover-candidates (Images)"]
        C["distribution-copy (LLM)"]
    end

    subgraph "Code Entity Space"
        D["buildPublishPackage"]
        E["PublishAdapter Interface"]
        F["publish_records Table"]
    end

    A & B & C --> D
    D --> E
    E --> G["YouTube (API)"]
    E --> H["Douyin (Manual/API)"]
    E --> I["TikTok (Manual)"]
    G & H & I --> F
```
Sources: [docs/stage22-distribution-plan.md:44-55](), [lib/publish-adapters/types.ts:1-20]()

## Publish Adapters & Platform Distribution

The system uses a strategy pattern via the `PublishAdapter` interface to handle the diverse requirements of different platforms. Due to varying API availability, the system implements **Honest Downgrade**: platforms without public "Post" APIs (like many Chinese domestic platforms) provide a "Ready-to-post bundle" with manual instructions instead of faking a successful upload.

### Key Features
*   **YouTube Adapter**: Supports resumable uploads via the YouTube Data API [lib/publish-adapters/youtube.ts:1-50]().
*   **Douyin Adapter**: Implements a two-step process: `upload_video` followed by `create_video` [lib/publish-adapters/douyin.ts:61-81]().
*   **Quality Gate Enforcement**: The `evaluateQualityGate` check is upgraded from advisory to a "Hard Block" during the publish action. If a video has a `block` level score (e.g., severe lip-sync failure), the publish action returns a `422 Unprocessable Entity` [docs/stage22-distribution-plan.md:51-54]().
*   **Scheduled Publishing**: A cron-triggered worker [app/api/cron/run-scheduled-publishes/route.ts:1-20]() processes entries in the `scheduled_publishes` table.

For details, see [Publish Adapters & Platform Distribution](#9.1).

Sources: [lib/publish-adapters/douyin.ts:1-90](), [docs/stage22-distribution-plan.md:34-40](), [app/api/projects/[id]/publish/route.ts:1-50]()

## Drama Package & International Export

For professional "Short Drama" (短剧) distribution, the system aggregates multiple episodes into a standardized **Drama Package**. This is specifically optimized for TikTok Drama Center and Douyin.

### Package Components
| Component | Implementation | Role |
| :--- | :--- | :--- |
| **Asset Aggregation** | `GET /api/series/[id]/drama-package` | Collects all episode URLs and metadata [components/project/drama-package-button.tsx:45-55](). |
| **Pricing Logic** | `DramaPricing` | Suggests "Free" vs "Unlock" tiers based on episode sequence [components/project/drama-package-button.tsx:15-20](). |
| **AIGC Compliance** | `aiAck` flag | Mandatory user declaration of AI usage before export [components/project/drama-package-button.tsx:32-41](). |
| **Cover Burning** | `burnCoverTitle` | Server-side FFmpeg burning of titles onto covers with CJK font safety [services/cover-title-service.ts:1-40](). |

The system supports 6 locales (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `ru`) for international export, with automated fallback to English for unsupported languages [lib/i18n.ts:3-10]().

For details, see [Drama Package & International Export](#9.2).

Sources: [components/project/drama-package-button.tsx:1-153](), [lib/i18n.ts:1-100](), [lib/cover-title-burn.ts:1-50]()

## Ad Factory & Commercial Compliance

The **Ad Workshop** generates high-conversion hooks and A/B variants for commercial distribution. It ensures that output meets platform-specific compliance standards.

### Compliance & Safety
*   **AIGC Declaration**: Automated injection of `aigc_info` into platform metadata (e.g., Douyin's `created_by_ai: true`) to comply with deep synthesis regulations [lib/publish-adapters/douyin.ts:74-76]().
*   **Sanitization**: The `sanitizeAdCopy` utility removes prohibited keywords and ensures commercial copy adheres to platform guidelines.
*   **Budget Guardrails**: Real-time tracking of generation costs per provider to prevent "budget bankruptcy" during large-scale ad variant production [app/dashboard/usage/page.tsx:15-40]().

```mermaid
graph LR
    subgraph "Natural Language"
        A["Ad Copy Idea"]
        B["Target Platform"]
    end

    subgraph "Code Entities"
        C["AdWorkshop Component"]
        D["sanitizeAdCopy()"]
        E["buildPublishPackage()"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F["Ready-to-Post Bundle"]
```

For details, see [Ad Factory & Commercial Compliance](#9.3).

Sources: [app/dashboard/usage/page.tsx:1-150](), [lib/publish-package.ts:1-40](), [lib/publish-adapters/douyin.ts:71-81]()

---

