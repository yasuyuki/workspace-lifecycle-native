"""Model-check RequiredChecks.tla with TLC: the base configuration keeps every rule, and each
mutation configuration breaks the rule it was written for.

Exit 0 when every configuration matches EXPECTED; 1 on mismatch; 2 when TLC cannot run.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import tlc_check  # noqa: E402


MODEL = Path(__file__).resolve().parents[1] / "model"
SPEC = "RequiredChecks.tla"

# None: every rule holds. Otherwise the rule the configuration's mutation breaks.
EXPECTED = {
    "RequiredChecks": None,
    # ReadSuites = FALSE: a workflow that could not start reads as a missing run, as before Issue #2.
    "failed-suite": "WorkflowFailureStopsNextPoll",
    # TrustOtherApp = TRUE: an unrelated app's success clears the topic gate.
    "wrong-app": "OnlyRequiredChecksAdvance",
    # StopOnRefusal = FALSE: a refused push goes back to preparation, as before Issue #9.
    "push-refusal-loop": "RefusedPushStops",
    # StopUnproduced = FALSE: a check no workflow will produce is waited for, as before Issue #17.
    "no-producer-wait": "UnproducedStops",
}

# Source files whose change can make the model stale.
COVERED = ["wl/src/finish.rs"]


if __name__ == "__main__":
    sys.exit(tlc_check.main(doc=__doc__, model=MODEL, spec=SPEC, expected=EXPECTED, covered=COVERED))
