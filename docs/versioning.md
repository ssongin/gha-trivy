# Versioning and pinning

## Calling a reusable workflow

Reusable workflows can be referenced by a release tag or commit SHA:

```yaml
uses: YOUR_ORG/gha-trivy/.github/workflows/security.yml@v1
```

For reproducible and supply-chain-sensitive builds, pin to a reviewed commit
SHA instead:

```yaml
uses: YOUR_ORG/gha-trivy/.github/workflows/security.yml@<full-commit-sha>
```

Tags such as `v1` and `master` are movable unless the repository's release and
branch protections guarantee otherwise. Review upgrades to changed inputs,
default severities, Trivy versions, permissions, or gate behavior.

## Trivy version

The workflow's `trivy_version` input controls the Trivy CLI release installed
on the runner. `latest` resolves the newest GitHub release tag at run time.
For a pinned environment, set it to a reviewed Trivy tag understood by the
repository installer.

The workflow resolves `latest` through the Trivy GitHub releases API and the
Aquasecurity installer script. Pinning both the workflow commit and Trivy
version reduces run-to-run changes.

## Repository releases

There is no workflow in this repository that is currently guaranteed to create
gha-trivy releases or tags. Consumers should use tags or commits maintained by
the repository owner, and verify they exist before updating their caller
workflows.

## Documentation workflows

The `master.yml` and `PR.yml` files in `.github/workflows` describe documentation
deployment, but they reference `./.github/workflows/publish-docs.yml`, which is
not present in this checkout. Until that workflow is added or the references
are corrected, documentation publishing from those caller workflows should not
be considered operational.
