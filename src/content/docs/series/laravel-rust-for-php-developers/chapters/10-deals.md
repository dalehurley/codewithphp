---
title: "10 · Deals"
description: "Persist the Rust deal stage enum and use it in an Inertia sales pipeline."
series: "laravel-rust-for-php-developers"
---

## Introduction

The CRM can tell you who a contact is and which company they work for. The sales team also needs somewhere to track the work of winning a deal. In Chapter 3 you defined four stages in Rust. Now those stages will drive what the team sees on the board.

You’ll store deals in the workspace, display values in Australian dollars and give editors a way to move a deal through the pipeline.

## What you’ll build

Create a deal in Prospect and move it between the four pipeline stages from chapter 03. Store amounts as integer AUD cents.

## From Laravel PHP

PHP can cast a backed enum in an Eloquent model. In Laravel Rust, the Serde and framework `Enum` derives connect the enum to a text column and typed model queries. The React page receives the stage strings. [Pinned model enum reference](https://github.com/laravel/framework-rust/blob/v0.1.3/docs/models.md#enum-columns)

## Build it

1. Migrate a workspace-owned `deals` table with `amount_cents` as a large integer and `stage` as a string. Add the model with `stage: DealStage`. Extend the existing enum’s derives with `Serialize`, `Deserialize` and `Enum` and set Serde’s naming convention to `snake_case`.
2. Create a validated deal input with a name and a non-negative, bounded amount. Store a new deal with `DealStage::Prospect`. Accept a separate stage input on PATCH using the enum itself.

   ```rust
   #[laravel::input]
   #[validate(authenticated)]
   pub struct StageInput {
       stage: DealStage,
   }
   ```

3. In the update handler use both workspace and deal ID before applying the typed stage. Render one column per stage in `Crm/Deals`. Divide cents by 100 at the display boundary and format the result as AUD.

## Verify it

Run migrations, rebuild assets and run `cargo test --locked --test pipeline`. The test proves that a 12,500-cent deal starts as Prospect, moves to Won and keeps its valid stage after an invalid update. A negative amount returns a validation error. Open Deals and enter 12500 to see the rendered $125.00 amount.

## Try it

**Exercise.** The business wants Won and Lost to be final states. Where should you enforce that rule?

**Answer.** Check the current stage and the requested transition on the server before the write. For concurrent requests, include the allowed current stage in the database update predicate. Cover refusal and the unchanged row in a test. The course board supports moving deals freely.

## Checkpoint

[Browse chapter-10 on GitHub](https://github.com/dalehurley/laravel-rust-crm/tree/chapter-10). [Compare with chapter 09](https://github.com/dalehurley/laravel-rust-crm/compare/chapter-09...chapter-10).

Next chapter: [11 · Tasks](/series/laravel-rust-for-php-developers/chapters/11-tasks/).
