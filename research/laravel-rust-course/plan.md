# Laravel Rust for PHP developers

## Audience and end state

Learners already understand HTTP, Laravel PHP routing, Eloquent and SQL. They will build Harbour CRM, a team-based app with a closed sign-in flow, contacts, companies, deals, tasks, a session-authenticated JSON feed and a background contact export. The Laravel 12 CRM series supplies the sequence and domain. Each part carries forward the same project and vocabulary.

Each lesson goes through **What you’ll build** (outcome and starting state), **From Laravel PHP** (transferable concept and Rust-specific boundary), **Build it** (ordered implementation with checkpoint source), **Verify it** (commands and observable evidence), **Try it** (independent exercise with an answer), and **Checkpoint** (tag, diff and the next lesson). Review each section against its outcome, the pinned source, the previous checkpoint and the executable evidence before mirroring it to Pages.

| Chapter | Outcome | Build sequence | Acceptance evidence |
| --- | --- | --- | --- |
| 01 · Why Laravel Rust? | Write a decision record for one reversible pilot | Map familiar Laravel concepts, compare peak and steady benchmarks, scope the contact feed and fill in the six-field record | Another developer can repeat the comparison, test the contract and explain both the go and no-go decisions |
| 02 · Quick start | Run Laravel Rust and reach a new route | Pin the toolchain, build assets, set up SQLite, add a typed API response | Server health, CRM status and HTTP feature test |
| 03 · Rust types and Cargo | Model a deal stage | Add a module, use a struct and enum, match variants | Unit tests and exhaustive matching exercise |
| 04 · Ownership and borrowing | Display contact data without consuming it | Move an owned value, borrow a string, mutate through an exclusive reference | Unit tests and compiler diagnostic exercise |
| 05 · Errors, traits and async | Return a usable outcome from fallible logic | Parse an optional field, implement FromStr, await an async lookup | Unit tests and a tested async route |
| 06 · Workspaces and migrations | Persist a workspace and assign user roles | Compile migrations, add models and query one tenant | Fresh migration and isolated database assertions |
| 07 · Sessions and team access | Sign in and restrict writes | Add a local demo seeder, login/logout, session routes and a write rule | Guest, member, viewer and valid sign-in coverage |
| 08 · Contacts | Manage bounded contact data | Migrate contacts, create and edit forms, validate and scope queries | CRUD, invalid email and isolation coverage |
| 09 · Companies | Group contacts by company | Add companies and an optional association | Company assignment and cross-team rejection |
| 10 · Deals | Move a deal through the pipeline | Persist stage and integer cents, create a deal, change stage | Typed input and stage change tests |
| 11 · Tasks | Schedule and complete follow-up work | Add due dates and a completion action | Ordered tasks and repeat completion |
| 12 · JSON over HTTP | Consume a stable contact feed | Shape JSON explicitly, paginate and require a session | Ordering, response shape, guest and isolation assertions |
| 13 · Queued exports | Process a team export outside HTTP | Queue IDs, use an idempotent job and read workspace-scoped output | Job fake, job result and real SQLite worker |
| 14 · Rehearse a migration | Check release and rollback readiness | Build release, smoke-test, reconcile a sample cutover | Local release evidence and a PHP fallback checklist |

Git uses a linear course branch with one endpoint tag per chapter. The first tag stands on the original skeleton history. Future beta refreshes can have separate tags to keep links and code stable. The course hub indexes chapter Pages, research, the companion repository and the tutorial pilot.
