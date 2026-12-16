<!-- source: DeepWiki mcp.deepwiki.com · repo wong2/chatgpt-google-extension · page 7 Promotional Features · fetched 2026-11-19 -->

# Promotional Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/content-script/ChatGPTFeedback.tsx](src/content-script/ChatGPTFeedback.tsx)
- [src/content-script/Promotion.tsx](src/content-script/Promotion.tsx)
- [src/content-script/styles.scss](src/content-script/styles.scss)

</details>



This document describes the promotional features system within the ChatGPT for Google extension. The promotional features allow the extension to display targeted promotional content to users alongside ChatGPT responses in search results. This page covers the implementation, data structure, rendering, and analytics tracking of promotional content in the extension.

## Overview

The promotional features system provides a flexible framework for displaying promotional cards to users. These promotions typically appear below the ChatGPT response content and can include images, text, and clickable links. The system includes analytics tracking to monitor user engagement with promotional content.

```mermaid
graph TD
    subgraph "Promotional System Components"
        PromotionComponent["Promotion Component"]
        PromotionData["PromotionResponse Data"]
        AnalyticsModule["Analytics Module"]
        PromotionStyles["Promotion Styling"]
    end
    
    subgraph "Integration Points"
        ContentScript["Content Script"]
        ChatGPTCard["ChatGPT Card"]
    end
    
    ContentScript --> ChatGPTCard
    ChatGPTCard --> PromotionComponent
    PromotionData --> PromotionComponent
    PromotionComponent --> AnalyticsModule
    PromotionStyles --> PromotionComponent
```

Sources: [src/content-script/Promotion.tsx:1-55](), [src/content-script/styles.scss:26-33]()

## Promotion Component Architecture

The promotional feature is primarily implemented through the `Promotion` React component. This component receives promotion data and renders a styled card with the promotional content.

```mermaid
classDiagram
    class Promotion {
        +Props: data
        +capturePromotionClick()
        +render()
    }
    
    class PromotionResponse {
        +url: string
        +image?: {url: string, size?: number}
        +title?: string
        +text?: string
        +footer?: {text: string}
        +label?: {text: string, url: string}
    }
    
    Promotion --> PromotionResponse: uses
```

The `Promotion` component takes structured data and transforms it into a visual promotional card. When a user clicks on the promotion, the component captures this interaction through the analytics system.

Sources: [src/content-script/Promotion.tsx:1-55]()

## Data Structure and Visual Elements

The promotional content is determined by the `PromotionResponse` data structure, which allows for a flexible configuration of visual elements:

| Property | Type | Purpose |
|----------|------|---------|
| `url` | string | Target URL when the promotion is clicked |
| `image` | object (optional) | Promotional image with URL and size properties |
| `title` | string (optional) | Bold heading text for the promotion |
| `text` | string (optional) | Main descriptive text content |
| `footer` | object (optional) | Footer text, typically displayed with underline |
| `label` | object (optional) | Call-to-action button or label with its own URL |

The component conditionally renders each of these elements based on their presence in the data:

```mermaid
graph TD
    subgraph "Promotion Component Rendering"
        Promotion["Promotion Component"]
        PromotionLink["Outer Link Element"]
        
        subgraph "Conditional Elements"
            ImageElement["Image Element (if data.image exists)"]
            TitleElement["Title Element (if data.title exists)"]
            TextElement["Text Element (if data.text exists)"]
            FooterElement["Footer Element (if data.footer exists)"]
            LabelElement["Label Element (if data.label exists)"]
        end
        
        Promotion --> PromotionLink
        PromotionLink --> ImageElement
        PromotionLink --> TitleElement
        PromotionLink --> TextElement
        PromotionLink --> FooterElement
        PromotionLink --> LabelElement
    end
```

Sources: [src/content-script/Promotion.tsx:15-51]()

## Styling and Visual Presentation

The promotional content is styled to match the overall design of the ChatGPT card while clearly indicating its promotional nature. Key styling aspects include:

1. The entire promotion is wrapped in an anchor tag with class `gpt-promotion-link`
2. The promotion uses the `chat-gpt-card` styling for consistent visual appearance
3. The card has additional `gpt-promotion` class for promotion-specific styling
4. Images are rendered with specified dimensions
5. Title text is displayed in bold font
6. Footer text is displayed with underline and smaller text size
7. Label elements are styled as bordered buttons

