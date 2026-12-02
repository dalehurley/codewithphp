# Laravel Rust course QA

## Review scope

Each chapter opening was reviewed against the previous lesson and its own outcome. The remaining sections were reviewed against the launch or version-matched research and the accompanying code checkpoint. The code checks used macOS arm64, Rust 1.99.0, Node 24 and SQLite. Lesson pages and exercises use fictional CRM data.

## Section-by-section review

| Chapter | What you’ll build | From Laravel PHP | Build it | Verify it | Try it | Checkpoint |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | The North workspace’s contact feed gives the learner a starting point and introduces the response review | Launch date and continued investment in PHP verified against Laravel. Ownership matches the Rust Book | The benchmark separates peak throughput from response time at a steady request rate | The tagged contact-feed test confirms the fixture order, guest response and workspace isolation | Two short JSON samples and a workspace rule support three steps ending with Pass or Needs a fix. The worked answer identifies the extra South contact and gives the expected order | The learner moves from checking a sample on the page to testing their own route in Chapter 2 |
| 02 | Installs the new Laravel CLI and generates a project for the reader to build | Distinguishes the new CLI, the compiled app’s commands, Cargo and Vite | Official installer delivered Laravel CLI 0.3.0. The generated app was configured for SQLite and three starter migrations ran | Starter health and version returned 200. Saving the learner’s route triggered a restart and returned the expected JSON. Both tests passed | The string value reproduced E0308. Restoring the Boolean made both tests pass again | Seven files written or edited in the generated project matched the Chapter 2 GitHub reference byte for byte |
| 03 | Pipeline enum reused in chapter 10 | Struct, enum and module explanations match Rust language behaviour | Public re-export, four stages and exhaustive mapping checked | Stage-name and terminal-state test | New unhandled enum case reproduced as E0004 | Enum introduced in chapter-03 |
| 04 | Contact-name wrapper reused in chapter 08 | Owned, shared and exclusive access each have an example | Constructor, slice borrowing, trim and consuming method match source | Unit test reads, mutates and moves the value | Simultaneous immutable and mutable use reproduced as E0502 | Wrapper introduced in chapter-04 |
| 05 | Known and unknown stage requests have different outcomes | Optional, fallible and asynchronous behaviour distinguished | Version-matched Params extractor and FromStr | Unit test covers missing, valid and invalid values, HTTP test covers 200 and 404 | Import answer distinguishes blank from malformed | Parser and endpoint in chapter-05 |
| 06 | Workspace and viewer defaults carry into auth | Forward-only migrations ordered by dependency | Nullable foreign key allows earlier user rows to survive | Workspace test and local forward migration run | Multiple-workspace answer puts role on membership | Two migrations in chapter-06 |
| 07 | Two local roles and login path | Authentication, CSRF and editor access distinguished | Verified guard, input rules, login throttling, logout, demo seeder and history handling | Feature tests, browser editor sign-in and sign-out, and a read-only viewer screen | Viewer write is exercised in chapter 08 | Auth and dashboard in chapter-07 |
| 08 | Contact CRUD and a viewer read path | Request validation and write permission are separate decisions | Scope comes from the authenticated user and API targets remain scoped | Database tests cover create, edit and delete plus 403, 404 and 422. Browser creation succeeded | Body-supplied workspace ID cannot choose ownership | CRUD in chapter-08 |
| 09 | Contacts can be assigned to a company or left unassigned | Foreign key and explicit workspace query cover different invariants | Separate migrations and optional company input match the tagged update | Browser review found a missing field on update. Fixed it, added regression checks for assigning, clearing and cross-workspace refusal, and confirmed assignment and clearing across real reloads | Foreign key exercise states the required tenant check | Revised chapter-09 contains the fix and its tests |
| 10 | Four stages and integer AUD amounts | Serde, framework enum derive and database string representation checked | New deals start in Prospect and the server parses enum inputs | Persistence test covers Won, unknown stage and negative amount | Terminal-state answer explains conditional write under concurrency | Typed pipeline in chapter-10 |
| 11 | Calendar date and completion time are separate fields | Civil date example preserves the business date | Completion checks tenant and updates only incomplete rows | Test orders by due date and repeats completion without changing the timestamp | Timezone answer keeps calendar dates out of instant conversion | Tasks and completion in chapter-11 |
| 12 | Feed reuses the CRM session | Summary DTO has a distinct response purpose | Scoped, sorted pagination and explicit fields in current implementation | Feature test covers guest 401, output shape and isolation. Browser feed showed both fixture rows | Stateless guard extension needs a separate credential design | Feed in chapter-12 |
| 13 | Editor queues a real export and sees the completed snapshot | Compiled job discovery and independent worker explained | One workspace snapshot, a bounded query and private download | Fake, direct job tests and real SQLite worker. Browser downloaded the completed export | Large dataset answer describes chunking and private storage | Queue and worker lab in chapter-13 |
| 14 | Local release and cutover rehearsal resolve chapter 01 | Compiled target, asset and process requirements stated | Initial release, fixture reconciliation and PHP fallback ordered | Release health was 200. Actual worker output matched both PHP fixture contacts. Changed fixture returned exit 1 | Forward migration answer protects existing readers during rollback | Release exercise in chapter-14 and a link back to start |

