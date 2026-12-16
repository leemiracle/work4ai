<!-- source: DeepWiki mcp.deepwiki.com · repo dailydotdev/daily · page 5 Visual Assets & Branding · fetched 2026-11-19 -->

# Visual Assets & Branding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/App Icon - White.png](assets/App Icon - White.png)
- [assets/cover.png](assets/cover.png)
- [assets/github repo banner with browser.png](assets/github repo banner with browser.png)
- [assets/github repo star graphic.png](assets/github repo star graphic.png)
- [assets/github-repo-logo.gif](assets/github-repo-logo.gif)

</details>



This document provides a comprehensive guide to the visual assets and branding elements used throughout the daily.dev platform. It covers the organization, usage, and implementation of logos, icons, colors, and other visual elements that constitute the daily.dev brand identity.

## Purpose and Scope

The purpose of this document is to:
- Describe the organization of visual assets within the repository
- Outline the available brand assets and their proper usage
- Provide guidance on implementing the visual identity in new features
- Ensure consistency across all daily.dev platforms and interfaces

## Brand Asset Organization

### Asset Storage Structure

```mermaid
flowchart TD
    subgraph "Repository Structure"
        assets["assets/"]
        public["public/"]
        components["UI Components"]
    end

    assets --> logos["Logos & Brand Graphics"]
    assets --> promotional["Promotional Images"]
    assets --> social["Social Media Assets"]
    
    public --> icons["Icons"]
    public --> favicon["Favicons"]
    
    components --> brandComponents["Branded Components"]
    
    logos --> cover["cover.png"]
    logos --> repoAssets["GitHub Repository Assets"]
    
    repoAssets --> starGraphic["github repo star graphic.png"]
    repoAssets --> bannerBrowser["github repo banner with browser.png"]
```

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Core Brand Assets

Daily.dev's visual identity consists of several key elements that should be used consistently across all platforms and materials.

### Primary Brand Assets

```mermaid
flowchart TD
    brandIdentity["Brand Identity"]
    
    brandIdentity --> logo["Logo"]
    brandIdentity --> colors["Color Palette"]
    brandIdentity --> typography["Typography"]
    brandIdentity --> iconography["Iconography"]
    
    logo --> primaryLogo["Primary Logo"]
    logo --> appIcon["App Icon"]
    logo --> monochrome["Monochrome Variants"]
    
    colors --> primary["Primary Colors"]
    colors --> secondary["Secondary Colors"]
    colors --> functional["Functional Colors"]
    
    typography --> headings["Heading Typography"]
    typography --> body["Body Typography"]
    typography --> code["Code Typography"]
    
    iconography --> uiIcons["UI Icons"]
    iconography --> actionIcons["Action Icons"]
    iconography --> categoryIcons["Category Icons"]
```

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Promotional Materials

The repository contains several assets used for promotion across different platforms, including GitHub, social media, and marketing materials.

### GitHub Repository Graphics

The main repository includes visual assets specifically designed for GitHub:

1. **Repository Banner** - A wide banner displayed at the top of the repository page, showing the daily.dev interface inside a browser window.
2. **Star Graphic** - An image encouraging users to star the repository.
3. **Cover Image** - A general brand cover image used across various platforms.

| Asset | Purpose | Dimensions | Usage |
|-------|---------|------------|-------|
| github repo banner with browser.png | Repository header | 1600 × 600px | GitHub repository page |
| github repo star graphic.png | Encourage repository stars | 960 × 500px | GitHub README |
| cover.png | General branding | 1200 × 630px | Various marketing materials |

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Asset Usage in Platform Interfaces

The daily.dev platform encompasses multiple interfaces, each implementing the brand assets in a consistent but platform-appropriate manner.

```mermaid
flowchart TD
    brandAssets["Brand Assets"]
    
    brandAssets --> multiplatform["Multi-Platform Interfaces"]
    
    multiplatform --> chromeExt["Chrome Extension"]
    multiplatform --> edgeExt["Edge Extension"]
    multiplatform --> pwa["Progressive Web App"]
    multiplatform --> webApp["Web Application"]
    
    chromeExt --> extIcons["Extension Icons"]
    chromeExt --> extUI["Extension UI"]
    
    edgeExt --> edgeIcons["Edge Icons"]
    edgeExt --> edgeUI["Edge UI"]
    
    pwa --> pwaIcons["PWA Icons"]
    pwa --> pwaUI["PWA UI"]
    pwa --> splash["Splash Screens"]
    
    webApp --> webUI["Web UI"]
    webApp --> socialPreview["Social Preview Images"]
    webApp --> metaImages["Meta Images"]
```

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Asset Implementation in Codebase

Visual assets are integrated into the codebase through various components and styling systems. Understanding these pathways helps maintain brand consistency when developing new features.

```mermaid
flowchart LR
    assetFiles["Asset Files"]
    
    assetFiles --> components["UI Components"]
    assetFiles --> styling["Styling System"]
    
    components --> logoComponent["Logo Component"]
    components --> iconComponents["Icon Components"]
    components --> cardComponents["Card Components"]
    
    styling --> themeSystem["Theme System"]
    styling --> colorVariables["Color Variables"]
    styling --> typographyRules["Typography Rules"]
    
    themeSystem --> lightTheme["Light Theme"]
    themeSystem --> darkTheme["Dark Theme"]
    themeSystem --> systemTheme["System Theme"]
```

## Brand Guidelines

When working with daily.dev visual assets, follow these key guidelines:

1. **Do not modify** the logo or app icon in any way (stretching, changing colors, etc.)
2. **Maintain spacing** - Leave adequate clear space around logos and icons
3. **Use the correct variant** for different backgrounds (light vs. dark)
4. **Follow the color palette** when creating new UI elements
5. **Respect typography rules** defined in the styling system
6. **Keep aspect ratios** when scaling images

## Social Media Integration

Daily.dev's branding extends to various social media platforms. The repository contains assets optimized for sharing content across these channels.

```mermaid
flowchart TD
    socialAssets["Social Media Assets"]
    
    socialAssets --> platforms["Platforms"]
    socialAssets --> shareCards["Share Cards"]
    
    platforms --> twitter["Twitter/X"]
    platforms --> linkedin["LinkedIn"]
    platforms --> facebook["Facebook"]
    platforms --> reddit["Reddit"]
    platforms --> telegram["Telegram"]
    
    shareCards --> articleCards["Article Cards"]
    shareCards --> profileCards["Profile Cards"]
    shareCards --> devCard["DevCard"]
    
    devCard --> githubAction["DevCard GitHub Action"]
```

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

## Contributing New Assets

When contributing new visual assets to the daily.dev repository, follow these steps:

1. **Optimize images** to minimize file size while maintaining quality
2. **Place assets** in the appropriate directory structure
3. **Follow naming conventions** established in the repository
4. **Update documentation** if adding new asset categories
5. **Ensure compatibility** with both light and dark themes when applicable

## How to Request New Assets

If you need new visual assets for your feature or component:

1. Create an issue with the "Design Request" label
2. Describe the purpose and requirements of the asset
3. Specify dimensions, formats, and any other relevant details
4. Add context about where and how the asset will be used

## Future Branding Evolution

The visual identity of daily.dev will evolve over time. Major branding updates will be communicated through:

1. Repository-wide announcements
2. Documentation updates
3. Deprecation notices for old assets

## Related Resources

For more information about implementing the UI components that utilize these visual assets, see the Frontend Applications wiki page [Repository Structure](#2.1).

Sources: assets/github repo star graphic.png, assets/github repo banner with browser.png, assets/cover.png

---

