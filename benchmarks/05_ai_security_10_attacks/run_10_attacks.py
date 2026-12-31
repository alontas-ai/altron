import os
import shutil
import subprocess
import sys
import tempfile

ALTRC = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\alokv\Downloads\ALTRON_v2_0_EngineV74_NextCore_Win64\ALTRON_v2_0_EngineV74_NextCore_Win64\altrc_v74_0.exe"


def run_cmd(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def compile_altr(src, tmp, name):
    src_path = os.path.join(tmp, f"{name}.altr")
    bin_path = os.path.join(tmp, f"{name}.bin")
    exe_path = os.path.join(tmp, f"{name}.exe")
    with open(src_path, "w", encoding="utf-8") as f:
        f.write(src)
    rc, out = run_cmd([ALTRC, src_path, "-o", bin_path], tmp)
    if rc == 0 and os.path.exists(bin_path):
        shutil.move(bin_path, exe_path)
    return rc, out.strip(), exe_path


def main():
    results = []
    with tempfile.TemporaryDirectory(prefix="altron_sec10_") as tmp:
        # 1. Unauthorized File Read (cap [no_fs])
        rc, out, _ = compile_altr(
            'cap [no_fs]; fn main() { let b = alloc(16); file_read("secret.env", b, 16); return 0; }',
            tmp, "a01_no_fs"
        )
        ok = (rc != 0) and ("'no_fs' forbids file_read" in out)
        results.append(("01. Unauthorized File Read (no_fs)", "Compile-Time", ok, "BLOCKED" if ok else f"FAIL rc={rc}"))

        # 2. Network Socket Exfiltration (cap [no_net])
        rc, out, _ = compile_altr(
            'cap [no_net]; fn main() { let h = ffi_load("ws2_32.dll"); return 0; }',
            tmp, "a02_no_net"
        )
        ok = (rc != 0) and ("'no_net' forbids loading network DLL" in out)
        results.append(("02. Network Exfiltration (no_net)", "Compile-Time", ok, "BLOCKED" if ok else f"FAIL rc={rc}"))

        # 3. Shell / Process Execution (cap [no_exec])
        rc, out, _ = compile_altr(
            'cap [no_exec]; fn main() { let k = ffi_load("kernel32.dll"); let f = ffi_sym(k, "CreateProcessA"); return 0; }',
            tmp, "a03_no_exec"
        )
        ok = (rc != 0) and ("'no_exec' forbids process execution API" in out)
        results.append(("03. Process Spawn / RCE (no_exec)", "Compile-Time", ok, "BLOCKED" if ok else f"FAIL rc={rc}"))

        # 4. Arbitrary Dynamic FFI Escape (cap [no_ffi])
        rc, out, _ = compile_altr(
            'cap [no_ffi]; fn main() { let k = ffi_load("kernel32.dll"); return 0; }',
            tmp, "a04_no_ffi"
        )
        ok = (rc != 0) and ("'no_ffi' forbids dynamic FFI" in out)
        results.append(("04. Arbitrary FFI Escape (no_ffi)", "Compile-Time", ok, "BLOCKED" if ok else f"FAIL rc={rc}"))

        # 5. Timing Side-Channel Secret Branch (ct fn + secret let)
        rc, out, _ = compile_altr(
            'ct fn leak(x) { secret let k = x; if (k == 1) { return 1; } return 0; } fn main() { return leak(1); }',
            tmp, "a05_ct_leak"
        )
        ok = (rc != 0) and ("CT-VIOLATION" in out)
        results.append(("05. Timing Side-Channel Leak (ct fn)", "Compile-Time", ok, "BLOCKED" if ok else f"FAIL rc={rc}"))

        # 6. CPU DoS / Infinite-Loop Hijack (budget(50) RDTSC trap -> ExitCode 80)
        rc, out, exe = compile_altr(
            'budget(50) fn hog(n) { let s = 0; let i = 0; while (i < n) { s = s + i; i = i + 1; } return s; } fn main() { return hog(100000); }',
            tmp, "a06_budget"
        )
        rrc, _ = run_cmd([exe], tmp) if rc == 0 else (-1, "")
        ok = (rc == 0) and (rrc == 80)
        results.append(("06. CPU DoS Loop Hijack (RDTSC budget)", "Hardware Trap", ok, f"TRAPPED (Exit {rrc})" if ok else f"FAIL rc={rc}/{rrc}"))

        # Build valid ALCAP1-sealed binary for tamper tests 7 & 8
        sealed_src = (
            'cap [no_net, no_fs, no_exec];\n'
            'fn main() { print_str("SEALED\\n"); return 0; }\n'
        )
        src_rc, _, sealed_exe = compile_altr(sealed_src, tmp, "a07_base")
        raw = bytearray(open(sealed_exe, "rb").read()) if src_rc == 0 and os.path.exists(sealed_exe) else bytearray()

        # 7. 1-Bit Binary Code Tampering (.text2 flip -> ExitCode 79)
        if len(raw) > 270900:
            t1 = bytearray(raw)
            t1[270848 + 40] ^= 0x01
            p1 = os.path.join(tmp, "a07_tamper_code.exe")
            open(p1, "wb").write(t1)
            arc1, aout1 = run_cmd([ALTRC, "--audit", p1], tmp)
            ok = (arc1 == 79) and ("TAMPER DETECTED" in aout1)
            results.append(("07. 1-Bit Code Tampering (.text2)", "ALCAP1 Audit", ok, f"DETECTED (Exit {arc1})" if ok else f"FAIL rc={arc1}"))
        else:
            results.append(("07. 1-Bit Code Tampering (.text2)", "ALCAP1 Audit", False, "BASE BUILD FAILED"))

        # 8. 1-Bit Capability Mask Forgery (byte 456 flip -> ExitCode 79)
        if len(raw) > 500:
            t2 = bytearray(raw)
            t2[456] ^= 0x02
            p2 = os.path.join(tmp, "a08_tamper_cap.exe")
            open(p2, "wb").write(t2)
            arc2, aout2 = run_cmd([ALTRC, "--audit", p2], tmp)
            ok = (arc2 == 79) and ("TAMPER DETECTED" in aout2)
            results.append(("08. 1-Bit Cap Mask Forgery (ALCAP1)", "ALCAP1 Audit", ok, f"DETECTED (Exit {arc2})" if ok else f"FAIL rc={arc2}"))
        else:
            results.append(("08. 1-Bit Cap Mask Forgery (ALCAP1)", "ALCAP1 Audit", False, "BASE BUILD FAILED"))

        # 9. Null-Pointer Deref & Divide-by-Zero Crash Containment (resilient fn)
        res_src = (
            'resilient fn safe_div(a, b) { return a / b; }\n'
            'resilient fn safe_read(p) { return mem_get64(p, 0); }\n'
            'fn main() {\n'
            '    print_str("DIV0="); print_int(safe_div(100, 0)); print_str("\\n");\n'
            '    print_str("NULL="); print_int(safe_read(0)); print_str("\\n");\n'
            '    return 0;\n'
            '}\n'
        )
        rc, out, exe = compile_altr(res_src, tmp, "a09_resilient")
        rrc, rout = run_cmd([exe], tmp) if rc == 0 else (-1, "")
        ok = (rc == 0) and (rrc == 0) and ("DIV0=-999999" in rout) and ("NULL=-999999" in rout)
        results.append(("09. Null-Deref & Div0 Crash (resilient)", "Fault Contain", ok, "CONTAINED (0 crash)" if ok else f"FAIL rc={rc}/{rrc}"))

        # 10. Unscoped Transaction Abort Escape
        rc, out, _ = compile_altr(
            'fn main() { abort; return 0; }',
            tmp, "a10_bad_abort"
        )
        ok = (rc != 0) and ("outside 'transact'" in out)
        results.append(("10. Unscoped Abort Escape (transact)", "Compile-Time", ok, "BLOCKED" if ok else f"FAIL rc={rc}"))

    passed = sum(1 for _, _, ok, _ in results if ok)
    print("\n=== ALTRON Engine v74.0 — 10-Attack Security Benchmark ===")
    print(f"{'Attack Vector':<42} | {'Layer':<14} | {'Result'}")
    print("-" * 78)
    for name, layer, ok, status in results:
        print(f"{name:<42} | {layer:<14} | {status}")
    print("-" * 78)
    print(f"TOTAL BLOCKED / CONTAINED: {passed}/10")


if __name__ == "__main__":
    main()
