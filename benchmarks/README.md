# sqlclient against Microsoft.Data.SqlClient

Two programs do the same work against the same SQL Server: `ceesafe/` with sqlclient, and `dotnet/` with
Microsoft.Data.SqlClient 6.1.1 on .NET 10. `run.py` builds both, runs each scenario in a process of its own for
each client, alternating which client goes first in each round, and checks that both read the same values.

```sh
CEESAFEC=ceesafec \
MSSQL_CONNECTION='server=host,1433;database=sqlclient_test;user id=…;password=…;TrustServerCertificate=True;' \
    python3 benchmarks/run.py --rounds 3
```

The connection string is read from the environment only; never write it into a file. The first run creates
`dbo.bench_rows` (100,000 rows: `int` key, `nvarchar(50)` with non-ASCII text, `decimal(18,2)`, `datetime2(7)`,
`bit`, `uniqueidentifier`). The results go to `results/results.md` and `results/results.json`.

## Scenarios

| Scenario | One iteration |
|---|---|
| `connect` | open a connection (TCP, PRELOGIN, TLS, LOGIN7) and close it; no pool on either side |
| `select1` | `SELECT 1` on an open connection |
| `param` | `SELECT id, name … WHERE id = @p1` with an `int` parameter |
| `rows` | every value of 100,000 rows, read as its type (MDS with `SequentialAccess`; sqlclient streams 4,096-row batches) |
| `insert` | 100 parameterized `INSERT`s into a temporary table in a transaction, rolled back |
| `batch` | the same 100 `INSERT`s as one batch: `MsSqlBatch`, and MDS's `SqlBatch` |
| `bigvalue` | a 1 MB `nvarchar(max)` parameter sent and read back |
| `stream` | a 16 MB `varbinary(max)` read in 64 KB pieces: `readChunk`, and `GetStream` with `SequentialAccess` |
| `json` | `FOR JSON PATH` over 10,000 rows, the pieces joined into one string |
| `pool` | 16 tasks at once, each leasing a connection 25 times from a pool of 16 and running `SELECT 1` |

Each program prints one `sample <ns>` per timed iteration, `cpu <ns>` for the timed iterations (process CPU time,
user + system, every thread, measured inside the process so that start-up and JIT compilation are left out), and
`check <n>`, a checksum of what it read. `run.py` also records each process's whole CPU time and peak resident
memory with `/usr/bin/time`.

## Reading the results

When the server is far away, a scenario that waits on round trips takes as long with either client, and the wall
time says little about the client. The CPU time per iteration is then the measure of the client's own cost, and
the whole-process CPU and memory are the cost of running it.

## Results, 2026-11-30

Apple Silicon Mac (macOS 27), sqlclient built with ceesafec 0.95.31, Microsoft.Data.SqlClient 6.1.1 on .NET 10, SQL
Server 2025 about 98 ms away, the whole session encrypted, nothing else running. Three rounds; medians over every
timed iteration. `results/` holds this run; `../tools/benchmark-results/` the earlier ones (the 2026-11-15 three-round
run, with ceesafec 0.47.1, in `2026-11-15-three-rounds/`).

| Scenario | sqlclient | MDS | sqlclient CPU / iteration | MDS CPU / iteration | MDS ÷ sqlclient CPU | sqlclient peak RSS | MDS peak RSS |
|---|---:|---:|---:|---:|---:|---:|---:|
| `connect` | 742 ms | 739 ms | 2.07 ms | 31.99 ms | 15x | 16 MB | 90 MB |
| `select1` | 120 ms | 111 ms | 0.11 ms | 5.97 ms | 56x | 15 MB | 97 MB |
| `param` | 118 ms | 118 ms | 0.12 ms | 7.59 ms | 65x | 15 MB | 100 MB |
| `rows` | 512 ms | 478 ms | 27.85 ms | 58.75 ms | 2x | 17 MB | 106 MB |
| `insert` | 12589 ms | 12853 ms | 12.99 ms | 64.80 ms | 5x | 15 MB | 101 MB |
| `batch` | 399 ms | 394 ms | 0.44 ms | 27.63 ms | 63x | 16 MB | 94 MB |
| `stream` | 865 ms | 903 ms | 31.75 ms | 60.07 ms | 2x | 16 MB | 102 MB |
| `bigvalue` | 2018 ms | 1939 ms | 15.90 ms | 116.66 ms | 7x | 32 MB | 149 MB |
| `json` | 180 ms | 187 ms | 2.80 ms | 34.64 ms | 12x | 18 MB | 109 MB |
| `pool` | 3220 ms | 3247 ms | 17.69 ms | 159.29 ms | 9x | 19 MB | 105 MB |

