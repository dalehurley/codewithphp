---
title: "10 · Deals"
description: "Build a workspace-scoped deals board with typed stages and amounts stored in AUD cents."
series: "laravel-rust-for-php-developers"
---

## Introduction

North has agreed on a $125 renewal. The editor adds it to Harbour’s Deals board while the paperwork is still open, moves it to Qualified, then marks it Won when the renewal is confirmed. The board should show the same amount in every column and remember the latest stage after a reload.

You already defined the four stages in Chapter 3. Here you’ll use that same enum to read a saved deal, validate a stage update and decide which column shows the deal.

## What you’ll build

Start in your [Chapter 9 app](/series/laravel-rust-for-php-developers/chapters/09-companies/). Add a deals table, a form to create a Prospect and a board that can move deals through Prospect, Qualified, Won and Lost. Your test exercise will check that a North editor can move a North deal and that South’s saved deal stays intact.

## From Laravel PHP

If you’ve cast a text column to a backed enum in Eloquent, the shape will feel familiar. In Rust, the model field is typed as `DealStage`. Laravel’s `Enum` derive uses each variant’s Serde name in the text column, so the database value `won` becomes `DealStage::Won` when read. The same name, `won`, goes to React and comes back from the stage form. [Laravel PHP enum casts](https://laravel.com/php/docs/12.x/eloquent-mutators#enum-casting) · [Laravel Rust v0.3.0 enum columns](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/models.md#enum-columns)

| Where | Stage | Amount |
| --- | --- | --- |
| Rust model | `DealStage::Won` | `12500` in an `i64` |
| SQLite row | `won` in a text column | `12500` in an integer column |
| Deals board | Won column | `$125.00` |

Harbour uses one currency, AUD. Storing whole cents keeps the saved amount exact. React divides by 100 when it formats the display.

## Build it

### 1. Give deals a table and a typed stage

Create `database/migrations/2026_12_02_040000_create_deals.rs`.

```rust
use laravel::db::Transaction;

pub async fn migrate(tx: &mut Transaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("deals", |table| {
            table.id();
            table.foreign_id("workspace_id").constrained().cascade_on_delete();
            table.string("name");
            table.big_integer("amount_cents");
            table.string("stage");
            table.timestamps();
            table.index(["workspace_id", "id"]);
        })
        .await
}
```

The workspace foreign key gives each deal a team. The index starts with that workspace and includes ID, which the board uses to show the newest deals first.

In `src/crm/deal_stage.rs`, replace the original derive above `pub enum DealStage` with the imports and attributes below. Keep the four variants and the methods, parser and helper you wrote in earlier chapters.

```rust
use laravel::prelude::Enum;
use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize, Enum)]
#[serde(rename_all = "snake_case")]
```

Create `src/models/deal.rs`.

```rust
use laravel::model::model;
use laravel::time::Timestamp;

use crate::crm::DealStage;

#[model]
pub struct Deal {
    pub id: i64,
    pub workspace_id: i64,
    pub name: String,
    pub amount_cents: i64,
    pub stage: DealStage,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}
```

Append these lines to `src/models/mod.rs`.

```rust
mod deal;
pub use deal::Deal;
```

### 2. Create deals and handle moves

Create `src/http/handlers/deals.rs`.

```rust
use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};
use laravel::model::{create, update};
use laravel::prelude::*;

use crate::crm::DealStage;
use crate::models::{Deal, User};

#[laravel::input]
#[validate(authenticated)]
pub struct DealInput {
    #[validate(required, max_length(120))]
    name: String,
    #[validate(required, min_value(0), max_value(1000000000))]
    amount_cents: i64,
}

#[laravel::input]
#[validate(authenticated)]
pub struct StageInput {
    stage: DealStage,
}

pub async fn index(Authenticated(user): Authenticated<User>) -> laravel::Result<Page> {
    let deals = Deal::query()
        .filter(Deal::workspace_id.eq(user.require_workspace()?))
        .order_by(Deal::id.desc())
        .get()
        .await?;

    Ok(inertia::render(
        "Crm/Deals",
        props! { deals, can_edit => user.can_edit },
    ))
}

pub async fn store(
    Authenticated(user): Authenticated<User>,
    Valid(input): Valid<DealInput>,
) -> laravel::Result<Redirect> {
    let workspace_id = user.editor_workspace()?;
    create!(Deal {
        workspace_id,
        name: input.name.trim(),
        amount_cents: input.amount_cents,
        stage: DealStage::Prospect,
    })
    .await?;
    Ok(Redirect::to("/crm/deals"))
}

pub async fn update(
    Authenticated(user): Authenticated<User>,
    Params(id): Params<i64>,
    Valid(input): Valid<StageInput>,
) -> laravel::Result<Redirect> {
    let mut deal = Deal::query()
        .filter(Deal::id.eq(id) & Deal::workspace_id.eq(user.editor_workspace()?))
        .first_or_fail()
        .await?;
    update!(deal { stage: input.stage }).await?;
    Ok(Redirect::to("/crm/deals"))
}
```

The create form supplies a name and a whole number of cents. The server assigns the current editor’s workspace and starts the deal in Prospect. The move form supplies just the stage. Its Rust field is `DealStage`, so an unsupported value fails validation before the handler writes anything. [Laravel Rust v0.3.0 validation](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/validation.md)

Read the update query like an Eloquent query with two conditions. It looks up the deal ID **and** the workspace returned by `editor_workspace()`. A viewer fails the editor check with `403`. An editor gets `404` for any deal outside their workspace.

### 3. Connect the routes

In `src/http/handlers/mod.rs`, add `pub mod deals;` just above `pub mod welcome;`. Update the handlers import in `src/routes/web.rs`.

```rust
use crate::http::handlers::{auth, companies, contacts, dashboard, deals, welcome};
```

Add these routes inside the `Authenticate` group, after the Contacts routes and before sign-out.

```rust
route.get("/crm/deals", deals::index);
route.post("/crm/deals", deals::store);
route.patch("/crm/deals/{id}", deals::update);
```

### 4. Build the board

Create `resources/js/pages/Crm/Deals.tsx`. It reuses the layout and error components from Chapter 8.

```tsx
import { Form } from '@inertiajs/react';
import { CrmScreen, FormErrors, button, field } from '../../components/CrmScreen';

const stages = ['prospect', 'qualified', 'won', 'lost'] as const;
type Stage = (typeof stages)[number];

interface Deal {
    id: number;
    name: string;
    amount_cents: number;
    stage: Stage;
}

export default function Deals({ deals, can_edit }: { deals: Deal[]; can_edit: boolean }) {
    return (
        <CrmScreen title="Deals">
            {can_edit && (
                <Form action="/crm/deals" method="post" resetOnSuccess className="grid gap-3">
                    {({ errors, processing }) => (
                        <>
                            <label className="grid gap-1">
                                Deal name
                                <input className={field} name="name" required />
                            </label>
                            <label className="grid gap-1">
                                Amount in AUD cents
                                <input className={field} name="amount_cents" type="number" min="0" required />
                            </label>
                            <FormErrors errors={errors} />
                            <button className={button} disabled={processing}>
                                Add deal
                            </button>
                        </>
                    )}
                </Form>
            )}
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {stages.map((stage) => (
                    <section key={stage} className="grid content-start gap-3 rounded bg-slate-100 p-3">
                        <h2 className="font-bold capitalize">{stage}</h2>
                        {deals
                            .filter((deal) => deal.stage === stage)
                            .map((deal) => (
                                <article key={deal.id} className="grid gap-2 rounded bg-white p-3">
                                    <h3 className="font-semibold">{deal.name}</h3>
                                    <p>
                                        {new Intl.NumberFormat('en-AU', { style: 'currency', currency: 'AUD' }).format(
                                            deal.amount_cents / 100,
                                        )}
                                    </p>
                                    {can_edit && (
                                        <Form action={'/crm/deals/' + deal.id} method="patch" className="grid gap-2">
                                            {({ errors, processing }) => (
                                                <>
                                                    <label className="grid gap-1">
                                                        Stage
                                                        <select
                                                            name="stage"
                                                            defaultValue={deal.stage}
                                                            className={field}
                                                        >
                                                            {stages.map((value) => (
                                                                <option key={value}>{value}</option>
                                                            ))}
                                                        </select>
                                                    </label>
                                                    <FormErrors errors={errors} />
                                                    <button className={button} disabled={processing}>
                                                        Move
                                                    </button>
                                                </>
                                            )}
                                        </Form>
                                    )}
                                </article>
                            ))}
                    </section>
                ))}
            </div>
        </CrmScreen>
    );
}
```

The four columns use the same stage names the handler sends. React shows the formatted amount and renders move forms for editors. The server’s workspace and edit checks apply to every write.

In `resources/js/pages/Crm/Dashboard.tsx`, add this link just above the role label. Keep the existing `Link` import.

```tsx
<Link className="underline" href="/crm/deals">
    Deals
</Link>
```

## Verify it

### Test stages, money and the viewer’s board

Create `tests/pipeline.rs`. The first test follows the renewal across three columns and checks the saved stage after invalid input. The second checks the exact lower and upper amount bounds. The third verifies which deals a viewer can see and what happens when they try to move one.

```rust
mod support;

use app::crm::DealStage;
use app::models::Deal;
use laravel::model::create;
use laravel::testing::prelude::*;
use support::member;

#[laravel::test]
async fn the_renewal_keeps_its_amount_as_it_moves(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    let workspace_id = editor.require_workspace()?;

    app.post("/crm/deals")
        .acting_as(&editor)
        .form([("name", "Harbour renewal"), ("amount_cents", "12500")])
        .await
        .assert_redirect_to("/crm/deals");

    let deal = Deal::query().filter(Deal::workspace_id.eq(workspace_id)).first_or_fail().await?;
    assert_eq!(deal.stage, DealStage::Prospect);
    assert_eq!(deal.amount_cents, 12_500);

    let path = format!("/crm/deals/{}", deal.id);
    for (name, expected) in [("qualified", DealStage::Qualified), ("won", DealStage::Won)] {
        app.patch(&path)
            .acting_as(&editor)
            .form([("stage", name)])
            .await
            .assert_redirect_to("/crm/deals");
        let saved = Deal::find_or_fail(deal.id).await?;
        assert_eq!(saved.stage, expected);
        assert_eq!(saved.amount_cents, 12_500);
    }

    app.patch(&path)
        .acting_as(&editor)
        .json(json!({ "stage": "unknown" }))
        .await
        .assert_unprocessable();
    app.assert_database_has(
        "deals",
        json!({ "id": deal.id, "stage": "won", "amount_cents": 12_500 }),
    ).await;
    Ok(())
}

#[laravel::test]
async fn amounts_must_stay_within_the_cents_bounds(app: Application) -> laravel::Result<()> {
    let editor = member("North", true).await?;
    for amount in [-1, 1_000_000_001] {
        app.post("/crm/deals")
            .acting_as(&editor)
            .json(json!({ "name": "Invalid", "amount_cents": amount }))
            .await
            .assert_unprocessable()
            .assert_invalid(&["amount_cents"]);
    }
    app.assert_database_count("deals", 0).await;

    for amount in [0, 1_000_000_000] {
        app.post("/crm/deals")
            .acting_as(&editor)
            .json(json!({ "name": "Boundary", "amount_cents": amount }))
            .await
            .assert_redirect_to("/crm/deals");
        app.assert_database_has("deals", json!({ "amount_cents": amount })).await;
    }
    Ok(())
}

#[laravel::test]
async fn a_viewer_sees_their_teams_board_but_cannot_move_deals(app: Application) -> laravel::Result<()> {
    let viewer = member("North", false).await?;
    let south = member("South", true).await?;
    let renewal = create!(Deal {
        workspace_id: viewer.require_workspace()?,
        name: "North renewal",
        amount_cents: 12_500,
        stage: DealStage::Prospect,
    }).await?;
    create!(Deal {
        workspace_id: south.require_workspace()?,
        name: "South renewal",
        amount_cents: 20_000,
        stage: DealStage::Qualified,
    }).await?;

    app.get("/crm/deals")
        .acting_as(&viewer)
        .await
        .assert_inertia()
        .component("Crm/Deals")
        .equals("can_edit", false)
        .has_count("deals", 1)
        .equals("deals.0.id", renewal.id)
        .equals("deals.0.stage", "prospect");

    app.patch(format!("/crm/deals/{}", renewal.id))
        .acting_as(&viewer)
        .json(json!({ "stage": "won" }))
        .await
        .assert_forbidden();
    assert_eq!(Deal::find_or_fail(renewal.id).await?.stage, DealStage::Prospect);
    Ok(())
}
```

```bash
cargo test --locked --test pipeline
```

Expect three passing tests.

### Move a deal in the browser

```bash
laravel migrate
laravel db:seed
laravel dev
```

Open [the local CRM](http://127.0.0.1:8000/crm). Sign in as `editor@example.test` with `harbour-local-demo` and open **Deals**.

1. Create **Harbour renewal** with **12500** in the cents field. Expect **$125.00** under Prospect.
2. Choose **qualified** in the card’s stage selector and click **Move**. Then choose **won** and move it again.
3. Reload the page. Expect the same deal and **$125.00** in Won, with no copy of that card in Prospect or Qualified.

## Try it

North’s editor needs to close their own renewal. South has a different renewal in Qualified. A teammate predicts that an editor can move any deal if they know its ID. Test that idea, then check both saved rows. North’s deal should move to Won and South’s should stay Qualified.

1. Append the test below to `tests/pipeline.rs`. The second redirect assertion represents the teammate’s prediction.

   ```rust
   #[laravel::test]
   async fn an_editor_can_only_move_deals_in_their_own_workspace(app: Application) -> laravel::Result<()> {
       let editor = member("North", true).await?;
       let south = member("South", true).await?;
       let own = create!(Deal {
           workspace_id: editor.require_workspace()?,
           name: "North renewal",
           amount_cents: 12_500,
           stage: DealStage::Prospect,
       }).await?;
       let other = create!(Deal {
           workspace_id: south.require_workspace()?,
           name: "South renewal",
           amount_cents: 20_000,
           stage: DealStage::Qualified,
       }).await?;

       app.patch(format!("/crm/deals/{}", own.id))
           .acting_as(&editor)
           .json(json!({ "stage": "won" }))
           .await
           .assert_redirect_to("/crm/deals");

       app.patch(format!("/crm/deals/{}", other.id))
           .acting_as(&editor)
           .json(json!({ "stage": "won" }))
           .await
           .assert_redirect_to("/crm/deals");

       assert_eq!(Deal::find_or_fail(own.id).await?.stage, DealStage::Won);
       assert_eq!(Deal::find_or_fail(other.id).await?.stage, DealStage::Qualified);
       Ok(())
   }
   ```

2. Run `cargo test --locked --test pipeline an_editor_can_only_move_deals_in_their_own_workspace`. The second redirect assertion fails. Follow the update query to see why an existing deal can still be outside the lookup.
3. Change only the assertion for South’s deal. Run `cargo test --locked --test pipeline` again. All four tests should pass, including both saved-stage checks.

<details>
<summary>Check your answer</summary>

Use this assertion for the request targeting South’s deal.

```rust
.assert_not_found();
```

The editor’s workspace is North. The query cannot find South’s ID within North, so the handler returns 404 before the update. Both final assertions are important. They prove North reached Won and South stayed Qualified.

</details>

## Checkpoint

Keep the four pipeline tests and run `cargo test --locked`. The board supports moving between the four stages. If a future rule makes Won and Lost final, use a conditional update that checks the saved stage as part of the write, since another request may change it after a read. The checkpoint has the same app code with its original test. [Browse chapter-10](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-10) · [Compare with chapter 09](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-09...v0.3.0-chapter-10)

In Chapter 11 you’ll give the team a place to record when follow-up work is due. [Continue to Chapter 11 · Tasks](/series/laravel-rust-for-php-developers/chapters/11-tasks/)
