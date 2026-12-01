<!--CEESAFE START-->

# Using CeeSafe

This package is written in CeeSafe, a memory-safe systems programming language with modern syntax that
`ceesafec` compiles ahead of time to C. Ownership and borrowing are checked at compile time; there is no garbage
collector. CeeSafe is new: code that looks right from C#, TypeScript or Rust often is not CeeSafe. Check every edit with the
compiler, and read the guide for agents: https://ceesafe.github.io/CeeSafe/guide/for-agents (the whole guide and
specification for a model's context: https://ceesafe.github.io/CeeSafe/llms-full.txt).

## The package

- `ceesafe.toml` names the package, its kind (`executable` or `library`) and its dependencies; `ceesafe.lock` pins them.
- The sources are the `.cee` files under `src/`. A program starts at `fn main()`.
- `ceesafec build` writes to `out/`, which is not committed.

## Commands

Run them in the package's directory; without file arguments they use the package.

| Command | What it does |
|---|---|
| `ceesafec check` | parse, type-check and borrow-check; the fastest way to find errors |
| `ceesafec fix` | apply the fixes the compiler is sure of, then check again |
| `ceesafec explain N0249` | what a diagnostic code means |
| `ceesafec run --interp` | run the program in the interpreter |
| `ceesafec build` | compile through C to `out/<name>` |
| `ceesafec fmt` | format in the one canonical style; `ceesafec fmt --check` lists files that would change |
| `ceesafec fetch` | resolve the dependencies and write `ceesafe.lock` |

Add `--diagnostics-format=json` to `check`, `build`, `run` or `fix` for one JSON document with every diagnostic, its
position and its fixes.

## The MCP server

If you have the `ceesafe` MCP server (`ceesafec mcp`), use its tools: `ceesafe_check` after every edit (in a package,
with `{"package": "."}`, which sees the dependencies; `files` beside it checks text you have not saved), `ceesafe_fix` for the
fixes it offers, `ceesafe_explain` for a code, `ceesafe_spec_search` and `ceesafe_spec_section` for the rules, `ceesafe_run` to
run code in a sandbox. The specification is embedded in `ceesafec`, so its answers match the compiler.

## Before you finish

- [ ] `ceesafec check` reports no errors (run `ceesafec fix` first).
- [ ] `ceesafec fmt --check` lists no file.
- [ ] The program does what was asked: `ceesafec run --interp`, or `ceesafec build` and run it.

## Common mistakes

- `~x`, `& | ^` and shifts take unsigned integers only; `!` is for `bool`. There are no type aliases, and
  `==` on a struct needs `@derive(Equal)`. A tuple is a function's result, `-> (A, B)` and `return (a, b);`, or is
  matched, `match (a, b) { (x, y) => … }`; take it apart, `let (q, r) = f()?;`. It has no fields and no `==`; values
  kept together are a struct.
- An optional's fallback is `o ?? value`, or a block that leaves, `o ?? { return Err(e); }`; `o.isSome()` and
  `o.isNull()` test it, and `o == Some(3)` compares. `let _ = f();` discards a value.
- Indexes are `usize`. `0..4` is a `usize` range when the body indexes with its variable, else `i32`; `0..values.length` is `usize`.
- `if` and `match` expressions take expressions, `let s = if (x < 0) -1 else 1;`, or blocks that end with their value
  without `;`; a statement's block has no value.
- A variable that changes is `var`; a `let` cannot be assigned. A `borrow mut` argument is written `mut x`.
- A call that allocates (`v.push(x)`, `String.from(t)`, `Box.create(v)`) returns a `Result`: end it with `!` or `?`,
  or put `out-of-memory = "panic"` in `[package]` so that the package's own calls stop the program on failure.
- `as` converts only without loss; `truncate<u8>(x)` wraps; `checkedTruncate<i64>(n)` (an optional) and
  `saturatingTruncate<u8>(n)` check or clamp, for integers and floats.
