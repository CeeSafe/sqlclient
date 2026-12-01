# tools

Scripts, records and reproductions that go with the package but are not part of it.

| Path | What it is |
|---|---|
| `live-tests.sh` | Runs the tests offline, then live against SQL Server (`MSSQL_TEST_CONNECTION`) and Azure SQL with Entra ID (`MSSQL_AZURE_CONNECTION`, the token from `az`). Credentials come from the environment only. |
| `bench-builds.py` | The benchmark program built from several revisions with several compilers, run alternately: CPU per iteration side by side (`benchmarks/README.md`). |
| `build-ceesafec.sh` | Builds ceesafec from a CeeSafe tag (default `v0.95.38`, the oldest the package takes) into `ceesafec-<version>/`, which git ignores. `live-tests.sh` uses `ceesafec-0.95.38` when it is there, so the tests run on the oldest compiler the package claims. |
| `benchmark-results/` | Runs of `benchmarks/run.py` against SQL Server 2025, about 98 ms away, on 2026-11-15 (ceesafec 0.47.1): the first one-round run of every scenario, then `batch` (100 INSERTs as one batch) and `stream` with `bigvalue` (a 16 MB value streamed), and the three-round run of all ten (`2026-11-15-three-rounds/`); on 2026-12-01 (ceesafec 0.95.38) a three-round run made while the Mac was busy (`2026-12-01-loaded/`) and `bench-builds.py`'s side by side of 0.95.37 and 0.95.38 (`2026-12-01-builds/`). `benchmarks/README.md` has the latest three-round results. |
| `repros/finding-NN/` | The smallest programs that showed each CeeSafe gap or bug in `../CEESAFE_FINDINGS.md`, by its number, all fixed in ceesafec 0.47.0 (1 to 8) and 0.47.1 (9, 10). See below for what each gives with 0.47.1. |
| `probe/` | A small program over the package, used to try a connection by hand. |
| `textbench/` | The text converters before (`old_*.cee`, from commit cd45c2a) and after (`new_*.cee`, copies of `src/text.cee`'s) the rewrite that sizes the output once and writes by index. It checks that both agree on 4,000 random inputs, then times each: `cd tools/textbench && ceesafec build && out/textbench`. Results below. |

With ceesafec 0.47.1 (`tools/build-ceesafec.sh 0.47.1`, then `tools/ceesafec-0.47.1/ceesafec check <file>`, or `run --interp`):

| Finding | Checks | Is refused, as the fix intends |
|---|---|---|
| 1 `appendChar`/`appendUtf8` | `f1.cee` | |
| 2 `?? { return …; }` | `f2.cee` | |
| 3 re-binding a view-typed local | `f3.cee` | `f3bad.cee`: a view outliving its string, one escaping its function, a change while borrowed |
| 4 slice region diagnostic | | `f4.cee`: N0204 now says "write 'Slice<r, u8>'" |
| 5 `copyWithin` | `f5.cee` | `f5bad.cee`: on an immutable array; `f5panic.cee` checks and panics at run time (out of bounds) |
| 6 `Result<void, E>.ok()` | `is-ok-works.cee` | `ok-on-void.cee`, `generic-result.cee`, `generic-optional.cee`: N0226 at the call instead of a miscompile |
| 7 `x!;` as a statement | `f7.cee` | |
| 8 `==` on optionals | `f8.cee` | `f8bad.cee`: two non-`Copy` optionals |
| 9 `??` on a borrowed optional | `f9.cee` | |
| 10 cascaded N0235 | | `f10.cee`: N0262 alone |

```sh
tools/build-ceesafec.sh                         # once: the oldest compiler the package takes (0.95.38)
MSSQL_TEST_CONNECTION='Server=…;User Id=…;Password=…;TrustServerCertificate=true' \
MSSQL_AZURE_CONNECTION='Server=tcp:myserver.database.windows.net,1433;Database=sqlclient_test' \
    tools/live-tests.sh
tools/build-ceesafec.sh 0.47.1 && tools/ceesafec-0.47.1/ceesafec check tools/repros/finding-09/f9.cee
```

## textbench results

ceesafec 0.95.31, Apple Silicon, three runs on 2026-11-30 (200 rounds of about 1 MB each). Old/new is the old time
over the new one: above 100% the new code is faster. The runs were noisy; the ranges are what three runs gave.

| Converter, input | Old/new |
|---|---|
| `Utf16.decodeInto`, ASCII (streamed nvarchar(max) text, server messages) | 274% to 684% |
| `Utf16.decodeInto`, Latin with an accented letter in ten | 154% to 253% |
| `Utf16.decodeInto`, CJK | 130% to 177% |
| `Utf16.decodeInto`, a random mix of 1-, 2-, 3- and 4-byte characters and lone surrogates | 85% to 98% (slower) |
| `Utf16.decodeBytes` (row cells, column names), ASCII | 88% to 144% |
| `Utf16.decodeBytes`, the random mix | 103% to 160% |
| `Utf16.encode` (SQL text, parameters), the random mix | 118% to 131% |
| `CodePages.decode`, code page 1252 | 123% to 130% |

`decodeInto` now decodes into a vector and appends it with one `appendUtf8`, which checks and copies it. On the random
mix, where nearly every character mispredicts a branch, that extra pass costs more than the per-character
`appendChar` it replaces; on text of one script it is much faster.
