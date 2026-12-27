# Maintaining DNSProxy on GitHub

## Current repository

The `master` ruleset requires `DNSProxy PR checks` on an up-to-date branch and
blocks deletion and non-fast-forward updates. The aggregate check covers the
jobs selected for the change. CodeQL scans the C code. Potential
vulnerabilities can be reported privately. These settings were checked on
2026-11-27. [Active branch rules](https://github.com/fantuz/DNSProxy/rules) ·
[CI definitions](../.github/workflows) · [Security policy](../SECURITY.md)

The default workflow token has read access to repository contents in the main
build. Publishing jobs request write access for their release or package
operations. External Actions references use full commit SHAs. Dependabot
checks those pins and the Python protocol fixture requirements weekly.
Review upstream release notes when accepting an update.
[Dependency update configuration](../.github/dependabot.yml) ·
[GitHub Actions security guidance](https://docs.github.com/en/actions/reference/security/secure-use)

DNSProxy is a public fork. GitHub excludes forks from its community-profile
metrics. Review the contributor guide, conduct policy, reporting forms, PR
template and branch rules directly when assessing this project.
[Contributing](../CONTRIBUTING.md) ·
[GitHub community metrics](https://docs.github.com/en/rest/metrics/community)

## Homebrew formula pin

`Formula/dnsp-modern.rb` builds one published release from its tag and a fixed
commit. After each successful run of the main workflow on `master`, the
[Homebrew pin workflow](../.github/workflows/dnsp-modern-homebrew-pin.yml) asks
GitHub for the newest published, non-draft release whose assets are all
uploaded, checks that its tag names a commit on `master` whose `VERSION`
matches, and pushes one formula-only commit to `automation/homebrew-vX.Y.Z-modern`.
It never writes to `master`, because the ruleset requires `DNSProxy PR checks`.
GitHub requires a maintainer to approve workflow runs when the default
`GITHUB_TOKEN` creates or updates a pull request. A personal or app token lets
those runs start automatically; see
[GitHub's workflow-token behavior](https://docs.github.com/en/actions/concepts/security/github_token#when-github_token-triggers-workflow-runs).

| Secret `HOMEBREW_PIN_TOKEN` | Result |
| --- | --- |
| Not set | The run summary links to a ready pull request from the pin branch. Open it yourself; its checks include the `homebrew` job, which builds the formula on Apple Silicon and Intel. If automation later refreshes that open pull request, a maintainer must select **Approve workflows to run** for its new head |
| A fine-grained token or app token with **Contents** and **Pull requests** write access | The workflow uses this token for both branch pushes and pull request creation, so checks start automatically for new pull requests and later refreshes. It asks GitHub to merge the pull request when checks pass. This needs **Allow auto-merge** in the repository settings |

Merging the pin runs the workflow again, which finds the formula up to date and
deletes the branch. **Run workflow** on `master` does the same reconciliation on
demand. `python3 scripts/homebrew-pin.py check` reports a pinned tag that has moved.

## Apple Silicon capacity and retry policy

Keep native Apple Silicon required on paths that select it. The macOS package
workflow normally builds and tests the archive on `macos-26` arm64 and
`macos-15-intel`. On every even workflow attempt (2, 4, 6 and so on), the
arm64 job uses `macos-15` with the same build, signing checks and tests. Odd
attempts use `macos-26`. Intel stays on `macos-15-intel` throughout.
The Homebrew PR check builds the checkout formula on both architectures on
macOS 15. Its arm64 jobs alternate the same way, with `macos-26` on even
attempts. It also builds the pinned published formula on both architectures,
but only when the recipe, the pin tools or the Homebrew workflow change:
those two jobs compile the published tag, so a change to the app alone cannot
alter them. An Intel result does not replace any of the Apple Silicon checks.
The Homebrew checks are separate from the release gate; the native macOS archive
checks are required for publication.
[Native package workflow](../.github/workflows/dnsp-modern-macos.yml) ·
[Homebrew workflow](../.github/workflows/dnsp-modern-homebrew.yml)

If GitHub cancels an arm64 job, open the job in the **latest attempt** of the
workflow. Treat it as a capacity shortage only when GitHub reports that the job
was not acquired by a hosted runner and none of its build or test steps started.
An unexplained cancellation or failure after a step starts needs investigation;
do not label it as capacity or ignore it. For example, the arm64 leg in
[run 46864461741](https://github.com/fantuz/DNSProxy/actions/runs/46864461741)
was not acquired, while [run 47546325382](https://github.com/fantuz/DNSProxy/actions/runs/47546325382)
passed both native macOS archive checks and [run 47549770289](https://github.com/fantuz/DNSProxy/actions/runs/47549770289)
passed both arm64 Homebrew formula checks.

1. Confirm the same workflow run still targets the intended PR head or
   release revision. Use **Re-run job** for the unavailable leg; GitHub also
   reruns dependent checks. This avoids rebuilding successful, unrelated jobs.
   GitHub counts attempts for the whole workflow, and a retry of another
   job alone also advances the number. Each retry of an unavailable arm64 job
   therefore lands on the other image than the attempt before it.
   An older PR run cannot qualify a newer PR head.
2. If the hosted pool cannot start the job on retry, leave the PR or release
   pending and decide when to retry again. Do not drop the arm64 package,
   switch to Intel-only evidence, or create a tag to work around the queue.
   A larger or self-hosted native runner is a separate maintainer decision.
3. Recheck the required PR aggregate or release publish job after retry.
   If earlier artifacts are unavailable, re-run all jobs for the same validated
   revision rather than mixing artifacts from different runs. Do not move a
   published release tag.

[Re-running workflows and jobs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs) ·
[Capacity issue #123](https://github.com/fantuz/DNSProxy/issues/123)

## Intel desktop runtime pin

Current Homebrew builds no Intel bottles for GTK 4 and PyGObject. A plain
`brew install gtk4 pygobject3` on `macos-15-intel` would compile dozens of
formulae and outlive the job. On Intel, the native macOS and Homebrew workflows
therefore run [`scripts/homebrew-intel-runtime.py`](../scripts/homebrew-intel-runtime.py).
It checks out homebrew-core at one immutable commit, requires the exact `gtk4`
and `pygobject3` versions and Sonoma bottle checksums, forces bottle installation
and confirms that both were poured. The formula under test is still built from
source and tested first, and Apple Silicon still installs the current formulae.

The pin freezes CI, not users: installation instructions are unchanged and it
does not mean current Homebrew supports Intel Macs. To refresh it, choose a
homebrew-core commit whose formulae still carry a Sonoma bottle, update the
commit, versions and checksums in the script together, and run
`python3 tests/test_homebrew_intel_runtime.py`. Remove the pin when Intel runners
are no longer tested.

## Controls as the project grows

| Scale | What to check | Where the maintainer acts |
| --- | --- | --- |
| Individual maintainer | Verify account 2FA and recovery access. Check that secret scanning, push protection and Dependabot alerts are enabled for this repository. These settings require an authenticated settings review. | Account **Password and authentication**, repository **Settings → Security** |
| Several maintainers | Assign named owners for the resolver, packaging and release workflows. Once a second reviewer is available, add a PR review rule and require code-owner approval on sensitive paths. Test the release workflow against the ruleset. | [CODEOWNERS and review rules](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) |
| Wider binary and container distribution | Releases such as v4.14.0 ship SHA-256 checksums (`SHA256SUMS`). The release API still reports them as mutable (`immutable: false`). The OCI build disables provenance and SBOM output. Add verifiable attestations for release files and the published image digest, then test immutable publication, retry and verification before enabling it for the next release. | [Release](https://github.com/fantuz/DNSProxy/releases/tag/v4.14.0-modern) · [OCI build](../.github/workflows/dnsp-modern-container.yml) · [Artifact attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations) · [Immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases) |

After a release upload, the publishing job verifies GitHub’s recorded SHA-256
for every package and for the published checksum manifest. For a new release
it also matches those hashes against the tested build before promoting the
container. On a retry of a published release it checks the existing assets
against the published manifest and the expected package names. This permits
non-reproducible rebuilds while preserving the identity of published files.
[Release verifier](../scripts/verify-release-assets.py)
