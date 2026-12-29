# ALTRON v1.0 (`v46.0` Engine) — Language, CLI & Security Boundary Reference

ALTRON is an early-stage, self-hosted, 0%-libc x86-64 native systems programming language built by **Alontas (`@alontas_ai`)**. It compiles directly to standalone **Win64 PE64** executables (3-section PE64: `.text` 256 KB + `.rdata` + `.text2` 1 MB = 960 KB code + 64 KB string pool, zero `msvcrt.dll`) and cross-compiles static **Linux x86-64 ELF64** binaries (`--target=linux`).

## 1. Quickstart & CLI Reference

Install on Windows (1-line PowerShell installer with pinned SHA-256 verification):

```powershell
irm https://raw.githubusercontent.com/alontas-ai/altron/main/web_install.ps1 | iex
```

Open a new PowerShell terminal after installation and run:

```powershell
altr run examples\01_hello_cli.altr
altr audit examples\01_hello_cli.exe
```

### Compiler Flags (`altrc`)

| Flag | Description |
| :--- | :--- |
| `-o <file>` | Write output binary to custom path |
| `-I <dir>` | Add directory to `import` search path (e.g. `-I "$env:ALTRON_STD"`) |
| `--target=linux` | Emit a static 0%-libc Linux x86-64 ELF64 binary |
| `--pe64-zero` | Emit a minimal zero-dependency Win64 PE64 |
| `--check` | Syntax & type check only (no binary emitted) |
| `--strict` | Enable strict type checking |
| `--harden` | Enable string obfuscation & runtime tamper check (`ExitCode=77` on tamper) |
| `--audit <file.exe>` | Verify 128-bit `ALCAP1` integrity & capability-metadata seal (`ExitCode=79` on mismatch) |
| `--morph <seed>` | Seeded polymorphic per-build x86-64 padding (unique SHA-256 per seed, identical output) |
| `--replay <file.cap>` | Deterministically replay an `ALTRC1` binary trace capsule (`ExitCode=81` on invalid) |
| `--hotpatch <exe> <fn> <patch.altr> -o <out>` | Offline PE64 function patching via 5-byte `jmp rel32` trampoline + `ALCAP1` reseal (`ExitCode=82` on error) |
| `--version`, `-V` | Print compiler version |
| `--help`, `-h` | Show CLI usage |

### Documented Runtime Exit Codes
These exit codes apply specifically to the documented runtime guards and CLI tools below (standard compilation errors return `1`):

| Exit Code | Trigger Condition |
| :--- | :--- |
| `77` | `--harden` runtime integrity check failed |
| `78` | `burn fn` invoked a second time after self-overwrite |
| `79` | `altrc --audit` detected `ALCAP1` digest mismatch or invalid PE64 |
| `80` | `budget(cycles=N) fn` measured `RDTSC` tick budget exceeded |
| `81` | `altrc --replay` received an invalid or corrupted `ALTRC1` capsule |
| `82` | `altrc --hotpatch` target symbol not found or invalid PE64 |

## 2. Core Language Syntax

### Variables, Types & Control Flow
Standard integers are 64-bit signed (`i64`); floating-point operations use native SSE2 `f64`.

```altr
fn add(a, b) { return a + b; }

fn main() {
    let total = 0;
    for (let i = 1; i <= 10; i += 1) {
        total = total + i;
    }
    print_str("Sum="); print_int(total); print_str("\n");
    return 0;
}
```

### Namespaces, Imports & Containers
```altr
import "std_vec.altr";

namespace math {
    fn square(n) { return n * n; }
}

fn main() {
    let v = vec::new(8);
    vec::push(v, math::square(7));
    print_int(vec::get(v, 0)); // 49
    vec::destroy(v);
    return 0;
}
```

### Memory, Arenas & Win32 / C DLL FFI
ALTRON uses manual/arena memory (no garbage collector). Use `std_arena.altr` (`VirtualAlloc`/`VirtualFree`) for leak-free O(1) bump allocation, and `ffi_load` / `ffi_sym` / `ffi_call0..6` for native DLL calls:

```altr
import "std_arena.altr";

fn main() {
    let a = arena::create(4096);
    let buf = arena::alloc_bytes(a, 64);
    mem_set64(buf, 0, 123456);
    print_int(mem_get64(buf, 0));
    arena::destroy(a);
    return 0;
}
```

## 3. Standard Library (`std/` — 98 MIT-Licensed Modules)
- **Containers & Memory:** `std_vec.altr`, `std_map.altr`, `std_arena.altr`, `std_str.altr`, `std_heap.altr`, `std_slab.altr`
- **Flight Recorder:** `std_trace.altr` (`ALTRC1` binary trace capsules)
- **OS, Files & Net:** `std_fs.altr`, `std_cli.altr`, `std_thread.altr`, `std_http.altr`, `std_https_api.altr`, `std_json.altr`, `std_csv.altr`
- **Cryptography (ALTRE Suite):** SHA-256 (`std_sha256`), BLAKE2b + Argon2id (`std_argon2id`), ChaCha20-Poly1305 (`std_chacha20_poly1305`), ML-KEM-768 (`std_pqc_fips`), SLH-DSA-128f (`std_slh_dsa`), system CSPRNG (`std_csprng`)

