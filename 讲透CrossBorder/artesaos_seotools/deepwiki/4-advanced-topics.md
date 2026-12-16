<!-- source: DeepWiki mcp.deepwiki.com · repo artesaos/seotools · page 4 Advanced Topics · fetched 2026-11-17 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/SEOTools/Integrations/Inertia.php](src/SEOTools/Integrations/Inertia.php)
- [src/SEOTools/SEOTools.php](src/SEOTools/SEOTools.php)
- [src/resources/config/seotools.php](src/resources/config/seotools.php)

</details>



This page covers three features that go beyond basic SEO tag generation: the Inertia.js adapter for SPA compatibility, the `SEOTools` trait and `SEOFriendly` interface for cleaner controller and model integration, and the `Macroable` trait for extending the `SEOTools` class with custom methods.

For documentation on the five core subsystems (meta tags, Open Graph, Twitter Cards, JSON-LD), see the Usage Guide [3](). For the underlying contracts, facades, and service provider wiring, see Architecture & Internals [5]().

---

## Inertia.js Integration

By default, `SEOTools::generate()` produces standard HTML tags. When using Inertia.js for SPA-style navigation, the browser does not perform full page reloads, so standard `<head>` tags are not re-evaluated. Inertia requires head elements to carry an `inertia` attribute so it can manage them during client-side transitions.

### How It Works

The `Inertia` class at [src/SEOTools/Integrations/Inertia.php]() provides a single method, `convertHeadToInertiaStyle`, which post-processes the generated HTML string. It applies a regex replacement that prepends the string `inertia` to the opening tag of every `<meta>`, `<script>`, `<title>`, and `<link>` element.

[src/SEOTools/Integrations/Inertia.php:9-15]()

The pattern used is `/<(meta|script|title|link)/`, replaced with `<$1 inertia`. This means every relevant tag in the output gains an `inertia` attribute, which Inertia.js uses to track and swap head elements during navigation.

This post-processing runs inside `SEOTools::generate()` [src/SEOTools/SEOTools.php:127-144](). After all subsystem HTML is concatenated, the method checks `config('seotools.inertia')`. If it is `true`, it instantiates `Inertia` via the service container and calls `convertHeadToInertiaStyle` on the combined output.

### Enabling the Adapter

Set the `SEO_TOOLS_INERTIA` environment variable to `true` in your `.env` file:

```
SEO_TOOLS_INERTIA=true
```

The config key is defined in [src/resources/config/seotools.php:7]():

```
'inertia' => env('SEO_TOOLS_INERTIA', false),
```

When enabled, all output from `SEO::generate()` (or `app('seotools')->generate()`) will have Inertia-style attributes added. Individual subsystem `generate()` calls (e.g., `SEOMeta::generate()`) are **not** affected — the transformation only applies through the unified `SEOTools::generate()` method.

### Transformation Example

| Before | After |
|---|---|
| `<meta name="description" ...>` | `<meta inertia name="description" ...>` |
| `<title>Page Title</title>` | `<title inertia>Page Title</title>` |
| `<script type="application/ld+json">` | `<script inertia type="application/ld+json">` |
| `<link rel="canonical" ...>` | `<link inertia rel="canonical" ...>` |

**Diagram: Inertia adapter data flow**

```mermaid
sequenceDiagram
    participant C as "Controller"
    participant ST as "SEOTools::generate()"
    participant SUB as "Subsystem generate() calls"
    participant INR as "Inertia::convertHeadToInertiaStyle()"
    participant V as "Blade View"

    C->>ST: "generate()"
    ST->>SUB: "metatags()->generate()"
    ST->>SUB: "opengraph()->generate()"
    ST->>SUB: "twitter()->generate()"
    ST->>SUB: "jsonLdMulti()->generate()"
    SUB-->>ST: "raw HTML string"
    ST->>ST: "config('seotools.inertia') === true?"
    alt "inertia enabled"
        ST->>INR: "convertHeadToInertiaStyle(html)"
        INR-->>ST: "html with inertia attributes"
    end
    ST-->>V: "final HTML"
```

Sources: [src/SEOTools/SEOTools.php:127-144](), [src/SEOTools/Integrations/Inertia.php:1-16](), [src/resources/config/seotools.php:7]()

---

## SEOTools Trait & SEOFriendly Interface

### The `SEOTools` Trait

The `SEOTools` trait (located at `src/SEOTools/Traits/SEOTools.php`) provides a `seo()` helper method for use inside controller classes. Instead of importing and calling a facade or the `app()` helper directly, a controller using this trait can call `$this->seo()` to get the `SEOTools` service instance.

**Usage in a controller:**

```php
use Artesaos\SEOTools\Traits\SEOTools as SEOToolsTrait;

class ArticleController extends Controller
{
    use SEOToolsTrait;

    public function show($id)
    {
        $this->seo()->setTitle('Article Title');
        $this->seo()->setDescription('Article description');
        $this->seo()->opengraph()->setUrl('http://example.com/article');
        $this->seo()->twitter()->setSite('@handle');
        $this->seo()->jsonLd()->setType('Article');
    }
}
```

