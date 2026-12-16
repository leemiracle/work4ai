<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page E-commerce Website · fetched 2026-11-17 -->

# E-commerce Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/auth_totp_mail/tests/test_totp.py](addons/auth_totp_mail/tests/test_totp.py)
- [addons/calendar/models/ir_http.py](addons/calendar/models/ir_http.py)
- [addons/http_routing/models/ir_http.py](addons/http_routing/models/ir_http.py)
- [addons/l10n_ar/controllers/portal.py](addons/l10n_ar/controllers/portal.py)
- [addons/l10n_ar/views/portal_address_templates.xml](addons/l10n_ar/views/portal_address_templates.xml)
- [addons/l10n_ar_website_sale/models/product_template.py](addons/l10n_ar_website_sale/models/product_template.py)
- [addons/l10n_ar_website_sale/tests/test_l10n_ar_website_sale.py](addons/l10n_ar_website_sale/tests/test_l10n_ar_website_sale.py)
- [addons/l10n_ma/__init__.py](addons/l10n_ma/__init__.py)
- [addons/l10n_ma/controllers/__init__.py](addons/l10n_ma/controllers/__init__.py)
- [addons/l10n_ma/controllers/portal.py](addons/l10n_ma/controllers/portal.py)
- [addons/l10n_ma/views/portal_address_templates.xml](addons/l10n_ma/views/portal_address_templates.xml)
- [addons/mail/static/src/core/web/mail_composer_template_selector.js](addons/mail/static/src/core/web/mail_composer_template_selector.js)
- [addons/mail_plugin/models/ir_http.py](addons/mail_plugin/models/ir_http.py)
- [addons/portal/controllers/portal.py](addons/portal/controllers/portal.py)
- [addons/portal/models/res_partner.py](addons/portal/models/res_partner.py)
- [addons/portal/tests/test_addresses.py](addons/portal/tests/test_addresses.py)
- [addons/portal/tests/test_portal.py](addons/portal/tests/test_portal.py)
- [addons/portal/views/address_templates.xml](addons/portal/views/address_templates.xml)
- [addons/product/models/product_attribute.py](addons/product/models/product_attribute.py)
- [addons/rpc/controllers/json2.py](addons/rpc/controllers/json2.py)
- [addons/sale/models/res_partner.py](addons/sale/models/res_partner.py)
- [addons/sale/tests/test_credit_limit.py](addons/sale/tests/test_credit_limit.py)
- [addons/sale/tests/test_sale_to_invoice.py](addons/sale/tests/test_sale_to_invoice.py)
- [addons/sale/wizard/payment_link_wizard_views.xml](addons/sale/wizard/payment_link_wizard_views.xml)
- [addons/test_website_modules/tests/test_performance.py](addons/test_website_modules/tests/test_performance.py)
- [addons/web/controllers/json.py](addons/web/controllers/json.py)
- [addons/website/models/mixins.py](addons/website/models/mixins.py)
- [addons/website/models/website_snippet_filter.py](addons/website/models/website_snippet_filter.py)
- [addons/website_sale/controllers/cart.py](addons/website_sale/controllers/cart.py)
- [addons/website_sale/controllers/main.py](addons/website_sale/controllers/main.py)
- [addons/website_sale/models/__init__.py](addons/website_sale/models/__init__.py)
- [addons/website_sale/models/product_feed.py](addons/website_sale/models/product_feed.py)
- [addons/website_sale/models/product_product.py](addons/website_sale/models/product_product.py)
- [addons/website_sale/models/product_stock_notification.py](addons/website_sale/models/product_stock_notification.py)
- [addons/website_sale/models/product_template.py](addons/website_sale/models/product_template.py)
- [addons/website_sale/models/product_template_attribute_line.py](addons/website_sale/models/product_template_attribute_line.py)
- [addons/website_sale/models/product_wishlist.py](addons/website_sale/models/product_wishlist.py)
- [addons/website_sale/models/sale_order.py](addons/website_sale/models/sale_order.py)
- [addons/website_sale/models/sale_order_line.py](addons/website_sale/models/sale_order_line.py)
- [addons/website_sale/models/website.py](addons/website_sale/models/website.py)
- [addons/website_sale/models/website_snippet_filter.py](addons/website_sale/models/website_snippet_filter.py)
- [addons/website_sale/static/src/interactions/price_range.js](addons/website_sale/static/src/interactions/price_range.js)
- [addons/website_sale/static/src/interactions/product_page.js](addons/website_sale/static/src/interactions/product_page.js)
- [addons/website_sale/static/src/interactions/range_filter.js](addons/website_sale/static/src/interactions/range_filter.js)
- [addons/website_sale/static/src/interactions/shop_page.js](addons/website_sale/static/src/interactions/shop_page.js)
- [addons/website_sale/static/src/js/product/product.js](addons/website_sale/static/src/js/product/product.js)
- [addons/website_sale/static/src/js/product/product.xml](addons/website_sale/static/src/js/product/product.xml)
- [addons/website_sale/static/src/js/website_sale_utils.js](addons/website_sale/static/src/js/website_sale_utils.js)
- [addons/website_sale/static/src/scss/product_tile.scss](addons/website_sale/static/src/scss/product_tile.scss)
- [addons/website_sale/static/src/scss/website_sale.scss](addons/website_sale/static/src/scss/website_sale.scss)
- [addons/website_sale/static/src/xml/website_sale_product_availability.xml](addons/website_sale/static/src/xml/website_sale_product_availability.xml)
- [addons/website_sale/static/tests/tours/cart_recovery.js](addons/website_sale/static/tests/tours/cart_recovery.js)
- [addons/website_sale/static/tests/tours/website_sale_shop_filters.js](addons/website_sale/static/tests/tours/website_sale_shop_filters.js)
- [addons/website_sale/templates/checkout/cart_templates.xml](addons/website_sale/templates/checkout/cart_templates.xml)
- [addons/website_sale/templates/gmc_templates.xml](addons/website_sale/templates/gmc_templates.xml)
- [addons/website_sale/templates/product_page_templates.xml](addons/website_sale/templates/product_page_templates.xml)
- [addons/website_sale/templates/product_tile_templates.xml](addons/website_sale/templates/product_tile_templates.xml)
- [addons/website_sale/templates/shop_page_templates.xml](addons/website_sale/templates/shop_page_templates.xml)
- [addons/website_sale/templates/snippets/product_snippet_template_data.xml](addons/website_sale/templates/snippets/product_snippet_template_data.xml)
- [addons/website_sale/templates/wishlist_templates.xml](addons/website_sale/templates/wishlist_templates.xml)
- [addons/website_sale/tests/test_address.py](addons/website_sale/tests/test_address.py)
- [addons/website_sale/tests/test_combo_configurator.py](addons/website_sale/tests/test_combo_configurator.py)
- [addons/website_sale/tests/test_dynamic_snippet_category.py](addons/website_sale/tests/test_dynamic_snippet_category.py)
- [addons/website_sale/tests/test_fuzzy.py](addons/website_sale/tests/test_fuzzy.py)
- [addons/website_sale/tests/test_google_merchant_center.py](addons/website_sale/tests/test_google_merchant_center.py)
- [addons/website_sale/tests/test_performance.py](addons/website_sale/tests/test_performance.py)
- [addons/website_sale/tests/test_product_template.py](addons/website_sale/tests/test_product_template.py)
- [addons/website_sale/tests/test_sale_order.py](addons/website_sale/tests/test_sale_order.py)
- [addons/website_sale/tests/test_snippets.py](addons/website_sale/tests/test_snippets.py)
- [addons/website_sale/tests/test_website_sale_comparison.py](addons/website_sale/tests/test_website_sale_comparison.py)
- [addons/website_sale/views/product_feed_views.xml](addons/website_sale/views/product_feed_views.xml)
- [addons/website_sale_collect/models/product_template.py](addons/website_sale_collect/models/product_template.py)
- [addons/website_sale_collect/static/src/js/click_and_collect_availability/click_and_collect_availability.xml](addons/website_sale_collect/static/src/js/click_and_collect_availability/click_and_collect_availability.xml)
- [addons/website_sale_collect/tests/test_product_template.py](addons/website_sale_collect/tests/test_product_template.py)
- [addons/website_sale_stock/models/product_product.py](addons/website_sale_stock/models/product_product.py)
- [addons/website_sale_stock/models/website.py](addons/website_sale_stock/models/website.py)
- [addons/website_sale_stock/tests/test_website_sale_stock_product_template.py](addons/website_sale_stock/tests/test_website_sale_stock_product_template.py)
- [addons/website_sale_stock/tests/test_website_sale_stock_stock_notification.py](addons/website_sale_stock/tests/test_website_sale_stock_stock_notification.py)

