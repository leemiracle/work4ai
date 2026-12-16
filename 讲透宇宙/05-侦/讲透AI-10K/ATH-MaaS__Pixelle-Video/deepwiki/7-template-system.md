<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 7 Template System · fetched 2026-11-19 -->

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user-guide/templates.md](docs/en/user-guide/templates.md)
- [docs/zh/user-guide/templates.md](docs/zh/user-guide/templates.md)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [templates/1080x1920/image_excerpt.html](templates/1080x1920/image_excerpt.html)
- [templates/1080x1920/image_health_preservation.html](templates/1080x1920/image_health_preservation.html)
- [templates/1080x1920/image_life_insights_light.html](templates/1080x1920/image_life_insights_light.html)
- [templates/1920x1080/image_book.html](templates/1920x1080/image_book.html)
- [web/app.py](web/app.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)

</details>



The Template System in Pixelle-Video is an HTML-based rendering engine that defines the visual layout, typography, and composition of every video frame. By utilizing standard web technologies (HTML/CSS), the system allows for high-fidelity overlays, complex text styling, and dynamic positioning of AI-generated media.

Templates serve as the "blueprint" for the `HTMLFrameGenerator`, which uses a headless browser to render these layouts into high-resolution images that form the visual basis of the final video segments [web/i18n/locales/en_US.json:86-87]().

### Template Categories

Templates are categorized by their media requirements, indicated by their filename prefix. This prefix informs the generation pipeline whether it needs to invoke AI media services (like ComfyUI) or simply render text [docs/en/user-guide/templates.md:287-302]().

| Prefix | Type | Description | Generation Cost |
| :--- | :--- | :--- | :--- |
| `static_` | **Static Style** | Uses built-in CSS/HTML styles. No AI media generated. | ⚡ Fast / Low |
| `image_` | **Image Gen** | AI generates a background image based on the narration. | 🖼️ Medium |
| `video_` | **Video Gen** | AI generates a background video clip for the segment. | 🎬 High |

**Sources:** [docs/en/user-guide/templates.md:287-302](), [web/i18n/locales/en_US.json:90-95]()

### Resolution & Directory Structure

Templates are organized into subdirectories based on their target resolution. The system automatically detects these directories to determine the final video aspect ratio [pixelle_video/utils/template_util.py:33-52]().

```text
templates/
├── 1080x1920/      # Portrait (Shorts, TikTok, Reels)
│   ├── image_default.html
│   └── static_modern.html
├── 1920x1080/      # Landscape (YouTube, Bilibili)
│   └── image_film.html
└── 1080x1080/      # Square (Instagram, Feed)
    └── image_minimal.html
```

**Sources:** [pixelle_video/utils/template_util.py:91-118](), [docs/en/user-guide/templates.md:304-316]()

### System Data Flow

The following diagram illustrates how the `Template System` bridges the gap between high-level user intent and the low-level rendering code.

**Template Pipeline Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["Topic/Script"] --> B["Narration Split"]
        B --> C["Visual Style Choice"]
    end

    subgraph "Code Entity Space (System Logic)"
        C --> D["template_util.py"]
        D -- "Discovers" --> E["templates/WIDTHxHEIGHT/*.html"]
        
        F["StoryboardFrame"] -- "Context" --> G["HTMLFrameGenerator"]
        E -- "HTML Template" --> G
        
        G -- "Playwright Render" --> H["Frame Image (PNG)"]
        H --> I["VideoService.concat_videos"]
    end

    style D stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [pixelle_video/utils/template_util.py:121-142](), [web/i18n/locales/en_US.json:86-87]()

### Template DSL and Placeholders

Templates use a Jinja2-inspired syntax for dynamic content. Placeholders defined in the HTML are automatically populated by the generation pipeline using data from the `StoryboardFrame` [docs/en/user-guide/templates.md:329-336]().

*   `{{ text }}`: The current narration text for the frame.
*   `{{ title }}`: The overall video title.
*   `{{ image }}`: The path to the AI-generated image or video asset.
*   `{{ name:type=default }}`: Custom parameters (e.g., `{{ author=Pixelle.AI }}`) [templates/1080x1920/image_excerpt.html:135]().

**Template Metadata**
Templates can also declare required media dimensions using meta tags, ensuring that AI-generated assets perfectly fit the layout:
```html
<meta name="template:media-width" content="1024">
<meta name="template:media-height" content="1024">
```
**Sources:** [templates/1080x1920/image_excerpt.html:6-7](), [docs/en/user-guide/templates.md:339-370]()

### Rendering Architecture

The rendering process maps template entities to the underlying `Playwright` browser instance.

**Rendering Entity Mapping**
```mermaid
graph LR
    subgraph "Template Definition"
        T1["HTML Structure"]
        T2["CSS Styling"]
        T3["DSL Placeholders"]
    end

    subgraph "HTMLFrameGenerator (Rendering Engine)"
        R1["Jinja2.render()"]
        R2["Headless Browser (Chromium)"]
        R3["Screenshot API"]
    end

    T1 --> R1
    T3 --> R1
    R1 -- "Final HTML" --> R2
    T2 -- "Applied Styles" --> R2
    R2 --> R3
    R3 -- "Output" --> IMG["frame_0001.png"]
```
**Sources:** [web/i18n/locales/en_US.json:87](), [pixelle_video/utils/template_util.py:173-188]()

---

### Detailed Documentation

For specific information on templates, please refer to the following child pages:

*   **[Built-in Template Gallery](#7.1)**
    A visual catalog of all included templates for 1080x1920, 1920x1080, and 1080x1080 resolutions, including their style descriptions and use cases.
*   **[Custom Template Development](#7.2)**
    A technical guide for developers on creating new templates, including CSS best practices, using the Template DSL, and configuring font support for Playwright.

---

