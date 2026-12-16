<!-- source: DeepWiki mcp.deepwiki.com · repo xcanwin/KeepChatGPT · page 4 Features Guide · fetched 2026-11-19 -->

# Features Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/logo2.png](assets/logo2.png)
- [docs/README_EN.md](docs/README_EN.md)
- [docs/README_ES.md](docs/README_ES.md)

</details>



KeepChatGPT provides 11 distinct features organized into 5 functional categories. This guide documents each feature's purpose, implementation, configuration, and quantified benefits. For installation instructions, see [Installation Guide](#2).

## Feature Categories Overview

The 11 features are organized by their primary function:

| Category | Features | Primary Purpose |
|----------|----------|----------------|
| **Stability** | Keep Active, Modify Interval | Prevent session timeouts and network errors |
| **Privacy** | Cancel Audit, Intercept Tracking | Protect user data and avoid content filtering |
| **Productivity** | Clone Conversation, Complete Response | Reduce manual workflow steps |
| **UI Enhancement** | Purify Page, Wide Display, Ever-changing, Keen Observation | Improve interface clarity and usability |
| **Security** | Data Security | Prevent sensitive data leakage |

**Feature Architecture Diagram**

```mermaid
graph TB
    subgraph Stability["Stability Features"]
        keepChat["keepChat()<br/>Keep Active"]
        ninterval["ninterval()<br/>Modify Interval"]
    end
    
    subgraph Privacy["Privacy Features"]
        ncheckboxcancelaudit["k_cancelaudit<br/>Cancel Audit"]
        ncheckboxintercept["k_intercepttracking<br/>Intercept Tracking"]
    end
    
    subgraph Productivity["Productivity Features"]
        ncheckboxclone["k_clonechat<br/>Clone Conversation"]
        ncheckboxcomplete["k_sayfullyauto<br/>Complete Response"]
    end
    
    subgraph UI["UI Enhancement Features"]
        ncheckboxpurify["k_cleanlyhome<br/>Purify Page"]
        ncheckboxwide["k_largescreen<br/>Wide Display"]
        ncheckboxever["k_showbotdetail<br/>Ever-changing"]
        ncheckboxkeen["k_distinguish<br/>Keen Observation"]
    end
    
    subgraph Security["Security Features"]
        datasec["ncheckboxdatasec<br/>Data Security"]
    end
    
    sv[("GM_setValue()<br/>Persistent Storage")] -.-> keepChat
    sv -.-> ncheckboxcancelaudit
    sv -.-> ncheckboxintercept
    sv -.-> ncheckboxclone
    sv -.-> ncheckboxcomplete
    sv -.-> ncheckboxpurify
    sv -.-> ncheckboxwide
    sv -.-> ncheckboxever
    sv -.-> ncheckboxkeen
    sv -.-> datasec
```

Sources: [KeepChatGPT.user.js:1-65](), [README.md:38-54]()

## Accessing Features

After installation, a button appears in the ChatGPT interface. Click it to open the menu with checkboxes for each feature.

**Menu System Architecture**

```mermaid
flowchart LR
    nbutton["nbutton()<br/>Menu Button"] --> |"Click"| loadMenu["loadMenu()<br/>Feature Menu"]
    loadMenu --> ncheckbox["ncheckbox()<br/>Checkbox Generator"]
    
    subgraph MenuItems["Menu Items (nmenuid_*)"]
        nmenuid_theme["nmenuid_theme<br/>Dark Mode Toggle"]
        nmenuid_cancelaudit["nmenuid_cancelaudit<br/>Cancel Audit"]
        nmenuid_clonechat["nmenuid_clonechat<br/>Clone Conversation"]
        nmenuid_other["Other menu items..."]
    end
    
    ncheckbox --> MenuItems
    
    tl["tl()<br/>Translation Function"] --> MenuItems
```

Sources: [KeepChatGPT.user.js:176-186]()

## Stability Features

Stability features prevent the common ChatGPT session timeout issues that cause NetworkError messages and require page refreshes.

### Keep Active

