<!-- source: DeepWiki mcp.deepwiki.com · repo cyberbotics/webots · page 7 Community and Support · fetched 2026-11-13 -->

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/discord/development-2019.md](docs/discord/development-2019.md)
- [docs/discord/development-2020.md](docs/discord/development-2020.md)
- [docs/discord/development-2021.md](docs/discord/development-2021.md)
- [docs/discord/development-2022.md](docs/discord/development-2022.md)
- [docs/discord/development.md](docs/discord/development.md)
- [docs/discord/documentation.md](docs/discord/documentation.md)
- [docs/discord/menu.md](docs/discord/menu.md)
- [docs/discord/news.md](docs/discord/news.md)
- [docs/discord/technical-questions-2019.md](docs/discord/technical-questions-2019.md)
- [docs/discord/technical-questions-2020.md](docs/discord/technical-questions-2020.md)
- [docs/discord/technical-questions-2021.md](docs/discord/technical-questions-2021.md)
- [docs/discord/technical-questions-2022.md](docs/discord/technical-questions-2022.md)
- [docs/discord/technical-questions.md](docs/discord/technical-questions.md)

</details>



This page provides information about the Webots community resources, support channels, and ways to contribute to the Webots robotics simulator project. It covers how to get help with Webots, participate in the community, report issues, and stay updated on the latest developments.

## Community Resources

Webots has a vibrant community of users, developers, and researchers who actively participate in discussions, provide support, and contribute to the project's development. The following resources are available for community engagement:

```mermaid
flowchart TD
    subgraph "Communication Channels"
        Discord["Discord Server<br>Main community hub"]
        GitHub["GitHub<br>Code repository & issues"]
        Documentation["Online Documentation<br>User guides & reference"]
    end
    
    subgraph "Support Options"
        TechnicalQ["Technical Questions<br>Discord channel"]
        DevDiscussions["Development Discussions<br>Discord channel"]
        Issues["GitHub Issues<br>Bug reports & features"]
        Discussions["GitHub Discussions<br>Ideas & questions"]
    end
    
    subgraph "Contribution Paths"
        PRs["Pull Requests<br>Code contributions"]
        DocContrib["Documentation<br>Improvements"]
        BugReports["Bug Reports<br>Issue reporting"]
        FeatureRequests["Feature Requests<br>Suggestions"]
    end
    
    Discord --> TechnicalQ
    Discord --> DevDiscussions
    GitHub --> Issues
    GitHub --> Discussions
    GitHub --> PRs
    Documentation --> DocContrib
    
    TechnicalQ --> BugReports
    DevDiscussions --> FeatureRequests
    Issues --> BugReports
    Discussions --> FeatureRequests
```

Sources: docs/discord/news.md, docs/discord/documentation.md, docs/discord/technical-questions.md

### Discord Server

The Webots Discord server is the primary hub for community interaction, where you can:
- Ask technical questions and get help from the community and developers
- Discuss development ideas and projects
- Stay updated on the latest news and releases
- Share your work and experiences with Webots

You can join the Webots Discord server at: https://discordapp.com/invite/nTWbN9m

The Discord server has several dedicated channels:

| Channel | Purpose |
|---------|---------|
| `technical-questions` | Get help with specific technical issues related to Webots |
| `development` | Discuss Webots development, features, and improvements |
| `documentation` | Questions and discussions about Webots documentation |
| `news` | Announcements about new releases and features |

Sources: docs/discord/news.md:3-4, docs/discord/documentation.md:3-4, docs/discord/technical-questions.md:3-4

### GitHub

Webots is an open-source project hosted on GitHub, which serves as the primary platform for:
- Source code repository
- Issue tracking and bug reporting
- Feature requests
- Code contributions via pull requests
- Project discussions

The main Webots repository is at: https://github.com/cyberbotics/webots

GitHub Discussions is also available for more general discussions, questions, and ideas:
https://github.com/cyberbotics/webots/discussions

Sources: docs/discord/news.md:538-540

## Getting Help

```mermaid
flowchart TB
    Start["Need Help with Webots?"]
    
    subgraph "Self-Help Options"
        Doc["Check Documentation<br>cyberbotics.com/doc"]
        Samples["Explore Sample Projects<br>in Webots"]
        Search["Search GitHub Discussions<br>for similar issues"]
    end
    
    subgraph "Community Help"
        Discord["Ask on Discord<br>#technical-questions"]
        GHDiscuss["Post on GitHub Discussions<br>for general questions"]
        GHIssue["Create GitHub Issue<br>for confirmed bugs"]
    end
    
    Start --> Doc
    Start --> Samples
    Start --> Search
    
    Doc --> Discord
    Samples --> Discord
    Search --> GHDiscuss
    Search --> GHIssue
    
    Discord --> GHIssue
    GHDiscuss --> GHIssue
```

Sources: docs/discord/technical-questions.md, docs/discord/documentation.md

### Documentation

Comprehensive documentation is available online at: https://cyberbotics.com/doc/

The documentation includes:
- User Guide with tutorials and explanations
- Reference Manual covering all API functions
- Sample projects demonstrating various features
- Examples for specific robots and sensors

For beginners, it's recommended to start with the tutorials: https://cyberbotics.com/doc/guide/tutorials

Sources: docs/discord/documentation.md:425-426

### Technical Questions on Discord

The `#technical-questions` channel on Discord is the fastest way to get help with specific issues. When posting questions:

1. Clearly describe your problem and what you've already tried
2. Include relevant code snippets when applicable
3. Mention your operating system and Webots version
4. Share screenshots or videos if relevant

The channel is actively monitored by Webots developers and community members who can help with your issues.

Sources: docs/discord/technical-questions.md, docs/discord/documentation.md:425-427

