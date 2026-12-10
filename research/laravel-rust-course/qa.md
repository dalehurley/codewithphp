# Laravel Rust course QA

## Review scope

Each chapter opening was reviewed against the previous lesson and its own outcome. The remaining sections were reviewed against the launch or version-matched research and the accompanying code checkpoint. The code checks used macOS arm64, Rust 1.99.0, Node 24 and SQLite. Lesson pages and exercises use fictional CRM data.

## Course editorial and continuity review

Reviewed all 14 chapters and the overview in order, from the first response review to the rollback and independent exercise. Compared with site commit `cc21d00`, the course went from 14,409 to 13,063 prose units, a 9.3% reduction. The count excludes fenced examples, link destinations and frontmatter. All 174 fenced examples match the previous version byte for byte.

| Chapter | What the revision carries forward |
| --- | --- |
| 01 · Why Laravel Rust? | Establishes North’s response contract and returns to it in the feed and cutover. |
| 02 · Quick start | Maps Composer and Artisan tasks to Cargo and the Laravel CLI, then turns the response review into a test. |
| 03 · Rust types and Cargo | Connects PHP backed enums to the same four stages readers later persist and display. |
| 04 · Ownership and borrowing | Gives readers a choice between borrowing text and transferring its ownership, then calls back to the contact insert. |
| 05 · Errors, traits and async | Connects a PHP enum lookup to `Result` and `Option`, with the same async pattern readers later use for database calls. |
| 06 · Workspaces and migrations | Introduces the account that survives an upgrade and makes the normal database handoff explicit. |
| 07 · Sessions and team access | Maps PHP middleware and `$request->user()` to their Rust counterparts and explains that Harbour Demo represents North in browser exercises. |
| 08 · Contacts | Follows the owned name from the form to the insert. The browser lab keeps Ada for the next lesson and tests deletion on a separate contact. |
| 09 · Companies | Reuses Ada’s existing row and applies the same workspace condition to the contact and company lookups. |
| 10 · Deals | Reuses the stage enum across SQLite, the Rust model and React, with a renewal that reaches Won when confirmed. |
| 11 · Tasks | Follows the deal board with the team’s next actions. Connects PHP date casts and a `whereNull` update to Rust’s date types and retry handling. |
| 12 · JSON contact feed | Returns to Chapter 1 and connects a scoped PHP API Resource to the Rust paginator and summary. |
| 13 · Queued exports | Connects a PHP queued job to the Rust worker and makes the transition from the paused-worker lab to release explicit. |
| 14 · PHP-to-Rust cutover | Closes the original feed scenario and asks readers to independently build and test an open-deals feed. |

In Chromium on the Chapter 8 checkpoint, the editor saved Ada as `ada-ch09@example.test`, the viewer saw it, and deleting a separate contact left Ada in place. Chapter 9’s printed setup reused that row. Its migration preserved Ada’s ID, workspace, name and email and added a null company.

A sample implementation of the final exercise passed two Laravel Rust feature tests. The North viewer received the expected two open deals and total of two. The guest request returned 401. Removing either the workspace filter or the open-stage filter made the viewer test fail. The implementation was checked in a disposable app so readers can build their own.

The site build and link checks passed. Chromium at 390px and 1280px verified all 14 chapters, the 13 forward links, the Ada handoff and the independent exercise. The course overview and all 14 mirrored Pages were read back and checked against the editorial changes.

## Laravel Rust v0.3.0 compatibility

