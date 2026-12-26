# restic and partially changed restore targets

restic v0.20.0, tag commit `9c88ff768f10c192dc6a87619a65a16374080e33`, rewrites a changed, hard-linked target in full. A user of older versions reported damaged byte ranges when pre-seeding a restore from an earlier one using hard links. The maintainers found that the restorer recorded matching chunks from the old file before the writer replaced that file. The fix clears those matches when the file needs restoration and has multiple links. A new file then receives every chunk. [Release](https://github.com/restic/restic/releases/tag/v0.20.0) · [User report](https://github.com/restic/restic/issues/22085) · [Fix and upstream test](https://github.com/restic/restic/pull/22086) · [BSD-2-Clause license](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/LICENSE).

## Release trial

One local backup repository held two versions of a synthetic 8 MiB file and an unchanged labels file. Seven of the eight stored data chunks were shared between snapshots. The fixture restored the earlier version, made a conventional copy and a hard-linked copy of the restore, then restored the newer snapshot over each using `--overwrite if-changed`. The checks compare the whole file's SHA-256 and whether its inode is still shared with the earlier restore. This ran on macOS 27.2 ARM64. The official `.bz2` asset matched SHA-256 `0962c515acd9fb6937a658e9d8505200f72a6a0c6a2d334c0290b8002377dfb7`. [Fixture](restore_links_trial.py) · [Results](macos-2026-11-24.json).

Both targets matched the newer snapshot's expected bytes. In the hard-linked target, the changed file received its own inode, the unchanged labels kept their link to the earlier restore, and the earlier bytes stayed intact. An initial attempt passed a tree ID to `restic cat tree`. The released command expects a snapshot and subfolder. The first run stopped at that metadata check, and the accepted run used a fresh repository and `snapshot:/src`.

The earlier report describes files with the expected size and modification time and damaged contents. A whole-file hash verifies the result of a restore. The trial covers one local repository and one filesystem. The report's network-backed repository and NFS destination describe a separate environment.

## November 25 incremental backup control

The default incremental backup classified an unchanged repeat as one unmodified file and added zero data blobs. We then changed the source to `edition-B` with the same size, modification time, and inode. Its `ctime` advanced. The next ordinary backup reported one changed file and added one data blob. Reading the file from that snapshot gave `edition-B`, matching a forced reread. The default and forced results agree on both Linux and macOS ARM64. [Linux evidence](../mtime-alpine-2026-11-25.json) · [macOS evidence](../mtime-macos-2026-11-25.json).

The archiver can reuse a prior file's blob list when metadata matches and the repository still has those blobs. Its default regular-file comparison includes `ctime` and inode alongside size and modification time. This check concerns a local Unix file edit and a default backup configuration. The Linux ARM64 release archive matched SHA-256 `1188daded239bccb5952a01d2ad33e77a0d3dc34f9d9fc1e7fdda618d44938ef`. [Reuse branch](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/archiver/archiver.go#L523-L546) · [Metadata comparison](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/archiver/archiver.go#L632-L659) · [Fixture](../mtime_inputs_trial.py).

### Existing restore target control

Separate restore destinations began with `edition-B` in the target and its hard-linked peer. The local snapshot contained `edition-A` at the same size. Every invocation passed `--verify`. [Fixture](../destination_reuse_trial.py) · [Linux receipt](../destination-alpine-2026-11-25.json) · [macOS receipt](../destination-macos-2026-11-25.json).

| Restore policy and target | Target afterwards | Files verified | Hard link still shared |
| --- | --- | ---: | --- |
| `if-changed`, size and modification time match the snapshot | `edition-B` | 0 | Yes |
| `if-changed`, target modification time advanced | `edition-A` | 1 | No |
| `always`, size and modification time match the snapshot | `edition-A` | 1 | No |

The peer remained `edition-B` in every case, and the two ARM64 platforms agreed. The `if-changed` path treats matching size and modification time as sufficient. Its verification pass visits files recorded as content restores and skips metadata-only work. The number of files verified describes that set. [Matching size and time](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer.go#L734-L769) · [Verification file selection](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer.go#L645-L682).

## November 26 released-version comparison

The baseline was v0.19.1 at `6aa3a516ce654808a1f28f9fa21e9b7c8e6e90bf`. Both official ARM64 release archives matched the publisher's SHA-256 list. On each platform the script used v0.19.1 to prepare one local repository with two snapshots of a seeded 8 MiB file after a seven-byte edit. Both binaries restored the same newer snapshot over fresh copies of the earlier restore. It checked whole-file SHA-256, size, modification time, shared inode and the earlier copy after each run. The snapshots shared four of five chunks on Alpine and three of four on macOS. [Baseline tag and checksums](https://github.com/restic/restic/releases/tag/v0.19.1) · [Fixture](compare_hard_link_restores.py) · [Alpine](comparison-alpine-2026-11-26.json) · [macOS](comparison-macos-2026-11-26.json).

| Target and check | v0.19.1 on Alpine | v0.19.1 on macOS | v0.20.0 on both |
| --- | --- | --- | --- |
| Ordinary copied target with `if-changed` | Matched snapshot | Matched snapshot | Matched snapshot |
| Hard-linked target with `if-changed` | Exit 0, all 8,388,608 bytes present, 6,364,482 zeros | Exit 0, 7,296,064 bytes with a different hash | Matched snapshot |
| Fresh hard-linked target with `if-changed --verify` | Exit 1 | Exit 1 | Matched snapshot, one file verified |
| Retry of the earlier hard-linked target with `if-changed --verify` | Exit 0, same damaged hash, zero files verified | Restored the short file, one file verified | Earlier result matched, zero files verified |

On Alpine, an `always --verify` retry on the v0.19.1 target restored the correct hash and verified one file. The original restore remained byte-identical after every call. The unchanged labels file kept its link to the original across the hard-linked cases. Independent repository initialization produced different chunk boundaries on the two platforms. The comparison is over local synthetic data on Alpine 3.23.4 and macOS ARM64. The user's S3 and NFS workflow is reported separately. [User report](https://github.com/restic/restic/issues/22085) · [Changed restore branch and regression test](https://github.com/restic/restic/pull/22086/files).

## December 23 directory conflict check

A user reported that restic v0.20.0 replaced an existing file with a directory from the snapshot under `--overwrite never` and `--overwrite if-newer`. We ran the published macOS ARM64 binary against a disposable local repository. The snapshot entry was dated January 1 and the destination file February 1, both in 2024. We checked the stored snapshot timestamps and the resulting bytes. [User report](https://github.com/restic/restic/issues/22299) · [Fixture](restore_directory_conflict.py) · [Seven-case receipt](restore-directory-macos-2026-12-23.json).

With either policy, the directory replaced the newer file and the command exited successfully after verifying its restored child. A `--dry-run` with `never` preserved the file and exited with a child-path error. With a regular file at that path in the snapshot, both policies preserved the existing file and verified zero. The `always` control wrote and verified the snapshot file. A restore into an empty target under `never` created the directory and verified the child.

The released first pass creates directories through `ensureDir`, which removes a blocking file without consulting the overwrite policy. The ordinary file path calls `shouldOverwrite`. An open proposal adds the policy check to directory creation and guards the later metadata pass. For a restore into an existing target, preserve any files that exist only there before starting. [Released directory creation](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer.go#L347-L365) · [First pass](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer.go#L399-L417) · [File overwrite decision](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer.go#L588-L633) · [Proposed fix](https://github.com/restic/restic/pull/22301/files).

## December 26 case-insensitive restore check

The v0.20.0 macOS ARM64 binary ran on a filesystem where both spellings of `Inventory.txt` named the same inode. The snapshot used `Inventory.txt`, and the target held `inventory.txt` with matching bytes and modification time. Under `--overwrite if-changed --delete --verify`, restic skipped content restoration, deleted the existing file, verified zero files and exited successfully. The default overwrite policy gave the same result with matching bytes and a later modification time. In the dry run restic reported both the unchanged snapshot file and deletion of the lowercase name. [User report](https://github.com/restic/restic/issues/22319) · [Fixture](restore_name_case_trial.py) · [Seven-case receipt](restore-name-case-macos-2026-12-26.json).

The file stayed when its spelling matched exactly or when the command omitted `--delete`. With changed bytes and time, restic tried to restore the content, deleted the file and then hit a missing-file error in verification. An empty target restored and verified one file. A final `restic dump` still returned the snapshot bytes.

During restore, the filesystem resolves the snapshot name to the existing file. The later delete pass compares directory entries with their exact spelling on macOS. The open proposal changes that comparison to account for how the target filesystem treats names. [Released delete pass](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer.go#L491-L549) · [Unix filename comparison](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer_unix.go#L3-L9) · [Proposed fix](https://github.com/restic/restic/pull/22320/files).

## December 26 hard links in the snapshot

A separate report concerns hard links stored in the snapshot. We backed up two names for one file and restored with the v0.20.0 macOS ARM64 binary into a target where only the first name existed. That file had different contents, mode `0600` and a later modification time. Under `never` and `if-newer`, restic linked the missing second name to the local file. Both names read the local bytes, and both acquired the snapshot mode `0640` and modification time. Each restore exited successfully and verified zero files. [Report and proposed fix](https://github.com/restic/restic/pull/22321) · [Fixture](restore_skipped_hardlink_trial.py) · [Six-case receipt](restore-skipped-hardlink-macos-2026-12-26.json).

When the snapshot held independent files, `never` left the existing file intact and restored the missing one from the snapshot. When only the second name existed, `never` kept it separate and restored the first from the snapshot. The `always` and empty-target controls recovered both names with the expected bytes and shared inode. A final `restic dump` read the original bytes at both snapshot paths.

The first traversal selects a source for the hard-link group before checking whether the overwrite policy will restore it. The second traversal links the missing path to that source and sets metadata on the shared inode. The verification pass visits files tracked for content restoration. The proposed patch selects a link source after the overwrite check. [First traversal](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer.go#L420-L449) · [Link creation and metadata](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer.go#L331-L344) · [Verification selection](https://github.com/restic/restic/blob/9c88ff768f10c192dc6a87619a65a16374080e33/internal/restorer/restorer.go#L669-L681) · [Proposed change](https://github.com/restic/restic/pull/22321/files).
