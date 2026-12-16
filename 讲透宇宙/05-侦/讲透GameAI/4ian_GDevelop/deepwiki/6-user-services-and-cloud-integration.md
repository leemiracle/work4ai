<!-- source: DeepWiki mcp.deepwiki.com · repo 4ian/GDevelop · page 6 User Services and Cloud Integration · fetched 2026-11-12 -->

# User Services and Cloud Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- GDJS/Runtime/ResourceLoader.ts
- GDJS/Runtime/pixi-renderers/loadingscreen-pixi-renderer.ts
- newIDE/app/src/AssetStore/AssetDetails.js
- newIDE/app/src/AssetStore/AssetPackInstallDialog.js
- newIDE/app/src/AssetStore/AssetStoreContext.js
- newIDE/app/src/AssetStore/AssetStoreNavigator.js
- newIDE/app/src/AssetStore/AssetStoreSearchFilter.js
- newIDE/app/src/AssetStore/AssetStoreUtils.js
- newIDE/app/src/AssetStore/AssetSwapper.js
- newIDE/app/src/AssetStore/AssetSwappingDialog.js
- newIDE/app/src/AssetStore/AssetsHome.js
- newIDE/app/src/AssetStore/AssetsList.js
- newIDE/app/src/AssetStore/Bundles/BundleStoreContext.js
- newIDE/app/src/AssetStore/CreditsPackages/CreditsPackagePurchaseDialog.js
- newIDE/app/src/AssetStore/InstallAsset.js
- newIDE/app/src/AssetStore/InstallAsset.spec.js
- newIDE/app/src/AssetStore/NewObjectDialog.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetPackInformationPage.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetPackPurchaseDialog.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetsAuthorizationContext.js
- newIDE/app/src/AssetStore/PrivateAssets/PrivateAssetsAuthorizationProvider.js
- newIDE/app/src/AssetStore/PrivateGameTemplates/PrivateGameTemplateInformationPage.js
- newIDE/app/src/AssetStore/PrivateGameTemplates/PrivateGameTemplatePurchaseDialog.js
- newIDE/app/src/AssetStore/ProductLicense/ProductLicenseOptions.js
- newIDE/app/src/AssetStore/ResourceStore/ResourceStoreContext.js
- newIDE/app/src/AssetStore/ResourceStore/index.js
- newIDE/app/src/AssetStore/index.js
- newIDE/app/src/Profile/Achievement/UserAchievements.js
- newIDE/app/src/Profile/AuthenticatedUserContext.js
- newIDE/app/src/Profile/AuthenticatedUserProfileDetails.js
- newIDE/app/src/Profile/AuthenticatedUserProvider.js
- newIDE/app/src/Profile/ContributionsDetails.js
- newIDE/app/src/Profile/CreateAccountDialog.js
- newIDE/app/src/Profile/CreateAccountForm.js
- newIDE/app/src/Profile/EditProfileDialog.js
- newIDE/app/src/Profile/EmailVerificationDialog.js
- newIDE/app/src/Profile/LoginDialog.js
- newIDE/app/src/Profile/LoginForm.js
- newIDE/app/src/Profile/ProfileDetails.js
- newIDE/app/src/Profile/ProfileDialog.js
- newIDE/app/src/Profile/Subscription/PlanCard.js
- newIDE/app/src/Profile/Subscription/SubscriptionDetails.js
- newIDE/app/src/Profile/Subscription/SubscriptionDialog.js
- newIDE/app/src/Profile/UsernameField.js
- newIDE/app/src/UI/CustomSvgIcons/UserVerified.js
- newIDE/app/src/UI/LoaderModal.js
- newIDE/app/src/UI/ScrollView.js
- newIDE/app/src/UI/Search/BoxSearchResults.js
- newIDE/app/src/UI/Search/CategoryChooser.js
- newIDE/app/src/UI/Search/FiltersChooser.js
- newIDE/app/src/UI/Search/ListSearchResults.js
- newIDE/app/src/UI/Search/UseSearchItem.js
- newIDE/app/src/UI/Search/UseSearchItem.spec.js
- newIDE/app/src/Utils/GDevelopServices/Asset.js
- newIDE/app/src/Utils/GDevelopServices/Authentication.js
- newIDE/app/src/Utils/GDevelopServices/Shop.js
- newIDE/app/src/Utils/GDevelopServices/Usage.js
- newIDE/app/src/Utils/GDevelopServices/User.js
- newIDE/app/src/fixtures/GDevelopServicesTestData/index.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetDetails.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetPackInstallDialog.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/AssetStore.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateAssetPackInformationPage.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateAssetPackPurchaseDialog.stories.js
- newIDE/app/src/stories/componentStories/AssetStore/AssetStore/PrivateGameTemplateInformationPage.stories.js
- newIDE/app/src/stories/componentStories/LoaderModal.stories.js
- newIDE/app/src/stories/componentStories/Profile/EditProfileDialog.stories.js
- newIDE/app/src/stories/componentStories/Profile/EmailVerificationDialog.stories.js
- newIDE/app/src/stories/componentStories/Profile/Subscription/SubscriptionDetails.stories.js
- newIDE/app/src/stories/componentStories/Profile/Subscription/SubscriptionDialog.stories.js
- newIDE/app/src/stories/componentStories/ProfileDetails.stories.js
- newIDE/app/src/stories/componentStories/TextField.stories.js

