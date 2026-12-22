# sandbox (IDP-73 PoC)

Iteration 5: monorepo. One directory per environment under `stacks/`, all on `main`.
Each Atlantis instance generates its own `atlantis.yaml` in a server-side pre-workflow hook, with
only its environment's projects, and rejects a PR that touches more than one environment.
