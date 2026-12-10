---
title: "04 · Ownership and borrowing"
description: "Preview, trim and save a Harbour CRM contact name while learning when Rust moves and borrows text."
series: "laravel-rust-for-php-developers"
---

## Introduction

Someone pastes `"  Ada Nguyen  "` into Harbour’s contact form. We want to save `"Ada Nguyen"` and leave the space between the names alone. In Laravel PHP you might write `$cleaned = trim($submitted);` and pass the result to Eloquent.

You could pass Chapter 3’s stage by value and keep using it because `DealStage` implements `Copy`. A `String` owns a text buffer. In this chapter you’ll decide when a caller should read that text, edit it or hand it off.

## What you’ll build

Add `ContactName` to your Chapter 3 app. Trim a submitted name and test an import preview that needs both the original and cleaned text. In Chapter 8 you’ll use the cleaned value in an insert. [Chapter 3 · Rust types and Cargo](/series/laravel-rust-for-php-developers/chapters/03-rust-types-and-cargo/)

Open a terminal in the directory that contains `Cargo.toml`. The server and database can stay stopped.

## From Laravel PHP

PHP’s `trim($submitted)` returns cleaned text while you keep using `$submitted`. In Rust, the signature tells you what stays available after a call. Borrow with `&str` when all you need is to read text. Pass an owned `String` when the receiving code is going to keep it.

| Signature | What happens to the name |
| --- | --- |
| `as_str(&self) -> &str` | Borrows the contact name and lets the caller read its text. |
| `trim_in_place(&mut self)` | Borrows the contact name exclusively so it can change the stored string. The caller can use the name again after the borrow ends. |
| `into_string(self) -> String` | Takes ownership of the contact name and returns its string. The caller can use the returned string. |

Passing a `String` by value moves its ownership. A `&str` reads text owned elsewhere. PHP’s `$alias =& $name` makes two names refer to one variable. A Rust shared borrow permits reads while the borrow is in use, and a mutable borrow needs exclusive access. [The Rust Book on ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html) · [The Rust Book on borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html) · [PHP manual on references](https://www.php.net/manual/en/language.references.whatdo.php)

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

The import preview shows what a row said before cleaning and what would be saved. Keep both names after the trim. Start by borrowing the original.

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

Keep both tests. When you build Contacts, the value handed to the insert will come from `into_string()`. [Browse chapter-04](https://github.com/dalehurley/laravel-rust-crm/tree/v0.3.0-chapter-04) · [Compare with chapter 03](https://github.com/dalehurley/laravel-rust-crm/compare/v0.3.0-chapter-03...v0.3.0-chapter-04)

Next you’ll reuse the idea of converting input at the boundary. This time it’s a stage supplied in a URL or CSV row. [Continue to Chapter 5 · Errors, traits and async](/series/laravel-rust-for-php-developers/chapters/05-errors-traits-and-async/)