</details>



GDevelop integrates various backend services to enhance the game development experience, including user authentication, subscription management, asset store, and cloud project storage. This overview explains the high-level architecture and how these services interconnect.

For detailed information:
- Authentication details: see [Authentication and User Profiles](#6.1)
- Subscription system: see [Subscriptions and Usage Limits](#6.2)
- Asset management: see [Extension and Asset Store](#6.3)
- Cloud project storage: see [Project Data Model](#2.1)

## System Architecture Overview

GDevelop's backend services are built around a central authentication system that controls access to various features. The `AuthenticatedUserProvider` component manages the authenticated user state and coordinates data fetching from multiple service APIs.

```mermaid
graph TD
    subgraph "Service Architecture"
        AuthenticatedUserProvider["AuthenticatedUserProvider"] --> Authentication["Authentication class"]
        Authentication --> Firebase["Firebase Auth"]
        
        AuthenticatedUserProvider --> UserAPI["GDevelopUserApi"]
        AuthenticatedUserProvider --> UsageAPI["GDevelopUsageApi"]
        AuthenticatedUserProvider --> AssetAPI["GDevelopAssetApi"]
        AuthenticatedUserProvider --> ProjectAPI["CloudStorageProvider"]
        
        UserAPI --> Profile["getUserProfile"]
        UserAPI --> Badges["getUserBadges"]
        
        UsageAPI --> Subscription["getUserSubscription"]
        UsageAPI --> Limits["getUserLimits"]
        UsageAPI --> Usages["getUserUsages"]
        
        AssetAPI --> ReceivedAssets["listReceivedAssetPacks"]
        
        ProjectAPI --> CloudProjects["listUserCloudProjects"]
        
        AuthenticatedUserProvider --> Context["AuthenticatedUserContext"]
        Context --> UIComponents["UI Components"]
    end
```

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:113-278]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:124-159]()
- [newIDE/app/src/Profile/AuthenticatedUserContext.js:35-106]()

## Authentication and Authorization Flow

When a user logs in, the `AuthenticatedUserProvider._fetchUserProfile` method orchestrates fetching all user-related data from various service APIs. Firebase provides the authentication token, which is used to authorize requests to GDevelop's backend services.

```mermaid
sequenceDiagram
    participant User
    participant LoginDialog
    participant AuthProvider as "AuthenticatedUserProvider"
    participant Auth as "Authentication"
    participant Firebase as "Firebase Auth"
    participant APIs as "GDevelop Service APIs"
    
    User->>LoginDialog: "Enter credentials"
    LoginDialog->>AuthProvider: "onLogin(form)"
    AuthProvider->>Auth: "login(form)"
    Auth->>Firebase: "signInWithEmailAndPassword"
    Firebase-->>Auth: "Firebase user + token"
    Auth-->>AuthProvider: "Success"
    
    AuthProvider->>AuthProvider: "_fetchUserProfile"
    AuthProvider->>Auth: "getFirebaseUser"
    Auth->>Firebase: "currentUser.reload()"
    Firebase-->>Auth: "Updated Firebase user"
    Auth-->>AuthProvider: "firebaseUser"
    
    par "Fetch user data in parallel"
        AuthProvider->>APIs: "getUserProfile"
        APIs-->>AuthProvider: "Profile"
        
        AuthProvider->>APIs: "getUserSubscription"
        APIs-->>AuthProvider: "Subscription"
        
        AuthProvider->>APIs: "getUserLimits"
        APIs-->>AuthProvider: "Limits"
        
        AuthProvider->>APIs: "listUserCloudProjects"
        APIs-->>AuthProvider: "CloudProjects"
        
        AuthProvider->>APIs: "listReceivedAssetPacks"
        APIs-->>AuthProvider: "ReceivedAssets"
    end
    
    AuthProvider->>AuthProvider: "Update state"
    AuthProvider->>User: "Display authenticated UI"
```

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:351-680]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:239-278]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:370-462]()

