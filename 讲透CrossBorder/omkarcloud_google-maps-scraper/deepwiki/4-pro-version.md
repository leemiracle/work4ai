<!-- source: DeepWiki mcp.deepwiki.com · repo omkarcloud/google-maps-scraper · page 4 Pro Version · fetched 2026-11-17 -->

# Pro Version

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed information about the Pro Version of the Google Maps Scraper, including its features, activation process, and technical implementation. For information about basic functionality available in all versions, see [Overview](#1).

## Purpose and Scope

The Pro Version extends the capabilities of the free version, offering unlimited searches, country-level scraping, and reviews extraction. This page documents how the Pro Version differs from the free version, the activation process, and the technical details of the Pro-specific features.

Sources: [README.md:196-203]()

## Pro Version vs Free Version Comparison

### Feature Comparison

The following table highlights the key differences between the Free and Pro versions:

| Feature | Free Version | Pro Version |
|---------|-------------|-------------|
| Search Limit | 20 searches per month | Unlimited (lifetime) |
| Country-Level Scraping | ❌ | ✅ |
| Reviews Scraping | ❌ | ✅ |
| Data Points | Basic | 40+ comprehensive data points |
| Updates | Limited | Lifetime updates |
| Support | Basic | Priority WhatsApp support |

### Architecture Differences

The diagram below illustrates the architectural differences between the Free and Pro versions:

```mermaid
graph TD
    subgraph "User Interface Components"
        HomePage["Home Page ('/')"]
        OutputPage["Output Page ('/output')"]
        ResultsPage["Results Page ('/output/:id')"]
    end
    
    HomePage --> |"Creates Tasks"| TaskManager["Task Manager"]
    
    subgraph "Task Management System"
        TaskManager --> |"Limited in Free"| FreeTaskHandler["Free Task Handler (20/month)"]
        TaskManager --> |"Unlimited in Pro"| ProTaskHandler["Pro Task Handler (Unlimited)"]
        
        FreeTaskHandler --> |"Creates"| FreeTask["Basic Task"]
        ProTaskHandler --> |"Creates"| ProTask["Enhanced Task"]
        
        ProTask --> |"Enables"| CountryScraping["Country-Level Scraping"]
        ProTask --> |"Enables"| ReviewsScraping["Reviews Scraping"]
    end
    
    subgraph "Data Processing"
        FreeTask --> |"Processes"| BasicData["Basic Data Fields"]
        ProTask --> |"Processes"| EnhancedData["40+ Data Fields"]
        
        BasicData --> ResultsDisplay["Results Display"]
        EnhancedData --> ResultsDisplay
    end
    
    ResultsDisplay --> ResultsPage
```

Sources: [README.md:116-122](), [README.md:134-140](), [README.md:196-201]()

## Pro Features

### Unlimited Searches

The Pro Version removes the 20 searches per month restriction of the free version, allowing users to perform unlimited searches for a lifetime. This is particularly valuable for businesses that need to collect large amounts of data or conduct regular market research.

Sources: [README.md:196-197]()

### Country-Level Scraping

One of the key Pro features is the ability to perform country-level scraping, which allows extracting business data for specific business types across all cities in a country.

```mermaid
graph TD
    HomePage["Home Page ('/')"] --> |"Enables"| CountrySection["Country-Level Scraping Section"]
    CountrySection --> |"Input"| BusinessType["Business Type"]
    CountrySection --> |"Select"| Country["Target Country"]
    CountrySection --> |"Creates"| CountryTask["Country-Level Task"]
    
    CountryTask --> |"Generates"| CityQueries["City-Specific Queries"]
    CityQueries --> |"Processes"| ScrapeEngine["Scraping Engine"]
    ScrapeEngine --> |"Extracts"| BusinessData["Business Data"]
    BusinessData --> |"Stores in"| Results["Results Database"]
    
    Results --> |"Displays in"| ResultsPage["Results Page ('/output/:id')"]
```

To access country-level scraping:
1. Navigate to the Home Page
2. Locate the "Scrape data across all cities in a country" section 
3. Enter the business type
4. Select the target country
5. Click the Run button

Sources: [README.md:134-136]()

### Reviews Scraping

The Pro Version enables the extraction of customer reviews from Google Maps listings. This feature is crucial for sentiment analysis and understanding customer experiences.

```mermaid
graph TD
    HomePage["Home Page ('/')"] --> |"Enables"| ReviewsSection["Reviews Scraping Section"]
    ReviewsSection --> |"Creates"| ReviewsTask["Reviews Extraction Task"]
    
    ReviewsTask --> |"For each business"| ReviewsExtractor["Reviews Extractor"]
    ReviewsExtractor --> |"Navigates to"| BusinessPage["Business Page"]
    BusinessPage --> |"Extracts"| ReviewsData["Reviews Data (min. 240 per place)"]
    
    ReviewsData --> |"Processes"| DataProcessor["Reviews Data Processor"]
    DataProcessor --> |"Stores in"| Results["Results Database"]
    
    Results --> |"Displays in"| ResultsPage["Results Page ('/output/:id')"]
```

To access reviews scraping:
1. Navigate to the Home Page
2. Locate the "Scrape Reviews" section
3. Configure the reviews extraction parameters
4. Click the Run button

Users are guaranteed to receive at least 240 reviews per place, although in some cases, due to technical limitations, the complete set of reviews may not be available.

Sources: [README.md:137-140]()

### Enhanced Data Fields

The Pro Version extracts 40+ data points for each business listing, providing comprehensive information for better decision-making and analysis. For a complete list of available fields, refer to the [fields.md](https://github.com/omkarcloud/google-maps-scraper/blob/master/fields.md) file mentioned in the README.

Sources: [README.md:198]()

## Activation Process

Upgrading to the Pro Version requires a one-time payment of $28. The following diagram illustrates the activation process:

```mermaid
sequenceDiagram
    participant User
    participant GitHub as "GitHub Sponsorship"
    participant Activation as "Activation Handler"
    participant License as "License Manager"
    
    User->>GitHub: Visit GitHub Sponsorship Page
    User->>GitHub: Select Google Maps Extractor Pro ($28)
    User->>GitHub: Complete one-time payment
    GitHub->>User: Provide activation link
    User->>Activation: Visit activation link
    Activation->>License: Verify payment and register license
    License->>User: Activate Pro features
    License->>User: Confirmation of activation
```

### Step-by-Step Upgrade Process

1. Visit the GitHub Sponsorship Page at https://github.com/sponsors/omkarcloud?frequency=one-time
2. Select the Google Maps Extractor Pro option ($28)
3. Complete the one-time payment
4. After payment, you'll see an activation link
5. Click the link to activate the Pro Version for lifetime use
6. The system will verify your payment and enable all Pro features automatically

Sources: [README.md:244-253]()

## Technical Implementation

The Pro Version functionality is implemented through a license verification system that unlocks additional features in the application:

```mermaid
graph TD
    User["User"] -->|"Purchases"| License["Pro License"]
    License -->|"Activates"| FeatureFlags["Feature Flags"]
    
    FeatureFlags -->|"Enables"| UnlimitedSearches["Unlimited Searches"]
    FeatureFlags -->|"Enables"| CountryLevel["Country-Level Scraping"]
    FeatureFlags -->|"Enables"| ReviewsScraping["Reviews Scraping"]
    
    subgraph "Application Code"
        TaskManager["Task Manager"] -->|"Checks"| LicenseVerifier["License Verifier"]
        LicenseVerifier -->|"If Pro"| ProTaskHandler["Pro Task Handler"]
        LicenseVerifier -->|"If Free"| FreeTaskHandler["Free Task Handler (Limited)"]
        
        HomePage["Home Page"] -->|"Renders based on"| FeatureFlags
        HomePage -->|"Shows/Hides"| ProFeatures["Pro Feature UI Components"]
    end
```

When a user activates the Pro Version, the system:
1. Updates their license status in the database
2. Enables access to Pro-only features through feature flags
3. Removes usage restrictions in the task handlers
4. Renders additional UI components for Pro features

Sources: [README.md:196-203](), [README.md:244-253]()

## Refund Policy

The Pro Version comes with a risk-free 90-day, no-questions-asked refund guarantee:

```mermaid
graph TD
    Purchase["Purchase Pro Version ($28)"]
    Evaluate["Evaluate for up to 90 days"]
    Decision{"Satisfied?"}
    Keep["Keep Pro Version (lifetime access)"]
    Refund["Request refund"]
    Complete["Full refund processed (within 24 hours)"]
    
    Purchase --> Evaluate
    Evaluate --> Decision
    Decision -->|"Yes"| Keep
    Decision -->|"No"| Refund
    Refund --> Complete
```

### Refund Process

If you need to request a refund:

1. Ensure you have a PayPal account
2. Send an email to `happy.to.help@omkar.cloud` with:
   ```
   Subject: Request Refund
   Content: Please send a refund to my PayPal email: your-paypal-email@example.com
   ```
3. Comment on the refund discussion thread (https://github.com/omkarcloud/google-maps-scraper/discussions/44) stating:
   ```
   I have sent a refund request from my email: your-email@example.com.
   ```
4. Your refund will be processed within 24 hours

Sources: [README.md:266-294]()

## Use Cases for Pro Version

The Pro Version is particularly valuable for:

1. **Business Development & Sales**
   - Find and target potential customers across multiple locations
   - Build comprehensive lead databases with detailed business information

2. **Market Research**
   - Analyze competitors across regions or nationwide
   - Identify market trends by collecting data from multiple cities

3. **Recruitment**
   - Find specialized businesses for talent sourcing
   - Build a database of potential partners for hiring needs

4. **Service Provider Research**
   - Locate top-rated service providers across multiple areas
   - Compare businesses based on reviews and other metrics

Sources: [README.md:223-241]()

## Frequently Asked Questions

**Q: Is this a subscription or a one-time payment?**  
A: The Pro Version is a one-time payment of $28 for lifetime access. There are no recurring charges.

**Q: How many searches can I perform with the Pro Version?**  
A: Unlimited. Unlike the free version's 20 searches per month, the Pro Version allows unlimited searches for a lifetime.

**Q: Do I need to pay again for updates?**  
A: No. The Pro Version includes lifetime updates to the software.

**Q: What happens if I'm not satisfied with the Pro Version?**  
A: You can request a full refund within 90 days of purchase, no questions asked.

**Q: Can I use the Pro Version on multiple computers?**  
A: Yes, you can use it on any computer. The Pro Version is linked to your account, not a specific device.

**Q: Does the Pro Version include Website Contact Extractor?**  
A: No, the Website Contact Extractor is a separate addon that requires a RapidAPI key. However, it works seamlessly with both Free and Pro versions. For more information, see [Website Contact Extractor Addon](#5).

Sources: [README.md:196-203](), [README.md:244-253](), [README.md:264-294](), [README.md:296-348]()

---

