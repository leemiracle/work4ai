<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 12 Employment & Travel APIs · fetched 2026-11-17 -->

# Employment & Travel APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jobs-apis-848/README.md](jobs-apis-848/README.md)
- [travel-apis-397/README.md](travel-apis-397/README.md)

</details>



## Purpose and Scope

This section documents the **1,245 APIs** spanning employment and travel domains within the API Mega List repository. The Employment & Travel category encompasses:

- **848 Jobs APIs** ([12.1](#12.1)): Scrapers for job boards, applicant tracking systems, and recruitment platforms
- **397 Travel APIs** ([12.2](#12.2)): Extractors for accommodations, flights, reviews, and booking platforms

These two subcategories share common patterns in data extraction, review aggregation, and search result processing, making them natural companions in the repository structure. Both domains serve users seeking real-time information from dynamic, frequently-updated platforms.

For AI-powered content generation tools, see [AI APIs](#9.1). For real estate-specific listings, see [Real Estate APIs](#10.1).

**Sources:** [jobs-apis-848/README.md:1-9](), [travel-apis-397/README.md:1-9]()

---

## Repository Structure

The Employment & Travel APIs are organized into two dedicated subdirectories within the repository, each containing a README.md file with API catalog tables.

```mermaid
graph TB
    subgraph "Repository Root"
        ROOT["README.md<br/>Main Catalog<br/>10,498 APIs"]
    end
    
    subgraph "Employment & Travel Category (12)"
        OVERVIEW["Employment & Travel APIs<br/>1,245 Total APIs<br/>Documentation Page"]
    end
    
    subgraph "Jobs Subcategory (12.1)"
        JOBS_DIR["jobs-apis-848/"]
        JOBS_README["jobs-apis-848/README.md<br/>848 Job Scraper APIs"]
    end
    
    subgraph "Travel Subcategory (12.2)"
        TRAVEL_DIR["travel-apis-397/"]
        TRAVEL_README["travel-apis-397/README.md<br/>397 Travel APIs"]
    end
    
    ROOT --> OVERVIEW
    OVERVIEW --> JOBS_DIR
    OVERVIEW --> TRAVEL_DIR
    JOBS_DIR --> JOBS_README
    TRAVEL_DIR --> TRAVEL_README
    
    JOBS_README --> |"848 entries"| JOB_TABLE["Markdown Table<br/>API Name | Description"]
    TRAVEL_README --> |"397 entries"| TRAVEL_TABLE["Markdown Table<br/>API Name | Description"]
```

**Diagram: Employment & Travel Category File Structure**

Each README follows the standard format established by `generate_readme_clean.js`, containing:
- Category header with API count
- Back-navigation link to main list
- Markdown table with two columns: `API Name` and `Description`
- Individual API entries with Apify platform links

**Sources:** [jobs-apis-848/README.md:1-11](), [travel-apis-397/README.md:1-11]()

---

## Jobs APIs Overview (848 APIs)

### Platform Distribution

The Jobs category targets major employment platforms and applicant tracking systems. The APIs extract job listings, company details, salary data, and application information.

```mermaid
graph LR
    subgraph "Major Job Platforms"
        LINKEDIN["LinkedIn Jobs<br/>~50+ scrapers<br/>Most variations"]
        INDEED["Indeed.com<br/>~30+ scrapers<br/>Global coverage"]
        GLASSDOOR["Glassdoor<br/>~25+ scrapers<br/>Salary + reviews"]
        UPWORK["Upwork<br/>~10+ scrapers<br/>Freelance focus"]
    end
    
    subgraph "Regional Job Boards"
        GERMANY["German Boards<br/>Arbeitsagentur<br/>StepStone"]
        FRANCE["French Boards<br/>Apec<br/>HelloWork"]
        OTHER_REGION["Other Regional<br/>Bayt (Middle East)<br/>Foundit (India)"]
    end
    
    subgraph "Specialized Platforms"
        TECH["Tech Jobs<br/>BuiltIn<br/>Y Combinator"]
        ATS["ATS Systems<br/>Greenhouse<br/>Workday<br/>Ashby"]
        REMOTE["Remote Jobs<br/>FlexJobs<br/>Himalayas"]
    end
    
    JOBS_CAT["jobs-apis-848/<br/>README.md<br/>848 Total APIs"]
    
    JOBS_CAT --> LINKEDIN
    JOBS_CAT --> INDEED
    JOBS_CAT --> GLASSDOOR
    JOBS_CAT --> UPWORK
    JOBS_CAT --> GERMANY
    JOBS_CAT --> FRANCE
    JOBS_CAT --> OTHER_REGION
    JOBS_CAT --> TECH
    JOBS_CAT --> ATS
    JOBS_CAT --> REMOTE
```

**Diagram: Jobs APIs Platform Coverage**

### Common Data Extraction Patterns

Job scraper APIs typically extract the following data fields across platforms:

| Data Category | Common Fields | Example APIs |
|--------------|---------------|--------------|
| **Job Details** | Title, description, requirements, responsibilities | LinkedIn Jobs Scraper, Indeed Scraper |
| **Compensation** | Salary range, currency, payment frequency, benefits | Glassdoor Jobs, Dice.com Scraper |
| **Company Info** | Name, size, industry, ratings, culture scores | Company Employees Scraper |
| **Location** | City, state, country, remote options, hybrid policies | FlexJobs, Remote Jobs scrapers |
| **Application** | Apply URL, application deadline, posting date | All job scrapers |
| **Recruiter** | Contact info, hiring manager details | LinkedIn with company insights |

**Sources:** [jobs-apis-848/README.md:10-408]()

### Pricing Models in Jobs APIs

The Jobs category demonstrates multiple pricing strategies implemented by different actor developers:

```mermaid
graph TD
    subgraph "Pricing Models"
        FREE["Free Scrapers<br/>No cost, limited features<br/>Example: Free Linkedin Job Scraper"]
        PPR["Pay Per Result (PPR)<br/>$0.99-$4/1000 results<br/>Example: Fast Indeed Jobs Scraper"]
        RENTAL["Rental/Subscription<br/>Monthly unlimited<br/>Example: LinkedIn subscriptions $19.99/mo"]
        CHEAP["Budget Scrapers<br/>$1-$2/1000 results<br/>Example: Cheap Randstad scrapers"]
    end
    
    DEVELOPERS["Actor Developers<br/>Multiple providers"]
    
    DEVELOPERS --> FREE
    DEVELOPERS --> PPR
    DEVELOPERS --> RENTAL
    DEVELOPERS --> CHEAP
```

**Diagram: Jobs API Pricing Strategies**

Notable pricing examples:
- **Fast Indeed Jobs Scraper**: `[$0.99/1K]` - [jobs-apis-848/README.md:41]()
- **LinkedIn Email Scraper**: `$19.99/mo Unlimited` - [jobs-apis-848/README.md:29]()
- **Bundesagentur für Arbeit**: `$2.00/1k` - [jobs-apis-848/README.md:159-160]()

**Sources:** [jobs-apis-848/README.md:27-29, 41-43, 159-183]()

---

## Travel APIs Overview (397 APIs)

### Service Type Distribution

Travel APIs span multiple service categories within the hospitality and transportation industries:

```mermaid
graph TB
    subgraph "Accommodation Services"
        AIRBNB["Airbnb Scrapers<br/>~60+ variations<br/>Listings, reviews, prices"]
        BOOKING["Booking.com<br/>~25+ scrapers<br/>Hotels, reviews, availability"]
        HOTELS["Hotels.com<br/>~10+ scrapers<br/>Rooms, images, prices"]
        VRBO["VRBO/Expedia<br/>Vacation rentals"]
    end
    
    subgraph "Flight Services"
        SKYSCANNER["Skyscanner<br/>~10+ scrapers<br/>Flights, hotels, cars"]
        GOOGLE_FLIGHTS["Google Flights<br/>Multiple scrapers<br/>Price trends"]
        KAYAK["Kayak<br/>Flights, hotels<br/>Price comparison"]
    end
    
    subgraph "Ground Transportation"
        CAR_RENTAL["Car Rentals<br/>Booking.com Cars<br/>Skyscanner Cars"]
        TAXIS["Airport Taxis<br/>Transfer services"]
    end
    
    subgraph "Activities & Reviews"
        TRIPADVISOR["TripAdvisor<br/>~30+ scrapers<br/>Reviews, ratings"]
        RESTAURANTS["Restaurants<br/>OpenTable, Yelp<br/>DoorDash, UberEats"]
        TOURS["Tours & Activities<br/>GetYourGuide<br/>Viator, Klook"]
    end
    
    TRAVEL_CAT["travel-apis-397/<br/>README.md<br/>397 Total APIs"]
    
    TRAVEL_CAT --> AIRBNB
    TRAVEL_CAT --> BOOKING
    TRAVEL_CAT --> HOTELS
    TRAVEL_CAT --> VRBO
    TRAVEL_CAT --> SKYSCANNER
    TRAVEL_CAT --> GOOGLE_FLIGHTS
    TRAVEL_CAT --> KAYAK
    TRAVEL_CAT --> CAR_RENTAL
    TRAVEL_CAT --> TAXIS
    TRAVEL_CAT --> TRIPADVISOR
    TRAVEL_CAT --> RESTAURANTS
    TRAVEL_CAT --> TOURS
```

**Diagram: Travel APIs Service Categories**

**Sources:** [travel-apis-397/README.md:10-408]()

### Accommodation Data Structures

Accommodation scrapers extract comprehensive property information across multiple data dimensions:

| Data Category | Typical Fields | Example Scrapers |
|--------------|----------------|------------------|
| **Property Info** | Name, type, address, coordinates, amenities | Airbnb Scraper, Booking Scraper |
| **Pricing** | Nightly rate, total cost, cleaning fees, taxes, discounts | Airbnb Price Scraper, Trip.com |
| **Availability** | Calendar data, blocked dates, minimum stay | Airbnb Occupancy Scraper |
| **Reviews** | Rating, text, date, reviewer info, host response | Airbnb Reviews, Booking Reviews |
| **Host Details** | Profile, response time, verification, listings count | Airbnb Host Details Scraper |
| **Images** | Property photos, room types, amenities visuals | Airbnb Images Scraper |

**Sources:** [travel-apis-397/README.md:11-88]()

### Review Aggregation APIs

A unique feature of travel APIs is the prevalence of multi-platform review aggregators:

```mermaid
graph LR
    INPUT["Hotel/Restaurant<br/>Name or URL"]
    
    subgraph "Review Aggregators"
        HOTEL_AGG["Hotel Review Aggregator<br/>Combines multiple sources"]
        REST_AGG["Restaurant Review Aggregator<br/>Multi-platform scraping"]
    end
    
    subgraph "Source Platforms"
        TRIPADVISOR["TripAdvisor"]
        YELP["Yelp"]
        GOOGLE["Google Maps"]
        BOOKING["Booking.com"]
        EXPEDIA["Expedia/Hotels.com"]
        AIRBNB["Airbnb"]
        DOORDASH["DoorDash"]
        UBEREATS["UberEats"]
    end
    
    OUTPUT["Unified Dataset<br/>JSON/CSV/Excel<br/>All reviews combined"]
    
    INPUT --> HOTEL_AGG
    INPUT --> REST_AGG
    
    HOTEL_AGG --> TRIPADVISOR
    HOTEL_AGG --> YELP
    HOTEL_AGG --> GOOGLE
    HOTEL_AGG --> BOOKING
    HOTEL_AGG --> EXPEDIA
    HOTEL_AGG --> AIRBNB
    
    REST_AGG --> YELP
    REST_AGG --> GOOGLE
    REST_AGG --> DOORDASH
    REST_AGG --> UBEREATS
    REST_AGG --> TRIPADVISOR
    
    TRIPADVISOR --> OUTPUT
    YELP --> OUTPUT
    GOOGLE --> OUTPUT
    BOOKING --> OUTPUT
    EXPEDIA --> OUTPUT
    AIRBNB --> OUTPUT
    DOORDASH --> OUTPUT
    UBEREATS --> OUTPUT
```

**Diagram: Multi-Platform Review Aggregation Architecture**

Notable examples:
- **Hotel Review Aggregator**: Combines Tripadvisor, Yelp, Google Maps, Expedia, Hotels.com, Booking.com, Airbnb - [travel-apis-397/README.md:244]()
- **Restaurant Review Aggregator**: Aggregates Yelp, Google Maps, Doordash, UberEats, Tripadvisor, Facebook - [travel-apis-397/README.md:306]()

**Sources:** [travel-apis-397/README.md:244, 306]()

---

## Data Generation Pipeline

### Documentation Generation Process

The Employment & Travel APIs documentation is automatically generated through the same pipeline used for all categories:

```mermaid
sequenceDiagram
    participant APIFY as "Apify Platform API"
    participant FETCH as "fetch_apify_actors.js"
    participant JSON as "apify_actors.json"
    participant GEN as "generate_readme_clean.js"
    participant JOBS as "jobs-apis-848/README.md"
    participant TRAVEL as "travel-apis-397/README.md"
    
    Note over APIFY: 10,577 total actors<br/>including jobs & travel
    
    FETCH->>APIFY: HTTP GET requests<br/>Paginated batches
    APIFY-->>FETCH: Actor metadata<br/>with categories
    
    FETCH->>JSON: Write complete dataset
    Note over JSON: All actors<br/>with category tags
    
    GEN->>JSON: Read actor data
    JSON-->>GEN: 10,577 actors
    
    GEN->>GEN: Filter by category="Jobs"<br/>Extract 848 actors
    GEN->>JOBS: Generate markdown table<br/>API Name | Description
    
    GEN->>GEN: Filter by category="Travel"<br/>Extract 397 actors
    GEN->>TRAVEL: Generate markdown table<br/>API Name | Description
    
    Note over JOBS,TRAVEL: Documentation ready<br/>1,245 APIs total
```

**Diagram: Employment & Travel Documentation Pipeline**

The generation process:
1. `fetch_apify_actors.js` retrieves all actors from Apify's API
2. Data stored in `apify_actors.json` with category metadata
3. `generate_readme_clean.js` filters actors by category
4. Separate README files generated for `jobs-apis-848/` and `travel-apis-397/`
5. Each entry includes API name, description, and Apify link with affiliate parameter `?fpr=p2hrc6`

**Sources:** Documentation generation system described in diagrams 2 and 4 from high-level architecture

---

## API Entry Format and Metadata

### Markdown Table Structure

Both Jobs and Travel README files use identical table formatting:

```markdown
| API Name | Description |
|----------|-------------|
| [API Display Name](https://apify.com/actor-path?fpr=p2hrc6) | Brief description text... |
```

**Sources:** [jobs-apis-848/README.md:9-11](), [travel-apis-397/README.md:9-11]()

### Common Naming Conventions

API names follow several patterns indicating features or pricing:

| Pattern | Meaning | Example |
|---------|---------|---------|
| `⚡` or `🔥` | Fast/optimized | `⚡️ Linkedin Jobs Scraper` |
| `💎` | Premium features | `💎 Leads Scraper` |
| `[PPR]` or `[PPE]` | Pay Per Result/Event | `Fast Indeed [PPR]` |
| `[Rental]` | Subscription model | `LinkedIn Scraper [RENTAL]` |
| `[$X/1K]` | Price per 1000 results | `[$0.99/1K]` |
| `Advanced` | Enhanced features | `Advanced LinkedIn Job Scraper` |
| `Ultimate` or `Pro` | Professional tier | `Ultimate Yelp Scraper` |
| Geographic flags | Regional support | `🇩🇪`, `🇫🇷`, `🇪🇺` |

**Sources:** [jobs-apis-848/README.md:14-183](), [travel-apis-397/README.md:11-88]()

### Description Content Analysis

API descriptions typically include:

1. **Platform scope**: Which sites are scraped (LinkedIn, Indeed, Airbnb, etc.)
2. **Data fields**: What information is extracted (salary, ratings, prices)
3. **Features**: Filters, pagination, bulk processing, no-login options
4. **Use cases**: Lead generation, market research, competitor analysis
5. **Geographic coverage**: Countries/regions supported
6. **Output formats**: JSON, CSV, Excel, HTML

**Example from Jobs category:**
```
🌍All Jobs Scraper - LinkedIn, Indeed, Glassdoor
Unified job scraper for Indeed, LinkedIn, Glassdoor & ZipRecruiter — 
extract 40+ data fields from 70+ countries in one API call.
```
[jobs-apis-848/README.md:20]()

**Example from Travel category:**
```
Airbnb &#124; Search &#124; Detail &#124; Scraper &#124; Richest output &#124; $0.85/1K
Scrape Airbnb rentals with comprehensive data extraction. Get property descriptions, 
locations with coordinates, detailed pricing (base/discounts/fees), ratings, 
host profiles, structured amenities...
```
[travel-apis-397/README.md:25]()

**Sources:** [jobs-apis-848/README.md:20-100](), [travel-apis-397/README.md:25-100]()

---

## Cross-Category Integration Patterns

### Shared Infrastructure for Jobs and Travel

Both subcategories share common technical patterns and use cases:

```mermaid
graph TB
    subgraph "Common Extraction Patterns"
        SEARCH["Search Result Scraping<br/>Pagination handling<br/>Filter application"]
        DETAIL["Detail Page Extraction<br/>Full entity data<br/>Related entities"]
        REVIEW["Review Aggregation<br/>Rating systems<br/>User feedback"]
        CONTACT["Contact Information<br/>Emails, phones<br/>Social profiles"]
    end
    
    subgraph "Jobs APIs Application"
        JOB_SEARCH["Job Search Results<br/>LinkedIn, Indeed searches"]
        JOB_DETAIL["Job Detail Pages<br/>Full descriptions, requirements"]
        JOB_REVIEW["Company Reviews<br/>Glassdoor, ratings"]
        JOB_CONTACT["Recruiter Contact<br/>Hiring manager info"]
    end
    
    subgraph "Travel APIs Application"
        TRAVEL_SEARCH["Accommodation Search<br/>Airbnb, Booking searches"]
        TRAVEL_DETAIL["Property Details<br/>Amenities, pricing, availability"]
        TRAVEL_REVIEW["Guest Reviews<br/>TripAdvisor, platform reviews"]
        TRAVEL_CONTACT["Host/Property Contact<br/>Manager information"]
    end
    
    SEARCH --> JOB_SEARCH
    SEARCH --> TRAVEL_SEARCH
    
    DETAIL --> JOB_DETAIL
    DETAIL --> TRAVEL_DETAIL
    
    REVIEW --> JOB_REVIEW
    REVIEW --> TRAVEL_REVIEW
    
    CONTACT --> JOB_CONTACT
    CONTACT --> TRAVEL_CONTACT
```

**Diagram: Shared Extraction Patterns Across Jobs and Travel Categories**

**Sources:** Analysis of patterns across [jobs-apis-848/README.md]() and [travel-apis-397/README.md]()

### Email and Contact Scraping

A significant overlap exists in email/contact extraction APIs:

| Jobs Email Scrapers | Travel Email Scrapers | Common Features |
|---------------------|----------------------|-----------------|
| LinkedIn Email Scraper | Airbnb Email Scraper | Search by keywords |
| Company Email Finder | Hotel Contact Extractor | Domain filtering |
| Recruiter Contact Tools | Host Email Discovery | Proxy support |
| Professional Database ($19.99/mo) | Property Manager Contacts | Bulk processing |

Both categories utilize similar contact extraction infrastructure but target different user bases (recruiters vs. property managers/travel agents).

**Sources:** [jobs-apis-848/README.md:27-31, 196, 251](), [travel-apis-397/README.md:23, 28, 163, 256]()

---

## Market Size and Platform Coverage

### Platform Diversity Statistics

The 1,245 APIs in this category demonstrate significant platform diversity:

```mermaid
graph LR
    subgraph "Jobs Platforms (848 APIs)"
        direction TB
        JOB_MAJOR["Major Platforms<br/>LinkedIn: ~50<br/>Indeed: ~30<br/>Glassdoor: ~25"]
        JOB_REGION["Regional Boards<br/>Germany: ~20<br/>France: ~15<br/>Others: ~30"]
        JOB_ATS["ATS Systems<br/>Greenhouse: ~10<br/>Workday: ~8<br/>Others: ~15"]
        JOB_NICHE["Niche Platforms<br/>~645 variations"]
    end
    
    subgraph "Travel Platforms (397 APIs)"
        direction TB
        TRAVEL_MAJOR["Major Platforms<br/>Airbnb: ~60<br/>Booking: ~25<br/>TripAdvisor: ~30"]
        TRAVEL_FLIGHT["Flight Services<br/>Skyscanner: ~10<br/>Google: ~8<br/>Others: ~15"]
        TRAVEL_REVIEW["Review Sites<br/>Yelp: ~20<br/>OpenTable: ~10"]
        TRAVEL_NICHE["Other Services<br/>~219 variations"]
    end
    
    TOTAL["Employment & Travel<br/>1,245 Total APIs"]
    
    TOTAL --> JOB_MAJOR
    TOTAL --> JOB_REGION
    TOTAL --> JOB_ATS
    TOTAL --> JOB_NICHE
    TOTAL --> TRAVEL_MAJOR
    TOTAL --> TRAVEL_FLIGHT
    TOTAL --> TRAVEL_REVIEW
    TOTAL --> TRAVEL_NICHE
```

**Diagram: Platform Coverage Distribution**

### Geographic Coverage

Both categories show strong international representation:

| Region | Jobs APIs Examples | Travel APIs Examples |
|--------|-------------------|---------------------|
| **North America** | Indeed US, LinkedIn, Dice.com | Airbnb US, Booking.com, Hotels.com |
| **Europe** | Arbeitsagentur (DE), Apec (FR), CV Library (UK) | Booking.com, HolidayCheck (DE), Jet2 (UK) |
| **Asia-Pacific** | 51jobs (CN), Careerviet (VN), Daijob (JP) | Agoda, MakeMyTrip (IN), Trip.com |
| **Middle East** | Bayt, GulfTalent, Dubizzle Jobs | Property24, Dubizzle (UAE) |
| **Latin America** | Computrabajo, Catho (BR) | Various regional platforms |

**Sources:** [jobs-apis-848/README.md:83, 153-162, 176, 211](), [travel-apis-397/README.md:140-147, 237-238]()

---

## Use Cases and Applications

### Jobs APIs Primary Use Cases

```mermaid
graph TD
    JOBS_APIs["Jobs APIs<br/>848 scrapers"]
    
    subgraph "Recruitment & HR"
        TALENT["Talent Acquisition<br/>Candidate sourcing<br/>Pipeline building"]
        MARKET["Market Research<br/>Salary benchmarking<br/>Skills analysis"]
        COMPETE["Competitive Intelligence<br/>Competitor hiring<br/>Market trends"]
    end
    
    subgraph "Data & Analytics"
        AGGREGATION["Job Board Aggregation<br/>Multi-source feeds<br/>Unified listings"]
        ANALYSIS["Labor Market Analysis<br/>Trend identification<br/>Industry insights"]
        ML["ML Training Data<br/>NLP models<br/>Classification systems"]
    end
    
    subgraph "Automation"
        ALERTS["Job Alerts<br/>Real-time notifications<br/>Custom criteria"]
        APPLICATION["Auto-Application<br/>Resume matching<br/>Form filling"]
        TRACKING["Posting Tracking<br/>Monitor competitors<br/>Track openings"]
    end
    
    JOBS_APIs --> TALENT
    JOBS_APIs --> MARKET
    JOBS_APIs --> COMPETE
    JOBS_APIs --> AGGREGATION
    JOBS_APIs --> ANALYSIS
    JOBS_APIs --> ML
    JOBS_APIs --> ALERTS
    JOBS_APIs --> APPLICATION
    JOBS_APIs --> TRACKING
```

**Diagram: Jobs APIs Use Case Categories**

**Sources:** Derived from API descriptions in [jobs-apis-848/README.md:14-408]()

### Travel APIs Primary Use Cases

```mermaid
graph TD
    TRAVEL_APIs["Travel APIs<br/>397 scrapers"]
    
    subgraph "Travel Businesses"
        METASEARCH["Metasearch Engines<br/>Price comparison<br/>Multi-platform search"]
        OTA["OTA Platforms<br/>Booking aggregation<br/>Inventory management"]
        PRICING["Dynamic Pricing<br/>Revenue optimization<br/>Competitor monitoring"]
    end
    
    subgraph "Analysis & Research"
        SENTIMENT["Sentiment Analysis<br/>Review mining<br/>Quality scoring"]
        MARKET_TRAVEL["Market Research<br/>Trend analysis<br/>Demand forecasting"]
        COMP_INTEL["Competitive Analysis<br/>Rate shopping<br/>Feature comparison"]
    end
    
    subgraph "Content & Marketing"
        CONTENT["Content Generation<br/>Listing descriptions<br/>SEO optimization"]
        LEADS["Lead Generation<br/>Property manager contacts<br/>B2B outreach"]
        MONITORING["Performance Monitoring<br/>Review tracking<br/>Reputation management"]
    end
    
    TRAVEL_APIs --> METASEARCH
    TRAVEL_APIs --> OTA
    TRAVEL_APIs --> PRICING
    TRAVEL_APIs --> SENTIMENT
    TRAVEL_APIs --> MARKET_TRAVEL
    TRAVEL_APIs --> COMP_INTEL
    TRAVEL_APIs --> CONTENT
    TRAVEL_APIs --> LEADS
    TRAVEL_APIs --> MONITORING
```

**Diagram: Travel APIs Use Case Categories**

**Sources:** Derived from API descriptions in [travel-apis-397/README.md:11-408]()

---

## Technical Implementation Details

### Common Technical Features

Both Jobs and Travel APIs share technical capabilities:

| Feature Category | Implementation | Example APIs |
|-----------------|----------------|--------------|
| **Authentication** | No-login/cookie-free scraping | `LinkedIn Jobs (No Cookies)`, `Airbnb` |
| **Pagination** | Automatic page traversal | Most search scrapers |
| **Filtering** | Advanced search parameters | Platform-specific filters |
| **Proxies** | Residential proxy support | Recommended for reliability |
| **Rate Limiting** | Throttling and retry logic | Built into actors |
| **Output Formats** | JSON, CSV, Excel, HTML | All scrapers |
| **Scheduling** | Cron-based automation | Apify platform feature |
| **API Access** | RESTful endpoints | Apify API integration |

**Sources:** Technical features mentioned throughout [jobs-apis-848/README.md]() and [travel-apis-397/README.md]()

### Scraping Architecture Patterns

```mermaid
graph TB
    subgraph "Input Layer"
        URL_INPUT["URL Input<br/>Search URLs<br/>Detail page URLs"]
        PARAM_INPUT["Parameter Input<br/>Keywords, filters<br/>Date ranges"]
    end
    
    subgraph "Processing Layer"
        BROWSER["Browser Automation<br/>Puppeteer/Playwright<br/>For dynamic sites"]
        HTTP["HTTP Requests<br/>Cheerio/Axios<br/>For static content"]
        API_DIRECT["Direct API Calls<br/>Reverse-engineered<br/>Platform APIs"]
    end
    
    subgraph "Extraction Layer"
        PARSER["HTML Parsing<br/>CSS selectors<br/>XPath queries"]
        JSON_PARSE["JSON Extraction<br/>API responses<br/>Embedded data"]
        PAGINATION["Pagination Handler<br/>Auto-scroll<br/>Next-page logic"]
    end
    
    subgraph "Output Layer"
        DATASET["Apify Dataset<br/>Structured storage<br/>Query interface"]
        EXPORT["Export Formats<br/>JSON, CSV, Excel<br/>Direct download"]
    end
    
    URL_INPUT --> BROWSER
    URL_INPUT --> HTTP
    URL_INPUT --> API_DIRECT
    PARAM_INPUT --> BROWSER
    PARAM_INPUT --> HTTP
    PARAM_INPUT --> API_DIRECT
    
    BROWSER --> PARSER
    HTTP --> PARSER
    API_DIRECT --> JSON_PARSE
    
    PARSER --> PAGINATION
    JSON_PARSE --> PAGINATION
    
    PAGINATION --> DATASET
    DATASET --> EXPORT
```

**Diagram: Common Scraping Architecture for Jobs and Travel APIs**

**Sources:** Technical patterns inferred from API descriptions across both categories

---

## Category Statistics and Insights

### API Volume by Platform Type

| Platform Type | Jobs Count | Travel Count | Total |
|--------------|-----------|--------------|-------|
| Major Platforms (LinkedIn, Airbnb, etc.) | ~150 | ~115 | 265 |
| Regional/National Services | ~120 | ~40 | 160 |
| Review Aggregators | ~30 | ~80 | 110 |
| Specialized Services | ~548 | ~162 | 710 |
| **Total** | **848** | **397** | **1,245** |

### Pricing Model Distribution

Estimated distribution based on visible pricing indicators:

- **Free/Open**: ~10% (mostly basic functionality)
- **Pay Per Result**: ~40% (usage-based, $0.5-$4 per 1000)
- **Rental/Subscription**: ~20% (monthly unlimited, $10-$50/month)
- **Custom/Enterprise**: ~30% (pricing not disclosed)

### Update Frequency

The category documentation is regenerated through the automated pipeline:
- `fetch_apify_actors.js` can retrieve latest actor data on demand
- `generate_readme_clean.js` regenerates README files with current counts
- System supports daily updates to stay synchronized with Apify platform

**Sources:** High-level architecture diagram 2 (Documentation Generation Pipeline)

---

## Relationship to Other Categories

### Integration with Related Categories

```mermaid
graph LR
    subgraph "Employment & Travel (12)"
        JOBS["Jobs APIs<br/>12.1<br/>848 APIs"]
        TRAVEL["Travel APIs<br/>12.2<br/>397 APIs"]
    end
    
    subgraph "Related Categories"
        LEAD_GEN["Lead Generation<br/>5<br/>3,452 APIs"]
        SOCIAL["Social Media<br/>6<br/>3,268 APIs"]
        REAL_ESTATE["Real Estate<br/>10.1<br/>851 APIs"]
        NEWS["News APIs<br/>11.1<br/>590 APIs"]
        SEO["SEO Tools<br/>10.2<br/>710 APIs"]
    end
    
    JOBS -.->|"Contact extraction<br/>Professional data"| LEAD_GEN
    JOBS -.->|"LinkedIn scraping<br/>Profile data"| SOCIAL
    JOBS -.->|"Company data<br/>Business intel"| SEO
    
    TRAVEL -.->|"Property contact<br/>Host emails"| LEAD_GEN
    TRAVEL -.->|"Review data<br/>Social signals"| SOCIAL
    TRAVEL -.->|"Property listings<br/>Real estate overlap"| REAL_ESTATE
    TRAVEL -.->|"Local business<br/>Restaurant data"| NEWS
    TRAVEL -.->|"Location data<br/>SEO research"| SEO
```

**Diagram: Cross-Category Relationships**

### Functional Overlaps

- **With Lead Generation ([5](#5))**: Email/contact extraction, professional database access, B2B outreach
- **With Social Media ([6](#6))**: LinkedIn job scraping, platform-based recruitment, social signals
- **With Real Estate ([10.1](#10.1))**: Property rental listings (Airbnb, VRBO), location data, market analysis
- **With SEO Tools ([10.2](#10.2))**: Local business data, review scraping, structured data extraction
- **With Business Intelligence ([10](#10))**: Salary benchmarking, market trends, competitive analysis

**Sources:** Category relationships from high-level architecture diagram 3 (API Category Ecosystem)

---

## Summary

The Employment & Travel APIs category represents **11.9% of the total API Mega List** (1,245 out of 10,498 APIs), providing comprehensive coverage of:

- **Job boards and recruitment platforms**: 848 scrapers across global and regional job sites
- **Travel and hospitality services**: 397 extractors for accommodations, flights, reviews, and bookings
- **Multi-platform aggregation**: Review collectors and search consolidators
- **Contact and lead generation**: Email/phone extraction for recruiters and travel businesses
- **Market intelligence**: Pricing data, availability tracking, and competitive analysis

Both subcategories follow the automated documentation pipeline established by `fetch_apify_actors.js` and `generate_readme_clean.js`, with data sourced from the Apify platform and organized into structured markdown tables in their respective directories.

For detailed information on specific platform scrapers, see [Jobs APIs](#12.1) and [Travel APIs](#12.2).

**Sources:** [jobs-apis-848/README.md:1-408](), [travel-apis-397/README.md:1-408](), repository structure diagrams

---

