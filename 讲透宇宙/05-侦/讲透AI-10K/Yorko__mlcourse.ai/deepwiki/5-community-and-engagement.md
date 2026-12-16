<!-- source: DeepWiki mcp.deepwiki.com · repo Yorko/mlcourse.ai · page 5 Community and Engagement · fetched 2026-11-19 -->

# Community and Engagement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yaspellerrc.json](.yaspellerrc.json)
- [README.md](README.md)
- [jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb](jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb)
- [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb](jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb)
- [mlcourse_ai_jupyter_book/book/extra/contributors.md](mlcourse_ai_jupyter_book/book/extra/contributors.md)
- [mlcourse_ai_jupyter_book/book/extra/rating.md](mlcourse_ai_jupyter_book/book/extra/rating.md)
- [mlcourse_ai_jupyter_book/book/extra/resources.md](mlcourse_ai_jupyter_book/book/extra/resources.md)
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md](mlcourse_ai_jupyter_book/book/prereqs/software_devops.md)
- [mlcourse_ai_jupyter_book/book/topic01/videolecture01.md](mlcourse_ai_jupyter_book/book/topic01/videolecture01.md)
- [mlcourse_ai_jupyter_book/book/topic02/videolecture02.md](mlcourse_ai_jupyter_book/book/topic02/videolecture02.md)

</details>