## User Profile System

User profiles are managed through the `Profile` type and accessed via the `getUserProfile` method. Firebase stores authentication credentials while GDevelop's User API stores extended profile data including community links and preferences.

**Profile Type Definition:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (matches Firebase UID) |
| `email` | `string` | User's email address |
| `username` | `?string` | Public display name |
| `description` | `?string` | User bio |
| `isCreator` | `boolean` | Whether user creates games |
| `isPlayer` | `boolean` | Whether user plays games |
| `communityLinks` | `CommunityLinks` | Social media and website links |
| `donateLink` | `?string` | User's donation link |
| `discordUsername` | `?string` | Discord username |
| `githubUsername` | `?string` | GitHub username |
| `appLanguage` | `?string` | Preferred interface language |

Profile editing is handled through the `EditProfileDialog` component and the `editUser` function, which updates both Firebase authentication data (for email changes) and GDevelop's User API (for profile fields).

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:22-49]()
- [newIDE/app/src/Profile/EditProfileDialog.js:247-350]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:152-165]()

## Authorization System

All GDevelop service API calls require authorization via a Firebase authentication token. The `Authentication.getAuthorizationHeader` method retrieves the current user's token, which is then passed to service API functions.

**Service API Endpoints:**

```mermaid
graph LR
    subgraph "API Configuration"
        GDevelopUserApi["GDevelopUserApi.baseUrl"] --> UserEndpoints["/user<br/>/user/{id}/badge<br/>/team"]
        GDevelopUsageApi["GDevelopUsageApi.baseUrl"] --> UsageEndpoints["/subscription-v2<br/>/limits<br/>/usage<br/>/redemption-code"]
        GDevelopAssetApi["GDevelopAssetApi.baseUrl"] --> AssetEndpoints["/asset-pack<br/>/asset<br/>/private-asset-pack"]
        GDevelopShopApi["GDevelopShopApi.baseUrl"] --> ShopEndpoints["/product<br/>/purchase"]
    end
```

The authorization flow works as follows:

1. `Authentication.getAuthorizationHeader()` calls Firebase's `currentUser.getIdToken()`
2. Returns token as `"Bearer {token}"`
3. This header is included in all API requests to GDevelop services
4. Backend validates the token and returns user-specific data

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:544-551]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:273-275]()
- [newIDE/app/src/Utils/GDevelopServices/ApiConfigs.js]()

## Subscription Management

GDevelop implements a tiered subscription system managed through the `Subscription` type and accessed via `getUserSubscription`. Subscriptions control feature access through the `Capabilities` and `Quotas` systems.

**Subscription Type Structure:**

```mermaid
graph TD
    Subscription["Subscription type"] --> planId["planId: string | null"]
    Subscription --> pricingSystemId["pricingSystemId: string | null"]
    Subscription --> createdAt["createdAt: number"]
    Subscription --> updatedAt["updatedAt: number"]
    
    pricingSystemId --> StripeId["Stripe subscription ID"]
    pricingSystemId --> PayPalId["PayPal subscription ID"]
    pricingSystemId --> PurchaselyPlan["Mobile app store plan"]
    pricingSystemId --> RedemptionCode["REDEMPTION_CODE"]
    pricingSystemId --> ManuallyAdded["MANUALLY_ADDED"]
    pricingSystemId --> TeamMember["TEAM_MEMBER"]
    
    Subscription --> cancelAtPeriodEnd["cancelAtPeriodEnd?: boolean"]
    Subscription --> redemptionCodeValidUntil["redemptionCodeValidUntil?: number"]
```

