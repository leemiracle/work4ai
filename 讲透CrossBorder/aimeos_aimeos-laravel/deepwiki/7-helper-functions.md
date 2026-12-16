<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 7 Helper Functions · fetched 2026-11-17 -->

# Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers.php](src/helpers.php)

</details>



This document provides a detailed overview of the global helper functions provided by the Aimeos Laravel e-commerce framework. These functions offer convenient shortcuts to frequently used functionality across the application, including routing, configuration access, and internationalization.

For information about Facades, which provide alternative, object-oriented access to Aimeos services, see [Facades](#8).

## Overview

Aimeos provides several global helper functions to simplify common operations across your application. These functions are designed to be simple to use while abstracting away the complexity of the underlying services.

```mermaid
graph TD
    subgraph "Application Code"
        RouteGen["Route Generation"]
        ConfigAccess["Configuration Access"]
        Translation["Translation/i18n"]
    end
    
    subgraph "Helper Functions"
        airoute["airoute()"]
        aiconfig["aiconfig()"]
        aitrans["aitrans()"]
        aitransplural["aitransplural()"]
    end
    
    subgraph "Aimeos Services"
        ContextObj["Context Object"]
        ConfigObj["Config Object"]
        I18nObj["I18n Object"]
        UrlGen["URL Generator"]
    end

    RouteGen --> airoute
    ConfigAccess --> aiconfig
    Translation --> aitrans
    Translation --> aitransplural
    
    airoute --> UrlGen
    aiconfig --> ConfigObj
    aitrans --> I18nObj
    aitransplural --> I18nObj
    
    ContextObj --> I18nObj
    ContextObj --> ConfigObj
```

Sources: [src/helpers.php:1-91]()

## Helper Function Details

The helper functions are defined in `src/helpers.php` and are globally available throughout your application.

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|-------------|
| `airoute()` | Generate URLs to named routes | Route name, parameters, absolute flag | URL string |
| `aiconfig()` | Get configuration values | Configuration key, default value | Configuration value |
| `aitrans()` | Translate singular text | Text, parameters, domain, locale | Translated string |
| `aitransplural()` | Translate plural forms | Singular, plural, number, parameters, domain, locale | Translated string |

Sources: [src/helpers.php:1-91]()

### Route Helpers

The `airoute()` function simplifies the generation of URLs for named routes while automatically preserving multi-shop parameters.

```mermaid
flowchart LR
    subgraph "airoute() Function"
        A["Call airoute()"] --> B["Get current route"]
        B --> C{"Is multi-shop enabled?"}
        C -->|"Yes"| D["Add site parameter"]
        C -->|"No"| E["Skip site parameter"]
        D --> F["Add locale & currency parameters"]
        E --> F
        F --> G["Generate route URL"]
    end
    
    subgraph "Parameters"
        P1["Name: route name"]
        P2["Parameters: array"]
        P3["Absolute: boolean"]
    end
    
    A --- P1
    A --- P2
    A --- P3
```

#### Usage Example

The `airoute()` function preserves the current site, locale, and currency parameters when generating URLs, which is essential for multi-shop environments:

```php
// Generate URL to the product detail page
$url = airoute('aimeos_shop_detail', ['d_prodid' => $productId]);
```

When called, `airoute()` automatically adds:
- `site` parameter from current request or configuration
- `locale` parameter from current request
- `currency` parameter from current request

#### Implementation Details

The function ensures that the site, locale, and currency parameters are preserved when generating URLs. It first checks if a current route exists and then adds these parameters if they aren't already provided.

Sources: [src/helpers.php:9-32]()

### Configuration Helpers

The `aiconfig()` function provides a convenient way to access Aimeos configuration values.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant aiconfig as "aiconfig() Function"
    participant AimeosConfig as "Aimeos Config Service"
    participant ConfigObj as "Configuration Object"
    
    App->>aiconfig: aiconfig(key, default)
    aiconfig->>AimeosConfig: app('aimeos.config')
    AimeosConfig->>ConfigObj: get()
    ConfigObj->>aiconfig: Config instance
    aiconfig->>ConfigObj: get(key, default)
    ConfigObj->>aiconfig: Configuration value
    aiconfig->>App: Return value
```

#### Usage Example

Retrieve configuration values using a dot-notation path:

```php
// Get the number of products per page with a default of 48
$limit = aiconfig('client/html/catalog/lists/size', 48);

// Get payment methods configuration
$paymentMethods = aiconfig('client/html/checkout/standard/payment/methods');
```

#### Implementation Details

The function provides a shortcut to the Aimeos configuration service, using Laravel's service container to access it.

Sources: [src/helpers.php:35-48]()

### Translation Helpers

Aimeos provides two translation helper functions:

1. `aitrans()` - For singular translations
2. `aitransplural()` - For translations with plural forms

```mermaid
graph TD
    subgraph "Translation Functions"
        aitrans["aitrans()"]
        aitransplural["aitransplural()"]
    end
    
    subgraph "Context Service"
        ContextGet["get()"]
    end
    
    subgraph "I18n System"
        i18n["i18n() Method"]
        dt["dt() - Domain Translation"]
        dn["dn() - Domain Translation with Plural"]
    end
    
    aitrans --> ContextGet
    aitransplural --> ContextGet
    ContextGet --> i18n
    i18n --> dt
    i18n --> dn
    aitrans --> dt
    aitransplural --> dn
    dt --> vsprintf["vsprintf() - Parameter Replacement"]
    dn --> vsprintf
```

#### Usage Examples

Singular translation:

```php
// Simple translation
$message = aitrans('Thank you for your order');

// Translation with parameter replacement
$message = aitrans('Hello %1$s', [$username], 'client');

// Translation with specific locale
$message = aitrans('Add to basket', [], 'client', 'en');
```

Plural translation:

```php
// Translate based on item count
$message = aitransplural(
    '%1$d product', // singular form
    '%1$d products', // plural form
    $count, // number to determine form
    [$count], // parameters for replacement
    'client', // domain
    'en' // locale (optional)
);
```

#### Implementation Details

Both translation functions access the i18n service through the Aimeos context:

1. `aitrans()` uses the `dt()` (domain translation) method
2. `aitransplural()` uses the `dn()` (domain translation with number/plural support) method

The functions automatically handle parameter replacement using `vsprintf()`.

Sources: [src/helpers.php:51-90]()

## Helper Function Integration

The following diagram illustrates how the helper functions integrate with the larger Aimeos architecture:

```mermaid
graph TD
    subgraph "Application Code"
        Controller["Controller"]
        View["View/Templates"]
        Model["Model/Service"]
    end
    
    subgraph "Helper Functions"
        airoute["airoute()"]
        aiconfig["aiconfig()"]
        aitrans["aitrans()"]
        aitransplural["aitransplural()"]
    end
    
    subgraph "Core Systems"
        Context["Context System"]
        Config["Configuration System"]
        I18n["Internationalization"]
        Routes["Route System"]
    end
    
    Controller --> airoute
    Controller --> aiconfig
    Controller --> aitrans
    Controller --> aitransplural
    
    View --> airoute
    View --> aiconfig
    View --> aitrans
    View --> aitransplural
    
    Model --> aiconfig
    
    airoute --> Routes
    aiconfig --> Config
    aitrans --> I18n
    aitransplural --> I18n
    
    Context --> Config
    Context --> I18n
```

Sources: [src/helpers.php:1-91]()

## Best Practices

When using the Aimeos helper functions, consider the following best practices:

1. **Route Generation**: Use `airoute()` instead of Laravel's `route()` function when generating URLs within the Aimeos shop to ensure that multi-shop parameters are preserved.

2. **Configuration Access**: 
   - Use `aiconfig()` for accessing Aimeos-specific configuration values
   - For Laravel configuration, continue using Laravel's `config()` helper

3. **Translations**:
   - Use `aitrans()` for simple translations
   - Use `aitransplural()` when dealing with content that requires different forms based on quantity
   - Always specify the translation domain (typically 'client' for frontend and 'admin' for backend)

4. **Performance Consideration**: For high-frequency code paths, consider caching the values returned by these helper functions to reduce overhead.

Sources: [src/helpers.php:1-91]()

## Related Topics

For more information about related systems, see:

- [Context System](#3.1) - Details about the Context system which powers the translation and configuration helpers
- [Internationalization](#3.4) - In-depth information about the internationalization system
- [Facades](#8) - Object-oriented alternatives to helper functions
- [Configuration System](#3.3) - Details about how configuration works across the application

---

