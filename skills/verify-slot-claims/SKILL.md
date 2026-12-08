---
name: verify-slot-claims
description: Model-check that `wl begin`, `wl retire`, `__prepare-slot`, and `housekeeping()` manage `slots/<n>.claim`, `tasks/<task>.json`, per-task locks, and `#prepare` claims safely without orphan claim leaks, duplicate slot claims, cross-task slot collisions, or unsafe retirement. Use when a change touches `wl/src/commands.rs`, `wl/src/store.rs`, `wl/src/finish.rs` (`housekeeping`), or `wl/src/model.rs`.
license: MIT
---

# Verify slot and claim lifecycle (`wl`)

The rules are the commented invariants in [SlotClaims.tla](model/SlotClaims.tla).
When they break, leaked `.claim` or `#prepare` files remove slots from the pool,
`begin` / `retire` races switch another task's slot mid-edit, retirements collide
on `retirement_order` or skip the oldest retired slot, or dirty, unpublished or
held work is erased on retirement.

```sh
python -B skills/verify-slot-claims/scripts/check.py --mutants --java <java 11+> --tla2tools <tla2tools.jar of TLA+ v1.7.4>
```

`--changed` lists covered source changed since the model was last confirmed. The
model still holds when those changes stay inside `hold`, `release_hold`,
`status`, or `Worker` internals outside `housekeeping` and `finish_status`.

## Read a result

Read a counterexample with `/statechart` on `model/SlotClaims.tla` and the config
(or `model/SlotChart.tla` with `model/chart.cfg` for the overview), plus
`model/chart.mjs`.

1. Invariant violation: replay the path against real `wl` before changing the model or muting it.
2. Intentional contract change: confirm against code and tests, then update `EXPECTED` and the table below.
3. Mutant not caught: the guard in `wl/src/` regressed, or `MUTANTS` drifted from the spec.

## Coverage

`wl/src/commands.rs` unless named.

| Code | Model action |
| --- | --- |
| `begin()` `lock_task()` | `BeginAcquireLock` |
| `begin()` `resolve_base()` before `claim_slot()`, task lookup, `retirement_lock`, claim scan | `BeginResolveAndScan` / `BeginBaseError` |
| `claim_slot()` / `claim_new_slot()` earliest-`retirement_order` choice and claim creation | `BeginCreateClaim` |
| `begin()` creates `tasks/<task>.json` | `BeginWriteTask` |
| `begin()` `ensure_slot_checkout()` and `slots/<n>.json` | `BeginEnsureCheckout` |
| `begin()` `switch_slot()` dirty check, branch switch, `Ready` | `BeginSwitchAndReady` |
| `retire_task()` lock, absent-task cleanup, safety checks with `on_remote_topic()`, clean | `RetireCheckAndClean` |
| `retire_task()` `retirement_lock()` and max `retirement_order` scan | `RetireReadOrder` |
| `retire_task()` `retirement_order` write and task removal | `RetireRemoveTask` |
| `retire_task()` claim removal and lock drop | `RetireRemoveClaim` / `RetireCrashAfterTaskDelete` |
| `prepare_slot()` lock and `#prepare` claim | `PrepareClaimSlot` |
| `prepare_slot()` checkout, fetch, settle, claim removal on error | `PrepareFinish` / `PrepareCrash` |
| `finish.rs` `housekeeping()` -> `reclaim_orphan_claims()` | `HousekeepingReclaim` |
| concurrent hold, dirty worktree, unpublished commit, active finish | `ToggleHold`, `ToggleDirty`, `ToggleUnpublished`, `ToggleFinishRunning` |

Bounds: one task and two slots; two tasks and three slots with `MaxCycles` 1 or 2;
at most one `prepare_slot()` run. Left out: slot numbers beyond three, more cycles,
`git worktree add` failing mid-`begin`, `--target` mismatch rejection, files
turning dirty mid-`begin`, Windows file-handle delays, and finish worker internals
([verify-finish-integration](../verify-finish-integration/SKILL.md)).
