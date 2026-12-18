# DNSProxy engineering practices

This agreement applies to contributors, maintainers and coding agents. Use it for
planning and review. Record any exception, its reason, the risk and how to verify
the alternative in the PR.

## Project profile

DNSProxy accepts DNS over UDP and persistent TCP, applies local policy and
forwards eligible questions over HTTPS. Work from `master`. The supported
resolver is [dnsp-modern.c](../dnsp-modern.c), built by [modern.mk](../modern.mk).
Keep the retired `dnsp-h2` sources out of the build. Use
[dnsp-platform.h](../dnsp-platform.h) for portability and
[dnsp-service.h](../dnsp-service.h) for service integration.

- Start on unprivileged loopback port 5300. Keep metrics on IPv4 loopback
  even when the DNS listener changes. Test firewall, service and system DNS
  changes on a disposable host with the previous settings recorded. Verify
  restoration after a failed start, upgrade and uninstall.
- Validate wire lengths, compression pointers and section boundaries before
  copying or caching. Preserve each client's ID, question and UDP size limit
  when requests share upstream work. Distinct IDs may complete out of order
  on a [TCP session](TCP_SESSIONS.md). A reused ID waits until the previous
  reply has been written. Test fragmented reads, short writes and reconnects.
- Keep [domain policy](BLOCKLISTS.md) separate from client network admission.
  Confirm that a blocked question never reaches either upstream. Preserve
  default subnet and cookie stripping on eligible unsigned packets and the
  exceptions for signed messages and non-final OPT records. Keep private
  names, client addresses and payloads out of shared traces.
- Preserve hostname and certificate checks even with pinned bootstrap
  addresses. [Failover and hedging](UPSTREAM_FAILOVER.md) can disclose a
  query to two operators. Keep them explicit, restrict replay to eligible
  questions and share the original deadline. Never retry a valid DNS
  `SERVFAIL` as a transport error. A certificate rejection must remain visible.

## Checks for this project

Use a C11 compiler, Make, pkg-config, libcurl development files, pthreads,
Python 3 and the OpenSSL CLI for local TLS fixtures. From the repository
root, build first and select the relevant loopback tests.

```sh
make -f modern.mk dnsp-modern
python3 tests/test_modern.py
python3 tests/test_hedging.py
python3 tests/test_policy.py
```

Run `make -f modern.mk modern-check` for the resolver suite. On dual-stack
hosts set `DNSP_REQUIRE_IPV6=1` to catch missing coverage. For parser work,
run `make -f modern.mk modern-fuzz FUZZ_SECONDS=30` with Clang, libFuzzer
and sanitizer runtimes. See [C maintenance](C_MAINTENANCE.md). The
[PR workflow](../.github/workflows/dnsp-modern.yml) selects platform,
protocol and packaging jobs by changed paths. Check `DNSProxy PR checks`
on the proposed merge and identify which jobs actually ran.

## Evidence and delivery

Exercise a late primary after a backup wins. Expect one reply, released
transfer slots and no backup entry in the primary answer cache. With
`--serve-stale` enabled, verify upstream exhaustion, a bounded stale window,
cleared AD and replacement on recovery. Saturate one source and check
another still receives service.

For [benchmarks](../bench/README.md), separate cold queries, cache hits
and coalesced requests. Record negotiated HTTP version, libcurl build,
query mix, concurrency, completed queries per second, tail latency, losses,
response codes and upstream attempts. An HTTP/3 preference can fall back
to TCP. Confirm the negotiated protocol before attributing a result.

Check the [release plan](../scripts/ci-release-plan.sh) before merging.
A new `VERSION` on `master` can publish `vX.Y.Z-modern`. Align
`docs/releases/X.Y.Z.md`, executable version and package metadata.
Verify uploaded assets against `SHA256SUMS`, the container revision and
digest, then the separate [Homebrew pin](GITHUB-MAINTENANCE.md).

## From a request to a review

1. Check the existing issue, open PRs, local changes and current `master`.
   Name the affected boundary, expected result and recovery plan. Protect
   unfinished edits. Reproduce a defect with the smallest shareable fixture
   and keep a regression that fails on the previous behavior.
2. Use one focused branch and PR per requested change in this repository.
   Keep an integrated request in reviewable commits. Reuse an existing PR
   when asked. Preserve history and never push directly to `master`.
3. Run the focused tests, relevant lint and `git diff --check`. When remote
   work is authorized, commit and push the first coherent tested change
   and open a draft PR. Save the branch, URL and exact head SHA. If blocked,
   retain a local patch or bundle and explain what prevented the push.
4. Keep related issues current within the agreed scope. Record what is fixed,
   outstanding criteria and a follow-up owner or issue. Close only after
   merge and verified acceptance, with authorization. Keep a partial fix open
   or link the explicitly agreed narrower follow-up.

## Safe changes and useful measurements

- Follow [the security policy](../SECURITY.md). Keep unresolved exploit details,
  reproductions, credentials, private inputs and identifying logs out of
  public reports. Use synthetic or approved fixtures, record provenance
   and review license terms before redistribution. Add a boundary regression
   for security fixes and keep sensitive reproductions private.
- Bound individual inputs and total queued or concurrent work. Reserve
  capacity before allocating. Test the limit and one over, a timeout,
  cancellation and failure. Confirm resources return to baseline, including
  workers, file handles, temporary files and reservations.
- Compare a retained release or commit on the same fixture, toolchain and
  hardware. Record workload, duration, warm-up, median and tail or range,
  failures and correctness alongside speed. Use small local probes and
  reproducible CI runs for broad comparisons. Retain sanitized raw results.
- Keep user-facing defaults, examples, errors, recovery and support claims
  aligned with the behavior. For interface changes check keyboard access,
  narrow layouts and unavailable or stale state.

## Review and release gates

- Use GitHub Actions for the broader matrix. Check that each required job
  covers the current head or its current proposed merge with the target.
  After a branch update, recheck the revision, results and review threads.
  Require passing results before merge. Explain missing, skipped or blocked
  checks. Diagnose failures before retrying only affected jobs. Keep the
  original failure and the retest. Batch related changes before expensive
  platform builds, especially on scarce macOS runners.
- For guidance-only edits, check links, examples, entry points and the PR
  template. The [guidance check](../.github/workflows/practice-links.yml)
  checks those files for structure and local references. Reviewers verify
  the substance. An editorial change grants no new product qualification.
- Review the complete diff against the current base. Resolve unexpected
  deletions, dependency changes and conflicts. Preserve both histories
  when supported. After an authorized merge compare the landed tree and
  intended changes against the reviewed revision and any intervening work.
- Merge, version, tag and publish only within the request and after the
  applicable gates pass. Check automatic release triggers first. Use
  least-privilege jobs and immutable action revisions. Tie verified artifacts
  to the tag commit, check published hashes and install or upgrade on the
  claimed targets. Preserve existing published bytes and report gaps.

## Evidence to leave behind

Record the tested SHA, environment, command or fixture, expected result,
actual result and remaining limits. Distinguish review, automated tests,
replay, packaged execution and real operation. A sustained-load claim
needs a duration, workload and failure criteria. Mark unrun checks
**NOT RUN** with a reason. Link the issue, CI result or sanitized record.

### Example acceptance test

Delay the primary until after the backup returns. Record client replies, upstream
attempts, cache effects, elapsed time and remaining transfer slots.
