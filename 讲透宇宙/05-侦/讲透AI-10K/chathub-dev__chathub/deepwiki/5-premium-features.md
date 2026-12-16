<!-- source: DeepWiki mcp.deepwiki.com · repo chathub-dev/chathub · page 5 Premium Features · fetched 2026-11-19 -->

# Premium Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Premium/Modal.tsx](src/app/components/Premium/Modal.tsx)
- [src/app/components/Premium/PriceSection.tsx](src/app/components/Premium/PriceSection.tsx)
- [src/app/components/Premium/Testimonials.tsx](src/app/components/Premium/Testimonials.tsx)
- [src/app/hooks/use-premium.ts](src/app/hooks/use-premium.ts)
- [src/app/hooks/use-purchase-info.ts](src/app/hooks/use-purchase-info.ts)
- [src/app/pages/PremiumPage.tsx](src/app/pages/PremiumPage.tsx)
- [src/app/utils/navigator.ts](src/app/utils/navigator.ts)
- [src/services/lemonsqueezy.ts](src/services/lemonsqueezy.ts)
- [src/services/premium.ts](src/services/premium.ts)

</details>



This document provides a detailed overview of the premium features system in ChatHub. It covers the architecture, license management, user interface components, and implementation details of the premium functionality. 

## Premium System Overview

ChatHub implements a premium licensing system that allows users to access enhanced features by purchasing a lifetime license. The premium system is integrated with Lemonsqueezy for license management and payment processing.

```mermaid
graph TD
    subgraph "Premium System Architecture"
        User["User"] --> PremiumUI["Premium UI"]
        PremiumUI --> PremiumPage["PremiumPage"]
        PremiumUI --> PremiumModal["Premium Modal"]
        
        PremiumPage & PremiumModal --> PremiumComponents["Premium Components"]
        PremiumComponents --> FeatureList["FeatureList"]
        PremiumComponents --> PriceSection["PriceSection"]
        PremiumComponents --> Testimonials["Testimonials"]
        
        PremiumPage & PremiumModal --> PremiumHooks["Premium Hooks"]
        PremiumHooks --> UsePremium["usePremium"]
        PremiumHooks --> UsePurchaseInfo["usePurchaseInfo"]
        
        UsePremium --> PremiumService["Premium Service"]
        UsePurchaseInfo --> ServerAPI["Server API"]
        
        PremiumService --> LemonsqueezyService["Lemonsqueezy Service"]
        PremiumService --> LocalStorage["localStorage"]
        
        LemonsqueezyService --> LemonsqueezyAPI["Lemonsqueezy API"]
    end
```

Sources:
- [src/app/pages/PremiumPage.tsx](src/app/pages/PremiumPage.tsx)
- [src/app/hooks/use-premium.ts](src/app/hooks/use-premium.ts)
- [src/app/components/Premium/Modal.tsx](src/app/components/Premium/Modal.tsx)
- [src/services/premium.ts](src/services/premium.ts)
- [src/services/lemonsqueezy.ts](src/services/lemonsqueezy.ts)

## License Management

The premium licensing system is built on top of Lemonsqueezy's API, which handles license activation, validation, and deactivation. The system identifies devices using browser and OS information to enable per-device license management.

