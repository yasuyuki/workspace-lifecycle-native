"""Model-check FinishIntegration.tla with TLC across all finish configurations.

Exit 0 when every configuration matches EXPECTED (and, with --mutants, every
mutant breaks its expected invariant); 1 on mismatch; 2 when TLC cannot run.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import tlc_check  # noqa: E402


MODEL = Path(__file__).resolve().parents[1] / "model"
SPEC = "FinishIntegration.tla"

# None: every invariant holds.
EXPECTED = {
    "single-task-gated": None,
    "single-task-ungated": None,
    "single-task-retire-reuse": None,
    "two-tasks-crash-queue": None,
    "two-tasks-accept-race": None,
    "two-tasks-suffix": None,
}

# (name, code location, config, expected violated rule or action property, original TLA+ text, broken TLA+ text)
MUTANTS = [
    (
        "worker skips topic required checks in push_target",
        "wl/src/finish.rs push_target() wait_for_checks(commit)",
        "single-task-gated",
        "OnlyCheckedWorkReachesTarget",
        '        THEN CASE ciTopic[c] = "success" ->',
        '        THEN CASE TRUE ->',
    ),
    (
        "worker skips target required checks in TargetPushed",
        "wl/src/finish.rs Worker::step() Stage::TargetPushed wait_for_checks(merged)",
        "single-task-gated",
        "IntegratedChecksPassed",
        '        /\\ IF ~Gated \\/ (mSrc \\in TargetCommits /\\ ciTarget[mSrc] = "success")',
        '        /\\ IF TRUE',
    ),
    (
        "worker skips validation in integrate-target",
        "wl/src/finish.rs prepare() validation step loop",
        "single-task-ungated",
        "OnlyCheckedWorkReachesTarget",
        "     IN IF wtMergedValid",
        "     IN IF TRUE",
    ),
    (
        "worker skips hold check before target push",
        "wl/src/finish.rs push_target() HoldRecord check",
        "single-task-ungated",
        "NoTargetPushWhileHeld",
        "     IN IF hold[t]",
        "     IN IF FALSE",
    ),
    (
        "worker records TargetPushed without pushing target branch",
        "wl/src/finish.rs push_target() git push",
        "single-task-ungated",
        "IntegratedIsOnRemote",
        "             /\\ tRemoteTip' = merged\n             /\\ tRemoteCommits' = tRemoteCommits \\cup {c}",
        "             /\\ UNCHANGED <<tRemoteTip, tRemoteCommits>>",
    ),
    (
        "retire_task skips uncommitted/untracked check",
        "wl/src/commands.rs retire_task() git status check",
        "single-task-ungated",
        "NoUnpublishedOrDirtyRetire",
        "     IN IF ~hold[t] /\\ ~dirty[t] /\\ cur = accept[t].commit /\\ Published(cur)",
        "     IN IF ~hold[t] /\\ cur = accept[t].commit /\\ Published(cur)",
    ),
    (
        "retire_task skips hold check",
        "wl/src/commands.rs retire_task() HoldRecord check",
        "single-task-ungated",
        "NoUnpublishedOrDirtyRetire",
        "     IN IF ~hold[t] /\\ ~dirty[t] /\\ cur = accept[t].commit /\\ Published(cur)",
        "     IN IF ~dirty[t] /\\ cur = accept[t].commit /\\ Published(cur)",
    ),
    (
        "retire_task skips expected_head and published check",
        "wl/src/commands.rs retire_task() expected_head and is_ancestor check",
        "single-task-ungated",
        "NoUnpublishedOrDirtyRetire",
        "     IN IF ~hold[t] /\\ ~dirty[t] /\\ cur = accept[t].commit /\\ Published(cur)",
        "     IN IF ~hold[t] /\\ ~dirty[t]",
    ),
    (
        "queue_entry_task falls back to ends_with suffix match",
        "wl/src/finish.rs queue_entry_task() split_once('-')",
        "two-tasks-suffix",
        "QueueEntryMatchesOwner",
        "  IF TRUE \\* Mutant hook: split_once('-') exact owner match instead of ends_with suffix",
        "  IF FALSE \\* Mutant hook: split_once('-') exact owner match instead of ends_with suffix",
    ),
    (
        "prepare() skips integration_lock mutual exclusion",
        "wl/src/finish.rs prepare() lock_integration()",
        "two-tasks-accept-race",
        "ExclusiveIntegrationWorktree",
        "  /\\ IF TRUE \\* Mutant hook: prepare() acquires integration_lock",
        "  /\\ IF FALSE \\* Mutant hook: prepare() acquires integration_lock",
    ),
    (
        "push_target() skips integration_lock mutual exclusion",
        "wl/src/finish.rs push_target() lock_integration()",
        "two-tasks-accept-race",
        "ExclusiveIntegrationWorktree",
        "  /\\ IF TRUE \\* Mutant hook: push_target() acquires integration_lock",
        "  /\\ IF FALSE \\* Mutant hook: push_target() acquires integration_lock",
    ),
    (
        "retire_task skips write_retired_run after removing task file",
        "wl/src/commands.rs retire_task() write_retired_run()",
        "single-task-retire-reuse",
        "RetiredRunMatchesExecution",
        "     IN /\\ IF TRUE \\* Mutant hook: write_retired_run records Stage::Retired on runs/<id>.json",
        "     IN /\\ IF FALSE \\* Mutant hook: write_retired_run records Stage::Retired on runs/<id>.json",
    ),
    (
        "finish keys runs by task name instead of unique FinishId",
        "wl/src/finish.rs finish() create_run()",
        "single-task-retire-reuse",
        "RunIsolationAcrossRebegin",
        "           IF TRUE \\* Mutant hook: allocate a fresh FinishId per finish instead of reusing task key",
        "           IF FALSE \\* Mutant hook: allocate a fresh FinishId per finish instead of reusing task key",
    ),
    (
        "a later finish reuses the run of a finish that already ended",
        "wl/src/finish.rs finish() create_run() fresh FinishId; wl wait trusts a final run",
        "single-task-ungated",
        "TerminalRunIsFinal",
        "           IF TRUE \\* Mutant hook: allocate a fresh FinishId per finish instead of reusing task key",
        "           IF FALSE \\* Mutant hook: allocate a fresh FinishId per finish instead of reusing task key",
    ),
    (
        "housekeeping and begin skip finalizing crashed finish --retire",
        "wl/src/finish.rs finalize_retired_finish_locked()",
        "single-task-retire-reuse",
        "RetiredRunMatchesExecution",
        "  IF TRUE \\* Mutant hook: housekeeping/begin finalizes crashed finish --retire",
        "  IF FALSE \\* Mutant hook: housekeeping/begin finalizes crashed finish --retire",
    ),
]


# Source files whose change can make the model stale.
COVERED = [
    "wl/src/finish.rs",
    "wl/src/store.rs",
    "wl/src/model.rs",
    "wl/src/commands.rs",
]


if __name__ == "__main__":
    sys.exit(tlc_check.main(doc=__doc__, model=MODEL, spec=SPEC, expected=EXPECTED, mutants=MUTANTS, covered=COVERED))
