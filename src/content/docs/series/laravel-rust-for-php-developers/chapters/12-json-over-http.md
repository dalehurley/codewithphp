---
title: "12 · Serve a JSON contact feed"
description: "Use the CRM session to serve a deliberate JSON response and verify ordering, page boundaries and workspace totals."
series: "laravel-rust-for-php-developers"
---

## Introduction

In Chapter 1 you caught Sam from South in North’s feed. Now build that feed and test how it counts rows. The number used to calculate the last page should only include North’s contacts. [Chapter 1 · Why Laravel Rust?](/series/laravel-rust-for-php-developers/chapters/01-why-laravel-rust/)

The Contacts page already has the workspace rule. Reuse it and give each JSON row four public fields.

## What you’ll build

Add `/crm/contacts.json` to your Chapter 11 app. In a fresh rehearsal database, North’s 21 contacts should appear as 20 on the first page and one on the second. South’s contact shouldn’t appear, and both pages should report a total of 21. [Chapter 11 · Tasks](/series/laravel-rust-for-php-developers/chapters/11-tasks/)

## From Laravel PHP

In Laravel PHP you could scope an Eloquent query, paginate it and pass the result to an API Resource. Here `ContactSummary` defines the four public fields. Mapping the paginator applies that conversion to each row and keeps the paging information. [Laravel PHP API Resources](https://laravel.com/php/docs/12.x/eloquent-resources) · [Laravel Rust v0.3.0 pagination](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/pagination.md#converting-results-to-json)

| Request | Result |
| --- | --- |
| Signed-in North viewer requests page one | Up to 20 North contacts, sorted by name and then ID. |
| Same viewer requests page two | The next North contacts, with the same workspace total. |
| Guest requests JSON | `401 Unauthorized`. |
| Guest navigates as an HTML client | Redirect to sign-in. |

## Build it

### 1. Define what a contact looks like in JSON

Append this block to `src/models/contact.rs`. Keep the existing model and workspace lookup.

```rust
#[derive(Clone, Debug, serde::Deserialize, serde::Serialize)]
pub struct ContactSummary {
    pub id: i64,
    pub name: String,
    pub email: String,
    pub company_id: Option<i64>,
}

impl From<Contact> for ContactSummary {
    fn from(contact: Contact) -> Self {
        Self {
            id: contact.id,
            name: contact.name,
            email: contact.email,
            company_id: contact.company_id,
        }
    }
}
```

Like Chapter 4’s handoff of a `String`, `From<Contact>` takes ownership and moves the fields you need. Serde writes the summary as JSON and renders an unassigned company as `null`. In `src/models/mod.rs`, replace the contact export with this one.

```rust
pub use contact::{Contact, ContactSummary};
```

### 2. Filter, sort and paginate

Create `src/http/handlers/contact_feed.rs`.

```rust
use laravel::auth::Authenticated;
use laravel::pagination::Paginator;
use laravel::prelude::*;

use crate::models::{Contact, ContactSummary, User};

pub async fn index(Authenticated(user): Authenticated<User>) -> laravel::Result<Json<Paginator<ContactSummary>>> {
    let page = Contact::query()
        .filter(Contact::workspace_id.eq(user.require_workspace()?))
        .order_by(Contact::name.asc())
        .order_by(Contact::id.asc())
        .paginate(20)
        .await?
        .map(ContactSummary::from);

    Ok(Json(page))
}
```

The workspace filter applies to the page query and to the paginator’s count query. Name determines the primary order and ID resolves ties. That matters when two contacts named Zoe sit on either side of a page boundary. The map changes the rows into summaries while preserving the paginator’s metadata. [Laravel Rust v0.3.0 query pagination](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/pagination.md)

### 3. Register the route and link to it

In `src/http/handlers/mod.rs`, add `pub mod contact_feed;` above `pub mod contacts;`. In `src/routes/web.rs`, update the handlers import.

```rust
use crate::http::handlers::{
    auth, companies, contact_feed, contacts, dashboard, deals, task_completions, tasks, welcome,
};
```

Add this route inside the `Authenticate` group, just below the existing GET route for Contacts.

```rust
route.get("/crm/contacts.json", contact_feed::index);
```

In `resources/js/pages/Crm/Contacts.tsx`, add this directly inside `<CrmScreen title="Contacts">`, above the add-contact form.

```tsx
<a className="w-fit underline" href="/crm/contacts.json">
    Contact feed (JSON)
</a>
```

The anchor opens the JSON as a browser document. The route stays in the web group, so it can read the same session as the Contacts page. The request’s `Accept` header helps the auth middleware decide whether a guest should receive a JSON error or a sign-in redirect. [Laravel Rust v0.3.0 authentication](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/authentication.md)

## Verify it

### Test access and the exact JSON fields

Create `tests/contact_feed.rs`. The second test creates Zoe before Ada. It checks the final JSON rows, including Ada’s company ID and Zoe’s null.

```rust
mod support;

use app::models::{Company, Contact};
use laravel::model::create;
use laravel::testing::prelude::*;
use support::member;

#[laravel::test]
async fn guests_receive_the_response_for_their_request_format(app: Application) {
    app.get("/crm/contacts.json")
        .header("Accept", "application/json")
        .await
        .assert_unauthorized();

    app.get("/crm/contacts.json")
        .header("Accept", "text/html")
        .await
        .assert_redirect_to("/login");
}

#[laravel::test]
async fn the_feed_returns_the_four_expected_fields_in_name_order(app: Application) -> laravel::Result<()> {
    let viewer = member("North", false).await?;
    let workspace_id = viewer.require_workspace()?;
    let company = create!(Company { workspace_id, name: "Northwind Studio" }).await?;
    let zoe = create!(Contact { workspace_id, name: "Zoe", email: "zoe@example.test" }).await?;
    let ada = create!(Contact {
        workspace_id, name: "Ada", email: "ada@example.test", company_id: Some(company.id),
    }).await?;

    let response = app.get("/crm/contacts.json?page=1")
        .acting_as(&viewer)
        .header("Accept", "application/json")
        .await;
    response.assert_ok();
    assert_eq!(response.json()["data"], json!([
        { "id": ada.id, "name": "Ada", "email": "ada@example.test", "company_id": company.id },
        { "id": zoe.id, "name": "Zoe", "email": "zoe@example.test", "company_id": null },
    ]));
    Ok(())
}
```

```bash
cargo test --locked --test contact_feed
```

Expect two passing tests.

### Open both pages in the browser

Stop any running `laravel dev` first. In a fresh terminal at the project root, prepare the separate database and seed its viewer. Start the server in that same terminal so it uses this fixture.

```bash
export DATABASE_URL='sqlite://storage/app/contact-feed-rehearsal.sqlite?mode=rwc'
mkdir -p storage/app
laravel migrate
laravel db:seed

sqlite3 -bail storage/app/contact-feed-rehearsal.sqlite <<'SQL'
PRAGMA foreign_keys = ON;

INSERT INTO workspaces (name, created_at, updated_at)
VALUES ('Feed South', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
ON CONFLICT(name) DO NOTHING;

WITH RECURSIVE numbers(n) AS (
    SELECT 1 UNION ALL SELECT n + 1 FROM numbers WHERE n < 21
)
INSERT INTO contacts (workspace_id, name, email, created_at, updated_at)
SELECT w.id,
       CASE WHEN n < 20 THEN printf('Contact %02d', n) ELSE 'Zoe' END,
       printf('page-%02d@example.test', n),
       CURRENT_TIMESTAMP,
       CURRENT_TIMESTAMP
FROM numbers CROSS JOIN workspaces w
WHERE w.name = 'Harbour Demo'
  AND NOT EXISTS (
      SELECT 1 FROM contacts c
      WHERE c.workspace_id = w.id AND c.email = printf('page-%02d@example.test', n)
  )
ORDER BY n;

INSERT INTO contacts (workspace_id, name, email, created_at, updated_at)
SELECT w.id, 'Sam', 'south@example.test', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM workspaces w
WHERE w.name = 'Feed South'
  AND NOT EXISTS (
      SELECT 1 FROM contacts c WHERE c.workspace_id = w.id AND c.email = 'south@example.test'
  );
SQL
```

In that terminal run `laravel dev`. Sign in at [the local CRM](http://127.0.0.1:8000/crm) as `viewer@example.test` with `harbour-local-demo`. Open **Contacts**, then **Contact feed (JSON)**. Page one ends with `page-20@example.test`. Open the URL in `next_page_url`. Page two contains `page-21@example.test` and has no next page. Both responses report `total: 21`. Stop the server and close the rehearsal terminal to drop the override.

## Try it

The fixture has 22 contacts across both teams. Should North’s total be 22? Check the response, then compare IDs across the pages so a duplicate or a skip can’t hide behind a correct count.

1. Append this test to `tests/contact_feed.rs`. The `total` assertion represents the teammate’s prediction.

   ```rust
   #[laravel::test]
   async fn two_pages_have_disjoint_rows_and_one_workspace_total(app: Application) -> laravel::Result<()> {
       let viewer = member("North", false).await?;
       let south = member("South", true).await?;
       let workspace_id = viewer.require_workspace()?;
       let mut ordered_ids = Vec::new();

       for n in 1..=21 {
           let name = if n < 20 { format!("Contact {n:02}") } else { "Zoe".to_owned() };
           let email = format!("page-{n:02}@example.test");
           let row = create!(Contact { workspace_id, name, email }).await?;
           ordered_ids.push(row.id);
       }
       create!(Contact {
           workspace_id: south.require_workspace()?, name: "Sam", email: "south@example.test",
       }).await?;

       for (page, expected) in [(1, &ordered_ids[..20]), (2, &ordered_ids[20..])] {
           let response = app.get(format!("/crm/contacts.json?page={page}"))
               .acting_as(&viewer)
               .header("Accept", "application/json")
               .await;
           response.assert_ok();
           let json = response.json();
           assert_eq!(json["current_page"], page);
           assert_eq!(json["per_page"], 20);
           assert_eq!(json["total"], 22);
           assert_eq!(json["last_page"], 2);

           let ids: Vec<_> = json["data"].as_array().unwrap().iter()
               .map(|row| row["id"].as_i64().unwrap())
               .collect();
           assert_eq!(ids.as_slice(), expected);
           if page == 1 {
               assert!(json["next_page_url"].as_str().unwrap().ends_with("?page=2"));
           } else {
               assert!(json["next_page_url"].is_null());
           }
       }
       Ok(())
   }
   ```

2. Run `cargo test --locked --test contact_feed two_pages_have_disjoint_rows_and_one_workspace_total`. Read the actual count in the failed assertion.
3. Change the expected total and run `cargo test --locked --test contact_feed` again. Expect three passing tests, with every North ID checked exactly once across the two pages.

<details>
<summary>Check your answer</summary>

```rust
assert_eq!(json["total"], 21);
```

The filter comes before pagination, so the count covers the same workspace as the page query. Sam changes neither page and adds nothing to the total. Both Zoes stay in ID order across the boundary.

</details>

## Checkpoint

Run `cargo test --locked`. Keep the feed tests as the response contract you’ll come back to in the cutover. [Browse chapter-12](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-12) · [Compare with chapter 11](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-11...v0.3.0-chapter-12)

In Chapter 13 you’ll reuse the workspace boundary to queue a contacts export. [Continue to Chapter 13 · Queue a contacts export](/series/laravel-rust-for-php-developers/chapters/13-queued-exports/)