- `for (part in text.split(","))` loops over any value with `fn next(borrow mut this) -> T?`.
- A multi-line string is a raw `"""` literal: the closing `"""` line's indentation is removed, and there are no escapes.
- A function that always exits returns `never`: `fn die(m: StringView) -> never { …; Process.exit(1); }`.
- An `async move` child (`s.spawn`, `set.spawn`, `Async.timeout`/`race`/`all`) owns its captures and may move them.
- A view of a temporary, `make().view()`, lasts until the end of its statement: to keep it, bind the value to a local.
- There is no string interpolation: `"x = {x}"` prints `{x}` (warning N0400); write the value in a call of its own.
- A function or closure in a field is called as `c.step(n)`; a struct that borrows a closure has a region parameter.
- A `StringView` inside an enum or struct needs a region parameter; for fixed messages, use an enum of reasons.
- A method cannot have the name of a field.
- Look a name up before deciding it does not exist: MCP `ceesafe_api` (`TextWriter.decimal`, `Process.argument`), or
  the guide's built-in types page and the lib/core and lib/std API pages. A "did you mean" in an error names the real one.
- A lookup that may find nothing is an optional (`Process.argument(i)`, `StringView.fromUtf8(b)`): `Some`/`null`.
- Some keywords read like names (`own`, `type`, `move`, `drop`, `where`); async code uses `AsyncConsole`, not `Console`.

<!--CEESAFE END-->

# sqlclient project rules

- This package is a SQL Server (TDS 7.4 / 8.0) client ported from CosmoSQLClient's MSSQL driver
  (`CosmoSQLClient.MsSql` and `CosmoSQLClient.Tds.Protocol`). README.md lists what
  was deliberately changed from it; keep those fixes.
- Layout: `config.cee` (connection strings), `connection.cee` (transport, TLS, packets, the token loop, every
  operation), `rows.cee` (COLMETADATA/ROW decoding and `MsSqlRows`), `params.cee` + `writer.cee` (RPC requests,
  TVPs, bulk loads), `table.cee` (`MsSqlTable`), `batch.cee` (`MsSqlBatch`), `recovery.cee` (session recovery),
  `login.cee` (PRELOGIN, LOGIN7, NTLM), `values.cee`, `text.cee` + `code_page_tables.cee`, `pool.cee`, `browser.cee`.
- `examples/tour` holds README.md's examples: change both together, and run the tour against a server.
- `benchmarks/` compares the package with Microsoft.Data.SqlClient (`benchmarks/README.md`).
- TLS uses `TlsEngine` from CeeSafeLibs' `tls` (sans-I/O), a git dependency pinned by commit in `ceesafe.toml`.
  Each TDS packet must be encrypted as its own TLS record: SQL Server rejects several packets in one record.
- The package needs ceesafec 0.95.38 or later (`tools/build-ceesafec.sh` builds it). Use what it has:
  - `?` converts errors itself: `MsSqlError`'s `Io`, `Tls` and `OutOfMemory` are `@from` variants, so write
    `v.push(x)?` and `return Ok(v.push(x)?);`, with no wrapper.
  - `?? { return …; }` for an optional that must be there, `!= Some(…)` on optionals, `copyWithin`.
  - A function that gives back several values returns a tuple, `-> Result<(A, B), E>`, and its caller takes it
    apart, `let (nt, lm) = ntlmV2Responses(…)?;` (`stateRecordAt`, `ntlmV2Responses`), instead of `borrow mut`
    out-parameters or a struct made only to be read once. Values that are kept stay a struct.
  - Build text with `s.add().text(…).char(…).number(…).done()?` on a `String` or `Vector<u8>`; a `String`'s
    `append` takes a byte slice too and answers whether it was UTF-8.
  - The text converters in `text.cee` size their output once (`resize`), write by index and `truncate`; keep that
    shape, and check a change to them with `tools/textbench`.
- New CeeSafe gaps or bugs go in CEESAFE_FINDINGS.md.
- Live tests need `MSSQL_TEST_CONNECTION` (and `MSSQL_TEST_ACCESS_TOKEN` for Azure SQL with Entra ID, from
  `az account get-access-token --resource https://database.windows.net/`); never write credentials or tokens into
  a file. Run them against both kinds of server when changing the login or the protocol.
- `tools/live-tests.sh` runs every test suite (offline, SQL Server, Azure SQL); `tools/build-ceesafec.sh` builds the
  compiler this package needs when the installed one is older. Keep scratch work out of `/tmp`: scripts, results
  and repros that matter go in `tools/` (see `tools/README.md`).
