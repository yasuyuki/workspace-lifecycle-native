---
name: verify-wl
description: Verify wl task lifecycle, slot-cache retention, or required-check gates through the real wl CLI using disposable repositories and retained evidence.
license: MIT
---

# Verify workspace-lifecycle-native (wl)

Task lifecycle: builds `wl` from the checkout into scratch and drives it against a
local bare remote with a synthetic push preflight.

```sh
python -B skills/verify-wl/scripts/verify.py --repo . --evidence-root <private dir outside the checkout> --agent "<agent and model>"
```

Required-check gates: drives a `wl` you supply against a loopback GitHub API.
On Windows, supply the CI artifact of the revision under test
([install](../../README.md#install-on-windows)); on Linux, `cargo build --locked -p wl`.

```sh
python -B skills/verify-wl/scripts/verify_required_checks.py --wl <binary> --revision <full commit> --binary-source <CI run or build command> --evidence-root <private dir outside the checkout> --agent "<agent and model>"
```

Exit 0 is a pass, including cleanup and retained evidence. The printed
`result.json` records what was proven; its `not_run` names each surface left out
and where that surface is proven instead. Report those as not proven by this run.

After changing either helper, run `python -B skills/verify-wl/scripts/test_verify.py`.