</details>



## Purpose and Scope

This document covers the **website_sale** module of Odoo, which provides comprehensive e-commerce functionality for Odoo websites. It enables managing online product catalogs, product display, filtering, shopping carts, wishlists, product comparison, and purchase workflows. The module extends the core `website` module and integrates tightly with the `sale` module to convert online carts into sales orders.

**Key Features Detailed:**

- Product catalog display with advanced filtering and pagination
- Product tile rendering including ribbons and variant previews
- Shopping cart management including abandoned cart detection and recovery emails
- Wishlist features integrated into product cards and header navigation
- Product configurator for product variant selection
- Google Merchant Center (GMC) data feed support
- Delivery and shipping integration in checkout
- SEO metadata enhancements including JSON-LD markup for rich search results

---

## Architecture Overview

The e-commerce website is built as an extension to the Odoo website framework and is composed of models, controllers, views/templates, and static assets. The data flow and system organization is as follows:

```mermaid
graph TB
    subgraph "Website Foundation"
        Website["website.Website"]
        WebsiteRoutes["website.controllers"]
        QWeb["QWeb Engine"]
        SEO["website.seo.metadata"]
    end
    
    subgraph "E-commerce Models"
        ProductTemplate["product.template<br/>fields: website_description, public_categ_ids, ribbons"]
        ProductProduct["product.product<br/>variant specific fields"]
        ProductCategory["product.public.category"]
        SaleOrder["sale.order<br/>Shopping Cart"]
        Wishlist["product.wishlist"]
    end
    
    subgraph "E-commerce Controllers"
        WebsiteSale["WebsiteSale<br/>(eCommerce routes)"]
        CartController["CartController<br/>(cart routes)"]
        WishlistController["WishlistController"]
        ConfiguratorController["ComboConfiguratorController<br/>(Product Configurator)"]
        DeliveryController["DeliveryController<br/>(Shipping Integration)"]
        GmcController["GoogleMerchantCenterController"]
    end
    
    subgraph "Website Views/Templates"
        ShopTemplate["templates.xml<br/>shop and cart views"]
        ProductTileTemplate["product_tile_templates.xml<br/>product cards"]
        WishlistTemplates["website_sale_wishlist_template.xml"]
        GmcTemplates["gmc_templates.xml<br/>GMC Feed"]
    end
    
    QWeb --> ShopTemplate
    QWeb --> ProductTileTemplate
    ProductTemplate -.-> SEO
    ProductTemplate --> ProductCategory
    
    SaleOrder <--> CartController
    Wishlist <--> WishlistController
    WebsiteSale --> WebsiteRoutes
    
    WebsiteSale --> CartController
    WebsiteSale --> ConfiguratorController
    WebsiteSale --> DeliveryController
    WebsiteSale --> GmcController
    
    ShopTemplate --> ProductTileTemplate
    ShopTemplate --> WishlistTemplates
    ShopTemplate --> GmcTemplates
```

