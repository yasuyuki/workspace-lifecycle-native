# Finish result notice

[Statechart](statechart.mmd) · [TLA+ spec](FinishNotice.tla) · [TLC configuration](FinishNotice.cfg)

The model follows one finish from its acceptance until someone has seen how it
ended. The stages before the end are one state here; they are in the
[finish chart](../lifecycle-finish-integration.mmd).

TLC checks two invariants:

- `EndedFinishGetsNotice`: a finish that ended has a notice that was shown or can still be shown. **It breaks** in two ways ([Issue #20](https://github.com/yasuyuki/workspace-lifecycle-native/issues/20)): the worker dies after it saves the end and before it creates the notice, or a `wl wait` for another finish takes the notice and is stopped before it prints.
- `NoticeOnlyAfterEnd`: no notice announces an end that is not saved.

The result itself is not lost in either case: `wl wait` and `wl status --finish ID` still report it.

The model leaves out the Windows toast, a short command that dies between
taking a notice and printing it, and a crash during automatic retirement, which
housekeeping completes while the task's finish records remain.

Regenerate the chart with the statechart skill and its TLC runner from the
repository root. Use an empty output directory outside the checkout. The
command exits 1 while an invariant breaks.

```sh
statechart docs/notice/FinishNotice.tla --config docs/notice/FinishNotice.cfg --view docs/notice/chart.mjs --out "$EVIDENCE_DIR"
```
