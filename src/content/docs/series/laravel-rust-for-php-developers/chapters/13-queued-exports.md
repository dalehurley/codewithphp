---
title: "13 · Queue a contacts export"
description: "Build a workspace export and use a real SQLite worker to see when a queued job reads its data."
series: "laravel-rust-for-php-developers"
---

## Introduction

In [Chapter 12](/series/laravel-rust-for-php-developers/chapters/12-json-over-http/), you built a contact feed that returns 20 rows at a time. That works well for a client browsing the feed. When someone on the sales team needs a file to take away, give them a button that asks Harbour CRM to prepare one.

Imagine you click that button when Ada is the only contact. You add Zoe a moment later, and then the worker starts. Which contacts should be in the file? You’ll build the export and answer that question with a real worker and a downloaded file.

## What you’ll build

Start in the Harbour CRM app you built through Chapter 12. On Contacts, an editor will be able to queue an export. Anyone in that workspace can download its most recent completed `contacts.json`. Before the first job finishes, Contacts shows a message and the download URL returns `404`.

The JSON file uses the same four fields as the feed, `id`, `name`, `email` and `company_id`. It holds up to 500 contacts in ID order. A job that finds 501 leaves the previous download available.

## From Laravel PHP

If you’ve used `ShouldQueue`, `dispatch()` and `php artisan queue:work`, you already know the handoff. In Laravel Rust, `#[derive(Queueable)]` makes the job data serialisable, and `#[job]` registers the handler from a module that the app compiles. The web process puts a workspace ID in the queue. Later, the worker takes that ID and queries SQLite. [Laravel PHP queues](https://laravel.com/php/docs/queues) · [Laravel Rust queues, v0.3.0](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/queues.md)

| Step | What happens in Harbour CRM |
| --- | --- |
| Queue | The POST checks the editor’s role, saves the job and redirects back to Contacts. |
| Generate | The worker reads the workspace’s contacts and saves the completed JSON in one database row. |
| Download | The GET checks the reader’s workspace and serves its latest completed file. |

## Build it

### 1. Store one completed file per workspace

Create `database/migrations/2026_12_02_060000_create_contact_exports.rs`. The starter already has a `jobs` table for pending jobs. This new table holds the result readers can download. The unique workspace ID lets a later successful run replace the previous file in a single write.

```rust
use laravel::db::Transaction;

pub async fn migrate(tx: &mut Transaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("contact_exports", |table| {
            table.id();
            table.foreign_id("workspace_id").constrained().cascade_on_delete();
            table.text("contents");
            table.timestamp("generated_at");
            table.unique(["workspace_id"]);
        })
        .await
}
```

Create `src/models/contact_export.rs`.

```rust
use laravel::model::model;
use laravel::time::Timestamp;

#[model]
pub struct ContactExport {
    pub id: i64,
    pub workspace_id: i64,
    pub contents: String,
    pub generated_at: Timestamp,
}
```

Add these lines to `src/models/mod.rs`.

```rust
mod contact_export;
pub use contact_export::ContactExport;
```

### 2. Let the worker assemble the file

Create `src/jobs/export_contacts.rs`. The job starts with an owned workspace ID. It can use that ID even after the request and its session are gone. Fetch up to 501 rows so you can tell the difference between a full 500-contact export and an oversized one. The error returns before the upsert, which preserves the last successful file.

```rust
use laravel::model::row;
use laravel::queue::{Queueable, job};

use crate::models::{Contact, ContactExport, ContactSummary};

#[derive(Queueable)]
pub struct ExportContacts {
    pub workspace_id: i64,
}

#[job(tries = 3)]
impl ExportContacts {
    pub async fn handle(self) -> laravel::Result<()> {
        let contacts = Contact::query()
            .filter(Contact::workspace_id.eq(self.workspace_id))
            .order_by(Contact::id.asc())
            .limit(501)
            .get()
            .await?;

        if contacts.len() > 500 {
            return Err(laravel::Error::msg("Course export supports at most 500 contacts"));
        }

        let rows: Vec<_> = contacts.into_iter().map(ContactSummary::from).collect();
        let contents = serde_json::to_string_pretty(&rows).map_err(|error| laravel::Error::msg(error.to_string()))?;

        ContactExport::upsert(
            [row!(ContactExport {
                workspace_id: self.workspace_id,
                contents,
                generated_at: laravel::now(),
            })],
            [ContactExport::workspace_id],
            (ContactExport::contents, ContactExport::generated_at),
        )
        .await?;

        Ok(())
    }
}
```

Create `src/jobs/mod.rs`.

```rust
mod export_contacts;
pub use export_contacts::ExportContacts;
```

Add this line to `src/lib.rs` so Rust compiles the job module.

```rust
pub mod jobs;
```

### 3. Queue and download through separate routes

Create `src/http/handlers/contact_exports.rs`. The POST gets the workspace ID from the signed-in editor. The GET gets it from the signed-in member, so a viewer can download a completed file too. A missing snapshot becomes a `404`. `private, no-store` tells caches to avoid storing the downloaded response.

```rust
use laravel::auth::Authenticated;
use laravel::http::Download;
use laravel::prelude::*;

use crate::jobs::ExportContacts;
use crate::models::{ContactExport, User};

pub async fn store(Authenticated(user): Authenticated<User>) -> laravel::Result<Redirect> {
    ExportContacts {
        workspace_id: user.editor_workspace()?,
    }
    .dispatch()
    .await?;
    Ok(Redirect::to("/crm/contacts"))
}

pub async fn show(Authenticated(user): Authenticated<User>) -> laravel::Result<Response> {
    let export = ContactExport::query()
        .filter(ContactExport::workspace_id.eq(user.require_workspace()?))
        .first_or_fail()
        .await?;
    Ok(
        Response::new(Download::new("contacts.json", export.contents))
            .with_header("cache-control", "private, no-store"),
    )
}
```

Add this declaration to `src/http/handlers/mod.rs`.

```rust
pub mod contact_exports;
```

Add `contact_exports` alongside the other handlers in the import in `src/routes/web.rs`. Register these routes directly below the contact feed route inside the authenticated group.

```rust
route.post("/crm/contact-export", contact_exports::store);
route.get("/crm/contact-export", contact_exports::show);
```

### 4. Show what’s ready on Contacts

In `src/http/handlers/contacts.rs`, add `ContactExport` to the model import. In `index`, insert this query immediately after `let workspace = user.require_workspace()?;`. It turns a missing row into an absent timestamp.

```rust
let export_generated_at = ContactExport::query()
    .filter(ContactExport::workspace_id.eq(workspace))
    .first()
    .await?
    .map(|export| export.generated_at);
```

Replace the existing `props!` expression in that handler with this one.

```rust
props! { contacts, companies, export_generated_at, can_edit => user.can_edit }
```

Open `resources/js/pages/Crm/Contacts.tsx`. Add `export_generated_at` to the destructured props on the `Contacts` component and add this field to its props type.

```tsx
export_generated_at: string | null;
```

Still in `Contacts`, add this section below the **Contact feed (JSON)** link. The date belongs to the last completed file. If you queue again, that file stays available while the next job waits.

```tsx
<section className="grid gap-2">
    {can_edit && (
        <Form action="/crm/contact-export" method="post">
            <button className={button}>Queue contact export</button>
        </Form>
    )}
    {export_generated_at ? (
        <a className="w-fit underline" href="/crm/contact-export">
            Download contact export ({export_generated_at})
        </a>
    ) : (
        <p>No export generated yet. Refresh after the worker runs.</p>
    )}
</section>
```

## Verify it

Create `tests/contact_exports.rs`. The queue fake checks that the POST dispatches once with the editor’s workspace, without running a worker. Running `handle()` directly lets the other tests check how a completed file changes and what happens at the limit. You’ll exercise the SQLite queue itself in the next section.

```rust
mod support;

use app::jobs::ExportContacts;
use app::models::{Contact, ContactExport};
use laravel::testing::prelude::*;
use laravel::{model::create, queue};
use serde_json::{Value, json};
use support::member;

#[laravel::test]
async fn an_editor_queues_one_export_for_their_workspace(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let viewer = member("South", false).await?;
    let workspace_id = editor.require_workspace()?;
    let queue = queue::fake();

    app.post("/crm/contact-export")
        .acting_as(&viewer)
        .await
        .assert_forbidden();
    app.post("/crm/contact-export")
        .acting_as(&editor)
        .await
        .assert_redirect_to("/crm/contacts");

    queue.assert_pushed_times::<ExportContacts>(1);
    queue.assert_pushed_where::<ExportContacts>(|job| job.workspace_id == workspace_id);
    app.get("/crm/contact-export")
        .acting_as(&editor)
        .await
        .assert_not_found();
    Ok(())
}

#[laravel::test]
async fn another_export_replaces_the_file_for_the_same_workspace(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let other = member("South", true).await?;
    let workspace_id = editor.require_workspace()?;
    let south = other.require_workspace()?;

    let ada = create!(Contact { workspace_id, name: "Ada", email: "ada@example.test" }).await?;
    create!(Contact { workspace_id: south, name: "Sam", email: "sam@example.test" }).await?;
    ExportContacts { workspace_id }.handle().await?;
    let first = ContactExport::query().first_or_fail().await?;
    let first_contents: Value = serde_json::from_str(&first.contents).unwrap();
    assert_eq!(first_contents, json!([
        {"id": ada.id, "name": "Ada", "email": "ada@example.test", "company_id": null}
    ]));

    let zoe = create!(Contact { workspace_id, name: "Zoe", email: "zoe@example.test" }).await?;
    ExportContacts { workspace_id }.handle().await?;
    app.assert_database_count("contact_exports", 1).await;
    let latest = ContactExport::query().first_or_fail().await?;
    assert_eq!(latest.id, first.id);
    let latest_contents: Value = serde_json::from_str(&latest.contents).unwrap();
    assert_eq!(latest_contents, json!([
        {"id": ada.id, "name": "Ada", "email": "ada@example.test", "company_id": null},
        {"id": zoe.id, "name": "Zoe", "email": "zoe@example.test", "company_id": null}
    ]));

    app.get("/crm/contact-export")
        .acting_as(&other)
        .await
        .assert_not_found();
    app.get("/crm/contact-export")
        .acting_as(&editor)
        .await
        .assert_ok()
        .assert_download("contacts.json")
        .assert_header("cache-control", "private, no-store");
    Ok(())
}

#[laravel::test]
async fn an_oversized_export_preserves_the_completed_file(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let workspace_id = editor.require_workspace()?;

    for number in 1..=500 {
        create!(Contact {
            workspace_id,
            name: format!("Contact {number}"),
            email: format!("contact-{number}@example.test"),
        })
        .await?;
    }
    ExportContacts { workspace_id }.handle().await?;
    let first = ContactExport::query().first_or_fail().await?;
    let contents: Value = serde_json::from_str(&first.contents).unwrap();
    assert_eq!(contents.as_array().unwrap().len(), 500);

    create!(Contact { workspace_id, name: "One more", email: "extra@example.test" }).await?;
    let result = ExportContacts { workspace_id }.handle().await;
    assert!(result.is_err());
    let latest = ContactExport::query().first_or_fail().await?;
    assert_eq!(latest.id, first.id);
    assert_eq!(latest.contents, first.contents);
    assert_eq!(latest.generated_at, first.generated_at);
    app.get("/crm/contact-export")
        .acting_as(&editor)
        .await
        .assert_ok()
        .assert_download("contacts.json");
    Ok(())
}
```

From the app root, run the focused tests. Expect three passing tests.

```bash
cargo test --locked --test contact_exports
```

## Try it

**Find out when the worker reads contacts.** Queue the export while Ada is the only contact, then add Zoe before starting the worker. Predict which names will appear in the file. This distinction matters if a team expects a download to reflect the moment they clicked the button.

1. Stop `laravel dev` if it’s running because it starts a queue worker. In terminal A, from the CRM root, create a separate local SQLite database for the exercise. Use a fresh filename if you’ve already run this lab, and use the same filename in both terminals. The seeder provides the demo sign-in.

   ```bash
   export DATABASE_URL='sqlite://storage/app/contact-export-rehearsal.sqlite?mode=rwc'
   export QUEUE_CONNECTION=database
   laravel migrate
   laravel db:seed
   npm run build
   laravel serve --host 127.0.0.1 --port 8000
   ```

2. Open `http://127.0.0.1:8000/crm/contacts` and sign in as `editor@example.test` with password `harbour-local-demo`. Add **Ada** with `ada@example.test`, then click **Queue contact export**. The page should still say **No export generated yet**. In a separate tab, open `http://127.0.0.1:8000/crm/contact-export` and verify you get a `404`. The redirect confirmed that the request queued a job. The `404` tells you there’s no completed file yet.
3. Back on Contacts, add **Zoe** with `zoe@example.test`. Leave the original job in the queue. Decide whether you expect the file to contain Ada alone or both names.
4. Open terminal B in the same app directory. Use the same database and run the worker until the queue is empty.

   ```bash
   export DATABASE_URL='sqlite://storage/app/contact-export-rehearsal.sqlite?mode=rwc'
   export QUEUE_CONNECTION=database
   cargo run --locked -- queue:work --stop-when-empty
   ```

5. Refresh Contacts, click **Download contact export**, and open `contacts.json`. Compare the names and fields against your prediction.

<details>
<summary>Check your answer</summary>

The file contains Ada and Zoe, in that order. Each row has `id`, `name`, `email` and `company_id`. Both company IDs are `null` because you left the company field empty. The job carried the workspace ID and ran its first contact query after you’d saved Zoe.

</details>

If the link still hasn’t appeared, confirm both terminals used the same `DATABASE_URL` and `QUEUE_CONNECTION`. After a job exhausts its attempts, `cargo run --locked -- queue:failed` in terminal B lists it.

## Checkpoint

You’ve built the export in your own app. Compare your implementation with the [Chapter 13 reference](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-13) and the [diff from Chapter 12](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-12...v0.3.0-chapter-13).

Next, you’ll run a local release and rehearse moving one endpoint from PHP to Rust. [14 · Rehearse a PHP-to-Rust cutover](/series/laravel-rust-for-php-developers/chapters/14-rehearse-a-cutover/)
