# ALTRON v1.0 (`v46.0` Engine)

**An early-stage, 0%-libc, self-hosted x86-64 native systems compiler for Windows (with static Linux ELF64 cross-compilation) — built by [Alontas (`@alontas_ai`)](https://github.com/alontas-ai).**

ALTRON compiles directly to standalone **Win64 PE64** executables (3-section layout: `.text` 256 KB, `.rdata`, and `.text2` 1 MB = 960 KB code + 64 KB string pool, zero `msvcrt.dll`) and cross-compiles static **Linux x86-64 ELF64** binaries (`--target=linux`). The compiler bootstraps itself to a **4-generation bit-exact fixed-point** under our documented build environment and ships with **153/153 passing CI assertions** and **98 MIT-licensed standard library modules**.

## Windows Install

Download the release `.zip`, then **verify it before running anything**:

```powershell
# check the download matches the SHA-256 published on the release page
Get-FileHash .\ALTRON_v1_0_DevKit.zip -Algorithm SHA256
# then extract and, from the extracted folder, run:
.\install_altron.bat
```

`install_altron.bat` installs `altr`, `altrc.exe`, `altr_pkg.exe`, the 98 `std_*.altr` modules, the VS Code `.vsix` extension, and a starter workspace at `Desktop\ALTRON_Starter`.

> The old `irm ... | iex` one-liner is no longer recommended: piping a web script straight into PowerShell runs code before you can read it, which is risky in general and is exactly the pattern SmartScreen warns about. Download, verify the hash, then run.

### A note on Windows Defender / SmartScreen
The compiler binaries are **not yet code-signed**, so Defender and SmartScreen may warn about an
`unknown publisher`. That is expected for any new, unsigned executable. The honest fixes are on our
side (code signing and cleaning up the binaries) — see [`DEFENDER.md`](DEFENDER.md). As a user, the
right response is to **verify the SHA-256 above and scan the file on
[virustotal.com](https://www.virustotal.com)** before trusting it — not to disable Defender.

## 30-Second Verification

```powershell
# 1. Verify the compiler's own 128-bit ALCAP1 integrity & capability seal
altr audit "$env:LOCALAPPDATA\ALTRON\bin\altrc_v46_0.exe"

# 2. Run a starter example (embed_model + cap [no_net, no_fs, no_exec] + budget + resilient)
altr run examples\03_offline_ai_sealed.altr
altr audit examples\03_offline_ai_sealed.exe
```

## 10 Experimental Systems & Security-Oriented Compiler Features

All features below are implemented directly in the native x86-64 backend (see [`DOCS.md`](DOCS.md) for exact enforcement rules, threat model, and known boundaries):

1. **`ct fn` + `secret let` + `ct_select`**: Enforces compile-time restrictions on selected secret-dependent control-flow (`if`/`while`) and division/modulo (`CT-VIOLATION`), emits branchless x86-64 `cmovne` for `ct_select`, and zero-wipes stack slots and volatile registers on return. *(Defense-in-depth reducing timing risk; not a formal proof against all microarchitectural side channels.)*
2. **`budget(cycles=N) fn`**: Instruments function entry, `while` loop headers, and return with the x86-64 `RDTSC` timestamp counter, exiting deterministically with `ExitCode=80` when the measured TSC-tick budget is exceeded. *(Tick-budget guard; not a hard real-time OS SLA.)*
3. **`resilient fn`**: Bounded fault handling guarding divide/modulo-by-zero and null-pointer (`0`) `mem_get64`/`mem_get8` reads, returning sentinel `-999999` instead of crashing. *(Does not catch arbitrary invalid non-null pointers.)*
4. **`embed_model "file" as name;` + `cap [...]` + `altrc --audit`**: Embeds raw binary/model bytes into `.text2` and stamps a 128-bit `ALCAP1` binary integrity & capability-metadata seal verified by `altrc --audit` (`ExitCode=79` on tamper). *(Validates documented compiler audit rules; not a formal OS isolation proof.)*
5. **`burn fn`**: One-shot function lifecycle that zero-wipes its stack frame (`0x00`), overwrites its RAM code region (`0xCC`), and installs an `ExitProcess(78)` re-entry trap. *(Defense-in-depth; does not guarantee erasure of CPU caches or OS dumps.)*
6. **`transact (arena) { ... abort; } [on_abort { ... }]`**: 16-level nested **O(1) arena checkpoint and metadata rollback**, with automatic **O(N) zeroization** of rolled-back bytes.
7. **`--morph <seed>`**: Deterministic seed-based polymorphic x86-64 layout padding (distinct SHA-256 per seed, identical output, passes `--audit`).
8. **`std_trace.altr` + `--replay <file.cap>`**: Zero-libc `ALTRC1` deterministic binary trace capsule & CLI replay (`ExitCode=81` on invalid capsule).
9. **`ALSYM1` + `--hotpatch`**: Offline PE64 binary function patching using an embedded `ALSYM1` symbol table and a 5-byte relative-jump trampoline (`-o patched.exe`), followed by `ALCAP1` resealing (`ExitCode=82` on failure).
10. **`--harden`**: Compile-time string obfuscation and runtime integrity check (`ExitCode=77` on tamper).

## What You Can Build Today vs. Current Limitations

**Ready Today (v1.0):**
- Zero-dependency Win64 CLI tools, system utilities, local servers/proxies (via Win32 FFI), and static Linux x86-64 ELF64 binaries (`--target=linux`).
- Security utilities, post-quantum cryptographic tools (98 `std/` modules), and standalone offline binaries with embedded assets/models.

**Current Limitations (Planned for v1.1+):**
- **Windows-first host compiler:** `altrc_v46_0.exe` runs natively on Win64 and cross-compiles static Linux ELF64 binaries; a native Linux host compiler binary is planned for v1.1.
- **No GUI framework, mobile, macOS ARM64, or central package registry yet.**
- **Unsigned binaries:** Authenticode code signing is planned for a future release.
- **Manual / arena memory:** No garbage collector — use `std_arena.altr` and `transact`.

## Built with ALTRON (Alontas Ecosystem)
- **Alontas AgentGuard** — Offline AI agent security & command firewall
- **Alontas Sentinel** — 1.58-bit offline threat & prompt-injection firewall
- **Alontas DeadDrop** — Standalone encrypted self-destructing file capsule
- **Alontas Slim** — Zero-dependency native LLM token compressor & HTTP proxy

## Licensing (MIT Stdlib & Tooling; Proprietary Compiler Core)
- **MIT Open Source:** `std/` (98 modules), `examples/`, `tests/`, `vscode-altron/`, `DOCS.md`, `README.md`, and installer scripts.
- **Free Compiler Binaries (`altrc_v46_0.exe`, `altr_pkg.exe`):** Free for personal, academic, open-source, and **production commercial application development** — you own 100% of the code you write and the binaries you compile, royalty-free.
- **Proprietary Core:** The compiler core source code remains proprietary to **Alontas (`@alontas_ai`)**. Commercial licensing is required only for redistributing/bundling the compiler binaries themselves or enterprise SLA support. See [`LICENSE`](LICENSE).
