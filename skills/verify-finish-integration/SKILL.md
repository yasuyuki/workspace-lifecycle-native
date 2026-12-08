---
name: verify-finish-integration
description: Model-check that `wl finish` and its detached worker push only validated and CI-checked commits to the integration target, enforce holds and retirement safety, and preserve exclusive access to the shared integration worktree and exact queue ownership. Use when a change touches `wl/src/finish.rs`, `wl/src/store.rs` (`integration_lock`), or `wl/src/commands.rs` (`retire_task`).
license: MIT
---

# Verify finish and target integration (`wl`)

The rules are the commented invariants in [FinishIntegration.tla](model/FinishIntegration.tla).
When they break, two workers overwrite each other's `integrate-<target>` mid-validation
and unchecked code lands on `main`, held or unverified work integrates, dirty or
unpushed work is erased on retirement, or a caller of `wl wait` acts on an outcome
that a later step rewrites.

```sh
python -B skills/verify-finish-integration/scripts/check.py --mutants --java <java 11+> --tla2tools <tla2tools.jar of TLA+ v1.7.4>
```

`--changed` lists covered source changed since the model was last confirmed. The
model still holds when those changes stay inside `hold`, `release_hold`,
`prepare_slot`, or `reclaim_*` outside `begin`, `retire_task`, `Store::*lock*`,
and `FinishRun` / `runs/`.

## Read a result

Read a counterexample with `/statechart` on `model/FinishIntegration.tla` and the
config (or `model/FinishChart.tla` with `model/chart.cfg` for the overview), plus
`model/chart.mjs`.

1. Invariant violation: replay the path against real `wl` before changing the model or muting it.
2. Intentional contract change: confirm against code and tests, then update `EXPECTED` and the table below.
3. Mutant not caught: the guard in `wl/src/` regressed, or `MUTANTS` drifted from the spec.

## Coverage

`wl/src/finish.rs` unless named.

| Code | Model action |
| --- | --- |
| `finish()` checks, `create_run()` (`runs/<id>.json`), `accept.json` | `FinishWriteAccept` |
| `finish()` creates `queue/<target>/<ts>-<task>` | `FinishEnqueue` (split when `PreemptAccept`) |
| `housekeeping()` restart, `work()` lock and progress load | `WorkerStart` |
| `Worker::step()` `Accepted` -> `push_topic()` | `WorkerPushTopic` |
| `wait_for_turn()`, `queue_entry_task()`, `needs_queue()` | `WorkerWaitTurn` |
| `prepare()` `lock_integration()` | `WorkerPrepareAcquire` |
| `prepare()` fetch, ancestor short-circuit, merge in `integrate-<target>` | `WorkerPrepareMerge` |
| `prepare()` `.lifecycle.toml` validation under the lock | `WorkerPrepareValidate` |
| `push_target()` topic `wait_for_checks(commit)` | `WorkerCheckTopicCI` |
| `push_target()` `lock_integration()` | `WorkerPushAcquire` |
| `push_target()` hold check, fetch, tip compare, preflight, push, refetch after refusal | `WorkerPushTarget` |
| `Worker::step()` `TargetPushed` -> `leave_queue()`, `wait_for_checks(merged)` | `WorkerTargetChecks` |
| `Worker::step()` `Integrated` -> `commands.rs` `retire_task()` checks and task delete | `WorkerRetireRemoveTask` |
| `retire_task()` `write_retired_run()` | `WorkerRetireWriteRun` |
| `retire_task()` `clear_finish_files()` | `WorkerRetireCleanup` |
| `housekeeping()` / `begin()` / absent `retire_task()` -> `finalize_retired_finish_locked()` | `HousekeepingFinalizeRetire` |
| `commands.rs` `begin()` re-creating a retired task | `UserRebegin` |
| `work()` `write_run()` and durable `progress` | `WorkerWriteStage` |
| `work()` `leave_queue()` after the durable write | `WorkerLeaveQueue` |
| `wait()` and `finish_value()` `done`: `Stage::is_terminal(retire)` over `runs/<id>.json` | `IsFinal` in `TerminalRunIsFinal` |
| worker termination (locks drop, files stay) | `WorkerKill` |

Bounds: one task with one fix commit, three attempts and one external push; one
task re-begun once after retirement; two tasks with one commit and attempt each.
Left out: explicit `wl retire`, `--target` and `--base`, offload transport, `gh`
token and polling retries, a `wl hold` between `push_target`'s hold check and
`git push`, `reset_integration_worktree` failures, a refused target push
([verify-required-checks](../verify-required-checks/SKILL.md)), toasts, and
`notices/` removal races.
