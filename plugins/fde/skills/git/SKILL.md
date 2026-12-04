---
name: git
description: Conventions and safe procedures for git work — branches, commits, syncing and rebasing, tidying history, pull requests, and undoing mistakes. Use when creating git history, opening a PR, rebasing, squashing, or recovering lost work.
---

# Git

The repository's own conventions win: check `git log --oneline -20`,
`CONTRIBUTING.md`, and any PR template first. Use the rules below when the
repository is silent.

Interactive flags (`-i`, `add -p`) do not work here; use the recipes below.

## Safety

- Look before acting: `git status`, current branch, `git log --oneline -10`.
- Find the default branch; do not assume `main`:
  `git symbolic-ref --short refs/remotes/origin/HEAD`.
- Never commit to the default branch. Create a branch first.
- Never plain `--force`. Use `--force-with-lease`, and only on a branch no one
  else has pulled.
- Never `--no-verify`, change git config, or merge a PR unless asked.
- `reset --hard`, `clean`, `checkout -- <file>`, `branch -D`, and force-push
  destroy work. Show what will be lost and get a clear go-ahead first.

## Branches

```
<type>/<spec-id>-<short-slug>      feat/003-schema-drift-guard
<type>/<short-slug>                fix/genie-space-timeout
```

Lowercase, hyphens, three to five words. `<type>` is the same as for commits.

## Commits

```
<type>(<scope>): <subject>

<body>

Spec: <spec-id> <task-ids>
```

**Type:** `feat` new capability · `fix` broken behavior · `refactor` no
behavior change · `perf` · `test` · `docs` · `build` · `ci` · `chore`.

**Scope** is the area (`ingest`, `cli`); omit it if the repo doesn't use scopes.

**Subject:**
- Imperative — completes "If applied, this commit will…" ("add", not "added").
- Aim for 50 characters, never over 72. No trailing period.
- Specific. "fix bug", "updates", "WIP", "address review" say nothing.

**Body:** blank line after the subject, wrapped at 72. Explain *why* — the diff
shows what. Skip it if the subject says everything.

**Spec trailer:** only for fde spec work. Never put the external ledger in the
commit.

**One logical change per commit.** A fix plus a reformat is two commits.

### How to commit

1. Read `git diff` and `git diff --staged`; know every line going in.
2. Stage by file name: `git add path/a path/b`. Avoid `git add -A` unless
   everything belongs. Never stage secrets, local settings, swap files, or
   build output — mention them instead.
3. Commit with a heredoc so formatting survives:

   ```bash
   git commit -F - <<'EOF'
   fix(auth): reject expired refresh tokens

   The expiry check ran after the cache lookup, so expired tokens
   were accepted until the next key rotation.
   EOF
   ```

4. If a hook fails, fix the cause and commit again.

## Sync with the default branch

Rebase your own branch; merge if the branch is shared or the repo's history
shows merge commits.

```bash
git fetch origin
git rebase origin/<default>
```

On conflict: understand both sides before resolving, `git add <file>`,
`git rebase --continue`. `git rebase --abort` gets you out. Run the tests
afterwards — a clean rebase can still break code. Push a rebased branch with
`--force-with-lease`.

## Tidy history before review

Reviewers should see a few meaningful commits, not "oops" and "fix typo".
Rewrite only commits that exist solely on your branch.

| Goal | Recipe |
| --- | --- |
| Fold a fix into an earlier commit | `git commit --fixup=<sha>` then `GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash origin/<default>` |
| Squash the branch into one | `git reset --soft $(git merge-base HEAD origin/<default>)` then commit |
| Fix the last commit | `git commit --amend` (`--no-edit` to keep the message) |
| Split the last commit | `git reset HEAD~`, then stage and commit each part |

## Pull requests

1. Branch is current with the default branch and tests pass.
2. Review the whole branch: `git log --oneline origin/<default>..HEAD`.
3. One PR, one purpose. Propose splitting unrelated work.
4. `git push -u origin HEAD`, then `gh pr create` with a heredoc body. Use the
   repo's PR template if it has one.
5. `--draft` only for unfinished work, and say what's missing.
6. Return the URL. Do not merge.

**Title:** same rules as a commit subject — `feat: reject mid-run schema
changes`. No "PR:" prefix.

**Body** — written for a reviewer who wasn't in the session:

```markdown
## Summary
1-3 bullets: the problem and what this does about it.

## Approach
How, plus any decision a reviewer would otherwise question.

## Verification
Commands run and what passed.

## Not included
Deliberate exclusions or follow-ups, with the reason. Note any PRs this
depends on.
```

Drop sections that would be empty.

## Undo

Check `git reflog -15` first; committed work is almost always recoverable.

| Situation | Fix |
| --- | --- |
| Undo last commit, keep changes | `git reset --soft HEAD~` |
| Unstage a file | `git restore --staged <file>` |
| Undo a pushed commit | `git revert <sha>` |
| Committed to the wrong branch | `git branch <new>`, then `git reset --soft HEAD~<n>` and stash or discard as the user decides |
| Rebase or reset went wrong | find the good state in `git reflog`, then `git reset --hard <sha>` (confirm first) |
