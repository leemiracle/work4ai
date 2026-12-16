<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinterV2 · page 3 Automation Features · fetched 2026-11-17 -->

# Automation Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.py](src/main.py)

</details>



This document provides a technical overview of MoneyPrinter V2's four core automation modules and their integration architecture. The system implements automated content generation, social media management, affiliate marketing, and business outreach through a unified command-line interface with CRON scheduling capabilities.

For installation and initial setup requirements, see [Installation and Setup](#1.1). For detailed implementation of individual modules, see [YouTube Shorts Automation](#3.1), [Twitter Bot](#3.2), [Affiliate Marketing](#3.3), and [Business Outreach](#3.4).

## Automation Module Architecture

MPV2 implements four distinct automation modules that operate independently while sharing common infrastructure components. Each module provides both interactive and scheduled execution modes through a centralized orchestration system.

### Module Architecture Overview

```mermaid
graph TB
    subgraph "Main Orchestrator [src/main.py]"
        MainPy["main.py"]
        MainFunc["main()"]
        MenuSystem["Menu System"]
    end
    
    subgraph "Automation Modules" 
        YouTubeClass["classes.YouTube.YouTube"]
        TwitterClass["classes.Twitter.Twitter"]
        AFMClass["classes.AFM.AffiliateMarketing"]
        OutreachClass["classes.Outreach.Outreach"]
    end
    
    subgraph "Shared Infrastructure"
        TTSClass["classes.Tts.TTS"]
        CacheSystem["cache.py"]
        ConfigSystem["config.py"]
        CronPy["cron.py"]
        PostBridge["post_bridge_integration.py"]
    end
    
    subgraph "Constants and Options [src/constants.py]"
        OPTIONS["OPTIONS"]
        YOUTUBE_OPTIONS["YOUTUBE_OPTIONS"]
        TWITTER_OPTIONS["TWITTER_OPTIONS"]
        YOUTUBE_CRON_OPTIONS["YOUTUBE_CRON_OPTIONS"]
        TWITTER_CRON_OPTIONS["TWITTER_CRON_OPTIONS"]
    end
    
    MainPy --> MainFunc
    MainFunc --> MenuSystem
    MenuSystem --> OPTIONS
    
    MainFunc --> YouTubeClass
    MainFunc --> TwitterClass
    MainFunc --> AFMClass
    MainFunc --> OutreachClass
    
    YouTubeClass --> TTSClass
    YouTubeClass --> CacheSystem
    YouTubeClass --> PostBridge
    TwitterClass --> CacheSystem
    AFMClass --> TwitterClass
    
    YouTubeClass --> YOUTUBE_OPTIONS
    TwitterClass --> TWITTER_OPTIONS
    
    CronPy --> YouTubeClass
    CronPy --> TwitterClass
    
    MainFunc --> ConfigSystem
```

Sources: [src/main.py:1-21](), [src/constants.py:8-42]()

### Core Automation Features

| Module | Primary Class | Main Functions | Scheduling Support |
|--------|---------------|----------------|-------------------|
| YouTube Shorts | `YouTube` | Video generation, upload automation, cross-posting | CRON (daily, twice daily) |
| Twitter Bot | `Twitter` | Tweet posting, content scheduling | CRON (daily, twice daily, thrice daily) |
| Affiliate Marketing | `AffiliateMarketing` | Product scraping, pitch generation, social promotion | Manual execution |
| Business Outreach | `Outreach` | Lead identification (G-Maps), email campaigns | Manual execution |

Sources: [src/main.py:142-175](), [src/main.py:218-262](), [src/main.py:341-365](), [src/main.py:401-411]()

## Entry Points and User Interface

The main application entry point provides a menu-driven interface for accessing all automation features. Each module implements its own sub-menu system for specific operations.

### Application Flow and Menu Structure

```mermaid
flowchart TD
    AppStart["Application Start [src/main.py]"]
    PrintBanner["print_banner()"]
    FirstTimeSetup["first_time setup check"]
    AssertStructure["assert_folder_structure()"]
    RemTemp["rem_temp_files()"]
    FetchSongs["fetch_songs()"]
    
    MainLoop["Main Loop [main()]"]
    ShowOptions["Display OPTIONS menu"]
    UserInput["Get user input"]
    
    YouTubeFlow["YouTube Shorts Flow"]
    TwitterFlow["Twitter Bot Flow"]
    AFMFlow["Affiliate Marketing Flow"]
    OutreachFlow["Business Outreach Flow"]
    Exit["Exit Application"]
    
    YouTubeSubMenu["YouTube Sub-Menu [YOUTUBE_OPTIONS]"]
    TwitterSubMenu["Twitter Sub-Menu [TWITTER_OPTIONS]"]
    
    GenerateVideo["youtube.generate_video()"]
    UploadVideo["youtube.upload_video()"]
    MaybeCrosspost["maybe_crosspost_youtube_short()"]
    SetupCRON["Setup CRON Job"]
    
    PostTweet["twitter.post()"]
    ViewPosts["twitter.get_posts()"]
    TwitterCRON["Twitter CRON Setup"]
    
    AppStart --> PrintBanner
    PrintBanner --> FirstTimeSetup
    FirstTimeSetup --> AssertStructure
    AssertStructure --> RemTemp
    RemTemp --> FetchSongs
    FetchSongs --> MainLoop
    
    MainLoop --> ShowOptions
    ShowOptions --> UserInput
    
    UserInput --> YouTubeFlow
    UserInput --> TwitterFlow
    UserInput --> AFMFlow
    UserInput --> OutreachFlow
    UserInput --> Exit
    
    YouTubeFlow --> YouTubeSubMenu
    TwitterFlow --> TwitterSubMenu
    
    YouTubeSubMenu --> GenerateVideo
    YouTubeSubMenu --> UploadVideo
    YouTubeSubMenu --> SetupCRON
    
    UploadVideo --> MaybeCrosspost
    
    TwitterSubMenu --> PostTweet
    TwitterSubMenu --> ViewPosts
    TwitterSubMenu --> TwitterCRON
    
    GenerateVideo --> MainLoop
    MaybeCrosspost --> MainLoop
    SetupCRON --> MainLoop
    PostTweet --> MainLoop
    ViewPosts --> MainLoop
    TwitterCRON --> MainLoop
    AFMFlow --> MainLoop
    OutreachFlow --> MainLoop
```

Sources: [src/main.py:21-61](), [src/main.py:142-175](), [src/main.py:264-282](), [src/constants.py:8-42](), [src/main.py:169-173]()

## Account Management and Caching

Each automation module requires account configuration stored in the caching system. The application manages multiple accounts per platform using UUID-based identification and Firefox profile integration for browser automation.

### Account Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "main.py"
    participant CachePy as "cache.py"
    participant AutoModule as "Automation Module"
    participant PrettyTable as "PrettyTable"
    
    User->>MainPy: Select automation option
    MainPy->>CachePy: get_accounts(platform)
    
    alt No accounts found
        CachePy->>MainPy: Empty list
        MainPy->>User: Prompt to create account
        User->>MainPy: Account details (nickname, profile, niche)
        MainPy->>CachePy: add_account(platform, data)
        CachePy->>MainPy: Success
    else Accounts exist
        CachePy->>MainPy: Account list
        MainPy->>PrettyTable: Display accounts table
        PrettyTable->>User: Show account options
        User->>MainPy: Select account ID
    end
    
    MainPy->>AutoModule: Initialize with account data
    AutoModule->>MainPy: Ready for operations
```

### Account Data Structure

Each platform maintains specific account metadata:

**YouTube Accounts:**
- `id`: UUID identifier [src/main.py:78]()
- `nickname`: User-friendly name [src/main.py:81]()
- `firefox_profile`: Browser profile path [src/main.py:82]()
- `niche`: Content category [src/main.py:83]()
- `language`: Content language [src/main.py:84]()
- `videos`: Generated video history [src/main.py:92]()

**Twitter Accounts:**
- `id`: UUID identifier [src/main.py:228]()
- `nickname`: User-friendly name [src/main.py:231]()
- `firefox_profile`: Browser profile path [src/main.py:232]()
- `topic`: Content topic [src/main.py:233]()
- `posts`: Post history [src/main.py:236]()

Sources: [src/main.py:68-96](), [src/main.py:218-241]()

## CRON Scheduling System

The scheduling system enables automated execution of YouTube and Twitter operations through the `cron.py` script. Each module supports multiple scheduling frequencies with predefined time slots.

### Scheduling Implementation

```mermaid
graph TD
    UserScheduleRequest["User Selects Schedule"]
    ScheduleOptions["Display CRON Options [src/constants.py]"]
    
    subgraph "YouTube Scheduling"
        YTOnce["Once Daily"]
        YTTwice["Twice Daily (10:00, 16:00)"]
    end
    
    subgraph "Twitter Scheduling"  
        TWOnce["Once Daily"]
        TWTwice["Twice Daily (10:00, 16:00)"]
        TWThrice["Thrice Daily (08:00, 12:00, 18:00)"]
    end
    
    subgraph "Schedule Library Integration"
        ScheduleEvery["schedule.every()"]
        JobFunction["job() function"]
        SubprocessRun["subprocess.run()"]
    end
    
    subgraph "CRON Execution"
        CronScript["cron.py"]
        CronCommand["python cron.py {platform} {account_id}"]
    end
    
    UserScheduleRequest --> ScheduleOptions
    
    ScheduleOptions --> YTOnce
    ScheduleOptions --> YTTwice
    ScheduleOptions --> TWOnce
    ScheduleOptions --> TWTwice
    ScheduleOptions --> TWThrice
    
    YTOnce --> ScheduleEvery
    YTTwice --> ScheduleEvery
    TWOnce --> ScheduleEvery
    TWTwice --> ScheduleEvery
    TWThrice --> ScheduleEvery
    
    ScheduleEvery --> JobFunction
    JobFunction --> SubprocessRun
    SubprocessRun --> CronCommand
    CronCommand --> CronScript
```

**Scheduling Configuration:**

| Platform | Frequency | Schedule Times |
|----------|-----------|----------------|
| YouTube | Once Daily | `schedule.every(1).day.do(job)` [src/main.py:192]() |
| YouTube | Twice Daily | `10:00`, `16:00` [src/main.py:195-196]() |
| Twitter | Once Daily | `schedule.every(1).day.do(job)` [src/main.py:311]() |
| Twitter | Twice Daily | `10:00`, `16:00` [src/main.py:314-315]() |
| Twitter | Thrice Daily | `08:00`, `12:00`, `18:00` [src/main.py:318-320]() |

Sources: [src/main.py:186-212](), [src/main.py:304-336](), [src/constants.py:23-42]()

## Module Integration and Dependencies

The automation modules share common infrastructure while maintaining distinct operational boundaries. The affiliate marketing module demonstrates cross-module integration by utilizing Twitter accounts for promotion, and the YouTube module integrates with Post Bridge for cross-platform distribution.

### Integration Architecture

```mermaid
graph TB
    subgraph "Cross-Module Dependencies"
        AFMTwitter["AffiliateMarketing uses Twitter"]
        YouTubeTTS["YouTube uses TTS"]
        YouTubePB["YouTube uses Post Bridge"]
        AllCache["All modules use cache"]
        AllConfig["All modules use config"]
    end
    
    subgraph "Shared Components"
        TTSClass["TTS Class [src/classes/Tts.py]"]
        CacheSystem["Cache System [src/cache.py]"] 
        ConfigSystem["Config System [src/config.py]"]
        UtilsSystem["Utils System [src/utils.py]"]
        StatusSystem["Status System [src/status.py]"]
        PBIntegration["Post Bridge [post_bridge_integration.py]"]
    end
    
    subgraph "External Dependencies"
        FirefoxProfiles["Firefox Profiles"]
        ScheduleLibrary["Schedule Library"]
        PrettyTable["PrettyTable Display"]
        UUID4["UUID Generation"]
    end
    
    AFMTwitter --> TwitterClass
    YouTubeTTS --> TTSClass
    YouTubePB --> PBIntegration
    AllCache --> CacheSystem
    AllConfig --> ConfigSystem
    
    TTSClass --> ConfigSystem
    CacheSystem --> ConfigSystem
    
    YouTubeClass --> FirefoxProfiles
    TwitterClass --> FirefoxProfiles
    AFMClass --> FirefoxProfiles
    
    MainFunc --> ScheduleLibrary
    MainFunc --> PrettyTable
    MainFunc --> UUID4
```

**Post Bridge Integration:**
The YouTube module integrates with `maybe_crosspost_youtube_short` to automatically distribute successfully uploaded shorts to other platforms if configured [src/main.py:169-173]().

**Affiliate Marketing Integration:**
The `AffiliateMarketing` class requires a Twitter account for pitch distribution:
1. User selects affiliate link and Twitter account UUID [src/main.py:366-384]().
2. System retrieves Twitter account data from cache [src/main.py:385-395]().
3. `AffiliateMarketing` utilizes the selected `Twitter` instance to share the pitch [src/main.py:399]().

Sources: [src/main.py:11-19](), [src/main.py:341-400]()

## Error Handling and Recovery

The system implements error handling through validation checks and recovery mechanisms that guide users back to the main menu on invalid selections.

### Error Flow Patterns

```mermaid
flowchart TD
    UserInput["User Input"]
    ValidateInput["Input Validation [src/main.py:47-65]"]
    
    ValidInput["Valid Input"]
    InvalidInput["Invalid Input"]
    
    ExecuteOperation["Execute Operation"]
    ShowError["Display Error Message [src/status.py]"]
    ReturnToMain["Return to main()"]
    
    AccountSelection["Account Selection [src/main.py:108-139]"]
    ValidAccount["Valid Account Found"]
    InvalidAccount["Invalid Account"]
    
    UserInput --> ValidateInput
    ValidateInput --> ValidInput
    ValidateInput --> InvalidInput
    
    ValidInput --> ExecuteOperation
    InvalidInput --> ShowError
    ShowError --> ReturnToMain
    
    ExecuteOperation --> AccountSelection
    AccountSelection --> ValidAccount
    AccountSelection --> InvalidAccount
    
    InvalidAccount --> ShowError
    ValidAccount --> ExecuteOperation
```

**Common Error Handling Patterns:**
- Empty input validation with retry loops [src/main.py:47-61]().
- Account selection validation with graceful fallback to `main()` [src/main.py:138-140]().
- Invalid option handling with error messages and menu restart [src/main.py:119-121]().

Sources: [src/main.py:44-65](), [src/main.py:137-140](), [src/main.py:258-261]()

---

