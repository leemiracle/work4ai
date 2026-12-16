<!-- source: DeepWiki mcp.deepwiki.com · repo bobeff/open-source-games · page 6 Open Source Game Discovery Resources · fetched 2026-11-12 -->

# Open Source Game Discovery Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document describes the external resources linked in the bobeff/open-source-games repository that provide additional options for discovering open-source games. These resources complement the main repository's direct listing of games and offer specialized collections, alternative categorization methods, or additional details about open-source game projects.

For information about the genre-based categorization used in the repository itself, see [Game Categories Overview](#2).

## Purpose of External Resources

The bobeff/open-source-games repository serves as a curated index of open-source games and game remakes, organized primarily by genre. However, the open-source game ecosystem is vast and constantly evolving. The "Other lists" section in the repository points to specialized external resources that provide complementary discovery options, alternative organizational structures, or more specific focuses.

```mermaid
flowchart TD
    subgraph "bobeff/open-source-games"
        main["Main Repository"]
        direct["Direct Game Listings by Genre"]
        other["Other Lists Section"]
    end
    
    subgraph "External Discovery Resources"
        awesome["Awesome Game Remakes"]
        github["Games on GitHub"]
        libre["Libre Game Wiki"]
        foss["FOSS Game Engine Projects"]
        trilarion["List of Open Source Games"]
        clones["Open Source Game Clones"]
        wiki["Wikipedia List"]
    end
    
    main --> direct
    main --> other
    other --> awesome
    other --> github
    other --> libre
    other --> foss
    other --> trilarion
    other --> clones
    other --> wiki
```

Sources: [README.md:255-269]()

## External Resource Breakdown

The repository links to seven external resources, each with its own focus and organizational approach:

### Awesome Game Remakes

A curated list that specifically focuses on open-source reimplementations and remakes of commercial games. This resource is particularly useful for users interested in modern, open-source versions of classic games.

### Games on GitHub

A comprehensive collection of games, game engines, and game-related resources hosted on GitHub. This resource has a technical focus and is valuable for developers looking for code examples or potential contribution opportunities.

### Libre Game Wiki

A community-maintained wiki dedicated to free/libre open-source games. The wiki provides detailed information about games, their development histories, and technical details beyond what's available in the main repository.

### FOSS Game Engine Replacement Projects

A forum thread that specifically lists open-source projects aiming to replace proprietary game engines. This specialized resource is particularly relevant for users interested in the technical aspects of game engine development and preservation efforts.

### List of Open Source Games by Trilarion

A highly structured and regularly updated collection of open-source games with additional metadata such as programming languages, platforms, and activity status. This resource provides more detailed filtering options compared to the main repository.

### Open Source Game Clones

A catalog that specifically focuses on open-source clones and reimplementations of commercial games, organized by the original game titles. This approach makes it particularly easy to find open-source alternatives to specific commercial games.

### Wikipedia List of Open-Source Video Games

A comprehensive and well-referenced list of notable open-source games with additional context and historical information. This resource benefits from Wikipedia's rigorous sourcing requirements and provides a more encyclopedic approach.

Sources: [README.md:255-269]()

## Resource Comparison

Each external resource has its own focus, strengths, and organizational approach:

| Resource | Primary Focus | Organizational Method | Update Frequency | Notable Features |
|----------|---------------|------------------------|-------------------|-----------------|
| Awesome Game Remakes | Commercial game remakes | Categorized list | Moderate | GitHub-based, curated |
| Games on GitHub | GitHub-hosted games | Programming language & type | High | Includes engines & frameworks |
| Libre Game Wiki | Free/libre games | Wiki categories | Community-driven | Detailed game articles |
| FOSS Engine Projects | Engine replacements | Forum thread | Moderate | Technical details |
| Trilarion's List | Comprehensive catalog | Multiple metadata fields | High | Advanced filtering |
| OS Game Clones | Game clones & remakes | Original game titles | High | Web-based UI with filtering |
| Wikipedia List | Notable OS games | Alphabetical & categories | Community-driven | Well-referenced |

Sources: [README.md:255-269]()

## Integration with Repository Structure

The external resources complement the main repository structure by providing alternative entry points and specialized collections:

```mermaid
graph TD
    subgraph "Discovery Pathways"
        main["Main Repository<br>Genre-based Organization"]
        external["External Resources<br>Alternative Organizations"]
    end
    
    subgraph "Game Project Types"
        original["Original Games"]
        remakes["Reimplementations"]
        clones["Clones"]
        engines["Engine Projects"]
    end
    
    main --> original
    main --> remakes
    main --> clones
    main --> engines
    
    external --> original
    external --> remakes
    external --> clones
    external --> engines
    
    specialized1["Awesome Game Remakes"] --> remakes
    specialized1 --> clones
    
    specialized2["FOSS Game Engine Projects"] --> engines
    
    specialized3["OS Game Clones"] --> clones
    specialized3 --> remakes
```

Sources: [README.md:255-269]()

## Resource Access Patterns

Different resources are more appropriate depending on a user's discovery goals:

```mermaid
flowchart TD
    start["User Discovery Need"]
    
    genreFind["Find Games by Genre"]
    platformFind["Find Games by Platform"]
    origFind["Find Games by Original Title"]
    codeFind["Find Games by Code/Implementation"]
    
    start --> genreFind
    start --> platformFind
    start --> origFind
    start --> codeFind
    
    genreFind --> main["Main Repository"]
    genreFind --> wiki["Wikipedia List"]
    
    platformFind --> trilarion["Trilarion's List"]
    platformFind --> libre["Libre Game Wiki"]
    
    origFind --> clones["OS Game Clones"]
    origFind --> awesome["Awesome Game Remakes"]
    
    codeFind --> github["Games on GitHub"]
    codeFind --> foss["FOSS Engine Projects"]
```

Sources: [README.md:255-269]()

## Direct vs. Meta-Index Function

The repository serves both as a direct index of games and as a meta-index pointing to other specialized resources:

```mermaid
graph TD
    repo["bobeff/open-source-games Repository"]
    
    direct["Direct Index Function<br>README.md Game Listings"]
    meta["Meta-Index Function<br>Other Lists Section"]
    
    repo --> direct
    repo --> meta
    
    subgraph "Direct Game Listings"
        action["Action Games"]
        adventure["Adventure Games"]
        rpg["RPGs"]
        strategy["Strategy Games"]
        etc["...Other Genres"]
    end
    
    subgraph "Meta-Index Entries"
        awesome["Awesome Game Remakes"]
        github["Games on GitHub"]
        libre["Libre Game Wiki"]
        foss["FOSS Engine Projects"]
        trilarion["Trilarion's List"]
        clones["OS Game Clones"]
        wiki["Wikipedia List"]
    end
    
    direct --> action
    direct --> adventure
    direct --> rpg
    direct --> strategy
    direct --> etc
    
    meta --> awesome
    meta --> github
    meta --> libre
    meta --> foss
    meta --> trilarion
    meta --> clones
    meta --> wiki
```

Sources: [README.md:3-23](), [README.md:255-269]()

## Resource Selection Guidelines

When looking for open-source games, consider using these resources in the following ways:

1. **Start with the main repository** for a genre-based overview of notable open-source games
2. **Use Awesome Game Remakes or OS Game Clones** if looking for open-source versions of commercial games
3. **Check Games on GitHub** for projects with active development and contribution opportunities
4. **Consult Trilarion's List** for more detailed filtering by technical criteria
5. **Visit Libre Game Wiki** for in-depth information about specific games
6. **Browse FOSS Game Engine Projects** for engine-level reimplementations
7. **Reference the Wikipedia List** for well-established, notable open-source games

## Conclusion

The external resources linked in the "Other lists" section significantly expand the discovery options beyond what's directly listed in the main repository. These complementary resources provide alternative organizational approaches, specialized focuses, and additional details that help users navigate the diverse ecosystem of open-source games.

By combining the direct listings in the repository with these external resources, users can comprehensively explore the open-source game landscape from multiple perspectives and find projects that match their specific interests, whether they're players looking for games to enjoy or developers seeking projects to study or contribute to.

Sources: [README.md:255-269]()

---

