# Open bugs inside the compiler (altrc_v46_0.exe)

These need the compiler source, which is not in the DevKit. Each was reproduced with the shipped
`altrc_v46_0.exe` under Wine 9 on Linux. Most serious first.

| # | Test program (inside `fn main() { ... return 0; }` unless shown) | Expected | Actual |
|---|---|---|---|
| 1 | `print_int(y);` with `y` never declared | compile error | compiles, prints `0` |
| 2 | `let a = 0-7; print_int(a/2); print_int(a%2);` | `-3`, `-1` | `-4`, `1` |
| 3 | `let i = 1; if (1) { let i = 5; } print_int(i);` | `1` | `5` |
| 4 | `fn main() { return 7; }` | exit code 7 | exit code 0 |
| 5 | `let n = str_len();` | compile error (missing argument) | compiles, crashes when run |
| 6 | `fn f(a) { return a; }` then `let i = 5; print_int(f(i++)); print_int(i);` | `5`, `6`, or a compile error | `20`, `5` |
| 7 | `print_f64(4611686018427387904.0);` | about `4.6e18` | `-9223372036854.775808` |
| 8 | `print_f64(12345678901234.5);` | `12345678901234.5` | `9223372036854.775808` |
| 9 | `print_int(1<<63);` | `-9223372036854775808` | garbage characters |
| 10 | `let z = 0.0; let n = (1.0/z)/(1.0/z); print_int(n==n);` (NaN) | `0` | `1` |
| 11 | `let match = 1; match = 0;` | works, or "match is a reserved word" | "expected '{'" on the assignment only |
| 12 | Calling `alloc(1024)` in a loop until memory runs out (about 2 MB) | returns 0 | crashes |
| 13 | A function with 17 parameters | "too many parameters (max 16)" | "expected ')'" |
| 14 | `fn main() { print_f64(later()+1.0); return 0; }` followed by `fn later() -> f64 { return 2.5; }` | `3.500000` | `9223372036854.775808` |
| 15 | `altrc test_v41_cli.altr -I ../std -I my_libs` | both folders searched | only the first `-I` is used |

Notes for fixing:
- **14** (as serious as 1-3): calling an `f64` function above its definition treats the result as an
  integer. Collect every function signature in a first pass. Until then, define `f64` functions before use.
- **2**: division and modulo by a constant power of two seem to become a plain shift and mask. For
  negative numbers, add `(x >> 63) & (d-1)` before shifting. With `d` in a variable the result is right.
- **3**: every `let` with the same name seems to share one stack slot. A function parameter reused as a
  loop variable is overwritten too.
- **4**: pass the value `main` returns to `ExitProcess`. Until then scripts and CI cannot see failures.
- **5**: too many arguments are already rejected for some built-ins; missing ones are not.
- **10**: after `ucomisd`, also check the parity flag.