```mermaid
sequenceDiagram
    participant User
    participant PremiumPage["PremiumPage"]
    participant PremiumService["Premium Service"]
    participant LemonsqueezyService["Lemonsqueezy Service"]
    participant LocalStorage["localStorage"]
    participant LemonsqueezyAPI["Lemonsqueezy API"]
    
    %% License Activation Flow
    User->>PremiumPage: Enter license key
    PremiumPage->>PremiumService: activatePremium(key)
    PremiumService->>LemonsqueezyService: activateLicense(key, instanceName)
    LemonsqueezyService->>LemonsqueezyAPI: POST /v1/licenses/activate
    LemonsqueezyAPI-->>LemonsqueezyService: Return instanceId
    LemonsqueezyService-->>PremiumService: Return instanceId
    PremiumService->>LocalStorage: Store premium activation data
    PremiumService-->>PremiumPage: Activation success
    PremiumPage-->>User: Reload page
    
    %% License Validation Flow
    User->>PremiumPage: Access premium feature
    PremiumPage->>PremiumService: validatePremium()
    PremiumService->>LocalStorage: Get activation data
    LocalStorage-->>PremiumService: Return activation data
    PremiumService->>LemonsqueezyService: validateLicense(key, instanceId)
    LemonsqueezyService->>LemonsqueezyAPI: POST /v1/licenses/validate
    LemonsqueezyAPI-->>LemonsqueezyService: Return validation result
    LemonsqueezyService-->>PremiumService: Return validation result
    PremiumService-->>PremiumPage: Return premium status
    
    %% License Deactivation Flow
    User->>PremiumPage: Deactivate license
    PremiumPage->>PremiumService: deactivatePremium()
    PremiumService->>LocalStorage: Get activation data
    LocalStorage-->>PremiumService: Return activation data
    PremiumService->>LemonsqueezyService: deactivateLicense(key, instanceId)
    LemonsqueezyService->>LemonsqueezyAPI: POST /v1/licenses/deactivate
    LemonsqueezyAPI-->>LemonsqueezyService: Success response
    LemonsqueezyService-->>PremiumService: Success response
    PremiumService->>LocalStorage: Remove activation data
    PremiumService-->>PremiumPage: Deactivation success
    PremiumPage-->>User: Reload page
```

Sources:
- [src/services/premium.ts:13-43](src/services/premium.ts:13-43)
- [src/services/lemonsqueezy.ts:4-35](src/services/lemonsqueezy.ts:4-35)
- [src/app/pages/PremiumPage.tsx:27-54](src/app/pages/PremiumPage.tsx:27-54)

### License Activation

The license activation process occurs when a user enters their license key in the Premium page. The activation workflow includes:

1. User enters license key into a prompt dialog
2. The `activatePremium` function is called with the key
3. The function calls the Lemonsqueezy service to activate the license
4. An instance name is generated from the user's OS and browser information
5. Upon successful activation, an instance ID is returned and stored in localStorage
6. The page reloads to apply premium features

The activation data stored in localStorage includes:
```typescript
interface PremiumActivation {
  licenseKey: string;
  instanceId: string;
}
```

Sources:
- [src/services/premium.ts:13-18](src/services/premium.ts:13-18)
- [src/app/utils/navigator.ts:3-51](src/app/utils/navigator.ts:3-51)
- [src/app/pages/PremiumPage.tsx:27-44](src/app/pages/PremiumPage.tsx:27-44)

### License Validation

License validation occurs whenever premium status needs to be checked. The validation flow:

1. The `usePremium` hook is used to get premium status
2. The hook uses SWR to fetch and cache validation results
3. The `validatePremium` function retrieves activation data from localStorage
4. If activation data exists, it validates the license with Lemonsqueezy
5. The validation result is returned to the calling component

Sources:
- [src/app/hooks/use-premium.ts:5-35](src/app/hooks/use-premium.ts:5-35)
- [src/services/premium.ts:20-26](src/services/premium.ts:20-26)

### License Deactivation

Users can deactivate their license on a device to use it elsewhere:

1. User clicks the Deactivate button in the Premium page
2. After confirmation, `deactivatePremium` is called
3. The function retrieves activation data from localStorage
4. It calls the Lemonsqueezy service to deactivate the license
5. Upon success, activation data is removed from localStorage
6. The page reloads to reflect the non-premium state

Sources:
- [src/services/premium.ts:28-35](src/services/premium.ts:28-35)
- [src/app/pages/PremiumPage.tsx:46-54](src/app/pages/PremiumPage.tsx:46-54)

## Premium User Interface Components

The premium features are presented to users through several key UI components:

### PremiumPage Component

The main interface for premium features is the `PremiumPage` component. It displays:

1. Premium status (activated or not)
2. Price information and discounts (if not activated)
3. Feature list
4. Buttons for buying, activating, or deactivating premium license
5. Link to manage orders and devices

The component uses the `usePremium` hook to determine if premium is activated and displays different UI elements accordingly.

Sources:
- [src/app/pages/PremiumPage.tsx:17-121](src/app/pages/PremiumPage.tsx:17-121)

### Premium Modal

