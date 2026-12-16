<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 15 Frontend Templating and Styling · fetched 2026-11-17 -->

# Frontend Templating and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/woocommerce/assets/images/address-autocomplete/google.svg](plugins/woocommerce/assets/images/address-autocomplete/google.svg)
- [plugins/woocommerce/client/legacy/css/_mixins.scss](plugins/woocommerce/client/legacy/css/_mixins.scss)
- [plugins/woocommerce/client/legacy/css/_variables.scss](plugins/woocommerce/client/legacy/css/_variables.scss)
- [plugins/woocommerce/client/legacy/css/address-autocomplete.scss](plugins/woocommerce/client/legacy/css/address-autocomplete.scss)
- [plugins/woocommerce/client/legacy/css/forms.scss](plugins/woocommerce/client/legacy/css/forms.scss)
- [plugins/woocommerce/client/legacy/css/photoswipe/default-skin/default-skin.css](plugins/woocommerce/client/legacy/css/photoswipe/default-skin/default-skin.css)
- [plugins/woocommerce/client/legacy/css/select2.scss](plugins/woocommerce/client/legacy/css/select2.scss)
- [plugins/woocommerce/client/legacy/css/twenty-nineteen.scss](plugins/woocommerce/client/legacy/css/twenty-nineteen.scss)
- [plugins/woocommerce/client/legacy/css/twenty-seventeen.scss](plugins/woocommerce/client/legacy/css/twenty-seventeen.scss)
- [plugins/woocommerce/client/legacy/css/twenty-twenty-one.scss](plugins/woocommerce/client/legacy/css/twenty-twenty-one.scss)
- [plugins/woocommerce/client/legacy/css/twenty-twenty-three.scss](plugins/woocommerce/client/legacy/css/twenty-twenty-three.scss)
- [plugins/woocommerce/client/legacy/css/twenty-twenty-two.scss](plugins/woocommerce/client/legacy/css/twenty-twenty-two.scss)
- [plugins/woocommerce/client/legacy/css/twenty-twenty.scss](plugins/woocommerce/client/legacy/css/twenty-twenty.scss)
- [plugins/woocommerce/client/legacy/css/woocommerce-blocktheme.scss](plugins/woocommerce/client/legacy/css/woocommerce-blocktheme.scss)
- [plugins/woocommerce/client/legacy/css/woocommerce-layout.scss](plugins/woocommerce/client/legacy/css/woocommerce-layout.scss)
- [plugins/woocommerce/client/legacy/css/woocommerce.scss](plugins/woocommerce/client/legacy/css/woocommerce.scss)
- [plugins/woocommerce/client/legacy/js/frontend/a8c-address-autocomplete-service.js](plugins/woocommerce/client/legacy/js/frontend/a8c-address-autocomplete-service.js)
- [plugins/woocommerce/client/legacy/js/frontend/add-to-cart.js](plugins/woocommerce/client/legacy/js/frontend/add-to-cart.js)
- [plugins/woocommerce/client/legacy/js/frontend/address-autocomplete.js](plugins/woocommerce/client/legacy/js/frontend/address-autocomplete.js)
- [plugins/woocommerce/client/legacy/js/frontend/cart-fragments.js](plugins/woocommerce/client/legacy/js/frontend/cart-fragments.js)
- [plugins/woocommerce/client/legacy/js/frontend/cart.js](plugins/woocommerce/client/legacy/js/frontend/cart.js)
- [plugins/woocommerce/client/legacy/js/frontend/checkout.js](plugins/woocommerce/client/legacy/js/frontend/checkout.js)
- [plugins/woocommerce/client/legacy/js/frontend/geolocation.js](plugins/woocommerce/client/legacy/js/frontend/geolocation.js)
- [plugins/woocommerce/client/legacy/js/frontend/single-product.js](plugins/woocommerce/client/legacy/js/frontend/single-product.js)
- [plugins/woocommerce/client/legacy/js/frontend/test/address-autocomplete.js](plugins/woocommerce/client/legacy/js/frontend/test/address-autocomplete.js)
- [plugins/woocommerce/client/legacy/js/frontend/woocommerce.js](plugins/woocommerce/client/legacy/js/frontend/woocommerce.js)
- [plugins/woocommerce/includes/abstracts/abstract-wc-address-provider.php](plugins/woocommerce/includes/abstracts/abstract-wc-address-provider.php)
- [plugins/woocommerce/includes/class-wc-frontend-scripts.php](plugins/woocommerce/includes/class-wc-frontend-scripts.php)
- [plugins/woocommerce/includes/wc-template-functions.php](plugins/woocommerce/includes/wc-template-functions.php)
- [plugins/woocommerce/includes/wc-template-hooks.php](plugins/woocommerce/includes/wc-template-hooks.php)
- [plugins/woocommerce/src/Blocks/BlockTypes/ProductResultsCount.php](plugins/woocommerce/src/Blocks/BlockTypes/ProductResultsCount.php)
- [plugins/woocommerce/src/Internal/AddressProvider/AbstractAutomatticAddressProvider.php](plugins/woocommerce/src/Internal/AddressProvider/AbstractAutomatticAddressProvider.php)
- [plugins/woocommerce/src/Internal/AddressProvider/AddressProviderController.php](plugins/woocommerce/src/Internal/AddressProvider/AddressProviderController.php)
- [plugins/woocommerce/src/StoreApi/Utilities/JsonWebToken.php](plugins/woocommerce/src/StoreApi/Utilities/JsonWebToken.php)
- [plugins/woocommerce/templates/cart/cart.php](plugins/woocommerce/templates/cart/cart.php)
- [plugins/woocommerce/templates/cart/mini-cart.php](plugins/woocommerce/templates/cart/mini-cart.php)
- [plugins/woocommerce/templates/loop/result-count.php](plugins/woocommerce/templates/loop/result-count.php)
- [plugins/woocommerce/templates/single-product/photoswipe.php](plugins/woocommerce/templates/single-product/photoswipe.php)
- [plugins/woocommerce/templates/single-product/product-image.php](plugins/woocommerce/templates/single-product/product-image.php)
- [plugins/woocommerce/tests/legacy/unit-tests/templates/functions.php](plugins/woocommerce/tests/legacy/unit-tests/templates/functions.php)
- [plugins/woocommerce/tests/php/src/Database/StoreNoticeOnThemeSwitch.php](plugins/woocommerce/tests/php/src/Database/StoreNoticeOnThemeSwitch.php)
- [plugins/woocommerce/tests/php/src/Internal/AddressProvider/AbstractAutomatticAddressProviderTest.php](plugins/woocommerce/tests/php/src/Internal/AddressProvider/AbstractAutomatticAddressProviderTest.php)
- [plugins/woocommerce/tests/php/src/Internal/AddressProvider/AddressProviderControllerTest.php](plugins/woocommerce/tests/php/src/Internal/AddressProvider/AddressProviderControllerTest.php)