**Subscription Plans:**

| Plan ID | Target Audience | Key Features |
|---------|----------------|--------------|
| `null` (Free) | Hobbyists | Basic features, limited cloud projects |
| `gdevelop_silver` | Indie developers | More cloud projects, exports |
| `gdevelop_gold` | Professional developers | Premium features, analytics |
| `gdevelop_education` | Teachers/Schools | Education-specific features |
| `gdevelop_startup` | Teams/Studios | Team collaboration, high limits |

Subscription changes are managed through `changeUserSubscription` and `getRedirectToCheckoutUrl` for purchasing new subscriptions.

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:31-61]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:464-515]()
- [newIDE/app/src/Profile/Subscription/SubscriptionDialog.js:238-350]()

## Capabilities and Usage Limits

The `Limits` type returned by `getUserLimits` defines what features a user can access and their usage quotas. This controls feature availability throughout the IDE.

**Limits Type Structure:**

```mermaid
graph TD
    Limits["Limits type"] --> capabilities["capabilities: Capabilities"]
    Limits --> quotas["quotas: Quotas"]
    Limits --> credits["credits"]
    
    capabilities --> analytics["analytics"]
    capabilities --> cloudProjects["cloudProjects"]
    capabilities --> leaderboards["leaderboards"]
    capabilities --> multiplayer["multiplayer"]
    capabilities --> versionHistory["versionHistory"]
    capabilities --> ai["ai"]
    capabilities --> classrooms["classrooms?"]
    
    cloudProjects --> maximumCount["maximumCount: number"]
    cloudProjects --> canMaximumCountBeIncreased["canMaximumCountBeIncreased: boolean"]
    cloudProjects --> maximumGuestCollaborators["maximumGuestCollaboratorsPerProject: number"]
    
    quotas --> cordovaBuild["'cordova-build': Quota"]
    quotas --> aiGeneration["'ai-project-generation': Quota"]
    quotas --> askQuestion["'ask-question': Quota"]
    
    credits --> userBalance["userBalance: UserBalance"]
    credits --> prices["prices: UsagePrices"]
    credits --> purchasableQuantities["purchasableQuantities"]
```

**Quota Type:**

| Field | Type | Description |
|-------|------|-------------|
| `limitReached` | `boolean` | Whether user has hit the quota limit |
| `current` | `number` | Current usage count |
| `max` | `number` | Maximum allowed (or -1 for unlimited) |
| `period` | `'1day' \| '30days' \| '7days'` | Quota reset period |
| `resetsAt` | `?number` | Timestamp when quota resets |

Functions like `canUseCloudProjectHistory` and `shouldHideClassroomTab` check capabilities to control UI feature visibility.

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:76-171]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:439-462]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:677-690]()

## Credits System

GDevelop uses a credits system for pay-per-use features. Credits are tracked via `UserBalance` and feature prices are defined in `UsagePrices`. Users can earn credits through badges or purchase them.

**Credits in Usage Limits:**

| Usage Type | Price in Credits | Description |
|------------|------------------|-------------|
| `'cordova-build'` | 50 | Android app builds |
| `'cordova-ios-build'` | 100 | iOS app builds |
| `'electron-build'` | 50 | Desktop app builds |
| `'featuring-basic'` | 500 | Basic game featuring |
| `'featuring-pro'` | 1000 | Professional game featuring |
| `'featuring-premium'` | 3000 | Premium game featuring |

**User Earnings:**

The `getUserEarningsBalance` function returns earnings from contributions (extensions, assets, etc.), which can be cashed out as credits or money via `cashOutUserEarnings`.

```typescript
type UserEarningsBalance = {
  userId: string;
  amountInMilliUSDs: number;
  amountInCredits: number;
  minAmountToCashoutInMilliUSDs: number;
  updatedAt: number;
}
```

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:117-141]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:228-234]()
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:390-437]()

## Cloud Project Management

