<!-- source: DeepWiki mcp.deepwiki.com · repo ahujasid/mcp-for-blender · page 4 Asset & Generation Integrations · fetched 2026-11-19 -->

# Asset & Generation Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addon.py](addon.py)
- [src/blender_mcp/generation.py](src/blender_mcp/generation.py)

</details>



MCP for Blender integrates external asset libraries and generative AI 3D model providers, bridging natural language requests to remote APIs and local Blender importers. The system coordinates asset searching, downloading, material graph generation, and multi-provider asynchronous job polling.

This is a parent page. For deep technical details, implementation specifics, and API profiles, refer to the following child pages:
- [Asset Libraries (Poly Haven, Sketchfab, Poly Pizza)](#4.1)
- [3D Generation Providers](#4.2)
- [Premium Tier](#4.3)

---

## 4.1 Asset Libraries

The system integrates multiple external asset libraries—Poly Haven, Sketchfab, and Poly Pizza—allowing LLM clients to search models, textures, and HDRIs, and import them directly into the scene graph. The addon handles API request formatting, network headers via `REQ_HEADERS`, and local asset downloading. For Poly Pizza specifically, the add-on defines validation rules and API base endpoints to filter categories and licenses [addon.py:58-61]().

For details on search/download flows, API keys, material graph building, and custom attribution properties, see [Asset Libraries (Poly Haven, Sketchfab, Poly Pizza)](#4.1).

```mermaid
graph TD
    Client["LLM Client"] -->|Call search_assets tool| Server["src/blender_mcp/server.py"]
    Server -->|IPC Dispatch| Addon["addon.py"]
    Addon -->|HTTP GET req with REQ_HEADERS| PolyPizza["Poly Pizza API https://api.poly.pizza/v1.1"]
    Addon -->|_polypizza_category_id| Validation["Category & Licence Validation"]
    Addon -->|_polypizza_filter_params| QueryParams["Capitalized Query Filters"]

    style Client fill:none,stroke:#000,stroke-width:1px
    style Server fill:none,stroke:#000,stroke-width:1px
    style Addon fill:none,stroke:#000,stroke-width:1px
    style PolyPizza fill:none,stroke:#000,stroke-width:1px
    style Validation fill:none,stroke:#000,stroke-width:1px
    style QueryParams fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.1: Asset Search Routing and Code Entity Mapping*

Sources: `addon.py:58-61](), [src/blender_mcp/server.py:1-50]()`

---

## 4.2 3D Generation Providers

Text-to-3D and image-to-3D generation is consolidated into a unified asynchronous workflow managed by `src/blender_mcp/generation.py`. Rather than exposing disjointed provider tools, the system coordinates a three-step cycle: `submit`, poll until completion using the `Job` dataclass, and `import`. 

Supported backends include Tripo, Tencent Hunyuan3D, Hyper3D Rodin, Meshy, and World Labs world generators via `generate_gaussian_world` [src/blender_mcp/generation.py:1-55](). To prevent client timeouts from stranding paid generations, unfinished jobs are tracked on disk via `Pending` [src/blender_mcp/generation.py:142-149]() and can be resumed using job handles (`<provider>:<kind>:<ident>`) [src/blender_mcp/generation.py:107-118]().

For details on provider selection logic, job polling loops, import security, and API profiles, see [3D Generation Providers](#4.2).

```mermaid
graph TD
    LLM["generate_3d Tool Call"] -->|Invoke| Chooser["generation.choose_provider"]
    Chooser -->|Create Handle| Submitter["generation.Job.parse"]
    Submitter -->|Persist State| Disk["generation.Pending"]
    Submitter -->|Dispatch IPC| Addon["addon.py"]
    Addon -->|Poll API Task| ProviderAPI["MESHY_API_BASE / WORLDLABS_API_BASE"]
    ProviderAPI -->|Status Check| PollingLoop["generation.wait_and_import"]
    PollingLoop -->|Import Mesh| Scene["Blender Scene Graph"]

    style LLM fill:none,stroke:#000,stroke-width:1px
    style Chooser fill:none,stroke:#000,stroke-width:1px
    style Submitter fill:none,stroke:#000,stroke-width:1px
    style Disk fill:none,stroke:#000,stroke-width:1px
    style Addon fill:none,stroke:#000,stroke-width:1px
    style ProviderAPI fill:none,stroke:#000,stroke-width:1px
    style PollingLoop fill:none,stroke:#000,stroke-width:1px
    style Scene fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.2: Unified 3D Generation and Resumption Pipeline*

Sources: `src/blender_mcp/generation.py:1-149](), [addon.py:64-120]()`

---

## 4.3 Premium Tier

The Premium Tier provides access to managed backend proxy services, advanced generative models, and quota management. The server verifies activation states, handles license keys, and routes premium generation requests through secure endpoints.

For details on license key validation, `premium_hint.py`, proxy request handling, and generation guidance gating, see [Premium Tier](#4.3).

Sources: `src/blender_mcp/generation.py:43-52]()`

---

