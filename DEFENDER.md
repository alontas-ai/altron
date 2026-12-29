# ALTRON & Windows Defender / SmartScreen

Why Defender and SmartScreen flag ALTRON, and how to fix it **properly** — by making the software more
trustworthy, not by evading or disabling the scanner.

> Short version: the detections are **false positives**, driven by the binaries being **unsigned**, by
> every compiled program importing a **malware-shaped set of Windows APIs**, and by minor **PE-header
> hygiene** issues. The only durable cure is **code signing + reputation**, plus trimming what the
> compiler emits. There is no safe shortcut that makes Defender "just trust it" — and you should not
> ask users to turn Defender off or exclude the files, because that removes their protection for a
> binary they cannot verify.

---

## Part A — Why Defender flags it (measured on the shipped binaries)

Observed directly on `altrc_v46_0.exe` and on a compiled `examples\01_hello_cli.exe`.

### A1. Unsigned + zero reputation — the dominant factor
Defender's cloud/ML layer and SmartScreen trust executables largely by **who signed them** and **how
many machines have run them safely**. An unsigned `.exe` with no history is "unknown", and for an
executable that means "assume risky". **No code change removes this — only signing and time do.**

### A2. Every compiled program imports a malware-shaped API set — *the biggest thing you control*
A program that only prints text still links **7 DLLs** and imports, in **every** binary:

| Imported in every output | Why an ML scanner treats it as suspicious |
|---|---|
| `CreateProcessA`, `GetExitCodeProcess` | spawning other processes |
| `IsDebuggerPresent` | classic **anti-debugging / anti-analysis** |
| `LoadLibraryA` + `GetProcAddress` | **dynamic API resolution** (how packers hide calls) |
| `WSAStartup`, `socket`, `closesocket` | raw network sockets |
| `WINHTTP.dll` | outbound HTTP/S |

A hello-world has no reason to touch any of these. The backend emits the **entire runtime import table
into every binary** whether used or not, so even trivial programs look network-capable and anti-debug.
This is almost certainly your largest source of heuristic hits, and it is **fixable in the compiler**
(B2).

### A3. PE-header hygiene
Every binary has `TimeDateStamp = 0` (a zero build time reads as a **packer/tamper** signal) and
`CheckSum = 0x00000000` (real linkers compute the PE checksum; `0` is unusual). Both are cheap to fix
(B3).

### A4. Security *features* that look like malware by design
Real ALTRON features that a heuristic engine cannot tell apart from the malware playbook:
- **`burn fn`** marks `.text2` **RWX** and **overwrites its own code** at runtime — self-modifying executable memory is one of the strongest malware indicators there is.
- **`std_runtime_guard.altr`** uses `IsDebuggerPresent` / `CheckRemoteDebuggerPresent` and `SetProcessMitigationPolicy`.
- **`--harden`** does runtime string obfuscation; **dynamic FFI** resolves APIs by name at runtime.

Nothing to "fix" here without dropping features — but they should be **opt-in**, so an ordinary program
doesn't carry them (B4).

### A5. An embedded network client inside a *compiler*
`altrc_v46_0.exe` contains a hardcoded Google Gemini endpoint
(`/v1beta/models/gemini-3.5-flash-lite:generateContent?key=`), an embedded AI system-prompt, and reads
a plaintext `api_key.txt`. A compiler that can phone a cloud endpoint is both a **trust** problem and a
**heuristic** one — anyone who runs `strings` on it will be alarmed (B5).

---

## Part B — How to fix it for real (team side, ranked by impact)

### B1. Code-sign the binaries — the only reliable cure
Sign `altrc_v46_0.exe`, `altr_pkg.exe`, and the install scripts with Authenticode.
- **Azure Trusted Signing** (~US$10/month, Microsoft-run) or an **OV** certificate (~US$100–300/yr)
  clears "unknown publisher" as reputation builds; an **EV** certificate earns SmartScreen trust almost
  immediately but costs more and needs a hardware/HSM key.
- Always timestamp, so signatures outlive the certificate:
  ```powershell
  signtool sign /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 /a altrc_v46_0.exe
  signtool verify /pa altrc_v46_0.exe
  ```
- Reputation accrues **per signing identity**: keep the same certificate across releases.

### B2. Only emit the imports a program actually uses — *biggest thing you control*
Make the import directory demand-driven: track which built-ins a program references and import only
those DLLs/functions. A hello-world should import a few `kernel32` functions and **nothing else** — no
sockets, no WinHTTP, no `IsDebuggerPresent`. This alone will sharply cut false positives on normal
programs.

### B3. Write a real `TimeDateStamp` and a valid PE `CheckSum`
In the PE writer, set `TimeDateStamp` to the build time (or a fixed reproducible value) and compute the
optional-header `CheckSum` (the standard IMAGEHLP algorithm / `CheckSumMappedFile`). Removes two
packer-like signals for almost no work.

### B4. Make `burn` / `--harden` / anti-debug strictly opt-in
A program that doesn't use these should produce **RX-only** sections, **no** RWX, and **no** anti-debug
imports. Keep the scary-but-real behaviors for programs that explicitly request them.

### B5. Split out or disable the Gemini client; never store keys in plaintext
A systems compiler shouldn't embed a cloud-AI endpoint. Ship the AI assistant as a separate, clearly
named, **signed** tool, or ship it disabled and documented. Read any API key from an environment
variable, not a plaintext file beside the binary — your own `std_https_api.altr` already shows the
`GetEnvironmentVariableA` pattern.

### B6. Submit the false positive to Microsoft (the sanctioned channel)
Once signed, submit for analysis so Defender's cloud learns the files are clean:
- Developer portal: **https://www.microsoft.com/wdsi/filesubmission** → "Software developer" →
  "Incorrectly detected as malware".
- Attach Part A as the behavioral justification, the SHA-256 hashes, and a link to the signed release.
  Re-submit for each signed release until detections clear.

This is the correct way to get a legitimate file trusted: prove identity and ask Microsoft to review —
not teach users to bypass the scanner.

---

## Part C — For users, before you trust the download
1. **Verify the hash** against the value published with the release:
   ```powershell
   Get-FileHash .\ALTRON_v1_0_DevKit.zip -Algorithm SHA256
   ```
2. **Scan it** on https://www.virustotal.com. A few generic/heuristic hits on an unsigned compiler are
   common; **many** engines naming specific trojans is a stop sign — don't run it.
3. Because the compiler is **closed-source** (its source isn't in the DevKit), you are trusting the
   publisher. If you don't, build trust the normal way — wait for signed releases — rather than
   lowering your own defenses.

---

## Part D — Limits of this review (honesty)
- Analysis was done on **Linux via Wine** with PE inspection; **no real Windows Defender verdict was
  obtained**. Only Defender on real Windows 10/11 can tell you its actual decision.
- The binaries were **not modified or signed** — signing needs a certificate and identity only the
  ALTRON team holds.
- The `.exe` source is not in the DevKit, so the binaries' runtime behavior could not be fully
  verified; the guidance above assumes the project is what it claims to be.