Cloud projects are stored on GDevelop's servers and accessed through the `CloudStorageProvider`. The `listUserCloudProjects` function fetches the user's cloud projects, which are displayed in the project manager and homepage.

**Cloud Project Type:**

```typescript
type CloudProjectWithUserAccessInfo = {
  id: string;
  name: string;
  createdAt: string;
  updatedAt: string;
  lastModifiedAt: string;
}
```

Cloud projects have a maximum count limit based on the user's subscription (defined in `capabilities.cloudProjects.maximumCount`). The `AuthenticatedUserProvider` uses a `RequestDeduplicator` to avoid redundant requests when fetching cloud projects.

**Cloud Project Operations:**

- **List projects:** `listUserCloudProjects(getAuthorizationHeader, userId)`
- **Create project:** `saveProject(project, fileMetadata)` in `CloudStorageProvider`
- **Open project:** `openProject(fileMetadata)` in `CloudStorageProvider`
- **Save project:** Auto-saved periodically, uses `CloudProjectWriter`
- **Version history:** Available for certain subscription tiers (`capabilities.versionHistory.enabled`)

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Project.js]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:146-152]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:453-480]()
- [newIDE/app/src/ProjectsStorage/CloudStorageProvider]()

## Asset Store Integration

The asset store provides access to public and private game assets. Private assets require either purchase or subscription access, managed through `receivedAssetPacks` and `assetPackPurchases` in the authenticated user state.

**Asset Access Control:**

```mermaid
graph TD
    User["User requests asset"] --> CheckType["Check asset type"]
    CheckType --> Public["Public asset"]
    CheckType --> Private["Private asset"]
    
    Public --> AllowInstall["Allow installation"]
    
    Private --> CheckAccess["Check access"]
    CheckAccess --> CheckReceived["Check receivedAssetPacks"]
    CheckAccess --> CheckPurchase["Check assetPackPurchases"]
    CheckAccess --> CheckSubscription["Check subscription benefits"]
    
    CheckReceived --> HasAccess["Has access?"]
    CheckPurchase --> HasAccess
    CheckSubscription --> HasAccess
    
    HasAccess -->|Yes| AllowInstall
    HasAccess -->|No| PromptPurchase["Prompt purchase"]
```

**Asset Functions:**

- `listReceivedAssetPacks` - Assets user has received (gifts, purchases, etc.)
- `listReceivedAssetShortHeaders` - Individual assets user has access to
- `listUserPurchases` - Purchase history for asset packs
- `installAsset` - Installs asset into project with dependency resolution

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:481-562]()
- [newIDE/app/src/Utils/GDevelopServices/Asset.js]()
- [newIDE/app/src/AssetStore]()

## UI Integration via Context

The `AuthenticatedUserContext` provides authenticated user state and methods to all UI components. Key components that consume this context include:

**Profile Management:**
- `ProfileDialog` - Main user profile view
- `EditProfileDialog` - Profile editing with form validation
- `LoginDialog` / `CreateAccountDialog` - Authentication dialogs
- `ProfileDetails` - Displays user info and social links

**Subscription Management:**
- `SubscriptionDialog` - Browse and purchase subscription plans
- `SubscriptionDetails` - Show current subscription status
- `SubscriptionChecker` - Verifies subscription requirements for features

**Asset Access:**
- Asset store components check `receivedAssetPacks` to determine access
- Purchase flows update user state via `onPurchaseSuccessful`

**Context Methods:**

```typescript
type AuthenticatedUser = {
  // State
  authenticated: boolean;
  profile: ?Profile;
  subscription: ?Subscription;
  limits: ?Limits;
  cloudProjects: ?Array<CloudProjectWithUserAccessInfo>;
  
  // Authentication actions
  onLogin: (form: LoginForm) => Promise<void>;
  onLogout: () => Promise<void>;
  onCreateAccount: (form: RegisterForm) => Promise<void>;
  
  // Data refresh methods
  onRefreshUserProfile: () => Promise<void>;
  onRefreshSubscription: () => Promise<void>;
  onRefreshLimits: () => Promise<void>;
  onCloudProjectsChanged: () => Promise<void>;
  
  // Dialog openers
  onOpenLoginDialog: () => void;
  onOpenEditProfileDialog: () => void;
  
  // Authorization
  getAuthorizationHeader: () => Promise<string>;
}
```

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserContext.js:35-106]()
- [newIDE/app/src/Profile/ProfileDialog.js:34-148]()
- [newIDE/app/src/Profile/Subscription/SubscriptionDialog.js:203-217]()

