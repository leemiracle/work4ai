<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · extra page Citations and Traceability · fetched 2026-11-19 -->

# Citations and Traceability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PRD/3.0-beta2/3.0 灵思任务模式引用溯源优化方案.md](docs/PRD/3.0-beta2/3.0 灵思任务模式引用溯源优化方案.md)
- [docs/constitution.md](docs/constitution.md)
- [features/v3.0.0-beta1/047-linsight-citation-traceability/e2e-checklist.md](features/v3.0.0-beta1/047-linsight-citation-traceability/e2e-checklist.md)
- [features/v3.0.0-beta1/047-linsight-citation-traceability/session-impl-summary.md](features/v3.0.0-beta1/047-linsight-citation-traceability/session-impl-summary.md)
- [features/v3.0.0-beta1/047-linsight-citation-traceability/tasks.md](features/v3.0.0-beta1/047-linsight-citation-traceability/tasks.md)
- [features/v3.0.0-beta1/054-unified-citation-entries/design.md](features/v3.0.0-beta1/054-unified-citation-entries/design.md)
- [features/v3.0.0-beta1/054-unified-citation-entries/discovery.md](features/v3.0.0-beta1/054-unified-citation-entries/discovery.md)
- [features/v3.0.0-beta1/054-unified-citation-entries/spec.md](features/v3.0.0-beta1/054-unified-citation-entries/spec.md)
- [features/v3.0.0-beta1/054-unified-citation-entries/tasks.md](features/v3.0.0-beta1/054-unified-citation-entries/tasks.md)
- [features/v3.0.0-beta1/069-linsight-citation-handles/design.md](features/v3.0.0-beta1/069-linsight-citation-handles/design.md)
- [features/v3.0.0-beta1/069-linsight-citation-handles/spec.md](features/v3.0.0-beta1/069-linsight-citation-handles/spec.md)
- [features/v3.0.0-beta1/069-linsight-citation-handles/tasks.md](features/v3.0.0-beta1/069-linsight-citation-handles/tasks.md)
- [features/v3.0.0-beta1/README.md](features/v3.0.0-beta1/README.md)
- [features/v3.0.0-beta1/release-contract.md](features/v3.0.0-beta1/release-contract.md)
- [src/backend/bisheng/citation/api/endpoints/citation.py](src/backend/bisheng/citation/api/endpoints/citation.py)
- [src/backend/bisheng/citation/domain/models/message_citation.py](src/backend/bisheng/citation/domain/models/message_citation.py)
- [src/backend/bisheng/citation/domain/schemas/citation_schema.py](src/backend/bisheng/citation/domain/schemas/citation_schema.py)
- [src/backend/bisheng/citation/domain/services/citation_export_service.py](src/backend/bisheng/citation/domain/services/citation_export_service.py)
- [src/backend/bisheng/citation/domain/services/citation_handle_service.py](src/backend/bisheng/citation/domain/services/citation_handle_service.py)
- [src/backend/bisheng/citation/domain/services/citation_prompt_helper.py](src/backend/bisheng/citation/domain/services/citation_prompt_helper.py)
- [src/backend/bisheng/citation/domain/services/citation_registry_service.py](src/backend/bisheng/citation/domain/services/citation_registry_service.py)
- [src/backend/bisheng/citation/domain/services/citation_resolve_service.py](src/backend/bisheng/citation/domain/services/citation_resolve_service.py)
- [src/backend/bisheng/citation/domain/services/linsight_citation_scope.py](src/backend/bisheng/citation/domain/services/linsight_citation_scope.py)
- [src/backend/bisheng/core/database/alembic/versions/v2_6_0_f046_citation_access_scope.py](src/backend/bisheng/core/database/alembic/versions/v2_6_0_f046_citation_access_scope.py)
- [src/backend/bisheng/core/prompts/yaml/citation_handles.yaml](src/backend/bisheng/core/prompts/yaml/citation_handles.yaml)
- [src/backend/bisheng/linsight/domain/services/citation_source_middleware.py](src/backend/bisheng/linsight/domain/services/citation_source_middleware.py)
- [src/backend/bisheng/tool/domain/langchain/linsight_export.py](src/backend/bisheng/tool/domain/langchain/linsight_export.py)
- [src/backend/bisheng/tool/domain/langchain/linsight_knowledge.py](src/backend/bisheng/tool/domain/langchain/linsight_knowledge.py)
- [src/backend/test/citation/__init__.py](src/backend/test/citation/__init__.py)
- [src/backend/test/citation/test_access_scope_tiering.py](src/backend/test/citation/test_access_scope_tiering.py)
- [src/backend/test/citation/test_citation_export_service.py](src/backend/test/citation/test_citation_export_service.py)
- [src/backend/test/citation/test_citation_handle_service.py](src/backend/test/citation/test_citation_handle_service.py)
- [src/backend/test/citation/test_citation_resolve_visibility.py](src/backend/test/citation/test_citation_resolve_visibility.py)
- [src/backend/test/citation/test_daily_handle_rules.py](src/backend/test/citation/test_daily_handle_rules.py)
- [src/backend/test/citation/test_f054_non_regression.py](src/backend/test/citation/test_f054_non_regression.py)
- [src/backend/test/citation/test_handle_stream_converter.py](src/backend/test/citation/test_handle_stream_converter.py)
- [src/backend/test/citation/test_markers_to_handles.py](src/backend/test/citation/test_markers_to_handles.py)
- [src/backend/test/citation/test_resolve_anonymous_and_reason.py](src/backend/test/citation/test_resolve_anonymous_and_reason.py)
- [src/backend/test/linsight/test_citation_audit.py](src/backend/test/linsight/test_citation_audit.py)
- [src/backend/test/linsight/test_citation_handles_switch.py](src/backend/test/linsight/test_citation_handles_switch.py)
- [src/backend/test/linsight/test_citation_tail_middleware.py](src/backend/test/linsight/test_citation_tail_middleware.py)
- [src/backend/test/linsight/test_download_md_export_strips_citations.py](src/backend/test/linsight/test_download_md_export_strips_citations.py)
- [src/backend/test/linsight/test_linsight_export.py](src/backend/test/linsight/test_linsight_export.py)
- [src/backend/test/linsight/test_linsight_knowledge.py](src/backend/test/linsight/test_linsight_knowledge.py)
- [src/backend/test/linsight/test_linsight_knowledge_handles.py](src/backend/test/linsight/test_linsight_knowledge_handles.py)
- [src/backend/test/linsight/test_workspace_backend_citation_handles.py](src/backend/test/linsight/test_workspace_backend_citation_handles.py)
- [src/backend/test/workflow/test_temp_file_no_citation.py](src/backend/test/workflow/test_temp_file_no_citation.py)
- [src/frontend/client/src/components/Chat/Messages/Content/CitationDocumentPreviewDrawer.tsx](src/frontend/client/src/components/Chat/Messages/Content/CitationDocumentPreviewDrawer.tsx)
- [src/frontend/client/src/components/Chat/Messages/Content/CitationReferencesDrawer.tsx](src/frontend/client/src/components/Chat/Messages/Content/CitationReferencesDrawer.tsx)
- [src/frontend/client/src/components/Chat/Messages/Content/CitationSourceIcon.tsx](src/frontend/client/src/components/Chat/Messages/Content/CitationSourceIcon.tsx)
- [src/frontend/client/src/components/Chat/Messages/Content/Markdown.tsx](src/frontend/client/src/components/Chat/Messages/Content/Markdown.tsx)
- [src/frontend/client/src/components/Chat/Messages/Content/citationUtils.ts](src/frontend/client/src/components/Chat/Messages/Content/citationUtils.ts)
- [src/frontend/client/src/components/Chat/Messages/Content/useCitationReferencePanel.tsx](src/frontend/client/src/components/Chat/Messages/Content/useCitationReferencePanel.tsx)
- [src/frontend/client/src/components/Share/ShareView.tsx](src/frontend/client/src/components/Share/ShareView.tsx)
- [src/frontend/client/src/components/Share/shareMessageAdapters.ts](src/frontend/client/src/components/Share/shareMessageAdapters.ts)
- [src/frontend/client/src/pages/knowledge/FilePreview/viewers/PdfViewer.tsx](src/frontend/client/src/pages/knowledge/FilePreview/viewers/PdfViewer.tsx)
- [src/frontend/platform/src/components/bs-comp/chatComponent/CitationDocumentPreviewDrawer.tsx](src/frontend/platform/src/components/bs-comp/chatComponent/CitationDocumentPreviewDrawer.tsx)
- [src/frontend/platform/src/components/bs-comp/chatComponent/CitationReferencesDrawer.tsx](src/frontend/platform/src/components/bs-comp/chatComponent/CitationReferencesDrawer.tsx)
- [src/frontend/platform/src/components/bs-comp/chatComponent/CitationSourceIcon.tsx](src/frontend/platform/src/components/bs-comp/chatComponent/CitationSourceIcon.tsx)
- [src/frontend/platform/src/components/bs-comp/chatComponent/citationUtils.ts](src/frontend/platform/src/components/bs-comp/chatComponent/citationUtils.ts)
- [src/frontend/platform/src/modals/formModal/chatInput/index.tsx](src/frontend/platform/src/modals/formModal/chatInput/index.tsx)
- [src/frontend/platform/src/modals/formModal/chatMessage/index.tsx](src/frontend/platform/src/modals/formModal/chatMessage/index.tsx)
- [src/frontend/platform/src/modals/formModal/index.tsx](src/frontend/platform/src/modals/formModal/index.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/ChatTest.tsx](src/frontend/platform/src/pages/BuildPage/flow/FlowChat/ChatTest.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageMarkDown.tsx](src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageMarkDown.tsx)

