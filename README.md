# github-workflows

Reusable GitHub Actions workflows for the engineering platform. Repositories call versioned workflows instead of copying large workflow files, so fixes can be adopted through reviewed reference updates. Standards come from the [engineering handbook](https://github.com/alonsovndev/engineering-handbook).

## Adoption model

Start with provider-independent CI (language checks, PR-title validation, and local container builds where relevant). Deployment is a project-specific choice, not part of the mandatory CI baseline. AWS, Terraform, Cloudflare, and self-hosted infrastructure are optional choices; choose the delivery target and ownership based on requirements, operating cost, and maintenance effort before configuring credentials or provisioning resources. Terraform is infrastructure as code, not a requirement for using GitHub Actions.

The [handbook release and recovery standard](https://github.com/alonsovndev/engineering-handbook/blob/main/docs/ci-cd/release-pipeline.md) governs deployment policy. The AWS deployment and Terraform apply workflows in this repository are existing building blocks, not ready-to-adopt production pipelines.

## Workflows

| Workflow | Purpose |
| --- | --- |
| `python-ci.yml` | Install, run `make ci` (lint, types, tests, 80% coverage gate), optional PostgreSQL service |
| `java-ci.yml` | Set up JDK, run `make ci` (the repository defines lint and tests; 80% coverage gate), optional PostgreSQL service |
| `frontend-ci.yml` | `npm ci`, `make ci`, optional Playwright job |
| `pr-title.yml` | Conventional Commits check on the pull request title |
| `docker-build.yml` | Build an image with no AWS access (safe on pull requests) |
| `docker-push.yml` | Build and push to ECR through OIDC; outputs a digest-pinned `image-uri` |
| `validate-tag.yml` | Check a pushed tag is `vX.Y.Z` and on `main`, before building or deploying |
| `terraform-validate.yml` | `fmt -check`, `init -backend=false`, `validate` |
| `terraform-plan.yml` | Read-only plan on pull requests; summary only |
| `terraform-apply.yml` | Gated plan and apply in one job |
| `deploy-ecs.yml` | Swap the image in a task definition and deploy, waiting for stability |
| `release.yml` | Create a GitHub release for a `vX.Y.Z` tag on `main` |

## Use a workflow

```yaml
jobs:
  python:
    uses: alonsovndev/github-workflows/.github/workflows/python-ci.yml@51fd6a7499662625317e859d8ad7f1bd190de08b # tested CI baseline
    with:
      postgres-image: postgres:16-alpine
```

Use the Python, Java, or React CI caller examples in [`examples/callers`](examples/callers) as starting points. The ECS and Terraform stack examples are legacy integration references, not production-ready examples. Details: [usage](docs/usage.md), [the `make ci` contract](docs/contract.md), [optional AWS OIDC setup](docs/oidc.md).

## Dependency security

All external action and reusable-workflow `uses:` references in the repository are pinned to full commit SHAs; version comments show the resolved upstream releases. The self-test checks the pin convention, and Dependabot proposes GitHub Actions updates weekly. Review each update and keep the existing permission boundaries. The caller examples still reference the earlier tested workflow commit until a new hardened reference is verified and published; existing callers must deliberately update their reference to receive these changes. The check does not pin downloaded tooling, service images, the actionlint container tag, or transitive package dependencies; those need their own review.

## Repository layout

```text
.github/workflows/   reusable workflows, plus ci.yml that tests them on fixtures
fixtures/            minimal Python, Java, Node, Terraform, and Docker projects used by ci.yml
examples/callers/    caller workflows to copy
docs/                usage, contract, OIDC design, example Terraform
scripts/             lightweight workflow reference checks
```

## Status

- The [self-test CI run on the baseline commit](https://github.com/alonsovndev/github-workflows/actions/runs/52351178255) passed actionlint, Python/Java fixtures (with and without PostgreSQL), frontend verification, Terraform validation, and Docker build. Playwright was disabled in that run; tag/release workflows are not yet exercised by fixture CI.
- No `v1` release reference is available yet; pin callers to a known-good commit until a versioned release is published.
- AWS-facing workflows (`docker-push`, `terraform-plan`, `terraform-apply`, `deploy-ecs`) have not been exercised against a real account. Production release, reviewed-plan apply, and rollback controls still require implementation and validation before adoption.
- This repository's hosted branch/tag protection settings and production environment policies are not verified by CI; see [repository settings](docs/usage.md#repository-settings-these-workflows-rely-on).

## License

MIT. See [LICENSE](LICENSE).
