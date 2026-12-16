<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · extra page Social and Content Adapters · fetched 2026-11-13 -->

# Social and Content Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clis/bilibili/comment.js](clis/bilibili/comment.js)
- [clis/bilibili/comment.test.js](clis/bilibili/comment.test.js)
- [clis/bilibili/comments.js](clis/bilibili/comments.js)
- [clis/bilibili/feed.js](clis/bilibili/feed.js)
- [clis/bilibili/follow.js](clis/bilibili/follow.js)
- [clis/bilibili/follow.test.js](clis/bilibili/follow.test.js)
- [clis/bilibili/relation.js](clis/bilibili/relation.js)
- [clis/bilibili/search.js](clis/bilibili/search.js)
- [clis/bilibili/unfollow.js](clis/bilibili/unfollow.js)
- [clis/bilibili/user-videos.js](clis/bilibili/user-videos.js)
- [clis/bilibili/utils.js](clis/bilibili/utils.js)
- [clis/bilibili/utils.test.js](clis/bilibili/utils.test.js)
- [clis/bilibili/video.js](clis/bilibili/video.js)
- [clis/douban/auth.js](clis/douban/auth.js)
- [clis/douban/auth.test.js](clis/douban/auth.test.js)
- [clis/douyin/_shared/browser-fetch.js](clis/douyin/_shared/browser-fetch.js)
- [clis/douyin/_shared/browser-fetch.test.js](clis/douyin/_shared/browser-fetch.test.js)
- [clis/douyin/_shared/evaluate-result.js](clis/douyin/_shared/evaluate-result.js)
- [clis/douyin/_shared/tos-upload.js](clis/douyin/_shared/tos-upload.js)
- [clis/douyin/_shared/vod-upload.js](clis/douyin/_shared/vod-upload.js)
- [clis/douyin/_shared/vod-upload.test.js](clis/douyin/_shared/vod-upload.test.js)
- [clis/douyin/delete.js](clis/douyin/delete.js)
- [clis/douyin/delete.test.js](clis/douyin/delete.test.js)
- [clis/douyin/detail.LICENSE](clis/douyin/detail.LICENSE)
- [clis/douyin/detail.js](clis/douyin/detail.js)
- [clis/douyin/detail.test.js](clis/douyin/detail.test.js)
- [clis/douyin/hashtag.js](clis/douyin/hashtag.js)
- [clis/douyin/hashtag.test.js](clis/douyin/hashtag.test.js)
- [clis/douyin/publish-upload-id.test.js](clis/douyin/publish-upload-id.test.js)
- [clis/douyin/publish.js](clis/douyin/publish.js)
- [clis/facebook/feed.js](clis/facebook/feed.js)
- [clis/facebook/feed.test.js](clis/facebook/feed.test.js)
- [clis/facebook/profile.js](clis/facebook/profile.js)
- [clis/facebook/profile.test.js](clis/facebook/profile.test.js)
- [clis/facebook/search.js](clis/facebook/search.js)
- [clis/facebook/search.test.js](clis/facebook/search.test.js)
- [clis/instagram/_shared/navigation.js](clis/instagram/_shared/navigation.js)
- [clis/instagram/_shared/navigation.test.js](clis/instagram/_shared/navigation.test.js)
- [clis/instagram/_shared/private-publish.js](clis/instagram/_shared/private-publish.js)
- [clis/instagram/_shared/private-publish.test.js](clis/instagram/_shared/private-publish.test.js)
- [clis/instagram/_shared/read-response.js](clis/instagram/_shared/read-response.js)
- [clis/instagram/_shared/read-response.test.js](clis/instagram/_shared/read-response.test.js)
- [clis/instagram/_shared/runtime-info.js](clis/instagram/_shared/runtime-info.js)
- [clis/instagram/_shared/runtime-info.test.js](clis/instagram/_shared/runtime-info.test.js)
- [clis/instagram/collection-create.js](clis/instagram/collection-create.js)
- [clis/instagram/collection-delete.js](clis/instagram/collection-delete.js)
- [clis/instagram/download.js](clis/instagram/download.js)
- [clis/instagram/download.test.js](clis/instagram/download.test.js)
- [clis/instagram/instagram.test.js](clis/instagram/instagram.test.js)
- [clis/instagram/post.js](clis/instagram/post.js)
- [clis/instagram/profile.js](clis/instagram/profile.js)
- [clis/instagram/reel.js](clis/instagram/reel.js)
- [clis/instagram/saved.js](clis/instagram/saved.js)
- [clis/instagram/search.js](clis/instagram/search.js)
- [clis/instagram/story.js](clis/instagram/story.js)
- [clis/instagram/user.js](clis/instagram/user.js)
- [clis/instagram/user.test.js](clis/instagram/user.test.js)
- [clis/linkedin/connect.js](clis/linkedin/connect.js)
- [clis/linkedin/connect.test.js](clis/linkedin/connect.test.js)
- [clis/linkedin/inbox.js](clis/linkedin/inbox.js)
- [clis/linkedin/inbox.test.js](clis/linkedin/inbox.test.js)
- [clis/linkedin/job-detail.js](clis/linkedin/job-detail.js)
- [clis/linkedin/job-detail.test.js](clis/linkedin/job-detail.test.js)
- [clis/linkedin/jobs-preferences.js](clis/linkedin/jobs-preferences.js)
- [clis/linkedin/jobs-preferences.test.js](clis/linkedin/jobs-preferences.test.js)
- [clis/linkedin/people-search.js](clis/linkedin/people-search.js)
- [clis/linkedin/people-search.test.js](clis/linkedin/people-search.test.js)
- [clis/linkedin/post-analytics.js](clis/linkedin/post-analytics.js)
- [clis/linkedin/post-analytics.test.js](clis/linkedin/post-analytics.test.js)
- [clis/linkedin/post-roots.js](clis/linkedin/post-roots.js)
- [clis/linkedin/post-roots.test.js](clis/linkedin/post-roots.test.js)
- [clis/linkedin/posts-core.js](clis/linkedin/posts-core.js)
- [clis/linkedin/posts.js](clis/linkedin/posts.js)
- [clis/linkedin/profile-experience.js](clis/linkedin/profile-experience.js)
- [clis/linkedin/profile-experience.test.js](clis/linkedin/profile-experience.test.js)
- [clis/linkedin/profile-projects.js](clis/linkedin/profile-projects.js)
- [clis/linkedin/profile-projects.test.js](clis/linkedin/profile-projects.test.js)
- [clis/linkedin/safe-send.js](clis/linkedin/safe-send.js)
- [clis/linkedin/safe-send.test.js](clis/linkedin/safe-send.test.js)
- [clis/linkedin/salesnav-inbox.js](clis/linkedin/salesnav-inbox.js)
- [clis/linkedin/salesnav-inbox.test.js](clis/linkedin/salesnav-inbox.test.js)
- [clis/linkedin/salesnav-message.js](clis/linkedin/salesnav-message.js)
- [clis/linkedin/salesnav-message.test.js](clis/linkedin/salesnav-message.test.js)
- [clis/linkedin/salesnav-search.js](clis/linkedin/salesnav-search.js)
- [clis/linkedin/salesnav-search.test.js](clis/linkedin/salesnav-search.test.js)
- [clis/linkedin/salesnav-thread.js](clis/linkedin/salesnav-thread.js)
- [clis/linkedin/salesnav-thread.test.js](clis/linkedin/salesnav-thread.test.js)
- [clis/linkedin/search.js](clis/linkedin/search.js)
- [clis/linkedin/search.test.js](clis/linkedin/search.test.js)
- [clis/linkedin/sent-invitations.js](clis/linkedin/sent-invitations.js)
- [clis/linkedin/sent-invitations.test.js](clis/linkedin/sent-invitations.test.js)
- [clis/linkedin/shared.js](clis/linkedin/shared.js)
- [clis/linkedin/shared.test.js](clis/linkedin/shared.test.js)
- [clis/linkedin/thread-snapshot.js](clis/linkedin/thread-snapshot.js)
- [clis/linkedin/thread-snapshot.test.js](clis/linkedin/thread-snapshot.test.js)
- [clis/powerchina/search.js](clis/powerchina/search.js)
- [clis/powerchina/search.test.js](clis/powerchina/search.test.js)
- [clis/reddit/comment.js](clis/reddit/comment.js)
- [clis/reddit/frontpage.js](clis/reddit/frontpage.js)
- [clis/reddit/popular.js](clis/reddit/popular.js)
- [clis/reddit/read.js](clis/reddit/read.js)
- [clis/reddit/read.test.js](clis/reddit/read.test.js)
- [clis/reddit/save.js](clis/reddit/save.js)
- [clis/reddit/saved.js](clis/reddit/saved.js)
- [clis/reddit/search.js](clis/reddit/search.js)
- [clis/reddit/search.test.js](clis/reddit/search.test.js)
- [clis/reddit/subreddit.js](clis/reddit/subreddit.js)
- [clis/reddit/subscribe.js](clis/reddit/subscribe.js)
- [clis/reddit/upvoted.js](clis/reddit/upvoted.js)
- [clis/reddit/web-search.js](clis/reddit/web-search.js)
- [clis/reddit/web-search.test.js](clis/reddit/web-search.test.js)
- [clis/rednote/comments.js](clis/rednote/comments.js)
- [clis/rednote/download.js](clis/rednote/download.js)
- [clis/rednote/feed.js](clis/rednote/feed.js)
- [clis/rednote/note.js](clis/rednote/note.js)
- [clis/rednote/notifications.js](clis/rednote/notifications.js)
- [clis/rednote/search.js](clis/rednote/search.js)
- [clis/spotify/spotify.js](clis/spotify/spotify.js)
- [clis/tiktok/auth.js](clis/tiktok/auth.js)
- [clis/tiktok/comment.js](clis/tiktok/comment.js)
- [clis/tiktok/creator-videos.js](clis/tiktok/creator-videos.js)
- [clis/tiktok/creator-videos.test.js](clis/tiktok/creator-videos.test.js)
- [clis/tiktok/explore.js](clis/tiktok/explore.js)
- [clis/tiktok/follow.js](clis/tiktok/follow.js)
- [clis/tiktok/following.js](clis/tiktok/following.js)
- [clis/tiktok/friends.js](clis/tiktok/friends.js)
- [clis/tiktok/live.js](clis/tiktok/live.js)
- [clis/tiktok/notifications.js](clis/tiktok/notifications.js)
- [clis/tiktok/refactor.test.js](clis/tiktok/refactor.test.js)
- [clis/tiktok/unfollow.js](clis/tiktok/unfollow.js)
- [clis/tiktok/user-capture.test.js](clis/tiktok/user-capture.test.js)
- [clis/tiktok/user.js](clis/tiktok/user.js)
- [clis/tiktok/utils.js](clis/tiktok/utils.js)
- [clis/tiktok/write-refactor.test.js](clis/tiktok/write-refactor.test.js)
- [clis/twitter/article.js](clis/twitter/article.js)
- [clis/twitter/article.test.js](clis/twitter/article.test.js)
- [clis/twitter/block.js](clis/twitter/block.js)
- [clis/twitter/block.test.js](clis/twitter/block.test.js)
- [clis/twitter/bookmark-folder.js](clis/twitter/bookmark-folder.js)
- [clis/twitter/bookmark-folder.test.js](clis/twitter/bookmark-folder.test.js)
- [clis/twitter/bookmark-folders.js](clis/twitter/bookmark-folders.js)
- [clis/twitter/bookmark.js](clis/twitter/bookmark.js)
- [clis/twitter/bookmark.test.js](clis/twitter/bookmark.test.js)
- [clis/twitter/bookmarks.js](clis/twitter/bookmarks.js)
- [clis/twitter/bookmarks.test.js](clis/twitter/bookmarks.test.js)
- [clis/twitter/delete-hydration.test.js](clis/twitter/delete-hydration.test.js)
- [clis/twitter/delete.js](clis/twitter/delete.js)
- [clis/twitter/delete.test.js](clis/twitter/delete.test.js)
- [clis/twitter/followers.js](clis/twitter/followers.js)
- [clis/twitter/followers.test.js](clis/twitter/followers.test.js)
- [clis/twitter/following.js](clis/twitter/following.js)
- [clis/twitter/following.test.js](clis/twitter/following.test.js)
- [clis/twitter/hide-reply.js](clis/twitter/hide-reply.js)
- [clis/twitter/hide-reply.test.js](clis/twitter/hide-reply.test.js)
- [clis/twitter/like.js](clis/twitter/like.js)
- [clis/twitter/like.test.js](clis/twitter/like.test.js)
- [clis/twitter/likes.js](clis/twitter/likes.js)
- [clis/twitter/likes.test.js](clis/twitter/likes.test.js)
- [clis/twitter/list-add.js](clis/twitter/list-add.js)
- [clis/twitter/list-add.test.js](clis/twitter/list-add.test.js)
- [clis/twitter/list-delete.js](clis/twitter/list-delete.js)
- [clis/twitter/list-remove-core.js](clis/twitter/list-remove-core.js)
- [clis/twitter/list-remove.js](clis/twitter/list-remove.js)
- [clis/twitter/list-remove.test.js](clis/twitter/list-remove.test.js)
- [clis/twitter/list-tweets.js](clis/twitter/list-tweets.js)
- [clis/twitter/list-tweets.test.js](clis/twitter/list-tweets.test.js)
- [clis/twitter/lists.js](clis/twitter/lists.js)
- [clis/twitter/lists.test.js](clis/twitter/lists.test.js)
- [clis/twitter/post.js](clis/twitter/post.js)
- [clis/twitter/post.test.js](clis/twitter/post.test.js)
- [clis/twitter/profile.js](clis/twitter/profile.js)
- [clis/twitter/profile.test.js](clis/twitter/profile.test.js)
- [clis/twitter/reply.js](clis/twitter/reply.js)
- [clis/twitter/reply.test.js](clis/twitter/reply.test.js)
- [clis/twitter/search.js](clis/twitter/search.js)
- [clis/twitter/search.test.js](clis/twitter/search.test.js)
- [clis/twitter/shared.js](clis/twitter/shared.js)
- [clis/twitter/shared.test.js](clis/twitter/shared.test.js)
- [clis/twitter/test-dom-utils.js](clis/twitter/test-dom-utils.js)
- [clis/twitter/thread.js](clis/twitter/thread.js)
- [clis/twitter/thread.test.js](clis/twitter/thread.test.js)
- [clis/twitter/timeline.js](clis/twitter/timeline.js)
- [clis/twitter/tweets.js](clis/twitter/tweets.js)
- [clis/twitter/tweets.test.js](clis/twitter/tweets.test.js)
- [clis/twitter/unblock.js](clis/twitter/unblock.js)
- [clis/twitter/unblock.test.js](clis/twitter/unblock.test.js)
- [clis/twitter/utils.js](clis/twitter/utils.js)
- [clis/weibo/delete.js](clis/weibo/delete.js)
- [clis/weibo/delete.test.js](clis/weibo/delete.test.js)
- [clis/weibo/user-posts.js](clis/weibo/user-posts.js)
- [clis/weibo/user-posts.test.js](clis/weibo/user-posts.test.js)
- [clis/xiaohongshu/ask.js](clis/xiaohongshu/ask.js)
- [clis/xiaohongshu/ask.test.js](clis/xiaohongshu/ask.test.js)
- [clis/xiaohongshu/comment-delete.js](clis/xiaohongshu/comment-delete.js)
- [clis/xiaohongshu/comment-delete.test.js](clis/xiaohongshu/comment-delete.test.js)
- [clis/xiaohongshu/comment-helpers.js](clis/xiaohongshu/comment-helpers.js)
- [clis/xiaohongshu/comment-script.test.js](clis/xiaohongshu/comment-script.test.js)
- [clis/xiaohongshu/comment.js](clis/xiaohongshu/comment.js)
- [clis/xiaohongshu/comment.test.js](clis/xiaohongshu/comment.test.js)
- [clis/xiaohongshu/comments.js](clis/xiaohongshu/comments.js)
- [clis/xiaohongshu/comments.test.js](clis/xiaohongshu/comments.test.js)
- [clis/xiaohongshu/creator-note-detail.js](clis/xiaohongshu/creator-note-detail.js)
- [clis/xiaohongshu/creator-note-detail.test.js](clis/xiaohongshu/creator-note-detail.test.js)
- [clis/xiaohongshu/creator-notes-summary.js](clis/xiaohongshu/creator-notes-summary.js)
- [clis/xiaohongshu/creator-notes.js](clis/xiaohongshu/creator-notes.js)
- [clis/xiaohongshu/creator-notes.test.js](clis/xiaohongshu/creator-notes.test.js)
- [clis/xiaohongshu/creator-stats.js](clis/xiaohongshu/creator-stats.js)
- [clis/xiaohongshu/delete-note.js](clis/xiaohongshu/delete-note.js)
- [clis/xiaohongshu/download.js](clis/xiaohongshu/download.js)
- [clis/xiaohongshu/download.test.js](clis/xiaohongshu/download.test.js)
- [clis/xiaohongshu/feed.js](clis/xiaohongshu/feed.js)
- [clis/xiaohongshu/feed.test.js](clis/xiaohongshu/feed.test.js)
- [clis/xiaohongshu/follow.js](clis/xiaohongshu/follow.js)
- [clis/xiaohongshu/follow.test.js](clis/xiaohongshu/follow.test.js)
- [clis/xiaohongshu/note-helpers.js](clis/xiaohongshu/note-helpers.js)
- [clis/xiaohongshu/note.js](clis/xiaohongshu/note.js)
- [clis/xiaohongshu/note.test.js](clis/xiaohongshu/note.test.js)
- [clis/xiaohongshu/pinia-helpers.js](clis/xiaohongshu/pinia-helpers.js)
- [clis/xiaohongshu/pinia-helpers.test.js](clis/xiaohongshu/pinia-helpers.test.js)
- [clis/xiaohongshu/publish.js](clis/xiaohongshu/publish.js)
- [clis/xiaohongshu/publish.test.js](clis/xiaohongshu/publish.test.js)
- [clis/xiaohongshu/risk-control.js](clis/xiaohongshu/risk-control.js)
- [clis/xiaohongshu/risk-control.test.js](clis/xiaohongshu/risk-control.test.js)
- [clis/xiaohongshu/search.js](clis/xiaohongshu/search.js)
- [clis/xiaohongshu/search.test.js](clis/xiaohongshu/search.test.js)
- [clis/xiaohongshu/shared.js](clis/xiaohongshu/shared.js)
- [clis/xiaohongshu/shared.test.js](clis/xiaohongshu/shared.test.js)
- [clis/xiaohongshu/unfollow.js](clis/xiaohongshu/unfollow.js)
- [clis/xiaohongshu/user-helpers.test.js](clis/xiaohongshu/user-helpers.test.js)
- [clis/xiaohongshu/user.js](clis/xiaohongshu/user.js)
- [clis/xiaohongshu/user.test.js](clis/xiaohongshu/user.test.js)
- [clis/youtube/channel.js](clis/youtube/channel.js)
- [clis/youtube/channel.test.js](clis/youtube/channel.test.js)
- [clis/youtube/comment-script.test.js](clis/youtube/comment-script.test.js)
- [clis/youtube/comment.js](clis/youtube/comment.js)
- [clis/youtube/comment.test.js](clis/youtube/comment.test.js)
- [clis/youtube/feed.js](clis/youtube/feed.js)
- [clis/youtube/feed.test.js](clis/youtube/feed.test.js)
- [clis/youtube/history.js](clis/youtube/history.js)
- [clis/youtube/history.test.js](clis/youtube/history.test.js)
- [clis/youtube/like.js](clis/youtube/like.js)
- [clis/youtube/playlist.js](clis/youtube/playlist.js)
- [clis/youtube/search.js](clis/youtube/search.js)
- [clis/youtube/search.test.js](clis/youtube/search.test.js)
- [clis/youtube/subscribe.js](clis/youtube/subscribe.js)
- [clis/youtube/subscriptions.js](clis/youtube/subscriptions.js)
- [clis/youtube/transcript.js](clis/youtube/transcript.js)
- [clis/youtube/unlike.js](clis/youtube/unlike.js)
- [clis/youtube/unsubscribe.js](clis/youtube/unsubscribe.js)
- [clis/youtube/utils.js](clis/youtube/utils.js)
- [clis/youtube/utils.test.js](clis/youtube/utils.test.js)
- [clis/youtube/video.js](clis/youtube/video.js)
- [clis/zhihu/answer-comments-helpers.js](clis/zhihu/answer-comments-helpers.js)
- [clis/zhihu/answer-comments.js](clis/zhihu/answer-comments.js)
- [clis/zhihu/answer-comments.test.js](clis/zhihu/answer-comments.test.js)
- [clis/zhihu/answer-detail.js](clis/zhihu/answer-detail.js)
- [clis/zhihu/answer-normalize.js](clis/zhihu/answer-normalize.js)
- [clis/zhihu/answer-normalize.test.js](clis/zhihu/answer-normalize.test.js)
- [clis/zhihu/answer-target.js](clis/zhihu/answer-target.js)
- [clis/zhihu/answer-target.test.js](clis/zhihu/answer-target.test.js)
- [clis/zhihu/collection.js](clis/zhihu/collection.js)
- [clis/zhihu/collection.test.js](clis/zhihu/collection.test.js)
- [clis/zhihu/download-helpers.js](clis/zhihu/download-helpers.js)
- [clis/zhihu/download.js](clis/zhihu/download.js)
- [clis/zhihu/download.test.js](clis/zhihu/download.test.js)
- [clis/zhihu/question.js](clis/zhihu/question.js)
- [clis/zhihu/question.test.js](clis/zhihu/question.test.js)
- [clis/zhihu/search.js](clis/zhihu/search.js)
- [clis/zhihu/search.test.js](clis/zhihu/search.test.js)
- [clis/zhihu/text.js](clis/zhihu/text.js)
- [clis/zhihu/text.test.js](clis/zhihu/text.test.js)
- [docs/adapters/browser/bilibili.md](docs/adapters/browser/bilibili.md)
- [docs/adapters/browser/chess.md](docs/adapters/browser/chess.md)
- [docs/adapters/browser/douyin.md](docs/adapters/browser/douyin.md)
- [docs/adapters/browser/geogebra.md](docs/adapters/browser/geogebra.md)
- [docs/adapters/browser/instagram.md](docs/adapters/browser/instagram.md)
- [docs/adapters/browser/linkedin.md](docs/adapters/browser/linkedin.md)
- [docs/adapters/browser/reddit.md](docs/adapters/browser/reddit.md)
- [docs/adapters/browser/rednote.md](docs/adapters/browser/rednote.md)
- [docs/adapters/browser/tiktok.md](docs/adapters/browser/tiktok.md)
- [docs/adapters/browser/weibo.md](docs/adapters/browser/weibo.md)
- [docs/adapters/browser/xiaohongshu.md](docs/adapters/browser/xiaohongshu.md)
- [docs/adapters/browser/youtube.md](docs/adapters/browser/youtube.md)
- [docs/adapters/browser/zhihu.md](docs/adapters/browser/zhihu.md)
- [src/download/article-download.test.ts](src/download/article-download.test.ts)
- [src/download/article-download.ts](src/download/article-download.ts)
- [src/output-format.ts](src/output-format.ts)