</details>



This page details Bisheng's unified citation system, which provides a consistent mechanism for attributing information sources across various features like chat, Linsight, and workflows. It covers the backend services for citation registration, resolution, and handling, prompt helpers for LLMs, citation stripping during export, and the frontend components for rendering citations and providing detailed source previews.

## Citation System Overview

The citation system ensures that information presented to the user, especially in AI-generated responses, can be traced back to its original source. This involves:
1.  **Registration**: Storing metadata about retrieved information chunks.
2.  **Prompting**: Injecting citation markers or handles into LLM prompts.
3.  **Resolution**: Mapping citation markers in LLM output back to registered source details.
4.  **Rendering**: Displaying citations in the UI with interactive elements for previewing source content.
5.  **Export Handling**: Stripping or baking citations into exported content based on context.

Sources:
- [features/v3.0.0-beta1/release-contract.md:28]()
- [features/v3.0.0-beta1/release-contract.md:55]()
- [features/v3.0.0-beta1/release-contract.md:57]()
- [features/v3.0.0-beta1/069-linsight-citation-handles/design.md:19-20]()

## Backend Citation Services

The backend provides several services to manage citations:

### Citation Registry Service

The `CitationRegistryService` [src/backend/bisheng/citation/domain/services/citation_registry_service.py]() is responsible for registering and retrieving citation metadata. When knowledge base chunks or web search results are used, their details are stored in a temporary registry, typically Redis, associated with a unique `citationId`.

