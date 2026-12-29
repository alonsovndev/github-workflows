# Contributing

1. Branch from updated `main`: `feat/<short-desc>`, `fix/<short-desc>`, or `chore/<short-desc>`.
2. Change a workflow, its fixture or example, and its docs together.
3. Run `python3 scripts/check-action-pins.py`, actionlint and the fixture checks listed in [AGENTS.md](AGENTS.md). Verify external action commits originate in the upstream repository and review Dependabot updates before merging.
4. Commit with [Conventional Commits](https://www.conventionalcommits.org/), for example `feat(python-ci): add cache input`.
5. Open a pull request into `main` with a Conventional Commit title. After required CI and review, squash and merge; start new work from updated `main`. Follow repository-configured remote branch cleanup.

Renaming an input, removing one, or adding a required one breaks existing callers. Make it additive, or plan a new major version. Keep provider-independent CI usable without cloud credentials; optional deployment changes must follow the [handbook's release and recovery standard](https://github.com/alonsovndev/engineering-handbook/blob/main/docs/ci-cd/release-pipeline.md).