</details>



## Purpose and Scope
This page provides a deep technical dive into OpenCLI's largest social and content adapter families located under `clis/`. These adapters bridge natural language command requests or programmatic API invocations to real-time browser execution and network interception against platforms including Twitter/X, Xiaohongshu, Bilibili, YouTube, LinkedIn, Reddit, and Zhihu. We examine how each family handles authentication, GraphQL query resolution, DOM extraction, cursor-based pagination, and platform-specific risk controls.

---

## 1. Twitter/X GraphQL Command Family

The Twitter/X adapter family (`clis/twitter/`) implements commands for user timelines (`tweets.js`), likes (`likes.js`), bookmarks (`bookmarks.js`), following lists (`following.js`), and posting/moderation. Because Twitter's web client relies heavily on internal GraphQL endpoints, these adapters execute authenticated fetches against `/i/api/graphql/<queryId>/<Operation>` using cookies extracted from the active browser session `[clis/twitter/tweets.js:112-147]`, `[clis/twitter/following.js:152-155]()`.

### Architecture and Data Flow

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub5 -->| "opencli twitter tweets @jack --limit 250" | cmdTweets["tweets.js cli() Definition"]
    cmdTweets -->| "resolveUserTimelineContext()" | contextResolver["clis/twitter/user-timeline.js"]
    contextResolver -->| "UserByScreenName GraphQL" | graphqlResolve["clis/twitter/shared.js resolveTwitterQueryId()"]
    graphqlResolve -->| "Fetch Paginated Pages" | fetchPage["fetchUserTimelinePage()"]
    fetchPage -->| "Parse Response Data" | parseTweets["parseUserTweets()"]
    parseTweets -->| "Deduplicate & Extract" | extractTweet["extractTweet()"]
    extractTweet -->| "Output JSON / Table" | output["Command Result Stream"]

    sub "Code Entity Space"
        cmdTweets
        contextResolver
        graphqlResolve
        fetchPage
        parseTweets
        extractTweet
    end