## Introduction review

| Chapter | Opening check |
| --- | --- |
| 01 | Opens on the North workspace’s contact feed, then explains how the learner’s Laravel experience applies to it. |
| 02 | Leads from Chapter 1’s request to a project the reader generates, checks and changes in their own directory. |
| 03 | Connects the status response to the need for a fixed set of deal states. |
| 04 | Contrasts a copyable deal stage with the text used by the contact feature. |
| 05 | Motivates optional data and parse errors with the deal-stage route. |
| 06 | Defines a workspace before introducing the schema and role flag. |
| 07 | Distinguishes signing in from deciding who may edit the workspace. |
| 08 | Uses an email edit to connect identity, role and workspace scope. |
| 09 | Accounts for existing contacts and optional company assignments. |
| 10 | Connects the earlier enum to the visible pipeline and AUD amounts. |
| 11 | Distinguishes a due date from a completion time before adding tasks. |
| 12 | Connects the Contacts page to a predictable JSON response and Chapter 1. |
| 13 | Connects a paginated feed to the reason for a background file export. |
| 14 | Starts with the completed app and sets up the local cutover rehearsal. |

## Chapter 2 follow-along check

I installed Laravel CLI 0.3.0 from Laravel’s published installer into an isolated directory on macOS arm64. The machine also had the older Laravel Installer 5.31.1. Checking `laravel --version` distinguished the two. The course run used Rust 1.99.0, Node 24.18.0 and npm 12.0.1.

`laravel new laravel-rust-crm --rust` generated the app, frontend dependencies and its environment. I applied the chapter’s SQLite configuration and verified the generated app key was preserved. `laravel migrate` ran three migrations. `laravel dev` started the web app, queue worker and Vite.

| Check | Observed result |
| --- | --- |
| Starter before route edits | The home page, `/up` and `/api/version` returned 200. The version response was `{"laravel":"0.1.3"}`. |
| Learner’s route | `/api/crm-status` went from 404 to 200 after saving the edits. The development watcher restarted the app and the endpoint returned `{"application":"Harbour CRM","online":true}`. |
| Code comparison | Seven locally written or edited files matched `chapter-02` at `dc0f0bb518b6277ba2c5c3c717274dd30e592059`, including the route, test and SQLite configuration. |
| API suite and compiler exercise | Both tests passed against the in-memory test configuration. Setting the Boolean to a string produced `E0308`. Both tests passed again after restoring the Boolean. |

A prior npm audit of the reference starter recorded high-severity advisories in the `vgpu` dependency chain.

## Executable and delivery evidence

- [Introduction research and before-and-after measurements](introduction-review.md)

- Checked formatting, Rust tests, TypeScript and frontend builds in a separate checkout at every course tag. The last checkpoint has 18 passing Rust tests.
- Built the Code with PHP site and checked all 14 generated chapter routes for six section headings, their GitHub tag and the next chapter link. The course index links to every chapter.
- Read back the 14 private lesson Pages and checked their headings, exercises and checkpoint links. Added navigation between the lessons.
- Used a local release with two synthetic contact rows to exercise the Contacts page, authenticated feed and SQLite worker. The downloaded file is the same export used in the migration rehearsal.
- Checked the Remotion intro in Studio at one frame per scene. The narration is a 38.32-second ElevenLabs v4 take using Sophia's Australian education voice. The video deliverable is an editable Studio preview.
