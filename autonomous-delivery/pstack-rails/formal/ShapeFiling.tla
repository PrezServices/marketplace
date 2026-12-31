---------------------------- MODULE ShapeFiling ----------------------------
(* The filing runs of one shape against scripts/shape-filing: a run marks the
   shape as started and pushes the mark, then for each ticket with no key it
   creates it in the tracker, saves the key in the folder and pushes. A run can
   die between any two of these, and the machine with its folder can go.
   Runs never overlap: one filing run at a time per shape. *)
EXTENDS Naturals

CONSTANTS Tickets, MaxRuns,
          NoLookup,   \* broken: a later run creates without looking up first
          NoPushMark  \* broken: the started mark is not pushed before a create

VARIABLES pc,        \* where the run is
          cur,       \* the ticket the run is on
          resumed,   \* the run found an earlier run's mark
          runs,      \* how many runs have started
          created,   \* the tracker: how many tickets hold each label
          folder,    \* the mark and the keys on this machine
          origin,    \* the mark and the keys on origin
          reported   \* a run said it was done

vars == <<pc, cur, resumed, runs, created, folder, origin, reported>>

Saved == [started : BOOLEAN, keys : SUBSET Tickets]
Empty == [started |-> FALSE, keys |-> {}]

TypeOK ==
  /\ pc \in {"idle", "pushmark", "work", "save", "push", "done"}
  /\ cur \in Tickets
  /\ resumed \in BOOLEAN
  /\ runs \in 0..MaxRuns
  /\ created \in [Tickets -> 0..MaxRuns]
  /\ folder \in Saved
  /\ origin \in Saved
  /\ reported \in BOOLEAN

Init ==
  /\ pc = "idle"
  /\ cur \in Tickets
  /\ resumed = FALSE
  /\ runs = 0
  /\ created = [t \in Tickets |-> 0]
  /\ folder = Empty
  /\ origin = Empty
  /\ reported = FALSE

\* `start` writes the mark in the folder.
Start ==
  /\ pc = "idle" /\ runs < MaxRuns
  /\ runs' = runs + 1
  /\ resumed' = folder.started
  /\ folder' = [folder EXCEPT !.started = TRUE]
  /\ pc' = "pushmark"
  /\ UNCHANGED <<cur, created, origin, reported>>

\* `start` saves. Only then does it print the work.
PushMark ==
  /\ pc = "pushmark"
  /\ origin' = IF NoPushMark THEN origin ELSE folder
  /\ pc' = "work"
  /\ UNCHANGED <<cur, resumed, runs, created, folder, reported>>

\* A resumed run looks the ticket up by its title and adopts it, else creates.
Create(t) ==
  /\ pc = "work" /\ t \notin folder.keys
  /\ cur' = t
  /\ created' = IF resumed /\ ~NoLookup /\ created[t] > 0
                  THEN created
                  ELSE [created EXCEPT ![t] = @ + 1]
  /\ pc' = "save"
  /\ UNCHANGED <<resumed, runs, folder, origin, reported>>

SaveKey ==
  /\ pc = "save"
  /\ folder' = [folder EXCEPT !.keys = @ \cup {cur}]
  /\ pc' = "push"
  /\ UNCHANGED <<cur, resumed, runs, created, origin, reported>>

Push ==
  /\ pc = "push"
  /\ origin' = folder
  /\ pc' = "work"
  /\ UNCHANGED <<cur, resumed, runs, created, folder, reported>>

\* `key` cannot push: the key stays in the folder and the next push takes it.
PushFails ==
  /\ pc = "push"
  /\ pc' = "work"
  /\ UNCHANGED <<cur, resumed, runs, created, folder, origin, reported>>

Report ==
  /\ pc = "work" /\ Tickets \subseteq folder.keys
  /\ reported' = TRUE
  /\ pc' = "done"
  /\ UNCHANGED <<cur, resumed, runs, created, folder, origin>>

\* The run dies, a failed `start` included. The folder stays.
Crash ==
  /\ pc \notin {"idle", "done"}
  /\ pc' = "idle"
  /\ UNCHANGED <<cur, resumed, runs, created, folder, origin, reported>>

\* The machine goes. The next run works in a fresh clone of origin.
LoseMachine ==
  /\ pc # "done"
  /\ folder' = origin
  /\ pc' = "idle"
  /\ UNCHANGED <<cur, resumed, runs, created, origin, reported>>

Next ==
  \/ Start \/ PushMark \/ SaveKey \/ Push \/ PushFails \/ Report \/ Crash
  \/ LoseMachine \/ \E t \in Tickets : Create(t)

Spec == Init /\ [][Next]_vars

\* The tracker never holds two tickets of one label.
OncePerTicket == \A t \in Tickets : created[t] <= 1
\* A saved key is that of a ticket that exists.
KeysAreReal == \A t \in folder.keys \cup origin.keys : created[t] >= 1
\* A run that reports done has every ticket, once, and its key.
DoneMeansAll == reported => \A t \in Tickets : t \in folder.keys /\ created[t] = 1
============================================================================
