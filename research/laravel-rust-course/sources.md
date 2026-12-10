# Laravel Rust launch and documentation research

Launch research reviewed on 2 December 2026. Course references refreshed on 10 December 2026 against the v0.3.0 starter, the v0.3.0 framework crate and Laravel CLI 0.5.2.

## Announcements and compatibility

- Taylor Otwell wrote the framework release post. Aaron Francis wrote the broader framework and Cloud release post. The first public beta includes an MIT-licensed framework on Axum and Tokio. [Framework release](https://laravel.com/blog/introducing-laravel-for-rust) · [Broader release](https://laravel.com/blog/laravel-rust-and-laravel-cloud-for-every-framework) · [Tagged source and licence](https://github.com/laravel/rust-framework/tree/v0.1.3)
- Laravel's community letter describes continued investment in Laravel PHP. A shared community and conventions let developers transfer skills across implementations. Existing PHP packages and application code require a compatibility inventory. [Laravel community letter](https://laravel.com/blog/a-letter-to-the-laravel-community)
- The learning project uses application skeleton v0.3.0 and framework crate v0.3.0, with Cargo.lock and Rust 1.99.0. The skeleton expects Rust 1.99 or newer and a supported recent Node.js release. Its default database is PostgreSQL. The course selects the SQLite Cargo feature and a local SQLite URL. [Tagged skeleton](https://github.com/laravel/rust/tree/v0.3.0) · [Pinned installation guide](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/installation.md)
- Laravel's Cloud benchmark reports peak successful throughput of 1,774 RPS for Rust and 97 RPS for PHP on a small, read-only MySQL workload. The published statistic is each implementation’s best successful ten-second window. The reported median cold Cloud build is roughly three minutes for Rust and 27 seconds for PHP. Those figures motivate a pilot and a measurement plan for the learner’s workload. [Benchmark method and results](https://laravel.com/blog/laravel-rust-benchmark)
- Spatie announced Rust ports for selected packages, including beta Flare integration. Audit particular requirements against crate versions, maintainer support and data compatibility. [Spatie's announcement](https://spatie.be/blog/weve-brought-our-packages-to-rust)
- The launch's indicative stable-release window was six to eight weeks after beta feedback. Build against fixed dependencies and treat the release timetable as provisional. [Broader release](https://laravel.com/blog/laravel-rust-and-laravel-cloud-for-every-framework)

## Documentation map

| Area | What transfers from PHP | Rust boundary |
| --- | --- | --- |
| Setup and application structure | Environment config, an application entry point and CLI tooling | Cargo feature selection, compiled commands, explicit Rust modules and a pinned toolchain |
| Request lifecycle | Route groups, web and API middleware, handlers and responses | Typed extractors, async execution and errors returned through Result |
| Rendering | Shared props, Inertia navigation and React components | Rust handlers supply the props and the starter uses Vite Plus. Other server views use the documented template engine |
| Database | Model mapping, migrations, seeding, factories, relationships and pagination | Rust structs and typed column filters, explicit relationship loading and forward-only migrations |
| Security | Sessions, CSRF, password hashing, authentication and policy checks | Register the guard, resolve users with extractors and explicitly scope queries to the workspace |
| Background execution | Queues, workers, schedules and retries | Jobs use compiled types. Use workflows for durable multi-step state and Tokio tasks for in-process concurrency |
| Communication | Mail, notifications, events and broadcasting | Verify transports, credentials, provider contracts and Rust-specific APIs before porting integrations |
| Operations | Cache, file storage, rate limiting, logs, deployment and health | Rebuild for the target OS, manage web and worker processes and check available Cargo features |
| Testing | Test requests, database assertions and fakes | Cargo is the runner. A test's application configuration controls the isolated database and subsystem drivers |

The CRM exercises use a deliberately small part of the framework. The linked source inventory covers the remaining guide files for further research. Use the pin when examples in rolling online docs differ.

## Pinned guide inventory

- [Framework upgrade guide](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/upgrade.md)
- [Laravel CLI 0.5.2 release](https://github.com/laravel/cli-releases/releases/tag/v0.5.2)

- [Authentication](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/authentication.md)
- [Authorization](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/authorization.md)
- [Broadcasting](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/broadcasting.md)
- [Cache](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/cache.md)
- [Configuration](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/configuration.md)
- [Console](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/console.md)
- [Service Container](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/container.md)
- [The Context](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/context.md)
- [Cookies](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/cookies.md)
- [CSRF Protection](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/csrf.md)
- [Database](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/database.md)
- [Deployment](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/deployment.md)
- [Development](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/development.md)
- [documentation](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/documentation.md)
- [Encryption](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/encryption.md)
- [Error Handling](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/errors.md)
- [Events](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/events.md)
- [Database: Model Factories](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/factories.md)
- [Feature Flags](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/feature-flags.md)
- [File Storage](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/filesystem.md)
- [Handlers](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/handlers.md)
- [Hashing](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/hashing.md)
- [Head Metadata](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/head.md)
- [HTTP Client](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/http-client.md)
- [Inertia](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/inertia.md)
- [Installation](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/installation.md)
- [Request Lifecycle](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/lifecycle.md)
- [Logging](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/logging.md)
- [Lottery](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/lottery.md)
- [Mail](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/mail.md)
- [Middleware](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/middleware.md)
- [Database: Migrations](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/migrations.md)
- [Database: Model Relationships](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/model-relationships.md)
- [Database: Models](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/models.md)
- [Notifications](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/notifications.md)
- [Package Development](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/packages.md)
- [Database: Pagination](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/pagination.md)
- [Resetting Passwords](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/passwords.md)
- [The Prelude](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/prelude.md)
- [Processes](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/processes.md)
- [Database: Query Builder](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/queries.md)
- [Queues](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/queues.md)
- [Rate Limiting](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/rate-limiting.md)
- [Redis](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/redis.md)
- [Requests](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/requests.md)
- [Responses](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/responses.md)
- [Routing](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/routing.md)
- [Task Scheduling](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/scheduling.md)
- [Database: Schema Builder](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/schema.md)
- [Search](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/search.md)
- [Database: Seeding](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/seeding.md)
- [Session](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/session.md)
- [Slack](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/slack.md)
- [SMS](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/sms.md)
- [Social Login](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/social-login.md)
- [Strings](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/strings.md)
- [Directory Structure](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/structure.md)
- [Concurrency and Tasks](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/tasks.md)
- [Templates](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/templates.md)
- [Testing](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/testing.md)
- [Dates and Time](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/time.md)
- [Tracing](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/tracing.md)
- [URL Generation](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/urls.md)
- [Validation](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/validation.md)
- [Email Verification](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/verification.md)
- [Views](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/views.md)
- [WebSockets](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/websockets.md)
- [Workflows](https://github.com/laravel/rust-framework/blob/v0.3.0/docs/workflows.md)
