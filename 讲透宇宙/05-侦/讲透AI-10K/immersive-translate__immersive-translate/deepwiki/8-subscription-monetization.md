<!-- source: DeepWiki mcp.deepwiki.com · repo immersive-translate/immersive-translate · page 8 Subscription & Monetization · fetched 2026-11-19 -->

# Subscription & Monetization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/locales.json](dist/chrome/locales.json)
- [dist/firefox/locales.json](dist/firefox/locales.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

This document describes the subscription-based business model of Immersive Translate, including the tier system, feature gates, quota management, and reward mechanisms. The extension follows a **freemium model** where basic translation features are free, while premium AI services, advanced PDF translation, video subtitles, and manga translation require a paid subscription.

For information about how translation services are configured and integrated, see [Translation Services](#6). For user interface elements related to subscription management, see [User Interface](#4).

---

## Subscription Tier Architecture

### Tier Definitions

Immersive Translate implements four subscription tiers:

| Tier | Access Level | Renewal | Key Features |
|------|-------------|---------|--------------|
| **Free** | Basic translation | N/A | Free translation services (Bing, Google), basic web translation |
| **Pro** | Premium services | Monthly/Yearly | DeepL, OpenAI, Claude, Gemini, PDF Pro, AI subtitles, manga translation |
| **Max** | Advanced AI | Monthly/Yearly | Advanced AI models (GPT-4, Claude 3.5), increased quotas |
| **Trial** | Temporary Pro access | Limited time | All Pro features during trial period |

**Subscription Tier Hierarchy**

```mermaid
graph TB
    Free["Free Tier<br/>(isPro=false, isMax=false)"]
    Trial["Trial Tier<br/>(Trial active)"]
    Pro["Pro Tier<br/>(isPro=true, isMax=false)"]
    Max["Max Tier<br/>(isPro=true, isMax=true)"]
    
    Free -->|"Subscribe/Trial"| Trial
    Free -->|"Subscribe"| Pro
    Trial -->|"Subscribe"| Pro
    Pro -->|"Upgrade"| Max
    Trial -->|"Upgrade"| Max
    
    Free -.->|"Complete Tasks"| Rewards["Reward Tokens<br/>(Temporary Pro)"]
    Rewards -.->|"Token Usage"| ProFeatures["Pro Features"]
    
    Pro -->|"Access"| ProFeatures
    Max -->|"Access"| ProFeatures
    Max -->|"Access"| MaxFeatures["Max-Only Features"]
```

Sources: [docs/options/options.js:1-50](), [dist/chrome/locales.json:1-100]()

### Subscription State Detection

The system determines subscription status through multiple configuration variables:

```mermaid
graph LR
    subgraph "Subscription Status Variables"
        isPro["isPro<br/>(boolean)"]
        isMax["isMax<br/>(boolean)"]
        trial["Trial Active<br/>(time-based)"]
        quotas["Quotas<br/>(usage limits)"]
    end
    
    subgraph "Feature Access Logic"
        gate["Feature Gate<br/>Evaluation"]
    end
    
    subgraph "UI Elements"
        upgrade["Upgrade Prompts"]
        status["Status Display"]
    end
    
    isPro --> gate
    isMax --> gate
    trial --> gate
    quotas --> gate
    
    gate --> upgrade
    gate --> status
```

Sources: [docs/options/options.js:1-100]()

---

## Feature Gate System

### Gate Implementation

Features are gated using conditional configuration merging through the `advanceMergeConfig` system. Each condition evaluates subscription status to determine feature availability.

**Feature Gate Evaluation Flow**

```mermaid
graph TB
    Request["Feature Request"]
    
    subgraph "Subscription Check"
        CheckPro{"isPro == true?"}
        CheckMax{"isMax == true?"}
        CheckQuota{"Quota Available?"}
    end
    
    subgraph "Feature Categories"
        Basic["Basic Features<br/>Always Available"]
        Pro["Pro Features<br/>(DeepL, OpenAI, PDF Pro)"]
        Max["Max Features<br/>(GPT-4, Higher Quotas)"]
    end
    
    subgraph "Access Control"
        Allow["Grant Access"]
        Deny["Show Upgrade Prompt"]
    end
    
    Request --> CheckPro
    CheckPro -->|No| Basic
    CheckPro -->|Yes| CheckMax
    CheckMax -->|No| Pro
    CheckMax -->|Yes| Max
    
    Basic --> Allow
    Pro --> CheckQuota
    Max --> CheckQuota
    CheckQuota -->|Yes| Allow
    CheckQuota -->|No| Deny
```

Sources: [docs/options/options.js:1-200]()

### Pro Feature Gates

The following features require Pro subscription:

**Translation Services:**
- `DeepL` - High-quality neural translation
- `OpenAI` - GPT-powered translation
- `Claude` - Anthropic's AI translation
- `Gemini` - Google's AI translation
- `DeepSeek` - AI translation service

**Advanced Features:**
- PDF Pro translation with layout preservation
- AI-generated video subtitles
- Manga translation (100+ supported sites)
- Cloud synchronization across devices
- Unlimited image translation

**Configuration Example:**

```mermaid
graph LR
    subgraph "advanceMergeConfig Conditions"
        Cond1["condition: 'isPro==true'"]
        Cond2["condition: 'isPro==false'"]
    end
    
    subgraph "Applied Configuration"
        ProServices["translationServices.add:<br/>deepl.add_v,<br/>deepseek.add_v<br/>(provider: 'pro')"]
        FreeNotif["notificationList.add:<br/>Reward Center Banner"]
    end
    
    Cond1 --> ProServices
    Cond2 --> FreeNotif
```

Sources: [docs/options/options.js:100-300]()

### Max Feature Gates

Max subscribers gain access to:

- Advanced AI models: `gpt-4`, `claude-3.5-sonnet`, `gemini-pro`
- Increased token quotas (higher monthly limits)
- Premium support channels

---

## Quota Management System

### Quota Types

The system tracks multiple quota types for resource management:

| Quota Type | Unit | Free Limit | Pro Limit | Max Limit |
|------------|------|------------|-----------|-----------|
| AI Tokens | tokens | Limited | 200,000/month | Higher |
| PDF Pages | pages | Limited | 100/month | Higher |
| Video Minutes | minutes | Basic | 1,000/month | Higher |
| Image Translation | images | Limited | 3,000/month | Higher |

**Quota Tracking Architecture**

```mermaid
graph TB
    subgraph "User Actions"
        TranslateWeb["Web Translation"]
        TranslatePDF["PDF Translation"]
        TranslateVideo["Video Subtitles"]
        TranslateImage["Image Translation"]
    end
    
    subgraph "Quota Tracking"
        TokenQuota["AI Token Quota<br/>(per month)"]
        PDFQuota["PDF Page Quota<br/>(per month)"]
        VideoQuota["Video Minute Quota<br/>(per month)"]
        ImageQuota["Image Translation Quota<br/>(per month)"]
    end
    
    subgraph "Quota Enforcement"
        Check{"Quota<br/>Available?"}
        Allow["Process Request"]
        Deny["Show Quota Error"]
        Upgrade["Display Upgrade Prompt"]
    end
    
    TranslateWeb --> TokenQuota
    TranslatePDF --> PDFQuota
    TranslateVideo --> VideoQuota
    TranslateImage --> ImageQuota
    
    TokenQuota --> Check
    PDFQuota --> Check
    VideoQuota --> Check
    ImageQuota --> Check
    
    Check -->|Yes| Allow
    Check -->|No| Deny
    Deny --> Upgrade
```

Sources: [docs/options/options.js:1-100](), [dist/chrome/locales.json:1000-1100]()

### Quota Error Messages

When quotas are exceeded, the system displays specific error messages with upgrade prompts:

**Localization Keys for Quota Errors:**
- `proQuotaError.resetTime` - Shows when quota resets
- `proQuotaError.newPackage` - Prompts to purchase additional quota
- `proQuotaError.trail` - Encourages upgrading to full membership
- `proQuotaError.solvedTitle` - Header for quota resolution options
- `mangaQuotaError.solvedTitle` - Manga-specific quota errors
- `mangaQuotaError.package` - Purchase additional manga translation quota

**Error Handling Flow:**

```mermaid
graph LR
    QuotaExceeded["Quota Exceeded"]
    
    subgraph "Error Display"
        Modal["Error Modal"]
        ResetTime["Show Reset Time<br/>(proQuotaError.resetTime)"]
        Options["Resolution Options"]
    end
    
    subgraph "User Actions"
        Wait["Wait for Reset"]
        Purchase["Purchase Package<br/>(proQuotaError.newPackage)"]
        Upgrade["Upgrade to Full Pro<br/>(proQuotaError.trail)"]
    end
    
    QuotaExceeded --> Modal
    Modal --> ResetTime
    Modal --> Options
    Options --> Wait
    Options --> Purchase
    Options --> Upgrade
```

Sources: [dist/chrome/locales.json:1000-1200]()

---

## Reward System

### Overview

The reward system provides a **freemium growth mechanism** where free users can complete tasks to earn temporary access to Pro features without paying.

**Reward System Architecture**

```mermaid
graph TB
    subgraph "Task System"
        DailyCheckin["Daily Check-in"]
        Referrals["Referral Program"]
        OtherTasks["Other Tasks"]
    end
    
    subgraph "Reward Tokens"
        AITokens["AI Model Tokens<br/>(200,000)"]
        SubtitleMinutes["AI Subtitle Minutes<br/>(5 uses)"]
        PDFPages["PDF Pro Pages<br/>(100 pages)"]
    end
    
    subgraph "Feature Unlocking"
        TempPro["Temporary Pro Access"]
        ProServices["Pro Translation Services"]
    end
    
    subgraph "Notification"
        RewardBanner["Reward Center Banner<br/>(notificationList.add)"]
        UpgradePrompt["Upgrade Prompt"]
    end
    
    DailyCheckin --> AITokens
    Referrals --> AITokens
    OtherTasks --> SubtitleMinutes
    OtherTasks --> PDFPages
    
    AITokens --> TempPro
    SubtitleMinutes --> TempPro
    PDFPages --> TempPro
    
    TempPro --> ProServices
    
    AITokens --> RewardBanner
    RewardBanner --> UpgradePrompt
```

Sources: [docs/options/options.js:200-400]()

### Reward Center Configuration

The reward center is advertised through notifications to non-Pro users:

**Notification Configuration (from `advanceMergeConfig`):**

Conditions for showing reward center notification:
- `isPro==false` - User is not a Pro subscriber
- `isMobile==false` - Desktop environment
- `hasOpenedRewardCenter==false` - Has not opened reward center yet
- `abTagNumber>0 && abTagNumber<2` - A/B testing group

**Notification Content Structure:**

| Language | Banner URL | Title | Details | Button |
|----------|-----------|-------|---------|--------|
| zh-CN | notification_reward_center.png | 奖励中心已上线 | 200,000 高级模型Token<br/>5次AI字幕翻译<br/>100页PDF Pro翻译额度 | 立即查看 |
| en | notification_reward_center.png | Reward Center is now live | 200,000 advanced model Tokens<br/>5 AI subtitle translations<br/>100 pages of PDF Pro | View Now |

Button action: `imt://sendToExt/openRewardCenter?trigger=notification`

Sources: [docs/options/options.js:300-500]()

---

## Pricing Integration

### Pricing URLs

The system uses multiple pricing URLs with UTM parameters for tracking conversion sources:

**URL Pattern:**
```
https://immersivetranslate.com/pricing/?utm_source=extension&utm_medium=extension&utm_campaign={campaign}
```

**Pricing URL Contexts:**

| Context | Campaign Parameter | Location |
|---------|-------------------|----------|
| Popup upgrade | `popup_upgrade` | Extension popup |
| Float ball | `float_ball_discount` | Floating translation button |
| Side panel | `side_panel_footer_upgrade` | Chrome side panel footer |
| Service error | `service_unkown_error` | When translation service fails |
| 618 promotion | `popup_618` | During discount activities |

**Upgrade Flow Diagram**

```mermaid
graph TB
    subgraph "Trigger Points"
        Popup["Extension Popup<br/>(popup.openPro)"]
        FloatBall["Float Ball<br/>(floatBall.upgrade)"]
        SidePanel["Side Panel<br/>(sidePanel.upgradeUrl)"]
        QuotaError["Quota Exceeded<br/>(proQuotaError.trail)"]
        FeatureBlock["Feature Blocked<br/>(upgradeToPro)"]
    end
    
    subgraph "Pricing Pages"
        PricingURL["immersivetranslate.com/pricing/<br/>?utm_source=extension"]
        DiscountURL["Discount Activity URL<br/>(discountActivity.popupUrl)"]
    end
    
    subgraph "Conversion"
        Login["Login/Register"]
        Select["Select Plan"]
        Payment["Payment Processing"]
        Activation["Activate Subscription"]
    end
    
    Popup --> PricingURL
    FloatBall --> DiscountURL
    SidePanel --> PricingURL
    QuotaError --> PricingURL
    FeatureBlock --> PricingURL
    
    PricingURL --> Login
    DiscountURL --> Login
    Login --> Select
    Select --> Payment
    Payment --> Activation
```

Sources: [docs/options/options.js:1-100](), [dist/chrome/locales.json:500-600]()

### Discount Activities

The system supports time-limited discount campaigns:

**Configuration Structure:**

```javascript
discountActivity: {
  enable: false,
  upgradeShowCountCacheKey: "upgradeDiscountActivity20250618",
  upgradeShowLimit: 20,
  start: "2025-6-15T16:00:00.000Z",
  end: "2025-6-19T16:00:00.000Z",
  titleI18n: {"zh-CN": "618 大促", "en": "ON SALE"},
  popupUrl: "https://immersivetranslate.com/pricing/?utm_campaign=popup_618",
  floatBallUrl: "https://immersivetranslate.com/pricing/?utm_campaign=float_ball_discount"
}
```

Sources: [docs/options/options.js:1-50]()

---

## Configuration System Integration

### Conditional Configuration Merging

The `advanceMergeConfig` array enables dynamic feature configuration based on subscription status:

**Configuration Evaluation Logic**

```mermaid
graph TB
    Config["default_config.json"]
    
    subgraph "Conditional Rules (advanceMergeConfig)"
        Rule1["isPro==true<br/>→ Enable DeepL, DeepSeek"]
        Rule2["isPro==false && isMobile==false<br/>→ Show Reward Center"]
        Rule3["abTagNumber<1<br/>→ Enable siliconcloud-free"]
        Rule4["installedAtTimestamp>X<br/>→ Enable selection translation"]
    end
    
    subgraph "Merged Configuration"
        FinalConfig["Runtime Config<br/>(with Pro features)"]
    end
    
    subgraph "Application"
        FeatureAccess["Feature Access Control"]
        UIDisplay["UI Element Display"]
        ServiceAvailability["Translation Service List"]
    end
    
    Config --> Rule1
    Config --> Rule2
    Config --> Rule3
    Config --> Rule4
    
    Rule1 --> FinalConfig
    Rule2 --> FinalConfig
    Rule3 --> FinalConfig
    Rule4 --> FinalConfig
    
    FinalConfig --> FeatureAccess
    FinalConfig --> UIDisplay
    FinalConfig --> ServiceAvailability
```

Sources: [docs/options/options.js:100-500]()

### Subscription-Dependent Services

Translation services are configured differently based on subscription status:

**Service Provider Configuration:**

| Service | Free Users | Pro Users | Configuration Key |
|---------|-----------|-----------|-------------------|
| DeepL | Custom API Key required | Built-in provider | `translationServices.deepl.provider` |
| OpenAI | Custom API Key required | Built-in provider | `translationServices.openai` |
| Claude | Not available | Built-in provider | `translationServices.claude` |
| Gemini | Limited | Full access | `translationServices.gemini` |
| DeepSeek | Not available | Built-in provider | `translationServices.deepseek` |

**Service Configuration Example (from `advanceMergeConfig`):**

```javascript
{
  condition: "isPro==true",
  advanceConfig: {
    "translationServices.add": {
      "deepl.add_v.[1.21.7]": { provider: "pro" },
      "deepseek.add_v.[1.21.7]": { provider: "pro" }
    }
  }
}
```

Sources: [docs/options/options.js:100-300]()

---

## User Interface Integration

### Subscription Status Display

The UI displays subscription status in multiple locations:

**Status Display Locations:**

```mermaid
graph TB
    subgraph "Display Contexts"
        Popup["Extension Popup"]
        Options["Options Page"]
        FloatBall["Float Ball"]
        SidePanel["Side Panel"]
    end
    
    subgraph "Status Elements"
        LoginStatus["Login Status<br/>(loggedIn/notLogin)"]
        PlanType["Current Plan<br/>(currentPlanDescription*)"]
        ExpiryDate["Expiry Date<br/>(endAt)"]
        AutoRenew["Auto-Renew Status"]
    end
    
    subgraph "Action Buttons"
        Login["Login Button<br/>(login)"]
        Upgrade["Upgrade Button<br/>(openPremium)"]
        Manage["Manage Account<br/>(manageAccount)"]
    end
    
    Popup --> LoginStatus
    Options --> LoginStatus
    FloatBall --> LoginStatus
    SidePanel --> LoginStatus
    
    LoginStatus --> PlanType
    PlanType --> ExpiryDate
    ExpiryDate --> AutoRenew
    
    PlanType --> Login
    PlanType --> Upgrade
    PlanType --> Manage
```

Sources: [dist/chrome/locales.json:1-100]()

### Localization Keys for Subscription UI

Key localization strings for subscription interface:

| Key | Purpose | Example (EN) |
|-----|---------|--------------|
| `nologin` | Not logged in state | "Not logged in" |
| `login` | Login button | "Sign in" |
| `logout` | Logout button | "Sign out" |
| `openPremium` | Upgrade prompt | "Upgrade membership" |
| `manageAccount` | Account management | "Manage Account" |
| `upgradeToPro` | Pro upgrade CTA | "Free trial of Pro membership" |
| `currentPlanDescriptionForFree` | Free plan status | "Current plan: Free" |
| `currentPlanDescriptionForContinuous` | Active subscription | "Current plan: {plan}, auto-renews on {endAt}" |
| `autoRenewTrialSuffix` | Trial indicator | "(In trial period, upgrade to paid premium now)" |

Sources: [dist/chrome/locales.json:1-200]()

---

## Trial System

### Trial Period Management

The trial system allows users to test Pro features before subscribing:

**Trial Characteristics:**
- Temporary access to all Pro features
- Time-limited (duration set server-side)
- Displays trial status with `autoRenewTrialSuffix` suffix
- Prompts to convert to paid subscription

**Trial Status Messages:**

```mermaid
graph LR
    TrialActive["Trial Active"]
    
    subgraph "UI Indicators"
        TrialBadge["Trial Badge<br/>(In trial period)"]
        UpgradeLink["Upgrade Link<br/>(upgradeFromTrial=true)"]
    end
    
    subgraph "Feature Access"
        ProFeatures["All Pro Features<br/>Available"]
    end
    
    subgraph "Expiry Handling"
        ExpiryWarning["Expiry Warning"]
        ConvertPrompt["Convert to Paid<br/>Subscription"]
    end
    
    TrialActive --> TrialBadge
    TrialActive --> ProFeatures
    TrialActive --> UpgradeLink
    
    UpgradeLink --> ExpiryWarning
    ExpiryWarning --> ConvertPrompt
```

Sources: [dist/chrome/locales.json:100-200]()

---

## Cloud Synchronization for Members

### Pro-Only Cloud Sync

Cloud synchronization across devices is a Pro-only feature:

**Configuration Keys:**
- `syncToAccount` - Sync to Immersive Translate Cloud
- `enableAutoSyncUserSettings` - Enable automatic multi-device sync
- `enableAutoSyncAPIKey` - Sync sensitive data like API keys

**Sync Feature Gate:**

Error message when non-Pro users attempt to use cloud sync:
- `proRightOpenPro` - "[Multi-device settings sync] is only available for Pro members. Please upgrade to Pro membership for a seamless translation experience across devices."

**Cloud Sync Architecture:**

```mermaid
graph TB
    subgraph "User Devices"
        Device1["Device 1<br/>(Browser/Extension)"]
        Device2["Device 2<br/>(Browser/Extension)"]
        Device3["Device 3<br/>(Mobile App)"]
    end
    
    subgraph "Sync Check"
        ProCheck{"isPro == true?"}
    end
    
    subgraph "Cloud Storage"
        ImtCloud["Immersive Translate Cloud<br/>(config.immersivetranslate.com)"]
    end
    
    subgraph "Sync Data"
        Settings["User Settings"]
        APIKeys["API Keys<br/>(if enabled)"]
        CustomRules["Custom Rules"]
    end
    
    Device1 --> ProCheck
    Device2 --> ProCheck
    Device3 --> ProCheck
    
    ProCheck -->|Yes| ImtCloud
    ProCheck -->|No| Deny["Show Upgrade Prompt"]
    
    ImtCloud --> Settings
    ImtCloud --> APIKeys
    ImtCloud --> CustomRules
```

Sources: [dist/chrome/locales.json:400-500]()

---

## Summary

The subscription and monetization system implements a comprehensive freemium model with:

1. **Four-tier subscription system** (Free, Pro, Max, Trial) controlling access to premium features
2. **Feature gates** enforced through conditional configuration (`advanceMergeConfig`)
3. **Quota tracking** for AI tokens, PDF pages, video minutes, and image translations
4. **Reward system** providing temporary Pro access through task completion
5. **Multiple pricing entry points** with UTM tracking for conversion analysis
6. **Cloud sync** as a Pro-exclusive feature for multi-device configuration synchronization

The system balances monetization with user acquisition by offering basic translation free while gating advanced AI services, specialized document translation, and convenience features behind paid tiers.

Sources: [docs/options/options.js:1-500](), [dist/chrome/locales.json:1-2000]()

---