### GitHub Issues

For reporting bugs or requesting features, use GitHub Issues:
https://github.com/cyberbotics/webots/issues

When creating an issue:
1. Search existing issues to avoid duplicates
2. Use the appropriate template (bug report or feature request)
3. Provide detailed steps to reproduce bugs
4. For feature requests, explain the use case and benefits

Sources: docs/discord/news.md:539, docs/discord/technical-questions-2020.md

## Contributing to Webots

Webots is an open-source project that welcomes contributions from the community. There are multiple ways to contribute:

```mermaid
flowchart LR
    subgraph "Contribution Types"
        Code["Code Contributions"]
        Docs["Documentation Improvements"]
        Tests["Testing & Bug Reports"]
        Ideas["Ideas & Feature Requests"]
    end
    
    subgraph "Process"
        Fork["1. Fork Repository"]
        Branch["2. Create Branch"]
        Change["3. Make Changes"]
        Test["4. Test Changes"]
        PR["5. Create Pull Request"]
        Review["6. Code Review"]
        Merge["7. Merge"]
    end
    
    Code --> Fork
    Docs --> Fork
    Tests --> Ideas
    Ideas --> GitHub
    
    Fork --> Branch
    Branch --> Change
    Change --> Test
    Test --> PR
    PR --> Review
    Review --> Merge
    
    GitHub["GitHub Discussions<br>or Issues"]
```

Sources: docs/discord/development.md, docs/discord/news.md

### Code Contributions

To contribute code to Webots:

1. Fork the Webots repository on GitHub
2. Set up your development environment following the guidelines in the repository
3. Make your changes in a feature branch
4. Ensure all tests pass
5. Submit a pull request with a clear description of the changes

Webots development follows certain coding standards, which are documented in the repository.

Sources: docs/discord/development-2020.md, docs/discord/development-2021.md

### Documentation Contributions

Documentation improvements are highly valued. You can contribute to the documentation by:

1. Using the "Found an error? Contribute on GitHub!" link at the top of documentation pages
2. Submitting pull requests for documentation changes
3. Suggesting improvements through GitHub Issues

Sources: docs/discord/documentation.md:46-47

### Bug Reports and Feature Requests

Quality bug reports and feature requests help improve Webots. To submit effective reports:

1. For bugs, provide detailed steps to reproduce the issue
2. Include information about your system, Webots version, and specific configuration
3. For feature requests, clearly explain the use case and potential implementation ideas
4. Use the appropriate template on GitHub Issues

Sources: docs/discord/news.md:539, docs/discord/technical-questions-2020.md

## Community Projects and Extensions

The Webots community has developed various extensions and integrations. Some notable examples include:

| Project | Description |
|---------|-------------|
| Webots ROS Integration | Interfaces between Webots and ROS/ROS2 |
| Webots Python API | Enhanced Python bindings for Webots |
| Language Bindings | Community-developed bindings for languages like Haskell |
| URDF Converters | Tools to convert between URDF and Webots formats |

New community contributions are regularly announced in the `#news` channel on Discord.

Sources: docs/discord/news.md:182-189, docs/discord/development-2020.md:182-194

### Education and Research

Webots is widely used in education and research. The community has resources for these purposes:

- RobotBenchmark (https://robotbenchmark.net/) - An online platform for benchmarking robot controllers
- Academic papers and projects using Webots, frequently shared in the news channel
- Tutorials and examples for educational purposes

Sources: docs/discord/news.md:373-380, docs/discord/news.md:73-82

## Staying Updated

```mermaid
flowchart TD
    subgraph "News Sources"
        Discord["Discord #news Channel"]
        GitHub["GitHub Releases Page"]
        Website["Cyberbotics Website"]
        Blog["Webots Blog"]
    end
    
    subgraph "Release Information"
        Major["Major Releases<br>(e.g., R2022a)"]
        Nightly["Nightly Builds"]
        Bugfix["Bugfix Releases<br>(e.g., R2022a-rev1)"]
        Features["Feature Announcements"]
    end
    
    Discord --> Major
    Discord --> Features
    GitHub --> Major
    GitHub --> Nightly
    GitHub --> Bugfix
    Website --> Major
    Blog --> Features
    Blog --> Major
```

Sources: docs/discord/news.md

### Release Announcements

Major Webots releases are announced on multiple channels:
- Discord `#news` channel
- GitHub releases page
- Cyberbotics website and blog

Release notes detail new features, improvements, and bug fixes. For example, the announcement of Webots R2022a highlighted the conversion to FLU/ENU axis systems, new skin node, and user interface improvements.

Sources: docs/discord/news.md:109-121

### Community News

The Discord `#news` channel regularly features:
- New scientific publications using Webots
- Community projects and tutorials
- Competition announcements (like RoboCup)
- Employment opportunities related to Webots
- Upcoming events and webinars

This channel is a great way to stay connected with the broader Webots community and see how the simulator is being used worldwide.

Sources: docs/discord/news.md:6-70, docs/discord/news.md:152-176

## Events and Competitions

Webots is used in various robotics competitions and events, including:

- RoboCup Humanoid League Virtual competitions
- AI World Cup
- RoboCupJunior
- University and educational competitions

These events are announced on the Discord server and provide opportunities to engage with the community and showcase your work with Webots.

Sources: docs/discord/news.md:414-416, docs/discord/news.md:453-457, docs/discord/news.md:569-560

## Support for Commercial Use

While Webots is open-source software, commercial users can still get support through various channels:

- GitHub Discussions for general questions
- Discord channels for technical support
- The community often provides assistance with commercial applications
- Custom development and consulting may be available from Cyberbotics and other community members

Sources: docs/discord/news.md:361-367, docs/discord/technical-questions-2021.md:359-368

---