</details>



The WooCommerce frontend system is a hybrid architecture that supports classic PHP-based templates, legacy jQuery-driven interactivity, and modern block-based components. This system manages how product data, cart, and checkout flows are rendered to the customer, while ensuring compatibility across a vast ecosystem of WordPress themes.

## Architecture Overview

WooCommerce uses a sophisticated template loading mechanism that allows themes to override default plugin views. The frontend experience is powered by a combination of server-side hooks and client-side scripts managed by the `WC_Frontend_Scripts` class.

### Core Components and Relationships

The following diagram illustrates how the templating system bridges the gap between core PHP logic and the frontend output.

**Templating and Styling Data Flow**
```mermaid
graph TD
    subgraph "Server Space (PHP)"
        A["wc_template_redirect()"] --> B["Template Loader"]
        B --> C["wc-template-functions.php"]
        C --> D["wc-template-hooks.php"]
        E["WC_Frontend_Scripts"] --> F["Style Registration"]
        E --> G["Script Enqueuing"]
    end

    subgraph "Template Space (HTML/PHP)"
        H["/templates/cart/cart.php"]
        I["/templates/single-product.php"]
    end

    subgraph "Client Space (JS/CSS)"
        J["legacy/js/frontend/checkout.js"]
        K["legacy/css/woocommerce.scss"]
        L["Address Autocomplete JS"]
    end

    B -.-> H
    B -.-> I
    G --> J
    G --> L
    F --> K
```
Sources: [plugins/woocommerce/includes/wc-template-functions.php:27-94](), [plugins/woocommerce/includes/class-wc-frontend-scripts.php:29-60]()

