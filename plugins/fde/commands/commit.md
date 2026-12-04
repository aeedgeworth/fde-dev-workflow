---
description: Commit current changes as clean, well-described commits, optionally pushing
argument-hint: "[push] [guidance]"
allowed-tools: Bash, Read, Grep, Glob, Skill
---

# /fde:commit

Load the `git` skill and commit the current work by its rules.

1. If there is nothing to commit, say so and stop.
2. If on the default branch, create a branch first.
3. Group the changes by purpose and make one commit per group.
4. If `$ARGUMENTS` contains `push`, push with `git push -u origin HEAD`. Never
   force-push.
5. Report one line per commit (`sha subject`), anything left out and why, and
   whether it was pushed.

Treat other text in `$ARGUMENTS` as guidance on scope or wording. Do not open a
pull request; that is `/ship`.
