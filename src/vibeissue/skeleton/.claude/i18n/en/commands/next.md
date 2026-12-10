---
description: Take a GitHub issue all the way to a PR, inside vibeissue guardrails
argument-hint: [issue number]
---
<!-- vibeissue-guardrails: 0.2.0 -->

Work on GitHub issue #$ARGUMENTS following **exactly** these steps. Do not skip any.

1. **Read the issue**: `vibeissue show $ARGUMENTS` (if unavailable: `python scripts/github_issue.py show $ARGUMENTS`). Then read `.claude/GUARDRAILS.md` and `LESSONS.md`.
2. **Explore** only the code needed to understand the issue. Do not edit anything yet.
3. **Plan**: copy `.claude/task/PLAN.template.md` to `.claude/task/PLAN.md` and fill it in.
   - `## Files`: ONLY the files you will touch.
   - If the issue is ambiguous, write your questions under `## Notes`, post them on the issue (`vibeissue comment $ARGUMENTS --body "..."`) and **stop**.
   - If it needs more than ~10 files, propose splitting the issue and stop.
4. **Branch**: `git switch -c issue-$ARGUMENTS`.
5. **Red test**: write the test that proves the bug or the feature and run it: it must fail.
6. **Implement** the smallest change that makes it pass.
7. **Verify** with the detected commands (`python .claude/hooks/detect.py`). Check criteria `[x]` only after actually verifying them.
8. **Lessons**: if you made a mistake you could repeat, add one line to `LESSONS.md`.
9. **Commit**: `git add -A && git commit -m "fix: <summary> (Fixes #$ARGUMENTS)"` (use `feat:` for features).
10. **PR**: `git push -u origin issue-$ARGUMENTS`, then
    - if available `vibeissue pr-create --head issue-$ARGUMENTS --title "<title>" --body "Closes #$ARGUMENTS"`;
    - otherwise `gh pr create --fill --body "Closes #$ARGUMENTS"`;
    - otherwise give the user `https://github.com/<owner>/<repo>/compare/issue-$ARGUMENTS`.
11. **Comment on the issue** with a 3-line summary: what changed, how it was verified, PR link.
12. Delete `.claude/task/PLAN.md` only after the PR is open.
