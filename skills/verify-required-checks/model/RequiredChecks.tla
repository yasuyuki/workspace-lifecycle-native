---- MODULE RequiredChecks ----
EXTENDS Naturals
CONSTANTS ReadSuites, TrustOtherApp, StopOnRefusal, StopUnproduced

VARIABLES stage, topic, target, retries, push, idle
vars == <<stage, topic, target, retries, push, idle>>

Init ==
    /\ stage = "prepared"
    /\ topic = "unread"
    /\ target = "unread"
    /\ retries = 0
    /\ push = "none"
    /\ idle = 0

\* "missing": no matching run while the app has an unfinished suite that may still add it.
\* "unproduced": no matching run and no unfinished suite of the app, so nothing will add it (Issue #17).
\* "unstarted": no matching run, every suite of the app completed, and one failed without check runs.
Replies == {"missing", "unproduced", "unstarted", "other app passed", "latest pending", "failed", "unfinalized", "passed"}
IsSuccess(reply) == reply = "passed"
Stops(reply) == reply \in {"failed", "unfinalized"} \/ (ReadSuites /\ reply = "unstarted")
\* `idle` counts consecutive "unproduced" replies; the second stands for the grace period running out.
Idle(reply) == IF reply = "unproduced" THEN (IF idle < 2 THEN idle + 1 ELSE 2) ELSE 0
GivesUp(reply) == StopUnproduced /\ reply = "unproduced" /\ idle >= 1
SelectSuccess(reply) == IsSuccess(reply) \/ (TrustOtherApp /\ reply = "other app passed")

PollTopic ==
    /\ stage = "prepared"
    /\ \E reply \in Replies:
        /\ topic' = reply
        /\ idle' = Idle(reply)
        /\ stage' = CASE SelectSuccess(reply) -> "topic checked"
                      [] Stops(reply) \/ GivesUp(reply) -> "topic failed"
                      [] OTHER -> "prepared"
    /\ UNCHANGED <<target, retries, push>>

\* "accepted": the remote takes the push.
\* "refused": the remote refuses it, such as branch protection (GH006), and the target has not moved.
\* "target moved": another push reached the target first, so the push is not a fast-forward.
\* A refusal or a moved target that goes back to "prepared" merges and validates again.
PushTarget ==
    /\ stage = "topic checked"
    /\ \E outcome \in {"accepted", "refused", "target moved"}:
        /\ push' = outcome
        /\ stage' = CASE outcome = "accepted" -> "target pushed"
                      [] outcome = "refused" /\ StopOnRefusal -> "push refused"
                      [] OTHER -> "prepared"
        /\ topic' = IF stage' = "prepared" THEN "unread" ELSE topic
        /\ idle' = 0
    /\ UNCHANGED <<target, retries>>

PollTarget ==
    /\ stage = "target pushed"
    /\ \E reply \in Replies:
        /\ target' = reply
        /\ idle' = Idle(reply)
        /\ stage' = CASE SelectSuccess(reply) -> "integrated"
                      [] Stops(reply) \/ GivesUp(reply) -> "target failed"
                      [] OTHER -> "target pushed"
    /\ UNCHANGED <<topic, retries, push>>

Retry ==
    /\ stage \in {"topic failed", "push refused"}
    /\ retries = 0
    /\ stage' = "prepared"
    /\ topic' = "unread"
    /\ retries' = 1
    /\ push' = "none"
    /\ idle' = 0
    /\ UNCHANGED target

Done ==
    /\ stage \in {"integrated", "target failed"}
        \/ (stage \in {"topic failed", "push refused"} /\ retries = 1)
    /\ UNCHANGED vars

Next == PollTopic \/ PushTarget \/ PollTarget \/ Retry \/ Done

\* The latest matching app/name check succeeded on the topic commit before the target push,
\* and on the pushed commit before integration is recorded. Otherwise unrelated or superseded
\* CI results advance a finish.
OnlyRequiredChecksAdvance ==
    /\ stage \in {"topic checked", "target pushed", "target failed", "integrated"} => IsSuccess(topic)
    /\ stage = "integrated" => IsSuccess(target)

\* The poll that sees a required check with no run, all of its app's suites completed and one
\* failed without check runs (a workflow GitHub could not start) moves the task to needs-action.
\* Otherwise the attempt waits six hours and a corrected commit cannot finish (Issue #2).
WorkflowFailureStopsNextPoll ==
    /\ topic = "unstarted" => stage # "prepared"
    /\ target = "unstarted" => stage # "target pushed"

\* A required check that nothing will produce, seen again after the grace period, moves the task
\* to needs-action. Otherwise the attempt waits six hours for a check no workflow runs, as when the
\* repository runs its checks only on pull requests (Issue #17).
UnproducedStops ==
    idle >= 2 => stage \notin {"prepared", "target pushed"}

\* A target push the remote refuses while the target has not moved (GH006 branch protection)
\* stops in needs-action with the remote's reason. Otherwise the worker merges, validates and
\* pushes again without end, and the reason never reaches the person (Issue #9).
RefusedPushStops ==
    push = "refused" => stage = "push refused"
====