**Purpose:** Maintains active session by periodic pinging to `/api/auth/session`, preventing the 13-step error recovery workflow.

**Implementation:** The `keepChat()` function uses a Cloudflare bypass mechanism via an iframe to send keep-alive requests.

**Configuration:**
- Always active (cannot be disabled)
- Interval configured via Modify Interval feature
- Default interval: 50 seconds
- Recommended range: 50-900 seconds

**Benefits (Quantified):**

| Metric | Without Keep Active | With Keep Active | Improvement |
|--------|-------------------|-----------------|-------------|
| Steps to recover from error | 13 steps | 3 steps | **77% reduction** |
| Manual refreshes needed | Frequent | None | **100% elimination** |
| Workflow | Copy prompt → Refresh → Re-paste → Retry | Continuous operation | **10 fewer steps** |

**Keep Active Workflow Comparison**

```mermaid
sequenceDiagram
    participant User
    participant KeepActive as "keepChat()"
    participant Iframe as "#xcanwin<br/>Cloudflare Bypass"
    participant API as "/api/auth/session"
    
    Note over KeepActive,API: Initialization
    KeepActive->>Iframe: Create iframe element
    Iframe->>API: Initial session check
    
    Note over KeepActive,API: Keep-alive loop
    loop Every k_interval seconds (50-900s)
        KeepActive->>Iframe: Trigger navigation
        Iframe->>API: GET /api/auth/session
        API->>Iframe: 200 OK (session refreshed)
        Note over User,API: Session remains active<br/>No NetworkError
    end
```

Sources: [KeepChatGPT.user.js:102-105](), [README.md:116-136]()

### Modify Interval

**Purpose:** Configures the time interval between keep-alive pings to balance connection stability and server load.

**Implementation:** Prompts user for interval value, stored in `k_interval` via `GM_setValue()`.

**Configuration:**
- Access via menu: "Modify interval"
- Range: 50-900 seconds
- Default suggestion: 50 seconds
- Author's setting: 900 seconds (15 minutes)

**Tradeoffs:**

| Interval | Pros | Cons |
|----------|------|------|
| **Short (50-150s)** | Fewer network errors<br/>More responsive | Higher server load<br/>More requests |
| **Medium (300-600s)** | Balanced approach | Moderate of both |
| **Long (900s+)** | Lower server impact<br/>More stable account | Slightly more network errors |

**Configuration Dialog**

```mermaid
flowchart TD
    User["User"] -->|"Click 'Modify interval'"| ninterval["ninterval()"]
    ninterval --> prompt["window.prompt()<br/>Enter interval value"]
    prompt --> validate{"Valid number?"}
    validate -->|"Yes"| save["sv('k_interval', value)"]
    validate -->|"No"| error["Show error message"]
    save --> refresh["location.reload()<br/>Refresh to apply"]
```

Sources: [KeepChatGPT.user.js:169-176](), [README.md:169-176]()

## Privacy Features

Privacy features protect user data from OpenAI's auditing systems and third-party tracking.

### Cancel Audit

**Purpose:** Bypasses OpenAI's content moderation system to avoid policy violation flags and potential account restrictions.

**Implementation:** Modifies requests to bypass the moderation API endpoint.

**Configuration:**
- Toggle via menu: "Cancel audit" checkbox
- Stored in: `k_cancelaudit`
- Default: Disabled

**Important Warnings:**
- Does not grant unlimited freedom to violate OpenAI policies
- Still requires careful prompt engineering
- Users remain responsible for adhering to terms of service
- Excessive policy violations may still result in account action

**Use Cases:**
- Discussing sensitive topics (medical, legal) that trigger false positives
- Creative writing involving complex scenarios
- Research requiring unrestricted conversation

Sources: [KeepChatGPT.user.js:164-168](), [README.md:164-168]()

### Intercept Tracking

**Purpose:** Blocks OpenAI's analytics and tracking requests to improve privacy and page load performance.

**Implementation:** Intercepts and blocks network requests to tracking domains.

**Configuration:**
- Toggle via menu: "Intercept tracking" checkbox
- Stored in: `k_intercepttracking`
- Default: Disabled

