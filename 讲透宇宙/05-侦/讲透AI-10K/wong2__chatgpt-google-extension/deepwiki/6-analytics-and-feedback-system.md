<!-- source: DeepWiki mcp.deepwiki.com · repo wong2/chatgpt-google-extension · page 6 Analytics and Feedback System · fetched 2026-11-19 -->

# Analytics and Feedback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/analytics.ts](src/analytics.ts)
- [src/content-script/ChatGPTQuery.tsx](src/content-script/ChatGPTQuery.tsx)
- [src/content-script/utils.ts](src/content-script/utils.ts)

</details>



## Purpose and Scope

This document describes the analytics and feedback components in the ChatGPT for Google extension. The system provides mechanisms for tracking usage, collecting user feedback on responses, and encouraging users to rate the extension. These components work together to improve the user experience and help the developers understand how the extension is being used.

For information about user configuration options, see [User Configuration](#4).

## Analytics System

The analytics system is designed to track user interactions with the extension to provide insights into usage patterns.

### Event Capturing Architecture

The core of the analytics system is the `captureEvent` function defined in `src/analytics.ts`, which appears to be a placeholder for future implementation:

```mermaid
graph TD
    A["User Interaction"] --> B["captureEvent(event, properties)"]
    B --> C["TODO - Not yet implemented"]
    
    D["Extension Components"] -->|"Call"| B
    D -->|"Example"| E["ChatGPTQuery\nOn successful answer"]
```

Currently, this function is a stub with a TODO comment, indicating that the analytics implementation is planned but not yet completed.

Sources: [src/analytics.ts]()

### Current Implementation

Despite being incomplete, the `captureEvent` function is already used in the codebase:

- In the `ChatGPTQuery` component, when a successful answer is displayed, it captures a 'show_answer' event with contextual information:

```javascript
useEffect(() => {
  if (status === 'success') {
    captureEvent('show_answer', { host: location.host, language: navigator.language })
  }
}, [props.question, status])
```

This tracking occurs when the query status changes to 'success', indicating that an answer was successfully generated and displayed to the user.

```mermaid
graph TD
    A["ChatGPTQuery Component"] --> B["Answer Status = 'success'"]
    B --> C["captureEvent('show_answer',\n{\n  host: location.host,\n  language: navigator.language\n})"]
```

The captured event includes:
- Event name: 'show_answer'
- Properties:
  - `host`: The current website host (e.g., 'www.google.com')
  - `language`: The user's browser language setting

Sources: [src/content-script/ChatGPTQuery.tsx:70-74]()

## User Feedback System

The user feedback system allows users to provide opinions on the quality of ChatGPT responses.

### Implementation

The feedback system is implemented through the `ChatGPTFeedback` component, which is integrated into each ChatGPT response UI. This component receives three key props:

- `messageId`: Identifier for the specific message
- `conversationId`: Identifier for the conversation
- `answerText`: The text content of the answer

```mermaid
graph TD
    A["ChatGPTQuery Component"] --> B["Render ChatGPTFeedback"]
    B --> C["Props:\n- messageId\n- conversationId\n- answerText"]
    C --> D["User submits feedback"]
```

The component is rendered as part of the header for ChatGPT responses:

```jsx
<div className="gpt-header">
  <span className="font-bold">ChatGPT</span>
  <span className="cursor-pointer leading-[0]" onClick={openOptionsPage}>
    <GearIcon size={14} />
  </span>
  <ChatGPTFeedback
    messageId={answer.messageId}
    conversationId={answer.conversationId}
    answerText={answer.text}
  />
</div>
```

This UI likely provides thumbs up/down buttons or similar mechanisms for users to rate the quality of responses.

Sources: [src/content-script/ChatGPTQuery.tsx:80-93]()

## Rating Tip System

The extension includes a mechanism to encourage users to rate the extension in the Chrome Web Store after they've used it a few times.

### Implementation

The rating tip system is implemented through the `shouldShowRatingTip` function in `src/content-script/utils.ts`. This function determines whether to show a rating prompt based on how many times the user has used the extension:

```javascript
export async function shouldShowRatingTip() {
  const { ratingTipShowTimes = 0 } = await Browser.storage.local.get('ratingTipShowTimes')
  if (ratingTipShowTimes >= 5) {
    return false
  }
  await Browser.storage.local.set({ ratingTipShowTimes: ratingTipShowTimes + 1 })
  return ratingTipShowTimes >= 2
}
```

The function:
1. Retrieves the current count from local storage (`ratingTipShowTimes`)
2. If the count is 5 or more, it returns `false` (don't show the tip)
3. Increments the counter for future checks
4. Returns `true` if the counter is 2 or more (i.e., show the tip on the 3rd, 4th, and 5th uses)

```mermaid
flowchart TD
    A["ChatGPTQuery Component"] -->|"Check if rating tip should show"| B["shouldShowRatingTip()"]
    B -->|"Get counter from storage"| C["Browser.storage.local.get('ratingTipShowTimes')"]
    C -->|"Counter ≥ 5"| D["Return false (Don't show)"]
    C -->|"Counter < 5"| E["Increment counter"]
    E -->|"Counter ≥ 2"| F["Return true (Show tip)"]
    E -->|"Counter < 2"| G["Return false (Don't show)"]
```

Sources: [src/content-script/utils.ts:27-34]()

### User Experience

In the `ChatGPTQuery` component, the rating tip display logic is implemented:

```javascript
useEffect(() => {
  shouldShowRatingTip().then((show) => setShowTip(show))
}, [])
```

When `shouldShowRatingTip()` returns `true` (between the 3rd and 5th usage), and the answer has completed loading, a prompt is displayed below the ChatGPT response:

```jsx
{done && showTip && (
  <p className="italic mt-2">
    Enjoy this extension? Give us a 5-star rating at{' '}
    <a
      href="https://chatgpt4google.com/chrome?utm_source=rating_tip"
      target="_blank"
      rel="noreferrer"
    >
      Chrome Web Store
    </a>
  </p>
)}
```

This encourages satisfied users to provide positive ratings, which can improve the extension's visibility and adoption.

```mermaid
graph TD
    A["Answer finished loading (done=true)"] --> B{"showTip?"}
    B -->|"Yes (3rd-5th use)"| C["Display rating prompt"]
    B -->|"No (1st-2nd or 6th+ use)"| D["No rating prompt shown"]
    C -->|"User clicks link"| E["Navigate to Chrome Web Store\nwith UTM tracking parameter"]
```

Note that the link to the Chrome Web Store includes a UTM tracking parameter (`utm_source=rating_tip`), which allows the developers to track how many users navigate to the store from this rating prompt.

Sources: [src/content-script/ChatGPTQuery.tsx:66-68](), [src/content-script/ChatGPTQuery.tsx:97-108]()

## Data Storage

The rating tip system uses browser storage to maintain state between sessions:

```mermaid
graph TD
    A["shouldShowRatingTip()"] -->|"Read"| B["Browser.storage.local"]
    B -->|"Get"| C["ratingTipShowTimes"]
    A -->|"Write"| B
    B -->|"Set"| D["ratingTipShowTimes + 1"]
```

This ensures that the rating prompt is shown only during the specified usage count range (3rd to 5th use), even if the user closes and reopens the browser between uses.

Sources: [src/content-script/utils.ts:27-34]()

## Integration with Content Script and UI

The following diagram shows how the analytics and feedback systems are integrated with the content script and UI components:

```mermaid
graph TD
    A["User visits search page"] --> B["Content script injects"]
    B --> C["ChatGPTQuery component renders"]
    C -->|"Query succeeds"| D["Answer displayed"]
    D --> E["Analytics: captureEvent('show_answer')"]
    D --> F["ChatGPTFeedback component rendered"]
    D -->|"Answer finished loading"| G{"shouldShowRatingTip()"}
    G -->|"true"| H["Display rating prompt"]
    G -->|"false"| I["No rating prompt"]
    F -->|"User submits feedback"| J["Feedback data sent"]
```

This diagram illustrates how the analytics and feedback systems are integrated into the user experience flow, capturing events and providing feedback mechanisms at the appropriate points in the interaction.

Sources: [src/content-script/ChatGPTQuery.tsx]()

## System Relationships

The following diagram shows the relationship between the analytics, feedback, and rating components:

```mermaid
graph TD
    subgraph "Analytics and Feedback System"
        A["captureEvent()"] -->|"Tracks"| B["User interactions"]
        C["ChatGPTFeedback"] -->|"Collects"| D["User opinions on answers"]
        E["shouldShowRatingTip()"] -->|"Controls"| F["Rating prompt display"]
    end
    
    subgraph "Integration Points"
        G["ChatGPTQuery Component"] -->|"Uses"| A
        G -->|"Renders"| C
        G -->|"Calls"| E
    end
    
    subgraph "Storage"
        H["Browser.storage.local"] -->|"Stores"| I["ratingTipShowTimes"]
    end
    
    E -->|"Reads/Writes"| H
```

This diagram shows how the three main components of the analytics and feedback system work together and integrate with the rest of the extension.

Sources: [src/analytics.ts](), [src/content-script/ChatGPTQuery.tsx](), [src/content-script/utils.ts]()

---

