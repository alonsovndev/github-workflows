# The `make ci` contract

The handbook requires every repository to expose the same entry points, and `make ci` must run exactly what CI runs. The language workflows therefore do not hard-code lint, type, or test commands. They set up the toolchain, install, and run `ci-command` (default `make ci`).

## What `make ci` must do

| Stack | Must include |
| --- | --- |
| Python | Ruff check and format check, type check, pytest with the coverage gate (`fail_under = 80` in `pyproject.toml` or `--cov-fail-under=80`) |
| Java (Maven) | Format check and lint as the repository defines them, tests, and the JaCoCo gate (`LINE` `COVEREDRATIO` minimum `0.80` in `pom.xml`, bound to `verify`) |
| Frontend | Prettier check, ESLint with zero warnings, `tsc --noEmit`, `vitest run --coverage` with `coverage.thresholds.lines: 80`, build |

The overall line-coverage gate is a minimum of 80%, not a universal target to replace stricter gates. Preserve stricter repository-specific thresholds. Follow the [handbook's coverage standard](https://github.com/alonsovndev/engineering-handbook/blob/main/docs/testing/coverage-gate.md), including higher review targets for critical paths. The gate lives in the repository's configuration, so lowering it is a visible, reviewable change that needs an ADR update. These workflows execute the command and propagate its failure; they do not independently inspect or enforce the threshold. Verify that the consuming repository implements all required checks before adopting the workflow.

The minimal fixtures (`fixtures/python-app`, `fixtures/java-app`, `fixtures/node-app`) exercise reusable workflow execution; they are not complete production quality-gate examples. See `template-react-vite` and `template-api-java` for application-level check configuration. Documentation-only and other project types follow their own handbook-appropriate quality gates.

## Alternatives

A repository without a Makefile can set `ci-command` to its equivalent local verification command (for example, a project-owned script running all required checks). Prefer adding the Makefile for application repositories. Overrides must preserve lint, types, tests, coverage, build and any other applicable project gates; do not use an override to silently bypass checks or lower coverage.

## Preconditions

See [usage](usage.md#preconditions) for the files each workflow expects (lockfile, node version file, pyproject glob).

## Install step

`java-ci` has no install step: Maven resolves dependencies during `ci-command`. `python-ci` runs `install-command` (default `pip install -e .[dev]`) before the checks. `frontend-ci` runs `npm ci --ignore-scripts`, so Husky hooks are not installed on CI.
