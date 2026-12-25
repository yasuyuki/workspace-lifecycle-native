-------------------------- MODULE OffloadDirectory --------------------------
(* Two finishes, for one target, whose `any` validation steps run on the offload host.
   finish.rs export() replaces the content of the directory that belongs to the clone and
   the target; prepare() then runs each step there. prepare() holds an integration lock,
   which belongs to one clone and target (store.rs integration_lock).
   "first" is the finish that exports its commit first. *)
CONSTANTS
  OneClone,      \* TRUE: one clone, so one lock; FALSE: two clones with the same folder name
  NamePerClone   \* TRUE: the directory's name identifies the clone; FALSE: only its folder name

OneDirectory == OneClone \/ ~NamePerClone

VARIABLES
  files,    \* whose commit the first finish's directory holds: "none" | "first" | "second"
  first,    \* "waiting" | "validating" | "validated"
  second,
  mixed     \* steps of the first finish ran on the files of the second

vars == <<files, first, second, mixed>>

Init == files = "none" /\ first = "waiting" /\ second = "waiting" /\ mixed = FALSE

FirstExports ==
  /\ first = "waiting"
  /\ files' = "first" /\ first' = "validating"
  /\ UNCHANGED <<second, mixed>>

SecondExports ==
  /\ first # "waiting" /\ second = "waiting"
  /\ OneClone => first # "validating"
  /\ files' = IF OneDirectory THEN "second" ELSE files
  /\ second' = "validating"
  /\ UNCHANGED <<first, mixed>>

\* The last step passes or fails on whatever files the directory holds now.
FirstStepsEnd ==
  /\ first = "validating"
  /\ first' = "validated" /\ mixed' = (files # "first")
  /\ UNCHANGED <<files, second>>

SecondStepsEnd ==
  /\ second = "validating"
  /\ second' = "validated"
  /\ UNCHANGED <<files, first, mixed>>

Done == first = "validated" /\ second = "validated" /\ UNCHANGED vars

Next == FirstExports \/ SecondExports \/ FirstStepsEnd \/ SecondStepsEnd \/ Done
Spec == Init /\ [][Next]_vars

\* A finish passes validation only on the files of its own commit.
ValidatesItsOwnCommit == ~mixed
=============================================================================