```
**Sources:** `[clis/twitter/tweets.js:1-155]`, `[clis/twitter/likes.js:1-144]`, `[clis/twitter/shared.js:1-169]()`

### Key Implementation Mechanisms
* **Query ID Sanitsation & Resolution:** Twitter frequently rotates internal GraphQL query hashes. The shared module `[clis/twitter/shared.js:115-117]()` provides `sanitizeQueryId()` to validate resolved query IDs against `QUERY_ID_PATTERN` (`/^[A-Za-z0-9_-]+$/`), falling back to hardcoded defaults (e.g., `LIKES_QUERY_ID = 'CDWHmpZeSdIJ3HGeRbNm0w'` in `[clis/twitter/likes.js:8]()` and `BOOKMARKS_QUERY_ID = 'Fy0QMy4q_aZCpkO0PnyLYw'` in `[clis/twitter/bookmarks.js:8]()`).
* **Feature Flags:** Every GraphQL query payload includes an extensive set of client feature toggles (e.g., `FEATURES` object in `[clis/twitter/likes.js:10-48]()` and `[clis/twitter/bookmarks.js:9-36]()`) required by Twitter's API gateway to return uncompressed response structures.
* **Cursor Pagination & Deduplication:** Timeline parsers (`parseUserTweets`, `parseLikes`, `parseBookmarks`) maintain a `seen` `Set` of tweet `rest_id` values to prevent duplicate ingestion across cursor boundaries (`[clis/twitter/tweets.js:25-26]`, `[clis/twitter/likes.js:69-71]`, `[clis/twitter/bookmarks.js:53-55]()`). Cursors are extracted from `TimelineTimelineCursor` instructions or `cursor-bottom-` entry IDs.

**Sources:** `[clis/twitter/tweets.js:1-155]`, `[clis/twitter/likes.js:1-144]`, `[clis/twitter/bookmarks.js:1-140]`, `[clis/twitter/shared.js:1-169]()`

---

## 2. Xiaohongshu (Rednote) Adapter Family

The Xiaohongshu adapter family (`clis/xiaohongshu/`) supports search (`search.js`), note reading (`note.js`), comments (`comments.js`), publishing (`publish.js`), and AI assistant querying (`ask.js`). 

### Search and URL Signature (`xsec_token`)
Due to frequent client-side rendering updates where API endpoints return empty structures, search results are harvested directly from rendered DOM elements using MutationObservers and bounding box evaluations `[clis/xiaohongshu/search.js:23-52]()`. 
* **Signed URLs:** Xiaohongshu note URLs require an `xsec_token` query parameter for deep-linking. The helper `noteUrlInfo(url, webHost)` validates the host and extracts both the 24-character hexadecimal MongoDB-format note ID and its signing state `[clis/xiaohongshu/search.js:95-113]()`.
* **Deduplication:** `mergeHarvestedRow()` merges incremental scroll results into an accumulator map using the note key, upgrading partial cards when titles, authors, or signed tokens become available `[clis/xiaohongshu/search.js:119-146]()`.

### Creator Center Publishing Automation
The `publish.js` module automates the creator center UI (`https://creator.xiaohongshu.com/publish/...`) to post image-text notes (`[clis/xiaohongshu/publish.js:22]()`).
1. **File Upload:** Leverages CDP `DOM.setFileInputFiles` via `page.setFileInput()` when available to push local image paths directly into Chrome file inputs, avoiding base64 payload size limits (`[clis/xiaohongshu/publish.js:151-168]()`). Falls back to DataTransfer simulation if necessary.
2. **Shadow DOM Traversal:** Creator publish buttons are encapsulated inside `<xhs-publish-btn>` web components with closed shadow roots. Host-level `.click()` events do not trigger internal handlers; instead, the adapter invokes instance methods (`_onPublish`, `_onSubmit`) directly on the host element (`[clis/xiaohongshu/publish.js:65-71]()`).

