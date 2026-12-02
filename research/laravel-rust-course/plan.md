# Laravel Rust for PHP developers

## Audience and end state

Learners already understand HTTP, Laravel PHP routing, Eloquent and SQL. They will build Harbour CRM, a team-based app with a closed sign-in flow, contacts, companies, deals, tasks, a session-authenticated JSON feed and a background contact export. The Laravel 12 CRM series supplies the sequence and domain. Each part carries forward the same project and vocabulary.

Each chapter opens by showing where the learner is in Harbour CRM and why the next idea or feature matters. The following sections cover the outcome, what carries over from Laravel PHP, guided work or a worked example, verification, an exercise and the GitHub checkpoint. Review the opening and each section against the pinned project and surrounding lessons before mirroring it to Pages.

| Chapter | Outcome | Build sequence | Acceptance evidence |
| --- | --- | --- | --- |
| 01 · Why Laravel Rust? | Explain what Laravel Rust offers a Laravel PHP developer | Introduce Harbour CRM, map familiar concepts and work through a read-only contact-feed example | Explain throughput versus request latency and why a faster response still has to match the expected behaviour |
| 02 · Quick start | Generate your own Laravel Rust app and reach a route you wrote | Install the Laravel CLI, scaffold with `laravel new --rust`, configure course versions and SQLite, and write a typed route and its test | Generated app boots, starter checks pass and the learner’s route returns the expected JSON |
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

Learners generate their own project with the Laravel CLI in Chapter 2 and write each chapter’s changes in that project. The companion repository has one reference tag per chapter so learners can compare finished examples. The course hub indexes the lessons, research, GitHub references and the tutorial pilot.
