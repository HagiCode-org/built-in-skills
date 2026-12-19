---
name: repo-workflow
description: "Use before the first edit of a file in any repository of a MonoSpecs project (a repository listed in `.hagicode/monospecs.yaml`), and again before committing, pushing, creating a branch, opening a pull request or syncing a remote there, by Super Commit or by plain git. Reads the repository's workflow form (its `workflow` setting for the `hagicode-extend` kit) and gives the process for that form: where to push, what never to do, which forms allow no edit at all. Triggers on edit, modify, change code, start a task, commit, push, pull request, branch, git workflow, workflow form, 修改, 改代码, 开始任务, 提交, 提交代码, 提交并推送, 推送到远端, 提交前, 推送前, 工作流形态."
---

# Repo workflow

Each repository can carry a **workflow form**: how the user works with that repository's Git. A repository declares it in its own `.hagicode/project.yaml`, and each repository speaks only for itself, so two repositories in one session can have two different forms:

```yaml
skillKits:
  - hagicode-extend: { workflow: local-hub-source }
``` Check it before you first change a file in a repository, not only when you commit: some forms allow no edit, or no edit on the shared branch, and by commit time the change already exists. Following the form means you follow the user's real process instead of guessing from the Git state.

## Before the first edit, and again before you commit or push

1. Read the repository's `workflow` setting from the `<kit_scope kit="hagicode-extend">` list in the system message: one line per repository, such as `- repos/web: workflow=local-hub-source`. Use the line of the repository you are about to change, and repeat the check for each repository when a task changes several. When the session gives no such list (an older server), read the repository's `metadata.workflow` in `.hagicode/monospecs.yaml` instead.
2. Find its form in the table below. Never do what the "Never" column lists, edits included. At the end of the task follow the "Commit and push" column.
3. Compare the form with the Git state (`git remote -v`, the current branch). Stop and ask the user, without editing, committing or pushing, when:
   - the repository is not listed or has no `workflow` setting (and, with an older server, no `metadata.workflow`);
   - the name is not in the table;
   - the Git state contradicts the form, for example the form says commits go to `origin` and the clone has no `origin`, or the form needs an `upstream` remote and there is none.
4. Read-only work (status, log, diff, fetch) never needs this check.

How the user prepares a working copy for a task (a separate working tree, a new branch, syncing the default branch first) is the user's own workflow and is not defined here. Do what the user's skill or request says; this skill never adds or forbids such a step.

A request from the user that names a branch, remote or flow explicitly wins over the form, but tell the user when it differs from what the form says. If the user has a skill of their own that describes their Git workflow (host names, extra steps, exceptions), read it as well. It adds to this table; where the two disagree, the user's skill wins.

The setting is one string and is read-only for you. Setting or changing it is an edit of the repository's `.hagicode/project.yaml` (or, for the older label, of `.hagicode/monospecs.yaml` with the `monospecs` skill), and only when the user asked. The names below are the whole set. Do not invent a name and do not map one name to another.

## Terms

- **local hub**: the user's own Git server (a self-hosted Git server). It is the working remote and relays to the public host.
- **public host**: the shared service where the project is also published (GitHub, GitLab and the like).
- **upstream**: somebody else's repository that a fork follows.
- **default branch**: the branch the repository publishes from. Read it from the repository, do not assume `main`.

## Forms

| Name | The form | Commit and push | Never |
| --- | --- | --- | --- |
| `local-hub-source` | The local hub is the source. It relays everything to the public host. Nobody else writes to the public host. | Commit on the default branch, `git push origin <default-branch>`. The hub carries it to the public host. | Push to the public-host remote yourself; force-push. |
| `local-hub-source-2way` | As above, and a bot also commits to the public host's default branch. The hub merges both ways. | `git pull --rebase origin <default-branch>`, then push. After a relay conflict, merge the public default branch into the clone, fix it, push to `origin`. | Force-push; push to the public-host remote yourself. |
| `local-hub-source-fork` | A fork with our own changes. The hub is the source, `upstream` is the external repository. | Push to `origin` as above. To bring upstream in: fetch `upstream`, merge it into the current branch, push to `origin`. | Rebase history that is already on the hub; push to `upstream`. |
| `public-source` | Other people write to the public host's default branch. `origin` is the public host and the hub only holds a read-only copy. | Commit and push to `origin`, which is the public host. | Push to the hub copy. |
| `readonly-clone` | Somebody else's repository with no commits of ours. | No edits and no commits. To contribute, fork it first, which makes it `local-hub-source-fork`. | Any edit, commit or push. |
| `own-branch` | Somebody else maintains it. We keep a branch of our own next to theirs. | Work and push only on the own branch. Bring their work in by updating the shared branch, then merge it into the own branch. | Edit or commit on the shared branch. |
| `nested` | A clone or submodule inside another repository. | Leave remotes and `.gitmodules` as they are. Work on it in its own repository if it is ours. | Rewrite its remote or its submodule URL. |
| `unmanaged` | The user chose to leave it alone. | No rule. Ask. | Assume any other form. |

Facts that usually tell the forms apart: where `origin` points (hub or public host), whether `upstream` and a public-host remote exist, whether a relay workflow runs on the hub, and whether other people or only bots write to the public host.

This skill changes nothing by itself. Commit, push or publish only when the user asked for it.