**Sources:**  
[addons/website_sale/models/product_template.py:38-183]()  
[addons/website_sale/controllers/main.py:29-93]()  
[addons/website_sale/templates/shop_page_templates.xml:1-134]()

---

## Product Catalog System

### Product Template Extensions for E-commerce

The `product.template` model is extended with fields and functionality tailored for e-commerce usage on the website to control product presentation, search indexing, ribbons, and categorization:

| Field Name               | Type          | Purpose                                                                                   |
|--------------------------|---------------|-------------------------------------------------------------------------------------------|
| `website_description`    | Html          | Rich-text HTML description specifically for display on the website. Supports translation.|
| `description_ecommerce`  | Html          | Extended eCommerce specific description field.                                           |
| `public_categ_ids`       | Many2many     | Links to public product categories used on website for product categorization.            |
| `website_ribbon_id`      | Many2one      | Reference to a product.ribbon for badges like "New", "Sale".                             |
| `alternative_product_ids`| Many2many     | Products suggested as alternatives on product page (upsell).                            |
| `accessory_product_ids`  | Many2many     | Accessories suggested in the cart (cross-sell).                                         |
| `website_sequence`       | Integer       | Integer ordering field controlling product display priority in listings.                 |
| `website_size_x, website_size_y` | Integer | Dimensions of product tile in the shop grid (for flexible grid layouts).                 |
| `compare_list_price`     | Monetary      | Price for showing strikethrough "Compare at" prices on product listings.                |

Additional computed Boolean fields (`suggest_optional_products`, `suggest_accessory_products`, `suggest_alternative_products`) indicate whether respective optional products should be suggested automatically.

