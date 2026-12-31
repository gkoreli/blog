# OSS Radar #18 research

Research began November 24, 2026. The preparation target is Monday, November 30 at 08:00 Pacific. The reviewed candidate includes the two-release restic comparison and the mise read-allowance control.

## Sources and selection

The November 24 scan checked the official GitHub latest-release endpoint for 21 public repositories. The pool combined developer tools that manage repeat runs, data tools with local artifacts, and possible return visits from [issue #1](../../../posts/002-oss-radar-01-vercel-winter-2026-cohort.md). This sample favors shipped changes whose contracts can be tested with synthetic files. Some monorepos return a component package release. A 404 describes the endpoint result for that project. [Discovery workflow](../../../../../docs/worklist/oss-radar-weekly/sources.md).

| Source group | Candidates and observed release labels | Disposition |
| --- | --- | --- |
| Task and build tools | mise v2026.11.14, Dagger v0.21.12, uv 0.13.9, Vite v8.3.8, act v0.2.98, Buildkite Agent v4.12.0, Deno v2.9.8 | Working selection begins with mise and Dagger. Their releases change the file inputs that matter to task and Dockerfile reuse. uv's preview environment redirect concerns where tools find an environment. [mise release](https://github.com/jdx/mise/releases/tag/v2026.11.14) · [Dagger release](https://github.com/dagger/dagger/releases/tag/v0.21.12) · [uv release](https://github.com/astral-sh/uv/releases/tag/0.13.9) |
| Data and versioned artifacts | restic v0.20.0, DuckDB v2.0.1, marimo 0.25.2, PGlite `@electric-sql/pglite-plpgsql-check@0.1.0`, Jujutsu v0.47.1, Datasette and Litestream with latest-release endpoint 404s | restic joins for the decision to reuse bytes on a populated restore target. DuckDB's release repairs Parquet statistics and append behavior, a different reader problem. [restic release](https://github.com/restic/restic/releases/tag/v0.20.0) · [DuckDB release](https://github.com/duckdb/duckdb/releases/tag/v2.0.1) |
| Earlier Radar projects | InsForge v2.3.5, Answer Overflow v1.5, APIs.guru with latest-release endpoint 404, PixiJS v8.23.0, Cossistant `@cossistant/protocol@0.3.0`, browser-ai `@browser-ai/core@3.0.4`, OutRay v0.1.17 | The released changes in the working set provide a more direct test of file reuse. Earlier Radar entries retain their original provenance. |

The working set asks which input or existing bytes a tool uses when it skips work. mise can refuse a read before it saves reusable output. Dagger can identify a copy by its source files and the destination's parent. restic can replace an existing file when links change the meaning of reusing its byte ranges. The test for each is to change one concrete input, then inspect what was restored or rebuilt. [mise fieldwork](mise/README.md) · [Dagger source trace](dagger/README.md) · [restic fieldwork](restic/README.md).

The Dagger engine comparison put a separate check before the copy. Both releases used earlier bytes when an edit preserved a file's length and modification time. The 0.21.12 checksum had a smaller scope once an ordinary edit reached the engine. This gives the issue a concrete distinction between choosing which bytes to check and finding those bytes in the first place. [Engine trial and source](dagger/README.md).

On November 25, mise's artifact cache and restic's default backup both picked up a same-size edit with a preserved modification time. The file's status-change time advanced. The ordinary mise task skipped the edit until we forced it or enabled content freshness. This gives the comparison a control within one project as well as across projects. The fixture used fresh local repositories and task caches on Alpine and macOS ARM64. The content-freshness case ran in a fresh directory after the first two mise cases and the backup trial. [Fixture](mtime_inputs_trial.py) · [Linux evidence](mtime-alpine-2026-11-25.json) · [macOS evidence](mtime-macos-2026-11-25.json).

## First draft and preview

The [draft](article.md) follows the decisions in order. mise starts with which files belong in a task's key. Dagger shows that the host directory can retain earlier bytes before the copy checksum runs. restic checks metadata to choose a prior blob list, then has a separate decision about whether restore can keep bytes already at the destination.

The isolated preview used a clean install with lifecycle scripts, then compiled the workspace dependencies before validating the draft. Typecheck and validation of 40 Markdown articles passed. The 51-post build generated the November 30 page, one matching heading, archive, RSS, catalog, sitemap, Markdown, citations, and 1200 × 600 social card. The receipt pins the exact draft and site base. [Preview receipt](draft-preview-2026-11-25.json).

## November 25 claim review

- mise can accept an existing output based on ordinary freshness and the saved artifact's key and checksum. An in-place edit of the working output survived that check on Alpine and macOS. Comparing working output content made the artifact cache restore the expected bytes and made the ordinary task rebuild them. [Executor and controls](mise/README.md#existing-output-control).
- Dagger's two engine traces show the copy checksum narrowing from `/` to `/selected.txt` for the unfiltered copy. Both engines retained old bytes at the host snapshot step after the time-preserving edit. The trial measured checksum request paths and file contents. The build slowdown belongs to the upstream CI report. [Paired engine runs](dagger/README.md).
- restic's default backup caught the edit when `ctime` advanced. Its `if-changed` restore retained matching-size, matching-time target bytes and verified zero files. `always` restored the saved bytes and verified one. Both runs preserved the bytes of the earlier hard-linked copy. These controls used disposable local repositories and files on Alpine and macOS ARM64. [Restore cases and verification code](restic/README.md#existing-restore-target-control).

The release recheck on November 25 still found mise v2026.11.14, Dagger v0.21.12, and restic v0.20.0. The revised draft passed a second isolated preview. [Revised draft receipt](draft-preview-after-review-2026-11-25.json).

## November 26 fieldwork and candidate review

- The released restic comparison reproduced the reported hard-link restore failure on v0.19.1. On Alpine its output matched snapshot size and time, so retrying with `if-changed --verify` accepted the damaged bytes and verified zero files. On macOS the first result was short and the retry recovered it. Fresh v0.20.0 restores matched the snapshot on both. The ordinary copied targets matched on both releases. [Version comparison](restic/README.md#november-26-released-version-comparison).
- The mise build passed on Linux after adding a read allowance. The cache kept returning `debug` after changing the allowed file until a declared input made the task run again. The candidate puts the distinction between read permission and input content next to the sandbox example. [Read-allowance control](mise/README.md#november-26-read-allowance-control).
- The new Dagger discussion concerns an open proposal for narrowed Git and directory API operations on the beta line. The stable Dockerfile copy remains the selected subject. [Upstream check](dagger/README.md#november-26-upstream-check).

The selection, project entries, synthesis, and distillation were reviewed against the linked receipts and pinned code. GitHub still listed the three tested stable releases on November 26. mise's v2026.11.15 release PR was open. [mise release tracking](https://github.com/jdx/mise/pull/16102) · [Exact candidate preview](candidate-preview-2026-11-26.json).

## November 29 release recheck

mise v2026.11.15 shipped November 29 at `a059d5fecc506ecd0c4b94583ad362cd91c8030b`. The released task executor, source matcher, and Landlock code changed. We ran the existing fixture on the official checksummed ARM64 musl binary in a fresh Alpine 3.23.4 guest with kernel 6.18.22. The sandbox still refused the undeclared read. A read allowance let the task run and kept returning the old output after the allowed file changed. Adding the file to `sources` made the task rebuild. For the same-size, same-time source edit, the ordinary task skipped and both content-checking modes rebuilt. These results cover the fixture's literal input paths and this Linux environment. [Release](https://github.com/jdx/mise/releases/tag/v2026.11.15) · [Released source comparison](https://github.com/jdx/mise/compare/v2026.11.14...v2026.11.15) · [Trial receipt](mise/alpine-v2026.11.15-2026-11-29.json).

Dagger v0.21.12 and restic v0.20.0 remained the latest stable releases. An open Dagger proposal responds to a report about different checkout permissions producing different cache keys. It changes the mode bits used by the stat hash. The released hash still includes the file's mode. The proposal leaves the host diff and Dockerfile copy paths exercised here outside its scope. [Dagger report](https://github.com/dagger/dagger/issues/15034) · [Proposed change](https://github.com/dagger/dagger/pull/15308/files) · [Released stat hash](https://github.com/dagger/dagger/blob/6ccf00943c1b4f065dea791b6d6ee956573fdabe/engine/filesync/hash.go#L30-L51) · [restic release](https://github.com/restic/restic/releases/tag/v0.20.0).

The advice still fits the findings. The manuscript matches preview SHA-256 `ac8519764c6771af0e6e0f506acd1dddf367dbbd9a910ad7a30ee1e47289d13f`. The site inputs used by the November 26 preview are current. The November 30 08:00 Pacific target still requires approval. The hosted workflow is `disabled_manually` and the manifest is empty. [Candidate preview](candidate-preview-2026-11-26.json) · [Hosted publisher](https://github.com/gkoreli/blog/actions/workflows/november-publication.yml).

## November 30 release window

The 08:00 Pacific target passed during the publication hold. The Monday morning check found the publisher `disabled_manually`, an empty manifest, and zero November 30 runs for workflow `408698342`. The candidate route returned 404. The OSS Radar archive and RSS returned 200 and listed #17. The reviewed #18 manuscript still matched its preview. [Hosted runs](https://github.com/gkoreli/blog/actions/workflows/november-publication.yml) · [Archive](https://gkoreli.com/oss-radar) · [RSS](https://gkoreli.com/feed.xml).

## December 11 mise follow-up

The release comparison confirmed that mise v2026.12.6 can store an artifact after an identical source rewrite with content freshness enabled. The fix operates after task execution, so the reviewed advice about declared inputs and freshness still applies. [Source rewrite comparison](mise/README.md#december-11-source-rewrite-comparison).

## December 22 release check

mise v2026.12.15 repeated the reviewed file-edit results on macOS ARM64. Its artifact cache also restored a generator's output after an identical source rewrite with content freshness enabled. [Named cases and receipt](mise/README.md#december-22-release-check).

Dagger v1.0.0 still imported the previous bytes after a same-size edit that preserved modification time. Advancing the modification time brought the new bytes into the host directory and the build. The final unfiltered copy requested a checksum for the selected file after ordinary edits in the fixture. restic v0.20.0 remained the latest stable release. The draft at that check matched the reviewed preview hash. [Stable Dagger trial](dagger/README.md#december-22-stable-release-check) · [restic release](https://github.com/restic/restic/releases/tag/v0.20.0) · [Reviewed preview](candidate-preview-2026-11-26.json).

## December 22 preview with the new terminal dependency

The ghostty-vt-js article added a WebAssembly dependency to the site's production build and changed the post renderer. An isolated checkout of the updated site installed from the frozen lockfile into a fresh package store with lifecycle scripts enabled. Workspace typecheck and validation of 41 Markdown posts passed. The 52-post build generated the exact reviewed #18 candidate and the terminal article with its WebAssembly and license notice. The preview kept the draft's November 30 date and checked #18's page, archive placement, feed, catalog, citations and social card. [Site revision](https://github.com/gkoreli/blog/commit/4bebe4d3898e5c3d9ee91961908a32b01ad66fb4) · [Preview receipt](candidate-preview-2026-12-22.json).

## December 23 restic directory conflict and review

The released restic v0.20.0 binary replaced a regular file with a same-named directory under `--overwrite never` and `--overwrite if-newer`. In both cases `--verify` checked the restored child after the replacement and the command exited successfully. Both policies preserved the destination file when the snapshot also had a regular file there. The draft now tells readers to save files that exist only in a reused target before restoring. [Source trace and fixture](restic/README.md#december-23-directory-conflict-check).

The revised candidate passed a clean frozen-lockfile install with lifecycle scripts enabled, workspace typecheck, and validation of 41 Markdown posts. The isolated 52-post build carried the new finding and advice into HTML and Markdown, and the archive, catalog, feed, citations and social card passed. The preview kept the original draft date. This receipt supersedes the earlier previews for release. [Revised candidate and source hash](candidate-preview-2026-12-23.json).

## December 24–25 release follow-up

The Linux task-cache trial on mise v2026.12.16 still distinguished permission to read a file from including its bytes in the cache key. The December 25 source comparison checked v2026.12.17. restic v0.20.0 remained the latest stable version. The proposed fix for a file blocking a directory now skips the blocked subtree, and a separate open proposal concerns reapplying directory metadata under `if-changed`. The draft at that check matched the December 23 preview. [mise trial and source check](mise/README.md#december-24-linux-sandbox-check) · [Blocked subtree proposal](https://github.com/restic/restic/pull/22301/commits/a201d43ef66098969b60bff1558e32488830a952) · [Directory metadata proposal](https://github.com/restic/restic/pull/22171).

## December 26 filename case and review

restic v0.20.0 on a case-insensitive macOS volume deleted a matching file with a differently cased name under `--delete --verify`. The process exited successfully and verified zero files. An empty target restored and verified the file. The draft adds the result and tells readers to check that the expected files are present. The mise v2026.12.18 source review found a change to `!@gitignore` in worktrees inside an ignored directory. The task-cache fixtures use literal input paths. [restic source trace and controls](restic/README.md#december-26-case-insensitive-restore-check) · [mise source matching change](https://github.com/jdx/mise/pull/17503/files).

The revised candidate built in isolation after a frozen-lockfile install that used cached package archives and reran the dependency lifecycle scripts. Workspace typecheck and validation of 41 Markdown posts passed. The 52-post build carried the new finding and advice into HTML and Markdown, and the archive, catalog, feed, citations and social card passed. This receipt supersedes the December 23 preview for release. [Revised candidate and source hash](candidate-preview-2026-12-26.json).

## December 26 hard-link follow-up

In a snapshot containing two hard-linked names, restic v0.20.0 under `never` and `if-newer` used a skipped target file as the source for the missing name. The new path held the local bytes, the existing path acquired the snapshot's mode and time, and `--verify` checked zero files. An empty target recovered both paths from the snapshot. The December 26 preview covers the current manuscript and its advice to check both presence and contents. [Source trace and six-case trial](restic/README.md#december-26-hard-links-in-the-snapshot).

## December 27 upstream follow-up

mise v2026.12.19 records whether a flake shell was selected explicitly and where it sits in the tool lookup order in the task cache key. Its derived task sandbox still requires Linux. The trials used local tasks with literal file inputs and no flake. Dagger v1.0.0 and restic v0.20.0 remain the latest stable releases. [mise release](https://github.com/jdx/mise/releases/tag/v2026.12.19) · [Flake cache paths](https://github.com/jdx/mise/commit/0ab3b66026164c44b9a7d8e9d4a15c1eb5fa327c) · [Released task sandbox gate](https://github.com/jdx/mise/blob/0390ac454c75d81dcb838089254506834998da1c/src/task/task_cache_sandbox.rs#L29-L40).

The revised restic delete proposal uses the filesystem to resolve a snapshot name missing from the directory listing, then compares the file identity against listed entries. A second proposal for the skipped hard-link source cites its author's reproductions on Linux and Windows. Both proposals are open. The released outcomes in the December 26 preview still apply. [Revised delete proposal](https://github.com/restic/restic/pull/22320/commits/378805426ee2dc03533001e6adb54ad91bc8a752) · [Hard-link issue](https://github.com/restic/restic/issues/22327) · [Second hard-link proposal](https://github.com/restic/restic/pull/22334).

## December 28 sparse restore follow-up

restic v0.20.0 kept 256 KiB of old bytes when a sparse restore wrote over a write-only file. Verification caught the mismatch at offset zero. The empty-target control recovered and verified the expected bytes. The mise v2026.12.20 source review found an environment change for tasks run in an invocation subdirectory. The cache fixtures ran in their project roots. The accepted December 26 preview covers the current manuscript. [Sparse restore trial](restic/README.md#december-28-sparse-restore-check) · [mise release](https://github.com/jdx/mise/releases/tag/v2026.12.20) · [Subdirectory environment change](https://github.com/jdx/mise/pull/17623/files).

## December 30 implementation follow-up

Dagger merged lazy reads for filtered Git workspaces and reuse of checksum-pinned HTTP downloads. The published v1.0.0 trial uses a local host import and a Dockerfile `COPY`. In restic, an open proposal would require a snapshot entry to record multiple links before the second restore pass treats it as a hard link. The December 26 preview covers the outcomes tested on the released binaries. [Dagger merge](https://github.com/dagger/dagger/pull/15683/files) · [Restic link-count proposal](https://github.com/restic/restic/pull/22342/files).

## December 31 release follow-up

Dagger v1.0.1 repeated the stale host-import result for a same-size edit with a preserved modification time. The comparison also checked Docker's and Dagger's handling of a directory included by an exception to the ignore rules. The `.dockerignore` and `COPY --exclude` routes left out the nested temporary file. The task-cache key, sandbox and source-hashing files inspected for mise v2026.12.22 changed their error handling imports and macros. Restic merged the link-count guard to its default branch, and v0.20.0 remains its latest stable release. The December 26 preview covers the current manuscript. [Dagger runtime results](dagger/README.md#december-31-dagger-v101-checks) · [mise error library change](https://github.com/jdx/mise/commit/d2aea09c280513cdd51c0010d26f1233ec997f3c) · [restic merge](https://github.com/restic/restic/pull/22342).

## Next bounded action

A catch-up needs an approved publication time. Recheck consequential upstream changes and the current build inputs before using the release procedure for the actual publication date. [Queue and recovery procedure](../../../scheduled/README.md).