```mermaid
graph TD
    sub6["NaturalLanguageSpace"]
    sub6 -->| "opencli xiaohongshu publish --title 'Hello' --images ./demo.jpg" | cmdPub["publish.js cli() Definition"]
    cmdPub -->| "validateImagePaths()" | pathCheck["Verify Local File System"]
    pathCheck -->| "page.setFileInput()" | cdpUpload["CDP DOM.setFileInputFiles"]
    cdpUpload -->| "Fill Title & ProseMirror Body" | fillForm["ContentEditable & Input Insertion"]
    fillForm -->| "Invoke Shadow DOM Methods" | shadowInvoke["_onPublish() / _onSubmit()"]
    shadowInvoke -->| "Verify Success Banner" | result["Command Success Envelope"]

    sub "Code Entity Space"
        cmdPub
        pathCheck
        cdpUpload
        fillForm
        shadowInvoke
    end
```
**Sources:** `[clis/xiaohongshu/search.js:1-179]`, `[clis/xiaohongshu/publish.js:1-171]`, `[docs/adapters/browser/xiaohongshu.md:1-91]()`

---

## 3. Bilibili and Video Platform Adapters

The Bilibili adapter (`docs/adapters/browser/bilibili.md`) provides comprehensive access to video metadata, subtitles, user feeds, favorite folders, comments, and creator analytics.