Key functions:
- `cache_citation_registry_items`: Stores a list of `CitationRegistryItemSchema` objects in Redis. [src/backend/bisheng/citation/domain/services/citation_prompt_helper.py:30-30]()
- `get_citation_registry_item`: Retrieves a specific citation item by its ID. [src/backend/bisheng/citation/domain/services/citation_registry_service.py:100-100]()

### Citation Resolve Service

The `CitationResolveService` [src/backend/bisheng/citation/domain/services/citation_resolve_service.py]() handles the resolution of citation markers found in LLM responses. It takes a list of `ChatCitation` objects (which contain `citationId` and `itemId`) and enriches them with detailed source information, applying visibility checks.

Key functions:
- `resolve_citations`: Resolves a list of `ChatCitation` objects, fetching their details and applying permission checks. [src/backend/bisheng/citation/domain/services/citation_resolve_service.py:100-100]()
- `resolve_citations_with_reasons`: Similar to `resolve_citations` but also returns reasons for unresolved citations (e.g., `NOT_PERMITTED`, `EXPIRED`). [src/backend/bisheng/citation/domain/services/citation_resolve_service.py:130-130]()
- `get_citation_detail`: Retrieves the full detail for a single citation. [src/backend/bisheng/citation/domain/services/citation_resolve_service.py:160-160]()

