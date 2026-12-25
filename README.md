# workspace-lifecycle-native

Native replacement for workspace-lifecycle, designed for Windows process-start cost.

`probe/` and `.github/workflows/probe.yml` measure process start, git and in-process gix reads on GitHub runners. The numbers drive the design.

## Install on Windows

Each push builds `wl.exe` in the `ci` workflow and keeps it as the artifact `wl-windows-x64`. To take the build of an exact commit:

```
gh run download --repo yasuyuki/workspace-lifecycle-native --name wl-windows-x64 <run id of the ci workflow for that commit>
```

`wl` reads the push policy and the WSL offload from `%LOCALAPPDATA%\wl\config.json`:

```json
{
  "push_policy": "<private policy path>",
  "offload": { "prefix": ["wsl.exe", "-d", "<distro>", "-u", "<offload user>", "-e"], "root": "/home/<offload user>/wl-offload" }
}
```

## Verification

- [Cross-tool statechart and TLA+ model](docs/cross-tool/README.md) for retirement, Issue closing, and legacy install dependencies.
- [Retirement and abandonment statechart and TLA+ model](docs/retire/README.md) for `retire --abandon`.
- [Finish result notice statechart and TLA+ model](docs/notice/README.md) and [offload directory statechart and TLA+ model](docs/offload/README.md). Each has a rule that breaks today (#20).
- Statecharts: [task lifecycle](docs/lifecycle-statechart.mmd), [finish and target integration](docs/lifecycle-finish-integration.mmd), [slot and claim lifecycle](docs/lifecycle-slot-claims.mmd), and [required checks](docs/lifecycle-required-checks.mmd).
- Live CLI checks, each with `--help`: [verify.py](skills/verify-wl/scripts/verify.py) builds and drives `wl` on disposable repos; [verify_required_checks.py](skills/verify-wl/scripts/verify_required_checks.py) drives a supplied `wl` against a loopback GitHub API.
- TLA+ model checks of the code, each `scripts/check.py --mutants` with `--changed` for covered source changed since the last confirmation: [finish integration](skills/verify-finish-integration/), [slot claims](skills/verify-slot-claims/), and [required checks](skills/verify-required-checks/).
