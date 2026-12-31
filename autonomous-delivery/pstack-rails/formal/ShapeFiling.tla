---------------------------- MODULE ShapeFiling ----------------------------
(* The filing runs of one shape against scripts/shape-filing: a run marks the
   shape as started, records the titles it may create and pushes both, then
   for each ticket with no key it creates it in the tracker, saves the key in
   the folder and pushes. A run can die between any two of these, and the
   machine with its folder can go. Between runs a second yes can rename any
   ticket. Runs never overlap: one filing run at a time per shape. *)
EXTENDS Naturals

CONSTANTS Tickets, MaxRuns,
          NoLookup,          \* broken: a later run creates without looking up first
          NoPushMark,        \* broken: the started mark is not pushed before a create
          CurrentTitleOnly   \* broken: the look-up takes only the title facts.md has now

VARIABLES pc,        \* where the run is
          cur,       \* the ticket the run is on
          resumed,   \* the run found an earlier run's mark
          runs,      \* how many runs have started
          created,   \* the tracker: how many tickets of a label hold each title
          title,     \* the title facts.md gives each ticket
          yes,       \* which yes facts.md is of
          folder,    \* the mark, the recorded titles and the keys on this machine
          origin,    \* the same on origin
          reported   \* `done` said the filing is finished

vars == <<pc, cur, resumed, runs, created, title, yes, folder, origin, reported>>

Titles == {1, 2}
Saved == [started : BOOLEAN, titled : SUBSET (Tickets \X Titles), keys : SUBSET Tickets]
Empty == [started |-> FALSE, titled |-> {}, keys |-> {}]

TypeOK ==
  /\ pc \in {"idle", "pushmark", "work", "save", "push", "done"}
  /\ cur \in Tickets
  /\ resumed \in BOOLEAN
  /\ runs \in 0..MaxRuns
  /\ created \in [Tickets -> [Titles -> 0..MaxRuns]]
  /\ title \in [Tickets -> Titles]
  /\ yes \in {1, 2}
  /\ folder \in Saved
  /\ origin \in Saved
  /\ reported \in BOOLEAN

Init ==
  /\ pc = "idle"
  /\ cur \in Tickets
  /\ resumed = FALSE
  /\ runs = 0
  /\ created = [t \in Tickets |-> [x \in Titles |-> 0]]
  /\ title = [t \in Tickets |-> 1]
  /\ yes = 1
  /\ folder = Empty
  /\ origin = Empty
  /\ reported = FALSE

\* A second yes, whose facts.md may give other titles.
NewYes ==
  /\ pc = "idle" /\ yes = 1
  /\ yes' = 2
  /\ title' \in [Tickets -> Titles]
  /\ UNCHANGED <<pc, cur, resumed, runs, created, folder, origin, reported>>

\* `start` writes the mark and the titles it may create in the folder.
Start ==
  /\ pc = "idle" /\ runs < MaxRuns
  /\ runs' = runs + 1
  /\ resumed' = folder.started
  /\ folder' = [folder EXCEPT
       !.started = TRUE,
       !.titled = @ \cup {<<t, title[t]>> : t \in Tickets \ folder.keys}]
  /\ pc' = "pushmark"
  /\ UNCHANGED <<cur, created, title, yes, origin, reported>>

\* `start` saves. Only then does it print the work.
PushMark ==
  /\ pc = "pushmark"
  /\ origin' = IF NoPushMark THEN origin ELSE folder
  /\ pc' = "work"
  /\ UNCHANGED <<cur, resumed, runs, created, title, yes, folder, reported>>

\* The titles a look-up takes: the one facts.md has and those recorded before.
Lookup(t) ==
  {title[t]} \cup
    IF CurrentTitleOnly THEN {} ELSE {x \in Titles : <<t, x>> \in folder.titled}

\* The ticket under title x takes the one facts.md has.
Adopt(t, x) ==
  IF x = title[t] THEN created
  ELSE [created EXCEPT ![t][title[t]] = @ + created[t][x], ![t][x] = 0]

\* A resumed run looks the ticket up by its titles and adopts it, else creates.
Create(t) ==
  /\ pc = "work" /\ t \notin folder.keys
  /\ cur' = t
  /\ LET found == {x \in Lookup(t) : created[t][x] > 0}
     IN created' =
          IF resumed /\ ~NoLookup /\ found # {}
            THEN Adopt(t, CHOOSE x \in found : TRUE)
            ELSE [created EXCEPT ![t][title[t]] = @ + 1]
  /\ pc' = "save"
  /\ UNCHANGED <<resumed, runs, title, yes, folder, origin, reported>>

SaveKey ==
  /\ pc = "save"
  /\ folder' = [folder EXCEPT !.keys = @ \cup {cur}]
  /\ pc' = "push"
  /\ UNCHANGED <<cur, resumed, runs, created, title, yes, origin, reported>>

Push ==
  /\ pc = "push"
  /\ origin' = folder
  /\ pc' = "work"
  /\ UNCHANGED <<cur, resumed, runs, created, title, yes, folder, reported>>

\* `key` cannot push: the key stays in the folder and the next push takes it.
PushFails ==
  /\ pc = "push"
  /\ pc' = "work"
  /\ UNCHANGED <<cur, resumed, runs, created, title, yes, folder, origin, reported>>

\* `shape-filing done`: it refuses while a ticket has no key, then saves.
Report ==
  /\ pc = "work" /\ Tickets \subseteq folder.keys
  /\ origin' = folder
  /\ reported' = TRUE
  /\ pc' = "done"
  /\ UNCHANGED <<cur, resumed, runs, created, title, yes, folder>>

\* The run dies, a failed `start` included. The folder stays.
Crash ==
  /\ pc \notin {"idle", "done"}
  /\ pc' = "idle"
  /\ UNCHANGED <<cur, resumed, runs, created, title, yes, folder, origin, reported>>

\* The machine goes. The next run works in a fresh clone of origin.
LoseMachine ==
  /\ pc # "done"
  /\ folder' = origin
  /\ pc' = "idle"
  /\ UNCHANGED <<cur, resumed, runs, created, title, yes, origin, reported>>

Next ==
  \/ NewYes \/ Start \/ PushMark \/ SaveKey \/ Push \/ PushFails \/ Report \/ Crash
  \/ LoseMachine \/ \E t \in Tickets : Create(t)

Spec == Init /\ [][Next]_vars

Count(t) == created[t][1] + created[t][2]

\* The tracker never holds two tickets of one label.
OncePerTicket == \A t \in Tickets : Count(t) <= 1
\* A saved key is that of a ticket that exists.
KeysAreReal == \A t \in folder.keys \cup origin.keys : Count(t) >= 1
\* A finished filing has every ticket, once, and its key on origin.
DoneMeansAll == reported => \A t \in Tickets : t \in origin.keys /\ Count(t) = 1
============================================================================