These extensions also include trigram indexes on the website_description and related fields for efficient full-text searching, and the model inherits the `website.seo.metadata` mixin to embed SEO metadata.

**Sources:**  
[addons/website_sale/models/product_template.py:38-183]()

### Product Search and Filtering

The shop implements a sophisticated product search and filter system via the `WebsiteSale` controller:

- The `_get_shop_domain` method dynamically builds the ORM domain clause for product searches.
- It includes filtering by:
  - Search query over various product fields (`name`, `code`, descriptions).
  - Category filtering through `public_categ_ids` using `child_of` operator to include child categories.
  - Attribute value filters assembled from HTTP query parameters.
  - Product tags filtering with OR on product tags and additional variant tags.
- The domain always applies `sale_product_domain()` to ensure availability and website publication.
- Products are ordered by a customizable sorting method from the session or default shop setting (`website.shop_default_sort`), with a fallback adding `is_published desc` and product id for stable sorting.

**Sources:**  
[addons/website_sale/controllers/main.py:146-179]()

### SEO Metadata Integration

The `product.template` is integrated with SEO metadata handling:

- Inherits `website.seo.metadata`, `website.searchable.mixin`, and `website.structured_data.mixin`.
- These mixins provide methods and fields to compute and output SEO metadata such as JSON-LD schema.org structured data enriched for product pages.
- The `product.template` contributes detailed product information to JSON-LD, enhancing search engine understanding and rich snippet display.
- The website layout templates include the rendering of these SEO metadata tags automatically.

**Sources:**  
[addons/website_sale/models/product_template.py:38-183]()

---

## Shop Page System

### Shop Controller and List Rendering

The main `/shop` route is managed by the `WebsiteSale` controller's `shop()` method, which orchestrates:

1. Parsing of user inputs: search terms, category filters, attributes, tags, price ranges.
2. Building the search domain via `_get_shop_domain()`.
3. Fetching products with domain and ordering from product.template.
4. Processing the product list layout using the helper class `TableCompute` to arrange products on a grid with variable tile sizes (`website_size_x` and `website_size_y`).
5. Passing the computed product grid to QWeb templates for rendering.

```mermaid
graph TB
    ShopRoute["Route: /shop"]
    ShopMethod["WebsiteSale.shop()"]
    
    ShopMethod --> BuildDomain["_get_shop_domain(search, category, attributes)"]
    ShopMethod --> Order["_get_search_order()"]
    ShopMethod --> ProductSearch["product.template.search(domain, order)"]
    ShopMethod --> TableCompute["TableCompute.process(products, ppg, ppr)"]
    ShopMethod --> Render["QWeb render product tiles"]

    BuildDomain --> CategoryFilter["domain += public_categ_ids child_of category"]
    BuildDomain --> AttributeFilter["domain += attribute_value filters"]
    BuildDomain --> TagFilter["domain += product tags OR filter"]
    BuildDomain --> PriceFilter["domain += price range filters"]
```

**Sources:**  
[addons/website_sale/controllers/main.py:29-93]()  
[addons/website_sale/controllers/main.py:146-179]()

### Product Grid Layout with Flexible Tiles

The `TableCompute` class is responsible for placing products on the page grid:

- Implements a 2D grid layout with configurable number of products per row (`ppr`) and number of products per page (`ppg`).
- Each product can occupy more than one grid cell (specified by `website_size_x` and `website_size_y` with boundaries).
- The algorithm attempts to place each product in order, finding the earliest available location that fits their size.
- Fills the 2D grid without overlap, and stops adding products beyond the specified limit and row constraints.
- Returns a nested list representing rows and columns to be consumed by QWeb to render the tile arrangement.

This supports modern e-commerce layouts where some products appear larger dynamically.

**Sources:**  
[addons/website_sale/controllers/main.py:29-93]()  
[addons/website_sale/models/product_template.py:138-139]()

---

## Shopping Cart System

### Cart Representation and Computation

The shopping cart is represented by the `sale.order` model with several e-commerce-specific extensions:

| Field Name       | Type                   | Purpose                                                                                      |
|------------------|------------------------|----------------------------------------------------------------------------------------------|
| `website_id`     | Many2one `website`     | The eCommerce website through which the order was placed.                                   |
| `cart_quantity`  | Integer (computed)      | Total quantity of visible order lines, used for cart quantity badge in header.              |
| `amount_delivery`| Monetary (computed)     | Delivery amount including or excluding tax depending on website settings.                   |
| `is_abandoned_cart` | Boolean (computed)     | Flag indicating whether the cart is considered abandoned (draft, delayed, and not converted).|
| `cart_recovery_email_sent` | Boolean          | Indicates whether recovery email has been already sent for this cart.                       |