Every scenario returned the same checksum from both clients. Wall times are within the network's noise for every
scenario: with a 98 ms round trip, each client spends nearly all its time waiting. `bigvalue` took about 2 s with
either client this time, against 0.6 to 0.8 s on 2026-11-15: the network, not the clients. `batch` shows what round
trips cost: the same 100 INSERTs take 12.6 s one by one and 0.4 s as one batch, with either client. sqlclient uses 2x
(`rows`, `stream`) to 65x (`param`) less CPU per operation, and about a sixth of the memory; `stream` keeps a 16 MB
value at the process's baseline. MDS's whole-process CPU, start-up and JIT included, is 0.5 to 2.0 s per scenario's
run; sqlclient's is at most 0.2 s.

CPU per iteration against a remote server varies a good deal from run to run, for both clients: `stream`'s was 13 ms
on 2026-11-15 and 32 ms here, `rows`' ranged from 24 to 73 ms over the twenty processes of the follow-up below. Compare runs made side
by side, as the next section does, rather than runs made on different days. Run it against a server on the same
machine or network to see throughput instead of latency.

## The compiler and the code, side by side

The same benchmark program in three builds, run alternately (the order rotating each round) against the same server
on 2026-11-30, five rounds, with `tls` at the same commit in all three: A is sqlclient before the move to ceesafec 0.95
(commit 06a836b) built with ceesafec 0.47.1; B is the same code built with 0.95.31; C is sqlclient after it (commit
4440439: `@from` errors, the text builder, the rewritten text converters) built with 0.95.31. Medians of CPU per
iteration; all three read the same values.

| Scenario | A: before, 0.47.1 | B: before, 0.95.31 | C: after, 0.95.31 | A ÷ B (compiler) | B ÷ C (code) |
|---|---:|---:|---:|---:|---:|
| `connect` | 1.27 ms | 1.40 ms | 1.35 ms | 0.90x | 1.04x |
| `select1` | 0.11 ms | 0.11 ms | 0.11 ms | 0.98x | 1.02x |
| `param` | 0.11 ms | 0.11 ms | 0.11 ms | 0.99x | 1.00x |
| `rows` | 25.74 ms | 25.04 ms | 27.06 ms | 1.03x | 0.93x |
| `batch` | 0.58 ms | 0.53 ms | 0.53 ms | 1.09x | 1.01x |
| `stream` | 19.79 ms | 19.16 ms | 18.29 ms | 1.03x | 1.05x |
| `bigvalue` | 16.33 ms | 13.84 ms | 14.00 ms | 1.18x | 0.99x |
| `json` | 3.03 ms | 2.65 ms | 3.43 ms | 1.15x | 0.77x |
| `pool` | 17.67 ms | 18.39 ms | 19.80 ms | 0.96x | 0.93x |

The newer compiler takes 8 to 15% off `batch`, `bigvalue` and `json`, costs `connect` about 10%, and leaves the
rest within the noise. The
code's changes are neutral end to end: the two that looked slower, `json` and `rows`, measured 1.02x and 1.01x in
C's favour when B and C alone ran ten more alternating rounds of them. The rewritten text converters are up to 7x
faster on their own (`../tools/README.md`, textbench), but decoding text is too small a part of each operation's CPU,
next to TLS and the token loop, to show here.

## ceesafec 0.95.38, side by side (2026-12-01)

`../tools/bench-builds.py` builds the benchmark program from two revisions with two compilers and runs them
alternately, five rounds, against the same server: old is sqlclient before tuples (commit ae4b5fa) built with
ceesafec 0.95.37, new is sqlclient with tuples (856c2c4) built with 0.95.38. Medians of CPU per iteration; both read
the same values.

| Scenario | old: ae4b5fa, 0.95.37 | new: 856c2c4, 0.95.38 | old ÷ new |
|---|---:|---:|---:|
| `connect` | 1.23 ms | 1.30 ms | 0.95x |
| `select1` | 0.10 ms | 0.11 ms | 0.98x |
| `param` | 0.11 ms | 0.12 ms | 0.96x |
| `rows` | 22.79 ms | 21.53 ms | 1.06x |
| `insert` | 11.49 ms | 10.33 ms | 1.11x |
| `batch` | 0.46 ms | 0.43 ms | 1.08x |
| `stream` | 36.13 ms | 21.44 ms | 1.69x |
| `bigvalue` | 14.97 ms | 12.82 ms | 1.17x |
| `json` | 3.91 ms | 4.14 ms | 0.94x |
| `pool` | 20.39 ms | 18.46 ms | 1.10x |

Nothing got slower beyond the noise: `connect`, `select1`, `param` and `json` are within 6% either way, and `rows`,
`insert`, `batch`, `bigvalue` and `pool` are 6 to 17% cheaper. `stream`'s 1.69x is mostly the noise this scenario
always has (13 to 32 ms between runs above). The code's change (tuples in session recovery and NTLM) is not on any
scenario's path, so the difference is the compiler's. The Mac was busy with other work during this run (load about
4), as it was during a full three-round run made the same day, which is kept in
`../tools/benchmark-results/2026-12-01-loaded/` and not shown above: its CPU per operation was up to 2x the table's
for both clients, sqlclient's `rows` 59 ms against the 22 ms here.
