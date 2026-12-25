# Offload directory

[Statechart](statechart.mmd) · [TLA+ spec](OffloadDirectory.tla) · TLC configurations: [one clone](OneClone.cfg), [two clones](TwoClones.cfg)

The model follows two finishes whose `any` validation steps use the same
directory on the offload host. The directory is named after the main checkout's
folder and the target, so clones with the same folder name share it, while the
integration lock belongs to one clone.

TLC checks `ValidatesItsOwnCommit`: a finish passes validation only on the files
of its own commit. It holds for two finishes in one clone. **It breaks** for two
clones ([Issue #20](https://github.com/yasuyuki/workspace-lifecycle-native/issues/20));
the statechart draws that case.

The model leaves out a step that is still running when its directory is
replaced, and steps of a stopped worker that keep running on the offload host.

Regenerate the chart with the statechart skill and its TLC runner from the
repository root. Use an empty output directory outside the checkout. The
command exits 1 while the invariant breaks.

```sh
statechart docs/offload/OffloadDirectory.tla --config docs/offload/TwoClones.cfg --view docs/offload/chart.mjs --out "$EVIDENCE_DIR"
```
