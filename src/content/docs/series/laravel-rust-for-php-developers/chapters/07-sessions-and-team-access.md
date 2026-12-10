---
title: "07 · Sessions and team access"
description: "Build sign-in and sign-out, then check which workspace a user belongs to and what they can do there."
series: "laravel-rust-for-php-developers"
---

## Introduction

Ada’s account survived Chapter 6’s migration and still has no workspace. If she signs in and asks for `/crm`, should Harbour send her back to login or deny access to the dashboard?

Separate three decisions. The session identifies Ada, `workspace_id` selects her team, and `can_edit` grants permission to change records there.

## What you’ll build

Start with the app you built in [Chapter 6](/series/laravel-rust-for-php-developers/chapters/06-workspaces-and-migrations/). You’ll add a sign-in form, a protected dashboard and a sign-out form. Then you’ll sign in with two local demo accounts and write a test for a signed-in user who has no workspace.

## From Laravel PHP

In Laravel PHP, `auth` guards a route and `$request->user()` gives you the signed-in user. The Rust route uses `Authenticate` middleware and the handler takes `Authenticated<User>`. The starter wires up the session guard in `src/app.rs`. Your membership and editor checks decide what that account can do. [Laravel PHP authentication](https://laravel.com/php/docs/12.x/authentication) · [Laravel Rust v0.3.0 authentication](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/authentication.md)

| Who opens `/crm` | What Harbour should do |
| --- | --- |
| Guest | Redirect to `/login`. |
| Signed-in Ada with no workspace | Return `403 Forbidden`. |
| Viewer assigned to North | Show North and the Viewer label. The server’s editor check denies changes. |
| Editor assigned to North | Show North and the Editor label. The server’s editor check returns North’s ID. |

## Build it

### 1. Give the server a way to check membership

Append this block to `src/models/user.rs`. Keep the existing model and factory.

```rust
impl User {
    pub fn require_workspace(&self) -> laravel::Result<i64> {
        self.workspace_id.ok_or_else(|| laravel::abort(403))
    }

    pub fn editor_workspace(&self) -> laravel::Result<i64> {
        if !self.can_edit {
            return Err(laravel::abort(403));
        }

        self.require_workspace()
    }
}
```

`require_workspace()` gives viewers and editors a team ID for reads. Write handlers will use `editor_workspace()` and scope their updates to that ID. An account needs a workspace even if its edit flag is true.

Create `src/http/handlers/dashboard.rs`.

```rust
use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};

use crate::models::{User, Workspace};

#[laravel::auth::page(home)]
pub async fn show(Authenticated(user): Authenticated<User>) -> laravel::Result<Page> {
    let workspace = Workspace::find_or_fail(user.require_workspace()?).await?;
    Ok(inertia::render(
        "Crm/Dashboard",
        props! {
            workspace => workspace.name,
            can_edit => user.can_edit,
        },
    ))
}
```

The dashboard looks up the workspace using the signed-in user. It sends the workspace name and edit flag to React. The `home` marker also gives the auth code a destination after sign-in.

### 2. Handle sign-in and sign-out

Create `src/http/handlers/auth.rs`.

```rust
use laravel::auth::Auth;
use laravel::hash::Password;
use laravel::inertia::{self, Inertia, Page, props};
use laravel::prelude::*;
use laravel::rate_limit::{self, Limit};
use laravel::validation::ValidRequest;

use crate::models::User;

#[laravel::auth::page(login)]
pub async fn show() -> Page {
    inertia::render("Crm/Login", props! {})
}

#[laravel::input]
#[validate(anyone)]
pub struct Login {
    #[transform(lowercase)]
    #[validate(required, email, max_length(254))]
    email: String,
    #[validate(required)]
    password: Password,
}

pub async fn store(auth: Auth<User>, login: ValidRequest<Login>) -> laravel::Result<Redirect> {
    let limit = Limit::per_minute(5);
    let key = format!("crm-login:{}|{}", login.email, login.request().ip());
    rate_limit::check(&key, limit).await??;

    if let Err(error) = auth.attempt(&login.email, &login.password).await {
        rate_limit::hit(&key, limit).await?;
        return Err(error);
    }

    rate_limit::clear(&key).await?;
    Ok(Redirect::intended(super::dashboard::show, ()))
}

pub async fn destroy(auth: Auth<User>, inertia: Inertia) -> laravel::Result<Redirect> {
    auth.logout().await?;
    inertia.clear_history();
    Ok(Redirect::to("/login"))
}
```

`store` rate-limits attempts by email and client IP. A failed sign-in counts toward the limit. A successful sign-in clears it and `Redirect::intended` returns the user to the requested page or the dashboard. The `login` marker supplies the guest redirect.

### 3. Connect the handlers to web routes

Add these two lines to `src/http/handlers/mod.rs`, above `pub mod welcome;`.

```rust
pub mod auth;
pub mod dashboard;
```

Update `src/routes/web.rs` to register the routes below. Keep the welcome route and fallback.

```rust
use laravel::auth::{Authenticate, RedirectIfAuthenticated};
use laravel::prelude::*;

use crate::http::handlers::{auth, dashboard, welcome};

pub fn routes(route: &mut Router) {
    route.get("/", welcome::show);

    route.middleware(RedirectIfAuthenticated).group(|route| {
        route.get("/login", auth::show);
        route.post("/login", auth::store);
    });

    route.middleware(Authenticate).group(|route| {
        route.get("/crm", dashboard::show);
        route.post("/logout", auth::destroy);
    });

    route.fallback(async || laravel::abort(404));
}
```

The sign-in routes are for guests, while the dashboard and sign-out routes require a session. Sign-out uses POST. In `src/http/middleware/handle_inertia_requests.rs`, add this method inside the existing `impl inertia::Middleware` block. Keep the methods already in that block.

```rust
fn configure(&self, config: inertia::Config) -> inertia::Config {
    config.encrypt_history(true)
}
```

Sign-out ends the session and asks Inertia to clear its history key. Encryption lets Inertia prevent its saved pages from being restored after sign-out. The server still checks the session on each protected request. [Laravel Rust v0.3.0 Inertia guide](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/inertia.md#history-encryption)

### 4. Build the two Inertia pages

Create `resources/js/pages/Crm/Login.tsx`. Inertia’s `Form` submits to the web route and makes the server’s validation errors available to render.

```tsx
import { Form, Head } from '@inertiajs/react';

export default function Login() {
    return (
        <main className="mx-auto grid min-h-screen max-w-md content-center gap-6 p-6 text-slate-900">
            <Head title="Sign in | Harbour CRM" />
            <h1 className="text-3xl font-bold">Sign in to Harbour CRM</h1>
            <Form action="/login" method="post" className="grid gap-4">
                {({ errors, processing }) => (
                    <>
                        <label className="grid gap-1">
                            Email
                            <input
                                name="email"
                                type="email"
                                required
                                autoComplete="username"
                                className="rounded border p-2"
                            />
                        </label>
                        <label className="grid gap-1">
                            Password
                            <input
                                name="password"
                                type="password"
                                required
                                autoComplete="current-password"
                                className="rounded border p-2"
                            />
                        </label>
                        {Object.values(errors).map((message) => (
                            <p key={message} role="alert" className="text-red-700">
                                {message}
                            </p>
                        ))}
                        <button disabled={processing} className="rounded bg-slate-900 p-2 text-white">
                            Sign in
                        </button>
                    </>
                )}
            </Form>
        </main>
    );
}
```

Create `resources/js/pages/Crm/Dashboard.tsx`. The two props match the fields returned by the Rust handler.

```tsx
import { Form, Head } from '@inertiajs/react';

export default function Dashboard({ workspace, can_edit }: { workspace: string; can_edit: boolean }) {
    return (
        <main className="mx-auto grid max-w-4xl gap-6 p-6 text-slate-900">
            <Head title="Workspace | Harbour CRM" />
            <div className="flex flex-wrap justify-between gap-3">
                <h1 className="text-3xl font-bold">{workspace}</h1>
                <Form action="/logout" method="post">
                    <button className="underline">Sign out</button>
                </Form>
            </div>
            <p>{can_edit ? 'Editor' : 'Viewer'}</p>
        </main>
    );
}
```

### 5. Create two local demo users

Replace `database/seeders/mod.rs` with this local-only seeder. **Harbour Demo** represents North in the browser exercises. Re-running the seeder keeps the same demo users.

```rust
use laravel::db::seeder;
use laravel::model::create;

use crate::models::{User, Workspace};

#[seeder(default, without_events)]
pub async fn database() -> laravel::Result<()> {
    if !laravel::config().app.env.is_local() {
        return Ok(());
    }

    let workspace = match Workspace::query()
        .filter(Workspace::name.eq("Harbour Demo"))
        .first()
        .await?
    {
        Some(workspace) => workspace,
        None => create!(Workspace { name: "Harbour Demo" }).await?,
    };

    for (name, email, can_edit) in [
        ("Demo Editor", "editor@example.test", true),
        ("Demo Viewer", "viewer@example.test", false),
    ] {
        if User::query().filter(User::email.eq(email)).first().await?.is_none() {
            create!(User {
                name,
                email,
                password: "harbour-local-demo",
                workspace_id: Some(workspace.id),
                can_edit,
            })
            .await?;
        }
    }

    Ok(())
}
```

## Verify it

### Test the routes and the edit check

Create `tests/team_access.rs`. Keep the schema tests you wrote in `tests/workspaces.rs` in Chapter 6.

```rust
use app::models::{User, Workspace};
use laravel::model::create;
use laravel::testing::prelude::*;

#[laravel::test]
async fn a_guest_is_sent_to_sign_in(app: Application) {
    app.get("/crm").await.assert_redirect_to("/login");
}

#[laravel::test]
async fn a_member_can_sign_in_with_valid_credentials(app: Application) -> laravel::Result<()> {
    let north = create!(Workspace { name: "North" }).await?;
    let member = create!(User::factory() { workspace_id: Some(north.id) }).await?;

    app.post("/login")
        .form([("email", member.email.as_str()), ("password", "password")])
        .await
        .assert_redirect_to("/crm");

    Ok(())
}

#[laravel::test]
async fn the_dashboard_uses_each_members_workspace_and_role(app: Application) -> laravel::Result<()> {
    let north = create!(Workspace { name: "North" }).await?;
    let south = create!(Workspace { name: "South" }).await?;
    let viewer = create!(User::factory() { workspace_id: Some(north.id) }).await?;
    let editor = create!(User::factory() {
        workspace_id: Some(south.id),
        can_edit: true,
    }).await?;

    app.get("/crm")
        .acting_as(&viewer)
        .await
        .assert_inertia()
        .component("Crm/Dashboard")
        .equals("workspace", "North")
        .equals("can_edit", false);
    app.get("/crm")
        .acting_as(&editor)
        .await
        .assert_inertia()
        .component("Crm/Dashboard")
        .equals("workspace", "South")
        .equals("can_edit", true);

    assert!(viewer.editor_workspace().is_err());
    assert_eq!(editor.editor_workspace()?, south.id);

    Ok(())
}
```

```bash
cargo test --locked --test team_access
```

Expect three passing tests. The credential test submits the login form. The dashboard test uses `acting_as`, like its Laravel PHP counterpart, to start from an already signed-in user. It checks both the page props and the server’s edit decision.

### Sign in and out in the browser

From the project root, run these commands using your local SQLite setup.

```bash
laravel db:seed
laravel dev
```

Visit [the dashboard](http://127.0.0.1:8000/crm). As a guest you should land on the sign-in form. Use `editor@example.test` with `harbour-local-demo`. Expect **Harbour Demo** and **Editor**. Click **Sign out** and open `/crm` again to check that it returns you to the login form. Repeat with `viewer@example.test` and the same demo password. This time expect **Viewer**. Stop the development processes with **Ctrl+C** when you finish.

## Try it

Recreate Ada’s unassigned account in the isolated test database. Predict whether the dashboard will redirect or return 403, then use the response to identify which access check stopped it.

1. Append this test to `tests/team_access.rs`. The last assertion captures your teammate’s prediction.

   ```rust
   #[laravel::test]
   async fn a_signed_in_user_without_a_workspace_is_forbidden(app: Application) -> laravel::Result<()> {
       let ada = create!(User::factory() { name: "Ada Nguyen" }).await?;

       app.get("/crm")
           .acting_as(&ada)
           .await
           .assert_redirect_to("/login");

       Ok(())
   }
   ```

2. Run `cargo test --locked --test team_access a_signed_in_user_without_a_workspace_is_forbidden`. Compare the actual status with the predicted redirect. Which of the three decisions from the opening caused the request to stop?
3. Change the assertion to match Harbour’s rule for a signed-in user without a team. Run `cargo test --locked --test team_access` again. You’re done when all four tests pass.

<details>
<summary>Check your answer</summary>

Use this assertion after `.await`.

```rust
.assert_forbidden();
```

Ada is already signed in. The request reaches the dashboard, and `require_workspace()` returns `403` because she has no workspace ID. The earlier viewer case passes that check and can see a dashboard. The editor check is separate and still denies that viewer permission to change records.

</details>

## Checkpoint

Keep the four passing team-access tests and the seeded local accounts. You’ll reuse the editor and viewer to check real writes in Contacts. [Browse chapter-07](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-07) · [Compare with chapter 06](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-06...v0.3.0-chapter-07)

In Chapter 8 you’ll use those server checks to show a team’s contacts and protect the actual create, update and delete requests. [Continue to Chapter 8 · Contacts](/series/laravel-rust-for-php-developers/chapters/08-contacts/)