Abandoned cart detection results from comparing the draft order's `date_order` with the current datetime minus the configurable abandoned delay (default 1 hour or settable per website). If older and with no progress, the order is flagged to trigger cart recovery workflows.

```mermaid
graph LR
    Session["User Session"]
    SaleOrder["sale.order (cart)"]
    Session -->|sale_order_id| SaleOrder
    SaleOrder -->|computed| CartQuantity["cart_quantity"]
    SaleOrder -->|computed| DeliveryAmount["amount_delivery"]
    SaleOrder -->|computed| AbandonedFlag["is_abandoned_cart"]
```

Abandoned cart emails use configurable mail templates linked in the website settings, allowing personalized customer reminders.

**Sources:**  
[addons/website_sale/models/sale_order.py:29-99]()  
[addons/website_sale/models/website.py:56-177]()

### Cart UI Elements

The cart icon with quantity badge is injected into the website header, implemented via QWeb templates and updated dynamically:

- Quantity is retrieved from the session cache or from the `sale.order` cart record's computed `cart_quantity` field.
- The badge hides if cart is empty.
- The cart dropdown and detail pages use the `sale.order` with `website_id` linked for filtering.

**Sources:**  
[addons/website_sale/views/templates.xml:3-16]()

---

## Wishlist Feature

The wishlist is integrated via the `website_sale_wishlist` module, tightly coupled with the `website_sale` UI:

- Users can add products to their wishlist from product cards using buttons injected by the module's templates.
- The wishlist state is stored persistently for logged-in customers and linked to sessions for anonymous users.
- The count of wishlist items is updated and displayed in the header similarly to the cart quantity.
- The "Add to wishlist" button disables itself when the product is already in the wishlist to prevent duplicates.

```mermaid
graph TB
    ProductCard["Product Card UI"]
    WishlistButton["'Add to wishlist' button"]
    WishlistModel["product.wishlist Model"]
    HeaderWishlist["Header Wishlist Icon with Count"]
    
    ProductCard --> WishlistButton
    WishlistButton --> WishlistModel
    WishlistModel --> HeaderWishlist
```

**Sources:**  
[addons/website_sale_wishlist/views/website_sale_wishlist_template.xml:5-44]()  
[addons/website_sale_wishlist/views/website_sale_wishlist_template.xml:129-144]()

---

## Product Configurator

The product configurator enables dynamic selection and configuration of product variants on product pages:

- Managed by the `WebsiteSaleComboConfiguratorController` (in `website_sale.controllers.combo_configurator`).
- Allows customers to select attribute values, quantities, and custom options.
- Dynamically recalculates prices, images, and available options on variant selection.
- Uses AJAX and JSON responses to update UI components without full page reloads.
- Integrates with cart operations honoring the variant and custom attributes selected.

The configurator improves conversion by providing rich, real-time feedback on choices.

**Sources:**  
[addons/website_sale/controllers/combo_configurator.py] (module known in codebase, not provided here)

---

## Google Merchant Center (GMC) Feed

Google Merchant Center (GMC) compatibility is provided by generating a product feed consumable by Google:

- The feed is generated using dedicated QWeb XML templates (`gmc_templates.xml`) and exposed by controller routes.
- Includes structured data about products including GTIN/MPN numbers, brand, availability, pricing with tax and currency normalization.
- Supports multi-website and multi-currency feed generation.
- Provides compliance with Google's requirements to enhance product visibility in Google Shopping and ads.

**Sources:**  
[addons/website_sale/views/gmc_templates.xml] (implied)  
[addons/website_sale/controllers/gmc.py] (not shown here)

---

## Delivery and Shipping Integration

Shipping/delivery is integrated into the checkout process:

- Delivery methods (carriers) are linked to the website and sale orders.
- Delivery cost is computed live based on destination and products.
- The `DeliveryController` manages shipping address and delivery option changes in AJAX.
- Delivery amounts are added as order lines with an `is_delivery` flag in `sale.order.line`.
- The website's sale order model computes `amount_delivery` considering tax display preferences.

This integration allows seamless shipping cost management and display at checkout.

**Sources:**  
[addons/website_sale/controllers/delivery.py]() (not shown here)  
[addons/website_sale/models/sale_order.py:53-91]()

---