### Key Capabilities & Implementation Details
* **Video & Stream Metadata:** Commands like `opencli bilibili video` and `opencli bilibili summary` resolve BV IDs, URLs, or `b23.tv` short links to fetch official metadata and AI-generated timestamped outlines (`[docs/adapters/browser/bilibili.md:17-18]()`).
* **Comments & Nested Replies:** The `comments` command extracts top-level comments and supports `--parent <rpid>` to read threaded `楼中楼` replies (`[docs/adapters/browser/bilibili.md:19]`, `[docs/adapters/browser/bilibili.md:111]()`). Pinned comments are fetched via `--top` (`[docs/adapters/browser/bilibili.md:113]()`).
* **Write Guard:** Mutation commands (`comment`, `follow`, `unfollow`) enforce strict dry-run behavior, refusing to dispatch network requests unless `--execute` is explicitly supplied (`[docs/adapters/browser/bilibili.md:20]`, `[docs/adapters/browser/bilibili.md:114-116]()`).
* **Creator Stats:** `opencli bilibili creator-stats` queries the logged-in creator center comparison endpoint, parsing manuscript-level metric rows into a normalized schema (`{ bvid, metric, value, unit }`) (`[docs/adapters/browser/bilibili.md:28]`, `[docs/adapters/browser/bilibili.md:118-120]()`).

