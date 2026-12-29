# Using the workflows

## Reference and versioning

Call a workflow as `alonsovndev/github-workflows/.github/workflows/<name>.yml@<ref>`.

For now, use a full SHA of a tested commit (the CI examples reference a known-good baseline). There is no `v1` ref yet. Update references through reviewed pull requests rather than following `main`.

Planned versioning after a release is published:

- `@v1.2.3` identifies a specific release; prefer a full commit SHA for immutable execution, especially for privileged workflows.
- `@v1` is a moving major alias for callers that explicitly choose automatic compatible updates. It is not an immutable pin.
- Breaking changes (removed or renamed inputs, new required inputs) ship in a new major version.

Publish and move major aliases only as explicit release actions, from a commit on `main` that passed this repository's CI. Protect published version tags and never rewrite them.

## CI adoption before deployment

- Use `pull_request` targeting `main` (include title-edit events for the PR-title check) and `push` to `main`. Use short-lived branches, squash merges and PR review. Cancel stale PR runs; do not cancel an active production deploy or apply.
- Use the applicable language workflow and PR-title check. Add Docker builds only for projects with a Docker delivery profile. CI does not need cloud credentials or a deployment target.
- Keep the project's local checks and stricter coverage thresholds in its repository; see [the CI contract](contract.md).
- Select deployment separately: continuous publishing for low-risk static/docs sites when appropriate, controlled release for critical apps and libraries, reviewed apply for infrastructure, or explicit mobile distribution. AWS and Terraform are optional. Consider ongoing infrastructure and operational costs; a project can use an existing hosting provider or a self-hosted environment instead. Do not introduce a second deployment owner for one target.