## Styling, Layout and Templates

### SCSS Organization

The e-commerce frontend styles are organized into SCSS files:

- `website_sale.scss` defines the main shop page layout, grid containers, sidebars, filmstrip category browsing style, and responsive breakpoints. It utilizes CSS variables for gap sizes and dynamic customization.
- `product_tile.scss` controls the styling of product cards (tiles), including shadows, borders, hover effects, image ratios, button styles, and layout adjustments for variant images or ribbons.

These styles provide a modern, responsive, and customizable user experience on the website.

**Sources:**  
[addons/website_sale/static/src/scss/website_sale.scss:1-188]()  
[addons/website_sale/static/src/scss/product_tile.scss:1-150]()

### Product Tile Template

Product tiles shown in catalog views are rendered using QWeb templates like `website_sale.products_item`:

- Displays the product's main image and variant secondary images.
- Shows price, unit price, and optional "compare at" price for discounts.
- Includes ribbons applied on products using `website_ribbon_id`.
- Renders buttons for "Add to Cart", "Add to Wishlist", and optionally Quick Add.
- Displays variant attribute badges with color, thumbnail, or image previews to help buyers.

Templates leverage computed fields in `product.template` and `product.product` for variant URLs and images.

**Sources:**  
[addons/website_sale/templates/product_tile_templates.xml]() (implied)  
[addons/website_sale/models/product_product.py:12-176]()

### Header Components

Header elements include cart and wishlist icons with dynamic badges for quantity:

- Rendered via the QWeb templates `header_cart_link` and `header_wishlist_link`.
- Badge counts update based on session data or model computed fields.
- Provide quick navigation to the cart or wishlist pages.

These enhance usability by showing cart/wishlist status persistently on every page.

**Sources:**  
[addons/website_sale/views/templates.xml:3-16]()  
[addons/website_sale_wishlist/views/website_sale_wishlist_template.xml:5-44]()

---

## Example Flow Diagram: High Level System Components and Their Relations

```mermaid
graph TD
    
    subgraph Models
        PT[product.template]
        PP[product.product]
        PC[product.public.category]
        SO[sale.order (cart)]
        WL[product.wishlist]
    end
    
    subgraph Controllers
        WS[WebsiteSale]
        Cart[CartController]
        WishlistC[WishlistController]
        Configurator[ComboConfiguratorController]
        Delivery[DeliveryController]
        GMC[GoogleMerchantCenterController]
    end
    
    subgraph Views/Templates
        ShopViews["shop templates (templates.xml)"]
        ProductTiles["product_tile_templates.xml"]
        WishlistViews["website_sale_wishlist_template.xml"]
        GMCViews["gmc_templates.xml"]
    end
    
    PT ---> PC
    PP ---> PT
    SO ---> PT
    WL ---> PP
    
    WS ---> Cart
    WS ---> WishlistC
    WS ---> Configurator
    WS ---> Delivery
    WS ---> GMC
    
    WS --> ShopViews
    ShopViews --> ProductTiles
    ShopViews --> WishlistViews
    ShopViews --> GMCViews
```

---

## Summary

The **website_sale** module delivers a full-featured e-commerce website system deeply integrated into the Odoo ecosystem. It provides extensible product catalog management, rich filtering and search, engaging product display layouts, wishlist and comparison features, a robust shopping cart implementation with checkout and delivery workflow, and SEO optimizations for improved discoverability.

Its layered architecture separates models, controllers, and views cleanly while leveraging Odoo’s web framework features.

---

# Detailed Citations

- Product template model extensions and SEO integration: [addons/website_sale/models/product_template.py:38-183](), [addons/website_sale/models/product_product.py:12-176]()
- Website sale controller, shop method, and TableCompute: [addons/website_sale/controllers/main.py:29-93](), [addons/website_sale/controllers/main.py:146-179]()
- Shopping cart fields, computations and abandoned cart: [addons/website_sale/models/sale_order.py:29-99](), [addons/website_sale/models/website.py:56-177]()
- Header cart link template: [addons/website_sale/views/templates.xml:3-16]()
- Wishlist UI and templates: [addons/website_sale_wishlist/views/website_sale_wishlist_template.xml:5-44](), [addons/website_sale_wishlist/views/website_sale_wishlist_template.xml:129-144]()
- SCSS styles for product tiles and shop: [addons/website_sale/static/src/scss/website_sale.scss:1-188](), [addons/website_sale/static/src/scss/product_tile.scss:1-150]()

---