### Citation Handle Service (Linsight)

For Linsight's task mode, a specialized `citation_handle_service.py` [src/backend/bisheng/citation/domain/services/citation_handle_service.py]() is used. This service assigns short, session-scoped handles (e.g., `S1`, `S2`) to retrieved sources. The LLM is prompted to use these short handles, which are then converted back to the internal private-use citation markers before being stored or displayed. This improves LLM reliability in producing citable output.

Key concepts:
- **Short Handles**: `[Sn]` format used by LLMs. [src/backend/bisheng/citation/domain/services/citation_handle_service.py:10-10]()
- **Handle Table**: Stored in Redis (`linsight:cite_handles:<session_id>`) to maintain consistent numbering across turns. [src/backend/bisheng/citation/domain/services/citation_handle_service.py:10-12]()
- **Conversion**: `convert_handles_to_markers` transforms `[Sn]` back to `CITATION_START...CITATION_END` format. [src/backend/bisheng/citation/domain/services/citation_handle_service.py:500-500]()

Sources:
- [src/backend/bisheng/citation/domain/services/citation_registry_service.py]()
- [src/backend/bisheng/citation/domain/services/citation_resolve_service.py]()
- [src/backend/bisheng/citation/domain/services/citation_handle_service.py]()
- [src/backend/bisheng/citation/domain/services/citation_prompt_helper.py:30-30]()
- [src/backend/bisheng/citation/domain/services/citation_registry_service.py:100-100]()
- [src/backend/bisheng/citation/domain/services/citation_resolve_service.py:100-100]()
- [src/backend/bisheng/citation/domain/services/citation_resolve_service.py:130-130]()
- [src/backend/bisheng/citation/domain/services/citation_resolve_service.py:160-160]()
- [src/backend/bisheng/citation/domain/services/citation_handle_service.py:10-10]()
- [src/backend/bisheng/citation/domain/services/citation_handle_service.py:10-12]()
- [src/backend/bisheng/citation/domain/services/citation_handle_service.py:500-500]()

### Citation Data Flow (Linsight)

The following diagram illustrates the data flow for citations within the Linsight task mode, highlighting the interaction between the agent, tools, Redis, and the citation services.