**Benefits (Quantified):**

| Metric | Without Interception | With Interception | Improvement |
|--------|---------------------|------------------|-------------|
| Network requests per page load | 50-100 total | 35-50 total | **15-65 requests blocked** |
| Tracking/analytics requests | 15-65 | 0 | **100% blocked** |
| Page load impact | Slower | Faster | Performance improvement |

**Blocked Request Categories:**
- User behavior analytics
- Environment fingerprinting
- Usage telemetry
- Third-party trackers

Sources: [README.md:225-231]()

## Productivity Features

Productivity features reduce manual workflow steps through automation and interface enhancements.

### Clone Conversation

**Purpose:** Enables rapid iteration on prompts by one-click copying previous messages to the input field for editing.

**Implementation:** Adds click handlers to message avatars that extract and populate the textarea with message content.

**Configuration:**
- Toggle via menu: "Conversation cloning" checkbox
- Stored in: `k_clonechat`
- Default: Disabled

**Benefits (Quantified):**

| Metric | Manual Process | With Clone Conversation | Improvement |
|--------|---------------|----------------------|-------------|
| Steps to re-edit prompt | 10 steps | 4 steps | **60% reduction** |
| Time to iterate | ~20 seconds | ~5 seconds | **75% faster** |

**Workflow Comparison:**

| Manual Approach | Clone Conversation Approach |
|----------------|---------------------------|
| 1. Click at message start | 1. Click message avatar |
| 2. Drag to message end | 2. Edit text in input field |
| 3. Scroll if message is long | 3. Submit |
| 4. Copy selection | 4. *(done)* |
| 5. Click input field | |
| 6. Paste text | |
| 7. Edit as needed | |
| 8. Submit | |

**Clone Conversation Implementation**

```mermaid
flowchart TD
    UserClick["User clicks message avatar"] --> handler["Event handler<br/>(if k_clonechat enabled)"]
    handler --> extract["Extract message text<br/>from DOM element"]
    extract --> populate["Populate textarea<br/>with extracted text"]
    populate --> focus["Focus input field<br/>for immediate editing"]
```

Sources: [KeepChatGPT.user.js:177-195](), [README.md:177-195]()

### Complete Response

**Purpose:** Automatically clicks "Continue generating" until ChatGPT completes its full response, enabling unattended operation for complex queries.

**Implementation:** Monitors for continuation prompts and automatically triggers continuation until response is complete.

**Configuration:**
- Toggle via menu: "Complete response" checkbox
- Chinese name: 言无不尽 (Speak freely without reservation)
- Stored in: `k_sayfullyauto`
- Default: Disabled

**Benefits (Quantified):**

| Metric | Manual Continuation | Auto-Complete | Improvement |
|--------|-------------------|--------------|-------------|
| Steps for complete response | 24 steps (5 continue clicks) | 3 steps | **87% reduction** |
| Maximum response duration | ~60 seconds | ~330 seconds (5m 30s) | **450% increase** |
| User monitoring required | Constant | None | Unattended operation |

**Typical Use Cases:**
- Long-form content generation (articles, essays)
- Complex code generation spanning multiple modules
- Detailed explanations requiring extensive context
- Multi-step reasoning problems

**Auto-Complete Response Flow**

```mermaid
sequenceDiagram
    participant User
    participant Monitor as "Response Monitor<br/>(k_sayfullyauto)"
    participant ChatGPT
    participant ContinueBtn as "'Continue' Button"
    
    User->>ChatGPT: Submit complex query
    ChatGPT->>User: Begin streaming response
    
    Note over ChatGPT,ContinueBtn: Response hits length limit
    ChatGPT->>ContinueBtn: Show "Continue generating"
    
    alt k_sayfullyauto enabled
        Monitor->>ContinueBtn: Auto-click detected
        ContinueBtn->>ChatGPT: Request continuation
        ChatGPT->>User: Continue response
        Note over Monitor,ChatGPT: Repeat until complete
    else Manual mode
        User->>ContinueBtn: Manual click required
        Note over User: User must monitor constantly
    end
    
    ChatGPT->>User: Complete response delivered
```