The styles ensure that promotions maintain a consistent appearance with the rest of the extension's UI while being distinguishable as promotional content.

```mermaid
graph TD
    subgraph "Promotion Styling Hierarchy"
        GPTPromotionLink["gpt-promotion-link"]
        ChatGPTCard["chat-gpt-card"]
        FlexRow["flex flex-row gap-2 mt-5"]
        GPTPromotion["gpt-promotion"]
        
        GPTPromotionLink --> ChatGPTCard
        ChatGPTCard --> FlexRow
        ChatGPTCard --> GPTPromotion
        
        FlexColumn["flex flex-col justify-between"]
        FontBold["font-bold"]
        TextXS["text-xs underline"]
        
        FlexRow --> FlexColumn
        FlexColumn --> FontBold
        FlexColumn --> TextXS
    end
```

Sources: [src/content-script/styles.scss:26-33](), [src/content-script/Promotion.tsx:22-49]()

## Analytics Integration

The promotional feature includes analytics tracking to monitor user engagement. When a user clicks on a promotion, the system captures this interaction through the `captureEvent` function:

```mermaid
sequenceDiagram
    participant User
    participant Promotion as "Promotion Component"
    participant Analytics as "Analytics Module"
    
    User->>Promotion: Clicks promotion
    Promotion->>Analytics: captureEvent('click_promotion', {link: data.url})
    Note over Analytics: Tracks user interaction
```

The analytics tracking is implemented in the `capturePromotionClick` callback function, which is triggered when a user clicks on either the main promotional link or the label button.

Sources: [src/content-script/Promotion.tsx:10-12](), [src/content-script/Promotion.tsx:19](), [src/content-script/Promotion.tsx:43]()

## Rendering Flow

Here's how the promotional content gets rendered within the extension:

```mermaid
flowchart TD
    subgraph "Rendering Process"
        A["Extension receives PromotionResponse data"]
        B["Promotion component receives data as props"]
        C["Component renders conditional elements based on data"]
        D["CSS styles are applied for visual presentation"]
        E["Event handlers are attached for analytics"]
        F["Promotion displayed to user in the UI"]
    end
    
    A --> B --> C --> D --> E --> F
```

The promotional content typically appears below the ChatGPT response in the search results page, providing additional context or related services to the user.

Sources: [src/content-script/Promotion.tsx:1-55]()

## Key Implementation Details

The Promotion component is designed with several important features:

1. **Conditional Rendering**: Each element of the promotion (image, title, text, etc.) is conditionally rendered based on the data provided, allowing for flexible promotion configurations.

2. **Responsive Layout**: The component uses flexbox layout (`flex flex-row` and `flex flex-col`) to create a responsive design that adapts to different content sizes.

3. **Nested Links**: The implementation allows for both the entire promotion to be clickable (leading to `data.url`) and an optional separate label/button element (leading to `data.label.url`).

4. **Analytics on Multiple Elements**: The component attaches analytics tracking to both the main promotional link and the optional label button.

5. **Semantic Styling**: The promotion uses semantic class names (`gpt-promotion-link`, `gpt-promotion`) for clear styling targets and potential future styling changes.

Sources: [src/content-script/Promotion.tsx:15-51](), [src/content-script/styles.scss:26-33]()

## Usage in the Extension

The Promotion component fits into the broader extension architecture as an optional display element in the search results page. It's typically rendered after the ChatGPT response content, providing a way to suggest related tools, services, or content to users based on their search queries.

```mermaid
graph TD
    subgraph "Component Hierarchy"
        ContentScript["Content Script"]
        ChatGPTContainer["ChatGPT Container"]
        ChatGPTCard["ChatGPT Card"]
        ChatGPTQuery["ChatGPT Query Component"]
        ChatGPTAnswer["ChatGPT Answer"]
        PromotionComponent["Promotion Component"]
        FeedbackComponent["Feedback Component"]
        
        ContentScript --> ChatGPTContainer
        ChatGPTContainer --> ChatGPTCard
        ChatGPTCard --> ChatGPTQuery
        ChatGPTCard --> ChatGPTAnswer
        ChatGPTCard --> PromotionComponent
        ChatGPTCard --> FeedbackComponent
    end
```

The promotional system provides a non-intrusive way to display relevant content to users while maintaining the primary focus on the ChatGPT responses to search queries.

Sources: [src/content-script/Promotion.tsx:1-55](), [src/content-script/ChatGPTFeedback.tsx:1-84]()