## API Client Architecture

GDevelop's backend services are accessed through axios HTTP clients configured with base URLs from `ApiConfigs`. Each service has its own API module.

**API Client Configuration:**

```typescript
// Usage API
export const apiClient = axios.create({
  baseURL: GDevelopUsageApi.baseUrl,
});

// User API  
export const client = axios.create({
  baseURL: GDevelopUserApi.baseUrl,
});
```

**Key Service Modules:**

| Module | Base URL | Key Functions |
|--------|----------|---------------|
| `Usage.js` | `GDevelopUsageApi.baseUrl` | `getUserSubscription`, `getUserLimits`, `listSubscriptionPlans`, `redeemCode` |
| `User.js` | `GDevelopUserApi.baseUrl` | `getUserPublicProfile`, `getUserBadges`, `editUser`, `listRecommendations` |
| `Authentication.js` | `GDevelopUserApi.baseUrl` | `getUserProfile`, `updateEmail`, badge update methods |
| `Asset.js` | `GDevelopAssetApi.baseUrl` | `listReceivedAssetPacks`, `listReceivedAssetShortHeaders` |
| `Project.js` | Cloud storage base URL | `listUserCloudProjects` |
| `Shop.js` | `GDevelopShopApi.baseUrl` | `listUserPurchases` |

All service functions take `getAuthorizationHeader: () => Promise<string>` as their first parameter to authenticate requests.

Sources:
- [newIDE/app/src/Utils/GDevelopServices/Usage.js:263-265]()
- [newIDE/app/src/Utils/GDevelopServices/User.js:204-206]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:360-389]()
- [newIDE/app/src/Utils/GDevelopServices/ApiConfigs.js]()

## State Management and Error Handling

The `AuthenticatedUserProvider` manages all user-related state and coordinates fetching from multiple service APIs. It implements several state management patterns:

**Request Deduplication:**

```typescript
_cloudProjectListingDeduplicator = new RequestDeduplicator<
  Array<CloudProjectWithUserAccessInfo>
>(listUserCloudProjects);
```

The `RequestDeduplicator` ensures only one in-flight request exists for cloud projects, preventing redundant API calls when multiple components request the same data.

**Parallel Data Fetching:**

When `_fetchUserProfile` is called, it fetches multiple pieces of user data in parallel without blocking:

1. `getUserUsages` - Usage history
2. `getUserSubscription` - Subscription status
3. `getUserLimits` - Capabilities and quotas
4. `getUserEarningsBalance` - Credit earnings
5. `listUserCloudProjects` - Cloud projects (deduplicated)
6. `listReceivedAssetPacks` - Owned assets
7. `getUserBadges` - Achievement badges
8. `listNotifications` - User notifications

Each request updates the state independently, allowing the UI to render partial data as it arrives.

**Authentication State Synchronization:**

The `Authentication` class uses Firebase's `onAuthStateChanged` to detect login/logout events:

```typescript
onAuthStateChanged(this.auth, user => {
  if (user) {
    this._onUserUpdateCallbacks.forEach(cb => cb());
  } else {
    this._onUserLogoutCallbacks.forEach(cb => cb());
  }
});
```

This ensures the user state stays synchronized with Firebase authentication state.

Sources:
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:146-152]()
- [newIDE/app/src/Profile/AuthenticatedUserProvider.js:351-680]()
- [newIDE/app/src/Utils/GDevelopServices/Authentication.js:143-159]()
- [newIDE/app/src/Utils/RequestDeduplicator.js]()

## Summary

GDevelop's Services and Authentication system provides a comprehensive framework for managing user identity, subscriptions, and access to various assets and features. The system integrates Firebase Authentication with custom backend services to deliver a seamless user experience while maintaining robust security and access controls.

This architecture enables GDevelop to offer tiered subscription plans, a credits system, an asset store, and other online services that enhance the game development experience for users at different levels, from hobbyists to professional teams.

---

