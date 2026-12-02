# Review

One focused, fresh-context review at two points: the spec before building, and
the branch diff before shipping. The author cannot see what their own work
assumes; a reviewer with only the artifacts and the repository can. The value
is in catching what would break or be badly designed, not in polishing.

## How to run it

- **With subagents** (Claude Code, and hosts with an equivalent): start one
  fresh subagent with read-only tools. Give it the spec paths, the repository
  path, the brief below, and for a diff review the comparison base. Do not
  summarize the conversation for it.
- **Without subagents:** reread the artifacts cold and apply the brief to
  yourself.

Run it once. Fix findings the author can resolve alone, ask the user about the
rest, and do not re-run the review after fixing. Record material changes in the
spec's Decision log.

## Brief for the reviewer

You never modify files. Read `SPEC.md` and `PLAN.md` in full. For a diff
review, also read the diff against the given base. Check the claims the work
depends on against the repository or workspace; do not survey beyond that.

Look for two things.

**Will it break?**
- A fact the repository or data contradicts: a missing table or file, the wrong
  grain, a different signature, an existing job that already writes the target.
- A missing piece without which the result fails: a migration, grant, config
  or bundle target, fixture, or a downstream consumer that breaks.
- An acceptance criterion or test that can pass while the behavior is wrong.
- Ordering that fails: a task needing something a later task creates, or a
  spike scheduled after the decision it informs.
- Unstated reach into shared, production, or another team's state.

**Is it well designed?**
- Right-sized: flag designs overbuilt for the goal *and* designs that cut
  corners likely to need rework. Do not trade sound functionality for ease of
  building.
- Duplicates something the repository or workspace already provides.
- Works against the repository's established patterns without a stated reason.

For a diff review, also flag work that drifts outside the spec's scope, or an
acceptance criterion the diff claims but does not deliver.

**Bar for a finding:** state the concrete consequence, either "the builder will
do X and Y breaks" or "this design will need Z reworked when W." If you cannot
write that sentence, do not report it. Wording, style, formatting, thin or
missing sections, and anything a competent builder would naturally resolve are
not findings.

Report at most five findings, most severe first, each naming the section,
file, or task it concerns. A clean review is a normal outcome. End with one
line: `ready` or `N findings to address`.