```mermaid
graph TD
    subgraph "Linsight Task Execution"
        A[Agent] --> B{Tool Call: search_knowledge_base / web_search}
        B --> C[LinsightCitationScope.record_seen()]
        C --> D[Redis: linsight:cite_seen:<svid>]
        B --> E[CitationRegistryService.cache_citation_registry_items()]
        E --> F[Redis: citation:runtime:<citationId>]
        B --> G[CitationHandleService.assign_handles()]
        G --> H[Redis: linsight:cite_handles:<session_id>]
        H --> I[Short Handles (S1, S2) returned to Agent]
        I --> J[Agent generates response with [Sn]]
        J --> K[CitationHandleService.convert_handles_to_markers()]
        K --> L[Private-use markers (U+E200) in message content]
    end

    subgraph "Message Persistence & Resolution"
        L --> M[ChatMessage.content]
        M --> N[MessageCitation (DB)]
        N --> O[CitationResolveService.resolve_citations()]
        O --> P[Frontend for display]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Linsight Citation Data Flow**

Sources:
- [src/backend/bisheng/tool/domain/langchain/linsight_knowledge.py:119-124]()
- [src/backend/bisheng/citation/domain/services/citation_handle_service.py:10-12]()
- [src/backend/bisheng/citation/domain/services/citation_handle_service.py:500-500]()
- [src/backend/bisheng/citation/domain/services/linsight_citation_scope.py]()
- [src/backend/bisheng/citation/domain/services/citation_registry_service.py]()
- [src/backend/bisheng/citation/domain/services/citation_resolve_service.py]()

### Prompt Helpers

The `citation_prompt_helper.py` [src/backend/bisheng/citation/domain/services/citation_prompt_helper.py]() module provides utilities to prepare citation information for LLM prompts. This includes annotating documents with citation markers and collecting registry items.

Key functions:
- `annotate_rag_documents_with_citations`: Adds private-use citation markers (e.g., `U+E200`) to retrieved document content. [src/backend/bisheng/citation/domain/services/citation_prompt_helper.py:40-40]()
- `collect_rag_citation_registry_items`: Extracts citation registry items from annotated documents. [src/backend/bisheng/citation/domain/services/citation_prompt_helper.py:60-60]()

### Export Stripping and Baking

When message content is exported (e.g., to Markdown, DOCX, PDF), citation markers need to be handled appropriately.
- `stripCitationMarkers` [src/frontend/client/src/components/Chat/Messages/Content/citationUtils.ts:63-73]() removes the private-use markers (`U+E200`, `U+E201`, `U+E202`) from the text, as they are not human-readable outside the UI.
- `stripCitationHandles` [src/frontend/client/src/components/Chat/Messages/Content/citationUtils.ts:118-130]() removes unresolved short handles (`[Sn]`) from Linsight content during export.
- `render_citations_for_export` [src/backend/bisheng/citation/domain/services/citation_export_service.py:30-30]() bakes resolved citations into the exported document, typically by replacing markers with numbered references and appending a reference list. This ensures traceability in static exports.

Sources:
- [src/backend/bisheng/citation/domain/services/citation_prompt_helper.py]()
- [src/backend/bisheng/citation/domain/services/citation_prompt_helper.py:40-40]()
- [src/backend/bisheng/citation/domain/services/citation_prompt_helper.py:60-60]()
- [src/frontend/client/src/components/Chat/Messages/Content/citationUtils.ts:63-73]()
- [src/frontend/client/src/components/Chat/Messages/Content/citationUtils.ts:118-130]()
- [src/backend/bisheng/citation/domain/services/citation_export_service.py:30-30]()

## Frontend Citation Rendering

The frontend is responsible for parsing citation markers in markdown content and rendering them as interactive elements.

### Markdown Processing

The `Markdown.tsx` component [src/frontend/client/src/components/Chat/Messages/Content/Markdown.tsx]() uses `react-markdown` along with custom plugins to handle citations.
- `remarkCitationPlugin` [src/frontend/client/src/components/Artifacts/remarkCitationPlugin.ts]() (or similar in platform [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageMarkDown.tsx:34-51]()) identifies citation patterns in the markdown.
- `transformPrivateCitations` [src/frontend/client/src/components/Chat/Messages/Content/citationUtils.ts:400-400]() converts the private-use markers (`U+E200...U+E202`) into a structured format (`CitationDisplayData`) that can be rendered as badges.

### Citation Badges and Popovers

Citations are rendered as clickable badges within the message content.
- Each badge corresponds to a unique source.
- Clicking a badge or hovering over it (in some contexts) triggers a popover (`CitationPreviewCard` [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageMarkDown.tsx:53-169]()) that displays a brief preview of the source (title, snippet, source name).
- The `CitationSourceIcon` component [src/frontend/client/src/components/Chat/Messages/Content/CitationSourceIcon.tsx]() provides visual cues for the type of source (document, web).

### Citation References Drawer

The `CitationReferencesDrawer.tsx` component [src/frontend/client/src/components/Chat/Messages/Content/CitationReferencesDrawer.tsx]() provides a comprehensive list of all citations in a message.
- It displays `CitationReferenceCard` [src/frontend/client/src/components/Chat/Messages/Content/CitationReferencesDrawer.tsx:103-175]() for each unique source.
- Users can open a document preview directly from this drawer.

### Citation Document Preview Drawer

The `CitationDocumentPreviewDrawer.tsx` component [src/frontend/client/src/components/Chat/Messages/Content/CitationDocumentPreviewDrawer.tsx]() allows users to view the full content of a cited document.
- It uses the `FilePreview` component [src/frontend/client/src/pages/knowledge/FilePreview/index.tsx]() to render various file types (PDF, DOCX, etc.).
- For PDFs, it can highlight specific passages (`highlightBboxes`) based on the bounding box information from the citation details. [src/frontend/client/src/components/Chat/Messages/Content/CitationDocumentPreviewDrawer.tsx:150-150]()
- For other document types, `useCitedPassageLocate` [src/frontend/client/src/components/Chat/Messages/Content/useCitedPassageLocate.ts]() attempts to locate the cited text within the viewer.

Sources:
- [src/frontend/client/src/components/Chat/Messages/Content/Markdown.tsx]()
- [src/frontend/client/src/components/Artifacts/remarkCitationPlugin.ts]()
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageMarkDown.tsx:34-51]()
- [src/frontend/client/src/components/Chat/Messages/Content/citationUtils.ts:400-400]()
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageMarkDown.tsx:53-169]()
- [src/frontend/client/src/components/Chat/Messages/Content/CitationSourceIcon.tsx]()
- [src/frontend/client/src/components/Chat/Messages/Content/CitationReferencesDrawer.tsx]()
- [src/frontend/client/src/components/Chat/Messages/Content/CitationReferencesDrawer.tsx:103-175]()
- [src/frontend/client/src/components/Chat/Messages/Content/CitationDocumentPreviewDrawer.tsx]()
- [src/frontend/client/src/pages/knowledge/FilePreview/index.tsx]()
- [src/frontend/client/src/components/Chat/Messages/Content/CitationDocumentPreviewDrawer.tsx:150-150]()
- [src/frontend/client/src/components/Chat/Messages/Content/useCitedPassageLocate.ts]()

### Frontend Citation Rendering Flow

```mermaid
graph TD
    A[Raw Markdown Content] --> B{ReactMarkdown Component}
    B --> C[remarkCitationPlugin]
    C --> D[Identifies Citation Markers (U+E200...U+E202 or [Sn])]
    D --> E[transformPrivateCitations (citationUtils.ts)]
    E --> F[CitationDisplayData]
    F --> G[Rendered Citation Badge]
    G -- Click/Hover --> H[CitationPreviewCard (Popover)]
    H -- "View Details" --> I[CitationReferencesDrawer]
    I -- "Open Document" --> J[CitationDocumentPreviewDrawer]
    J --> K[FilePreview Component]
    K --> L[PDFViewer / Other Viewers]
    L -- "Highlight BBoxes" --> M[Cited Passage Highlight]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Frontend Citation Rendering Flow**

Sources:
- [src/frontend/client/src/components/Chat/Messages/Content/Markdown.tsx]()
- [src/frontend/client/src/components/Artifacts/remarkCitationPlugin.ts]()
- [src/frontend/client/src/components/Chat/Messages/Content/citationUtils.ts:400-400]()
- [src/frontend/platform/src/pages/BuildPage/flow/FlowChat/MessageMarkDown.tsx:53-169]()
- [src/frontend/client/src/components/Chat/Messages/Content/CitationReferencesDrawer.tsx]()
- [src/frontend/client/src/components/Chat/Messages/Content/CitationDocumentPreviewDrawer.tsx]()
- [src/frontend/client/src/pages/knowledge/FilePreview/index.tsx]()
- [src/frontend/client/src/pages/knowledge/FilePreview/viewers/PdfViewer.tsx]()

---