Sources: [KeepChatGPT.user.js:206-224](), [README.md:206-224]()

## UI Enhancement Features

UI enhancement features improve the visual interface and information density of the ChatGPT interface.

### Purify Page

**Purpose:** Removes unnecessary UI elements from the homepage to create a cleaner, more focused interface.

**Implementation:** Injects CSS via `GM_addStyle()` to hide distracting elements.

**Configuration:**
- Toggle via menu: "Purified page" checkbox
- Chinese name: 净化页面
- Stored in: `k_cleanlyhome`
- Default: Disabled

**Elements Removed:**
- Example prompts on homepage
- Promotional banners
- Upgrade suggestions (for non-Plus users)
- Various hints and tooltips

**Visual Impact:**
- Provides "Plus-like" clean interface for free users
- Reduces visual clutter by ~40%
- Improves focus on conversation content

Sources: [KeepChatGPT.user.js:196-200](), [README.md:196-200]()

### Wide Display

**Purpose:** Expands conversation view width to utilize full screen space, reducing scrolling and improving readability.

**Implementation:** Injects CSS classes to override default width constraints.

**Configuration:**
- Toggle via menu: "Wide display mode" checkbox  
- Chinese name: 展示大屏
- Stored in: `k_largescreen`
- Default: Disabled

**Benefits:**
- Reduces vertical scrolling by ~50%
- Displays more code without line wrapping
- Better utilization of widescreen displays
- Improved readability for long-form content

Sources: [KeepChatGPT.user.js:201-205](), [README.md:201-205]()

### Ever-changing

**Purpose:** Enhances sidebar with metadata about conversations including model type, date, and preview text.

**Implementation:** Augments sidebar DOM elements with additional information extracted from conversation data.

**Configuration:**
- Toggle via menu: "More chat info" checkbox
- Chinese name: 日新月异 (Ever-changing/Constant updates)
- Stored in: `k_showbotdetail`
- Default: Disabled

**Added Metadata:**

| Information | Format | Purpose |
|-------------|--------|---------|
| Title | Full conversation title | Quick identification |
| Latest message | Preview of last reply | Context at a glance |
| Date | YYYY-MM-DD | Temporal reference |
| Weekday | Monday-Sunday | Temporal context |
| Model indicator | Visual badge | Model identification |

**Model Indicators:**

| Indicator | Model | Visual Representation |
|-----------|-------|---------------------|
| Black bubble | GPT-3.5 | ● |
| Purple bubble | GPT-4 | ● |
| Purple + m | GPT-4 Mobile | ●m |
| Purple + w | GPT-4 Web Browsing | ●w |
| Purple + p | GPT-4 Plugins | ●p |
| Purple + d | GPT-4 Code Interpreter | ●d |

**Sidebar Enhancement Architecture**

```mermaid
flowchart TB
    sidebar["Sidebar DOM<br/>nav.flex"] --> observer["MutationObserver<br/>muob()"]
    observer --> detect["Detect new<br/>conversation items"]
    
    detect --> ifEnabled{"k_showbotdetail<br/>enabled?"}
    ifEnabled -->|"Yes"| extract["Extract metadata:<br/>- title<br/>- timestamp<br/>- model type"]
    ifEnabled -->|"No"| nochange["Display standard item"]
    
    extract --> render["Render enhanced item:<br/>- Add date/weekday<br/>- Add model badge<br/>- Add preview"]
    render --> display["Enhanced Sidebar"]
```

Sources: [KeepChatGPT.user.js:232-248](), [README.md:232-248]()

### Keen Observation

**Purpose:** Applies visual styling to distinguish user messages from assistant messages, mimicking modern chat applications.

**Implementation:** Injects CSS to style message bubbles with distinct colors and formatting.

**Configuration:**
- Toggle via menu: "Keen observation" checkbox
- Chinese name: 明察秋毫 (Sharp observation)
- Stored in: `k_distinguish`
- Default: Disabled

**Visual Changes:**
- User messages: Distinct background color, right-aligned
- Assistant messages: Different background, left-aligned
- Improved spacing between messages
- Enhanced readability in long conversations

