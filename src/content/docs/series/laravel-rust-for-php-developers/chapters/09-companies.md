---
title: "09 · Companies"
description: "Add companies, preserve existing contacts and let editors assign or clear a company within their own workspace."
series: "laravel-rust-for-php-developers"
---

## Introduction

Ada’s contact record already exists. North has just learned that she works for Northwind Studio. Harbour needs to record that connection, keep the contact when the company is unknown, and let an editor clear the connection if Ada leaves. A company in South belongs to a different team’s list.

In Chapter 8 the editor’s session supplied the workspace for every contact write. Here you’ll use that same workspace twice, first to find the contact and then to check the company being assigned.

## What you’ll build

Start in your [Chapter 8 app](/series/laravel-rust-for-php-developers/chapters/08-contacts/). Save a demo contact before the upgrade, add the Companies page, then assign and clear a company on that same contact. Use the SQLite setup from Chapter 2 and the `sqlite3` command-line tool from Chapter 6. Run commands from the project root.

## From Laravel PHP

Think of a nullable `company_id` on an Eloquent contact. Rust represents the same field as `Option<i64>`. A selected ID becomes `Some(id)`, while the form’s **No company** choice sends `null`, which becomes `None`. The foreign key checks that a populated ID exists. The handler also checks that it belongs to the editor’s workspace. [Laravel Rust v0.3.0 model relationships](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/model-relationships.md) · [SQLite foreign keys](https://www.sqlite.org/foreignkeys.html)

| Situation | What happens to Ada’s company |
| --- | --- |
| The contact already exists when you run the migration | Its new `company_id` is `NULL`. |
| An editor saves a company in Ada’s workspace | That company’s ID is saved. |
| An editor saves **No company** | The previous link is cleared. |
| An editor selects a company from South | The request returns `404` and the previous link stays in place. |
| Ada’s company is deleted | The link clears and Ada’s contact remains. |

## Build it

### 1. Save Ada before changing the schema

Use your local course database. The first command seeds the demo workspace from Chapter 7. The SQL adds one sample contact if it’s missing and displays the row you’ll check after the migration.

```bash
laravel db:seed
sqlite3 -bail -header -column storage/app/database.sqlite <<'SQL'
PRAGMA foreign_keys = ON;

INSERT INTO contacts (workspace_id, name, email, created_at, updated_at)
SELECT id, 'Ada Nguyen', 'ada-ch09@example.test', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM workspaces
WHERE name = 'Harbour Demo'
  AND NOT EXISTS (SELECT 1 FROM contacts WHERE email = 'ada-ch09@example.test');

SELECT id, workspace_id, name, email
FROM contacts WHERE email = 'ada-ch09@example.test';
SQL
```

Record Ada’s ID. If `laravel dev` is running, stop it before editing the migration and model files.

### 2. Add the table and the optional link

Create `database/migrations/2026_12_02_030000_create_companies.rs`.

```rust
use laravel::db::Transaction;

pub async fn migrate(tx: &mut Transaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("companies", |table| {
            table.id();
            table.foreign_id("workspace_id").constrained().cascade_on_delete();
            table.string("name");
            table.timestamps();
            table.index(["workspace_id", "name", "id"]);
        })
        .await
}
```

Create `database/migrations/2026_12_02_030001_add_company_to_contacts.rs`. Its filename puts it after the migration that creates the table it references.

```rust
use laravel::db::Transaction;

pub async fn migrate(tx: &mut Transaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .alter("contacts", |table| {
            table.foreign_id("company_id").nullable().constrained().null_on_delete();
        })
        .await
}
```

The nullable column can be added without assigning a company to any existing contact. `null_on_delete()` clears the association if the company is removed. The contact still belongs to its workspace.

### 3. Add the Company model and page handler

Create `src/models/company.rs`.

```rust
use laravel::model::model;
use laravel::time::Timestamp;

#[model]
pub struct Company {
    pub id: i64,
    pub workspace_id: i64,
    pub name: String,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}

impl Company {
    pub async fn in_workspace(id: i64, workspace: i64) -> laravel::Result<Self> {
        Self::query()
            .filter(Self::id.eq(id) & Self::workspace_id.eq(workspace))
            .first_or_fail()
            .await
    }

    pub async fn list(workspace: i64) -> laravel::Result<Vec<Self>> {
        Self::query()
            .filter(Self::workspace_id.eq(workspace))
            .order_by(Self::name.asc())
            .order_by(Self::id.asc())
            .get()
            .await
    }
}
```

Append this to `src/models/mod.rs`.

```rust
mod company;
pub use company::Company;
```

In `src/models/contact.rs`, add this field immediately below `workspace_id`.

```rust
pub company_id: Option<i64>,
```

Create `src/http/handlers/companies.rs`.

```rust
use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};
use laravel::model::create;
use laravel::prelude::*;

use crate::models::{Company, User};

#[laravel::input]
#[validate(authenticated)]
pub struct CompanyInput {
    #[validate(required, max_length(120))]
    name: String,
}

pub async fn index(Authenticated(user): Authenticated<User>) -> laravel::Result<Page> {
    let companies = Company::list(user.require_workspace()?).await?;
    Ok(inertia::render(
        "Crm/Companies",
        props! { companies, can_edit => user.can_edit },
    ))
}

pub async fn store(
    Authenticated(user): Authenticated<User>,
    Valid(input): Valid<CompanyInput>,
) -> laravel::Result<Redirect> {
    let workspace_id = user.editor_workspace()?;
    create!(Company {
        workspace_id,
        name: input.name.trim()
    })
    .await?;
    Ok(Redirect::to("/crm/companies"))
}
```

`Company::list` supplies the same team-specific options to both pages. The list handler allows viewers. The create handler requires `editor_workspace()` before writing.

In `src/http/handlers/mod.rs`, add `pub mod companies;` above `pub mod contacts;`. Replace the handlers import in `src/routes/web.rs` with this line.

```rust
use crate::http::handlers::{auth, companies, contacts, dashboard, welcome};
```

In that router’s `Authenticate` group, add these two routes after the dashboard route.

```rust
route.get("/crm/companies", companies::index);
route.post("/crm/companies", companies::store);
```

### 4. Check and save the selection

Update `src/http/handlers/contacts.rs` to the version below. The index passes the workspace’s company list to React. Both write paths validate the selected company before saving it.

```rust
use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};
use laravel::model::{create, update};
use laravel::prelude::*;

use crate::crm::ContactName;
use crate::models::{Company, Contact, User};

#[laravel::input]
#[validate(authenticated)]
pub struct ContactInput {
    #[validate(required, max_length(120))]
    name: String,
    #[transform(lowercase)]
    #[validate(required, email, max_length(254))]
    email: String,
    #[serde(default)]
    company_id: Option<i64>,
}

pub async fn index(Authenticated(user): Authenticated<User>) -> laravel::Result<Page> {
    let workspace = user.require_workspace()?;
    let companies = Company::list(workspace).await?;
    let contacts = Contact::query()
        .filter(Contact::workspace_id.eq(workspace))
        .order_by(Contact::name.asc())
        .order_by(Contact::id.asc())
        .get()
        .await?;

    Ok(inertia::render(
        "Crm/Contacts",
        props! { contacts, companies, can_edit => user.can_edit },
    ))
}

pub async fn store(
    Authenticated(user): Authenticated<User>,
    Valid(input): Valid<ContactInput>,
) -> laravel::Result<Redirect> {
    let workspace_id = user.editor_workspace()?;
    validate_company(input.company_id, workspace_id).await?;
    let mut name = ContactName::new(input.name);
    name.trim_in_place();

    create!(Contact {
        workspace_id,
        company_id: input.company_id,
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
    let workspace = user.editor_workspace()?;
    let mut contact = Contact::in_workspace(id, workspace).await?;
    validate_company(input.company_id, workspace).await?;
    update!(contact {
        name: input.name.trim(),
        email: input.email,
        company_id: input.company_id,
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

async fn validate_company(id: Option<i64>, workspace: i64) -> laravel::Result<()> {
    if let Some(id) = id {
        Company::in_workspace(id, workspace).await?;
    }

    Ok(())
}
```

Follow `company_id` through `update`. The handler scopes the contact lookup, checks a supplied company with the same workspace ID, and includes the field in the database update. A form can display a new option immediately, so reload after saving to check that the database recorded it. The edit form submits the name, email and company each time.

### 5. Add the Companies page and contact selector

Create `resources/js/pages/Crm/Companies.tsx`.

```tsx
import { Form } from '@inertiajs/react';
import { CrmScreen, FormErrors, button, field } from '../../components/CrmScreen';

export default function Companies({
    companies,
    can_edit,
}: {
    companies: { id: number; name: string }[];
    can_edit: boolean;
}) {
    return (
        <CrmScreen title="Companies">
            {can_edit && (
                <Form action="/crm/companies" method="post" resetOnSuccess className="grid gap-3">
                    {({ errors, processing }) => (
                        <>
                            <label className="grid gap-1">
                                Company name
                                <input className={field} name="name" required />
                            </label>
                            <FormErrors errors={errors} />
                            <button className={button} disabled={processing}>
                                Add company
                            </button>
                        </>
                    )}
                </Form>
            )}
            {companies.length ? (
                <ul className="grid gap-2">
                    {companies.map((company) => (
                        <li key={company.id}>{company.name}</li>
                    ))}
                </ul>
            ) : (
                <p>No companies yet.</p>
            )}
        </CrmScreen>
    );
}
```

In `resources/js/pages/Crm/Dashboard.tsx`, add this link just above **Contacts**. Keep the existing Inertia `Link` import.

```tsx
<Link className="underline" href="/crm/companies">
    Companies
</Link>
```

Update `resources/js/pages/Crm/Contacts.tsx`.

```tsx
import { Form } from '@inertiajs/react';
import { CrmScreen, FormErrors, button, field } from '../../components/CrmScreen';

interface Contact {
    id: number;
    name: string;
    email: string;
    company_id: number | null;
}

interface Company {
    id: number;
    name: string;
}

function ContactForm({ contact, companies }: { contact?: Contact; companies: Company[] }) {
    return (
        <Form
            action={contact ? '/crm/contacts/' + contact.id : '/crm/contacts'}
            method={contact ? 'patch' : 'post'}
            transform={(data) => ({ ...data, company_id: data.company_id ? Number(data.company_id) : null })}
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
                    <label className="grid gap-1">
                        Company
                        <select className={field} name="company_id" defaultValue={contact?.company_id ?? ''}>
                            <option value="">No company</option>
                            {companies.map((company) => (
                                <option key={company.id} value={company.id}>
                                    {company.name}
                                </option>
                            ))}
                        </select>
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

export default function Contacts({
    contacts,
    companies,
    can_edit,
}: {
    contacts: Contact[];
    companies: Company[];
    can_edit: boolean;
}) {
    return (
        <CrmScreen title="Contacts">
            {can_edit && <ContactForm companies={companies} />}
            {contacts.length === 0 && <p>No contacts yet.</p>}
            {contacts.map((contact) => (
                <article key={contact.id} className="grid gap-3 rounded border p-4">
                    <h2 className="font-semibold">{contact.name}</h2>
                    <p>{contact.email}</p>
                    <p>{companies.find((company) => company.id === contact.company_id)?.name ?? 'No company'}</p>
                    {can_edit && (
                        <>
                            <ContactForm contact={contact} companies={companies} />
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

A select field gives the form a string. The transform sends a number for a company and `null` for the blank option. The contact card shows the saved company name from the page props, so after a reload you can compare the displayed association with the selected option.

## Verify it

### Check Ada’s pre-existing row

```bash
laravel migrate
sqlite3 -bail -nullvalue NULL -header -column storage/app/database.sqlite <<'SQL'
SELECT id, workspace_id, name, email, company_id
FROM contacts WHERE email = 'ada-ch09@example.test';
SQL
```

Expect the same Ada and workspace IDs, the same name and email, and `NULL` in the new column.

### Test the company and contact rules

Create `tests/companies.rs`. Keep your Chapter 8 contact tests. The first test makes two North companies and one South company, checks the list used by both pages, then verifies a viewer can’t create a company. The next two tests check the actual database after assignment, clearing and deletion.

```rust
mod support;

use app::models::{Company, Contact, User};
use laravel::model::create;
use laravel::testing::prelude::*;
use support::member;

#[laravel::test]
async fn company_lists_and_creation_are_scoped(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let south = member("South", true).await?;
    let north_id = editor.require_workspace()?;
    let viewer = create!(User::factory() { workspace_id: Some(north_id) }).await?;

    create!(Company { workspace_id: north_id, name: "Zebra Studio" }).await?;
    create!(Company { workspace_id: south.require_workspace()?, name: "South Studio" }).await?;

    app.post("/crm/companies")
        .acting_as(&editor)
        .form([("name", "Northwind Studio")])
        .await
        .assert_redirect_to("/crm/companies");
    app.assert_database_has(
        "companies",
        json!({ "name": "Northwind Studio", "workspace_id": north_id }),
    ).await;

    for (path, page) in [("/crm/companies", "Crm/Companies"), ("/crm/contacts", "Crm/Contacts")] {
        app.get(path)
            .acting_as(&viewer)
            .await
            .assert_inertia()
            .component(page)
            .equals("can_edit", false)
            .has_count("companies", 2)
            .equals("companies.0.name", "Northwind Studio")
            .equals("companies.1.name", "Zebra Studio");
    }

    app.post("/crm/companies")
        .acting_as(&viewer)
        .json(json!({ "name": "Viewer draft" }))
        .await
        .assert_forbidden();
    app.assert_database_missing("companies", json!({ "name": "Viewer draft" })).await;
    Ok(())
}

#[laravel::test]
async fn an_editor_can_assign_and_clear_a_local_company(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let south = member("South", true).await?;
    let workspace_id = editor.require_workspace()?;
    let local = create!(Company { workspace_id, name: "Northwind Studio" }).await?;
    let foreign = create!(Company { workspace_id: south.require_workspace()?, name: "South Studio" }).await?;

    app.post("/crm/contacts")
        .acting_as(&editor)
        .json(json!({ "name": "Ada", "email": "ada@example.test", "company_id": foreign.id }))
        .await
        .assert_not_found();
    app.assert_database_count("contacts", 0).await;

    app.post("/crm/contacts")
        .acting_as(&editor)
        .json(json!({ "name": "Ada", "email": "ada@example.test", "company_id": local.id }))
        .await
        .assert_redirect_to("/crm/contacts");
    let ada = Contact::query().filter(Contact::workspace_id.eq(workspace_id)).first_or_fail().await?;
    assert_eq!(ada.company_id, Some(local.id));

    let path = format!("/crm/contacts/{}", ada.id);
    for company_id in [None, Some(local.id)] {
        app.patch(&path)
            .acting_as(&editor)
            .json(json!({ "name": "Ada", "email": "ada@example.test", "company_id": company_id }))
            .await
            .assert_redirect_to("/crm/contacts");
        assert_eq!(Contact::find_or_fail(ada.id).await?.company_id, company_id);
    }
    Ok(())
}

#[laravel::test]
async fn deleting_a_company_keeps_its_contacts(_app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let workspace_id = editor.require_workspace()?;
    let old = create!(Company { workspace_id, name: "Old Studio" }).await?;
    let active = create!(Company { workspace_id, name: "Northwind Studio" }).await?;
    let ada = create!(Contact {
        workspace_id, name: "Ada", email: "ada@example.test", company_id: Some(old.id),
    }).await?;
    let zoe = create!(Contact {
        workspace_id, name: "Zoe", email: "zoe@example.test", company_id: Some(active.id),
    }).await?;

    old.delete().await?;
    assert_eq!(Contact::find_or_fail(ada.id).await?.company_id, None);
    assert_eq!(Contact::find_or_fail(zoe.id).await?.company_id, Some(active.id));
    Ok(())
}
```

```bash
cargo test --locked --test companies
```

Expect three passing tests. The deletion runs only inside the test database.

### Assign and clear a company in the browser

Run `laravel dev` and sign in at [the local CRM](http://127.0.0.1:8000/crm) as `editor@example.test` with `harbour-local-demo`. Open **Companies** and add **Northwind Studio**. Return to **Contacts** and locate the Ada with email `ada-ch09@example.test`.

1. Expect **No company** on Ada’s card.
2. Select **Northwind Studio**, save and reload. Expect the company shown on the card and selected in the form.
3. Select **No company**, save and reload again. Expect an empty selection and **No company** on the card.

## Try it

North’s Ada already belongs to Northwind Studio. Someone on the team thinks any company ID will work as long as its row exists. Use a test with a real South company to check that prediction. Verify the response and reload Ada from the database to check that her North assignment survived.

1. Append this test to `tests/companies.rs`. The redirect assertion represents the prediction that the update will succeed.

   ```rust
   #[laravel::test]
   async fn a_foreign_company_leaves_the_current_assignment_intact(app: Application) -> laravel::Result<()> {
       let north = member("North", true).await?;
       let south = member("South", true).await?;
       let workspace_id = north.require_workspace()?;
       let local = create!(Company { workspace_id, name: "Northwind Studio" }).await?;
       let foreign = create!(Company { workspace_id: south.require_workspace()?, name: "South Studio" }).await?;
       let ada = create!(Contact {
           workspace_id, name: "Ada", email: "ada@example.test", company_id: Some(local.id),
       }).await?;

       app.patch(format!("/crm/contacts/{}", ada.id))
           .acting_as(&north)
           .json(json!({ "name": "Ada", "email": "ada@example.test", "company_id": foreign.id }))
           .await
           .assert_redirect_to("/crm/contacts");

       assert_eq!(Contact::find_or_fail(ada.id).await?.company_id, Some(local.id));
       Ok(())
   }
   ```

2. Run `cargo test --locked --test companies a_foreign_company_leaves_the_current_assignment_intact`. The redirect assertion fails. Follow `validate_company` to find the workspace condition that stops the update.
3. Update the response assertion to match what Harbour returns. Run `cargo test --locked --test companies` again. All four tests should pass, including the check that Ada kept her North company.

<details>
<summary>Check your answer</summary>

Replace the redirect assertion with this one.

```rust
.assert_not_found();
```

The South company exists, but the query looks for that ID **in North**. The handler returns 404 before updating Ada. The final database assertion confirms the original association is still there.

</details>

## Checkpoint

Keep the four company tests and run `cargo test --locked`. You now have an optional company link that survives an upgrade, respects workspace scope, and can be set or cleared through the form. The checkpoint has the same app code with its original test. [Browse chapter-09](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-09) · [Compare with chapter 08](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-08...v0.3.0-chapter-09)

In Chapter 10 you’ll build a deal pipeline using the stage type you wrote earlier. [Continue to Chapter 10 · Deals](/series/laravel-rust-for-php-developers/chapters/10-deals/)
