---
title: "06 · Workspaces and migrations"
description: "Add team workspaces to a running schema, preserve existing users and verify the rules in SQLite."
series: "laravel-rust-for-php-developers"
---

## Introduction

Ada already has a Harbour account. Her team is about to get a shared contact list, but nobody has assigned her to a team yet. When we upgrade the database, Ada’s account should still exist. The upgrade should leave her workspace empty and her edit flag off.

A workspace is the team whose records a user works with. Harbour gives each user at most one workspace. The database stores that link and a separate edit flag. In Chapter 7 the app will check both when a user signs in.

## What you’ll build

Start in your [Chapter 5 app](/series/laravel-rust-for-php-developers/chapters/05-errors-traits-and-async/). You’ll add a `workspaces` table, link it to `users`, then run the migration against a SQLite file that already contains Ada. In the exercise you’ll check what happens to a linked account when its workspace is retired.

Use the SQLite setup from Chapter 2 and run the commands from the directory containing `Cargo.toml`. For the rehearsal you’ll also use the `sqlite3` command-line tool. Stop `laravel dev` if it’s running.

## From Laravel PHP

You already know the shape from a Laravel PHP migration. Create a table, then use the schema builder to add a foreign key to the existing users table. `laravel migrate` plays the role of `php artisan migrate`. Laravel Rust compiles the migration functions into the app and runs them in filename order. The starter already declares them at module level in `src/app.rs` with `laravel::db::migrations!(fn migrations = "database/migrations");`. A migration has one forward `migrate` function. Once it has run in a shared environment, make the next change in a new migration. [Laravel PHP migrations](https://laravel.com/php/docs/12.x/migrations) · [Laravel Rust v0.3.0 migrations](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/migrations.md)

| Column | Rule in Harbour |
| --- | --- |
| `users.workspace_id` | `NULL` means the account has no team. A populated ID must point to a workspace that exists. |
| `users.can_edit` | Defaults to false. An assigned member can view the workspace and needs an explicit true flag to edit. |

The schema stores these facts. The next chapter teaches the request handler to use them.

## Build it

### 1. Put Ada in the old database

Do this before writing the two new migrations. Use a separate SQLite file so the rehearsal has its own data. The inline `DATABASE_URL` applies to this command and leaves your `.env` settings alone.

```bash
mkdir -p storage/app
DATABASE_URL='sqlite://storage/app/workspace-rehearsal.sqlite?mode=rwc' laravel migrate

sqlite3 -bail -header -column storage/app/workspace-rehearsal.sqlite <<'SQL'
INSERT INTO users (name, email, password, created_at, updated_at)
VALUES ('Ada Nguyen', 'ada-rehearsal@example.test', '!', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
ON CONFLICT(email) DO NOTHING;

SELECT id, email FROM users WHERE email = 'ada-rehearsal@example.test';
SQL
```

This is a fictional account for the database check. Record the ID in the output so you can verify that the same row survives.

### 2. Create the workspaces table

Create `database/migrations/2026_12_02_010000_create_workspaces.rs`.

```rust
use laravel::db::Transaction;

pub async fn migrate(tx: &mut Transaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("workspaces", |table| {
            table.id();
            table.string("name").unique();
            table.timestamps();
        })
        .await
}
```

The transaction and `.await` are the Rust parts of a familiar schema change. The app waits for SQLite to execute the statement and records the migration on success.

### 3. Link existing users to workspaces

Create `database/migrations/2026_12_02_010001_add_workspace_to_users.rs`. Its filename places it after the table it references.

```rust
use laravel::db::Transaction;

pub async fn migrate(tx: &mut Transaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .alter("users", |table| {
            table.foreign_id("workspace_id").nullable().constrained().null_on_delete();
            table.boolean("can_edit").default(false);
        })
        .await
}
```

`nullable()` leaves existing accounts unassigned. `constrained()` makes `workspace_id` reference `workspaces.id`. `null_on_delete()` tells the database to clear the link when the workspace is deleted. Ada keeps her account, and a new workspace can be assigned later. [SQLite foreign-key actions](https://www.sqlite.org/foreignkeys.html#fk_actions)

### 4. Give Rust models the same fields

Create `src/models/workspace.rs`.

```rust
use laravel::model::model;
use laravel::time::Timestamp;

#[model]
pub struct Workspace {
    pub id: i64,
    pub name: String,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}
```

Append these lines to `src/models/mod.rs`.

```rust
mod workspace;
pub use workspace::Workspace;
```

In `src/models/user.rs`, insert these fields after `pub email: String,` and keep the existing fields and factory.

```rust
pub workspace_id: Option<i64>,
#[default]
pub can_edit: bool,
```

`Option<i64>` lets Rust represent the database’s `NULL` as `None`. `#[default]` lets a create call omit `can_edit` and use the database’s false default. [Laravel Rust v0.3.0 models](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/models.md)

## Verify it

### Upgrade the file that already has a user

Run the migrations and query the same rehearsal file.

```bash
DATABASE_URL='sqlite://storage/app/workspace-rehearsal.sqlite?mode=rwc' laravel migrate

sqlite3 -bail -nullvalue NULL -header -column storage/app/workspace-rehearsal.sqlite <<'SQL'
SELECT id, email, workspace_id, can_edit
FROM users
WHERE email = 'ada-rehearsal@example.test';
SQL
```

Ada’s ID should match the one you recorded. Her `workspace_id` should be `NULL`, and `can_edit` should be `0` for false. Run the same migration command again. It should report no pending migrations. You can then run `laravel migrate` without the URL override to update your normal local database for Chapter 7.

### Check the rules with model tests

Create `tests/workspaces.rs`. These tests run on the isolated SQLite test database set up in Chapter 2.

```rust
use app::models::{User, Workspace};
use laravel::model::create;
use laravel::testing::prelude::*;

#[laravel::test]
async fn members_get_their_assigned_workspace_and_role(_app: Application) -> laravel::Result<()> {
    let north = create!(Workspace { name: "North" }).await?;
    let unassigned = User::factory().create().await?;
    let viewer = create!(User::factory() { workspace_id: Some(north.id) }).await?;
    let editor = create!(User::factory() {
        workspace_id: Some(north.id),
        can_edit: true,
    }).await?;

    assert_eq!((unassigned.workspace_id, unassigned.can_edit), (None, false));
    assert_eq!((viewer.workspace_id, viewer.can_edit), (Some(north.id), false));
    assert_eq!((editor.workspace_id, editor.can_edit), (Some(north.id), true));

    Ok(())
}

#[laravel::test]
async fn duplicate_names_and_missing_workspaces_are_rejected(_app: Application) -> laravel::Result<()> {
    create!(Workspace { name: "North" }).await?;
    assert!(create!(Workspace { name: "North" }).await.is_err());

    let dangling_membership = create!(User::factory() { workspace_id: Some(-1) }).await;
    assert!(dangling_membership.is_err());

    Ok(())
}
```

```bash
cargo test --locked --test workspaces
```

Expect two passing tests. The first shows that a user can remain unassigned, join as a viewer or join as an editor. The second shows the database rejecting a duplicate workspace name and an ID with no matching workspace.

## Try it

Harbour is retiring its North workspace. The people who belonged to it will need their accounts when they move to another team. Your job is to prove that removing North clears their old workspace link and leaves the account in place.

1. Append this test to `tests/workspaces.rs`.

   ```rust
   #[laravel::test]
   async fn retiring_a_workspace_preserves_the_user(app: Application) -> laravel::Result<()> {
       let north = create!(Workspace { name: "North" }).await?;
       let user = create!(User::factory() { workspace_id: Some(north.id) }).await?;

       // Delete North here.

       app.assert_database_has(
           "users",
           json!({ "id": user.id, "workspace_id": null, "can_edit": false }),
       ).await;
       Ok(())
   }
   ```

2. Run `cargo test --locked --test workspaces retiring_a_workspace_preserves_the_user`. It should fail because the user still has North’s ID. This gives you a check that can detect a linked account.
3. Replace the comment with a single call to delete `north`, just as you would call `$north->delete()` in Eloquent. Let the database clear the foreign key. Run the same command again. It should pass with the original user ID and a `NULL` workspace.

<details>
<summary>Check your answer</summary>

```rust
north.delete().await?;
```

The model sends a delete to SQLite. The foreign key’s `ON DELETE SET NULL` action clears the link in `users`. The test checks that the user survives, so it would also fail if the migration deleted the user along with North. The deletion runs only in the test database.

</details>

## Checkpoint

Keep the three workspace tests and run `cargo test --locked`. You’ve checked an upgrade against an existing account and tested what the database will allow after the upgrade. The GitHub checkpoint has the same migrations and models with the original, smaller test. [Browse chapter-06](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-06) · [Compare with chapter 05](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-05...v0.3.0-chapter-06)

Next, you’ll connect these fields to the signed-in user so the app can decide whose records to show and who can edit them. [Continue to Chapter 7 · Sessions and team access](/series/laravel-rust-for-php-developers/chapters/07-sessions-and-team-access/)
