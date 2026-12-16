<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 11 Blocks and Gutenberg Integration · fetched 2026-11-17 -->

# Blocks and Gutenberg Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pnpmfile.cjs](.pnpmfile.cjs)
- [.syncpackrc](.syncpackrc)
- [changelog.txt](changelog.txt)
- [package.json](package.json)
- [packages/php/email-editor/changelog.md](packages/php/email-editor/changelog.md)
- [packages/php/email-editor/composer.json](packages/php/email-editor/composer.json)
- [packages/php/email-editor/composer.lock](packages/php/email-editor/composer.lock)
- [plugins/woocommerce/.gitignore](plugins/woocommerce/.gitignore)
- [plugins/woocommerce/bin/composer/mozart/composer.lock](plugins/woocommerce/bin/composer/mozart/composer.lock)
- [plugins/woocommerce/bin/composer/phpcs/composer.lock](plugins/woocommerce/bin/composer/phpcs/composer.lock)
- [plugins/woocommerce/bin/composer/phpunit/composer.lock](plugins/woocommerce/bin/composer/phpunit/composer.lock)
- [plugins/woocommerce/bin/composer/wp/composer.lock](plugins/woocommerce/bin/composer/wp/composer.lock)
- [plugins/woocommerce/client/admin/package.json](plugins/woocommerce/client/admin/package.json)
- [plugins/woocommerce/client/admin/webpack.config.js](plugins/woocommerce/client/admin/webpack.config.js)
- [plugins/woocommerce/client/blocks/assets/js/atomic/utils/render-parent-block.tsx](plugins/woocommerce/client/blocks/assets/js/atomic/utils/render-parent-block.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/accordion/accordion-group/index.js](plugins/woocommerce/client/blocks/assets/js/blocks/accordion/accordion-group/index.js)
- [plugins/woocommerce/client/blocks/assets/js/blocks/cart/frontend.js](plugins/woocommerce/client/blocks/assets/js/blocks/cart/frontend.js)
- [plugins/woocommerce/client/blocks/assets/js/blocks/cart/index.js](plugins/woocommerce/client/blocks/assets/js/blocks/cart/index.js)
- [plugins/woocommerce/client/blocks/assets/js/blocks/checkout/frontend.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/checkout/frontend.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/filter-wrapper/block.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/filter-wrapper/block.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/filter-wrapper/frontend.ts](plugins/woocommerce/client/blocks/assets/js/blocks/filter-wrapper/frontend.ts)
- [plugins/woocommerce/client/blocks/assets/js/blocks/mini-cart/mini-cart-contents/index.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/mini-cart/mini-cart-contents/index.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-details/block.json](plugins/woocommerce/client/blocks/assets/js/blocks/product-details/block.json)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-details/edit.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-details/edit.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-details/fixture/index.ts](plugins/woocommerce/client/blocks/assets/js/blocks/product-details/fixture/index.ts)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-details/index.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-details/index.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-details/test/block.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-details/test/block.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-details/types.ts](plugins/woocommerce/client/blocks/assets/js/blocks/product-details/types.ts)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/block.json](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/block.json)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/edit.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/edit.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/frontend.ts](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/frontend.ts)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/index.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/index.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/edit.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/edit.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/hooks.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/hooks.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/index.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/index.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/save.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/save.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/style.scss](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/inner-blocks/review-template/style.scss)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/save.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/save.tsx)
- [plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/template.ts](plugins/woocommerce/client/blocks/assets/js/blocks/product-reviews/template.ts)
- [plugins/woocommerce/client/blocks/assets/js/blocks/single-product/constants.tsx](plugins/woocommerce/client/blocks/assets/js/blocks/single-product/constants.tsx)
- [plugins/woocommerce/client/blocks/bin/webpack-entries.js](plugins/woocommerce/client/blocks/bin/webpack-entries.js)
- [plugins/woocommerce/client/blocks/package.json](plugins/woocommerce/client/blocks/package.json)
- [plugins/woocommerce/client/blocks/tests/e2e/tests/utils/register-block-single-product-template.block_theme.spec.ts](plugins/woocommerce/client/blocks/tests/e2e/tests/utils/register-block-single-product-template.block_theme.spec.ts)
- [plugins/woocommerce/client/blocks/tests/integration/helpers/integration-test-editor.tsx](plugins/woocommerce/client/blocks/tests/integration/helpers/integration-test-editor.tsx)
- [plugins/woocommerce/client/blocks/tests/js/config/global-mocks.js](plugins/woocommerce/client/blocks/tests/js/config/global-mocks.js)
- [plugins/woocommerce/client/blocks/tests/js/jest.config.js](plugins/woocommerce/client/blocks/tests/js/jest.config.js)
- [plugins/woocommerce/client/blocks/tests/utils/lock-unlock.ts](plugins/woocommerce/client/blocks/tests/utils/lock-unlock.ts)
- [plugins/woocommerce/client/blocks/tsconfig.base.json](plugins/woocommerce/client/blocks/tsconfig.base.json)
- [plugins/woocommerce/client/blocks/tsconfig.json](plugins/woocommerce/client/blocks/tsconfig.json)
- [plugins/woocommerce/client/blocks/webpack.config.js](plugins/woocommerce/client/blocks/webpack.config.js)
- [plugins/woocommerce/composer.json](plugins/woocommerce/composer.json)
- [plugins/woocommerce/composer.lock](plugins/woocommerce/composer.lock)
- [plugins/woocommerce/includes/class-woocommerce.php](plugins/woocommerce/includes/class-woocommerce.php)
- [plugins/woocommerce/package.json](plugins/woocommerce/package.json)
- [plugins/woocommerce/readme.txt](plugins/woocommerce/readme.txt)
- [plugins/woocommerce/src/Blocks/AssetsController.php](plugins/woocommerce/src/Blocks/AssetsController.php)
- [plugins/woocommerce/src/Blocks/BlockTypes/Reviews/ProductReviewTemplate.php](plugins/woocommerce/src/Blocks/BlockTypes/Reviews/ProductReviewTemplate.php)
- [plugins/woocommerce/src/Blocks/BlockTypes/Reviews/ProductReviews.php](plugins/woocommerce/src/Blocks/BlockTypes/Reviews/ProductReviews.php)
- [plugins/woocommerce/src/Blocks/BlockTypes/Reviews/ProductReviewsPagination.php](plugins/woocommerce/src/Blocks/BlockTypes/Reviews/ProductReviewsPagination.php)
- [plugins/woocommerce/src/Blocks/BlockTypesController.php](plugins/woocommerce/src/Blocks/BlockTypesController.php)
- [plugins/woocommerce/src/Container.php](plugins/woocommerce/src/Container.php)
- [plugins/woocommerce/tests/php/src/Blocks/AssetsController.php](plugins/woocommerce/tests/php/src/Blocks/AssetsController.php)
- [plugins/woocommerce/tests/php/src/Internal/AbilitiesApi/AbilitiesApiIntegrationTest.php](plugins/woocommerce/tests/php/src/Internal/AbilitiesApi/AbilitiesApiIntegrationTest.php)
- [plugins/woocommerce/woocommerce.php](plugins/woocommerce/woocommerce.php)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



