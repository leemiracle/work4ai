<!-- source: DeepWiki mcp.deepwiki.com · repo omkarcloud/google-maps-scraper · page 6 Troubleshooting · fetched 2026-11-17 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/character-fix.gif](screenshots/character-fix.gif)
- [screenshots/mac-sleep.png](screenshots/mac-sleep.png)
- [screenshots/uncheck-english.png](screenshots/uncheck-english.png)
- [screenshots/windows-sleep.png](screenshots/windows-sleep.png)

</details>



This document provides solutions to common issues that users may encounter while using the Google Maps Scraper. It addresses installation problems, task execution failures, data extraction challenges, export issues, and other common errors to help you quickly resolve problems and continue using the tool effectively.

For information about features and general usage, please refer to [Features](#3) and [User Interface](#2) pages.

## Common System Issues Diagram

```mermaid
flowchart TD
    Start["Issue Detected"] --> Categorize["Categorize the Problem"]
    
    Categorize --> Installation["Installation Issues"]
    Categorize --> TaskExec["Task Execution Problems"]
    Categorize --> DataExtract["Data Extraction Issues"]
    Categorize --> DataExport["Data Export Issues"]
    Categorize --> ContactExtractor["Website Contact Extractor Issues"]
    Categorize --> ProVersion["Pro Version Issues"]
    
    Installation --> Win["Windows Issues:<br/>- Defender Blocking<br/>- Firewall Restrictions"]
    Installation --> Mac["Mac Issues:<br/>- App Verification<br/>- Permission Problems"]
    Installation --> Linux["Linux Issues:<br/>- Package Installation<br/>- Dependency Problems"]
    
    TaskExec --> TaskFail["Tasks Failing to Start:<br/>- Browser Issues<br/>- Internet Connection<br/>- Input Validation"]
    TaskExec --> TaskAbort["Tasks Aborting:<br/>- Sleep Mode<br/>- Connection Changes<br/>- Resource Limitations"]
    
    DataExtract --> QueryIssues["Search Query Problems:<br/>- Invalid Queries<br/>- Rate Limiting"]
    DataExtract --> ReviewIssues["Review Extraction:<br/>- Limited Reviews<br/>- Extraction Failures"]
    
    DataExport --> CharacterEncoding["Character Encoding:<br/>- Non-English Characters<br/>- Export Format Issues"]
    DataExport --> MissingData["Missing Data:<br/>- Incomplete Extraction<br/>- Filter Problems"]
    
    ContactExtractor --> APIKey["API Key Issues:<br/>- Invalid Key<br/>- Subscription Problems"]
    ContactExtractor --> ExtractionFail["Extraction Failures:<br/>- Website Limitations<br/>- Rate Limits"]
    
    ProVersion --> Activation["Activation Issues:<br/>- Link Problems<br/>- Version Mismatches"]
    
    Win --> Solutions["Solution Lookup"]
    Mac --> Solutions
    Linux --> Solutions
    TaskFail --> Solutions
    TaskAbort --> Solutions
    QueryIssues --> Solutions
    ReviewIssues --> Solutions
    CharacterEncoding --> Solutions
    MissingData --> Solutions
    APIKey --> Solutions
    ExtractionFail --> Solutions
    Activation --> Solutions
    
    Solutions --> Resolution["Issue Resolved"]
    Solutions --> Support["Contact Support:<br/>- Email<br/>- WhatsApp"]
```

Sources: README.md

## 1. Installation Issues

### 1.1 Windows Installation Issues

| Issue | Solution |
|-------|----------|
| Windows Defender blocking installation | Click "More info" and then "Run anyway" to proceed with installation |
| Windows Firewall blocking features | Click "Allow Access" when prompted by the firewall |
| Application fails to start | Try running as administrator |

### 1.2 Mac Installation Issues

| Issue | Solution |
|-------|----------|
| "App cannot be opened because the developer cannot be verified" | Go to System Preferences > Security & Privacy > General, and click "Open Anyway" |
| Permission issues | Ensure you have administrator rights on your Mac |

### 1.3 Linux Installation Issues

| Issue | Solution |
|-------|----------|
| Permission denied when installing .deb or .rpm packages | Use `sudo` when installing packages: `sudo dpkg -i Google\ Maps\ Extractor-amd64.deb` or `sudo rpm -i Google\ Maps\ Extractor-x86_64.rpm` |
| Missing dependencies | Install required dependencies using your distribution's package manager |

Sources: README.md:70-85

## 2. Task Execution Problems

### Application Components and Failure Points

```mermaid
flowchart TD
    User[User] --> UI[User Interface]
    
    subgraph "Task Execution Flow"
        UI --> HomePage[Home Page]
        HomePage --> TaskCreation[Task Creation]
        TaskCreation --> TaskQueue[Task Queue]
        TaskQueue --> ScrapingEngine[Scraping Engine]
        ScrapingEngine --> DataProcessing[Data Processing]
        DataProcessing --> DataStorage[Data Storage]
        DataStorage --> OutputPage[Output Page]
        OutputPage --> ResultsPage[Results Page]
    end
    
    subgraph "Potential Failure Points"
        F1["F1: Input Validation<br/>(Invalid queries/links)"] -.-> HomePage
        F2["F2: Chrome Browser<br/>(Missing or crashes)"] -.-> ScrapingEngine
        F3["F3: Internet Connection<br/>(Unstable or changes)"] -.-> ScrapingEngine
        F4["F4: System Sleep<br/>(Auto sleep mode)"] -.-> ScrapingEngine
        F5["F5: Google Rate Limiting<br/>(Too many requests)"] -.-> ScrapingEngine
        F6["F6: Processing Errors<br/>(Data parsing issues)"] -.-> DataProcessing
        F7["F7: Storage Issues<br/>(Disk space/permissions)"] -.-> DataStorage
    end
```

Sources: README.md:116-155

### 2.1 Tasks Failing to Start

| Issue | Solution |
|-------|----------|
| No tasks are created when clicking Run | 1. Verify you've entered search queries, links, or selected a country<br>2. Ensure Google Chrome is installed<br>3. Check your internet connection |
| "No Chrome installation found" error | Install Google Chrome from the official website |
| Input validation errors | Ensure your search queries are valid and not too complex |

### 2.2 Tasks Aborting Unexpectedly

The most common causes for tasks aborting include:

1. **Computer Sleep Mode**: When your computer goes to sleep, tasks will be interrupted.
   - **Solution**: Disable auto sleep mode:
     - **Windows**: Go to Settings > System > Power & battery > Screen & Sleep and set all options to "Never"
     - **Mac**: Go to Settings > Lock Screen and set display sleep to "Never"
     - **Linux**: Adjust power settings according to your distribution

2. **Internet Connection Changes**: Switching networks causes task failure.
   - **Solution**: Maintain a stable internet connection during scraping.

3. **Resource Limitations**: Running too many tasks simultaneously can cause failures.
   - **Solution**: Limit the number of concurrent tasks and close other resource-intensive applications.

Sources: README.md:350-365

## 3. Data Extraction Issues

### 3.1 Search Query Problems

| Issue | Solution |
|-------|----------|
| No results for queries | 1. Check if the query is too specific<br>2. Try a more general search term<br>3. Verify the business type exists in the specified location |
| Fewer results than expected | Google Maps gives at most 120 results per search query. For more data, use country-level scraping to search multiple cities. |
| "Cannot access Google Maps" error | 1. Check your internet connection<br>2. Verify Google Maps is accessible in your browser<br>3. If using a VPN, try disabling it as Google might block access |

### 3.2 Review Extraction Issues

| Issue | Solution |
|-------|----------|
| Cannot extract all reviews | You are guaranteed to receive at least 240 reviews per place. In some cases, due to technical limitations, Google may not make all reviews available. |
| Review extraction fails | 1. Ensure stable internet connection<br>2. Try extracting reviews for the place again<br>3. If the place has a very high number of reviews, expect partial extraction |
| Review scraping too slow | Reviews take longer to extract than basic business information. For large numbers of reviews, expect longer processing times. |

Sources: README.md:1, README.md:138-140

## 4. Data Export Issues

### 4.1 Character Encoding Problems

When exporting data, non-English characters are converted to English by default (e.g., "しんちゃん" becomes "Shinchan") because Excel often has trouble rendering non-English characters properly.

**Solution**: 
1. Uncheck the English conversion checkbox when exporting:

   ![Uncheck English option](screenshots/uncheck-english.png)

2. If you still cannot view non-English characters properly in Excel, upload the file to Google Sheets, which renders these characters correctly:

   ![Character fix process](screenshots/character-fix.gif)

### 4.2 Missing or Incorrect Data in Exports

| Issue | Solution |
|-------|----------|
| Some fields missing in exports | 1. Check if you're filtering the data before export<br>2. Ensure the task completed successfully<br>3. Try a different export format (CSV, JSON, or Excel) |
| Data appears truncated | 1. For large datasets, check if the export format has row limitations<br>2. Try exporting in JSON format which handles large datasets better |
| Formatting issues in Excel | For complex data like arrays or nested objects, JSON format preserves structure better than CSV or Excel |

Sources: README.md:411-424

## 5. Website Contact Extractor Addon Issues

### Contact Extractor Integration Flow

```mermaid
flowchart TD
    Start["Start Website Contact Extraction"] --> Options["Choose Extraction Option"]
    
    Options --> AllWebsites["Extract for All Places"]
    Options --> SelectedWebsites["Extract for Selected Websites"]
    
    AllWebsites --> APIKeyCheck["Verify RapidAPI Key"]
    SelectedWebsites --> APIKeyCheck
    
    APIKeyCheck --> Valid{Is Key Valid?}
    Valid -- Yes --> ExtractContacts["Extract Contacts"]
    Valid -- No --> KeyIssue["API Key Issue:<br/>- Invalid Key<br/>- Subscription Problem<br/>- Usage Limit Reached"]
    
    KeyIssue --> GetNewKey["Get/Fix RapidAPI Key:<br/>1. Sign up on RapidAPI<br/>2. Subscribe to Website Social Scraper API<br/>3. Copy API key"]
    GetNewKey --> APIKeyCheck
    
    ExtractContacts --> Success{Extraction<br/>Successful?}
    Success -- Yes --> EnhanceResults["Enhance Results with Contacts"]
    Success -- No --> ExtractionIssue["Extraction Issue:<br/>- Website Blocking Scrapers<br/>- No Contact Info Available<br/>- Rate Limiting"]
    
    ExtractionIssue --> TroubleshootExtraction["Troubleshooting Steps:<br/>1. Try individual websites<br/>2. Check website accessibility<br/>3. Verify usage limits"]
    TroubleshootExtraction --> ExtractContacts
```

Sources: README.md:295-347

### 5.1 API Key Issues

| Issue | Solution |
|-------|----------|
| "Invalid API Key" error | 1. Verify your RapidAPI key is entered correctly<br>2. Ensure you have subscribed to the Website Social Scraper API<br>3. Sign up for RapidAPI if you haven't already |
| Usage limit reached | 1. Check your current plan (Free: 200 places/month)<br>2. Consider upgrading to a paid plan if needed ($6/1000 contacts or $33/10000 contacts)<br>3. Use selective extraction for important websites to save credits |

### 5.2 Extraction Failures

| Issue | Solution |
|-------|----------|
| No contact information found | 1. Verify the websites have publicly available contact information<br>2. Some websites use techniques to prevent scraping<br>3. Try accessing the website manually to confirm contact info exists |
| Extraction too slow | 1. Extract contacts for selected websites instead of all websites<br>2. Break large batches into smaller ones<br>3. Extraction speed depends on website complexity and server response times |

Sources: README.md:301-347

## 6. Pro Version Activation Issues

| Issue | Solution |
|-------|----------|
| Pro version not activating after purchase | 1. Ensure you've clicked on the activation link provided after purchase<br>2. If you've lost the link, contact support at happy.to.help@omkar.cloud with your payment details |
| Previous Python-NodeJS version users | Visit the same activation link that was sent in your email after purchase |
| "Free version limit reached" message still appears | 1. Try restarting the application<br>2. Ensure you completed the activation process<br>3. Contact support if the issue persists |

Sources: README.md:196-203, README.md:246-251, README.md:399-408

## 7. Performance Optimization

### 7.1 Slow Scraping

| Issue | Solution |
|-------|----------|
| Scraping taking too long | 1. Break down large queries into smaller ones<br>2. Close other resource-intensive applications<br>3. Ensure stable, high-speed internet connection<br>4. Disable unnecessary browser extensions |
| High CPU/memory usage | 1. Avoid running multiple large scraping tasks simultaneously<br>2. Delete completed tasks you no longer need<br>3. Restart the application periodically during extended usage |

### 7.2 System Requirements and Optimization

For optimal performance, ensure your system meets these requirements:

- **Operating System**: Windows, Mac, or Linux (updated to latest version)
- **Browser**: Google Chrome (latest version)
- **Internet**: Stable broadband connection
- **Memory**: Minimum 4GB RAM (8GB+ recommended for large scraping tasks)
- **Disk Space**: At least 1GB free space for application and data storage

## 8. Getting Additional Help

If you're facing issues not covered in this guide, you can reach out for support through:

- **WhatsApp**: Send a message to +918178804274
- **Email**: Send your query to happy.to.help@omkar.cloud

When seeking help, please include:
- The specific task you were trying to perform
- Any error messages you received
- Screenshots of the issue (if applicable)
- Your operating system and version

The support team typically responds within 1 working day.

Sources: README.md:426-438

---

