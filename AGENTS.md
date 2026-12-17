# AGENTS.md — software-factory-canary

Throwaway repository for the platform trials of the Software Factory
([combsmith/software-factory](https://github.com/combsmith/software-factory)). Nothing here is
depended on: each trial puts one question to the real GitHub, once, and the Factory keeps what
GitHub answered as a redacted fixture in its own repository, not here.

## What is here

- Files and directories named for a trial (`p2/`, `p24/`, `p86/`, `trial/`, `p29-unrelated.txt`
  and so on), left by that trial's pull requests.
- `trial-notes/`: notes some trials add.
- `.github/workflows/`: workflows a trial needs (`p2-queue.yml`, `p42-checks.yml`, ...) and
  `engine-check.yml`, the Factory's weekly end-to-end check of its Engine.

## Rules for agents

- Run a trial from the Factory's repository, by its skill `run-a-platform-trial`, not from here.
- The repository is public, and so is everything a trial leaves in it: its runs, logs and
  artifacts. Write no secret or token into a file, a log or a pull request.
- Leave past trials' files and branches as they are; a later trial may read them.
- Approvals of pull requests here are the Maintainer's.
- Org standards: https://github.com/combsmith/.github/blob/main/AGENTS.md
