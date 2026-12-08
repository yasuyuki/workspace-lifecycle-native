---
name: verify-required-checks
description: Model-check the required-check gates in wl finish when changing check-run selection, polling, or the transition into target push or integrated status.
license: MIT
---

# Verify required checks in wl finish

The rules and the harm when each breaks are the commented invariants in
[RequiredChecks.tla](model/RequiredChecks.tla).

```sh
python -B skills/verify-required-checks/scripts/check.py --java <java 11+> --tla2tools <tla2tools.jar of TLA+ v1.7.4>
```

`--changed` lists covered source changed since the model was last confirmed.

## Read a result

Read a counterexample with `/statechart` on `model/RequiredChecks.tla`, the
config, and `model/chart.mjs`, using a fresh output directory outside the
checkout. Regenerate [the chart](../../docs/lifecycle-required-checks.mmd) from
`RequiredChecks.cfg`.

Before changing the model or `EXPECTED`, replay the counterexample against a real
`wl` with the [CLI required-checks helper](../verify-wl/SKILL.md):

- failed-suite: `--scenario failed-suite` with a build from before Issue #2 stays
  prepared; the current build passes.
- wrong-app: on a disposable source copy, remove the app comparison in
  `check_states`, build, and run the gate scenario; the topic advances on the
  unrelated success with the highest run ID.
- push-refusal-loop: on a build from before Issue #9,
  `cargo test --manifest-path wl/Cargo.toml --test finish a_target_push_the_remote_refuses`
  times out at `topic-pushed`; the current build passes.

## Coverage

All in `wl/src/finish.rs`.

| Source | Model |
| --- | --- |
| `check_states` picks the greatest run ID for the required app and name; a run with a conclusion and `completed_at` but another status is unfinalized (#6). With no run, `unstarted_workflow` fails the check when every suite of the same app completed and one has `failure` or `startup_failure` with no check runs. | `Replies`, `IsSuccess`, `Stops` |
| `wait_for_checks` succeeds on all required checks, errors on a failed or unfinalized one, and keeps polling otherwise. | `PollTopic`, `PollTarget` |
| `push_target` waits for the topic SHA before pushing; `Worker::step` at `TargetPushed` waits for the pushed SHA. | `PushTarget` and the two gate states |
| After a failed push, `push_target` refetches: a moved target returns to `TopicPushed`; an unmoved one returns git's stderr as needs-action. | `PushTarget` outcomes `target moved` and `refused` |
| `work` stores `NeedsAction` after an error; `finish` accepts a new attempt after the old one ends. | failure transitions and `Retry` |

Left out: the six-hour deadline, API and token retries, a fetch that fails after a
refused push, GitHub reruns, holds, queue locks, real time, and an app suite that
GitHub keeps queued for good (the wait then runs to the deadline). The shared
integration worktree and queue are in [verify-finish-integration](../verify-finish-integration/SKILL.md).
