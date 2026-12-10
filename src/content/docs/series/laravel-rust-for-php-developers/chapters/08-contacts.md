---
title: "08 · Contacts"
description: "Build Harbour's contact list and forms, then prove that each contact stays in its team's workspace."
series: "laravel-rust-for-php-developers"
---

## Introduction

Ada Nguyen phones North to correct her email address. The editor opens her contact, saves the new address and sees it on the list. A viewer on North can see the correction. Someone on South has a separate list.

In Chapter 7 you used the signed-in account to choose a dashboard and check the editor flag. Now those checks will determine which contacts a user can see and change. You’ll also reuse the name type you wrote in Chapter 4.

## What you’ll build

Start in your [Chapter 7 app](/series/laravel-rust-for-php-developers/chapters/07-sessions-and-team-access/). Add the contacts table, then build a page where an editor can create, update and delete a contact. In the exercise you’ll use a test to answer a specific question. If a form supplies a workspace ID, which workspace actually gets the new contact?

## From Laravel PHP

Think of a Laravel PHP controller that accepts a Form Request and reads records through a team-scoped Eloquent query. Here `Valid<ContactInput>` gives the handler the validated name and email. The signed-in user supplies the workspace and the edit permission. The query uses both the workspace and the contact ID when it looks up a record to change. [Laravel PHP validation](https://laravel.com/php/docs/12.x/validation) · [Laravel Rust v0.3.0 validation](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/validation.md)

| Request | Expected result |
| --- | --- |
| North viewer opens Contacts | Sees North’s contacts. |
| Viewer submits a valid write | `403 Forbidden`. |
| North editor tries to update or delete a South contact | `404 Not Found`. |
| Editor submits a malformed email in a JSON request | `422 Unprocessable Content` with an email validation error. |

## Build it

### 1. Store contacts under a workspace

Create `database/migrations/2026_12_02_020000_create_contacts.rs`.

```rust
use laravel::db::Transaction;

pub async fn migrate(tx: &mut Transaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("contacts", |table| {
            table.id();
            table.foreign_id("workspace_id").constrained().cascade_on_delete();
            table.string("name");
            table.string("email");
            table.timestamps();
            table.index(["workspace_id", "name", "id"]);
        })
        .await
}
```

A contact belongs to one workspace. The index starts with the column you filter by, then includes the columns you sort by. This migration deliberately deletes a workspace’s contacts if its workspace is deleted. Chapter 6 kept user accounts so they could be assigned to another team.

Create `src/models/contact.rs`.

```rust
use laravel::model::model;
use laravel::time::Timestamp;

#[model]
pub struct Contact {
    pub id: i64,
    pub workspace_id: i64,
    pub name: String,
    pub email: String,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}

impl Contact {
    pub async fn in_workspace(id: i64, workspace: i64) -> laravel::Result<Self> {
        Self::query()
            .filter(Self::id.eq(id) & Self::workspace_id.eq(workspace))
            .first_or_fail()
            .await
    }
}
```

Append these lines to `src/models/mod.rs`.

```rust
mod contact;
pub use contact::Contact;
```

`in_workspace` searches for both the contact ID and the matching workspace. That gives the same 404 for a missing contact and a contact outside the current team. [Laravel Rust v0.3.0 query builder](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/queries.md)

### 2. Validate input and write the handlers

Create `src/http/handlers/contacts.rs`.

```rust
use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};
use laravel::model::{create, update};
use laravel::prelude::*;

use crate::crm::ContactName;
use crate::models::{Contact, User};

#[laravel::input]
#[validate(authenticated)]
pub struct ContactInput {
    #[validate(required, max_length(120))]
    name: String,
    #[transform(lowercase)]
    #[validate(required, email, max_length(254))]
    email: String,
}

pub async fn index(Authenticated(user): Authenticated<User>) -> laravel::Result<Page> {
    let contacts = Contact::query()
        .filter(Contact::workspace_id.eq(user.require_workspace()?))
        .order_by(Contact::name.asc())
        .order_by(Contact::id.asc())
        .get()
        .await?;

    Ok(inertia::render(
        "Crm/Contacts",
        props! { contacts, can_edit => user.can_edit },
    ))
}

pub async fn store(
    Authenticated(user): Authenticated<User>,
    Valid(input): Valid<ContactInput>,
) -> laravel::Result<Redirect> {
    let workspace_id = user.editor_workspace()?;
    let mut name = ContactName::new(input.name);
    name.trim_in_place();

    create!(Contact {
        workspace_id,
        name: name.into_string(),
        email: input.email,
    })
    .await?;

    Ok(Redirect::to("/crm/contacts"))
}

pub async fn update(
    Authenticated(user): Authenticated<User>,
    Params(id): Params<i64>,
    Valid(input): Valid<ContactInput>,
) -> laravel::Result<Redirect> {
    let mut contact = Contact::in_workspace(id, user.editor_workspace()?).await?;
    update!(contact {
        name: input.name.trim(),
        email: input.email
    })
    .await?;
    Ok(Redirect::to("/crm/contacts"))
}

pub async fn destroy(Authenticated(user): Authenticated<User>, Params(id): Params<i64>) -> laravel::Result<Redirect> {
    Contact::in_workspace(id, user.editor_workspace()?)
        .await?
        .delete()
        .await?;
    Ok(Redirect::to("/crm/contacts"))
}
```

Read `store` from its arguments through to the insert. `Authenticated<User>` gives you the user, and `Valid<ContactInput>` gives you the two submitted fields. The server gets the workspace ID from `editor_workspace()`, trims the name and saves the lowercased email. `update` uses the same input rules. The edit form sends both fields each time.

In `index`, a viewer only needs `require_workspace()`. The query limits results to that ID, orders by name and uses ID to break ties. In `update` and `destroy`, the editor check supplies the workspace ID for the scoped lookup.

### 3. Register the routes

In `src/http/handlers/mod.rs`, add this line after `pub mod auth;`.

```rust
pub mod contacts;
```

In `src/routes/web.rs`, add `contacts` to the existing handlers import.

```rust
use crate::http::handlers::{auth, contacts, dashboard, welcome};
```

Add these lines inside the `Authenticate` group, below the dashboard route.

```rust
route.get("/crm/contacts", contacts::index);
route.post("/crm/contacts", contacts::store);
route.patch("/crm/contacts/{id}", contacts::update);
route.delete("/crm/contacts/{id}", contacts::destroy);
```

### 4. Build the list and forms

Create `resources/js/components/CrmScreen.tsx` for the shared layout and form errors. The next chapter will reuse this component.

```tsx
import { Head, Link } from '@inertiajs/react';
import type { ReactNode } from 'react';

export const field = 'rounded border border-slate-400 px-3 py-2';
export const button = 'w-fit rounded bg-slate-900 px-3 py-2 text-white disabled:opacity-50';

export function FormErrors({ errors }: { errors: Record<string, string> }) {
    return Object.entries(errors).map(([name, message]) => (
        <p key={name} role="alert" className="text-red-700">
            {message}
        </p>
    ));
}

export function CrmScreen({ title, children }: { title: string; children: ReactNode }) {
    return (
        <main className="mx-auto grid max-w-4xl gap-6 p-6 text-slate-900">
            <Head title={title + ' | Harbour CRM'} />
            <Link href="/crm" className="w-fit underline">
                Workspace
            </Link>
            <h1 className="text-3xl font-bold">{title}</h1>
            {children}
        </main>
    );
}
```

Create `resources/js/pages/Crm/Contacts.tsx`.

```tsx
import { Form } from '@inertiajs/react';
import { CrmScreen, FormErrors, button, field } from '../../components/CrmScreen';

interface Contact {
    id: number;
    name: string;
    email: string;
}

function ContactForm({ contact }: { contact?: Contact }) {
    return (
        <Form
            action={contact ? '/crm/contacts/' + contact.id : '/crm/contacts'}
            method={contact ? 'patch' : 'post'}
            resetOnSuccess={contact ? false : true}
            className="grid gap-3"
        >
            {({ errors, processing }) => (
                <>
                    <label className="grid gap-1">
                        Name
                        <input className={field} name="name" defaultValue={contact?.name} required />
                    </label>
                    <label className="grid gap-1">
                        Email
                        <input className={field} name="email" type="email" defaultValue={contact?.email} required />
                    </label>
                    <FormErrors errors={errors} />
                    <button className={button} disabled={processing}>
                        {contact ? 'Save changes' : 'Add contact'}
                    </button>
                </>
            )}
        </Form>
    );
}

export default function Contacts({ contacts, can_edit }: { contacts: Contact[]; can_edit: boolean }) {
    return (
        <CrmScreen title="Contacts">
            {can_edit && <ContactForm />}
            {contacts.length === 0 && <p>No contacts yet.</p>}
            {contacts.map((contact) => (
                <article key={contact.id} className="grid gap-3 rounded border p-4">
                    <h2 className="font-semibold">{contact.name}</h2>
                    <p>{contact.email}</p>
                    {can_edit && (
                        <>
                            <ContactForm contact={contact} />
                            <Form action={'/crm/contacts/' + contact.id} method="delete">
                                <button className="text-red-700 underline">Delete {contact.name}</button>
                            </Form>
                        </>
                    )}
                </article>
            ))}
        </CrmScreen>
    );
}
```

The page uses the server’s `can_edit` prop to decide whether to render forms. The Rust handlers enforce permission on every write request. In `resources/js/pages/Crm/Dashboard.tsx`, add `Link` to the Inertia import and insert this link after the Editor or Viewer label.

```tsx
<Link className="underline" href="/crm/contacts">
    Contacts
</Link>
```

## Verify it

### Test persistence and team access

Create `tests/support/mod.rs`. The fixture creates a workspace and a user with the requested role.

```rust
use app::models::{User, Workspace};
use laravel::model::create;

pub async fn member(name: &str, can_edit: bool) -> laravel::Result<User> {
    let workspace = create!(Workspace { name }).await?;
    create!(User::factory() { workspace_id: Some(workspace.id), can_edit }).await
}
```

Create `tests/contacts.rs`. The first test follows Ada through create, update and delete. The second checks the viewer’s list, including tied names and a contact in South. The third checks the responses to invalid input and writes the user has no permission to make.

```rust
mod support;

use app::models::Contact;
use laravel::model::create;
use laravel::testing::prelude::*;
use support::member;

#[laravel::test]
async fn an_editor_can_create_update_and_delete_a_contact(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let workspace_id = editor.require_workspace()?;

    app.post("/crm/contacts")
        .acting_as(&editor)
        .form([("name", "  Ada Nguyen  "), ("email", "ADA@example.test")])
        .await
        .assert_redirect_to("/crm/contacts");
    let ada = Contact::query()
        .filter(Contact::workspace_id.eq(workspace_id))
        .first_or_fail()
        .await?;
    assert_eq!(ada.name, "Ada Nguyen");
    assert_eq!(ada.email, "ada@example.test");

    let url = format!("/crm/contacts/{}", ada.id);
    app.patch(&url)
        .acting_as(&editor)
        .form([("name", "Ada Nguyen"), ("email", "ADA.NEW@example.test")])
        .await
        .assert_redirect_to("/crm/contacts");
    assert_eq!(Contact::find_or_fail(ada.id).await?.email, "ada.new@example.test");

    app.delete(&url)
        .acting_as(&editor)
        .await
        .assert_redirect_to("/crm/contacts");
    app.assert_database_missing("contacts", json!({ "id": ada.id })).await;
    Ok(())
}

#[laravel::test]
async fn a_viewer_sees_only_their_workspaces_contacts_in_order(app: Application) -> laravel::Result<()> {
    let viewer = member("North", false).await?;
    let south = member("South", true).await?;
    let north_id = viewer.require_workspace()?;

    let zoe = create!(Contact {
        workspace_id: north_id, name: "Zoe", email: "zoe@example.test",
    }).await?;
    let first = create!(Contact {
        workspace_id: north_id, name: "Ada", email: "ada1@example.test",
    }).await?;
    let second = create!(Contact {
        workspace_id: north_id, name: "Ada", email: "ada2@example.test",
    }).await?;
    create!(Contact {
        workspace_id: south.require_workspace()?, name: "Sam", email: "sam@example.test",
    }).await?;

    app.get("/crm/contacts")
        .acting_as(&viewer)
        .await
        .assert_inertia()
        .component("Crm/Contacts")
        .equals("can_edit", false)
        .has_count("contacts", 3)
        .equals("contacts.0.id", first.id)
        .equals("contacts.1.id", second.id)
        .equals("contacts.2.id", zoe.id);
    Ok(())
}

#[laravel::test]
async fn writes_validate_email_and_stay_in_the_editors_workspace(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let viewer = member("South", false).await?;
    let other = create!(Contact {
        workspace_id: viewer.require_workspace()?,
        name: "Other team",
        email: "other@example.test",
    }).await?;
    let url = format!("/crm/contacts/{}", other.id);
    let valid = json!({ "name": "Ada", "email": "ada@example.test" });

    app.post("/crm/contacts").acting_as(&viewer).json(valid.clone()).await.assert_forbidden();
    app.patch(&url).acting_as(&viewer).json(valid.clone()).await.assert_forbidden();
    app.delete(&url).acting_as(&viewer).await.assert_forbidden();

    app.post("/crm/contacts")
        .acting_as(&editor)
        .json(json!({ "name": "Ada", "email": "invalid" }))
        .await
        .assert_unprocessable()
        .assert_invalid(&["email"]);

    app.patch(&url).acting_as(&editor).json(valid).await.assert_not_found();
    app.delete(&url).acting_as(&editor).await.assert_not_found();
    app.assert_database_has(
        "contacts",
        json!({ "id": other.id, "name": "Other team", "email": "other@example.test" }),
    ).await;
    Ok(())
}
```

```bash
cargo test --locked --test contacts
```

Expect three passing tests. The database checks look at the saved record itself, so a redirect alone can’t make a write test pass.

### Use the forms in the browser

```bash
laravel migrate
laravel db:seed
laravel dev
```

Open [the local CRM](http://127.0.0.1:8000/crm). Sign in as `editor@example.test` with `harbour-local-demo` and open **Contacts**. Add **Ada Nguyen** with `ada@example.test`. In her contact card, change the email to `ada.new@example.test`, save and reload the page. The new email should still be there.

In a separate private browser window, sign in as `viewer@example.test` with the same password. Check that Ada’s updated email appears and that there are no add, save or delete controls. Return to the editor window, delete Ada and reload. Stop the local development processes with **Ctrl+C** when you finish.

## Try it

Imagine an outdated form also sends a workspace ID. A North editor submits Ada’s contact, but the form includes South’s ID. The app should save Ada under the editor’s actual workspace. You’ll prove that by checking the persisted row.

1. Append this test to `tests/contacts.rs`. The last assertion starts with the prediction that the submitted workspace ID controls the insert.

   ```rust
   #[laravel::test]
   async fn new_contacts_belong_to_the_editors_workspace(app: Application) -> laravel::Result<()> {
       let editor = member("North", true).await?;
       let south = member("South", false).await?;
       let south_id = south.require_workspace()?;

       app.post("/crm/contacts")
           .acting_as(&editor)
           .json(json!({
               "name": "Ada Nguyen",
               "email": "ada@example.test",
               "workspace_id": south_id,
           }))
           .await
           .assert_redirect_to("/crm/contacts");

       app.assert_database_has(
           "contacts",
           json!({ "email": "ada@example.test", "workspace_id": south_id }),
       ).await;
       Ok(())
   }
   ```

2. Run `cargo test --locked --test contacts new_contacts_belong_to_the_editors_workspace`. The request succeeds and the database assertion fails. Follow `workspace_id` in `store` to see where it comes from.
3. Change the assertion to expect the editor’s workspace. Run `cargo test --locked --test contacts` again. All four tests should pass.

<details>
<summary>Check your answer</summary>

Replace the final database assertion with this one.

```rust
app.assert_database_has(
    "contacts",
    json!({ "email": "ada@example.test", "workspace_id": editor.require_workspace()? }),
).await;
```

The form supplies Ada’s name and email. The server authorizes the editor and supplies the workspace ID for the insert. That’s why the request can succeed while the database check for South fails.

</details>

## Checkpoint

Keep the four tests and run `cargo test --locked`. You now have contact forms and a workspace-scoped read and write path. The checkpoint shows the same app code with its original tests. [Browse chapter-08](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-08) · [Compare with chapter 07](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-07...v0.3.0-chapter-08)

In Chapter 9 you’ll let an editor assign a contact to a company within the same workspace. [Continue to Chapter 9 · Companies](/series/laravel-rust-for-php-developers/chapters/09-companies/)
