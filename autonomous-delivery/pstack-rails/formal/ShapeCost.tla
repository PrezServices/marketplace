----------------------------- MODULE ShapeCost -----------------------------
(* `scripts/shape-save --cost` of one session against origin. The session
   spends and runs it, again and again, while its PR lands squashed, its
   shape's own PR lands from a branch that can hold an older row of it, another
   session's row moves on main, a person commits on the cost branch and the
   checkout changes the rows it holds. A ledger is one value per session, 0 for
   no row. Where two ledgers meet, main's, the checkout's and the cost branch's,
   the higher value of a session stays. *)
EXTENDS Naturals

CONSTANTS MaxSpend,
          WorkWins,     \* broken: the checkout's row of another session replaces main's
          NoDropCheck,  \* broken: pushes over a branch that holds a file the push drops
          StaleWins,    \* broken: the older row of the shape's branch replaces main's
          NoTipRows     \* broken: pushes without the rows the cost branch holds

VARIABLES mine,     \* this session's cost, as session-cost --append wrote it
          held,     \* the checkout's row of another session
          main,     \* main's ledger
          note,     \* main has the person's file
          branch,   \* origin's cost branch: its ledger, main's when it was built, the person's file
          hadRow,   \* the branch has held a row of the other session
          wrote     \* the person has committed their file

vars == <<mine, held, main, note, branch, hadRow, wrote>>

Sessions == {"me", "other"}
Values == 0..MaxSpend
Ledger == [Sessions -> Values]
NoRows == [s \in Sessions |-> 0]
Branch == [there : BOOLEAN, led : Ledger, onto : Ledger, file : BOOLEAN]
Gone == [there |-> FALSE, led |-> NoRows, onto |-> NoRows, file |-> FALSE]

TypeOK ==
  /\ mine \in Values
  /\ held \in Values
  /\ main \in Ledger
  /\ note \in BOOLEAN
  /\ branch \in Branch
  /\ hadRow \in BOOLEAN
  /\ wrote \in BOOLEAN

Init ==
  /\ mine = 0
  /\ held \in Values
  /\ main = NoRows
  /\ note = FALSE
  /\ branch = Gone
  /\ hadRow = FALSE
  /\ wrote = FALSE

Higher(a, b) == IF a > b THEN a ELSE b

\* main's ledger with the checkout's rows.
Landing ==
  [s \in Sessions |->
     IF s = "me" THEN Higher(main[s], mine)
     ELSE IF WorkWins /\ held # 0 THEN held ELSE Higher(main[s], held)]

\* What a run pushes: that, with what the cost branch holds higher.
Pushed ==
  [s \in Sessions |->
     IF branch.there /\ ~NoTipRows THEN Higher(Landing[s], branch.led[s]) ELSE Landing[s]]

\* The push would drop the person's file.
Drops == branch.there /\ branch.file /\ ~note

Spend ==
  /\ mine < MaxSpend
  /\ mine' = mine + 1
  /\ UNCHANGED <<held, main, note, branch, hadRow, wrote>>

\* One run that pushes. A run that finds nothing to save, finds it saved or is refused changes nothing.
Save ==
  /\ mine > 0
  /\ Pushed # main
  /\ ~(branch.there /\ branch.led = Pushed /\ branch.onto = main)
  /\ NoDropCheck \/ ~Drops
  /\ branch' = [there |-> TRUE, led |-> Pushed, onto |-> main, file |-> FALSE]
  /\ hadRow' = (hadRow \/ Pushed["other"] # 0)
  /\ UNCHANGED <<mine, held, main, note, wrote>>

\* A squash merge, row by row: git stops where both sides changed a row in different ways.
Conflict ==
  \E s \in Sessions :
     /\ branch.led[s] # branch.onto[s]
     /\ main[s] # branch.onto[s]
     /\ main[s] # branch.led[s]

LandCost ==
  /\ branch.there
  /\ ~Conflict
  /\ main' = [s \in Sessions |-> IF branch.led[s] = branch.onto[s] THEN main[s] ELSE branch.led[s]]
  /\ note' = (note \/ branch.file)
  /\ branch' \in {branch, Gone}   \* the forge may delete a merged branch
  /\ UNCHANGED <<mine, held, hadRow, wrote>>

\* shape-save <folder> and its PR, from a branch that holds `old`, a value this session's row had before or has now.
LandShape ==
  \E old \in 0..mine :
     LET shaped == [s \in Sessions |-> IF s = "me" THEN old ELSE held]
     IN /\ main' = [s \in Sessions |->
                      IF StaleWins /\ shaped[s] # 0 THEN shaped[s] ELSE Higher(main[s], shaped[s])]
        /\ UNCHANGED <<mine, held, note, branch, hadRow, wrote>>

OtherLands ==
  /\ main["other"] < MaxSpend
  /\ main' = [main EXCEPT !["other"] = @ + 1]
  /\ UNCHANGED <<mine, held, note, branch, hadRow, wrote>>

Switch ==
  /\ held' \in Values
  /\ UNCHANGED <<mine, main, note, branch, hadRow, wrote>>

PersonCommits ==
  /\ branch.there /\ ~wrote
  /\ branch' = [branch EXCEPT !.file = TRUE]
  /\ wrote' = TRUE
  /\ UNCHANGED <<mine, held, main, note, hadRow>>

Next == Spend \/ Save \/ LandCost \/ LandShape \/ OtherLands \/ Switch \/ PersonCommits

Spec == Init /\ [][Next]_vars

\* A row the branch held, and a file a person put there, are on the branch or on main.
RowKept == hadRow => (branch.there /\ branch.led["other"] # 0) \/ main["other"] # 0
FileKept == wrote => (branch.there /\ branch.file) \/ note

MainNeverGoesBack == [][\A s \in Sessions : main'[s] >= main[s]]_main
=============================================================================