Follow the [handbook's release and recovery controls](https://github.com/alonsovndev/engineering-handbook/blob/main/docs/ci-cd/release-pipeline.md). The ECS and Terraform stack examples are retained as historical integration references; do not copy them into production. The tag-triggered ECS flow rebuilds instead of promoting verified artifacts, and the Terraform apply flow does not obtain approval of the exact production plan. Neither implements the current controlled release standard.

## Visibility

The callers' repositories must be allowed to use these workflows. If this repository is private, enable Settings > Actions > General > Access > "Accessible from repositories owned by the user".

## Permissions

A called workflow cannot hold permissions its caller does not grant. `docker-push`, `terraform-plan`, `terraform-apply`, and `deploy-ecs` declare `id-token: write`, so only explicitly authorized calling jobs grant it. `release` needs `contents: write`. Language CI, tag validation, Docker build and Terraform validation need no write permissions or cloud credentials; keep untrusted PRs on unprivileged jobs and GitHub-hosted runners. Checkout does not persist the GitHub token in local Git configuration. Tag verification uses the refs fetched with `fetch-depth: 0`; release creation uses its explicit job token.

## Action dependency updates

External action references use full verified upstream commit SHAs with same-line release comments. `.github/dependabot.yml` requests weekly updates for GitHub Actions. Review the proposed upstream release, permissions and compatibility; run the repository self-test before accepting an update. Keep major upgrades separate so their compatibility can be evaluated. The example callers remain pinned to a previously tested baseline until a new hardened revision is tested on `main`; pinning the internal actions here does not automatically update other repositories. The CI check (`python3 scripts/check-action-pins.py`) checks literal `uses:` lines in the repository workflow and caller-example YAML layout; actionlint covers syntax. Review is still required: this is not a hosted enforcement policy or a full supply-chain scanner. Docker images, Terraform providers, language packages and downloaded binaries retain their own version and integrity requirements.

## Inputs worth knowing

| Workflow | Input | Default | Note |
| --- | --- | --- | --- |
| `python-ci`, `java-ci`, `frontend-ci` | `ci-command` | `make ci` | See [the contract](contract.md) |
| `python-ci` | `postgres-image` | empty | Adds a PostgreSQL service and exports `DATABASE_URL` |
| `java-ci` | `postgres-image` | empty | Adds a PostgreSQL service and exports `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` |
| `java-ci` | `java-version`, `distribution` | `17`, `temurin` | JDK installed by `actions/setup-java`; Maven is the one preinstalled on the runner, so repositories using `./mvnw` get the pinned version |
| `java-ci` | `cache-dependency-path` | `**/pom.xml` | Keys the Maven cache; the glob must match a file |
| `python-ci` | `cache-dependency-path` | `**/pyproject.toml` | Set it when the project is in a subdirectory |
| `frontend-ci` | `e2e` | `true` | Runs Playwright (chromium) in its own job |
| `docker-push` | outputs | `image-uri`, `digest` | `image-uri` is digest-pinned; pass it to `deploy-ecs` |
| `docker-build`, `docker-push` | `target` | empty | Dockerfile stage to build (for example `lambda`); empty builds the last stage |
| `docker-push` | `version-tag` | empty | Extra tag (letters, digits, `.`, `_`, `-`). The `sha-` tag is always pushed, so re-running a tag push fails if the ECR repository has immutable tags |
| `terraform-apply` | `allow-destroy` | `false` | Fails the apply when the plan deletes or replaces anything |
| `python-ci`, `java-ci` | `coverage-artifact-name` | `coverage-xml` | Set it when the workflow is called more than once in a run |
| `terraform-*` | `backend-config` | empty | `key=value` lines passed to `terraform init -backend-config` |
| `terraform-apply`, `deploy-ecs`, `docker-push` | `environment` | required | Configure required reviewers on the GitHub environment. The OIDC role trusts this environment's subject, so tag and branch pushes need no wildcard trust |
| `terraform-plan`, `terraform-apply` | `artifact-name`, `artifact-path` | empty | Downloads an artifact uploaded earlier in the calling workflow (for example a built site for the Cloudflare static-assets module) into `working-directory/artifact-path` before init. `artifact-path` is required with `artifact-name` and must not contain `..`. In `terraform-apply` the artifact comes from a job that ran before the environment approval, so reviewers approve a build they have not seen |
| `terraform-plan`, `terraform-apply` | secret `CLOUDFLARE_API_TOKEN` | not set | Optional. Used only by the plan and apply steps. Pass a read-only token to `terraform-plan`, because pull request code can read it |

## Terraform behavior

- `terraform-plan` uses a read-only role and `-lock=false`, because that role cannot write the state lock.
- Plans can contain secrets in state. The plan file is never uploaded, and the job summary lists only resource addresses and actions.
- `terraform-apply` plans and applies in one job, after the environment approval. Reviewers therefore approve before the plan exists: they review the pull request plan, and the apply refuses plans that delete or replace resources unless `allow-destroy` is set. The plan can still differ from the reviewed one if the infrastructure drifted in between.
- GitHub keeps only one pending run per concurrency group, so a newer queued apply replaces an older queued one. Terraform waits up to 5 minutes for the state lock.
- Pass non-secret variables with `var-file`. Fetch secrets inside the stack from SSM or Secrets Manager. The only secret a caller can pass is `CLOUDFLARE_API_TOKEN`, because that provider reads it from the environment. Never call the Terraform workflows from a `pull_request_target` trigger or with `secrets: inherit`, and give `terraform-plan` a read-only token.

## Repository settings these workflows rely on

Workflows cannot enforce these; apply them by hand (see the handbook's branch-protection page):

- Protect `main`, require PRs, up-to-date branches, resolved conversations, and applicable CI and PR-title checks on every PR. Choose the active verification job(s) for the project's database and E2E configuration; avoid required checks that never run due to workflow-level filters. Keep required job names unique. Require independent review for teams (solo maintainers record self-review) and block force pushes and deletion; apply protections to administrators where supported.
- Enable squash merging only (disable merge and rebase), use the PR title and description as the default squash commit message, and delete merged head branches.
- Restrict who can create release `v*` tags, and block unauthorized moves and deletion. Validate the exact candidate and required approval/evidence before controlled production delivery; a tag name or the current `validate-tag` check is not sufficient authorization. Isolated hotfixes need their own approved path, which the current tag validator does not support.
- Where deployment is chosen, configure a single deployment owner, environment-specific credentials, required reviewers and allowed deployment refs where supported. For AWS jobs using environment-bound OIDC roles, the environment subject carries no ref; restrictions are necessary to keep arbitrary branch workflows from assuming those roles. Do not enable privileged jobs on untrusted PRs. If required environment controls are unavailable, require recorded sign-off and gated credentials instead.
- Verify effective settings on each repository before claiming enforcement. See [the handbook's branch protection standard](https://github.com/alonsovndev/engineering-handbook/blob/main/docs/git/branch-protection.md).

## Preconditions

- `python-ci` caches pip by `cache-dependency-path` (default `**/pyproject.toml`); the glob must match a file. A requirements-only repository must set the input.
- `frontend-ci` uses npm: it needs `package-lock.json` and the node version file (default `.nvmrc`). It does not support pnpm or yarn.
- `frontend-ci` runs Playwright by default; set `e2e: false` if the repository has no Playwright suite.
- Callers cannot pass `TF_VAR_*` environment variables or secrets other than `CLOUDFLARE_API_TOKEN` to the Terraform workflows. Read other secrets inside the stack from SSM or Secrets Manager.
- The Terraform version default (`1.12.0`) is repeated in three workflows; keep them in step with each stack's `required_version`.
