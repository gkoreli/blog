# gkoreli.com

Personal engineering blog by [Goga Koreli](https://gkoreli.com). Agentic engineering, open source developer tools, and building in public.

Built with [@nisli/core](https://www.npmjs.com/package/@nisli/core) — a zero-dependency reactive web component framework.

> "Where excitement ends, depth begins."

## Read

- [How ghostty-vt-js Powers CLI Tests and Shared Terminals](https://gkoreli.com/ghostty-vt-js)
- [117 Pull Requests Later, It Wasn’t a Task Manager Anymore](https://gkoreli.com/one-hundred-pull-requests)
- [ghx field notes](https://gkoreli.com/how-ghx-was-born)
- [All engineering articles](https://gkoreli.com/engineering)
- [Subscribe or follow the RSS feed](https://gkoreli.com/#dispatch)

## Projects

- [ghostty-vt-js](https://github.com/gkoreli/ghostty-vt-js) — read terminal screens from JavaScript, embed a web terminal and share live sessions
- [ghx](https://github.com/gkoreli/ghx) — auditable repository reconnaissance for coding agents
- [backlog-mcp](https://github.com/gkoreli/backlog-mcp) — local-first context, memory, and work history for agents
- [@nisli/core](https://www.npmjs.com/package/@nisli/core) — zero-dependency reactive web components

## Stack

- **Framework**: [@nisli/core](https://www.npmjs.com/package/@nisli/core) — signals, templates, web components
- **Content**: Markdown + YAML frontmatter, or TypeScript for custom layouts, in `packages/blog/posts/`
- **Syntax highlighting**: [Shiki](https://shiki.style) — dual themes, build-time, zero client JS
- **Validation**: [Zod](https://zod.dev) — frontmatter schema validation at build time
- **Bundler**: [esbuild](https://esbuild.github.io) — JS + CSS bundling
- **Hosting**: Cloudflare Workers with static assets
- **CI/CD**: Cloudflare Workers Git integration — push to `main` → build → deploy

Static generation uses `@nisli/ssg` with ordinary `@nisli/core` templates; the blog owns content discovery, document metadata, and publication files. See [ADR-0018](docs/adr/0018-nisli-ssg-and-publication-navigation.md).

## Development

```bash
pnpm install
pnpm dev        # browser-sync dev server on localhost:3000
pnpm build      # production build → packages/blog/dist/
pnpm -C packages/blog validate  # validate Markdown frontmatter; nonzero exit on errors
pnpm typecheck  # TypeScript verification
```

The build warns and skips Markdown posts with invalid frontmatter. Run the explicit validation command above when invalid frontmatter must fail a check; the root package has no `validate` script.

## Project Structure

```
packages/blog/
├── posts/           # Markdown and TypeScript blog posts
├── public/          # Static assets (icons, images, Cloudflare headers)
└── src/
    ├── pipeline/    # Build scripts (prod, dev, validate)
    ├── lib/         # Markdown, frontmatter, paths, fs utilities
    ├── templates/   # Shared shell, representations, RSS, structured data
    ├── pages/       # Home, articles, sections, stats, and other pages
    ├── client/      # @nisli/core components (theme toggle)
    └── styles/      # Vanilla CSS — warm cream/dark palette
```

Raw author prompts and personal working notes are private. Public prompt pages have been retired; see [the prompt publication decision](docs/adr/0003-prompt-transparency.md).

`pnpm install` installs Git commit and push guards for author-prompt files and private archives. Use `pnpm prepare` in an existing checkout and `pnpm check:private-prompts` to inspect tracked paths. Push checks include intermediate commits, so adding a prompt and deleting it before pushing is rejected. These are file-path checks, not a classifier of private prose; review staged content and public messages too. Existing custom hooks are preserved and require integrating the checks.

## Project guidance

[AGENTS.md](AGENTS.md) holds shared repository constraints. Agents discover task-specific guidance in `.agents/skills/`; [project decisions](docs/reference/project-decisions.md) route to the relevant ADRs. The [instruction migration record](docs/editorial/2026-09-28-instruction-migration.md) preserves the locations of the accumulated guidance.

## Research and operating records

- [Newsletter implementation, live acceptance and remaining work](packages/blog/drafts/research/newsletter-reliability/14-handoff.md)
- [Analytics implementation and limits](packages/analytics/README.md)
- [Completed Matomo comparison and agent-subscription research](packages/blog/drafts/research/agent-readership/00-worklist-index.md)
- [Article 024 launch measurements and accepted referrer capture](packages/blog/drafts/research/article-024-hacker-news/00-worklist-index.md)
- [September 9 analytics and research handoff](docs/handoffs/2026-09-09-analytics-and-agent-research-checkpoint.md)

Research reports, reproducible methods, and sanitized results live in the repository. Credentials, raw operational captures, and session logs remain in private local storage; the relevant receipts describe their locations and limits.

## License

This repository is dual-licensed:

- Source code is licensed under the [MIT License](./LICENSE-MIT).
- Blog posts, prompts, and images are licensed under [Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International](./LICENSE-CC-BY-NC-ND-4.0).
