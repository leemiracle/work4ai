<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 10 Platform Coverage Reference · fetched 2026-11-19 -->

# Platform Coverage Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/email_scan/dev/__init__.py](user_scanner/email_scan/dev/__init__.py)
- [user_scanner/email_scan/dev/huggingface.py](user_scanner/email_scan/dev/huggingface.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/dev/replit.py](user_scanner/email_scan/dev/replit.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/user_scan/creator/twitch.py](user_scanner/user_scan/creator/twitch.py)
- [user_scanner/user_scan/gaming/battlenet.py](user_scanner/user_scan/gaming/battlenet.py)
- [user_scanner/user_scan/gaming/roblox.py](user_scanner/user_scan/gaming/roblox.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This document provides a comprehensive listing of all platforms supported by user-scanner, organized by scan type (email/username) and category. Each platform is represented by a module file that exports a validation function following standardized naming conventions.

For implementation details on how to write new platform modules, see [Module Development Guide](#8). For information on how these modules are discovered and loaded at runtime, see [Module Discovery and Loading](#3.2).

---

## Organization Structure

The user-scanner codebase organizes platform modules into a hierarchical directory structure that separates email scanning from username scanning, with each further divided into logical categories.

### Directory Layout

```mermaid
graph TB
    ROOT["user_scanner/"]
    
    subgraph EMAIL["Email Scan Modules"]
        E_DEV["email_scan/dev/"]
        E_SOCIAL["email_scan/social/"]
        E_CREATOR["email_scan/creator/"]
        E_PIPELINE["email_scan/pipeline/"]
        E_NEWS["email_scan/news/"]
        E_ADULT["email_scan/adult/"]
        E_SHOPPING["email_scan/shopping/"]
        E_SPORTS["email_scan/sports/"]
    end
    
    subgraph USER["Username Scan Modules"]
        U_DEV["user_scan/dev/"]
        U_SOCIAL["user_scan/social/"]
        U_CREATOR["user_scan/creator/"]
        U_GAMING["user_scan/gaming/"]
        U_COMMUNITY["user_scan/community/"]
        U_MUSIC["user_scan/music/"]
        U_ADULT["user_scan/adult/"]
    end
    
    ROOT --> EMAIL
    ROOT --> USER
    
    EMAIL --> E_DEV & E_SOCIAL & E_CREATOR & E_PIPELINE & E_NEWS & E_ADULT & E_SHOPPING & E_SPORTS
    USER --> U_DEV & U_SOCIAL & U_CREATOR & U_GAMING & U_COMMUNITY & U_MUSIC & U_ADULT
```

**Sources:** [README.md:187-200](), [user_scanner/email_scan/dev/__init__.py:1-2]()

---

## Module Naming Convention

Each platform module must export a validation function following a strict naming pattern. The system uses dynamic introspection to discover these functions at runtime.

```mermaid
graph LR
    FILE["Module File<br/>platform.py"]
    FUNC["validate_platform()"]
    RESULT["Result Object"]
    
    FILE -->|"exports"| FUNC
    FUNC -->|"returns"| RESULT
    
    subgraph "Naming Pattern"
        PATTERN["validate_{platform_name}"]
    end
    
    FUNC -.->|"must follow"| PATTERN
    
    subgraph "Examples"
        EX1["validate_github()"]
        EX2["validate_mastodon()"]
        EX3["validate_battlenet()"]
    end
    
    PATTERN --> EX1 & EX2 & EX3
```

**Function Signature:**
- **Email modules:** `async def validate_{platform}(email: str) -> Result`
- **Username modules:** `def validate_{platform}(user: str) -> Result`

**Sources:** [user_scanner/email_scan/social/mastodon.py:59-60](), [user_scanner/user_scan/gaming/battlenet.py:7-59]()

---

## Email Scan Platforms

Email scanning modules check whether a given email address is registered on a platform. They return `Result.taken()` if the email is registered, `Result.available()` if not registered, or `Result.error()` on validation failures.

### Dev Category

Developer platforms including version control, package managers, and developer communities.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| GitHub | `email_scan/dev/github.py` | `validate_github()` |
| GitLab | `email_scan/dev/gitlab.py` | `validate_gitlab()` |
| npm | `email_scan/dev/npm.py` | `validate_npm()` |
| Huggingface | `email_scan/dev/huggingface.py` | `validate_huggingface()` |
| LeetCode | `email_scan/dev/leetcode.py` | `validate_leetcode()` |
| Replit | `email_scan/dev/replit.py` | `validate_replit()` |
| PyPI | `email_scan/dev/pypi.py` | `validate_pypi()` |
| Docker Hub | `email_scan/dev/dockerhub.py` | `validate_dockerhub()` |
| SourceForge | `email_scan/dev/sourceforge.py` | `validate_sourceforge()` |
| Bitbucket | `email_scan/dev/bitbucket.py` | `validate_bitbucket()` |
| Stack Overflow | `email_scan/dev/stackoverflow.py` | `validate_stackoverflow()` |
| Codeberg | `email_scan/dev/codeberg.py` | `validate_codeberg()` |
| Envato | `email_scan/dev/envato.py` | `validate_envato()` |
| XDA Developers | `email_scan/dev/xda.py` | `validate_xda()` |

**Sources:** [user_scanner/email_scan/dev/huggingface.py:1-40](), [user_scanner/email_scan/dev/leetcode.py:1-56](), [user_scanner/email_scan/dev/replit.py:1-53]()

### Social Category

Social networking and microblogging platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Instagram | `email_scan/social/instagram.py` | `validate_instagram()` |
| X (Twitter) | `email_scan/social/x.py` | `validate_x()` |
| Mastodon | `email_scan/social/mastodon.py` | `validate_mastodon()` |
| Facebook | `email_scan/social/facebook.py` | `validate_facebook()` |
| LinkedIn | `email_scan/social/linkedin.py` | `validate_linkedin()` |
| Pinterest | `email_scan/social/pinterest.py` | `validate_pinterest()` |
| Reddit | `email_scan/social/reddit.py` | `validate_reddit()` |
| Tumblr | `email_scan/social/tumblr.py` | `validate_tumblr()` |
| Snapchat | `email_scan/social/snapchat.py` | `validate_snapchat()` |
| Discord | `email_scan/social/discord.py` | `validate_discord()` |
| Telegram | `email_scan/social/telegram.py` | `validate_telegram()` |

**Sources:** [user_scanner/email_scan/social/instagram.py:1-65](), [user_scanner/email_scan/social/x.py:1-43](), [user_scanner/email_scan/social/mastodon.py:1-61]()

### Creator Category

Content creator and publishing platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Medium | `email_scan/creator/medium.py` | `validate_medium()` |
| Patreon | `email_scan/creator/patreon.py` | `validate_patreon()` |
| Substack | `email_scan/creator/substack.py` | `validate_substack()` |
| YouTube | `email_scan/creator/youtube.py` | `validate_youtube()` |
| Vimeo | `email_scan/creator/vimeo.py` | `validate_vimeo()` |
| DeviantArt | `email_scan/creator/deviantart.py` | `validate_deviantart()` |
| Behance | `email_scan/creator/behance.py` | `validate_behance()` |
| Dribbble | `email_scan/creator/dribbble.py` | `validate_dribbble()` |

**Sources:** [README.md:187-200]()

### Pipeline Category

Marketing automation and CRM platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| HubSpot | `email_scan/pipeline/hubspot.py` | `validate_hubspot()` |
| Zoho | `email_scan/pipeline/zoho.py` | `validate_zoho()` |
| Salesforce | `email_scan/pipeline/salesforce.py` | `validate_salesforce()` |
| Mailchimp | `email_scan/pipeline/mailchimp.py` | `validate_mailchimp()` |

**Sources:** [README.md:187-200]()

### News Category

News and media platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| India Times | `email_scan/news/indiatimes.py` | `validate_indiatimes()` |
| The Guardian | `email_scan/news/guardian.py` | `validate_guardian()` |
| Medium | `email_scan/news/medium.py` | `validate_medium()` |

**Sources:** [user_scanner/email_scan/news/indiatimes.py:1-54]()

### Shopping Category

E-commerce and retail platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Amazon | `email_scan/shopping/amazon.py` | `validate_amazon()` |
| eBay | `email_scan/shopping/ebay.py` | `validate_ebay()` |
| Etsy | `email_scan/shopping/etsy.py` | `validate_etsy()` |

**Sources:** [README.md:187-200]()

### Sports Category

Sports and fitness platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Strava | `email_scan/sports/strava.py` | `validate_strava()` |
| Nike | `email_scan/sports/nike.py` | `validate_nike()` |

**Sources:** [README.md:187-200]()

### Adult Category

Adult content platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| OnlyFans | `email_scan/adult/onlyfans.py` | `validate_onlyfans()` |
| Pornhub | `email_scan/adult/pornhub.py` | `validate_pornhub()` |

**Sources:** [README.md:187-200]()

---

## Username Scan Platforms

Username scanning modules check whether a given username is available for registration. They return `Result.available()` if the username is free, `Result.taken()` if already in use, or `Result.error()` for validation failures or input errors.

### Dev Category

Developer platforms and coding communities.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| GitHub | `user_scan/dev/github.py` | `validate_github()` |
| GitLab | `user_scan/dev/gitlab.py` | `validate_gitlab()` |
| npm | `user_scan/dev/npm.py` | `validate_npm()` |
| Replit | `user_scan/dev/replit.py` | `validate_replit()` |
| CodePen | `user_scan/dev/codepen.py` | `validate_codepen()` |
| Dev.to | `user_scan/dev/devto.py` | `validate_devto()` |
| Hashnode | `user_scan/dev/hashnode.py` | `validate_hashnode()` |
| Docker Hub | `user_scan/dev/dockerhub.py` | `validate_dockerhub()` |
| SourceForge | `user_scan/dev/sourceforge.py` | `validate_sourceforge()` |
| PyPI | `user_scan/dev/pypi.py` | `validate_pypi()` |
| Bitbucket | `user_scan/dev/bitbucket.py` | `validate_bitbucket()` |

**Sources:** [README.md:187-200]()

### Social Category

Social networks, forums, and communication platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Twitter/X | `user_scan/social/twitter.py` | `validate_twitter()` |
| Reddit | `user_scan/social/reddit.py` | `validate_reddit()` |
| Instagram | `user_scan/social/instagram.py` | `validate_instagram()` |
| Discord | `user_scan/social/discord.py` | `validate_discord()` |
| Mastodon | `user_scan/social/mastodon.py` | `validate_mastodon()` |
| Telegram | `user_scan/social/telegram.py` | `validate_telegram()` |
| Pinterest | `user_scan/social/pinterest.py` | `validate_pinterest()` |
| LinkedIn | `user_scan/social/linkedin.py` | `validate_linkedin()` |
| Snapchat | `user_scan/social/snapchat.py` | `validate_snapchat()` |
| TikTok | `user_scan/social/tiktok.py` | `validate_tiktok()` |

**Sources:** [user_scanner/user_scan/social/mastodon.py:1-31](), [README.md:187-200]()

### Creator Category

Content creation and streaming platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Twitch | `user_scan/creator/twitch.py` | `validate_twitch()` |
| Medium | `user_scan/creator/medium.py` | `validate_medium()` |
| Hashnode | `user_scan/creator/hashnode.py` | `validate_hashnode()` |
| YouTube | `user_scan/creator/youtube.py` | `validate_youtube()` |
| Patreon | `user_scan/creator/patreon.py` | `validate_patreon()` |
| Substack | `user_scan/creator/substack.py` | `validate_substack()` |
| Dev.to | `user_scan/creator/devto.py` | `validate_devto()` |
| Vimeo | `user_scan/creator/vimeo.py` | `validate_vimeo()` |

**Sources:** [user_scanner/user_scan/creator/twitch.py:1-83](), [README.md:187-200]()

### Gaming Category

Gaming platforms, services, and communities.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Roblox | `user_scan/gaming/roblox.py` | `validate_roblox()` |
| Battle.net | `user_scan/gaming/battlenet.py` | `validate_battlenet()` |
| Chess.com | `user_scan/gaming/chess.py` | `validate_chess()` |
| Lichess | `user_scan/gaming/lichess.py` | `validate_lichess()` |
| Steam | `user_scan/gaming/steam.py` | `validate_steam()` |
| Minecraft | `user_scan/gaming/minecraft.py` | `validate_minecraft()` |
| Epic Games | `user_scan/gaming/epic.py` | `validate_epic()` |
| Xbox Live | `user_scan/gaming/xbox.py` | `validate_xbox()` |
| PlayStation Network | `user_scan/gaming/psn.py` | `validate_psn()` |

**Sources:** [user_scanner/user_scan/gaming/roblox.py:1-55](), [user_scanner/user_scan/gaming/battlenet.py:1-72](), [README.md:187-200]()

### Community Category

Forums, Q&A sites, and community platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Stack Overflow | `user_scan/community/stackoverflow.py` | `validate_stackoverflow()` |
| Hacker News | `user_scan/community/hackernews.py` | `validate_hackernews()` |
| Lemmy | `user_scan/community/lemmy.py` | `validate_lemmy()` |
| Quora | `user_scan/community/quora.py` | `validate_quora()` |

**Sources:** [README.md:187-200]()

### Music Category

Music streaming and production platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Spotify | `user_scan/music/spotify.py` | `validate_spotify()` |
| SoundCloud | `user_scan/music/soundcloud.py` | `validate_soundcloud()` |
| Bandcamp | `user_scan/music/bandcamp.py` | `validate_bandcamp()` |

**Sources:** [README.md:187-200]()

### Adult Category

Adult content platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| OnlyFans | `user_scan/adult/onlyfans.py` | `validate_onlyfans()` |
| Pornhub | `user_scan/adult/pornhub.py` | `validate_pornhub()` |

**Sources:** [README.md:187-200]()

---

## Validation Function Patterns

The codebase employs different validation patterns depending on the complexity of the platform's API.

```mermaid
graph TD
    MODULE["Module File"]
    
    subgraph "Email Modules (Async)"
        ASYNC_INTERNAL["async def _check(email)"]
        ASYNC_PUBLIC["async def validate_platform(email)"]
        
        ASYNC_INTERNAL -->|"called by"| ASYNC_PUBLIC
    end
    
    subgraph "Username Modules (Sync)"
        STATUS["status_validate()"]
        GENERIC["generic_validate()"]
        CUSTOM["Custom logic"]
        
        VALIDATE_USER["def validate_platform(user)"]
        
        STATUS -->|"option 1"| VALIDATE_USER
        GENERIC -->|"option 2"| VALIDATE_USER
        CUSTOM -->|"option 3"| VALIDATE_USER
    end
    
    MODULE -->|"email scan"| ASYNC_PUBLIC
    MODULE -->|"user scan"| VALIDATE_USER
```

### Email Module Pattern

Email modules use an internal async `_check()` function wrapped by the public `validate_*()` function:

- **Internal function:** `async def _check(email: str) -> Result`
- **Public function:** `async def validate_{platform}(email: str) -> Result`

Example from [user_scanner/email_scan/social/x.py:4-42]():
```python
async def _check(email):
    # Implementation logic
    ...

async def validate_x(email: str) -> Result:
    return await _check(email)
```

### Username Module Pattern

Username modules typically use helper functions from `orchestrator` or implement custom logic:

- **status_validate:** For simple HTTP status code checks (404=available, 200=taken)
- **generic_validate:** For custom response processing via processor callbacks
- **Custom logic:** For complex multi-step validation flows

Example from [user_scanner/user_scan/social/mastodon.py:5-18]():
```python
def validate_mastodon(user: str) -> Result:
    # Input validation
    if not (3 <= len(user) <= 30):
        return Result.error("Length must be 3-30 characters")
    
    url = f"https://mastodon.social/api/v1/accounts/lookup?acct={user}"
    return status_validate(url, available=404, taken=200, ...)
```

**Sources:** [user_scanner/email_scan/social/x.py:4-42](), [user_scanner/user_scan/social/mastodon.py:5-18](), [user_scanner/user_scan/gaming/battlenet.py:7-59]()

---

## Category-to-Code Mapping

The following diagram shows how CLI category flags map to filesystem directories and how the module loading system discovers them.

```mermaid
graph TB
    CLI_FLAG["-c dev<br/>CLI Category Flag"]
    
    subgraph "helpers.load_categories()"
        LOAD_CAT["load_categories(is_email)"]
        PATH_DETECT["Detects 'email_scan'<br/>or 'user_scan' in path"]
    end
    
    subgraph "Filesystem"
        EMAIL_DEV["email_scan/dev/"]
        USER_DEV["user_scan/dev/"]
        
        EMAIL_MODS["github.py<br/>gitlab.py<br/>leetcode.py"]
        USER_MODS["github.py<br/>gitlab.py<br/>replit.py"]
        
        EMAIL_DEV --> EMAIL_MODS
        USER_DEV --> USER_MODS
    end
    
    subgraph "Module Loading"
        LOAD_MODS["helpers.load_modules()"]
        INSPECT["Introspects for<br/>validate_* functions"]
    end
    
    CLI_FLAG --> LOAD_CAT
    LOAD_CAT --> PATH_DETECT
    PATH_DETECT -->|"is_email=True"| EMAIL_DEV
    PATH_DETECT -->|"is_email=False"| USER_DEV
    
    EMAIL_DEV --> LOAD_MODS
    USER_DEV --> LOAD_MODS
    LOAD_MODS --> INSPECT
    
    INSPECT -->|"returns"| FUNC_LIST["List of module objects<br/>with validate_* functions"]
```

**Sources:** [README.md:187-200]()

---

## Platform Count Summary

The following table summarizes the approximate number of supported platforms by category and scan type as of version 1.3.0:

| Category | Email Scan | Username Scan | Total |
|----------|------------|---------------|-------|
| Dev | 14 | 11 | 25 |
| Social | 11 | 10 | 21 |
| Creator | 8 | 8 | 16 |
| Gaming | 0 | 9 | 9 |
| Community | 0 | 4 | 4 |
| Pipeline | 4 | 0 | 4 |
| News | 3 | 0 | 3 |
| Music | 0 | 3 | 3 |
| Shopping | 3 | 0 | 3 |
| Sports | 2 | 0 | 2 |
| Adult | 2 | 2 | 4 |
| **Total** | **~47** | **~47** | **~94** |

**Note:** The exact count varies as new modules are continuously added. The README references "100+ platforms" to account for ongoing development.

**Sources:** [README.md:15-19](), [pyproject.toml:7]()

---

## Module Discovery Process

The engine uses Python's introspection capabilities to discover and load modules dynamically without requiring manual registration.

```mermaid
graph LR
    START["Scan Request"]
    
    subgraph "Discovery Phase"
        CATEGORY["helpers.load_categories()"]
        ITERATE["Iterate category directories"]
        IMPORT["Import .py files"]
        INSPECT["Inspect for validate_* functions"]
    end
    
    subgraph "Validation Phase"
        CHECK["Check callable"]
        SIGNATURE["Verify signature"]
        COLLECT["Collect into list"]
    end
    
    subgraph "Execution Phase"
        ENGINE["engine.check_category()"]
        GATHER["asyncio.gather()"]
        RESULTS["List of Results"]
    end
    
    START --> CATEGORY
    CATEGORY --> ITERATE
    ITERATE --> IMPORT
    IMPORT --> INSPECT
    
    INSPECT --> CHECK
    CHECK --> SIGNATURE
    SIGNATURE --> COLLECT
    
    COLLECT --> ENGINE
    ENGINE --> GATHER
    GATHER --> RESULTS
```

**Key Functions:**
- `helpers.load_categories()` - Discovers category directories
- `helpers.load_modules()` - Loads all modules in a category
- Function naming convention: `validate_{platform_name}`

**Sources:** [README.md:187-200]()

---

## Usage Examples

### Scan All Platforms in Dev Category

```bash
user-scanner -u john_doe -c dev
```

This loads all modules in `user_scan/dev/` and executes each `validate_*()` function concurrently.

### Scan Single Platform

```bash
user-scanner -e test@example.com -m github
```

This loads only `email_scan/dev/github.py` and executes `validate_github()`.

### List Available Categories

Categories are automatically discovered from the directory structure. To see which categories contain modules:

```bash
user-scanner --list-categories  # (if implemented)
```

**Sources:** [README.md:63-94]()

---

## Adding New Platforms

To add support for a new platform:

1. Create a new `.py` file in the appropriate category directory
2. Implement `validate_{platform}(target: str) -> Result`
3. Follow the async pattern for email modules or sync pattern for username modules
4. No registration or configuration required—the module is automatically discovered

For detailed implementation guidance, see [Module Development Guide](#8).

**Sources:** [README.md:183-203]()