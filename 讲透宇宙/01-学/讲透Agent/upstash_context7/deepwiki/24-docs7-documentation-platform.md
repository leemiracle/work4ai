<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 24 Docs7 Documentation Platform · fetched 2026-11-13 -->

# Docs7 Documentation Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs7/builds.mdx](docs/docs7/builds.mdx)
- [docs/docs7/cli.mdx](docs/docs7/cli.mdx)
- [docs/docs7/configuration.mdx](docs/docs7/configuration.mdx)
- [docs/docs7/custom-domains.mdx](docs/docs7/custom-domains.mdx)
- [docs/docs7/migrate-from-mintlify.mdx](docs/docs7/migrate-from-mintlify.mdx)
- [docs/docs7/overview.mdx](docs/docs7/overview.mdx)
- [docs/docs7/quickstart.mdx](docs/docs7/quickstart.mdx)
- [docs/images/docs7/dashboard/custom-domain.jpg](docs/images/docs7/dashboard/custom-domain.jpg)

</details>



Docs7 is a documentation platform designed to serve both human readers and AI agents. It transforms local documentation or GitHub repositories into fast, user-friendly websites for people, and clean, structured context for AI agents. This page provides a high-level overview of Docs7, its core features, and links to child pages for detailed information on setup, components, and AI-related functionalities.

Docs7 aims to address the limitations of traditional documentation platforms when interacting with AI agents, such as a lack of insights into agent behavior, token waste on parsing human-centric layouts, and AI hallucinations. By providing structured context and guiding agents to relevant information, Docs7 enhances the agent's ability to understand and utilize documentation effectively [docs/docs7/overview.mdx:1-23]().

## Getting Started with Docs7

Getting started with Docs7 involves adding your documentation, installing the CLI, running a development server for local preview, and finally publishing your site. Docs7 uses a `docs.json` (or `mint.json`) file for configuration, which defines the site's name, colors, and navigation structure [docs/docs7/quickstart.mdx:6-30]().

### Docs7 Configuration

The `docs.json` file is central to configuring a Docs7 site. It supports fields established by Mintlify and introduces Docs7-specific options for enhanced navigation and content organization. You can validate your `docs.json` in your editor by pointing the `$schema` field to `https://context7.com/schema/docs7.json` [docs/docs7/configuration.mdx:1-15]().

Key configuration options include:
- **Product Groups**: Organize documentation into product-specific sections with a product switcher in the sidebar [docs/docs7/configuration.mdx:20-77]().
- **Sidebar Filtering**: Enable a search filter above the sidebar for easier navigation [docs/docs7/configuration.mdx:94-110]().
- **Attribution**: Display a "Built with Docs7" link in the footer [docs/docs7/configuration.mdx:113-123]().
- **Cookie Consent**: Show a consent banner for analytics and marketing integrations [docs/docs7/configuration.mdx:126-148]().

### Custom Domains

Docs7 sites are initially hosted on `*.docs7.io` URLs. You can configure custom domains to serve your documentation from your own domain (e.g., `docs.example.com`) or from a specific path on an existing website (e.g., `example.com/docs`) [docs/docs7/custom-domains.mdx:6-9](). This involves adding DNS records for domain verification and CNAME mapping, or configuring a reverse proxy for path-based serving [docs/docs7/custom-domains.mdx:17-144]().

### Migrating from Mintlify

Docs7 is compatible with the Mintlify content format, allowing for a smooth migration of existing Mintlify projects. You can preview your Mintlify project locally using the Docs7 CLI and then connect your GitHub repository to Docs7 for publishing. The migration process involves installing the Docs7 CLI, running `docs7 dev` to preview, and then connecting your repository via the Context7 teamspace dashboard [docs/docs7/migrate-from-mintlify.mdx:1-28]().

