# Laravel Rust course QA

## Review scope

Each chapter opening was reviewed against the previous lesson and its own outcome. The remaining sections were reviewed against the launch or version-matched research and the accompanying code checkpoint. The code checks used macOS arm64, Rust 1.99.0, Node 24 and SQLite. Lesson pages and exercises use fictional CRM data.

## Section-by-section review

| Chapter | What you’ll build | From Laravel PHP | Build it | Verify it | Try it | Checkpoint |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | One contact-feed request gives the learner a starting point for Rust | Launch date and continued investment in PHP verified against Laravel. Ownership matches the Rust Book | The ordered fixture response and benchmark distinguish the HTTP contract, peak throughput, steady-load latency and build phase | The tagged contact-feed test confirms the fixture order, guest response and workspace isolation | Two questions precede the answers, which are collapsed by default on the website | Chapter 02 resumes with a typed status route and the Chapter 1 GitHub tag is linked |
| 02 | Starts the pinned app and adds a typed JSON route | Distinguishes Cargo, the app’s commands and npm assets | Fresh clone of chapter-01 built the assets, generated an app key, ran three SQLite migrations and served the starter | Starter health and version returned 200. The new route went from 404 to 200 with exact JSON. Both HTTP tests passed with the server stopped | Reproduced E0308 by giving a Boolean field a string, then restored the value and passed both tests again | Both lesson snippets reproduce the files in chapter-02 byte for byte. The lesson links to Chapter 3 |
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
| 02 | Follows Chapter 1’s request with the learner’s own endpoint and explains why the starter is checked before editing. |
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

On macOS arm64 with Rust 1.99.0, Node 24.18.0 and npm 12.0.1, I ran the revised instructions in a fresh clone of `chapter-01` at `9e6c70250fecd521b77372798fb0a8e93710052c`. The frontend build and SQLite migrations ran successfully.

| Request | Fresh starter | After the lesson edits |
| --- | --- | --- |
| `GET /up` | 200 | 200 |
| `GET /api/version` | 200, `{"laravel":"0.1.3"}` | 200, identical JSON |
| `GET /api/crm-status` | 404 | 200, `{"application":"Harbour CRM","online":true}` |

I copied the route file and appended the test directly from the written lesson. Git confirmed both files match `chapter-02` at `dc0f0bb518b6277ba2c5c3c717274dd30e592059`. The API suite passed both tests before and after reproducing `E0308`. The generated lesson has both full code blocks, a collapsed answer and working navigation to Chapter 3.

The pinned frontend install reported high-severity npm advisories for the `vgpu` dependency chain. This check ran on the local starter.

## Executable and delivery evidence

- [Introduction research and before-and-after measurements](introduction-review.md)

- Checked formatting, Rust tests, TypeScript and frontend builds in a separate checkout at every course tag. The last checkpoint has 18 passing Rust tests.
- Built the Code with PHP site and checked all 14 generated chapter routes for six section headings, their GitHub tag and the next chapter link. The course index links to every chapter.
- Read back the 14 private lesson Pages and checked their headings, exercises and checkpoint links. Added navigation between the lessons.
- Used a local release with two synthetic contact rows to exercise the Contacts page, authenticated feed and SQLite worker. The downloaded file is the same export used in the migration rehearsal.
- Checked the Remotion intro in Studio at one frame per scene. The narration is a 38.32-second ElevenLabs v4 take using Sophia's Australian education voice. The video deliverable is an editable Studio preview.