WooCommerce provides a comprehensive library of Gutenberg blocks designed to create high-performance, conversion-oriented e-commerce experiences. This system transitions WooCommerce from a legacy PHP template-based frontend to a modern, React-powered architecture leveraging the WordPress Block Editor and the Interactivity API.

## Architectural Overview

The integration is managed through several core controllers that handle block registration, asset management, and the bridging of PHP data to the JavaScript frontend.

### Block Management and Registration
The `BlockTypesController` is the primary orchestrator for registering WooCommerce blocks. It handles metadata registration and instantiates specific block type classes.
*   **Registration Logic:** It hooks into WordPress's `init` to register blocks and `wp_loaded` for block patterns [plugins/woocommerce/src/Blocks/BlockTypesController.php:59-60]().
*   **Metadata:** It utilizes `wp_register_block_metadata_collection` to efficiently load block configurations from `assets/client/blocks/blocks-json.php` [plugins/woocommerce/src/Blocks/BlockTypesController.php:133-143]().
*   **Asset Management:** The `AssetsController` manages the enqueuing of scripts and styles, ensuring that only necessary assets are loaded for the blocks present on a page.

### Build System
Block assets are compiled using a specialized webpack configuration.
*   **Entry Points:** `webpack-entries.js` defines the mapping between block source files and their compiled outputs, used by the monorepo's build pipeline [plugins/woocommerce/package.json:20]().
*   **Tooling:** The build is triggered via `pnpm build:blocks` which targets the `@woocommerce/block-library` package [plugins/woocommerce/package.json:34]().

