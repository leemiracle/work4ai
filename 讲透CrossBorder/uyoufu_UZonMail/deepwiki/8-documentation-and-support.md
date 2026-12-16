<!-- source: DeepWiki mcp.deepwiki.com · repo uyoufu/UZonMail · page 8 Documentation and Support · fetched 2026-11-17 -->

# Documentation and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/docs/.vuepress/styles/index.scss](docs/docs/.vuepress/styles/index.scss)
- [docs/docs/.vuepress/styles/palette.scss](docs/docs/.vuepress/styles/palette.scss)
- [docs/docs/price.md](docs/docs/price.md)
- [docs/docs/sponsor.md](docs/docs/sponsor.md)
- [docs/docs/thanks-list.md](docs/docs/thanks-list.md)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [ui-src/src/router/types.ts](ui-src/src/router/types.ts)

</details>



This document covers the documentation system architecture, version management, pricing structure, and support channels for the UZonMail project. It provides technical details about the documentation build process, version differentiation, and community support mechanisms.

For information about the overall system architecture, see [System Architecture](#2). For details about build and deployment processes, see [Build and Deployment](#7).

## Documentation System Architecture

The UZonMail documentation system is built using VuePress 2.0 with the Hope theme, providing a modern, responsive documentation experience with advanced features.

### Documentation Build Pipeline

```mermaid
graph TB
    subgraph "Source Content"
        MarkdownFiles["Markdown Files<br/>docs/docs/**/*.md"]
        ConfigFiles["Configuration Files<br/>.vuepress/config.ts"]
        StyleFiles["Style Files<br/>.vuepress/styles/"]
        AssetFiles["Asset Files<br/>Images, QR Codes"]
    end
    
    subgraph "Build Process"
        VuePress["VuePress 2.0.0-rc.19<br/>Static Site Generator"]
        HopeTheme["vuepress-theme-hope<br/>2.0.0-rc.66"]
        ViteBundler["@vuepress/bundler-vite<br/>Asset Processing"]
        SassProcessor["sass-embedded<br/>Style Processing"]
    end
    
    subgraph "Generated Output"
        StaticSite["Static Website<br/>dist/ Directory"]
        SearchIndex["Search Index<br/>Client-side Search"]
        OptimizedAssets["Optimized Assets<br/>CSS, JS, Images"]
    end
    
    subgraph "Deployment"
        DevServer["Development Server<br/>vuepress dev"]
        ProductionBuild["Production Build<br/>vuepress build"]
        StaticHosting["Static Hosting<br/>CDN/Web Server"]
    end
    
    MarkdownFiles --> VuePress
    ConfigFiles --> VuePress
    StyleFiles --> SassProcessor
    AssetFiles --> ViteBundler
    
    VuePress --> HopeTheme
    HopeTheme --> ViteBundler
    SassProcessor --> ViteBundler
    
    ViteBundler --> StaticSite
    ViteBundler --> SearchIndex
    ViteBundler --> OptimizedAssets
    
    StaticSite --> DevServer
    StaticSite --> ProductionBuild
    ProductionBuild --> StaticHosting
```

**Sources:** [docs/package.json:1-21](), [docs/package-lock.json:1-50](), [docs/docs/.vuepress/styles/index.scss:1-108]()

### Documentation Structure and Features

The documentation system includes several key components and features:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Content Management** | Markdown-based content authoring | VuePress markdown processing |
| **Theme System** | Consistent visual design | Hope theme with custom styling |
| **Navigation** | Hierarchical content organization | Auto-generated sidebar and navbar |
| **Search** | Client-side content search | Built-in search indexing |
| **Internationalization** | Multi-language support | VuePress i18n capabilities |
| **Custom Styling** | Brand-specific appearance | SCSS customization files |

The documentation includes automatic heading numbering and custom styling for enhanced readability:

```mermaid
graph LR
    subgraph "Custom Styling Features"
        HeadingNumbers["Heading Numbering<br/>h2-h6 Auto-numbering"]
        HoverEffects["Hover Effects<br/>.hover-card Class"]
        FlexLayout["Flex Layout<br/>.row, .column Classes"]
        CustomColors["Custom Colors<br/>.text-primary"]
    end
    
    subgraph "SCSS Processing"
        IndexSCSS["index.scss<br/>Main Styles"]
        PaletteSCSS["palette.scss<br/>Color Variables"]
        SassEmbedded["sass-embedded<br/>SCSS Compiler"]
    end
    
    HeadingNumbers --> IndexSCSS
    HoverEffects --> IndexSCSS
    FlexLayout --> IndexSCSS
    CustomColors --> IndexSCSS
    
    IndexSCSS --> SassEmbedded
    PaletteSCSS --> SassEmbedded
    
    SassEmbedded --> ProductionCSS["Production CSS<br/>Compiled Styles"]
```

**Sources:** [docs/docs/.vuepress/styles/index.scss:60-108](), [docs/docs/.vuepress/styles/palette.scss:1-2]()

## Version Management and Pricing Structure

UZonMail operates on a three-tier version system with different feature sets and pricing models.

### Version Comparison Matrix

| Feature | Open Source | Professional | Enterprise |
|---------|-------------|-------------|------------|
| **Core Email Features** | | | |
| Outbox Management | ✅ | ✅ | ✅ |
| Inbox Management | ✅ | ✅ | ✅ |
| Custom Templates | ✅ | ✅ | ✅ |
| Variable Support | ✅ | ✅ | ✅ |
| Dynamic Proxy | ✅ | ✅ | ✅ |
| File Attachments | ✅ | ✅ | ✅ |
| **Professional Features** | | | |
| API Dynamic Proxy | ❌ | ✅ | ✅ |
| Advanced JavaScript Variables | ❌ | ✅ | ✅ |
| **Enterprise Features** | | | |
| Multi-user Support | ❌ | ❌ | ✅ |
| Permission Management | ❌ | ❌ | ✅ |
| Unsubscribe Management | ❌ | ❌ | ✅ |
| Read Statistics | ❌ | ❌ | ✅ |
| TikTok Email Crawler | ❌ | ❌ | ✅ |
| API Integration | ❌ | ❌ | ✅ |

### Pricing Structure

```mermaid
graph TB
    subgraph "Version Tiers"
        OpenSource["Open Source Version<br/>开源版<br/>Free"]
        Professional["Professional Version<br/>专业版<br/>¥99/year or ¥299/lifetime"]
        Enterprise["Enterprise Version<br/>企业版<br/>¥999/year or ¥2999/lifetime"]
    end
    
    subgraph "Deployment Requirements"
        SelfHosted["Self-hosted<br/>All Versions"]
        DomainProxy["Domain Proxy<br/>Enterprise Features"]
        ServerDeployment["Server Deployment<br/>Enterprise Required"]
    end
    
    OpenSource --> SelfHosted
    Professional --> SelfHosted
    Enterprise --> SelfHosted
    Enterprise --> DomainProxy
    Enterprise --> ServerDeployment
```

**Sources:** [docs/docs/price.md:1-41]()

## Support Channels and Community

The UZonMail project maintains several support channels and community engagement mechanisms.

### Community Support Structure

```mermaid
graph TB
    subgraph "Official Support"
        Documentation["Documentation Site<br/>VuePress-powered"]
        QQGroup["QQ Group<br/>Community Chat"]
        GitHub["GitHub Repository<br/>Issue Tracking"]
    end
    
    subgraph "Community Management"
        Moderators["QQ Group Moderators<br/>Sea, 来了来了, Me"]
        Contributors["Contributors<br/>Code & Documentation"]
        Sponsors["Sponsors<br/>Financial Support"]
    end
    
    subgraph "Support Channels"
        TechnicalSupport["Technical Support<br/>GitHub Issues"]
        UserSupport["User Support<br/>QQ Group Chat"]
        FeatureRequests["Feature Requests<br/>GitHub Discussions"]
    end
    
    Documentation --> TechnicalSupport
    QQGroup --> UserSupport
    QQGroup --> Moderators
    GitHub --> TechnicalSupport
    GitHub --> FeatureRequests
    
    Contributors --> GitHub
    Sponsors --> UserSupport
    Moderators --> UserSupport
```

**Sources:** [docs/docs/thanks-list.md:1-37]()

### Sponsorship and Financial Support

The project accepts financial support through multiple payment channels:

| Payment Method | QR Code | Purpose |
|---------------|---------|---------|
| **Alipay Red Envelope** | Available | User acquisition incentive |
| **Alipay Direct** | Available | Direct sponsorship |
| **WeChat Pay** | Available | Direct sponsorship |

### Contributor Recognition System

```mermaid
graph LR
    subgraph "Recognition Categories"
        Sponsors["Financial Sponsors<br/>致谢名单"]
        Moderators["Community Moderators<br/>QQ Group Management"]
        Contributors["Code Contributors<br/>GitHub Contributions"]
    end
    
    subgraph "Recognition Methods"
        ThanksList["Thanks List<br/>docs/thanks-list.md"]
        Documentation["Documentation Credits<br/>Contributor Mentions"]
        CommunityStatus["Community Status<br/>Special Privileges"]
    end
    
    Sponsors --> ThanksList
    Moderators --> ThanksList
    Contributors --> Documentation
    Moderators --> CommunityStatus
```

The current sponsor list includes individuals and organizations who have provided financial support, with recognition in the official documentation.

**Sources:** [docs/docs/sponsor.md:1-31](), [docs/docs/thanks-list.md:9-37]()

## Documentation Build and Deployment

### Build System Configuration

The documentation system uses a modern JavaScript build pipeline with specific version dependencies:

```mermaid
graph TB
    subgraph "Build Dependencies"
        VuePress["vuepress<br/>2.0.0-rc.19"]
        ViteBundler["@vuepress/bundler-vite<br/>2.0.0-rc.19"]
        HopeTheme["vuepress-theme-hope<br/>2.0.0-rc.66"]
        SassEmbedded["sass-embedded<br/>^1.83.0"]
        Vue["vue<br/>^3.5.13"]
    end
    
    subgraph "Build Scripts"
        DevScript["docs:dev<br/>Development Server"]
        BuildScript["docs:build<br/>Production Build"]
        CleanScript["docs:clean-dev<br/>Clean Cache"]
        UpdateScript["docs:update-package<br/>Update Dependencies"]
    end
    
    subgraph "Output Structure"
        TempFiles[".vuepress/.temp/<br/>Temporary Files"]
        CacheFiles[".vuepress/.cache/<br/>Build Cache"]
        DistFiles[".vuepress/dist/<br/>Production Output"]
    end
    
    VuePress --> DevScript
    ViteBundler --> BuildScript
    HopeTheme --> DevScript
    SassEmbedded --> BuildScript
    Vue --> DevScript
    
    DevScript --> TempFiles
    BuildScript --> DistFiles
    CleanScript --> CacheFiles
```

### Development Workflow

The documentation follows a structured development and deployment workflow:

1. **Local Development**: Use `npm run docs:dev` for live preview
2. **Clean Development**: Use `npm run docs:clean-dev` to clear cache
3. **Production Build**: Use `npm run docs:build` for static site generation
4. **Dependency Updates**: Use `npm run docs:update-package` for maintenance

**Sources:** [docs/package.json:7-11](), [docs/.gitignore:1-7]()

## Getting Help and Contributing

### For Users Seeking Support

1. **Documentation**: Start with the official documentation for comprehensive guides
2. **QQ Group**: Join the community QQ group for real-time user support
3. **GitHub Issues**: Report bugs or technical issues on the GitHub repository

### For Contributors

1. **Code Contributions**: Submit pull requests via GitHub
2. **Documentation**: Improve documentation by editing markdown files
3. **Community Support**: Help other users in the QQ group
4. **Financial Support**: Contribute via Alipay or WeChat Pay

### Version-Specific Support

- **Open Source**: Community support via QQ group and GitHub
- **Professional**: Enhanced documentation and priority community support
- **Enterprise**: Requires server deployment expertise and domain configuration

The documentation system provides a scalable foundation for supporting UZonMail's growing user base while maintaining clear version differentiation and community engagement.