On 10 December 2026, Laravel CLI 0.5.2 generated the v0.3.0 starter. The course pins the v0.3.0 framework crate with SQLite and uses Rust 1.99.0. The 14 `v0.3.0-chapter-NN` reference tags each have a lockfile that resolves the same framework version. [CLI release](https://github.com/laravel/cli-releases/releases/tag/v0.5.2) · [Framework upgrade guide](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/upgrade.md) · [Final checkpoint](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-14)

The new starter declares its migrations at module level. The eight learner-authored migration examples now use the framework’s concrete `Transaction` type. The migration verifiers open SQLite with query-only mode and close their connections between migration commands. Older chapter QA entries below record the original version and results.

| Check | Observed result |
| --- | --- |
| CLI and starter | Three migrations applied. The framework version endpoint under `laravel dev` returned `0.3.0`, the status route returned `online: true` and both API tests passed |
| Reference code | The final v0.3.0 checkpoint passed formatting and Clippy checks |
| Chapter pages | All 14 site routes and their versioned links passed at 390px and 1280px. The course overview and all 14 mirrored Pages were read back with the updated versions and links |
| Documentation | Checked 69 distinct pinned guide files against the published crate. The site build and link checks passed |
| Chapter 2–13 replay | All 38 Rust tests passed. The queued export returned 404 before the worker ran, then downloaded Ada and Zoe from SQLite. The revised checks caught all five seeded export faults |
| Chapter 14 release | The optimised binary returned 200 on `/up`. The worker and signed-in feed passed, all six seeded cutover faults were caught, and rollback restored all 287 bytes of the original PHP response |

## Section-by-section review

| Chapter | What you’ll build | From Laravel PHP | Build it | Verify it | Try it | Checkpoint |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | The North workspace’s contact feed gives the learner a starting point and introduces the response review | Launch date and continued investment in PHP verified against Laravel. Ownership matches the Rust Book | The benchmark separates peak throughput from response time at a steady request rate | The tagged contact-feed test confirms the fixture order, guest response and workspace isolation | Two short JSON samples and a workspace rule support three steps ending with Pass or Needs a fix. The worked answer identifies the extra South contact and gives the expected order | The learner moves from checking a sample on the page to testing their own route in Chapter 2 |
| 02 | Installs the new Laravel CLI and generates a project for the reader to build | Distinguishes the new CLI, the compiled app’s commands, Cargo and Vite | Official installer delivered Laravel CLI 0.3.0. The generated app was configured for SQLite and three starter migrations ran | Starter health and version returned 200. Saving the learner’s route triggered a restart and returned the expected JSON. Both tests passed | The string value reproduced E0308. Restoring the Boolean made both tests pass again | Seven files written or edited in the generated project matched the Chapter 2 GitHub reference byte for byte |
| 03 | A Harbour follow-up list gives the four stages a purpose | Compares Eloquent’s backed enum and Composer’s two files with the Rust stage and Cargo | Complete learner-authored type and module edits match the tagged implementation and pass `cargo check --locked` | Public import works. The test checks all four labels and closed flags. Both Chapter 2 API tests still pass | Added OnHold, reproduced E0004, applied the worked answer, passed the expanded test and restored the four-stage version | GitHub tag identifies the original unit test. Chapter 4 picks up with an owned string |
| 04 | Follow a padded contact name from the form to the saved value | Maps a PHP trim and PHP reference to Rust’s separate ownership and borrow rules | The complete type and module edits match the tagged implementation | Four inputs check reading, trimming and moving. Reproduced E0382 and restored the passing test | Reproduced E0502 in a side-by-side preview. A separate owned copy preserves the original. Reading before the trim also works when you only need the earlier value | Five tests pass across the course app. Chapter 5 moves from valid text to missing and invalid input |
| 05 | A real URL lookup returns a stage or 404 | Maps PHP backed enums and feature tests to Rust’s Option, Result, FromStr and await | Complete parser, module and route edits compiled on Laravel Rust v0.1.3 | Four valid stages tested as parser inputs and HTTP requests. Unknown input returns 404. Revised tests caught all seven seeded faults | Reproduced the empty-cell failure, fixed it, then proved the test rejects a typo swallowed by the default | Nine tests pass. Chapter 6 takes await to the database |
| 06 | Ada’s account must survive adding a workspace link | Compares Artisan and the Laravel CLI and explains the nullable link and edit flag | Two migrations and three model edits match the tagged implementation | Ada kept her ID, a NULL workspace and edit flag 0. Running migrate twice added only two entries. Revised tests caught all four seeded faults | Retirement test failed with the workspace still linked, then passed after deleting it. A cascade that removes the user is caught | Twelve Cargo tests pass. Chapter 7 uses workspace and edit fields at sign-in |
| 07 | Ada’s account shows why identity, workspace and edit permission are separate decisions | Maps Laravel PHP middleware and feature tests to the Rust session guard and application checks | Nine implementation files match the tagged code | Four team-access tests passed. Both demo roles signed in and out through the browser | A signed-in Ada received 403. Correcting the predicted redirect made the test pass | Sixteen Cargo tests pass. Chapter 8 applies the server check to real contact writes |
| 08 | Follows Ada’s email correction from form to database | Maps PHP Form Requests and scoped Eloquent queries to typed input, membership and editor checks | Ten implementation and fixture files match the tagged code | Tests cover persisted CRUD, stable ordering, scoped reads, and 403, 404 and 422 responses | A submitted South workspace ID left Ada’s row in the editor’s North workspace | Twenty Cargo tests pass. Chapter 9 adds a company within the same workspace |
| 09 | Starts with Ada’s existing contact and adds an optional company | Maps a nullable Eloquent foreign key to Option and shows what workspace permission adds | Twelve implementation files match the revised chapter-09 tag | Checks the upgraded row, both company lists, persisted assignment and clearing, and contacts left after company deletion | Reproduces a rejected South assignment and checks Ada’s original North company | Chapter 10 uses the same workspace rules for the deals pipeline |
| 10 | A $125 renewal moves through three columns | Connects an Eloquent enum cast to the Rust enum, SQLite text and React props | Eight implementation files match the checkpoint, and the enum now has the same persisted representation | Pipeline tests check saved cents, stage validation, amount bounds and viewer access | Moves North’s deal and checks that South’s original stage survives the rejected request | Chapter 11 adds tasks for follow-up work |
| 11 | Two renewal follow-ups introduce due dates and completion times | Models due dates as calendar days and completion as an optional instant | Nine implementation files match chapter-11 | Tests cover order, invalid dates, workspace access and repeat completion | Moves the test clock from 02:00 to 04:00 UTC and checks that the first completion survives | Chapter 12 serves a scoped JSON feed |
| 12 | Returns to the Chapter 1 comparison and asks whose rows the feed counts | Maps an Eloquent API Resource to a typed contact summary | Six implementation files match chapter-12 | Tests cover the four fields, guest responses and sorted pagination | Checks all 21 North IDs and the same workspace total across both pages | Chapter 13 uses the workspace boundary for an export |
| 13 | An editor queues a file and a workspace member downloads the latest completed result | Maps PHP dispatch to compiled Rust jobs, a stored workspace ID and a separate worker | Eleven implementation files match chapter-13 | Tests check replacement, private download headers and the 500/501 boundary | Queues with Ada, adds Zoe while the worker is off, then checks both contacts in the downloaded file | Chapter 14 uses the export in the local cutover rehearsal |
| 14 | Runs the Chapter 13 app in release mode and models the switch of one read-only feed | Explains the compiled binary, runtime assets and matching web and worker versions | Reader creates two PHP fixtures and two checks | Health, sign-in, worker download and live feed pass on the release | Selected PHP, switched to Rust, triggered a mismatch and restored the original PHP response | Updated GitHub reference and course overview |

## Introduction review

| Chapter | Opening check |
| --- | --- |
| 01 | Opens on the North workspace’s contact feed, then explains how the learner’s Laravel experience applies to it. |
| 02 | Leads from Chapter 1’s request to a project the reader generates, checks and changes in their own directory. |
| 03 | Opens on the sales team’s follow-up list and carries the Chapter 2 Boolean type check into a business rule. |
| 04 | Opens on the Laravel PHP trim the reader already knows and shows why the import preview needs two versions of the name. |
| 05 | Opens with two URL requests and reuses their parser for a CSV import preview. |
| 06 | Starts with an existing user to explain why the workspace link starts empty and editing needs an explicit grant. |
| 07 | Follows Ada from her unassigned account in Chapter 6 to the dashboard decisions. |
| 08 | Uses Ada’s email correction to connect validation, the editor role and workspace scope. |
| 09 | Opens with Ada’s existing contact and the need to assign or clear her company. |
| 10 | Follows a renewal from Prospect through Qualified to Won using the enum from Chapter 3. |
| 11 | Opens with a renewal quote and a call due on different calendar days. |
| 12 | Revisits the Chapter 1 contact feed and introduces workspace-specific pagination. |
| 13 | Leads from the paginated feed to a file and asks which contacts the worker will read. |
| 14 | Returns to Chapter 1’s workspace check and gives the reader a reason to rehearse a fallback. |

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

## Chapter 3 before-and-after check

The baseline is the previous Chapter 3 draft at site commit `55532f8` and its original unit test at CRM checkpoint `chapter-03` (`d559c1b`). For the follow-along run, I copied a completed Chapter 2 app generated with Laravel CLI 0.3.0 into a temporary directory, then applied the printed Chapter 3 instructions. The run used Rust 1.99.0 on macOS arm64.

| Measure | Before | After |
| --- | --- | --- |
| Rust code blocks in Build it and Verify it | 1 enum declaration, with methods, module wiring and test left to the reader | 4 blocks covering the type and both methods, both module edits, and the complete test |
| Deliberate stage-rule regressions detected | 4 out of 8 (50%) | 8 out of 8 (100%) |
| What a reader can reproduce in the OnHold exercise | Add the variant and build. The explanation names the affected method | Reproduce E0004, apply the exact fix, check the new case and restore the original four cases |

For the regression comparison, each trial changed either a stage’s label or its closed flag in the same implementation. Both suites passed before any changes. Each trial ran both suites separately and counted a failing assertion as catching the change.

| Stage | Original test caught | Walkthrough test caught |
| --- | --- | --- |
| Prospect | Wrong closed flag | Wrong label and wrong closed flag |
| Qualified | Wrong label | Wrong label and wrong closed flag |
| Won | Wrong closed flag | Wrong label and wrong closed flag |
| Lost | Wrong closed flag | Wrong label and wrong closed flag |

The follow-along began with two passing API tests. The printed module edits passed `cargo check --locked`, and the new stage test and both API tests passed. Adding only `OnHold` reproduced `error[E0004]` at the `match` in `as_str`. Applying the worked answer made the five-case test pass. Removing the exercise edits returned the project to the four-stage version with three passing tests.

Chromium checks at 390px and 1280px rendered all seven sections, the stage table and the code. The answer opened on click and the Chapter 4 link loaded. The Astro build and internal link checks also passed.

These measurements establish the coverage and reproducibility of the examples. A learner study would be needed to measure comprehension or completion time.

To reproduce the code checks with the course Rust toolchain on PATH, run this from the site checkout with your completed Chapter 2 project and the CRM reference repository.

```bash
python3 research/laravel-rust-course/verify-chapter-03.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 4 before-and-after check

The baseline is the previous Chapter 4 draft at site commit `747550f` and its original unit test in CRM checkpoint `chapter-04` (`03766b1`). I copied the CLI-generated Chapter 2 app, applied the printed Chapter 3 edits, then followed the new Chapter 4 instructions. The run used Rust 1.99.0 on macOS arm64.

| Measure | Before | After |
| --- | --- | --- |
| Rust code blocks in Build it and Verify it | One fragment with two methods. The rest of the type, module wiring and test were described in prose | Three blocks with the complete type, module edits and a public integration test |
| Inputs exercised by the normalisation test | One name with spaces at the edges | Four inputs covering edge spaces, an already-clean name, tabs and newlines, and repeated internal spaces |
| Seeded normalisation errors detected | 3 out of 5 (60%) | 5 out of 5 (100%) |
| Borrowing exercise | A one-line prompt asks why a borrow fails | A copyable test reproduces the compiler error, and a one-line fix lets both original and cleaned values be read after trimming |

Both test versions passed on the same unmodified implementation. Each trial then changed one operation and ran both tests independently.

| Seeded error | Original test | Revised test |
| --- | --- | --- |
| Construction trims before the original is read | Caught | Caught |
| Reading hides untrimmed text | Caught | Caught |
| Trimming leaves trailing whitespace | Caught | Caught |
| Trimming removes spaces and leaves tabs and newlines | Missed | Caught |
| Trimming collapses repeated spaces inside the name | Missed | Caught |

The extra read after `into_string()` reproduced E0382. The import preview reproduced E0502 while holding a borrowed view across the trim. Keeping an owned original allowed both assertions after the trim. Moving the borrow’s last use before the trim also compiled and passed. The final working app passed two contact-name tests, one deal-stage test and both API tests.

Chromium checks at 390px and 1280px verified the three exercise steps, the collapsible answer and the Chapter 5 link. The Astro build and internal link checks also passed.

These results measure the code and the steps readers can reproduce. Measuring comprehension would require a learner study.

To replay the checks with the course Rust toolchain on PATH, run this from the site checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-04.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 5 before-and-after check

The baseline is the previous draft at site commit `fd097f3` and its original parser and HTTP tests at CRM checkpoint `chapter-05` (`d369bb6`). I copied the CLI-generated Chapter 2 app, applied the printed Chapter 3 and 4 edits, then followed Chapter 5 on Rust 1.99.0 with Laravel Rust v0.1.3.

| Measure | Before | After |
| --- | --- | --- |
| Rust code blocks in Build it and Verify it | 1 optional-input helper. The parser, route and tests were outlined in prose | 7 edits with the parser, module and route code, plus both tests |
| Cases checked by each suite | 3 parser inputs and 2 HTTP requests | 7 parser inputs and 5 HTTP requests |
| Seeded parser and HTTP faults detected | 4 out of 7 (57%) | 7 out of 7 (100%) |
| CSV exercise | A question with a written answer | A test readers can run before and after a fix, with five inputs and a check that typos still fail |

Both versions passed on the same unmodified implementation. Each trial changed one operation and ran the original and revised tests independently. The CSV exercise was checked separately.

| Seeded fault | Original tests | Revised tests |
| --- | --- | --- |
| Missing input returns an error | Caught | Caught |
| The parser accepts `ready` | Caught | Caught |
| The parser reads `won` as `Lost` | Caught | Caught |
| An unknown HTTP lookup returns 400 | Caught | Caught |
| The parser rejects `qualified` | Missed | Caught |
| The optional parser treats supplied empty text as absent | Missed | Caught |
| The response marks `prospect` as closed | Missed | Caught |

The printed CSV starter failed on `Some("")`. The worked answer passed all five input cases. Replacing error propagation with `unwrap_or(None)` then caused the typo assertion to fail. Restoring the worked answer gave nine passing Cargo tests. The site build and internal link checks passed. Chromium checks at 390px and 1280px verified the lesson, the answer disclosure and the Chapter 6 link.

These results measure reproducibility and test coverage. Comprehension would require a learner study.

To replay the checks from the site checkout, put the course Rust toolchain on PATH and run this command with your Chapter 2 project and the CRM reference checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-05.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 6 before-and-after check

The baseline is the previous Chapter 6 draft at site commit `b7e81dd` and its original test at CRM checkpoint `chapter-06` (`e25f2d3`). I rebuilt the course app from the CLI-generated Chapter 2 app and the printed edits through Chapter 5, then followed Chapter 6 with Laravel CLI 0.3.0, Laravel Rust v0.1.3 and Rust 1.99.0. The rehearsal used a separate on-disk SQLite file. The model and retirement tests used the course’s isolated test database.

| Measure | Before | After |
| --- | --- | --- |
| Rust code blocks in Build it and Verify it | One schema-builder fragment | Six edits covering two migrations, the models and the tests |
| Existing-account upgrade | Suggested running the migrations on an existing or clean database | Inserts Ada before either migration exists, compares the same account after the upgrade, then repeats the command |
| Workspace tests readers write and run | One assignment and default test at the checkpoint | Three runnable tests for membership and roles, invalid data and user survival after workspace deletion |
| Seeded schema faults detected | 1 out of 4 (25%) | 4 out of 4 (100%) |

Ada kept the same ID and email after the upgrade. Her `workspace_id` was `NULL` and her `can_edit` was `0`. The migration history gained exactly two entries. Re-running the command left the row and migration history unchanged.

Both test suites passed on the unmodified migrations. For each trial, I changed one schema rule, rebuilt the app and ran the original test and the three revised tests separately.

| Seeded schema fault | Original test | Revised tests |
| --- | --- | --- |
| Editing defaults to true | Caught | Caught |
| Duplicate workspace names allowed | Missed | Caught |
| Membership can point to a missing workspace | Missed | Caught |
| Deleting a workspace also deletes its users | Missed | Caught |

The printed retirement test failed with the user still linked to North. Adding the worked delete call made the test pass. All 12 Cargo tests then passed. The site build and internal-link checks passed. Chromium checks at 390px and 1280px verified the exercise, answer disclosure and Chapter 7 link.

The measurements cover the walkthrough and its tests. Measuring learner comprehension would require a learner study.

With the course Rust toolchain, Laravel CLI and `sqlite3` on PATH, replay the checks from the site checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-06.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 7 before-and-after check

The baseline is the previous draft at site commit `fa6a585` and the two Chapter 7 tests added at CRM checkpoint `chapter-07` (`8c4bafe`). I started with the CLI-generated Chapter 2 app and applied the printed edits through Chapter 7 using Rust 1.99.0 and Laravel Rust v0.1.3.

| Measure | Before | After |
| --- | --- | --- |
| Rust and TSX blocks in Build it and Verify it | 0. The four build steps described the changes in prose | 10 blocks covering nine implementation files and the complete test file |
| Chapter 7 tests | Two checkpoint tests for sign-in and basic workspace access | Four tests covering guest redirect, valid credentials, two workspaces, role enforcement and an unassigned user |
| Deliberate regressions detected | 1 out of 5 (20%) | 5 out of 5 (100%) |
| Learner exercise | A question about hiding a button | Run Ada’s request, observe 403 and correct the assertion. A viewer’s denied editor check is already covered in the preceding test |

Both suites passed on the unmodified app. Each trial changed one behaviour in the local test copy and ran both suites.

| Seeded behaviour | Original tests | Revised tests |
| --- | --- | --- |
| Successful login goes to the welcome page | Caught | Caught |
| An unassigned user receives 404 instead of 403 | Missed | Caught |
| Every member’s dashboard shows North | Missed | Caught |
| An editor’s dashboard shows the Viewer label | Missed | Caught |
| The editor check rejects an assigned editor | Missed | Caught |

All 16 Cargo tests passed after restoring the reference behaviour. TypeScript and the frontend build passed. Each demo role used a fresh Chromium session against the local CRM. Both roles were redirected to sign in, saw their role on the dashboard, signed out and were redirected to sign in when revisiting the protected route.

The site build and link checks passed. Chromium checks at 390px and 1280px verified the exercise, worked answer and Chapter 8 link. The measurements cover the printed walkthrough and its tests. Measuring learner comprehension would require a learner study.

With the course Rust toolchain, Laravel CLI, `sqlite3`, Node, Chrome and the site's Playwright dependency installed, replay the checks from the site checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-07.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 8 before-and-after check

The baseline is the draft at site commit `def51a3` and the original contact tests at CRM checkpoint `chapter-08` (`9442226`). I replayed the printed examples from the CLI-generated Chapter 2 app and applied the full Chapter 8 walkthrough with Rust 1.99.0, Laravel Rust v0.1.3 and SQLite.

| Measure | Before | After |
| --- | --- | --- |
| Rust and TSX blocks in Build it and Verify it | One partial query | Twelve blocks covering the schema, backend, React pages and tests |
| Contact tests | Two tests for the editor flow and write boundaries | Four tests including the viewer’s scoped and ordered list and the ownership exercise |
| Seeded contact faults detected | 2 out of 6 | 6 out of 6 |
| Workspace exercise | A question with a written answer | Submit South’s ID as a North editor, observe the failed South assertion, and check the persisted North row |

Both suites passed on the unmodified app. For each trial, I changed one behaviour in an isolated copy and ran both suites before restoring the app.

| Seeded fault | Original tests | Revised tests |
| --- | --- | --- |
| Email case is kept | Caught | Caught |
| The form accepts a malformed email | Caught | Caught |
| The list shows contacts from both workspaces | Missed | Caught |
| Identical names sort by ID in reverse order | Missed | Caught |
| The create path changes the contact name to uppercase | Missed | Caught |
| Updating a contact uses its ID without checking the workspace | Missed | Caught |

The exercise request returned a redirect, and the assertion for South failed. Switching the assertion to the editor’s workspace passed. The complete Cargo suite finished with 20 passing tests. The site build and link checks passed. Chromium checks at 390px and 1280px verified the lesson’s exercise, worked answer and Chapter 9 link.

TypeScript and the frontend build passed. In Chromium, the editor created Ada, changed her email and deleted the record. Reloads confirmed that the edit and deletion persisted. A separate viewer session saw the corrected email and no write controls.

The results measure reproducibility and test coverage. Measuring reader comprehension would require a learner study.

With the course Rust toolchain, Laravel CLI, `sqlite3`, Node, Chrome and the site's Playwright dependency installed, replay the checks from the site checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-08.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 9 before-and-after check

The baseline is the draft at site commit `b6f90cc` and the company-specific test at CRM checkpoint `chapter-09` (`6ab9f00`). I applied the printed walkthrough from the CLI-generated Chapter 2 app through Chapter 9 with Rust 1.99.0, Laravel Rust v0.1.3 and SQLite.

| Measure | Before | After |
| --- | --- | --- |
| Rust and TSX blocks in Build it and Verify it | One partial workspace check | Thirteen blocks covering the migrations, models, handlers, forms and tests |
| Company-specific tests | One test for assignment, clearing and rejection across workspaces | Four tests covering those rules, scoped company lists, viewer restrictions and contact survival on deletion |
| Upgrade with an existing contact | Described leaving the link empty | Save Ada before adding the column, then check her original row and its new NULL link |
| Seeded company faults detected | 2 of 6 | 6 of 6 |
| Workspace exercise | A question with a written answer | Run a request with a real South company, observe 404 and confirm Ada’s previous North assignment |

The SQLite checks found the same contact ID, workspace ID, name and email before and after the migration. The new `company_id` was `NULL`. In the exercise the redirect assertion failed with 404. The corrected test verified the same North company was still saved.

Both suites passed on the unmodified app. Each trial changed one behaviour in the isolated copy, ran both suites and restored the app.

| Seeded fault | Original test | Revised tests |
| --- | --- | --- |
| The contact update drops `company_id` | Caught | Caught |
| Contact creation accepts a company from another workspace | Caught | Caught |
| The selector lists companies from both teams | Missed | Caught |
| Company names are listed in reverse order | Missed | Caught |
| Company deletion also deletes its contacts | Missed | Caught |
| A viewer can create a company | Missed | Caught |

All 24 Cargo tests passed after restoring the reference code. TypeScript and the frontend build passed. In Chromium, the editor added Northwind Studio and assigned it to the same Ada added before migration. Both the assignment and clearing it survived a full reload.

The site build and internal-link checks passed. Chromium checks at 390px and 1280px verified the outcome table, exercise, worked answer and Chapter 10 link.

The measurements cover the walkthrough and its tests. Measuring reader comprehension would require a learner study.

With the course Rust toolchain, Laravel CLI, `sqlite3`, Node, Chrome and the site's Playwright dependency installed, replay the checks from the site checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-09.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 10 before-and-after check

The baseline is the previous draft at site commit `eae1383` and the original pipeline test at CRM checkpoint `chapter-10` (`d27b560`). I replayed the examples from the CLI-generated Chapter 2 app through Chapter 10 using Rust 1.99.0, Laravel Rust v0.1.3 and SQLite. The enum attributes match the tag while preserving the parser readers wrote in Chapter 5.

| Measure | Before | After |
| --- | --- | --- |
| Rust and TSX blocks in Build it and Verify it | One stage input snippet | Ten blocks covering storage, handlers, the board and tests |
| Pipeline tests | One test for create, Won, invalid stage and negative amount | Four tests covering intermediate stages, amount bounds, the viewer’s board and scoped moves |
| Deliberately seeded pipeline faults caught | 2 of 6 | 6 of 6 |
| Workspace exercise | A written question about final stages | Move North’s deal, observe 404 for South and check both saved rows |

Both suites passed on the unmodified app. Each trial changed one rule in an isolated copy, ran the two suites separately and restored the code.

| Seeded fault | Original test | Revised tests |
| --- | --- | --- |
| New deals start in Qualified | Caught | Caught |
| Negative amounts are accepted | Caught | Caught |
| Amounts above the maximum are accepted | Missed | Caught |
| The board lists deals from both teams | Missed | Caught |
| Moving a deal ignores workspace scope | Missed | Caught |
| A viewer can move a deal | Missed | Caught |

The exercise moved North’s renewal to Won and rejected the South move with 404. Reloading both rows from SQLite confirmed South stayed Qualified. The site build and link checks passed. Chromium checks at 390px and 1280px verified the lesson’s table, exercise, answer and Chapter 11 link.

All 28 Cargo tests passed after restoring the application code. TypeScript and the frontend build passed. Chromium showed the renewal at $125.00 in Prospect, Qualified and Won, and after reloading Won. A fresh viewer session saw the saved Won deal without add or move controls. The HTTP test verified a viewer move returned 403 and kept the original stage.

The walkthrough keeps the note about future terminal stages. The board supports moves between all four stages. Measuring reader comprehension would require a learner study.

With the course Rust toolchain, Laravel CLI, `sqlite3`, Node, Chrome and the site's Playwright dependency installed, replay the checks from the site checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-10.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 11 before-and-after check

The baseline is the previous draft at site commit `ad915fc` and the original task test at CRM checkpoint `chapter-11` (`ceb35aa`). I replayed the examples from the CLI-generated Chapter 2 app through Chapter 11 using Rust 1.99.0, Laravel Rust v0.1.3 and SQLite.

| Measure | Before | After |
| --- | --- | --- |
| Rust and TSX blocks in Build it and Verify it | One conditional update fragment | Ten blocks covering the migration, model, handlers, page and tests |
| Task tests | One test for due-date order and immediate repeat completion | Four tests covering stable ties, invalid dates, access rules and repeat completion with a controlled clock |
| Deliberately seeded task faults caught | 2 of 6 in this run | 6 of 6 |
| Learner exercise | A written question about dates and time zones | Complete at 02:00 UTC, retry at 04:00 UTC and check the response and saved timestamp |

Both suites passed on the unmodified app. Each trial changed one rule in an isolated copy, ran both suites and restored the task code.

| Seeded fault | Original test | Revised tests |
| --- | --- | --- |
| Due dates are sorted latest first | Caught | Caught |
| Tasks with the same due date use reverse ID order | Missed | Caught |
| The list includes tasks from both teams | Missed | Caught |
| A viewer can complete a task | Missed | Caught |
| Completion ignores workspace scope | Missed | Caught |
| A retry overwrites the first completion time | Caught in this run | Caught |

I also ran the original assertions with both requests held at the same instant. They passed with the flawed update in place, because the overwritten value happened to be identical. The revised exercise caught that fault using its two fixed instants. With the reference update restored, the 04:00 UTC request succeeded and left the 02:00 UTC timestamp intact.

All 32 Cargo tests passed with the reference task code restored. TypeScript and the frontend build passed. A Chromium editor in Australia/Sydney created the January 15 quote before the January 12 call and saw the call first. After completing and reloading the call, it still showed Complete and 2027-01-12. A separate viewer in America/Los_Angeles saw the same date and completion state with no write controls.

The site build and internal-link checks passed. Chromium checks at 390px and 1280px verified the lesson’s time-type table, worked answer and Chapter 12 link.

The measurements cover reproducibility and test coverage. Measuring reader comprehension would require a learner study.

With the course Rust toolchain, Laravel CLI, `sqlite3`, Node, Chrome and the site's Playwright dependency installed, replay the checks from the site checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-11.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 12 before-and-after check

The baseline is the previous draft at site commit `06dbe2f` and the original contact-feed test at CRM checkpoint `chapter-12` (`0f714a1`). I replayed the examples from the CLI-generated Chapter 2 app through Chapter 12 with Rust 1.99.0, Laravel Rust v0.1.3 and SQLite.

| Measure | Before | After |
| --- | --- | --- |
| Rust and TSX blocks in Build it and Verify it | One partial query | Seven blocks covering the summary, handler, route, link and tests |
| Contact-feed tests | One test using a single page | Three tests for guest responses, the exact four fields and the two-page boundary |
| Deliberately seeded feed faults caught | 1 of 6 | 6 of 6 |
| Learner exercise | A written question about a stateless client | Check the same workspace total and exact IDs on page one and page two |

Both suites passed on the reference implementation. Each trial changed one rule in an isolated app, ran the suites separately and restored the code.

| Seeded fault | Original test | Revised tests |
| --- | --- | --- |
| Names sort in reverse | Caught | Caught |
| Page size grows from 20 to 25 | Missed | Caught |
| Page two repeats page one | Missed | Caught |
| The response overstates the total | Missed | Caught |
| Contacts with the same name use reverse ID order | Missed | Caught |
| The response drops saved company IDs | Missed | Caught |

The exercise’s expectation of 22 failed with an actual total of 21. Changing it to 21 passed on both pages. The exact ID lists also passed, including the two Zoes split across the page boundary. The site build and link checks passed. Chromium checks at 390px and 1280px verified the lesson’s pagination table, worked answer and Chapter 13 link.

All 35 Cargo tests passed with the reference code restored. TypeScript and the frontend build passed. In Chromium, a signed-in viewer opened the JSON link and followed the next-page URL. The pages returned 20 and one distinct North rows, respectively, with a total of 21 on both. Sam appeared on neither page. A fresh guest JSON request returned 401.

The measurements cover reproducibility and test coverage. Measuring reader comprehension would require a learner study.

With the course Rust toolchain, Laravel CLI, `sqlite3`, Node, Chrome and the site's Playwright dependency installed, replay the checks from the site checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-12.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 13 before-and-after check

The baseline is the previous lesson at site commit `77516fa` and the two original export tests at CRM checkpoint `chapter-13` (`6e16302`). The replay starts in a copy of the Laravel CLI-generated Chapter 2 app and applies the printed examples through Chapter 13 with Laravel Rust v0.1.3, Rust 1.99.0 and SQLite.

| Measure | Before | After |
| --- | --- | --- |
| Rust and TSX blocks in Build it and Verify it | 0 | 14 covering the migration, model, job, handlers, page controls and tests |
| Focused export tests | 2 | 3, covering dispatch, fresh contents, download headers and the 500/501 boundary |
| Deliberately seeded export faults caught | 1 of 5 | 5 of 5 |
| Learner exercise | A written question about exporting 100,000 contacts | Queue with one contact, save another, run the SQLite worker and inspect the downloaded file |

Both suites passed on the reference implementation. Each trial changed one rule in the temporary app, ran the original and revised suites separately, then restored the source.

| Seeded fault | Original tests | Revised tests |
| --- | --- | --- |
| The job includes a second workspace’s contact | Caught | Caught |
| A second export keeps stale file contents | Missed | Caught |
| The download omits `no-store` | Missed | Caught |
| A valid 500-contact export is rejected | Missed | Caught |
| A 501-contact export is silently truncated | Missed | Caught |

The 11 implementation files assembled in the walkthrough matched the Chapter 13 reference. At 500 contacts the job saved a complete file. The 501st contact made the job return an error, and the prior file and its generation time survived. The full Cargo suite passed 38 tests.

In Chromium, SQLite held one pending job while the first download returned `404`. The browser added Zoe before the worker started. The worker drained the queue and the browser downloaded `contacts.json` containing Ada and Zoe in ID order, with the four expected fields.

The site build and link checks passed. Chromium at 390px and 1280px found all seven lesson sections, the five exercise steps, the answer disclosure and the Chapter 14 link. The Pages readback preserved all 17 code blocks and both adjacent chapter links. These checks measure reproducibility and regression coverage. Reader comprehension would require a learner study.

With the course Rust toolchain, Laravel CLI, `sqlite3`, Node, Chrome and the site’s Playwright dependency installed, replay the checks from the site checkout.

```bash
python3 research/laravel-rust-course/verify-chapter-13.py \
  --project /path/to/your/chapter-2/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Chapter 14 before-and-after check

The baseline was the previous lesson at site commit `2856c0a` and the original export comparator at CRM checkpoint `chapter-14` (`a56f6b2`). The replay started from an isolated copy of `chapter-13` with the learner’s existing CRM code. The frontend and optimised release were built with Rust 1.99.0 and Laravel Rust v0.1.3. The browser replay reused those build outputs and ran the printed steps on a fresh SQLite database.

| Measure | Before | After |
| --- | --- | --- |
| Inline fixture, comparison and capture blocks | 0 | 5 covering two PHP fixtures, both checks and the HTTP capture |
| Deliberately seeded faults caught | 1 of 6 | 6 of 6 |
| Learner exercise | Written question about when to remove database columns | Select PHP, check and select Rust, reproduce a mismatch, then restore the original response byte for byte |

The original and revised checks both passed on the matching fixtures. Each trial changed one rule in a copy of the real download or saved HTTP response. The original checks compared CSV and JSON exports. The revised lesson kept that comparison and also checked the feed.

| Seeded fault | Original checks | Revised checks |
| --- | --- | --- |
| Changed name in the export and feed | Caught | Caught |
| Contact missing from the feed only | Missed | Caught |
| South contact included in North’s feed | Missed | Caught |
| Feed rows reversed | Missed | Caught |
| Incorrect feed total | Missed | Caught |
| A feed row omits `company_id` | Missed | Caught |

The release binary returned `200` on `/up` and `401` on a guest JSON request. Chromium signed in as the demo editor, queued the export and downloaded the file generated by the release worker. The download matched both PHP CSV rows and held Zoe then Ada in ID order. The signed-in feed returned Ada then Zoe in name order and excluded Sam, who was present in the South workspace.

| Rehearsal step | Observed result |
| --- | --- |
| Select PHP | Saved the original two-contact fixture |
| Check and select Rust | Captured the real HTTP response, passed the feed comparison and selected the Rust response |
| Add Rae and capture Rust again | Three-contact response failed comparison with exit status 1 |
| Return to PHP | `cmp` and the browser runner’s byte comparison confirmed all 287 bytes of the original PHP response were restored. A new Rust request still returned Rae. |

The site build and link checks passed. Chromium at 390px and 1280px verified the lesson sections, exercise steps, worked answer and course overview link. The Pages readback preserved all 17 code blocks. These checks measure a local rehearsal and regression coverage. The PHP side is a saved fixture, and the switch selects saved responses.

With the course Rust toolchain, Node, `sqlite3`, Python 3, Chrome and the site’s Playwright dependency installed, run the replay against a disposable Chapter 13 app with its frontend dependencies installed.

```bash
python3 research/laravel-rust-course/verify-chapter-14.py \
  --app /path/to/disposable/chapter-13/laravel-rust-crm \
  --reference /path/to/reference/laravel-rust-crm
```

## Executable and delivery evidence

- [Introduction research and before-and-after measurements](introduction-review.md)

- Checked formatting, Rust tests, TypeScript and frontend builds in a separate checkout at every course tag. The last checkpoint has 18 passing Rust tests.
- Built the Code with PHP site and checked all 14 generated chapter routes for six section headings, their GitHub tag and the next chapter link. The course index links to every chapter.
- Read back the 14 private lesson Pages and checked their headings, exercises and checkpoint links. Added navigation between the lessons.
- Used a local release with two synthetic contact rows to exercise the Contacts page, authenticated feed and SQLite worker. The downloaded file is the same export used in the migration rehearsal.
- Checked the Remotion intro in Studio at one frame per scene. The narration is a 38.32-second ElevenLabs v4 take using Sophia's Australian education voice. The video deliverable is an editable Studio preview.