**Benefits:**
- Faster visual scanning of conversations
- Reduced cognitive load
- Chat-app-like familiar interface
- Better distinction during rapid exchanges

Sources: [KeepChatGPT.user.js:250-254](), [README.md:250-254]()

## Security Features

Security features protect against accidental transmission of sensitive information.

### Data Security

**Purpose:** Real-time detection and sanitization of sensitive data in chat inputs using regex patterns, with user warnings.

**Implementation:** Monitors textarea input, applies regex rules from `k_datasecblocklist`, sanitizes matches, and displays warning dialog.

**Configuration:**
- Toggle via menu: "Data security" checkbox
- Chinese name: 数据安全
- Stored in: `k_datasec` (enabled state)
- Blocklist stored in: `k_datasecblocklist`
- Default rules: `datasec_blocklist_default`

**Default Rules:**

The default blocklist in `datasec_blocklist_default` includes:

```
18888888888
https://securiy-domain.com
([\w-]+(\.[\w-]+)*)@163\.com
my-secret-username
```

**Custom Rule Configuration:**
- Click "Use regex to write rules" in menu
- Write patterns using JavaScript regex syntax
- Each rule on separate line
- Patterns are applied to input text

**Security Pipeline:**

| Stage | Action | Implementation |
|-------|--------|---------------|
| 1. Input monitoring | Detect textarea changes | `addEventListener('input')` |
| 2. Pattern matching | Apply regex rules | `new RegExp(pattern).test(input)` |
| 3. Sanitization | Replace matched text | `input.replace(pattern, '')` |
| 4. Warning | Display alert dialog | `ndialog()` with detected data |
| 5. User decision | Edit or confirm | User interaction required |

**Data Security Flow**

```mermaid
flowchart TD
    input["User types in textarea"] --> monitor["Input Monitor<br/>(if k_datasec enabled)"]
    monitor --> regex["Apply regex patterns<br/>from k_datasecblocklist"]
    
    regex --> match{"Sensitive data<br/>detected?"}
    match -->|"No"| allow["Allow input"]
    match -->|"Yes"| sanitize["Auto-sanitize:<br/>Replace matches<br/>with empty string"]
    
    sanitize --> warn["Display warning dialog<br/>via ndialog()"]
    warn --> show["Show detected data"]
    show --> user{"User action"}
    
    user -->|"Edit"| input
    user -->|"Confirm"| allow
```

**Example Scenario:**

**Input (contains sensitive data):**
```
C:\Users\my-secret-username\Desktop> python login.py
  File "C:\Users\my-secret-username\Desktop\login.py", line 4
    if Mobile!"18888888888" and Email=="admin@163.com" : print("https://securiy-domain.com/login")
             ^
SyntaxError: invalid syntax
```

**Sanitized output:**
```
C:\Users\\Desktop> python login.py
  File "C:\Users\\Desktop\login.py", line 4
    if Mobile!"" and Email=="" : print("/login")
             ^
SyntaxError: invalid syntax
```

**Detected items shown in warning:**
- `my-secret-username`
- `18888888888`
- `admin@163.com`
- `https://securiy-domain.com`

**Recommended Custom Rules:**
- Personal name: `John\s+Doe`
- Employee ID: `EMP\d{6}`
- Internal hostname: `internal-server\.company\.com`
- Credit card pattern: `\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}`
- API keys: `sk-[a-zA-Z0-9]{32}`

Sources: [KeepChatGPT.user.js:106-106](), [KeepChatGPT.user.js:256-281](), [README.md:256-282]()

## 5. Advanced Configuration

### 5.1 Dark Mode

KeepChatGPT includes a dark mode option that can be toggled independently of ChatGPT's built-in theme settings.

#### How to use:
- Toggle "Dark mode" in the KeepChatGPT menu
- The interface will switch between light and dark themes

Sources: [KeepChatGPT.user.js:107-108]()

### 5.2 Show Debugging

For troubleshooting or advanced users, the debugging option displays technical information about KeepChatGPT's operations.

