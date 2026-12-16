<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 11 Avatar & Mascot System · fetched 2026-11-19 -->

# Avatar & Mascot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/bot-avatar.test.ts](server/bot-avatar.test.ts)
- [server/bot-profile.test.ts](server/bot-profile.test.ts)
- [server/bot-profile.ts](server/bot-profile.ts)
- [shared/bot-avatar.ts](shared/bot-avatar.ts)
- [src/components/Avatar.test.ts](src/components/Avatar.test.ts)
- [src/components/Avatar.tsx](src/components/Avatar.tsx)
- [src/components/BotProfileAvatarCard.test.ts](src/components/BotProfileAvatarCard.test.ts)
- [src/components/BotProfileAvatarCard.tsx](src/components/BotProfileAvatarCard.tsx)
- [src/lib/mascot.test.ts](src/lib/mascot.test.ts)
- [src/lib/mascot.ts](src/lib/mascot.ts)

</details>



The **SupaMaus** identity system provides each AI agent in OpenMausBot with a visual personality through the mascot geometry catalog, dynamic facial expressions, customizable color palettes, application skins, and cross-platform avatar rendering across web, iOS, and Android.

This is a parent page providing a high-level overview of the avatar and mascot subsystems. For detailed technical information, see the child pages:
- [Web Avatars & Mascot Geometry](#11.1) — covers `src/components/Avatar.tsx`, `BotProfileAvatarCard`, `mascot.ts`, mascot bodies, cursor avatars, and provider marks.
- [Mobile Avatar Rendering](#11.2) — covers iOS and Android avatar rendering implementations maintaining parity with the web mascot catalog.

---

## 11.1 Web Avatars & Mascot Geometry

The web frontend renders the SupaMaus mascot via `MausAvatar` [src/components/Avatar.tsx:101-122]() and `CursorAvatar` [src/components/Avatar.tsx:190-203](), incorporating multi-stop body gradients [src/components/Avatar.tsx:61-65]() and configurable states [src/lib/mascot.ts:9-11](). It supports interchangeable body silhouettes (`mascot-bodies.ts`) and profile cropping options [shared/bot-avatar.ts:17-19]().

For deep technical details, implementation specifics, and geometry catalog files, see [Web Avatars & Mascot Geometry](#11.1).

Sources:
- [src/components/Avatar.tsx:101-203]()
- [src/lib/mascot.ts:9-11]()
- [shared/bot-avatar.ts:17-19]()

---

## 11.2 Mobile Avatar Rendering

To maintain cross-platform parity with the web mascot catalog, the iOS and Android companion apps implement dedicated avatar rendering pipelines. These include SwiftUI components on iOS (`MausAvatar.swift`, `BotAvatarRendering`, `MausSilhouette`) and Kotlin/Compose image stores on Android (`AvatarImageStore`).

For platform-specific rendering details, see [Mobile Avatar Rendering](#11.2).

Sources:
- [src/components/Avatar.tsx:101-203]()
- [src/lib/mascot.ts:9-11]()

---

## The Palette & Expression Logic

Each bot is assigned a `MausColor` from a defined palette [src/lib/mascot.ts:51-64]() and a `MausState` derived dynamically via `stateForBot()` [src/lib/mascot.ts:153-196]() or manual overrides. Bot profile patches and avatar crop framing validation are governed by shared schemas [server/bot-profile.ts:37-77]() and [shared/bot-avatar.ts:54-59]().

| Color Name | Hex Value | Application |
| :--- | :--- | :--- |
| `green` | `#009957` | Default mascot color [src/lib/mascot.ts:52-52]() |
| `blue` | `#377FE6` | Secondary / System bots [src/lib/mascot.ts:53-53]() |
| `red` | `#D94B52` | Alert / Danger context [src/lib/mascot.ts:54-54]() |
| `orange` | `#E78531` | Warning / Attention [src/lib/mascot.ts:55-55]() |
| `purple` | `#8057C8` | Creative / Design [src/lib/mascot.ts:56-56]() |
| `chrome` | `#B3BAC4` | Polished steel finish [src/lib/mascot.ts:64-64]() |

Sources:
- [src/lib/mascot.ts:51-64]()
- [src/lib/mascot.ts:153-196]()
- [server/bot-profile.ts:37-77]()
- [shared/bot-avatar.ts:54-59]()

---

## Implementation Diagrams

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Mascot Identity and Color Palette"]
        NL2["Bot Profile Cropping and Framing"]
        NL3["Dynamic State Derivation"]
    end

    subgraph "CodeEntitySpace"
        CE1["MAUS_COLORS in src/lib/mascot.ts"]
        CE2["botAvatarCropSchema in shared/bot-avatar.ts"]
        CE3["stateForBot in src/lib/mascot.ts"]
        CE4["BotProfileAvatarCard in src/components/BotProfileAvatarCard.tsx"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE4
    NL3 --> CE3
```

Sources:
- [src/lib/mascot.ts:51-64]()
- [src/lib/mascot.ts:153-196]()
- [shared/bot-avatar.ts:17-19]()
- [src/components/BotProfileAvatarCard.tsx:23-33]()

### Avatar Subsystem Architecture Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLA["Avatar Rendering Pipeline"]
        NLB["Profile Validation & Parsing"]
    end

    subgraph "CodeEntitySpace"
        CEA["MausAvatarComponent in src/components/Avatar.tsx"]
        CEB["profilePatchSchema in server/bot-profile.ts"]
        CEC["botAvatarProfile in shared/bot-avatar.ts"]
    end

    NLA --> CEA
    NLB --> CEB
    NLB --> CEC
```

Sources:
- [src/components/Avatar.tsx:101-123]()
- [server/bot-profile.ts:37-77]()
- [shared/bot-avatar.ts:79-86]()

---

