<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 10 Frontend Theming · fetched 2026-11-17 -->

# Frontend Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/developer.php](upload/admin/controller/common/developer.php)
- [upload/admin/controller/common/header.php](upload/admin/controller/common/header.php)
- [upload/admin/controller/design/banner.php](upload/admin/controller/design/banner.php)
- [upload/admin/controller/design/layout.php](upload/admin/controller/design/layout.php)
- [upload/admin/controller/design/seo_regex.php](upload/admin/controller/design/seo_regex.php)
- [upload/admin/controller/design/seo_url.php](upload/admin/controller/design/seo_url.php)
- [upload/admin/controller/task/admin/sass.php](upload/admin/controller/task/admin/sass.php)
- [upload/admin/controller/task/catalog/sass.php](upload/admin/controller/task/catalog/sass.php)
- [upload/admin/language/en-gb/common/dashboard.php](upload/admin/language/en-gb/common/dashboard.php)
- [upload/admin/language/en-gb/common/developer.php](upload/admin/language/en-gb/common/developer.php)
- [upload/admin/language/en-gb/design/layout.php](upload/admin/language/en-gb/design/layout.php)
- [upload/admin/language/en-gb/design/seo_regex.php](upload/admin/language/en-gb/design/seo_regex.php)
- [upload/admin/language/en-gb/design/seo_url.php](upload/admin/language/en-gb/design/seo_url.php)
- [upload/admin/language/en-gb/task/admin/sass.php](upload/admin/language/en-gb/task/admin/sass.php)
- [upload/admin/language/en-gb/task/catalog/sass.php](upload/admin/language/en-gb/task/catalog/sass.php)
- [upload/admin/model/design/seo_regex.php](upload/admin/model/design/seo_regex.php)
- [upload/admin/model/design/seo_url.php](upload/admin/model/design/seo_url.php)
- [upload/admin/view/javascript/common.js](upload/admin/view/javascript/common.js)
- [upload/admin/view/stylesheet/stylesheet.css](upload/admin/view/stylesheet/stylesheet.css)
- [upload/admin/view/template/common/developer.twig](upload/admin/view/template/common/developer.twig)
- [upload/admin/view/template/common/header.twig](upload/admin/view/template/common/header.twig)
- [upload/admin/view/template/design/seo_regex_form.twig](upload/admin/view/template/design/seo_regex_form.twig)
- [upload/admin/view/template/design/seo_regex_list.twig](upload/admin/view/template/design/seo_regex_list.twig)
- [upload/admin/view/template/design/seo_url_form.twig](upload/admin/view/template/design/seo_url_form.twig)
- [upload/catalog/controller/account/wishlist.php](upload/catalog/controller/account/wishlist.php)
- [upload/catalog/controller/checkout/cart.php](upload/catalog/controller/checkout/cart.php)
- [upload/catalog/controller/checkout/confirm.php](upload/catalog/controller/checkout/confirm.php)
- [upload/catalog/controller/common/cart.php](upload/catalog/controller/common/cart.php)
- [upload/catalog/controller/common/footer.php](upload/catalog/controller/common/footer.php)
- [upload/catalog/controller/common/header.php](upload/catalog/controller/common/header.php)
- [upload/catalog/controller/common/menu.php](upload/catalog/controller/common/menu.php)
- [upload/catalog/controller/startup/seo_url.php](upload/catalog/controller/startup/seo_url.php)
- [upload/catalog/model/checkout/cart.php](upload/catalog/model/checkout/cart.php)
- [upload/catalog/model/design/seo_url.php](upload/catalog/model/design/seo_url.php)
- [upload/catalog/view/javascript/common.js](upload/catalog/view/javascript/common.js)
- [upload/catalog/view/stylesheet/stylesheet.css](upload/catalog/view/stylesheet/stylesheet.css)
- [upload/extension/opencart/admin/language/en-gb/module/blog.php](upload/extension/opencart/admin/language/en-gb/module/blog.php)
- [upload/extension/opencart/admin/model/report/subscription.php](upload/extension/opencart/admin/model/report/subscription.php)
- [upload/extension/opencart/admin/view/template/module/blog.twig](upload/extension/opencart/admin/view/template/module/blog.twig)
- [upload/extension/opencart/catalog/controller/module/banner.php](upload/extension/opencart/catalog/controller/module/banner.php)
- [upload/extension/opencart/catalog/controller/module/bestseller.php](upload/extension/opencart/catalog/controller/module/bestseller.php)
- [upload/extension/opencart/catalog/controller/module/blog.php](upload/extension/opencart/catalog/controller/module/blog.php)
- [upload/extension/opencart/catalog/controller/module/featured.php](upload/extension/opencart/catalog/controller/module/featured.php)
- [upload/extension/opencart/catalog/controller/module/latest.php](upload/extension/opencart/catalog/controller/module/latest.php)
- [upload/extension/opencart/catalog/controller/module/special.php](upload/extension/opencart/catalog/controller/module/special.php)
- [upload/extension/opencart/catalog/language/en-gb/module/blog.php](upload/extension/opencart/catalog/language/en-gb/module/blog.php)
- [upload/extension/opencart/catalog/model/module/blog.php](upload/extension/opencart/catalog/model/module/blog.php)
- [upload/extension/opencart/catalog/view/template/module/banner.twig](upload/extension/opencart/catalog/view/template/module/banner.twig)
- [upload/extension/opencart/catalog/view/template/module/blog.twig](upload/extension/opencart/catalog/view/template/module/blog.twig)

