# Drafts and article dispositions

## New active writing

- **December 19, 2026 · Engineering draft** — [When Bun AOT Stops Beating the JIT](research/streaming-terminal-parser/article.md) compares a streaming terminal parser on Bun, Node, scriptc, Go and Rust. A [Rattle follow-up](research/streaming-terminal-parser/rattle/README.md) tests the same Rust files with a second compiler and tries to prove the scanner correct. [Research and reproduction](research/streaming-terminal-parser/README.md) · [Timing tables](research/streaming-terminal-parser/RESULTS.md) · [Observed read sizes](research/streaming-terminal-parser/READS.md). Unpublished.

- **November 30 OSS Radar preparation target:** [#18 — When a File Looks Unchanged](research/oss-radar-18/article.md) draws on file reuse trials in mise, Dagger, and restic. The [reviewed candidate](research/oss-radar-18/candidate-preview-2026-11-26.json) includes a released-version restore comparison and passed its isolated preview. [Research and pre-release check](research/oss-radar-18/README.md).

- **Published November 24, 2026:** [OSS Radar #17: What Still Works After an Upgrade?](https://gkoreli.com/oss-radar-17-what-still-works-after-an-upgrade). Bun compression and AOT tests lead the issue, alongside flagd, pgroll, and Hot Updater. [Maintained source](../posts/049-oss-radar-17-what-still-works-after-an-upgrade.md) · [Research and fixtures](research/oss-radar-17/README.md) · [Release verification](research/oss-radar-17/2026-11-24-release-incident.md).

- **Published November 19, 2026:** [OSS Radar #16: Saved Skills, Inbox Replies, and Health Checks](https://gkoreli.com/oss-radar-16-saved-skills-and-inbox-replies). The four reviews cover GoDoxy's config reload, Hermes's chat CLI, Plannotator's Inbox, and NemoClaw's policy client. [Maintained source](../posts/048-oss-radar-16-saved-skills-and-inbox-replies.md) · [Release checks](research/oss-radar-16/10-publication-2026-11-19.md).

- **Published November 18, 2026:** [Web Analytics Tools Disagree About What Counts](https://gkoreli.com/web-analytics-comparison-ai-traffic). The comparison covers ten analytics options, the verified history upgrade and a worked agent access example. [Maintained source](../posts/047-web-analytics-comparison-ai-traffic.md), [research](research/web-analytics-comparison-ai-traffic/README.md) and [live verification](research/web-analytics-comparison-ai-traffic/publication-2026-11-18.json).

- **Weekly OSS Radar:** Monday morning target and paused automatic publishing. [Production rhythm and standard](../../../docs/worklist/oss-radar-weekly/README.md). The MWG embedder manuscript remains an engineering draft.

- **Published November 17, 2026:** [OSS Radar #15: November Launches and Takumi Revisited](https://gkoreli.com/oss-radar-15-november-launches) — eight November launches plus returning Takumi. [Maintained source](../posts/046-oss-radar-15-november-launches.md); [research, release and live acceptance](research/oss-radar-15-november-show-hn/11-publication-2026-11-17.md). A one-time release; scheduled publication stays paused.

- **Published November 13, 2026:** [OSS Radar #14: November’s Show HN Open-Source Launches](https://gkoreli.com/oss-radar-14-november-show-hn) — twelve November 1–10 launches, with implementation reading, discussion sources and focused executed paths for ten projects. [Source](../posts/045-oss-radar-14-november-show-hn.md); [research and publication acceptance](research/oss-radar-14-november-show-hn/README.md). Publication complete. This work does not reopen the retired backlog below.

**Publication update — November 11, 2026, America/Los_Angeles:** Goga authorized
immediate publication of the User-Agent article. Its maintained source and exact
prompt record are now in `posts/` and `prompts/`. No unpublished article remains
active from this audited backlog. The [publication record](research/analytics-retrospective/136-user-agent-trust-and-hardening.md#immediate-publication--november-11)
separates source delivery from live acceptance.

**Owner decision — November 10, 2026, America/Los_Angeles:** CUBOT is the only
active article from the audited backlog. Goga intends to rewrite it substantially
and publish it. He retired the other article directions to close the backlog,
retain the work already done, and avoid repeatedly reconsidering the same material.

## Start here for unpublished-article questions

Use this register before searching old drafts, worktrees or conversations.
An unpublished file is not automatically unfinished work. Do not present the
closed entries below as pending publications or recommend resuming them unless
Goga explicitly reopens the topic. Historical instructions such as "next action"
or "draft after research" in their records are superseded by this decision.

Completed research and executed experiments retain their actual evidence and
limits. Withdrawn articles, unrun experiments and unsubmitted contributions are
closed by owner choice; they are not claimed as executed or published. Separate
analytics and newsletter maintenance tasks retain their own scope and status.

When reporting this backlog, include **when work happened, how much effort is
recorded, what it produced, and the latest disposition**, including retired
topics. Preserve useful investment context without making retirement a reason
to resume work. Reuse the evidence snapshot below instead of rereading closed
conversations; an unavailable time total is explicitly "not recovered."

## Active article work

| Article / topic | Work and evidence | Current state / next action |
| --- | --- | --- |
| [How Modern Web Guidance’s seven-line embedder works](research/modern-web-guidance/article.md) | November 13: completed interface study (54 primary attempts plus 54 retained diagnostic attempts), static-embedding reproduction, public retrieval replay and manuscript review. November 14: MWG metadata demo and a separate [local E5 full-article comparison](research/modern-web-guidance/passage-search/report.md), with 866 passages and three evaluations of 44 fixed questions. [Research index](research/modern-web-guidance/README.md). Elapsed total not recovered. | Unpublished engineering article. Its mistaken Radar #15 assignment and queue entry were withdrawn November 14; [earlier release checks](research/modern-web-guidance/weekly-release-2026-11-16.md) are historical. A reusable E5/keyword package and native search UI now have [separate current-corpus acceptance](research/modern-web-guidance/search-package/package-acceptance.md), including mixed results and browser limits. A [v0.2 iteration](research/modern-web-guidance/search-package-v02/report.md) deepens session/resource ownership, expands paragraph inspection and retains ranking regressions on frozen confirmation questions. The manuscript keeps the seven-line explanation central and separates that E5 work from MWG reproduction. Publication date/slug remain unassigned; the matching MWG/Gemini document index remains unbuilt. Search deployment is tracked in the [delivery worklist](../../../docs/worklist/blog-search/README.md). |
| [Omarchy Is Taking Off. Should I Leave My Mac?](research/omarchy-desktop-readiness/article.md) | November 14: primary-source and pinned-code review, six public discussion/review pages, a first manuscript and a private switching protocol grounded in existing workflows. [Research index](research/omarchy-desktop-readiness/README.md). | Unpublished draft for author review. Explicitly separates the completed Linux dependency-install experiment from untested Omarchy adoption, extension maintenance and whole-workflow gains. Runtime experiments and publication remain separate decisions. |

## Published from this backlog

| Article | Current state | Next action |
| --- | --- | --- |
| [Please Stop Misreading User-Agent. It’s Messing Up Your Analytics.](../posts/044-please-stop-misreading-user-agent.md) — CUBOT continuation | [Published November 11, 2026](https://gkoreli.com/please-stop-misreading-user-agent), with twenty complete shaping prompts. Cloudflare deployment and live representations are verified in the publication record. The [twelve-family audit](research/analytics-retrospective/137-user-agent-pain-point-map.md), [checked library changes](research/analytics-retrospective/138-user-agent-hardening-acceptance.md) and [own-data evidence](research/analytics-retrospective/139-own-data-user-agent-audit.md) support the article. | Publication complete. Source review of the catalogue leads and a separate operator trial remain proposed. |

**Recorded investment:** the November 5–6 CUBOT baseline took approximately
**3h22m across two completed main-chat turns**. It produced a roughly 2,400-word
manuscript, competing-source comparisons, classifier/storage/report repairs,
regression-suite acceptance, six controlled live storage checks, repeated prose
reviews, and desktop/narrow-width presentation checks. The
[bounded worklist](research/analytics-retrospective/128-detection-improvement-worklist.md)
and [editorial record](research/analytics-retrospective/131-detection-article-editorial-work.md)
retain the evidence. **The November 10 rewrite is additional work:** use the
publication row above for its latest state; its elapsed time is not included
in this earlier baseline total. A ten-hour allowance was not ten hours spent.

### Published-source migration

Historical receipts retain their original paths and hashes. Their draft snapshots
remain in Git history; active Markdown callers now point to these maintained files.

| Former draft path, relative to `packages/blog/` | Maintained source |
| --- | --- |
| `drafts/unknown-clients-and-evidence-based-bot-detection.md` | [Article](../posts/044-please-stop-misreading-user-agent.md) |
| `drafts/prompts/unknown-clients-and-evidence-based-bot-detection.prompts.md` | [Exact prompts](../../../docs/adr/0003-prompt-transparency.md#withdrawn-records) |

## Closed by owner — November 10, 2026

Dates below are Pacific time and describe substantive work, not the later
retirement bookkeeping. Approximate elapsed times come from completed main-chat
turns; their scope and provenance are recorded below.

| Article / topic | Worked on | Work already invested | Latest state |
| --- | --- | --- | --- |
| [FFmpeg DVB subtitle optimization and verification](research/ffmpeg-dvbsub/00-worklist-index.md) | Nov 2–3 | **~1h51m across seven turns.** Original-claim reproduction, successive patches, benchmarks, C checks and TLA+ models; 96,758 differential cases and 49 accepted proof/control/model results for the preferred scope. Reproduction sources and performance tradeoffs retained. | **Completed bounded research; article, upstream submission and further verification retired.** Default-path performance remains qualified. [TASK-0149 closed](../../../docs/tasks/TASK-0149-verify-ffmpeg-dvb-subtitle-improvements.md). |
| [Agents editing neural-network weights / weight-space programming](../../../docs/worklist/weight-space-programming/README.md) | Nov 2 | **~6 minutes.** Inspected the release and independently checked aggregation of upstream score labels for four checkpoints; compared article forms and designed a proposed reproduction. | **Initial research complete; article and reproduction retired.** No independent model execution or manuscript. |
| HackerTube: When the Dataset Becomes the Product | Nov 1 | **~1 minute.** Read the announcement and methodology, developed three article angles and recommended the dataset-as-product angle. Conversation: **Explore an article perspective**. | **Exploration concluded; article retired.** No manuscript or independent experiment. |
| [FluoTest acquisition and distribution](../../../docs/worklist/fluotest-acquisition-case-study/README.md) | Oct 17–18 | **Elapsed total not recovered.** Six Markdown documents including the index, six CSV inventories and an interactive HTML field guide. Research covers founder conversations, product/signup evidence, distribution, authenticity disputes and downstream repackaging. | **Completed public-source research and guide; article direction retired.** Proposed visibility/reader-use experiments withdrawn, not executed. |
| [Subscription Bombing: How I Protect My Blog](research/newsletter-reliability/article.md) | Sep 6–8; manuscript last revised Sep 8 | **Elapsed total not recovered.** Roughly 2,750-word manuscript and nine shaping prompts. [September acceptance](research/newsletter-reliability/14-handoff.md) records 100 passing blog tests, including 39 server and 25 client cases, actual local D1 concurrency/rollback checks, and one authorized live signup/confirmation cycle. These are acceptance counts, not claims that every test was newly written. | **Manuscript archived; completed research/engineering retained.** [TASK-0128 closed](../../../docs/tasks/TASK-0128-develop-article-on-newsletter-bot-protection-and-the.md); no update/publication obligation. Later Turnstile work is separate. |
| [Why Edge Page Views Disagree With Cloudflare Web Analytics](edge-page-views-versus-cloudflare-rum.md) | Sep 6–8 draft; Oct 25–27 related calibration | **Elapsed total not recovered.** Roughly 880-word early manuscript. [Later research](research/edge-vs-rum/00-worklist-index.md) includes retained comparisons, 18 local stage trials and 12 owner-excluded production automation controls. Those later results do not mean the September manuscript was rewritten or published. | **Standalone manuscript/publication plan retired.** Executed calibration evidence retained; separate technical tasks keep their own status. |
| [Harness Engineering](008-harness-engineering.ts) | Retained Apr 17; renderer maintenance Apr 19 and Oct 20 | **Elapsed total not recovered.** Full custom TypeScript manuscript with a dedicated preamble, code examples, callouts and footnoted references. Renderer-maintenance dates are not a fresh editorial or factual review. | **Older manuscript archived; publication plan retired.** |
| [The Obvious Agent Products Were Impossible Until Yesterday](016-the-obvious-agent-products-were-impossible-until-yesterday.md) | Aug 20 | **~8 minutes across two turns.** Roughly 2,600-word manuscript, five product proposals and a prompt companion. Historical conversation records generated-output/build checks and the subsequent deliberate move to drafts. | **Manuscript archived; publication plan retired.** Historical checks do not establish current readiness. |
| [Matomo comparison and authorized agent subscriptions](research/agent-readership/00-worklist-index.md) | Sep 8 (records also use Sep 9 UTC) | **Elapsed total not recovered.** Four main research reports, four preserved prompts, pinned Matomo source comparison, authorization/protocol reviews, a live feed check, a local signature-verification comparison, and two experiment plans. Two delegated researchers contributed protocol reviews; no summed agent-hours are available. | **Research complete; standalone article and optional lifecycle/comparison experiments retired.** Unrun extensions remain unrun. |
| [Write what we write, how, and why](../../../docs/tasks/TASK-0042.md) | Article task recorded Aug 26 | **Elapsed total not recovered.** Saved tenet brief and three source-prompt references. No separate manuscript or experiment was recovered in this audit. | **Future article cancelled; TASK-0042 closed.** Existing publication tenets remain in force. |

## Historical drafts with maintained posts

These retained copies or earlier conversations do not add unpublished articles:

- [Prompt caching](../../../docs/worklist/prompt-caching-from-api-to-agent-loop/article-draft.md) → [maintained post](../posts/prompt-cache-context-edits.ts).
- [ChatGPT plugin apps](chatgpt-plugin-apps.md) → [maintained post](../posts/028-chatgpt-plugin-apps.md).
- [Nisli framework](research/nisli-framework/article.md) → [maintained post](../posts/029-openclaw-chose-solid-why-id-choose-nisli.md).
- [Bun Express/Fastify follow-up](research/bun-aot-followups/express-sqlite-2026-11-01/09-follow-up-draft.md) → [maintained post](../posts/039-bun-aot-express-fastify-serializers.md).
- [macOS worktree setup](why-worktree-setup-is-slow-on-macos.md) → [maintained post](../posts/032-why-worktree-setup-is-slow-on-macos.md).
- [AI fetcher field guide](testing-ai-search-fetch-and-crawl-against-my-analytics.md) → [maintained post](../posts/041-ai-fetcher-browser-crawler-headers.md).
- [OSS Radar #07](oss-radar-07-promptfoo.md) → [maintained post](../posts/026-oss-radar-07-promptfoo.ts).
- Turnstile's scheduled source was promoted in `3efc3435` → [maintained post](../posts/043-cloudflare-turnstile-signup-failures.md). This source-history fact is not a fresh production acceptance check.

The November 10 audit found no unique article changes in either surviving linked
worktree: both were clean and their commits were already on main. Older cleanup
and recovery evidence remains in the [November 1 worktree audit](../../../docs/handoffs/2026-11-01-blog-worktree-audit.md).

## Evidence and effort accounting

Investment snapshot recovered November 10, 2026. Source-note dates and Git
history support the work dates; manuscript sizes are rounded whitespace counts
of the pre-retirement Markdown body, including code/tables and excluding YAML
frontmatter. They describe the historical draft, not later rewrites.

For elapsed time, sum `durationMs` for the identified completed turns returned
by the app's thread reader. These are **main-chat elapsed times**, not human
labor, summed parallel-agent hours, compute consumption or token costs. They
exclude this audit/retirement bookkeeping and later work. A missing total is
unknown, not zero; do not estimate it from gaps between commits or task dates.

| Work | Source chat ID | Completed turns | Recorded elapsed total |
| --- | --- | --- | --- |
| CUBOT Nov 5–6 baseline | `01a1af69-b6d0-7702-b543-38c05c82d694` | 2 | 12,147,406 ms (~3h22m) |
| FFmpeg | `01a1a058-05b3-7d60-87f9-77af6a7d8717` | 7, across both recovered pages | 6,646,683 ms (~1h51m) |
| Weight-space programming | `01a1a00a-0eda-7311-a30e-b6038eae15a5` | 1 | 343,926 ms (~6m) |
| HackerTube | `01a198d5-49a7-7953-a513-ef5543640731` | 1 | 64,697 ms (~1m) |
| Agent products | `01a022f6-6ff3-7482-bd2b-9854b39e42a8` | 2 | 493,761 ms (~8m) |

The aggregate provenance above is enough for ordinary status questions; raw
conversation/tool logs are not part of this register. Research, local tests,
deployment activation, historical live controls and publication remain distinct
states. The November 10 inventory did not itself run a production test or publish
an article; the November 11 publication record above documents the later release.

## Storage and publication

The build pipeline discovers publishable posts only from `packages/blog/posts`.
Files here can be committed without entering generated site output, RSS, sitemap,
`llms.txt` or `.md` endpoints. Archived manuscripts, research and exact prompt
records remain at their existing paths to preserve history and links.