This page describes the community infrastructure and engagement mechanisms behind the mlcourse.ai project. It covers how the course community is structured, communication channels, the engagement model, rating system, contributors, and available resources. For information about course content organization, see [Course Content](#3), and for technical infrastructure details, see [Course Infrastructure](#2).

## Community Structure

The mlcourse.ai course is developed within the [OpenDataScience (ods.ai)](https://ods.ai) community, led by Yury Kashnitsky. The community structure enables collaboration, knowledge sharing, and support among participants.

### Community Organization Diagram

```mermaid
graph TD
    "ODS"["OpenDataScience (ods.ai)"] --> "mlcourseAI"["mlcourse.ai Community"]
    "mlcourseAI" --> "CommChannels"["Communication Channels"]
    "mlcourseAI" --> "CommunityRoles"["Community Roles"]
    "mlcourseAI" --> "SocialMedia"["Social Media Presence"]
    
    "CommChannels" --> "SlackChannel"["Slack (#mlcourse_ai_eng)"]
    "CommChannels" --> "MatrixPlatform"["Matrix (chat.ods.ai)"]
    "CommChannels" --> "GitHubDiscussions"["GitHub Issues/Discussions"]
    
    "CommunityRoles" --> "CourseLeader"["Course Leader"]
    "CommunityRoles" --> "Contributors"["Content Contributors"]
    "CommunityRoles" --> "Participants"["Course Participants"]
    
    "SocialMedia" --> "VKGroup"["VK Group"]
    "SocialMedia" --> "YouTubeChannel"["YouTube Channel"]
```

Sources: [README.md:122-124](), [mlcourse_ai_jupyter_book/book/extra/contributors.md:9-19](), [mlcourse_ai_jupyter_book/book/extra/resources.md:9-17]()

### Communication Channels

The primary communication channels for the mlcourse.ai community are:

1. **Slack**: The `#mlcourse_ai_eng` channel (English) and `#edu_open_mlcourse` channel (Russian) on the OpenDataScience Slack workspace.
2. **Matrix**: As of September 2022, transition to Matrix (chat.ods.ai) is in progress as Slack has limited history retention (90 days).
3. **GitHub**: Issues and discussions on the project repository.
4. **VK Group**: For Russian-speaking audience.

## Course Engagement Model

The mlcourse.ai course employs a hybrid engagement model with both free and premium content components, designed to maintain quality while keeping the core materials accessible to all.

### Engagement System File Structure

```mermaid
graph TD
    "engagementSystem"["Engagement System Files"] --> "mainREADME"["README.md"]
    "mainREADME" --> "articlesSection"["Articles (lines 24-36)"]
    "mainREADME" --> "lecturesSection"["Lectures (lines 38-51)"]
    "mainREADME" --> "assignmentsSection"["Assignments (lines 53-66)"]
    "mainREADME" --> "bonusSection"["Bonus Assignments (lines 68-100)"]
    "mainREADME" --> "competitionsSection"["Competitions (lines 101-105)"]
    
    "engagementSystem" --> "resourcesFile"["resources.md"]
    "resourcesFile" --> "platformLinks"["Platform Links"]
    
    "engagementSystem" --> "ratingMD"["rating.md"]
    "ratingMD" --> "leaderboards"["Leaderboards"]
```

Sources: [README.md:16-99](), [mlcourse_ai_jupyter_book/book/extra/resources.md:9-17]()

### Content Access Model

```mermaid
flowchart TD
    "CourseContent"["Course Content"] --> "FreeContent"["Free Core Content"]
    "CourseContent" --> "PremiumContent"["Premium Content"]
    
    "FreeContent" --> "Articles"["Articles (Medium/Habr)"]
    "FreeContent" --> "VideoLectures"["Video Lectures (YouTube)"]
    "FreeContent" --> "DemoAssignments"["Demo Assignments"]
    "FreeContent" --> "GitHubRepo"["GitHub Repository"]
    
    "PremiumContent" --> "BonusAssignments"["Bonus Assignments"]
    "PremiumContent" --> "Solutions"["Assignment Solutions"]
    
    "PremiumContent" --> "MonetizationModel"["Monetization"]
    "MonetizationModel" --> "Patreon"["Patreon ($17/month)"]
    "MonetizationModel" --> "Boosty"["Boosty (Russian platform)"]
```

Sources: [README.md:16-20](), [README.md:68-100]()

The engagement model includes:

- **Free Core Content**: Articles, video lectures, demo assignments, and repository access
- **Premium Content**: Non-demo assignments with solutions (available through Patreon or Boosty)
- **Self-paced Learning**: The course is currently in self-paced mode
- **Kaggle Competitions**: "Catch Me If You Can", "Medium article popularity prediction", and "DotA 2 winner prediction"

## Rating System

The mlcourse.ai rating system tracks participant progress and ranks performance across course activities, providing motivation and recognition for excellence.

### Rating System Structure

```mermaid
graph TD
    "RatingSystem"["Rating System"] --> "Activities"["Course Activities"]
    "Activities" --> "AssignmentPoints"["Assignment Completion"]
    "Activities" --> "CompetitionPoints"["Competition Performance"]
    "Activities" --> "ContributionPoints"["Course Contributions"]
    
    "RatingSystem" --> "Implementation"["Implementation"]
    "Implementation" --> "sessionRating"["Session Ratings"]
    "Implementation" --> "leaderboards"["Published Leaderboards"]
    
    "sessionRating" --> "topPerformers"["Top Performers Lists"]
    "leaderboards" --> "ratingMD"["rating.md"]
```

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:9-341]()

The rating system includes:

- **Session-based tracking**: Each course session maintains its own leaderboard
- **Comprehensive evaluation**: Points for assignments, competitions, and contributions
- **Recognition**: Top performers are listed in the rating.md file and on the website
- **Historical records**: Past session top performers are preserved

The top performers lists show the excellence achieved throughout various mlcourse.ai sessions, with detailed leaderboards dating back to 2018.

## Contributors

The mlcourse.ai course is developed through collaborative efforts within the OpenDataScience community, with over 100 contributors helping in various capacities.

### Contributor Structure and Recognition

```mermaid
graph TD
    "Contributors"["Contributors System"] --> "ContributorRoles"["Contributor Roles"]
    "ContributorRoles" --> "CourseLeader"["Course Leader (Yury Kashnitsky)"]
    "ContributorRoles" --> "CoreDevs"["Core Developers"]
    "ContributorRoles" --> "ContentAuthors"["Content Authors"]
    "ContributorRoles" --> "Translators"["Translators & Editors"]
    "ContributorRoles" --> "TechSupport"["Technical Support"]
    
    "Contributors" --> "Recognition"["Recognition"]
    "Recognition" --> "contributorsMD"["contributors.md File"]
    "Recognition" --> "READMECredits"["README.md Credits"]
    "Recognition" --> "GitHubContributors"["GitHub Contributors"]
```

Sources: [mlcourse_ai_jupyter_book/book/extra/contributors.md:9-19](), [README.md:119-120]()

Key contributors include:

| Contributor | Role/Contribution |
|-------------|-------------------|
| Yury Kashnitsky | Course Leader, Author |
| Alexey Natekin | ODS Community Development |
| Egor Polusmak | Translation, Proof-reading |
| Ekaterina Demidova et al. | Article authoring/co-authoring |
| Vladimir Iglovikov | Course promotion |
| Aleksandr Lozhechnik | Website support |
| Kirill Vlasov | Organizational support |
| Tatiana Arkhipova | ODS.ai hosting support |

The contributors' page acknowledges those who have made significant contributions to the project, highlighting the collaborative nature of the course development.

## Resources and Platforms

The mlcourse.ai content is distributed across multiple platforms, making it accessible to diverse audiences.

### Resource Distribution

```mermaid
graph TD
    "mlcourseAI"["mlcourse.ai Resources"] --> "Primary"["Primary Resources"]
    "mlcourseAI" --> "Secondary"["Secondary Resources"]
    "mlcourseAI" --> "CommunityChannels"["Community Channels"]
    
    "Primary" --> "MainWebsite"["Main Website (mlcourse.ai)"]
    "Primary" --> "GitHubRepo"["GitHub Repository"]
    "Primary" --> "JupyterBook"["Jupyter Book Content"]
    
    "Secondary" --> "KaggleDataset"["Kaggle Dataset"]
    "Secondary" --> "MediumArticles"["Medium Articles"]
    "Secondary" --> "YouTubeLectures"["YouTube Lectures"]
    "Secondary" --> "HabrArticles"["Habr Articles (Russian)"]
    
    "CommunityChannels" --> "SlackChannels"["Slack Channels"]
    "CommunityChannels" --> "MatrixChannels"["Matrix (chat.ods.ai)"]
    "CommunityChannels" --> "VKGroup"["VK Group"]
```

Sources: [mlcourse_ai_jupyter_book/book/extra/resources.md:9-17](), [README.md:19-37]()

Available resources include:

1. **Primary Resources**:
   - [mlcourse.ai](https://mlcourse.ai) - Main website with Jupyter Book
   - GitHub repository - All course materials and code
   - Self-paced course guides

2. **Content Platforms**:
   - YouTube - Video lectures in English and Russian
   - Medium - English articles
   - Habr - Russian articles
   - Kaggle - Notebooks and datasets

3. **Communication Channels**:
   - Slack/Matrix - Community discussions
   - VK group - Russian-speaking audience updates

## Citation and Academic Recognition

The mlcourse.ai course has established a formal citation format for academic and professional reference, highlighting its recognition as a valuable educational resource.

```
@misc{mlcourse_ai,
    author = {Kashnitsky, Yury},
    title = {mlcourse.ai – Open Machine Learning Course},
    year = {2020},
    publisher = {GitHub},
    journal = {GitHub repository},
    howpublished = {\url{https://github.com/Yorko/mlcourse.ai}},
}
```

Source: [README.md:107-120]()

## Course Participation Process

The typical participant journey through mlcourse.ai follows a structured path while allowing for flexibility in participation level.

```mermaid
flowchart LR
    "Start"["New Participant"] --> "CoreContentStudy"["Study Core Content"]
    "CoreContentStudy" --> "DemoAssignments"["Complete Demo Assignments"]
    
    "DemoAssignments" --> "CasualTrack"["Casual Track: Continue Self-Study"]
    "DemoAssignments" --> "CommittedTrack"["Committed Track: Join Premium"]
    
    "CommittedTrack" --> "BonusAssignments"["Complete Bonus Assignments"]
    "CommittedTrack" --> "Competitions"["Participate in Competitions"]
    "CommittedTrack" --> "Rating"["Receive Course Rating"]
    
    "CommunityEngagement"["Community Engagement"] --- "Start"
    "CommunityEngagement" --- "CoreContentStudy"
    "CommunityEngagement" --- "CommittedTrack"
```

Sources: [README.md:21-66](), [README.md:101-105]()

Participants can choose their level of engagement, from casual self-study using the free materials to deeper involvement through premium content, competitions, and community participation.

---