### System Relationship Diagram

```mermaid
graph TD
    subgraph "PHP Space (Server)"
        BTC["BlockTypesController"]
        AC["AssetsController"]
        BTI["BlockType Classes (Cart, Checkout, etc.)"]
        SAPI["Store API (REST)"]
    end

    subgraph "JS Space (Client)"
        BREG["Block Registration (wp.blocks)"]
        IAPI["Interactivity API Store"]
        WC_DATA["@woocommerce/data"]
    end

    BTC -->|Registers| BTI
    BTI -->|Uses| AC
    AC -->|Enqueues| BREG
    BREG -->|Fetches Data| SAPI
    IAPI -->|Syncs State| WC_DATA
```
Sources: [plugins/woocommerce/src/Blocks/BlockTypesController.php:20-53](), [plugins/woocommerce/src/Blocks/BlockTypesController.php:112-121](), [plugins/woocommerce/package.json:34-41]().

## Block Categories

WooCommerce blocks are categorized based on their functional role in the shopper journey.

| Category | Key Blocks | Description |
| :--- | :--- | :--- |
| **Checkout Flow** | Cart, Checkout, Mini Cart | High-level blocks that manage the entire transaction lifecycle. |
| **Product Display** | Product Collection, Single Product | Blocks for showcasing products in grids or individual detail pages. |
| **Product Elements** | Image, Price, Rating, SKU | Granular components used within product templates. |
| **Filters** | Price, Attribute, Rating | Interactive blocks that allow shoppers to refine product lists. |

## Interactivity API Integration

WooCommerce heavily utilizes the WordPress Interactivity API (iAPI) to provide a seamless frontend experience without full page reloads. This is particularly evident in the Mini Cart and the "Add to Cart with Options" blocks.

### Code Entity Space Mapping

```mermaid
graph LR
    subgraph "Natural Language"
        State["Shared Frontend State"]
        Actions["Cart Interactions"]
        View["Reactive UI"]
    end

    subgraph "Code Entity Space"
        BSS["BlocksSharedState (JS)"]
        WCC["woocommerce/cart (iAPI Store)"]
        D_WC["data-wc-interactive"]
    end

    State --- BSS
    Actions --- WCC
    View --- D_WC
```
Sources: [plugins/woocommerce/src/Blocks/BlockTypesController.php:11-12](), [plugins/woocommerce/client/blocks/package.json:1-10]().

## Detailed Documentation

For deep technical details on specific block implementations, refer to the following child pages:

*   **[Block Types and Registration](#11.1)**: Details on `BlockTypesController`, the registration patterns, and `AssetsController` script/style management.
*   **[Cart and Checkout Blocks](#11.2)**: Documentation for the complex Cart/Checkout blocks, `ShippingController`, and the block-based checkout flow.
*   **[Mini Cart Block](#11.3)**: Overview of the Mini Cart's iAPI store, `BlocksSharedState`, and its unique interactivity patterns.
*   **[Add to Cart with Options Block](#11.4)**: Details on variation selectors, quantity management, and integration with the `woocommerce/cart` interactivity store.
*   **[Product Blocks and Filters](#11.5)**: Documentation for product element blocks (Price, Image, SKU) and the logic behind product filter blocks.

Sources: [plugins/woocommerce/src/Blocks/BlockTypesController.php:9-12](), [plugins/woocommerce/package.json:15-21]().

---