## 4. Security Features, Exact Enforcement Rules & Threat Model

### 1. `ct fn` + `secret let` + `ct_select`
- **What it enforces:** Blocks secret-dependent `if`/`while` branches and `/` / `%` at compile time (`CT-VIOLATION`), emits branchless x86-64 `cmovne` for `ct_select(cond, a, b)`, and zero-wipes the function's stack frame and volatile registers on return.
- **Boundary:** Reduces selected classes of timing risk; does **not** formally prove constant-time execution or eliminate all microarchitectural/cache/speculative side channels or secret-dependent memory indexing.

### 2. `cap [...]` + `ALCAP1` Seal + `altrc --audit`
- **What it enforces:** At compile time, `cap [no_fs, no_net, no_exec, no_ffi]` rejects disallowed built-in calls matching the declared bitmask (`bit0=no_fs`, `bit1=no_net`, `bit2=no_exec`, `bit3=no_ffi`). The compiler writes a 40-byte `ALCAP1` header record at PE64 file offset `448..487` (`magic="ALCAP1\0\0"`, `cap_mask`, `burn_cnt`, `code_bytes`, `fn_cnt`, and a 128-bit digest over the PE64 sections). `altrc --audit` recomputes and compares the 128-bit digest (`ExitCode=79` on any mismatch).
- **Boundary:** Provides binary integrity and capability-metadata verification under compiler audit rules; it is **not** a cryptographic signature from a CA and **not** a formal OS-level noninterference/isolation proof (e.g., if `no_ffi` is OFF, raw FFI calls are permitted).

### 3. `burn fn`
- **What it enforces:** Runs once, zero-wipes `[rsp..rbp)`, overwrites its RAM code body with `0xCC`, and installs an 11-byte `ExitProcess(78)` re-entry trap (marking `.text2` RWX only when `burn fn` is used; otherwise RX).
- **Boundary:** Defense-in-depth one-shot lifecycle; does not guarantee erasure of CPU caches, registers saved by callers, or OS memory dumps.

### 4. `budget(cycles=N) fn`
- **What it enforces:** Instruments function prologue, `while` loop headers, and return with x86-64 `RDTSC`, exiting with `ExitCode=80` if elapsed TSC ticks exceed `N`.
- **Boundary:** `RDTSC` measures timestamp-counter ticks (not calibrated core cycles) and is affected by OS scheduling/virtualization; it is a deterministic tick-budget guard, not a hard real-time OS SLA.

### 5. `resilient fn`
- **What it enforces:** Guards `/` and `%` against zero divisors and guards `mem_get64`/`mem_get8` against null (`0`) base pointers, returning sentinel `-999999`.
- **Boundary:** Bounded fault handling for those specific operations only; does not catch arbitrary invalid non-null pointers, and `-999999` can collide with legitimate values.

### 6. `transact (arena) { ... abort; } [on_abort { ... }]`
- **What it enforces:** 16-level nested **O(1) arena checkpoint and metadata rollback** (`used`, `count`), with automatic **O(N) byte-for-byte zeroization** of rolled-back arena memory before running `on_abort`. Any pointers allocated inside an aborted transaction become invalid.

### 7. `embed_model "file" as name;`
- **What it enforces:** Embeds raw file bytes into `.text2` and binds `name` (RIP-relative pointer) and `name_len` (byte length), covered by the `ALCAP1` digest. *(Note: `examples/03_offline_ai_sealed.altr` demonstrates asset embedding, byte scanning, `budget`, `resilient`, and `--audit`.)*

### 8. `--morph <seed>`
- **What it enforces:** Deterministically injects seed-varied multi-byte x86-64 NOP gadgets and stack-frame padding per function, producing distinct binary hashes with identical runtime output while preserving `ALCAP1` verification.

### 9. `std_trace.altr` + `--replay <file.cap>`
Complete runnable example:
```altr
import "std_trace.altr";

fn main() {
    let t = trace::create(16);
    trace::log(t, 100, 42);
    trace::log(t, 200, 1337);
    trace::save(t, "flight.cap");
    return 0;
}
```
Replay via `altrc --replay flight.cap`.

### 10. `ALSYM1` + `--hotpatch`
- **What it enforces:** Offline PE64 binary function patching — reads the embedded `ALSYM1` symbol table at the tail of `.text2`, appends compiled replacement code, installs a 5-byte `jmp rel32` trampoline at the original entry point, writes `-o app_patched.exe`, and recomputes the `ALCAP1` seal.
