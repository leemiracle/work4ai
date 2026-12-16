<!-- source: DeepWiki mcp.deepwiki.com · repo fivetran/great_expectations · page 7 Data Docs (Rendering System) · fetched 2026-11-19 -->

# Data Docs (Rendering System)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [great_expectations/data_context/data_context_variables.py](great_expectations/data_context/data_context_variables.py)
- [great_expectations/data_context/store/html_site_store.py](great_expectations/data_context/store/html_site_store.py)
- [great_expectations/data_context/store/tuple_store_backend.py](great_expectations/data_context/store/tuple_store_backend.py)
- [great_expectations/render/__init__.py](great_expectations/render/__init__.py)
- [great_expectations/render/renderer/column_section_renderer.py](great_expectations/render/renderer/column_section_renderer.py)
- [great_expectations/render/renderer/content_block/__init__.py](great_expectations/render/renderer/content_block/__init__.py)
- [great_expectations/render/renderer/content_block/bullet_list_content_block.py](great_expectations/render/renderer/content_block/bullet_list_content_block.py)
- [great_expectations/render/renderer/content_block/content_block.py](great_expectations/render/renderer/content_block/content_block.py)
- [great_expectations/render/renderer/content_block/exception_list_content_block.py](great_expectations/render/renderer/content_block/exception_list_content_block.py)
- [great_expectations/render/renderer/content_block/expectation_string.py](great_expectations/render/renderer/content_block/expectation_string.py)
- [great_expectations/render/renderer/content_block/validation_results_table_content_block.py](great_expectations/render/renderer/content_block/validation_results_table_content_block.py)
- [great_expectations/render/renderer/page_renderer.py](great_expectations/render/renderer/page_renderer.py)
- [great_expectations/render/renderer/renderer.py](great_expectations/render/renderer/renderer.py)
- [great_expectations/render/renderer/site_builder.py](great_expectations/render/renderer/site_builder.py)
- [great_expectations/render/renderer/site_index_page_renderer.py](great_expectations/render/renderer/site_index_page_renderer.py)
- [great_expectations/render/view/__init__.py](great_expectations/render/view/__init__.py)
- [great_expectations/render/view/templates/component.j2](great_expectations/render/view/templates/component.j2)
- [great_expectations/render/view/templates/ge_info.j2](great_expectations/render/view/templates/ge_info.j2)
- [great_expectations/render/view/view.py](great_expectations/render/view/view.py)
- [tests/data_context/store/test_store_backends.py](tests/data_context/store/test_store_backends.py)
- [tests/data_context/test_data_context_variables.py](tests/data_context/test_data_context_variables.py)
- [tests/render/test_column_section_renderer.py](tests/render/test_column_section_renderer.py)
- [tests/render/test_data_documentation_site_builder.py](tests/render/test_data_documentation_site_builder.py)
- [tests/render/test_default_jinja_view.py](tests/render/test_default_jinja_view.py)
- [tests/render/test_page_renderer.py](tests/render/test_page_renderer.py)
- [tests/render/test_render.py](tests/render/test_render.py)
- [tests/render/test_render_BulletListContentBlock.py](tests/render/test_render_BulletListContentBlock.py)
- [tests/render/test_renderer.py](tests/render/test_renderer.py)

</details>



The **Data Docs** system is responsible for transforming technical Great Expectations objects—such as `ExpectationSuite` and `ExpectationSuiteValidationResult`—into human-readable HTML documentation. This system allows teams to share data quality results and expectation definitions in a visual format that includes statistics, diagnostic information, and interactive elements.

## System Overview

The rendering process follows a decoupled architecture where data retrieval, content transformation, and visual presentation are handled by separate components.

1.  **Orchestration**: `SiteBuilder` coordinates the high-level process of reading data from stores and writing HTML files to a target location [great_expectations/render/renderer/site_builder.py:47-53]().
2.  **Transformation (Renderers)**: A hierarchy of `Renderer` classes converts internal GX objects into a standardized intermediate representation called `RenderedContent` [great_expectations/render/renderer/renderer.py]().
3.  **View Layer**: The `DefaultJinjaView` takes the intermediate `RenderedContent` and applies Jinja2 templates to produce the final HTML strings [great_expectations/render/view/view.py:48-61]().
4.  **Persistence**: The `HtmlSiteStore` manages the storage of the generated HTML, typically using a `TupleStoreBackend` to map resource identifiers to file paths [great_expectations/data_context/store/html_site_store.py]().

### Data Docs Architecture

The following diagram illustrates the flow from code entities to the final documentation site.

