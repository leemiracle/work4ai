<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 11 Content & Media APIs · fetched 2026-11-17 -->

# Content & Media APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [news-apis-590/README.md](news-apis-590/README.md)

</details>



## Purpose and Scope

This section documents the **Content & Media APIs** category, which encompasses 590 APIs specifically designed for news aggregation, article extraction, and media content scraping. These APIs enable automated collection of news content, RSS feeds, financial news, and media articles from diverse sources worldwide.

For video content extraction APIs (979 APIs covering platforms like YouTube, TikTok, and video processing), see [Videos APIs](#11) (separate category not covered here). For social media content that includes news-style posts, see [Social Media APIs](#6).

**Sources:** [README.md:88](), [news-apis-590/README.md:1-8]()

---

## Category Overview

The Content & Media APIs category represents approximately **5.6% of the total API catalog** (590 out of 10,498 APIs). This category is organized under the `news-apis-590/` directory and focuses exclusively on news and article content extraction.

### Distribution Statistics

| Metric | Value |
|--------|-------|
| Total APIs in Category | 590 |
| Percentage of Total Catalog | 5.6% |
| Primary Use Case | News aggregation and content monitoring |
| Geographic Coverage | Global (150+ countries supported) |
| Content Types | Articles, RSS feeds, financial news, press releases |

**Sources:** [README.md:48-50](), [news-apis-590/README.md:1-8]()

---

## Documentation Generation Flow

The News APIs documentation follows the same automated pipeline as all other categories in the repository:

```mermaid
graph TD
    subgraph "Data Source"
        APIFY["Apify Platform API<br/>api.apify.com/v2/store"]
    end
    
    subgraph "Ingestion"
        FETCH["fetch_apify_actors.js<br/>Paginated Retrieval"]
        JSON["apify_actors.json<br/>Raw Actor Data"]
    end
    
    subgraph "Processing"
        GEN["generate_readme_clean.js<br/>Category Filter"]
        FILTER["Filter Logic<br/>Category='News'"]
    end
    
    subgraph "Output"
        NEWS_DIR["news-apis-590/<br/>Directory"]
        NEWS_README["news-apis-590/README.md<br/>590 APIs Listed"]
    end
    
    APIFY -->|"HTTP GET"| FETCH
    FETCH -->|"Save All Actors"| JSON
    JSON -->|"Read Data"| GEN
    GEN -->|"Apply Category Filter"| FILTER
    FILTER -->|"Generate Markdown"| NEWS_README
    NEWS_README -->|"Located In"| NEWS_DIR
```

**Diagram: News APIs Documentation Generation Pipeline**

The generation process:
1. **Fetch Stage**: `fetch_apify_actors.js` retrieves all 10,577 actors from Apify
2. **Storage**: Raw data stored in `apify_actors.json`
3. **Filtering**: `generate_readme_clean.js` filters actors with category="News"
4. **Output**: Generates `news-apis-590/README.md` with 590 matching APIs

**Sources:** [README.md:1-96](), [news-apis-590/README.md:1-8]()

---

## News Source Classification

The 590 News APIs cover diverse source types and geographic regions:

```mermaid
graph TB
    subgraph "News Source Types"
        MAJOR["Major News Outlets<br/>ABC, BBC, CNN, Fox News<br/>Reuters, AP News, NBC"]
        REGIONAL["Regional/Country-Specific<br/>France Info, El Mercurio<br/>India Times, CBC Canada"]
        FINANCIAL["Financial News<br/>Bloomberg, CNBC, Forbes<br/>Investing.com, Reuters Finance"]
        TECH["Tech & Industry<br/>TechCrunch, HackerNews<br/>Product Hunt, Dev.to"]
        SOCIAL["Social News Aggregators<br/>Reddit, Mastodon<br/>Google News, RSS Feeds"]
        SPECIALIZED["Specialized Content<br/>Sports, Crypto, Lottery<br/>Press Releases, Academic"]
    end
    
    subgraph "Content Formats"
        ARTICLES["Full Article Text"]
        RSS["RSS/XML Feeds"]
        SEARCH["Search Results"]
        METADATA["Metadata Only"]
    end
    
    MAJOR --> ARTICLES
    REGIONAL --> ARTICLES
    FINANCIAL --> ARTICLES
    TECH --> ARTICLES
    SOCIAL --> RSS
    SOCIAL --> SEARCH
    SPECIALIZED --> METADATA
```

**Diagram: News Source Type Classification**

### Major Source Categories

1. **Mainstream Media Outlets** (~120 APIs)
   - Examples: ABC News, BBC, CNN, Fox News, New York Times
   - File references: [news-apis-590/README.md:24-27](), [news-apis-590/README.md:62-65]()

2. **Financial News Sources** (~90 APIs)
   - Examples: Bloomberg, CNBC, Forbes, Investing.com
   - File references: [news-apis-590/README.md:68-69](), [news-apis-590/README.md:165-168]()

3. **Tech News Platforms** (~80 APIs)
   - Examples: TechCrunch, HackerNews, Product Hunt
   - File references: [news-apis-590/README.md:490-491](), [news-apis-590/README.md:235-238]()

4. **Aggregator Services** (~110 APIs)
   - Examples: Google News, Reddit, RSS feeds, Feedly
   - File references: [news-apis-590/README.md:205-223](), [news-apis-590/README.md:409-425]()

5. **Regional/International** (~100 APIs)
   - Examples: France Info, El Mercurio, India Times
   - File references: [news-apis-590/README.md:179-180](), [news-apis-590/README.md:136-137](), [news-apis-590/README.md:262-263]()

6. **Specialized Content** (~90 APIs)
   - Examples: Sports (ESPN, NFL), Crypto (Cointelegraph), Academic (NASA, arXiv)
   - File references: [news-apis-590/README.md:143-146](), [news-apis-590/README.md:97-98](), [news-apis-590/README.md:334-335]()

**Sources:** [news-apis-590/README.md:9-590]()

---

## Common Data Extraction Patterns

News APIs implement several standard extraction patterns:

```mermaid
graph LR
    subgraph "Input Methods"
        URL["Direct Article URLs"]
        SEARCH["Search Queries"]
        CATEGORY["Category/Section URLs"]
        RSS_URL["RSS Feed URLs"]
    end
    
    subgraph "Scraping Strategies"
        HTTP["HTTP/Cheerio<br/>Lightweight"]
        BROWSER["Playwright/Puppeteer<br/>JavaScript-Heavy"]
        RSS_PARSE["RSS Parser<br/>XML Processing"]
        API_WRAP["API Wrapper<br/>Official APIs"]
    end
    
    subgraph "Output Data"
        TITLE["Article Title"]
        BODY["Full Text Content"]
        META["Author, Date, Source"]
        MEDIA["Images, Videos"]
        ENGAGE["Views, Comments"]
    end
    
    URL --> HTTP
    SEARCH --> BROWSER
    CATEGORY --> HTTP
    RSS_URL --> RSS_PARSE
    
    HTTP --> TITLE
    HTTP --> BODY
    HTTP --> META
    BROWSER --> TITLE
    BROWSER --> BODY
    BROWSER --> META
    BROWSER --> MEDIA
    RSS_PARSE --> TITLE
    RSS_PARSE --> META
    API_WRAP --> ENGAGE
```

**Diagram: Common News Extraction Patterns**

### Key Extraction Approaches

1. **HTTP-Based Scraping** (Most Common)
   - Used for: Static news sites, RSS feeds, simple article pages
   - Technology: Cheerio, lightweight HTML parsing
   - Example actors: Most newspaper scrapers
   - File references: [news-apis-590/README.md:24](), [news-apis-590/README.md:62]()

2. **Browser Automation**
   - Used for: JavaScript-heavy sites, dynamic loading, paywalled content
   - Technology: Playwright, Puppeteer
   - Example actors: Bloomberg, Medium (with bypass)
   - File references: [news-apis-590/README.md:68-70](), [news-apis-590/README.md:315-316]()

3. **RSS Feed Parsing**
   - Used for: Blog aggregation, multi-source feeds, newsletter content
   - Technology: XML parsers, RSS libraries
   - Example actors: RSS Feed Aggregator, Query RSS Feeds
   - File references: [news-apis-590/README.md:435-438]()

4. **API Integration**
   - Used for: Official news APIs, structured data sources
   - Technology: Direct API calls with authentication
   - Example actors: NewsData.io, Alpha Vantage integration
   - File references: [news-apis-590/README.md:354-355]()

**Sources:** [news-apis-590/README.md:9-590]()

---

## Specialized News Categories

### Financial & Market News

Financial news scrapers focus on real-time market data and economic indicators:

```mermaid
graph TD
    subgraph "Financial News Sources"
        BLOOMBERG["Bloomberg News Scraper<br/>bloomberg.com"]
        CNBC["CNBC Scraper<br/>cnbc.com"]
        INVESTING["Investing.com<br/>investing.com"]
        FINVIZ["Finviz Scraper<br/>finviz.com"]
        SEEKALPHA["Seeking Alpha<br/>seekingalpha.com"]
    end
    
    subgraph "Market Data"
        PRICES["Stock Prices"]
        EARNINGS["Earnings Reports"]
        SENTIMENT["Market Sentiment"]
        EVENTS["Economic Events"]
    end
    
    subgraph "Output Formats"
        JSON["JSON Dataset"]
        CSV["CSV Export"]
        ALERTS["Real-time Alerts"]
    end
    
    BLOOMBERG --> PRICES
    CNBC --> PRICES
    INVESTING --> EVENTS
    FINVIZ --> SENTIMENT
    SEEKALPHA --> EARNINGS
    
    PRICES --> JSON
    EVENTS --> CSV
    SENTIMENT --> ALERTS
```

**Diagram: Financial News Data Flow**

**Key Financial News APIs:**
- Bloomberg News Scraper: Bypasses paywall for premium content [news-apis-590/README.md:68-70]()
- Finviz Scraper: Market data and insider trades [news-apis-590/README.md:166]()
- Economics Calendar: Upcoming economic events [news-apis-590/README.md:133]()
- SEC EDGAR: Official company filings [news-apis-590/README.md:440-442]()

**Sources:** [news-apis-590/README.md:68-70](), [news-apis-590/README.md:166](), [news-apis-590/README.md:440-442]()

### Tech & Developer News

Tech-focused news sources for developer communities:

| API Name | Primary Source | Key Features |
|----------|---------------|--------------|
| Hacker News Scraper | news.ycombinator.com | Stories, comments, Show HN, Ask HN |
| TechCrunch Scraper | techcrunch.com | Articles, funding news, startups |
| Product Hunt Scraper | producthunt.com | Daily launches, rankings, maker data |
| Dev.to Intelligence | dev.to | Developer articles, engagement scores |
| GitHub Trending | github.com/trending | Trending repos, star counts |

**Sources:** [news-apis-590/README.md:235-240](), [news-apis-590/README.md:490-491](), [news-apis-590/README.md:394-398](), [news-apis-590/README.md:124]()

### Cryptocurrency News

Specialized crypto news aggregation:

```mermaid
graph LR
    SOURCES["Crypto News Sources"]
    COINTEL["Cointelegraph"]
    DECRYPT["Decrypt"]
    CRYPTO_NEWS["CryptoNews API"]
    ODAILY["ODAILY Flash News"]
    
    SOURCES --> COINTEL
    SOURCES --> DECRYPT
    SOURCES --> CRYPTO_NEWS
    SOURCES --> ODAILY
    
    COINTEL --> DATA["Structured Data"]
    DECRYPT --> DATA
    CRYPTO_NEWS --> DATA
    ODAILY --> DATA
    
    DATA --> SENTIMENT["Sentiment Analysis"]
    DATA --> TRACKING["Price Correlation"]
    DATA --> ALERTS["Breaking News Alerts"]
```

**Diagram: Crypto News Aggregation Flow**

**Sources:** [news-apis-590/README.md:97-111](), [news-apis-590/README.md:122](), [news-apis-590/README.md:363]()

---

## Use Case Patterns

### News Monitoring & Aggregation

Common use case: Multi-source news monitoring for specific topics

**Implementation Pattern:**
1. Configure multiple news scrapers (e.g., Google News, RSS feeds)
2. Set search keywords or categories
3. Schedule periodic runs (hourly/daily)
4. Deduplicate results across sources
5. Apply sentiment analysis or categorization
6. Store in unified dataset

**Example Actors:**
- Google News Scraper: Keyword-based monitoring [news-apis-590/README.md:205-223]()
- News Intelligence Pro: AI-powered aggregation [news-apis-590/README.md:349]()
- GDELT News Pipeline: Multi-source enrichment [news-apis-590/README.md:187]()

**Sources:** [news-apis-590/README.md:205-223](), [news-apis-590/README.md:349](), [news-apis-590/README.md:187]()

### Content Research & Analysis

Use case: Academic research, market analysis, trend tracking

**Implementation Pattern:**
1. Extract full article text from target sources
2. Collect metadata (author, date, publication)
3. Extract entities (companies, people, locations)
4. Perform text analysis (summarization, classification)
5. Build training datasets for ML models

**Example Actors:**
- Article Text Extractor: Clean text extraction [news-apis-590/README.md:51]()
- Smart Article Extractor: Auto-distinguishes articles [news-apis-590/README.md:452]()
- AI Article Scraper: LLM-ready content [news-apis-590/README.md:453]()

**Sources:** [news-apis-590/README.md:51](), [news-apis-590/README.md:452-453]()

### Brand & Reputation Monitoring

Use case: Track mentions of brands, executives, or topics

**Implementation Pattern:**
1. Set up keyword alerts across news sources
2. Monitor social news platforms (Reddit, Hacker News)
3. Track sentiment changes over time
4. Identify potential PR issues early
5. Generate daily/weekly digest reports

**Example Actors:**
- Reddit Advanced Scraper: Community sentiment [news-apis-590/README.md:410]()
- News Blindspot: Political coverage analysis [news-apis-590/README.md:347]()
- Comments Analyzer Agent: Negative sentiment detection [news-apis-590/README.md:280]()

**Sources:** [news-apis-590/README.md:410](), [news-apis-590/README.md:347](), [README.md:280]()

### Financial Market Intelligence

Use case: Trading signals, investment research, risk assessment

**Implementation Pattern:**
1. Scrape financial news in real-time
2. Extract company names, ticker symbols
3. Correlate news events with price movements
4. Generate trading signals or risk alerts
5. Track insider trading and SEC filings

**Example Actors:**
- Financial News Scraper: Multi-source market news [news-apis-590/README.md:165]()
- SEC EDGAR Scraper: Official filings [news-apis-590/README.md:440-442]()
- Capitol Trades Scraper: Politician trading activity [news-apis-590/README.md:83]()

**Sources:** [news-apis-590/README.md:165](), [news-apis-590/README.md:440-442](), [news-apis-590/README.md:83]()

---

## Technical Architecture

### Storage & Output Formats

All news scraper actors follow Apify's standard data storage patterns:

```mermaid
graph TB
    subgraph "Actor Execution"
        INPUT["Input Configuration"]
        SCRAPER["News Scraper Actor"]
        PROCESS["Data Processing"]
    end
    
    subgraph "Apify Storage"
        DATASET["Default Dataset<br/>Primary Results"]
        KV_STORE["Key-Value Store<br/>Media Files, Screenshots"]
        LOGS["Request Queue<br/>Crawl State"]
    end
    
    subgraph "Export Options"
        JSON["JSON<br/>Structured Data"]
        CSV["CSV<br/>Tabular Export"]
        XML["XML<br/>Legacy Systems"]
        EXCEL["Excel<br/>Business Users"]
    end
    
    INPUT --> SCRAPER
    SCRAPER --> PROCESS
    PROCESS --> DATASET
    PROCESS --> KV_STORE
    PROCESS --> LOGS
    
    DATASET --> JSON
    DATASET --> CSV
    DATASET --> XML
    DATASET --> EXCEL
```

**Diagram: News API Data Storage Architecture**

**Key Storage Components:**

1. **Default Dataset** - Primary structured data
   - Contains article records as JSON objects
   - Automatically created per actor run
   - Accessible via Apify API or web interface

2. **Key-Value Store** - Binary content
   - Stores images, PDFs, screenshots
   - Large text content (when exceeding dataset limits)
   - Temporary working files

3. **Request Queue** - Crawl management
   - Tracks URLs to be scraped
   - Handles pagination automatically
   - Ensures no duplicate processing

**Sources:** Based on Apify platform conventions

### Common Data Schema

While each news scraper may have unique fields, most follow this core schema:

```javascript
{
  "title": "Article headline or title",
  "url": "Direct link to article",
  "source": "Publication name",
  "author": "Article author(s)",
  "publishedDate": "ISO 8601 timestamp",
  "updatedDate": "Last update timestamp",
  "content": "Full article text",
  "summary": "Article excerpt/summary",
  "category": "News category/section",
  "tags": ["keyword1", "keyword2"],
  "imageUrl": "Featured image URL",
  "videoUrl": "Embedded video URL (if present)",
  "comments": 123,
  "views": 45678,
  "sentiment": "positive|negative|neutral"
}
```

**Sources:** Inferred from common patterns in [news-apis-590/README.md]()

### Integration with Other Categories

News APIs often work in conjunction with other API categories:

```mermaid
graph TB
    subgraph "News APIs"
        NEWS["News Scrapers<br/>590 APIs"]
    end
    
    subgraph "Related Categories"
        SOCIAL["Social Media APIs<br/>3,268 APIs"]
        AI["AI APIs<br/>1,208 APIs"]
        SEARCH["SEO Tools<br/>710 APIs"]
    end
    
    subgraph "Common Workflows"
        MONITOR["Social Listening<br/>News + Social"]
        ANALYZE["Content Analysis<br/>News + AI"]
        TREND["Trend Discovery<br/>News + SEO"]
    end
    
    NEWS --> MONITOR
    SOCIAL --> MONITOR
    
    NEWS --> ANALYZE
    AI --> ANALYZE
    
    NEWS --> TREND
    SEARCH --> TREND
```

**Diagram: Cross-Category Integration Patterns**

**Common Integration Patterns:**

1. **News + Social Media** - Cross-platform monitoring
   - Track news articles AND social discussions
   - Identify viral stories before mainstream coverage
   - Examples: [Social Media APIs](#6)

2. **News + AI** - Content intelligence
   - Automated summarization of articles
   - Sentiment analysis on news content
   - Entity extraction (companies, people, events)
   - Examples: [AI APIs](#9.1)

3. **News + SEO** - Content discovery
   - Track trending topics for content strategy
   - Monitor competitor coverage
   - Identify keyword opportunities
   - Examples: [SEO Tools APIs](#10.2)

**Sources:** [README.md:76-96]()

---

## Geographic & Language Coverage

The News APIs collection provides extensive global coverage:

### Regional Distribution

| Region | Approximate API Count | Key Sources |
|--------|----------------------|-------------|
| United States | ~180 | ABC, CNN, Fox News, NYT, Bloomberg |
| Europe | ~90 | BBC, Le Monde, T-Online, El País |
| Asia | ~60 | India Times, China News, Nikkei |
| Latin America | ~40 | El Mercurio, Brazilian sources |
| Africa | ~20 | African News Aggregator |
| Australia/Oceania | ~30 | News.com.au, NZ sources |
| Middle East | ~25 | Al Jazeera, regional sources |
| Global Aggregators | ~145 | Google News, Reuters, AP, RSS |

**Sources:** [news-apis-590/README.md:9-590]()

### Multi-Language Support

Many scrapers support language/region parameters:

- **Google News Scraper**: 70+ region/language combinations [news-apis-590/README.md:211]()
- **Cointelegraph Scraper**: 12 languages [news-apis-590/README.md:97]()
- **International Aggregators**: 100+ languages via RSS feeds [news-apis-590/README.md:435-438]()

**Sources:** [news-apis-590/README.md:97](), [news-apis-590/README.md:211](), [news-apis-590/README.md:435-438]()

---

## Performance & Cost Considerations

### Actor Pricing Models

News scrapers typically follow these pricing patterns:

1. **Pay Per Result** (Most Common)
   - Cost: $0.40-$2.50 per 1,000 articles
   - Examples: Google News Scraper, Reddit Posts
   - Best for: Variable volume needs
   - File references: [news-apis-590/README.md:221](), [news-apis-590/README.md:420]()

2. **Monthly Subscription**
   - Cost: $5-$25 per month for unlimited runs
   - Examples: LinkedIn Ads Scraper, some specialized scrapers
   - Best for: Regular monitoring needs
   - File references: [news-apis-590/README.md:223](), [news-apis-590/README.md:293]()

3. **Compute Time Based**
   - Cost: Based on actor run duration
   - Examples: Complex browser-based scrapers
   - Best for: Deep crawling, full-site extraction

**Sources:** [news-apis-590/README.md:221-223](), [news-apis-590/README.md:293]()

### Optimization Strategies

```mermaid
graph LR
    subgraph "Cost Optimization"
        LIGHT["Lightweight HTTP<br/>Lowest Cost"]
        CACHE["Result Caching<br/>Reduce Reruns"]
        FILTER["Smart Filtering<br/>Reduce Volume"]
        BATCH["Batch Processing<br/>Bulk Efficiency"]
    end
    
    subgraph "Speed Optimization"
        PARALLEL["Parallel Requests"]
        PROXY["Residential Proxies"]
        PAGINATION["Smart Pagination"]
    end
    
    subgraph "Quality Optimization"
        VALIDATE["Data Validation"]
        RETRY["Retry Logic"]
        DEDUP["Deduplication"]
    end
    
    LIGHT --> PARALLEL
    CACHE --> VALIDATE
    FILTER --> DEDUP
    BATCH --> PARALLEL
```

**Diagram: News Scraper Optimization Strategies**

**Best Practices:**

1. **Prefer HTTP-based scrapers** over browser automation when possible
   - 10-50x faster execution
   - 5-10x lower compute costs
   - Examples: Most newspaper scrapers use Cheerio

2. **Use result caching** for frequently accessed content
   - Store recent articles in dataset
   - Check cache before scraping
   - Set TTL based on content freshness needs

3. **Implement smart filtering** at source
   - Filter by date, category, keywords at scraper level
   - Reduces processing of irrelevant content
   - Lower data storage costs

4. **Batch related requests**
   - Group multiple article URLs in single run
   - Reduces actor startup overhead
   - More efficient proxy usage

**Sources:** Based on Apify platform best practices

---

## Summary

The Content & Media APIs category provides **590 specialized news extraction tools** covering:

- **Global News Outlets**: Major newspapers, TV networks, wire services
- **Financial News**: Real-time market data, earnings, economic events  
- **Tech News**: Developer communities, product launches, startups
- **Social News**: Reddit, Hacker News, community-driven content
- **Specialized Content**: Sports, crypto, academic, regional sources

These APIs integrate seamlessly with the broader Apify ecosystem, enabling workflows that combine news monitoring with social media analysis, AI-powered insights, and automated content operations.

For detailed listings of all 590 News APIs, see the [news-apis-590/README.md]() file. For related video content APIs, see [Videos APIs](#11). For social media news content, see [Social Media APIs](#6).

**Sources:** [README.md:1-96](), [news-apis-590/README.md:1-590]()

---

