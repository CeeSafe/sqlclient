| Scenario | sqlclient median | MDS median | sqlclient p95 | MDS p95 | sqlclient CPU/iter | MDS CPU/iter | CPU ratio | sqlclient process CPU | MDS process CPU | sqlclient RSS | MDS RSS | same result |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `connect`: open (TCP, TLS, login) and close, no pool | 742.36 ms | 738.60 ms | 780.42 ms | 783.53 ms | 2.07 ms | 31.99 ms | 15.5x | 0.03 s | 0.62 s | 16 MB | 90 MB | yes |
| `select1`: SELECT 1 on a warm connection | 119.55 ms | 110.78 ms | 130.59 ms | 123.26 ms | 0.11 ms | 5.97 ms | 56.4x | 0.01 s | 0.48 s | 15 MB | 97 MB | yes |
| `param`: a parameterized single-row lookup by primary key | 118.10 ms | 118.36 ms | 132.95 ms | 131.15 ms | 0.12 ms | 7.59 ms | 64.8x | 0.01 s | 0.56 s | 15 MB | 100 MB | yes |
| `rows`: read 100,000 rows of six types, every value | 511.58 ms | 478.37 ms | 633.76 ms | 517.96 ms | 27.85 ms | 58.75 ms | 2.1x | 0.17 s | 0.75 s | 17 MB | 106 MB | yes |
| `insert`: 100 parameterized INSERTs in a transaction | 12588.73 ms | 12853.34 ms | 12729.32 ms | 13353.93 ms | 12.99 ms | 64.80 ms | 5.0x | 0.06 s | 1.20 s | 15 MB | 101 MB | yes |
| `batch`: the same 100 INSERTs as one batch (SqlBatch) | 398.70 ms | 394.40 ms | 411.30 ms | 418.32 ms | 0.44 ms | 27.63 ms | 62.5x | 0.01 s | 0.51 s | 16 MB | 94 MB | yes |
| `stream`: a 16 MB varbinary(max) read in 64 KB pieces (GetStream) | 865.29 ms | 903.37 ms | 942.01 ms | 988.12 ms | 31.75 ms | 60.07 ms | 1.9x | 0.21 s | 0.91 s | 16 MB | 102 MB | yes |
| `bigvalue`: a 1 MB nvarchar(max) parameter echoed back | 2017.65 ms | 1939.40 ms | 2489.70 ms | 3213.88 ms | 15.90 ms | 116.66 ms | 7.3x | 0.20 s | 2.04 s | 32 MB | 149 MB | yes |
| `json`: FOR JSON of 10,000 rows, joined | 180.37 ms | 187.30 ms | 238.89 ms | 254.89 ms | 2.80 ms | 34.64 ms | 12.4x | 0.04 s | 0.78 s | 18 MB | 109 MB | yes |
| `pool`: 16 tasks at once x 25 SELECT 1 through a pool of 16 | 3220.32 ms | 3247.00 ms | 3307.06 ms | 6019.06 ms | 17.69 ms | 159.29 ms | 9.0x | 0.13 s | 1.91 s | 19 MB | 105 MB | yes |