| Command Group | Typical Invocation | Strategy / Access | Output Columns / Structure |
| :--- | :--- | :--- | :--- |
| **Bilibili Video** | `opencli bilibili video BV1xx...` | `COOKIE` / `read` | `title`, `author`, `duration`, `plays`, `likes`, `danmaku`, `bvid`, `url` |
| **Bilibili Comments** | `opencli bilibili comments BV1xx... --limit 20` | `COOKIE` / `read` | `rpid`, `author`, `text`, `likes`, `created_at`, `replies_count` |
| **Bilibili Creator** | `opencli bilibili creator-stats BV1xx...` | `COOKIE` / `read` | `bvid`, `metric`, `value`, `unit` |

**Sources:** `[docs/adapters/browser/bilibili.md:1-120]()`

---

## 4. Other Major Social and Content Platforms

OpenCLI registers adapters for several other prominent social and content networks under `clis/`:

* **YouTube (`clis/youtube/`):** Implements channel inspection, video metadata extraction, and transcript scraping (`[docs/adapters/browser/youtube.md]()`), normalizing timestamps and subtitle text tracks into structured JSON or tabular outputs.
* **Reddit (`clis/reddit/`):** Provides subreddit and post search (`[clis/reddit/search.js]()`), thread traversal, and comment tree extraction leveraging Reddit's JSON endpoints or DOM fallbacks.
* **LinkedIn (`clis/linkedin/`):** Features people search (`[clis/linkedin/people-search.js]()`) and professional profile data extraction using authenticated browser sessions and DOM inspection.
* **Zhihu (`clis/zhihu/`):** Handles answer extraction, comment threading (`[clis/zhihu/answer-comments.js]()`), and user profile analysis through authenticated cookie sessions.
* **Instagram, TikTok, Douyin, Weibo, Facebook:** Standardize content discovery, media downloading, and timeline parsing across diverse DOM layouts and API transport mechanisms.

**Sources:** `[clis/xiaohongshu/search.js:1-179]`, `[clis/twitter/tweets.js:1-155]`, `[docs/adapters/browser/bilibili.md:1-120]()`

---

