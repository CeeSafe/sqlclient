| Scenario | sqlclient median | MDS median | sqlclient p95 | MDS p95 | sqlclient CPU/iter | MDS CPU/iter | CPU ratio | sqlclient process CPU | MDS process CPU | sqlclient RSS | MDS RSS | same result |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `connect`: open (TCP, TLS, login) and close, no pool | 712.93 ms | 710.86 ms | 735.66 ms | 777.35 ms | 3.38 ms | 59.12 ms | 17.5x | 0.06 s | 0.95 s | 16 MB | 90 MB | yes |
| `select1`: SELECT 1 on a warm connection | 106.71 ms | 104.63 ms | 122.30 ms | 121.62 ms | 0.19 ms | 10.77 ms | 56.4x | 0.03 s | 0.74 s | 15 MB | 97 MB | yes |
| `param`: a parameterized single-row lookup by primary key | 110.20 ms | 109.76 ms | 121.09 ms | 118.12 ms | 0.20 ms | 8.42 ms | 41.6x | 0.02 s | 0.62 s | 15 MB | 100 MB | yes |
| `rows`: read 100,000 rows of six types, every value | 468.04 ms | 448.97 ms | 874.80 ms | 481.89 ms | 59.27 ms | 60.10 ms | 1.0x | 0.32 s | 0.74 s | 17 MB | 105 MB | yes |
| `insert`: 100 parameterized INSERTs in a transaction | 11893.20 ms | 11632.55 ms | 12384.44 ms | 11731.56 ms | 13.55 ms | 55.70 ms | 4.1x | 0.07 s | 1.13 s | 15 MB | 91 MB | yes |
| `batch`: the same 100 INSERTs as one batch (SqlBatch) | 353.03 ms | 350.28 ms | 367.51 ms | 467.97 ms | 0.48 ms | 28.29 ms | 59.3x | 0.00 s | 0.39 s | 16 MB | 93 MB | yes |
| `stream`: a 16 MB varbinary(max) read in 64 KB pieces (GetStream) | 838.25 ms | 892.24 ms | 887.34 ms | 986.74 ms | 16.78 ms | 93.39 ms | 5.6x | 0.10 s | 1.07 s | 15 MB | 102 MB | yes |
| `bigvalue`: a 1 MB nvarchar(max) parameter echoed back | 637.89 ms | 579.19 ms | 812.73 ms | 1215.72 ms | 16.00 ms | 100.08 ms | 6.3x | 0.21 s | 1.78 s | 31 MB | 128 MB | yes |
| `json`: FOR JSON of 10,000 rows, joined | 180.07 ms | 188.26 ms | 263.96 ms | 358.81 ms | 3.61 ms | 25.49 ms | 7.1x | 0.05 s | 0.69 s | 18 MB | 108 MB | yes |
| `pool`: 16 tasks at once x 25 SELECT 1 through a pool of 16 | 3047.73 ms | 3078.12 ms | 3137.74 ms | 6069.02 ms | 20.01 ms | 158.60 ms | 7.9x | 0.15 s | 1.82 s | 19 MB | 105 MB | yes |
