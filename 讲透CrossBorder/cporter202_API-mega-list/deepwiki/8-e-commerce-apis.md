<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 8 E-commerce APIs · fetched 2026-11-17 -->

# E-commerce APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ecommerce-apis-2440/README.md](ecommerce-apis-2440/README.md)

</details>



## Purpose and Scope

This document covers the **E-commerce APIs** category, which contains **2,440 APIs** dedicated to extracting product data, pricing information, reviews, seller details, and marketplace analytics from e-commerce platforms. These APIs provide programmatic access to public data from major online retailers including Amazon, eBay, Shopify, Walmart, AliExpress, and hundreds of other e-commerce sites worldwide.

This category represents the second-largest collection in the repository (23% of total APIs) and focuses specifically on retail and marketplace data extraction. For APIs related to business intelligence and lead generation from e-commerce platforms, see [Lead Generation APIs](#5). For general web scraping utilities, see [Developer Tools APIs](#7).

**Sources:** [ecommerce-apis-2440/README.md:1-10]()

## Category Structure and Organization

The E-commerce APIs category is automatically generated and maintained through the documentation pipeline. Each API entry is sourced from the Apify platform and organized in the category-specific README file.

```mermaid
graph TB
    subgraph "Data Source"
        APIFY["Apify Platform API<br/>10,577 Total Actors"]
    end
    
    subgraph "Ingestion Pipeline"
        FETCH["fetch_apify_actors.js<br/>Paginated API Calls"]
        JSON["apify_actors.json<br/>Raw Actor Metadata"]
    end
    
    subgraph "Processing & Filtering"
        GEN["generate_readme_clean.js<br/>Category Assignment"]
        FILTER["Filter Logic<br/>Category: 'ecommerce'"]
    end
    
    subgraph "E-commerce Category Output"
        README["ecommerce-apis-2440/README.md<br/>2,440 E-commerce APIs"]
        TABLE["Markdown Table<br/>API Name | Description"]
    end
    
    APIFY -->|"HTTP GET /v2/store"| FETCH
    FETCH -->|"Store Complete Dataset"| JSON
    JSON -->|"Read & Parse"| GEN
    GEN -->|"Apply Filters"| FILTER
    FILTER -->|"Generate Category README"| README
    README -->|"Formatted Entries"| TABLE
    
    style README fill:#ADD8E6,stroke:#333,stroke-width:2px
    style APIFY fill:#E1F5FF,stroke:#333,stroke-width:2px
```

**Figure 1: E-commerce APIs Documentation Generation Flow**

The category file is structured as a markdown table with two columns: API Name (with links to Apify platform) and Description. Each entry follows a consistent format with product information, platform name, and data extraction capabilities clearly stated.

**Sources:** [ecommerce-apis-2440/README.md:1-15](), [generate_readme_clean.js](), [fetch_apify_actors.js]()

## Major Platform Coverage

The E-commerce APIs span a diverse range of platforms, from global marketplaces to regional retailers. The following diagram categorizes the primary platforms covered:

```mermaid
graph LR
    subgraph "Global Marketplaces"
        AMAZON["Amazon APIs<br/>~200+ scrapers<br/>Products, Reviews, Bestsellers,<br/>ASIN, Search, Sellers"]
        EBAY["eBay APIs<br/>~100+ scrapers<br/>Listings, Auctions, Stores,<br/>Sellers, Reviews"]
        ALIEXPRESS["AliExpress APIs<br/>~30+ scrapers<br/>Products, Prices, Reviews,<br/>Sellers, Similar Items"]
    end
    
    subgraph "Regional Retailers"
        WALMART["Walmart APIs<br/>~20+ scrapers<br/>Products, Prices, Inventory"]
        TARGET["Target APIs<br/>Products, Reviews, Deals"]
        BESTBUY["Best Buy APIs<br/>~15+ scrapers<br/>Products, Reviews, Pricing"]
    end
    
    subgraph "Fashion & Specialty"
        ASOS["ASOS APIs<br/>Fashion Products"]
        SHOPIFY["Shopify Store APIs<br/>Multi-store Support"]
        ETSY["Etsy APIs<br/>Handmade & Vintage"]
    end
    
    subgraph "European Markets"
        BOL["Bol.com APIs<br/>Netherlands/Belgium"]
        ALLEGRO["Allegro APIs<br/>Poland Marketplace"]
        CDISCOUNT["Cdiscount APIs<br/>France E-commerce"]
    end
    
    subgraph "Asian Markets"
        TAOBAO["1688/Taobao APIs<br/>China Wholesale"]
        TOKOPEDIA["Tokopedia APIs<br/>Indonesia Market"]
        LAZADA["Lazada APIs<br/>Southeast Asia"]
    end
    
    ECOM["E-commerce APIs<br/>2,440 Total APIs"]
    
    AMAZON --> ECOM
    EBAY --> ECOM
    ALIEXPRESS --> ECOM
    WALMART --> ECOM
    TARGET --> ECOM
    BESTBUY --> ECOM
    ASOS --> ECOM
    SHOPIFY --> ECOM
    ETSY --> ECOM
    BOL --> ECOM
    ALLEGRO --> ECOM
    CDISCOUNT --> ECOM
    TAOBAO --> ECOM
    TOKOPEDIA --> ECOM
    LAZADA --> ECOM
```

**Figure 2: E-commerce Platform Coverage by Region and Type**

**Sources:** [ecommerce-apis-2440/README.md:11-750]()

## API Types and Functional Categories

E-commerce APIs are organized by their primary data extraction capabilities. The following diagram maps API types to their data outputs:

```mermaid
graph TD
    subgraph "Product Data APIs"
        PROD_SEARCH["Product Search APIs<br/>Keywords → Product Lists"]
        PROD_DETAIL["Product Detail APIs<br/>URLs/ASINs → Full Product Data"]
        PROD_CATEGORY["Category Scraper APIs<br/>Category Pages → Products"]
        BESTSELLER["Bestseller APIs<br/>Rankings → Top Products"]
    end
    
    subgraph "Review & Rating APIs"
        REVIEW_PROD["Product Review APIs<br/>Product URLs → Customer Reviews"]
        REVIEW_SELLER["Seller Review APIs<br/>Seller IDs → Feedback Data"]
        RATING_STATS["Rating Statistics APIs<br/>Aggregate Review Metrics"]
    end
    
    subgraph "Seller & Store APIs"
        SELLER_INFO["Seller Info APIs<br/>Seller Profiles & Stats"]
        STORE_PRODUCTS["Store Product APIs<br/>Store URLs → Product Catalogs"]
        SELLER_COMP["Seller Competition APIs<br/>Multi-seller Comparison"]
    end
    
    subgraph "Pricing & Inventory APIs"
        PRICE_TRACK["Price Tracking APIs<br/>Historical Price Data"]
        PRICE_COMP["Price Comparison APIs<br/>Multi-platform Pricing"]
        STOCK_CHECK["Inventory Check APIs<br/>Stock Availability"]
    end
    
    subgraph "Specialized APIs"
        DEALS["Deals & Offers APIs<br/>Promotions & Discounts"]
        SHIPPING["Shipping Rate APIs<br/>Delivery Options & Costs"]
        IMAGE["Image Extraction APIs<br/>Product Photos"]
        AUTOCOMPLETE["Autocomplete APIs<br/>Search Suggestions"]
    end
    
    OUTPUTS["Common Output Fields:<br/>• Product Title/Description<br/>• Price (Current/Original)<br/>• Images (URLs/Downloads)<br/>• Ratings & Review Count<br/>• Seller/Brand Information<br/>• Stock Status<br/>• Product Specifications<br/>• Categories/Tags<br/>• URLs & Identifiers"]
    
    PROD_SEARCH --> OUTPUTS
    PROD_DETAIL --> OUTPUTS
    REVIEW_PROD --> OUTPUTS
    SELLER_INFO --> OUTPUTS
    PRICE_TRACK --> OUTPUTS
    DEALS --> OUTPUTS
```

**Figure 3: E-commerce API Functional Classification**

**Sources:** [ecommerce-apis-2440/README.md:150-280]()

## Amazon Ecosystem APIs

Amazon represents the largest single platform coverage within the E-commerce category, with over 200 specialized APIs. The following diagram details the Amazon API landscape:

```mermaid
graph TB
    subgraph "Product Discovery"
        AMZ_SEARCH["Amazon Search Scraper<br/>amazon-search-scraper"]
        AMZ_CATEGORY["Products By Category<br/>amazon-products-bycategory"]
        AMZ_BESTSELLER["Bestsellers Scraper<br/>amazon-bestsellers-scraper"]
        AMZ_DEALS["Today's Deals<br/>amazon-todays-deals-scraper"]
    end
    
    subgraph "Product Intelligence"
        AMZ_ASIN["ASIN Scraper<br/>amazon-asin-scraper<br/>Title, Price, Images, Ratings"]
        AMZ_DETAIL["Product Details<br/>amazon-product-details-scraper<br/>Specs, Features, Variants"]
        AMZ_PRICE["Price History API<br/>amazon-price-history-api<br/>Historical Pricing Data"]
    end
    
    subgraph "Review & Feedback"
        AMZ_REVIEW["Reviews Scraper<br/>amazon-reviews-scraper<br/>Text, Ratings, Images"]
        AMZ_REVIEW_STATS["Review Stats<br/>amazon-reviews-stats-scraper<br/>Star Distribution"]
        AMZ_QA["Questions & Answers<br/>Product Q&A Data"]
    end
    
    subgraph "Seller Intelligence"
        AMZ_SELLER["Seller Scraper<br/>amazon-seller-scraper<br/>Store Info, Ratings"]
        AMZ_SELLER_PROD["Seller Products<br/>amazon-seller-products-scraper<br/>Full Catalog"]
        AMZ_OFFERS["Product Offers<br/>amazon-product-offers-scraper<br/>Multi-seller Pricing"]
    end
    
    subgraph "Market Intelligence"
        AMZ_KEYWORDS["Keywords Discovery<br/>amazon-keywords-discovery-tool<br/>Search Suggestions"]
        AMZ_AUTOCOMPLETE["Search Autocomplete<br/>amazon-search-autocomplete-api"]
        AMZ_COMPETITOR["Seller Competition<br/>amazon-seller-monitoring<br/>Buy Box Tracking"]
    end
    
    OUTPUTS["Output Formats:<br/>JSON, CSV, Excel,<br/>XML, HTML"]
    
    AMZ_ASIN --> OUTPUTS
    AMZ_REVIEW --> OUTPUTS
    AMZ_SELLER --> OUTPUTS
    AMZ_SEARCH --> OUTPUTS
```

**Figure 4: Amazon API Ecosystem Architecture**

**Sources:** [ecommerce-apis-2440/README.md:152-300]()

## Common Data Schema Patterns

Most e-commerce APIs extract similar data structures. The following table shows the standard fields extracted across platforms:

| Data Category | Common Fields | Example APIs |
|--------------|---------------|--------------|
| **Product Identity** | `productId`, `asin`, `sku`, `ean`, `upc`, `url`, `slug` | All product scrapers |
| **Basic Info** | `title`, `brand`, `manufacturer`, `category`, `subcategory` | Amazon Product, eBay Product |
| **Pricing** | `currentPrice`, `originalPrice`, `discount`, `currency`, `priceHistory` | Price tracking APIs |
| **Images** | `primaryImage`, `imageGallery[]`, `imageUrls[]`, `thumbnails[]` | Product detail scrapers |
| **Inventory** | `inStock`, `availability`, `quantity`, `stockStatus` | Inventory check APIs |
| **Ratings** | `averageRating`, `ratingCount`, `reviewCount`, `starDistribution` | Review statistics APIs |
| **Seller Info** | `sellerName`, `sellerId`, `sellerRating`, `feedbackCount`, `location` | Seller scraper APIs |
| **Specifications** | `features[]`, `specifications{}`, `dimensions`, `weight`, `color`, `size` | Product details APIs |
| **Shipping** | `shippingCost`, `deliveryTime`, `shippingMethods[]`, `freeShipping` | Shipping rate APIs |
| **SEO Data** | `metaTitle`, `metaDescription`, `keywords[]`, `breadcrumbs[]` | Full page scrapers |

**Sources:** [ecommerce-apis-2440/README.md:11-300]()

## eBay API Variants

eBay APIs represent the second-largest platform-specific collection with distinct patterns for auctions, stores, and marketplace data:

```mermaid
graph LR
    subgraph "Search & Discovery"
        EBAY_SEARCH["eBay Search Product<br/>ebay-search-product"]
        EBAY_CATEGORY["Products By Category<br/>ebay-products-bycategory"]
        EBAY_STORE_SEARCH["Store Products<br/>ebay-store-products-scraper"]
    end
    
    subgraph "Listing Details"
        EBAY_PRODUCT["Product Info<br/>ebay-product-info<br/>Auction & Buy It Now"]
        EBAY_VARIANTS["Product Variants<br/>Size, Color Options"]
        EBAY_SHIPPING["Shipping Rates<br/>ebay-product-shipping-rates<br/>Cost & Delivery Times"]
    end
    
    subgraph "Seller Ecosystem"
        EBAY_SELLER["Seller Details<br/>ebay-seller-details<br/>Profile, Stats"]
        EBAY_FEEDBACK["Seller Feedback<br/>ebay-seller-feedback-scraper<br/>Buyer Comments"]
        EBAY_STORE["Store Info<br/>ebay-store-info-scraper"]
    end
    
    subgraph "Reviews & Social"
        EBAY_REVIEW["Product Reviews<br/>ebay-product-reviews"]
        EBAY_SIMILAR["Similar Products<br/>ebay-similar-products"]
    end
    
    DATA["Auction-Specific Data:<br/>• Bid Count<br/>• Current Bid<br/>• Time Remaining<br/>• Watchers Count<br/>• Buy It Now Price<br/>• Reserve Met Status"]
    
    EBAY_PRODUCT --> DATA
```

**Figure 5: eBay API Structure and Auction-Specific Features**

**Sources:** [ecommerce-apis-2440/README.md:35-36](), [ecommerce-apis-2440/README.md:692-730]()

## Multi-Platform and Comparison APIs

Several APIs extract and compare data across multiple e-commerce platforms:

```mermaid
graph TD
    INPUT["Product Query<br/>Keyword or Identifier"]
    
    subgraph "Multi-Platform Scrapers"
        GOOGLE_SHOP["Google Shopping Apify<br/>google-shopping-apify<br/>Cross-Platform Results"]
        PRICE_COMP["Price Comparison APIs<br/>Multi-store Pricing"]
        DEAL_AGG["Deal Aggregators<br/>Best Deals Across Sites"]
    end
    
    subgraph "Platform A: Amazon"
        AMZ_DATA["Amazon Product Data"]
    end
    
    subgraph "Platform B: eBay"
        EBAY_DATA["eBay Listing Data"]
    end
    
    subgraph "Platform C: Walmart"
        WALMART_DATA["Walmart Product Data"]
    end
    
    subgraph "Output"
        COMPARE["Comparison Table:<br/>• Price Differences<br/>• Availability<br/>• Shipping Options<br/>• Ratings<br/>• Best Value Indicator"]
    end
    
    INPUT --> GOOGLE_SHOP
    GOOGLE_SHOP --> AMZ_DATA
    GOOGLE_SHOP --> EBAY_DATA
    GOOGLE_SHOP --> WALMART_DATA
    
    AMZ_DATA --> COMPARE
    EBAY_DATA --> COMPARE
    WALMART_DATA --> COMPARE
```

**Figure 6: Multi-Platform Price Comparison Architecture**

**Sources:** [ecommerce-apis-2440/README.md:16-17]()

## Specialized E-commerce API Categories

Beyond major marketplaces, the category includes specialized APIs for niche segments:

### Fashion & Apparel
- **ASOS Scraper** - Fashion products from asos.com
- **Bershka** - Multi-country fashion scraping
- **Zara-style retailers** - Category-based fashion extraction

### Automotive
- **AutoTrader scrapers** - Vehicle listings, specs, dealer info
- **Cars.com scrapers** - Automotive marketplace data
- **Parts catalogs** - OEM and aftermarket parts (BMW, Audi, etc.)

### Grocery & Food
- **Albert Heijn** - Dutch supermarket pricing
- **Walmart Grocery** - Food product data
- **Delivery platforms** - DoorDash, Uber Eats menu scraping

### Electronics
- **Best Buy** - Consumer electronics
- **B&H Photo** - Photography equipment
- **Newegg-style** - Computer hardware retailers

### Regional Marketplaces
- **Allegro** - Poland's largest marketplace
- **Tokopedia** - Indonesia e-commerce
- **Mercado Libre** - Latin American platforms

**Sources:** [ecommerce-apis-2440/README.md:344-750]()

## Data Extraction Workflow

The typical data extraction workflow for e-commerce APIs follows this pattern:

```mermaid
sequenceDiagram
    participant USER as "User/Application"
    participant ACTOR as "E-commerce Actor<br/>(Apify Platform)"
    participant PROXY as "Proxy Network<br/>(Residential/Datacenter)"
    participant ECOM as "E-commerce Website<br/>(Amazon, eBay, etc.)"
    participant PARSER as "Data Parser<br/>(HTML/JSON Extraction)"
    participant OUTPUT as "Output Storage<br/>(Dataset/API)"
    
    USER->>ACTOR: Input Configuration<br/>(URLs, Keywords, Filters)
    ACTOR->>PROXY: Route Request Through Proxy
    PROXY->>ECOM: HTTP Request<br/>(Search/Product Page)
    ECOM-->>PROXY: HTML/JSON Response
    PROXY-->>ACTOR: Forward Response
    ACTOR->>PARSER: Extract Structured Data
    PARSER-->>ACTOR: Parsed Product Data
    ACTOR->>OUTPUT: Store in Dataset
    OUTPUT-->>USER: JSON/CSV/Excel Output
    
    Note over ACTOR,PARSER: Handles:<br/>• Pagination<br/>• Rate Limiting<br/>• Anti-bot Detection<br/>• Error Retry
```

**Figure 7: E-commerce API Data Extraction Sequence**

**Sources:** [ecommerce-apis-2440/README.md:1-50]()

## Pricing Models and API Access

E-commerce APIs in the catalog use various pricing models:

| Pricing Model | Description | Example APIs |
|--------------|-------------|--------------|
| **Rental** | Fixed monthly fee, unlimited usage within compute limits | `amazon-scraper` (rental versions) |
| **Pay Per Result (PPR)** | Charged per product/listing extracted | `ebay-scraper-pay-per-result` |
| **Pay Per Event (PPE)** | Charged per page request or API call | Various `*-ppe` suffixed actors |
| **Free Tier** | Limited free usage, then paid | Many search-based scrapers |
| **Compute-based** | Charged by compute units used | Standard Apify pricing |

Typical pricing ranges from **$0.001 to $0.01 per result** for pay-per-result models, with rental models often starting at **$10-50/month**.

**Sources:** [ecommerce-apis-2440/README.md:35-36](), [ecommerce-apis-2440/README.md:109-110]()

## Integration Points with Documentation System

The E-commerce APIs category integrates with the broader repository documentation system through the automated generation pipeline:

```mermaid
graph TB
    subgraph "Upstream Data Source"
        APIFY_API["Apify Store API<br/>api.apify.com/v2/store"]
    end
    
    subgraph "Collection Phase"
        FETCH_JS["fetch_apify_actors.js<br/>Pagination Handler"]
        RAW_JSON["apify_actors.json<br/>Complete Dataset<br/>10,577 Actors"]
    end
    
    subgraph "Processing Phase"
        GEN_JS["generate_readme_clean.js<br/>Category Classifier"]
        ECOM_FILTER["Filter: category === 'ecommerce'<br/>2,440 Actors Selected"]
    end
    
    subgraph "Output Phase"
        ECOM_README["ecommerce-apis-2440/README.md<br/>Markdown Table Generation"]
        MAIN_README["README.md<br/>Category Navigation Link"]
    end
    
    subgraph "User Access"
        BROWSE["Users Browse Category"]
        LINK["Click Apify Platform Links"]
    end
    
    APIFY_API -->|"GET /actors?category=ecommerce"| FETCH_JS
    FETCH_JS -->|"Write Complete Data"| RAW_JSON
    RAW_JSON -->|"Read & Parse JSON"| GEN_JS
    GEN_JS -->|"Apply Category Filter"| ECOM_FILTER
    ECOM_FILTER -->|"Generate Category File"| ECOM_README
    ECOM_FILTER -->|"Update Main Index"| MAIN_README
    ECOM_README --> BROWSE
    BROWSE --> LINK
    LINK -->|"External Link"| APIFY_API
```

**Figure 8: E-commerce Category Documentation Pipeline Integration**

The category is referenced in the main README with a link to the E-commerce directory, and each API entry includes a direct link to the Apify platform with the affiliate parameter `?fpr=p2hrc6`.

**Sources:** [ecommerce-apis-2440/README.md:1-10](), [generate_readme_clean.js](), [fetch_apify_actors.js]()

## Use Cases and Applications

E-commerce APIs support a wide range of business and research applications:

### Price Monitoring & Competition Analysis
- Track competitor pricing in real-time
- Identify pricing trends and opportunities
- Monitor stock availability across platforms
- Compare multi-platform pricing strategies

### Product Research & Sourcing
- Discover trending products and bestsellers
- Research product specifications and features
- Find suppliers and wholesale pricing (1688, Alibaba)
- Analyze product reviews for quality insights

### Inventory Management
- Monitor stock levels across retailers
- Track product availability by location
- Automate restock alerts
- Synchronize multi-channel inventory

### Market Intelligence
- Analyze seller performance and ratings
- Track brand presence across platforms
- Monitor review sentiment and customer feedback
- Identify market gaps and opportunities

### Dropshipping & Reselling
- Find profitable product opportunities
- Compare supplier pricing
- Monitor competitor products
- Automate product listing creation

### AI Training & Analytics
- Build product recommendation systems
- Train pricing prediction models
- Generate product descriptions
- Sentiment analysis on reviews

**Sources:** [ecommerce-apis-2440/README.md:1-100]()

## Technical Implementation Patterns

Common technical patterns across e-commerce APIs include:

### Anti-Bot Handling
Most e-commerce sites implement bot detection. APIs handle this through:
- **Proxy rotation** - Residential/datacenter proxy networks
- **Browser fingerprinting** - Headless browser automation (Playwright/Puppeteer)
- **Request rate limiting** - Throttled request patterns
- **CAPTCHA solving** - Integration with solving services
- **Cookie management** - Session persistence and authentication

### Data Extraction Methods
- **HTML parsing** - Cheerio/BeautifulSoup for static content
- **JSON API access** - Direct API endpoint scraping when available
- **JavaScript rendering** - Playwright for dynamic content
- **GraphQL scraping** - Platform-specific GraphQL queries
- **Image OCR** - Text extraction from product images

### Pagination Strategies
- **Offset-based** - `?page=1`, `?page=2` patterns
- **Cursor-based** - Next page tokens
- **Infinite scroll** - Automated scrolling and content loading
- **URL parameter manipulation** - Query string modification

### Output Formats
All APIs support multiple output formats:
- **JSON** - Structured data, API integration
- **CSV** - Spreadsheet analysis, bulk import
- **Excel** - Business reporting
- **XML** - Legacy system integration
- **HTML** - Report generation

**Sources:** [ecommerce-apis-2440/README.md:1-750]()

## Category Statistics Summary

| Metric | Value |
|--------|-------|
| **Total APIs** | 2,440 |
| **Percentage of Repository** | 23% (2nd largest category) |
| **Major Platforms** | 50+ (Amazon, eBay, Walmart, etc.) |
| **Amazon-specific APIs** | ~200+ |
| **eBay-specific APIs** | ~100+ |
| **Multi-platform APIs** | ~50+ |
| **Regional/International APIs** | ~500+ |
| **Specialized Niche APIs** | ~1,500+ |
| **API Types** | Product, Review, Seller, Price, Search, Category, Store |
| **Common Output Formats** | JSON, CSV, Excel, XML, HTML |
| **Typical Pricing** | $0.001-0.01 per result (PPR models) |

**Sources:** [ecommerce-apis-2440/README.md:1-10](), [README.md]()

---

