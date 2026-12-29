# Rules for every ticket

Every playbook checks each commitment against these before its checkpoint,
and each full ticket again before it is handed over. `create-task` holds the
rules for how a ticket is written. These say what may be in one.

1. **Business logic lives in a service** made from the workspace's service
   template, when its config names one (such as `service-template`). MCP is
   only a thin layer over that service's API: a tool checks its input, calls
   the service and shapes the answer. A rule, a state or a stored record in
   an MCP server is a finding.
2. **One ticket changes one repo, in one GitHub org.** Work that needs two
   repos is two tickets that meet at a contract, and the ticket that owns the
   contract lands first. Nothing a ticket builds reads another repo's files
   or another service's database.
3. **The builder can check every acceptance criterion inside the ticket**,
   with what is on `main` plus the ticket's own diff. A criterion that waits
   for a later ticket, a date or a person moves to where it can be checked.
4. **One human QA pass per project.** Every check only a person can do goes
   in that one ticket, under the config's `Human QA label`. No build ticket
   carries one.
5. **No checks and no crons in GitHub Actions.** A repo's checks run locally
   before the push. Workflows only deploy, migrate or release. A job the
   product needs on a schedule runs in the service itself.