```mermaid
graph TD
    subgraph "Code Entity Space"
        DC["DataContext"]
        SB["SiteBuilder"]
        HSS["HtmlSiteStore"]
        VPR["ValidationResultsPageRenderer"]
        CSR["ColumnSectionRenderer"]
        CBR["ContentBlockRenderer"]
        DJV["DefaultJinjaView"]
    end

    subgraph "Natural Language Space (Output)"
        Index["index.html (Site Index)"]
        SuiteDoc["Expectation Suite Page"]
        ValDoc["Validation Results Page"]
    end

    DC -->|Configures| SB
    SB -->|Uses| HSS
    SB -->|Orchestrates| VPR
    VPR -->|Calls| CSR
    CSR -->|Calls| CBR
    CBR -->|Produces| RenderedContent["RenderedContent (JSON-like)"]
    RenderedContent -->|Input to| DJV
    DJV -->|Renders HTML| HSS
    HSS --> Index
    HSS --> SuiteDoc
    HSS --> ValDoc
```
**Sources:** [great_expectations/render/renderer/site_builder.py:47-119](), [great_expectations/render/renderer/page_renderer.py:38-70](), [great_expectations/render/view/view.py:48-110]()

## Key Components

### SiteBuilder and Storage
The `SiteBuilder` is the entry point for generating a documentation site. It utilizes `SiteSectionBuilders` to handle specific parts of the site (e.g., all Expectations or all Validations) and a `SiteIndexBuilder` to create the landing page [great_expectations/render/renderer/site_builder.py:167-190]().

The generated files are stored via the `HtmlSiteStore`, which often wraps a `TupleFilesystemStoreBackend`. This backend uses templates to determine where a specific validation result should live on disk (e.g., `validations/my_suite/run_id/my_asset.html`) [great_expectations/data_context/store/tuple_store_backend.py:23-30]().

For details on configuration and storage backends, see **[SiteBuilder and HtmlSiteStore](#7.1)**.

### The Rendering Pipeline
Rendering is performed in a nested fashion:
1.  **Page Renderers**: (e.g., `ValidationResultsPageRenderer`) Create the top-level document structure [great_expectations/render/renderer/page_renderer.py:38-44]().
2.  **Section Renderers**: (e.g., `ColumnSectionRenderer`) Group results by column or other logical segments [great_expectations/render/renderer/column_section_renderer.py:37-40]().
3.  **Content Block Renderers**: (e.g., `ValidationResultsTableContentBlockRenderer`) Convert individual expectations or results into specific UI components like tables or bullet lists [great_expectations/render/renderer/content_block/validation_results_table_content_block.py:27-30]().

For details on the transformation logic and Jinja2 integration, see **[Rendering Pipeline: Renderers and Views](#7.2)**.

### Notification Renderers
Beyond HTML Data Docs, GX uses specialized renderers to format results for external platforms like Slack, Microsoft Teams, and Email. These renderers translate validation outcomes into platform-specific schemas, such as Slack's Block Kit or Teams' Adaptive Cards [great_expectations/render/renderer/site_builder.py:34-44]().

For details on external notifications, see **[Notification Renderers](#7.3)**.

## Rendering Data Flow

This diagram maps the internal class methods to the data transformation stages.

```mermaid
graph LR
    subgraph "Input Objects"
        EVR["ExpectationSuiteValidationResult"]
        ES["ExpectationSuite"]
    end

    subgraph "Renderer Layer"
        VPR_R["ValidationResultsPageRenderer.render()"]
        CSR_R["ColumnSectionRenderer.render()"]
        CBR_R["ContentBlockRenderer.render()"]
    end

    subgraph "View Layer"
        DJV_R["DefaultJinjaView.render()"]
        J2["Jinja2 Templates (.j2)"]
    end

    EVR --> VPR_R
    ES --> VPR_R
    VPR_R --> CSR_R
    CSR_R --> CBR_R
    CBR_R -->|RenderedDocumentContent| DJV_R
    J2 --> DJV_R
    DJV_R -->|HTML String| Output["HTML Data Docs"]
```
**Sources:** [great_expectations/render/renderer/page_renderer.py:72-131](), [great_expectations/render/renderer/column_section_renderer.py:94-130](), [great_expectations/render/view/view.py:112-121]()

## Child Pages
*   **[SiteBuilder and HtmlSiteStore](#7.1)**: Detailed look at site orchestration, incremental builds, and the `TupleStoreBackend` path-mapping system.
*   **[Rendering Pipeline: Renderers and Views](#7.2)**: Deep dive into the `Renderer` hierarchy, the `string_template` schema, and the Jinja2 environment.
*   **[Notification Renderers](#7.3)**: Coverage of platform-specific renderers for Slack, Teams, and atomic prescriptive rendering.

---

