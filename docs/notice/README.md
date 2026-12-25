# Finish result notice

[Statechart](statechart.mmd) · [TLA+ spec](FinishNotice.tla) · TLC configurations: [current](FinishNotice.cfg), [before #20](finding-wait-takes-all.cfg)

The model follows one finish from its acceptance until someone has seen how it
ended. The stages before the end are one state here; they are in the
[finish chart](../lifecycle-finish-integration.mmd).

TLC checks two invariants:

- `CreatedNoticeIsNotLost`: a notice that was created stays readable until a command shows it. It breaks in the second configuration, where a `wl wait` for another finish takes the notice and is stopped before it prints ([Issue #20](https://github.com/yasuyuki/workspace-lifecycle-native/issues/20)).
- `NoticeOnlyAfterEnd`: no notice announces an end that is not saved.

A worker that dies after it saves the end and before it creates the notice
leaves none. This is accepted: the result is not lost, since `wl wait` and
`wl status --finish ID` still report it.

The model leaves out the Windows toast, a short command that dies between
taking a notice and printing it, and a crash during automatic retirement, which
housekeeping completes while the task's finish records remain.

Regenerate the chart with the statechart skill and its TLC runner from the
repository root. Use an empty output directory outside the checkout.

```sh
statechart docs/notice/FinishNotice.tla --config docs/notice/FinishNotice.cfg --view docs/notice/chart.mjs --out "$EVIDENCE_DIR"
```
