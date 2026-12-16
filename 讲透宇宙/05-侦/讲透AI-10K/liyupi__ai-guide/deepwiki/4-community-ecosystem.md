<!-- source: DeepWiki mcp.deepwiki.com · repo liyupi/ai-guide · page 4 Community Ecosystem · fetched 2026-11-19 -->

# Community Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/extraSideBar.ts](.vuepress/extraSideBar.ts)
- [.vuepress/footer.ts](.vuepress/footer.ts)
- [.vuepress/theme/components/Page.vue](.vuepress/theme/components/Page.vue)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-CODE](LICENSE-CODE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the multi-channel community engagement strategy embedded in the `ai-guide` platform. The system implements a sophisticated conversion funnel that transforms free content consumers into engaged community members and paying customers through strategic touchpoints in the user interface and external platforms.

This page covers the overall community architecture and engagement strategy. For details about specific engagement mechanisms, see [Engagement Channels](#4.1). For analytics and external service integrations, see [External Integrations](#4.2). For the broader technical architecture that supports these features, see [Technical Architecture](#3).

Sources: [README.md:13-22](), [.vuepress/extraSideBar.ts:1-43](), [.vuepress/footer.ts:1-32]()

## Community Engagement Architecture

The community ecosystem operates as a **lead generation and monetization funnel** with four distinct layers. Each layer provides value while creating pathways to deeper engagement with the author's personal brand ecosystem centered around "程序员鱼皮" (Programmer Yupi).

### System Overview

```mermaid
---
title: "Community Engagement Architecture"
---
graph TB
    subgraph Layer1["Layer 1: Free Value Delivery"]
        FREE_CONTENT["ai.codefather.cn"]
        GITHUB_REPO["liyupi/ai-guide"]
    end
    
    subgraph Layer2["Layer 2: Engagement Widgets"]
        EXTRA_SIDEBAR[".vuepress/extraSideBar.ts"]
        WIDGET_NAV["编程导航<br/>/qrcode-codefather.png"]
        WIDGET_GROUP["交流群<br/>/qrcode-codenavhelper.png"]
        WIDGET_RESOURCE["下资料<br/>/qrcode-mpcoder_yupi.jpg"]
        WIDGET_SUPPORT["支持我<br/>/qrcode-thumb.jpg"]
    end
    
    subgraph Layer3["Layer 3: Service Portfolio"]
        FOOTER_CONFIG[".vuepress/footer.ts"]
        SERVICE_AUTHOR["站长 - 程序员鱼皮"]
        SERVICE_COMPANY["鱼鸢网络"]
        SERVICE_RESUME["老鱼简历"]
        SERVICE_INTERVIEW["面试鸭"]
        SERVICE_CIRCLE["编程学习圈"]
    end
    
    subgraph Layer4["Layer 4: External Platforms"]
        BILIBILI["Bilibili<br/>space.bilibili.com/12890453"]
        WECHAT["公众号: 程序员鱼皮"]
        AI_COMMUNITY["AI 知识库导航<br/>ai.codefather.cn"]
    end
    
    FREE_CONTENT --> EXTRA_SIDEBAR
    EXTRA_SIDEBAR --> WIDGET_NAV
    EXTRA_SIDEBAR --> WIDGET_GROUP
    EXTRA_SIDEBAR --> WIDGET_RESOURCE
    EXTRA_SIDEBAR --> WIDGET_SUPPORT
    
    FREE_CONTENT --> FOOTER_CONFIG
    FOOTER_CONFIG --> SERVICE_AUTHOR
    FOOTER_CONFIG --> SERVICE_COMPANY
    FOOTER_CONFIG --> SERVICE_RESUME
    FOOTER_CONFIG --> SERVICE_INTERVIEW
    FOOTER_CONFIG --> SERVICE_CIRCLE
    
    WIDGET_NAV --> AI_COMMUNITY
    WIDGET_GROUP --> WECHAT
    WIDGET_RESOURCE --> WECHAT
    
    SERVICE_AUTHOR --> BILIBILI
```

Sources: [README.md:13-22](), [.vuepress/extraSideBar.ts:1-43](), [.vuepress/footer.ts:1-32]()

## Configuration Implementation

### Extra Sidebar Widget Definitions

The `.vuepress/extraSideBar.ts` configuration file defines persistent engagement widgets that appear in the right sidebar of every page. Each widget implements a popup mechanism using QR codes stored in the `/qrcode-*.png` or `/qrcode-*.jpg` format [.vuepress/extraSideBar.ts:4-43]().

```mermaid
---
title: "Widget Configuration Mapping"
---
graph LR
    subgraph ExtraSideBar_Config[".vuepress/extraSideBar.ts"]
        ARRAY["Array of Objects"]
    end
    
    subgraph Widget1["Widget 1: 编程导航"]
        W1_TITLE["title: 编程导航"]
        W1_ICON["icon: /icon/xingqiu.png"]
        W1_POPOVER_URL["popoverUrl: /qrcode-codefather.png"]
    end
    
    subgraph Widget2["Widget 2: 交流群"]
        W2_TITLE["title: 交流群"]
        W2_ICON["icon: /icon/weixin.png"]
        W2_POPOVER_URL["popoverUrl: /qrcode-codenavhelper.png"]
    end
    
    subgraph Widget3["Widget 3: 下资料"]
        W3_TITLE["title: 下资料"]
        W3_ICON["icon: /icon/xiazai.png"]
        W3_POPOVER_URL["popoverUrl: /qrcode-mpcoder_yupi.jpg"]
    end
    
    subgraph Widget4["Widget 4: 支持我"]
        W4_TITLE["title: 支持我"]
        W4_ICON["icon: /icon/dianzan.png"]
        W4_POPOVER_URL["popoverUrl: /qrcode-thumb.jpg"]
    end
    
    ARRAY --> Widget1
    ARRAY --> Widget2
    ARRAY --> Widget3
    ARRAY --> Widget4
```

Sources: [.vuepress/extraSideBar.ts:4-43]()

Each widget object contains properties such as `title`, `icon`, `popoverTitle`, `popoverUrl`, and `popoverDesc` [.vuepress/extraSideBar.ts:4-43](). For detailed documentation on widget structures, see [Engagement Channels](#4.1).

Sources: [.vuepress/extraSideBar.ts:4-43]()

### Footer Link Configuration

The `.vuepress/footer.ts` module exports an object containing `friendLinks` (an array of partner service links) and `copyright` information [.vuepress/footer.ts:4-32]().

The `friendLinks` array includes monetized or brand-related services such as **站长 - 程序员鱼皮**, **鱼鸢网络**, **老鱼简历**, **面试鸭**, and **编程学习圈** [.vuepress/footer.ts:5-27](). For detailed documentation on external links and integrations, see [External Integrations](#4.2).

Sources: [.vuepress/footer.ts:4-32]()

## Conversion Funnel Mechanics

### Multi-Step User Journey

The system implements a progressive engagement ladder:

1. **Acquisition**: User discovers free content via `ai.codefather.cn` or GitHub [README.md:13-14]().
2. **Engagement**: User interacts with the sidebar widgets [.vuepress/extraSideBar.ts:4-43]() or watches video tutorials on Bilibili [README.md:15-16]().
3. **Capture**: User scans QR codes to join WeChat groups or follow the public account for resources like the DeepSeek PDF [.vuepress/extraSideBar.ts:22-35]().
4. **Conversion**: User accesses paid services linked in the footer [.vuepress/footer.ts:5-27]().

Sources: [README.md:13-16](), [.vuepress/extraSideBar.ts:4-35](), [.vuepress/footer.ts:5-27]()

## Theme Integration

The engagement widgets are rendered through the custom VuePress theme's `Page.vue` component [.vuepress/theme/components/Page.vue:1-31](). While the configuration is centralized in `.vuepress/extraSideBar.ts`, the `Page.vue` component manages the layout, including the content area and the `toc-container-sidebar` for table of contents [.vuepress/theme/components/Page.vue:78-103]().

Sources: [.vuepress/theme/components/Page.vue:1-31](), [.vuepress/theme/components/Page.vue:78-103]()

---