</details>



## Purpose and Scope

This document details the OpenCart frontend theming system, focusing on how the storefront appearance is constructed, styled, and customized. It covers the Twig templating engine, SCSS-based styling, layout positions, SEO URL routing, and the developer tools provided to manage theme assets.

## Theme System Architecture

OpenCart's frontend follows an MVC (Model-View-Controller) pattern. The View layer is responsible for rendering the final HTML sent to the browser. This process involves a data flow from Controllers to Twig templates, managed by the `Template` engine.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual "Theming" space with the specific PHP classes and file structures used in the implementation.

```mermaid
flowchart TD
    subgraph "Logic & Data (Controller/Model)"
        C["Opencart\Catalog\Controller\*"]
        M["Opencart\Catalog\Model\Design\Layout"]
    end

    subgraph "View Rendering (Engine)"
        T["Opencart\System\Library\Template\Twig"]
        V["Loader::view()"]
    end

    subgraph "Assets (File System)"
        TW["catalog/view/template/*.twig"]
        SC["catalog/view/stylesheet/stylesheet.css"]
        JS["catalog/view/javascript/*.js"]
    end

    C -- "1. Prepares $data" --> V
    V -- "2. Invokes" --> T
    T -- "3. Parses" --> TW
    TW -- "4. Generates HTML" --> B["Browser"]
    B -- "5. Requests" --> SC
    B -- "6. Requests" --> JS
```

Sources:
- [upload/catalog/controller/checkout/cart.php:46]()
- [upload/catalog/controller/startup/seo_url.php:25]()
- [upload/admin/controller/common/header.php:101]()

## Templating with Twig

OpenCart uses **Twig** as its primary templating engine. This allows for a clean separation of PHP logic from HTML presentation.

### Template Data Flow
Controllers populate an associative `$data` array which is then extracted within the Twig file. For example, in the admin header, the controller sets variables like `title`, `styles`, and `links` [upload/admin/controller/common/header.php:20-25](), which are then rendered in the template [upload/admin/view/template/common/header.twig:6-22]().

### Common Storefront Components
- **Header**: Managed by `Opencart\Catalog\Controller\Common\Header`. It initializes document metadata, styles, and scripts [upload/catalog/controller/common/header.php:20-27]().
- **Layouts**: The `Layout` model determines which modules appear in which positions (Content Top, Content Bottom, Column Left, Column Right) based on the current route. For example, the cart page loads `common/column_left`, `common/column_right`, `common/content_top`, `common/content_bottom`, `common/footer`, and `common/header` [upload/catalog/controller/checkout/cart.php:39-44]().

Sources:
- [upload/admin/controller/common/header.php:16-102]()
- [upload/admin/view/template/common/header.twig:1-73]()
- [upload/catalog/controller/common/header.php:16-82]()
- [upload/catalog/controller/checkout/cart.php:39-44]()

## Styling and SCSS

OpenCart 4.x utilizes **Bootstrap 5** as its CSS framework [upload/catalog/view/stylesheet/stylesheet.css:4-7](). Styling is managed via SCSS (Sassy CSS), which is compiled into standard CSS.

