# Offload directory

[Statechart](statechart.mmd) · [TLA+ spec](OffloadDirectory.tla) · TLC configurations: [one clone](OneClone.cfg), [two clones](TwoClones.cfg), [before #20](finding-shared-name.cfg)

The model follows two finishes for one target whose `any` validation steps run
on the offload host. The integration lock keeps two finishes of one clone apart.
Two clones have no common lock, so the directory's name identifies the clone.

TLC checks `ValidatesItsOwnCommit`: a finish passes validation only on the files
of its own commit. It holds for one clone and for two; the statechart draws two clones.
It breaks in the third configuration, where clones with the same folder name
share a directory ([Issue #20](https://github.com/yasuyuki/workspace-lifecycle-native/issues/20)).

The model leaves out a step that is still running when its directory is
replaced, and steps of a stopped worker that keep running on the offload host.

Regenerate the chart with the statechart skill and its TLC runner from the
repository root. Use an empty output directory outside the checkout.

```sh
statechart docs/offload/OffloadDirectory.tla --config docs/offload/TwoClones.cfg --view docs/offload/chart.mjs --out "$EVIDENCE_DIR"
```