The `seo()` method resolves the `seotools` binding from the Laravel service container. It is identical to calling `app('seotools')` but is more ergonomic in class contexts where `$this` is available.

### The `SEOFriendly` Interface

The `SEOFriendly` contract (located at `src/SEOTools/Contracts/SEOFriendly.php`) defines a single method:

```php
public function loadSEO(): void;
```

Implementing this interface on a model or entity class allows it to self-describe its SEO data. The controller then delegates SEO population to the model, keeping controllers thin.

**Example pattern:**

```php
// In a model or DTO
class Article implements SEOFriendly
{
    public function loadSEO(): void
    {
        app('seotools')->setTitle($this->title);
        app('seotools')->setDescription($this->excerpt);
    }
}

// In a controller using the trait
class ArticleController extends Controller
{
    use SEOToolsTrait;

    public function show(Article $article)
    {
        $article->loadSEO();
        return view('articles.show', compact('article'));
    }
}
```

### How They Work Together

**Diagram: Trait and Interface class relationships**

```mermaid
classDiagram
    class SEOToolsTrait {
        +seo() SEOToolsContract
    }
    class SEOFriendlyContract {
        <<interface>>
        +loadSEO() void
    }
    class SEOToolsContract {
        <<interface>>
        +setTitle(title)
        +setDescription(description)
        +setCanonical(url)
        +addImages(urls)
        +metatags() MetaTags
        +opengraph() OpenGraph
        +twitter() TwitterCards
        +jsonLd() JsonLd
    }
    class SEOTools {
        +setTitle(title)
        +setDescription(description)
        +generate(minify)
    }
    class ArticleController {
        +show(id)
    }
    class Article {
        +loadSEO() void
    }

    ArticleController --> SEOToolsTrait : "uses"
    Article --> SEOFriendlyContract : "implements"
    SEOToolsTrait --> SEOToolsContract : "resolves via app()"
    SEOToolsContract <|.. SEOTools : "implements"
    Article ..> SEOToolsContract : "calls app('seotools')"
```

| Component | File | Role |
|---|---|---|
| `SEOTools` trait | `src/SEOTools/Traits/SEOTools.php` | Provides `$this->seo()` in controllers |
| `SEOFriendly` contract | `src/SEOTools/Contracts/SEOFriendly.php` | Enforces `loadSEO()` on model/entity classes |
| `SEOTools` class | `src/SEOTools/SEOTools.php` | The concrete service resolved by `seo()` |

Sources: [README.md:428-455](), [src/SEOTools/SEOTools.php:1-145]()

---

## Extending with Macros

The `SEOTools` class uses Laravel's `Macroable` trait [src/SEOTools/SEOTools.php:16](), which means you can attach new methods to it at runtime without modifying the class itself.

### Registering a Macro

Macros should be registered in a service provider's `boot()` method — typically `AppServiceProvider` or a dedicated provider.

```php
use Artesaos\SEOTools\Facades\SEOTools;
use Artesaos\SEOTools\Facades\SEOMeta;
use Artesaos\SEOTools\Facades\OpenGraph;

// In AppServiceProvider::boot()
SEOTools::macro('webPage', function (string $title, string $description) {
    SEOMeta::setTitle($title);
    SEOMeta::setDescription($description);
    SEOMeta::setCanonical('http://current.url.com');
    OpenGraph::setDescription($description);
    OpenGraph::setTitle($title);
    OpenGraph::setUrl('http://current.url.com');
    OpenGraph::addProperty('type', 'webpage');
});
```

Once registered, the macro is callable on the `SEOTools` facade (or any resolved instance) like a regular method:

```php
// In a controller
SEOTools::webPage('Page Title', 'Page description.');
```

### Where Macros Are Available

`Macroable` is applied only to the `SEOTools` orchestrator class. The individual subsystems (`SEOMeta`, `OpenGraph`, `TwitterCards`, `JsonLd`, `JsonLdMulti`) do not include the `Macroable` trait, so macros cannot be registered directly on those classes.

### Macro Dispatch Flow

**Diagram: Macro call resolution through `Macroable`**

```mermaid
flowchart TD
    A["SEOTools::webPage(title, description)"]
    B["Facade __callStatic()"]
    C["SEOTools instance __call()"]
    D["Macroable: macro exists?"]
    E["Execute macro closure"]
    F["BadMethodCallException"]

    A --> B
    B --> C
    C --> D
    D -->|"yes"| E
    D -->|"no"| F
    E --> G["SEOMeta::setTitle()"]
    E --> H["SEOMeta::setDescription()"]
    E --> I["OpenGraph::setTitle()"]
    E --> J["OpenGraph::setDescription()"]
```

### Practical Notes

| Consideration | Detail |
|---|---|
| Registration location | `AppServiceProvider::boot()` or a dedicated `SeoMacroServiceProvider` |
| Facade vs. instance | Macros registered via the facade work on all resolved instances |
| Lumen compatibility | Facades are not available in Lumen; register and call macros via `app('seotools')` |
| Macro scope | `$this` inside the macro closure refers to the `SEOTools` instance, giving access to `$this->metatags()`, `$this->opengraph()`, etc. |

Sources: [src/SEOTools/SEOTools.php:16](), [README.md:526-544]()

---

