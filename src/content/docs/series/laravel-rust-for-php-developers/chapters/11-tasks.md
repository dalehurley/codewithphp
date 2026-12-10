---
title: "11 · Tasks"
description: "Schedule workspace follow-ups by calendar date and keep the first timestamp when completion is retried."
series: "laravel-rust-for-php-developers"
---

## Introduction

North’s renewal is in Won, but there’s still work to do. The editor adds **Send renewal quote** for January 15, then adds **Call Ada** for January 12. When the team opens Tasks, the call should come first.

The due date tells everyone which day the work is due. Completion records the instant someone finished the call. If the editor sends that completion request again two hours later, the first completion time should still be there.

## What you’ll build

Start in your [Chapter 10 app](/series/laravel-rust-for-php-developers/chapters/10-deals/). Add a Tasks page sorted by due date, a form for editors and a separate route to complete a task. In the exercise, advance the test clock between two requests and check the saved completion time.

## From Laravel PHP

Think of a Laravel model with a date column for a due date and a nullable datetime column for completion. In Rust the types make that difference explicit. The browser can display the date string directly. Treating it as midnight in a time zone could show the previous day elsewhere. [Laravel Rust v0.3.0 time guide](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/time.md) · [HTML date input](https://html.spec.whatwg.org/multipage/input.html#date-state-(type=date))

| Field | Rust type | Meaning |
| --- | --- | --- |
| `due_on` | `civil::Date` | A calendar day such as `2027-01-12`. |
| `completed_at` | `Option<Timestamp>` | `None` until completion, then the instant when it happened. |

## Build it

### 1. Create the tasks table and model

Create `database/migrations/2026_12_02_050000_create_tasks.rs`.

```rust
use laravel::db::Transaction;

pub async fn migrate(tx: &mut Transaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("tasks", |table| {
            table.id();
            table.foreign_id("workspace_id").constrained().cascade_on_delete();
            table.string("title");
            table.date("due_on");
            table.timestamp("completed_at").nullable();
            table.timestamps();
            table.index(["workspace_id", "due_on", "id"]);
        })
        .await
}
```

The list filters by workspace, sorts by due date and uses ID to break ties. The index follows that same order. A new task has no completion time.

Create `src/models/task.rs`.

```rust
use laravel::model::model;
use laravel::time::{Timestamp, civil::Date};

#[model]
pub struct Task {
    pub id: i64,
    pub workspace_id: i64,
    pub title: String,
    pub due_on: Date,
    pub completed_at: Option<Timestamp>,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}
```

Append these lines to `src/models/mod.rs`.

```rust
mod task;
pub use task::Task;
```

### 2. List tasks and accept a date

Create `src/http/handlers/tasks.rs`.

```rust
use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};
use laravel::model::create;
use laravel::prelude::*;
use laravel::time::civil::Date;

use crate::models::{Task, User};

#[laravel::input]
#[validate(authenticated)]
pub struct TaskInput {
    #[validate(required, max_length(120))]
    title: String,
    due_on: Date,
}

pub async fn index(Authenticated(user): Authenticated<User>) -> laravel::Result<Page> {
    let tasks = Task::query()
        .filter(Task::workspace_id.eq(user.require_workspace()?))
        .order_by(Task::due_on.asc())
        .order_by(Task::id.asc())
        .get()
        .await?;

    Ok(inertia::render(
        "Crm/Tasks",
        props! { tasks, can_edit => user.can_edit },
    ))
}

pub async fn store(
    Authenticated(user): Authenticated<User>,
    Valid(input): Valid<TaskInput>,
) -> laravel::Result<Redirect> {
    let workspace_id = user.editor_workspace()?;
    create!(Task {
        workspace_id,
        title: input.title.trim(),
        due_on: input.due_on
    })
    .await?;
    Ok(Redirect::to("/crm/tasks"))
}
```

The list can be read by viewers in the current workspace. Creating a task needs the editor check. The form’s date is decoded into `Date`, so an impossible calendar day fails validation before the insert.

### 3. Complete only an incomplete task

Create `src/http/handlers/task_completions.rs`.

```rust
use laravel::auth::Authenticated;
use laravel::model::update;
use laravel::prelude::*;

use crate::models::{Task, User};

pub async fn store(Authenticated(user): Authenticated<User>, Params(id): Params<i64>) -> laravel::Result<Redirect> {
    let workspace = user.editor_workspace()?;
    let tasks = Task::query().filter(Task::workspace_id.eq(workspace) & Task::id.eq(id));
    tasks.first_or_fail().await?;
    update!(tasks.filter(Task::completed_at.is_null()) {
        completed_at: Some(laravel::now()),
    })
    .await?;
    Ok(Redirect::to("/crm/tasks"))
}
```

The first query looks for the task inside the editor’s workspace. The update adds one more condition, `completed_at IS NULL`. If the task exists and is already complete, the update changes zero rows and the request still redirects successfully. Keeping that condition in the update also protects the first timestamp when two completion requests overlap. [Laravel Rust v0.3.0 query builder](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/queries.md)

In `src/http/handlers/mod.rs`, add `pub mod task_completions;` and `pub mod tasks;` above `pub mod welcome;`. Update the handlers import in `src/routes/web.rs`.

```rust
use crate::http::handlers::{auth, companies, contacts, dashboard, deals, task_completions, tasks, welcome};
```

Add these routes inside the `Authenticate` group, before sign-out.

```rust
route.get("/crm/tasks", tasks::index);
route.post("/crm/tasks", tasks::store);
route.post("/crm/tasks/{id}/completion", task_completions::store);
```

### 4. Build the Tasks page

Create `resources/js/pages/Crm/Tasks.tsx`.

```tsx
import { Form } from '@inertiajs/react';
import { CrmScreen, FormErrors, button, field } from '../../components/CrmScreen';

interface Task {
    id: number;
    title: string;
    due_on: string;
    completed_at: string | null;
}

export default function Tasks({ tasks, can_edit }: { tasks: Task[]; can_edit: boolean }) {
    return (
        <CrmScreen title="Tasks">
            {can_edit && (
                <Form action="/crm/tasks" method="post" resetOnSuccess className="grid gap-3">
                    {({ errors, processing }) => (
                        <>
                            <label className="grid gap-1">
                                Task
                                <input className={field} name="title" required />
                            </label>
                            <label className="grid gap-1">
                                Due date
                                <input className={field} name="due_on" type="date" required />
                            </label>
                            <FormErrors errors={errors} />
                            <button className={button} disabled={processing}>
                                Add task
                            </button>
                        </>
                    )}
                </Form>
            )}
            {tasks.length === 0 && <p>No tasks yet.</p>}
            {tasks.map((task) => (
                <article key={task.id} className="grid gap-2 rounded border p-4">
                    <h2 className="font-semibold">{task.title}</h2>
                    <p>
                        Due <time dateTime={task.due_on}>{task.due_on}</time>
                    </p>
                    {task.completed_at ? (
                        <p>Complete</p>
                    ) : (
                        can_edit && (
                            <Form action={'/crm/tasks/' + task.id + '/completion'} method="post">
                                <button className={button}>Mark complete</button>
                            </Form>
                        )
                    )}
                </article>
            ))}
        </CrmScreen>
    );
}
```

The date input sends the calendar value. On the card, the `time` element displays that same value. The completion time only decides whether to display **Complete** or, for an editor, the button to complete the task.

In `resources/js/pages/Crm/Dashboard.tsx`, add the Tasks link after the Deals link. Keep the existing `Link` import.

```tsx
<Link className="underline" href="/crm/tasks">
    Tasks
</Link>
```

## Verify it

### Test the task list and its workspace rules

Create `tests/tasks.rs`. The first test adds the later task before the earlier one. It adds a third on the same day as the call so there’s also an ID tie to check. The remaining tests cover an impossible date, a viewer’s permissions and a task outside the editor’s workspace.

```rust
mod support;

use app::models::{Task, User};
use laravel::model::create;
use laravel::testing::prelude::*;
use laravel::time::civil::Date;
use support::member;

#[laravel::test]
async fn tasks_sort_by_calendar_date_then_id(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    for (title, due_on) in [
        ("Send renewal quote", "2027-01-15"),
        ("Call Ada", "2027-01-12"),
        ("Write notes", "2027-01-12"),
    ] {
        app.post("/crm/tasks")
            .acting_as(&editor)
            .form([("title", title), ("due_on", due_on)])
            .await
            .assert_redirect_to("/crm/tasks");
    }

    app.get("/crm/tasks")
        .acting_as(&editor)
        .await
        .assert_inertia()
        .component("Crm/Tasks")
        .has_count("tasks", 3)
        .equals("tasks.0.title", "Call Ada")
        .equals("tasks.0.due_on", "2027-01-12")
        .equals("tasks.1.title", "Write notes")
        .equals("tasks.2.title", "Send renewal quote");
    Ok(())
}

#[laravel::test]
async fn impossible_due_dates_leave_the_database_empty(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    app.post("/crm/tasks")
        .acting_as(&editor)
        .json(json!({ "title": "Call Ada", "due_on": "2027-02-29" }))
        .await
        .assert_unprocessable();
    app.assert_database_count("tasks", 0).await;
    Ok(())
}

#[laravel::test]
async fn task_reads_and_completions_respect_workspace_and_role(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let south = member("South", true).await?;
    let north_id = editor.require_workspace()?;
    let viewer = create!(User::factory() { workspace_id: Some(north_id) }).await?;
    let due_on: Date = "2027-01-12".parse()?;
    let own = create!(Task { workspace_id: north_id, title: "Call Ada", due_on }).await?;
    let other = create!(Task {
        workspace_id: south.require_workspace()?, title: "South follow-up", due_on,
    }).await?;

    app.get("/crm/tasks")
        .acting_as(&viewer)
        .await
        .assert_inertia()
        .component("Crm/Tasks")
        .equals("can_edit", false)
        .has_count("tasks", 1)
        .equals("tasks.0.id", own.id);

    app.post(format!("/crm/tasks/{}/completion", own.id))
        .acting_as(&viewer)
        .await
        .assert_forbidden();
    app.post(format!("/crm/tasks/{}/completion", other.id))
        .acting_as(&editor)
        .await
        .assert_not_found();

    assert_eq!(Task::find_or_fail(own.id).await?.completed_at, None);
    assert_eq!(Task::find_or_fail(other.id).await?.completed_at, None);
    Ok(())
}
```

```bash
cargo test --locked --test tasks
```

Expect three passing tests.

### Run the two follow-ups in the browser

```bash
laravel migrate
laravel db:seed
laravel dev
```

Sign in at [the local CRM](http://127.0.0.1:8000/crm) as `editor@example.test` with `harbour-local-demo`, then open **Tasks**.

1. Add **Send renewal quote** for `2027-01-15`, then **Call Ada** for `2027-01-12`. Expect **Call Ada** first.
2. Mark **Call Ada** complete and reload. Expect **Complete** and `2027-01-12` on the same card.
3. In a separate browser session set to another time zone, open Tasks as `viewer@example.test` with the same demo password. The date and completion label should match the editor’s view.

## Try it

Two hours after completing **Call Ada**, the editor’s client sends the completion request again. A teammate expects the second request to replace the stored time. Use two fixed times so you can check that prediction without waiting.

1. Append this test to `tests/tasks.rs`. The last assertion expresses the teammate’s prediction.

   ```rust
   #[laravel::test]
   async fn a_retry_keeps_the_first_completion_time(app: Application) -> laravel::Result<()> {
       use laravel::time::Timestamp;

       let editor = member("North", true).await?;
       let task = create!(Task {
           workspace_id: editor.require_workspace()?,
           title: "Call Ada",
           due_on: "2027-01-12".parse::<Date>()?,
       }).await?;
       let path = format!("/crm/tasks/{}/completion", task.id);
       let first: Timestamp = "2027-01-12T02:00:00Z".parse()?;
       let retry: Timestamp = "2027-01-12T04:00:00Z".parse()?;

       app.travel_to(first);
       app.post(&path).acting_as(&editor).await.assert_redirect_to("/crm/tasks");
       assert_eq!(Task::find_or_fail(task.id).await?.completed_at, Some(first));

       app.travel_to(retry);
       app.post(&path).acting_as(&editor).await.assert_redirect_to("/crm/tasks");
       assert_eq!(Task::find_or_fail(task.id).await?.completed_at, Some(retry));
       Ok(())
   }
   ```

2. Run `cargo test --locked --test tasks a_retry_keeps_the_first_completion_time`. Both redirect checks succeed. Compare the expected time with the one in the failed database assertion.
3. Change only the last assertion to match the saved time. Run `cargo test --locked --test tasks` again and expect four passing tests.

<details>
<summary>Check your answer</summary>

Use the first timestamp in the last assertion.

```rust
assert_eq!(Task::find_or_fail(task.id).await?.completed_at, Some(first));
```

At 04:00 UTC the task still exists, so the retry succeeds. Its completion column is already populated, so the conditional update leaves the 02:00 UTC value intact. The due date remains January 12. [Laravel Rust v0.3.0 test clock](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/testing.md#time-travel)

</details>

## Checkpoint

Keep the four task tests and run `cargo test --locked`. The team can now schedule workspace follow-ups by calendar day and safely repeat completion. The checkpoint has the same app code with its original test. [Browse chapter-11](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-11) · [Compare with chapter 10](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-10...v0.3.0-chapter-11)

In Chapter 12 you’ll serve the workspace’s contacts as a paginated JSON feed. [Continue to Chapter 12 · Serve a JSON contact feed](/series/laravel-rust-for-php-developers/chapters/12-json-over-http/)