For details on setting up your first Docs7 site, configuring `docs.json`, custom domains, and migrating from Mintlify, see [Getting Started with Docs7](#24.1).

Sources:
- [docs/docs7/configuration.mdx:1-148]()
- [docs/docs7/custom-domains.mdx:6-144]()
- [docs/docs7/migrate-from-mintlify.mdx:1-28]()
- [docs/docs7/overview.mdx:1-23]()
- [docs/docs7/quickstart.mdx:6-30]()

## Docs7 CLI and Builds

The Docs7 Command Line Interface (CLI) is a crucial tool for managing your documentation sites. It allows you to preview, sign in, and deploy your documentation.

### CLI Commands

The `docs7` CLI provides several commands for interacting with the Docs7 platform:
- `docs7 dev [dir]`: Previews your documentation locally with live reload [docs/docs7/cli.mdx:18]().
- `docs7 login`: Authenticates with your Context7 account [docs/docs7/cli.mdx:19]().
- `docs7 whoami`: Displays your current login status and teamspace [docs/docs7/cli.mdx:20]().
- `docs7 logout`: Removes your saved Docs7 login [docs/docs7/cli.mdx:21]().
- `docs7 deploy [dir]`: Uploads local documentation and publishes it to production [docs/docs7/cli.mdx:22]().

The CLI can be installed globally using `npm install -g @upstash/docs7` [docs/docs7/cli.mdx:10-11]().

### Build Pipeline

Docs7 supports two primary methods for publishing documentation:
1.  **CLI Deployment**: Using `docs7 deploy` to upload local files directly to production [docs/docs7/cli.mdx:61-62](). This method does not require a GitHub repository.
2.  **GitHub Integration**: Connecting a GitHub repository to Docs7, which triggers builds on pushes to the production branch and creates preview sites for pull requests [docs/docs7/quickstart.mdx:93-104]().

#### Production Builds
Production builds are initiated when a site is published for the first time, a commit is pushed to the production branch, a redeploy is triggered in Docs7, or `docs7 deploy` is run for a CLI site [docs/docs7/builds.mdx:30-36](). Docs7 renders pages, builds search indexes, runs health checks, and publishes the release. If a build fails, the previous successful release remains live [docs/docs7/builds.mdx:38-39]().

#### Pull Request Previews
Docs7 automatically creates or updates preview sites for pull requests that originate from the connected repository, use a head branch other than the production branch, and modify files within the configured docs path [docs/docs7/builds.mdx:47-52](). These previews include `X-Robots-Tag: noindex` to prevent them from appearing in search results [docs/docs7/builds.mdx:56-57]().

For a detailed reference on the Docs7 CLI commands and the build pipeline, see [Docs7 CLI and Builds](#24.2).

Sources:
- [docs/docs7/builds.mdx:30-57]()
- [docs/docs7/cli.mdx:10-62]()
- [docs/docs7/quickstart.mdx:93-104]()

## MDX Components Reference

Docs7 provides a rich set of built-in MDX components to enhance your documentation content. These components allow for structured and visually appealing presentation of information.

For example, the `Card` component is used to create clickable cards, often seen in quickstart guides or feature overviews [docs/docs7/overview.mdx:26-36](). Other components like `Callouts`, `Accordions`, `Code Groups`, and `Badges` are available to organize content, highlight important information, display code snippets, and add visual cues.

For a comprehensive reference of all available MDX components and their usage, see [MDX Components Reference](#24.3).

Sources:
- [docs/docs7/overview.mdx:26-36]()

## AI Visibility, Agent Readiness, and Analytics

Docs7 is designed with AI agents in mind, offering features that improve documentation visibility for AI, assess agent readiness, and provide analytics on how agents interact with your content.

Docs7 aims to prevent AI hallucinations by guiding agents to the correct documentation pages and provides deep insights into AI crawler traffic, searches, and assistant questions [docs/docs7/overview.mdx:19-22](). This focus on "agent readiness" ensures that your documentation is optimized for consumption by large language models and other AI tools.

For detailed information on Docs7's features for SEO, AI visibility, agent readiness scoring, the docs agent, and analytics dashboards, see [AI Visibility, Agent Readiness, and Analytics](#24.4).

Sources:
- [docs/docs7/overview.mdx:19-22]()

---

