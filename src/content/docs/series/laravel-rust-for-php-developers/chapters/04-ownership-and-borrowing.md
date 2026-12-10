---
title: "04 · Ownership and borrowing"
description: "Preview, trim and save a Harbour CRM contact name while learning when Rust moves and borrows text."
series: "laravel-rust-for-php-developers"
---

## Introduction

Someone pastes `"  Ada Nguyen  "` into Harbour’s contact form. We want to save `"Ada Nguyen"` and leave the space between the names alone. In Laravel PHP you might write `$cleaned = trim($submitted);` and pass the result to Eloquent.

Chapter 3’s deal stages were small values Rust could copy. This time we’re working with a `String`, which owns a buffer of text. You’ll follow that text from the form to the point where it’s ready to save. Then you’ll build a test for an import preview that needs to show the original and cleaned names side by side.

## What you’ll build

Add a `ContactName` type to the app you built in [Chapter 3](/series/laravel-rust-for-php-developers/chapters/03-rust-types-and-cargo/). You’ll write a test that reads the submitted text, trims it and takes the cleaned string out. Chapter 8 uses those same steps in the contact form.

Open a terminal in the directory that contains `Cargo.toml`. The server and database can stay stopped.

## From Laravel PHP

Imagine three calls in a form handler. One displays the name, one cleans it and one takes the finished name to save. In Rust, the method signature tells you what the caller gives each one.

| Signature | What happens to the name |
| --- | --- |
| `as_str(&self) -> &str` | Borrows the contact name and lets the caller read its text. |
| `trim_in_place(&mut self)` | Borrows the contact name exclusively so it can change the stored string. The caller can use the name again after the borrow ends. |
| `into_string(self) -> String` | Takes ownership of the contact name and returns its string. The caller can use the returned string. |

A `String` owns its text. Passing one by value moves ownership, so the old variable can no longer be used. A `&str` is a read-only view of text that lives somewhere else. The `&` in PHP’s `$alias =& $name` makes two names refer to the same variable. In Rust, a shared borrow lets you read the value for as long as you need that borrow, and access that can change the value must wait until you’re done using it. [The Rust Book on ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html) · [The Rust Book on borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html) · [PHP manual on references](https://www.php.net/manual/en/language.references.whatdo.php)

## Build it

### 1. Give the text an owner

Create `src/crm/contact_name.rs` and enter this file.

```rust
#[derive(Debug, PartialEq, Eq)]
pub struct ContactName(String);

impl ContactName {
    pub fn new(name: String) -> Self {
        Self(name)
    }

    pub fn as_str(&self) -> &str {
        self.0.as_str()
    }

    pub fn trim_in_place(&mut self) {
        self.0 = self.0.trim().to_owned();
    }

    pub fn into_string(self) -> String {
        self.0
    }
}
```

`ContactName(String)` is a struct with one private field. In `new`, `Self(name)` puts the incoming `String` in that field. Inside the type, `self.0` means field zero, the string.

Follow the assignment in `trim_in_place` from right to left. `trim()` gives you a view of the text with its surrounding whitespace removed. `to_owned()` makes that view into an independent `String`. Then the assignment replaces the field. `into_string` moves that string back out so the code that saves it can take ownership. [Rust standard library on trim](https://doc.rust-lang.org/std/primitive.str.html#method.trim)

### 2. Expose the type

Open `src/crm/mod.rs`. Keep the deal-stage lines from Chapter 3 and add these below them.

```rust
mod contact_name;

pub use contact_name::ContactName;
```

Your tests can now import `app::crm::ContactName` in the same way they import `DealStage`.

## Verify it

Create `tests/contact_name.rs` in the existing `tests` directory.

```rust
use app::crm::ContactName;

#[test]
fn reads_trims_and_returns_the_owned_name() {
    let cases = [
        ("  Ada Nguyen  ", "Ada Nguyen"),
        ("Ada Nguyen", "Ada Nguyen"),
        ("\tAda Nguyen\n", "Ada Nguyen"),
        ("  Ada  Nguyen  ", "Ada  Nguyen"),
    ];

    for (raw, expected) in cases {
        let submitted = raw.to_owned();
        let mut name = ContactName::new(submitted);
        assert_eq!(name.as_str(), raw);

        name.trim_in_place();
        assert_eq!(name.as_str(), expected);

        let saved = name.into_string();
        assert_eq!(saved, expected);
    }
}
```

```bash
cargo test --locked --test contact_name
```

Expect one passing test. The four inputs check spaces at the edges, an already-clean name, tabs and newlines, and repeated spaces inside the name. Each time through the loop, we read the text before and after trimming, then check the owned value we’d actually save.

To see what moving does, add `assert_eq!(name.as_str(), expected);` just below `assert_eq!(saved, expected);` and run the same command. Expect `E0382` at the extra assertion. The call to `into_string()` took `name`, so the text you can use now is `saved`. Remove the extra line and run the test again. [Rust error E0382](https://doc.rust-lang.org/error_codes/E0382.html)

## Try it

Harbour’s import preview needs to display the original and cleaned names side by side so a teammate can see what will change. Your job is to keep both values available **after** trimming. First you’ll see what happens if the preview keeps a borrowed view of the original.

1. Append this second test to `tests/contact_name.rs`.

   ```rust
   #[test]
   fn previews_both_versions() {
       let mut name = ContactName::new("  Ada Nguyen  ".to_owned());
       let original = name.as_str();

       name.trim_in_place();

       assert_eq!(original, "  Ada Nguyen  ");
       assert_eq!(name.into_string(), "Ada Nguyen");
   }
   ```

2. Run `cargo test --locked --test contact_name`. Expect `E0502` on `trim_in_place()`. Find the later line where the test still needs the original view.
3. Change only the line that creates `original`. Keep the trim and both assertions in place. Run the same command again. You’re done when both tests pass.

<details>
<summary>Check your answer</summary>

Replace the line that creates `original` with this one.

```rust
let original = name.as_str().to_owned();
```

The original test tried to hold a view into the same string that `trim_in_place()` needs to replace. The first assertion uses that view after the edit, so it has to stay valid across the edit. Calling `to_owned()` copies the original text into a separate string. The borrow ends there, and the preview has its own copy to read after trimming.

If you only needed to inspect the original first, you could move its assertion above the trim and keep `original` as a borrowed view. Its last use would then come before the edit. The side-by-side preview needs both values afterwards, so it keeps an owned copy. [Rust error E0502](https://doc.rust-lang.org/error_codes/E0502.html)

</details>

## Checkpoint

Keep both passing tests. You’ve moved a submitted string in, borrowed it to read and edit, and moved it back out to save. The GitHub checkpoint has the same type and a shorter unit test. Use it to compare your implementation. [Browse chapter-04](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-04) · [Compare with chapter 03](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-03...v0.3.0-chapter-04)

A contact name can be cleaned and saved. In Chapter 5 you’ll handle text that might be missing or invalid, using the deal stages from Chapter 3. [Continue to Chapter 5 · Errors, traits and async](/series/laravel-rust-for-php-developers/chapters/05-errors-traits-and-async/)
