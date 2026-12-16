<!-- source: DeepWiki mcp.deepwiki.com · repo Pithus/bazaar · page 5 Frontend & Templates · fetched 2026-11-16 -->

# Frontend & Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazaar/front/forms.py](bazaar/front/forms.py)
- [bazaar/front/og.py](bazaar/front/og.py)
- [bazaar/front/utils.py](bazaar/front/utils.py)
- [bazaar/front/view.py](bazaar/front/view.py)

</details>



The Pithus frontend is a Django-based web application located in `bazaar/front/`. It provides a user-friendly interface for uploading APKs, searching the analysis database, and visualizing complex security reports. The frontend interacts heavily with **Elasticsearch** to retrieve analysis results and uses **Django-Q** to trigger asynchronous analysis tasks.

## Application Structure

The frontend logic is organized into standard Django components, supplemented by utility modules for data transformation and visualization.

*   **Views (`view.py`):** Orchestrates the request-response cycle, handling everything from the landing page to detailed analysis reports.
*   **Forms (`forms.py`):** Manages user input for search queries, file uploads, and YARA rule creation.
*   **Utilities (`utils.py`):** Contains helper functions for transforming Elasticsearch hits, calculating analysis status, and generating SVG maps.
*   **OG Card Generator (`og.py`):** A specialized module for generating dynamic OpenGraph preview images for social sharing.

### Core Data Flow

The following diagram illustrates how the frontend components interact with the backend services to serve a report.

**Frontend Request Flow**
```mermaid
graph TD
    User["User Browser"] -- "GET /report/&lt;sha256&gt;" --> RV["ReportView (view.py)"]
    RV -- "Check Cache" --> Cache["Django Cache"]
    RV -- "Query Report" --> ES_APK["Elasticsearch (APK Index)"]
    RV -- "Query Task Status" --> ES_TASK["Elasticsearch (Tasks Index)"]
    RV -- "Transform Data" --> Utils["utils.py"]
    Utils -- "Generate SVG" --> WorldMap["World Map (pygal)"]
    RV -- "Render" --> Tpl["report.html"]
    Tpl --> User
```
Sources: [bazaar/front/view.py:93-114](), [bazaar/front/utils.py:112-115]()

## Views & Forms

The primary entry point is the `HomeView`, which serves as both the landing page and the search results aggregator. It utilizes `SearchForm` to execute complex `query_string` searches against Elasticsearch, including aggregations for permissions, domains, and Android features.

For detailed analysis, `ReportView` fetches the full document from the `ELASTICSEARCH_APK_INDEX`. It also computes the current state of the analysis pipeline (running, success, or error) using `compute_status`.

For details, see [Views & Forms](#5.1).

**Key Entities**
| Class/Function | File | Description |
| :--- | :--- | :--- |
| `HomeView` | [bazaar/front/view.py:41-41]() | Handles the landing page and search result listing. |
| `ReportView` | [bazaar/front/view.py:93-93]() | Renders the full analysis report for a specific SHA256. |
| `SearchForm` | [bazaar/front/forms.py:59-59]() | Manages complex ES queries and result highlighting. |
| `SimilaritySearchForm` | [bazaar/front/forms.py:36-36]() | Facilitates searching for similar samples via `ssdeep` or `dexofuzzy`. |

Sources: [bazaar/front/view.py:41-93](), [bazaar/front/forms.py:36-59]()

## Templates & UI Components

The UI is built using Django's template engine with a modular structure. The `base.html` provides the skeleton, while `front/index.html` and `front/report.html` define the main views. The report page is highly fragmented into "modules" (e.g., `m_apkid.html`, `m_quark.html`) to maintain readability while displaying diverse data types like certificate details, tracker lists, and threat levels.

For details, see [Templates & UI Components](#5.2).

**System Mapping: UI to Code**
```mermaid
graph LR
    subgraph "Template Space"
        R["report.html"]
        M_Q["m_quark.html"]
        M_M["m_map.html"]
        M_A["m_apkid.html"]
    end

    subgraph "Logic Space"
        RV["ReportView"]
        GWM["generate_world_map"]
        CS["compute_status"]
    end

    RV -- "Context Data" --> R
    R -- "Include" --> M_Q
    R -- "Include" --> M_M
    R -- "Include" --> M_A
    GWM -- "SVG Output" --> M_M
    CS -- "Analysis State" --> R
```
Sources: [bazaar/front/view.py:114-119](), [bazaar/front/utils.py:95-109]()

## Static Assets

Static assets are managed in `bazaar/static/`. The project uses SCSS for styling, which is compiled into `project.css`. Icons are provided by Font Awesome and Nerd Fonts. A significant portion of the frontend interactivity, such as the genetic analysis dendrograms and similarity matrices, is powered by **D3.js** integration.

For details, see [Static Assets](#5.3).

**Asset Categories**
*   **Fonts:** Located in `bazaar/static/fonts/`, used by both the CSS and the `og.py` image generator.
*   **Images:** Base templates for dynamic cards like `card_w.png`.
*   **Visualization:** D3.js scripts for rendering call graphs and similarity trees.

Sources: [bazaar/front/og.py:100-105](), [bazaar/front/og.py:125-125]()

## Social Integration (OpenGraph)

Pithus includes a custom OpenGraph card generator in `bazaar/front/og.py`. When a report link is shared, the system generates a PNG image on-the-fly. This image includes:
1.  The APK icon (if available).
2.  A summary of permissions, activities, and services.
3.  A world map of server locations.
4.  VirusTotal detection ratios.

This is implemented using the **Pillow (PIL)** library to draw text and shapes onto a base template.

Sources: [bazaar/front/og.py:57-97](), [bazaar/front/og.py:158-167]()

---