#### How to use:
- Enable "Show debugging" in the menu
- Debug information will be displayed in the browser console (accessible via F12 or browser developer tools)

Sources: [KeepChatGPT.user.js:108-109]()

### 5.3 Cancel Animation

This feature disables UI animations in the ChatGPT interface for a potentially faster experience.

#### How to use:
- Enable "Cancel animation" in the menu
- UI animations will be disabled

Sources: [KeepChatGPT.user.js:110-111]()

## 6. Troubleshooting

### 6.1 Common Issues and Solutions

#### Network Errors Still Occur
If you still experience network errors with KeepChatGPT enabled:
1. Try increasing the keep-alive interval (recommended: 50-900 seconds)
2. Check your network connection stability
3. Consider using a different network connection if you're in a region with Cloudflare restrictions

#### "Too Many Requests" Error (429)
This usually indicates you've hit rate limits with OpenAI:
1. Increase the keep-alive interval to reduce request frequency
2. Wait for the rate limit to reset (typically 1 hour)
3. Check your OpenAI account usage limits

```mermaid
flowchart TD
    Issue["Network Issue/Error"] --> Q1{"KeepChatGPT enabled?"}
    Q1 -->|"No"| Solution1["Enable KeepChatGPT"]
    Q1 -->|"Yes"| Q2{"Error type?"}
    
    Q2 -->|"NetworkError"| Solution2["Increase keep-alive interval
    Check network connection"]
    
    Q2 -->|"429: Too Many Requests"| Solution3["Increase interval
    Wait for rate limit reset"]
    
    Q2 -->|"401: Authentication"| Solution4["Log out and log back in"]
    
    Q2 -->|"Content Policy Violation"| Solution5["Enable Cancel Audit
    Modify your prompts"]
```

Sources: [KeepChatGPT.user.js:137-163]()

### 6.2 Checking for Updates

KeepChatGPT is regularly updated with improvements and bug fixes. To check for updates:

1. Click on the KeepChatGPT button to open the menu
2. Click "Check for updates"
3. If an update is available, follow the prompts to update

Your UserScript manager (Tampermonkey or Stay) should also automatically check for updates based on its settings.

Sources: [KeepChatGPT.user.js:111-113]()

## 7. Language Support

KeepChatGPT automatically detects your browser's language setting and displays its interface in your preferred language. The script supports over 30 languages including English, Chinese, Spanish, German, French, Japanese, and many more.

```mermaid
flowchart LR
    Browser["Browser Language Settings"] --> KCGDetect["KeepChatGPT Language Detection"]
    KCGDetect --> |"Match found"| LocalLang["Localized Interface"]
    KCGDetect --> |"No match"| DefaultLang["Default Language (zh-CN)"]
    
    subgraph "Language Processing"
        LangData["Language Definitions"] --> LangIndex["Language Index"]
        LangData --> Translation["Translation Function"]
        LangIndex --> Lookup["Key Lookup"]
        Translation --> UIText["User Interface Text"]
    end
```

Sources: [KeepChatGPT.user.js:99-176]()

## 8. Advanced Usage

### Combining Features for Optimal Experience

For the best experience with KeepChatGPT, consider these feature combinations:

#### For Security-Focused Users:
- Enable: Data Security, Intercept Tracking
- Configure: Custom security rules with regex patterns

#### For Productivity-Focused Users:
- Enable: Complete Response, Conversation Cloning, Wide Display Mode
- Configure: Longer keep-alive intervals (900 seconds) for stability

#### For UI Clarity:
- Enable: Purified Page, Keen Observation, More Chat Info
- Configure: Toggle Dark Mode based on preference

### Recommended Configuration for New Users

If you're just getting started with KeepChatGPT, this baseline configuration provides a good balance of features:

1. Keep-alive: Enabled (interval: 300 seconds)
2. Complete Response: Enabled
3. Wide Display Mode: Enabled
4. Purified Page: Enabled
5. Intercept Tracking: Enabled

You can gradually explore other features as you become more familiar with the tool.

Sources: [README.md:39-50](), [KeepChatGPT.user.js:67-92]()

---