The Premium Modal appears when users attempt to access premium features without an active license. It functions as a promotion mechanism to encourage premium purchases.

Key features:
1. Display of current pricing and discounts
2. List of premium features with the attempted feature highlighted
3. Buy button that links to the purchase page
4. Testimonials to build credibility

The modal is triggered by setting a value in the `showPremiumModalAtom` Jotai atom.

Sources:
- [src/app/components/Premium/Modal.tsx:16-66](src/app/components/Premium/Modal.tsx:16-66)

### Premium UI Components

Several specialized components make up the premium UI:

#### FeatureList

Displays the list of premium features, with optional highlighting for specific features.

#### PriceSection

Shows the current pricing information, including:
- Regular price ($49)
- Current discounted price
- Time-limited discounts with countdown timer
- Campaign banners for special promotions

The component dynamically displays pricing based on data from the `usePurchaseInfo` hook.

Sources:
- [src/app/components/Premium/PriceSection.tsx:9-89](src/app/components/Premium/PriceSection.tsx:9-89)
- [src/app/hooks/use-purchase-info.ts:5-21](src/app/hooks/use-purchase-info.ts:5-21)

#### Testimonials

Displays user testimonials to build trust in the premium offering.

Sources:
- [src/app/components/Premium/Testimonials.tsx:5-28](src/app/components/Premium/Testimonials.tsx:5-28)

## Premium Feature Implementation

The core of premium feature detection and validation is implemented through the `usePremium` hook:

```mermaid
graph TD
    subgraph "Premium Status Implementation"
        Components["Application Components"] --> UsePremium["usePremium Hook"]
        
        UsePremium --> SWR["SWR Cache"]
        UsePremium --> ValidatePremium["validatePremium()"]
        
        ValidatePremium --> GetActivation["getPremiumActivation()"]
        GetActivation --> LocalStorage["localStorage"]
        
        ValidatePremium --> LemonsqueezyValidate["LemonsqueezyService.validateLicense()"]
        LemonsqueezyValidate --> LemonsqueezyAPI["Lemonsqueezy API"]
        
        UsePremium --> PremiumState["Premium State Object"]
        PremiumState --> Activated["activated: boolean"]
        PremiumState --> IsLoading["isLoading: boolean"]
        PremiumState --> Error["error: string | undefined"]
    end
```

The `usePremium` hook:
1. Uses SWR to fetch and cache premium validation status
2. Returns an object with:
   - `activated`: boolean indicating if premium is active
   - `isLoading`: boolean for loading state
   - `error`: any error message from validation

Components can use this hook to determine if premium features should be enabled or if the premium modal should be shown.

Sources:
- [src/app/hooks/use-premium.ts:5-35](src/app/hooks/use-premium.ts:5-35)
- [src/app/pages/PremiumPage.tsx:19](src/app/pages/PremiumPage.tsx:19)
- [src/app/components/Premium/Modal.tsx:19](src/app/components/Premium/Modal.tsx:19)

## Pricing and Promotions

The premium system supports various pricing models:

1. Regular pricing ($49 lifetime license)
2. Time-limited discounts with countdown timers
3. Campaign-based discounts with special codes

Discount information is fetched using the `usePurchaseInfo` hook, which returns:
- Regular price
- Discount price (if available)
- Discount code
- Campaign information

This enables dynamic pricing display and the application of discount codes when users click the purchase button.

Sources:
- [src/app/components/Premium/PriceSection.tsx:42-89](src/app/components/Premium/PriceSection.tsx:42-89)
- [src/app/hooks/use-purchase-info.ts:5-21](src/app/hooks/use-purchase-info.ts:5-21)

## Premium Feature Integration

The premium system is designed to be easily integrated with other components in the application. When a component needs to check premium status:

1. It imports and uses the `usePremium` hook
2. It checks the `activated` property to determine if premium is active
3. If premium is not active, it can trigger the premium modal by setting the `showPremiumModalAtom`

This creates a consistent pattern for premium feature checks throughout the application.

Sources:
- [src/app/hooks/use-premium.ts:5-35](src/app/hooks/use-premium.ts:5-35)
- [src/app/components/Premium/Modal.tsx:19-20](src/app/components/Premium/Modal.tsx:19-20)

---

