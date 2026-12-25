---------------------------- MODULE FinishNotice ----------------------------
(* One finish, from its acceptance until a person or agent has seen how it ended.
   The worker saves the end first and creates the notice second (finish.rs work).
   Every command but `wl wait` takes all unread notices of the repository off the disk
   and prints them (finish.rs housekeeping, main.rs). `wl wait` prints only when its
   finish ends, and then takes only that finish's notices (finish.rs wait). *)
CONSTANT
  WaitTakesAll  \* TRUE: a `wl wait` for another finish takes this notice while it polls

VARIABLES
  worker,   \* "running" | "dead" | "gone": gone is a normal exit
  ended,    \* the finish's end is saved, so status and wait can read it
  notice,   \* "none" | "unread" | "held" | "shown" | "lost"
  read      \* someone asked for this finish by its ID after it ended

vars == <<worker, ended, notice, read>>

Init == worker = "running" /\ ended = FALSE /\ notice = "none" /\ read = FALSE

WorkerDies ==
  /\ worker = "running"
  /\ worker' = "dead"
  /\ UNCHANGED <<ended, notice, read>>

\* housekeeping restarts a worker only while the finish has not ended.
CommandRestartsWorker ==
  /\ worker = "dead" /\ ~ended
  /\ worker' = "running"
  /\ UNCHANGED <<ended, notice, read>>

WorkerSavesEnd ==
  /\ worker = "running" /\ ~ended
  /\ ended' = TRUE
  /\ UNCHANGED <<worker, notice, read>>

WorkerCreatesNotice ==
  /\ worker = "running" /\ ended
  /\ notice' = "unread" /\ worker' = "gone"
  /\ UNCHANGED <<ended, read>>

CommandShowsNotice ==
  /\ notice = "unread"
  /\ notice' = "shown"
  /\ UNCHANGED <<worker, ended, read>>

OtherWaitTakesNotice ==
  /\ WaitTakesAll
  /\ notice = "unread"
  /\ notice' = "held"
  /\ UNCHANGED <<worker, ended, read>>

OtherWaitEnds ==
  /\ notice = "held"
  /\ notice' = "shown"
  /\ UNCHANGED <<worker, ended, read>>

OtherWaitStopped ==
  /\ notice = "held"
  /\ notice' = "lost"
  /\ UNCHANGED <<worker, ended, read>>

\* `wl wait` or `wl status --finish ID`, once no notice is left to come.
CallerReadsById ==
  /\ ended /\ ~read
  /\ notice = "lost" \/ (notice = "none" /\ worker = "dead")
  /\ read' = TRUE
  /\ UNCHANGED <<worker, ended, notice>>

Done == (notice = "shown" \/ read) /\ UNCHANGED vars

Next ==
  \/ WorkerDies \/ CommandRestartsWorker \/ WorkerSavesEnd \/ WorkerCreatesNotice
  \/ CommandShowsNotice \/ OtherWaitTakesNotice \/ OtherWaitEnds \/ OtherWaitStopped
  \/ CallerReadsById \/ Done

Spec == Init /\ [][Next]_vars

\* A notice that was created stays readable until a command shows it.
CreatedNoticeIsNotLost == notice # "lost"

\* No notice announces an end that is not saved.
NoticeOnlyAfterEnd == notice # "none" => ended
=============================================================================
