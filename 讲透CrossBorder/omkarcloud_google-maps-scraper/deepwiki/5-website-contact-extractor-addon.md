<!-- source: DeepWiki mcp.deepwiki.com · repo omkarcloud/google-maps-scraper · page 5 Website Contact Extractor Addon · fetched 2026-11-17 -->

# Website Contact Extractor Addon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/contacts-websites.png](screenshots/contacts-websites.png)
- [screenshots/interested-websites.png](screenshots/interested-websites.png)
- [screenshots/website-contacts-scraper-button.png](screenshots/website-contacts-scraper-button.png)

</details>



The Website Contact Extractor Addon is an optional component of the Google Maps Scraper that enhances scraped business data by extracting email addresses and social media links from business websites. This feature helps users reach out to potential customers more effectively by providing additional contact channels beyond what is available in Google Maps data.

This document covers the purpose, configuration, and usage of the Website Contact Extractor Addon. For information about the main Google Maps Scraper functionality, see [Overview](#1) or [Features](#3).

```mermaid
graph TD
    subgraph "Website Contact Extractor System"
        WCEA["Website Contact Extractor Addon"]
        APIKey["RapidAPI Key"]
        ScrapeOptions["Extraction Options"]
        RapidAPIService["Website Social Scraper API"]
        ContactData["Contact Information"]
    end

    ScrapeOptions --> |"Option 1"| AllWebsites["Extract for All Places"]
    ScrapeOptions --> |"Option 2"| SelectedWebsites["Extract for Selected Websites"]
    
    AllWebsites --> |"Requires"| APIKey
    SelectedWebsites --> |"Requires"| APIKey
    
    APIKey --> |"Authenticates with"| RapidAPIService
    RapidAPIService --> |"Returns"| ContactData
    
    ContactData --> |"Enhances"| ScrapedResults["Scraped Google Maps Results"]
    
    subgraph "RapidAPI Plans"
        FreePlan["Free: 200 places/month"]
        BasicPlan["Basic: $6/1000 contacts"]
        PremiumPlan["Premium: $33/10000 contacts"]
    end
```

Sources: README.md:295-344

## Integration with Google Maps Scraper

The Website Contact Extractor Addon seamlessly integrates with the Google Maps Scraper to provide additional contact information that isn't directly available from Google Maps. This integration occurs at two possible points in the workflow:

1. **During initial search** - When configuring a search on the Home Page
2. **After results are obtained** - When viewing results on the Results Page

```mermaid
graph LR
    subgraph "Google Maps Scraper"
        HomePage["Home Page"]
        ResultsPage["Results Page"]
        ScrapedData["Google Maps Data"]
    end

    subgraph "Website Contact Extractor"
        ContactExtractor["Website Contact Extractor"]
        RapidAPI["RapidAPI Service"]
        ContactInfo["Contact Information"]
    end

    HomePage --> |"Configure with 'Email and Social Links Extraction'"| ContactExtractor
    ResultsPage --> |"Select 'Website Contact Extractor'"| ContactExtractor
    
    ContactExtractor --> |"API Request"| RapidAPI
    RapidAPI --> |"API Response"| ContactInfo
    
    ScrapedData --> |"Enhance with"| ContactInfo
    ContactInfo --> |"Added to"| EnhancedData["Enhanced Business Data"]
```

Sources: README.md:295-344

## Setup and Configuration

Before using the Website Contact Extractor Addon, users need to set up a RapidAPI account and obtain an API key for the Website Social Scraper API. This is a third-party service that powers the contact extraction functionality.

### RapidAPI Setup

1. Sign up for a RapidAPI account by visiting the RapidAPI website
2. Subscribe to the Website Social Scraper API (free plan available)
3. Copy the provided API key

The API key will be required when configuring the addon in the Google Maps Scraper interface.

```mermaid
flowchart TD
    A["1. Sign up on RapidAPI"] --> B["2. Subscribe to Website Social Scraper API"]
    B --> C["3. Copy the API key"]
    C --> D["4. Use API key in Google Maps Scraper"]
    
    subgraph "RapidAPI Authentication"
        E["API Key"] --> F["Authentication"]
        F --> G["API Access"]
    end
```

Sources: README.md:301-312

## Usage Options

The Website Contact Extractor Addon offers two distinct usage options, each suited for different extraction needs.

### Option 1: Extract for All Places

This option allows you to extract contact information for all places in a search query simultaneously. This is convenient for bulk extraction but may consume more API credits.

To use this option:
1. Enter your RapidAPI key in the "Email and Social Links Extraction" section on the Home Page
2. Run your search query with this option enabled

![Email and Social Links Extraction section](https://raw.githubusercontent.com/omkarcloud/google-maps-scraper/master/screenshots/social-section.png)

### Option 2: Extract for Selected Websites

This option allows you to selectively extract contact information only for specific websites that you're interested in. This approach is more cost-effective as it only uses API credits for websites you specifically want to target.

To use this option:
1. After obtaining search results, click the "Website Contact Extractor" button on the Results Page
2. Enter the specific websites you're interested in
3. Enter your RapidAPI key
4. Run the extraction

![Website Contact Extractor interface](https://raw.githubusercontent.com/omkarcloud/google-maps-scraper/master/screenshots/website-contacts-scraper.png)

Sources: README.md:314-333, README.md:324-332

## Extracted Data

The Website Contact Extractor Addon extracts the following information from business websites:

| Data Type | Description |
|-----------|-------------|
| Email Addresses | Business contact email addresses |
| LinkedIn | LinkedIn profile links |
| Facebook | Facebook page links |
| Twitter | Twitter/X profile links |
| Other Social Media | Additional social media platform links |

This information is then integrated with the existing Google Maps data to provide a more comprehensive business profile.

Sources: README.md:295-300

## Technical Integration

The Website Contact Extractor Addon works by:

1. Taking website URLs from Google Maps data
2. Sending these URLs to the RapidAPI Website Social Scraper service
3. Receiving contact information and social media links
4. Integrating this data with the original Google Maps data

From the technical perspective, this addon serves as a bridge between the Google Maps Scraper's internal data structure and the external RapidAPI service.

```mermaid
sequenceDiagram
    participant User
    participant GMScraper as "Google Maps Scraper"
    participant WCE as "Website Contact Extractor"
    participant RapidAPI as "RapidAPI Service"
    
    User->>GMScraper: Search for businesses
    GMScraper->>User: Return business data
    User->>WCE: Request contact extraction
    WCE->>User: Request API key
    User->>WCE: Provide API key
    WCE->>RapidAPI: Send website URLs
    RapidAPI->>WCE: Return contact data
    WCE->>GMScraper: Integrate contact data
    GMScraper->>User: Present enhanced data
```

Sources: README.md:314-332

## Pricing and Plans

The Website Contact Extractor Addon uses the Website Social Scraper API, which offers multiple pricing tiers:

| Plan | Price | Capacity | Cost per 1000 |
|------|-------|----------|---------------|
| Free | $0 | 200 places/month | $0 |
| Basic | $6 | 1,000 places | $6.00 |
| Premium | $33 | 10,000 places | $3.30 |

For most users, the Free Plan is sufficient, especially when using Option 2 (extracting contacts only for selected websites). This selective approach makes the most efficient use of the limited monthly quota.

Sources: README.md:334-348

## Best Practices

To make the most effective use of the Website Contact Extractor Addon:

1. **Be selective**: Not all websites will have easily extractable contact information. Prioritize websites that look well-maintained.

2. **Conserve API credits**: Use Option 2 (selective extraction) whenever possible to conserve your API credits.

3. **Verify information**: While the extraction process is automated, it's always good practice to verify critical contact information before using it for outreach.

4. **Respect privacy**: Ensure that your outreach activities comply with relevant data protection regulations.

Sources: README.md:334-348

## Limitations

- The Website Contact Extractor can only extract information that is publicly available on the website.
- Some websites may have contact information in formats that are difficult to automatically extract (e.g., contact information embedded in images).
- The extraction success rate varies depending on how websites structure their contact information.

Sources: README.md:295-348

---