### CSS Variables and Theme Colors
The system uses CSS variables defined in the `:root` selector to manage the color palette for both light and dark modes [upload/catalog/view/stylesheet/stylesheet.css:8-181]().

| Variable | Default Value (Light) | Purpose |
| :--- | :--- | :--- |
| `--bs-primary` | `#229ac8` | Primary brand color |
| `--bs-success` | `#198754` | Success/Confirmation states |
| `--bs-danger` | `#da4f49` | Error/Danger states |
| `--bs-body-bg` | `#fff` | Main background color |

### Developer Tools for SASS
Admin users with sufficient permissions can trigger a re-compilation of the SASS files through the **Developer Tools**. This process involves calling the `task/admin/sass` or `task/catalog/sass` controllers, which then execute a shell command to compile the SCSS into CSS [upload/admin/controller/task/admin/sass.php:10-22](), [upload/admin/controller/task/catalog/sass.php:10-22](). This regenerates `stylesheet.css` from `stylesheet.scss`.

Sources:
- [upload/catalog/view/stylesheet/stylesheet.css:1-181]()
- [upload/admin/controller/task/admin/sass.php:10-22]()
- [upload/admin/controller/task/catalog/sass.php:10-22]()

## SEO URL Routing

The `SeoUrl` startup controller is responsible for transforming user-friendly keywords into internal OpenCart routes.

### URL Decoding and Rewriting
When a request is received, the system checks the `_route_` parameter [upload/catalog/controller/startup/seo_url.php:36-40](). It queries the `seo_url` table to find a matching `key` and `value` for the provided keyword using `model_design_seo_url->getSeoUrlByKeyword()` [upload/catalog/controller/startup/seo_url.php:43-46]().

```mermaid
sequenceDiagram
    participant B as Browser
    participant S as "Opencart\Catalog\Controller\Startup\SeoUrl"
    participant M as "Opencart\Catalog\Model\Design\SeoUrl"
    participant C as Router

    B->>S: Request /iphone
    S->>M: getSeoUrlByKeyword('iphone')
    M-->>S: Return ['key' => 'product_id', 'value' => '42']
    S->>S: Set $_GET['product_id'] = 42
    S->>C: Set route = product/product
```

### SEO Regex
In addition to static keyword mapping, OpenCart supports **SEO Regex** for pattern-based URL matching. The `model_design_seo_regex->getSeoRegexes()` method retrieves defined regular expressions [upload/catalog/controller/startup/seo_url.php:29](). These regexes are then used to match and replace parts of the URL to determine the correct internal route [upload/catalog/controller/startup/seo_url.php:54-56](). This allows for dynamic URL structures that don't require individual database entries for every possible permutation.

Sources:
- [upload/catalog/controller/startup/seo_url.php:20-76]()
- [upload/catalog/model/design/seo_url.php:191-215]()
- [upload/admin/controller/design/seo_url.php:127-230]()
- [upload/catalog/controller/startup/seo_url.php:27-33]()

## Developer Tools and Caching

The Admin Dashboard provides a **Developer Tools** modal [upload/admin/controller/common/developer.php:10-22]() to manage frontend performance and theme development.

### Cache Management
Developers can clear various caches to see changes immediately:
- **Theme Cache**: Deletes compiled Twig templates in `DIR_CACHE . 'template/'` [upload/admin/controller/common/developer.php:87-112]().
- **SASS Cache**: Triggers a task to regenerate CSS from SCSS for both Catalog and Admin by calling `task/admin/sass` and `task/catalog/sass` [upload/admin/controller/common/developer.php:121-193]().
- **Vendor Autoloader**: Rebuilds the PHP autoloader file for storage-based vendor packages [upload/admin/controller/common/developer.php:202-270]().

### Translation Overrides
The **Language Editor** (`design/translation`) allows administrators to override default language strings directly from the database without modifying `.php` language files. These overrides are stored in the `translation` table and applied during the page render [upload/admin/model/design/translation.php:11-25]().

Sources:
- [upload/admin/controller/common/developer.php:57-112]()
- [upload/admin/controller/common/developer.php:121-193]()
- [upload/admin/controller/common/developer.php:202-270]()
- [upload/admin/model/design/translation.php:11-25]()

---