## Template System

The templating system relies on `wc_template_redirect()` to handle core logic before content is output, such as redirecting empty checkouts or handling customer logout [plugins/woocommerce/includes/wc-template-functions.php:27-58](). It also manages the global `$product` object via `wc_setup_product_data()` when the WordPress loop iterates over product post types [plugins/woocommerce/includes/wc-template-functions.php:160-175]().

### Template Overrides
Templates are located in the `/templates/` directory and can be overridden by placing a copy in the theme's `woocommerce/` folder. For example, the cart is rendered via `cart/cart.php` [plugins/woocommerce/templates/cart/cart.php:1-18]().

For details, see [Template Functions and Hooks](#15.1).

## Styling and Themes

WooCommerce provides base styles that are conditionally loaded based on the active theme. Styling is organized into several key stylesheets:
*   **General Layout**: `woocommerce-layout.css` handles structural elements [plugins/woocommerce/includes/class-wc-frontend-scripts.php:80-86]().
*   **Theme Compatibility**: Specialized SCSS files exist for default WordPress themes like Twenty Twenty-Two [plugins/woocommerce/client/legacy/css/twenty-twenty-two.scss:1-37]() and Twenty Twenty-Three [plugins/woocommerce/client/legacy/css/twenty-twenty-three.scss:17-29]().
*   **Block Themes**: Modern block-based themes use `woocommerce-blocktheme.css` to ensure consistent spacing and layout [plugins/woocommerce/client/legacy/css/woocommerce-blocktheme.scss:11-19]().

### CSS Variable System
The system uses a set of SCSS variables (e.g., `$primary`, `$secondary`, `$highlight`) that are exported as CSS custom properties (e.g., `--wc-primary`) to allow for easy skinning [plugins/woocommerce/client/legacy/css/_variables.scss:5-61]().

## Legacy Frontend JavaScript

While WooCommerce is moving towards blocks, much of the frontend interactivity still relies on a robust library of jQuery-based scripts. These scripts handle complex client-side states:
*   **Checkout**: `checkout.js` manages field validation, payment method selection, and the AJAX-based order submission [plugins/woocommerce/client/legacy/js/frontend/checkout.js:119-165]().
*   **Cart**: `cart.js` handles shipping calculators and coupon application [plugins/woocommerce/client/legacy/js/frontend/cart.js:239-248]().
*   **Single Product**: `single-product.js` manages product tabs, star ratings, and the photo gallery [plugins/woocommerce/client/legacy/js/frontend/single-product.js:9-46]().

For details, see [Legacy Frontend JavaScript](#15.2).

## Address Autocomplete

The Address Autocomplete feature enhances the checkout experience by providing real-time address suggestions. It is orchestrated by the `AddressProviderController` [plugins/woocommerce/src/Internal/AddressProvider/AddressProviderController.php]().

**Address Autocomplete Architecture**
```mermaid
graph LR
    subgraph "Backend"
        APC["AddressProviderController"]
        AAPA["AbstractAutomatticAddressProvider"]
        JWT["JsonWebToken Utility"]
    end

    subgraph "Frontend"
        AAJS["address-autocomplete.js"]
        A8CJS["a8c-address-autocomplete-service.js"]
    end

    AAJS --> APC
    APC --> AAPA
    AAPA --> JWT
    AAJS --> A8CJS
```
Sources: [plugins/woocommerce/src/Internal/AddressProvider/AddressProviderController.php](), [plugins/woocommerce/src/StoreApi/Utilities/JsonWebToken.php]()

This system uses JWT tokens for secure communication with address providers and provides a unified interface for different autocomplete services.

For details, see [Address Autocomplete](#15.3).

---
*   [Template Functions and Hooks](#15.1)
*   [Legacy Frontend JavaScript](#15.2)
*   [Address Autocomplete](#15.3)

---

