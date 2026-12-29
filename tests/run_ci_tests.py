#!/usr/bin/env python3
"""
ALTRON v1.0 (v46.0 Engine) Automated Cross-Platform CI & Edge-Case Test Suite
Runs natively on Windows 10/11 (direct .exe execution) AND Linux (with --runner <run_pe_v42> + native ELF64).
"""
import argparse
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import tempfile

IS_WIN = platform.system() == "Windows"
PASSED = 0
FAILED = 0


def check(name, cond, detail=""):
    global PASSED, FAILED
    if cond:
        PASSED += 1
    else:
        FAILED += 1
        print(f"  [FAIL] {name}: {detail}")


def run_pe(exe_path, args_list, cwd, runner=None):
    exe_abs = os.path.abspath(exe_path)
    if IS_WIN:
        cmd = [exe_abs] + args_list
    else:
        if not runner:
            raise RuntimeError("On Linux, pass --runner /path/to/run_pe_v42")
        cmdline = " ".join([os.path.basename(exe_abs)] + args_list)
        cmd = [runner, exe_abs, cmdline]
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=20)
    return res.returncode, res.stdout + res.stderr


def compile_and_run(altrc, src_code, cwd, runner, name="t.altr", extra_flags=None):
    src_path = os.path.join(cwd, name)
    with open(src_path, "w", encoding="utf-8") as f:
        f.write(src_code)
    flags = [name] + (extra_flags or [])
    crc, cout = run_pe(altrc, flags, cwd, runner)
    if crc != 0 or "COMPILE OK" not in cout:
        return crc, cout, -1, ""
    out_exe = os.path.splitext(src_path)[0] + ".exe"
    if extra_flags and "-o" in extra_flags:
        out_exe = os.path.join(cwd, extra_flags[extra_flags.index("-o") + 1])
    rrc, rout = run_pe(out_exe, [], cwd, runner)
    return crc, cout, rrc, rout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    ap.add_argument("--runner", default=None, help="Linux PE runner (run_pe_v42)")
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    altrc = os.path.join(root, "altrc_v46_0.exe")
    altr_pkg = os.path.join(root, "altr_pkg.exe")
    std_dir = os.path.join(root, "std")

    print(f"=== ALTRON v1.0 CI Suite ({platform.system()} {platform.machine()}) ===")
    check("altrc_exists", os.path.isfile(altrc), altrc)
    check("altr_pkg_exists", os.path.isfile(altr_pkg), altr_pkg)
    check("std_dir_exists", os.path.isdir(std_dir), std_dir)

    with tempfile.TemporaryDirectory(prefix="altron_ci_") as tmp:
        # 1. CLI --version & --help
        rc, out = run_pe(altrc, ["--version"], tmp, args.runner)
        check("cli_version_rc", rc == 0, f"rc={rc}")
        check("cli_version_str", "ALTRON v46.0" in out, out.strip())

        rc, out = run_pe(altrc, ["--help"], tmp, args.runner)
        check("cli_help_rc", rc == 0, f"rc={rc}")
        check("cli_help_flags", "-o <file>" in out and "-I <dir>" in out and "--target=linux" in out, out)

        # 2. Core integer, bitwise, control flow, recursion, switch
        core_src = """
// Core arithmetic, bitwise, recursion & control flow
/* Multi-line comment
   test */
fn fib(n) {
  if (n <= 1) { return n; }
  return fib(n - 1) + fib(n - 2);
}
fn main() {
  let a = (10 + 20) * 3 - 5;
  let b = ((255 & 15) << 4) | 5;
  let c = (1024 >> 3) ^ 12;
  let s = 0;
  for (let i = 1; i <= 10; i += 1) {
    if (i == 5) { continue; }
    if (i == 9) { break; }
    s += i;
  }
  let sw = 0;
  switch (3) {
    case 1: sw = 10; break;
    case 3: sw = 30; break;
    case 5: sw = 50; break;
  }
  let f10 = fib(10);
  print_str("A="); print_int(a);
  print_str("B="); print_int(b);
  print_str("C="); print_int(c);
  print_str("S="); print_int(s);
  print_str("SW="); print_int(sw);
  print_str("FIB10="); print_int(f10);
  return 0;
}
"""
        crc, cout, rrc, rout = compile_and_run(altrc, core_src, tmp, args.runner, "t_core.altr")
        check("core_compile", crc == 0 and "Errors=0" in cout, cout)
        kv = dict(line.strip().split("=", 1) for line in rout.splitlines() if "=" in line)
        check("core_arith", kv.get("A") == "85", rout)
        check("core_bit1", kv.get("B") == "245", rout)
        check("core_bit2", kv.get("C") == "140", rout)
        check("core_loop_cont_brk", kv.get("S") == "31", rout)  # 1+2+3+4+6+7+8 = 31
        check("core_switch", kv.get("SW") == "30", rout)
        check("core_fib10", kv.get("FIB10") == "55", rout)

        # 3. Native SSE2 f64 floats + comparisons + mixed i64/f64 + unary -
        f64_src = """
fn main() {
  let x = -3.5;
  let y = 2.0;
  let prod = x * y;
  let mix = 10 / 4.0 + 1;
  let cmp = (-5.5 < -2.1) + (-2.1 > -5.5) + (3.0 == 3) + (2.5 != 2.6) + (4.0 >= 4.0) + (1.5 <= 2);
  print_str("PROD="); print_f64(prod); print_str("\\n");
  print_str("MIX="); print_f64(mix); print_str("\\n");
  print_str("ABS="); print_f64(f64_abs(prod)); print_str("\\n");
  print_str("SQRT="); print_f64(f64_sqrt(9.0)); print_str("\\n");
  print_str("TOI="); print_int(to_i64(7.99));
  print_str("CMP="); print_int(cmp);
  return 0;
}
"""
        crc, cout, rrc, rout = compile_and_run(altrc, f64_src, tmp, args.runner, "t_f64.altr")
        check("f64_compile", crc == 0 and "Errors=0" in cout, cout)
        kv = dict(line.strip().split("=", 1) for line in rout.splitlines() if "=" in line)
        check("f64_prod", kv.get("PROD") == "-7.000000", rout)
        check("f64_mix", kv.get("MIX") == "3.500000", rout)
        check("f64_abs", kv.get("ABS") == "7.000000", rout)
        check("f64_sqrt", kv.get("SQRT") == "3.000000", rout)
        check("f64_toi", kv.get("TOI") == "7", rout)
        check("f64_cmp6", kv.get("CMP") == "6", rout)

        # 4. std_math.altr 25-case IEEE-754 accuracy via -I std_dir and -o custom path
        shutil.copy(os.path.join(root, "examples", "test_v40_std_math.altr"), os.path.join(tmp, "t_math.altr"))
        crc, cout = run_pe(altrc, ["t_math.altr", "-I", std_dir, "-o", "custom_math.exe"], tmp, args.runner)
        check("math_compile_I_o", crc == 0 and "Errors=0" in cout, cout)
        check("math_custom_o_exists", os.path.isfile(os.path.join(tmp, "custom_math.exe")), "missing custom_math.exe")
        rrc, rout = run_pe(os.path.join(tmp, "custom_math.exe"), [], tmp, args.runner)
        expected_math = {
            "SIN_0": math.sin(0.0), "SIN_PI6": math.sin(math.pi / 6.0), "SIN_PI2": math.sin(math.pi / 2.0),
            "SIN_10": math.sin(10.0), "COS_0": math.cos(0.0), "COS_PI3": math.cos(math.pi / 3.0),
            "COS_PI": math.cos(math.pi), "TAN_PI4": math.tan(math.pi / 4.0), "TAN_1": math.tan(1.0),
            "EXP_1": math.exp(1.0), "EXP_M2": math.exp(-2.0), "EXP_5": math.exp(5.0),
            "LN_E": math.log(math.e), "LN_10": math.log(10.0), "LN_025": math.log(0.25),
            "POW_2_10": math.pow(2.0, 10.0), "POW_9_05": math.pow(9.0, 0.5), "POW_M2_3": math.pow(-2.0, 3.0),
            "FLOOR_P": math.floor(3.7), "FLOOR_N": math.floor(-2.3), "CEIL_P": math.ceil(3.1),
            "CEIL_N": math.ceil(-2.3), "CLAMP_LO": 0.0, "CLAMP_HI": 10.0, "LERP": 12.5,
        }
        kv = dict(line.strip().split("=", 1) for line in rout.splitlines() if "=" in line)
        for k, exp in expected_math.items():
            got = float(kv.get(k, "nan"))
            check(f"ieee754_{k}", abs(got - exp) <= 1e-6, f"got={got} exp={exp}")

        # 5. Scoped structs + hex/ESC escapes
        shutil.copy(os.path.join(root, "examples", "test_v37_struct_hex.altr"), os.path.join(tmp, "t_st.altr"))
        crc, cout = run_pe(altrc, ["t_st.altr"], tmp, args.runner)
        check("struct_hex_compile", crc == 0 and "Errors=0" in cout, cout)
        rrc, rout = run_pe(os.path.join(tmp, "t_st.exe"), [], tmp, args.runner)
        check("struct_hex_pass", "HEX_STR=ALTRON" in rout and "P_X=15" in rout and "B_X=80" in rout and "ESC_BYTE0=27" in rout, rout)

        # 6. Namespaces + collision-free import-as + use aliases
        for fn in ["mod_alpha.altr", "mod_beta.altr", "test_v40_namespaces.altr"]:
            shutil.copy(os.path.join(root, "examples", fn), os.path.join(tmp, fn))
        crc, cout = run_pe(altrc, ["test_v40_namespaces.altr"], tmp, args.runner)
        check("ns_compile", crc == 0 and "Errors=0" in cout, cout)
        rrc, rout = run_pe(os.path.join(tmp, "test_v40_namespaces.exe"), [], tmp, args.runner)
        for token in ["ALPHA=20", "BETA=115", "VA_X=11", "VB_X=33", "TRIPLE=21", "TAG=77", "AREA=12.566371"]:
            check(f"ns_{token}", token in rout, rout)

        # 7. Linux ELF64 cross-compile + custom -o (and native execution on Linux!)
        shutil.copy(os.path.join(root, "examples", "test_v37_linux_elf.altr"), os.path.join(tmp, "t_elf.altr"))
        crc, cout = run_pe(altrc, ["t_elf.altr", "--target=linux", "-o", "ci_linux_bin"], tmp, args.runner)
        elf_path = os.path.join(tmp, "ci_linux_bin")
        check("elf64_compile", crc == 0 and "ELF64 OK" in cout and os.path.isfile(elf_path), cout)
        with open(elf_path, "rb") as ef:
            magic = ef.read(4)
        check("elf64_magic", magic == b"\x7fELF", repr(magic))
        if not IS_WIN and platform.machine() in ("x86_64", "AMD64"):
            os.chmod(elf_path, 0o755)
            eres = subprocess.run([elf_path], capture_output=True, text=True, timeout=10)
            check("elf64_native_exec_rc", eres.returncode == 42, f"rc={eres.returncode}")
            check("elf64_native_exec_out", "LINUX ELF64 PASS" in eres.stdout, eres.stdout)

        # 8. Negative / Fuzz / Diagnostics tests (MUST report Errors > 0 and never crash!)
        neg_cases = [
            ("neg_unknown_field", "struct S { a }\nfn main() { let s: S = alloc(8); let x = s.nope; return 0; }\n", "Unknown struct field"),
            ("neg_dup_field", "struct S { a, a }\nfn main() { return 0; }\n", "Duplicate field"),
            ("neg_undef_fn", "fn main() { does_not_exist(1); return 0; }\n", "Undefined function"),
            ("neg_arg_mismatch", "fn f(a, b) { return a + b; }\nfn main() { return f(1); }\n", "argument count mismatch"),
            ("neg_dup_fn", "fn f() { return 1; }\nfn f() { return 2; }\nfn main() { return 0; }\n", "Duplicate function"),
            ("neg_unclosed_brace", "fn main() { let x = 1;\n", "expected '}'"),
            ("neg_missing_semi", "fn main() { let x = 1 let y = 2; return 0; }\n", "expected ';'"),
        ]
        for nname, nsrc, expected_msg in neg_cases:
            p = os.path.join(tmp, nname + ".altr")
            with open(p, "w", encoding="utf-8") as f:
                f.write(nsrc)
            crc, cout = run_pe(altrc, [nname + ".altr"], tmp, args.runner)
            check(f"{nname}_fails_cleanly", "COMPILE FAILED" in cout and expected_msg in cout, cout.strip())

        # 9. altr_pkg.exe end-to-end tests
        pkg_dir = os.path.join(tmp, "pkg_proj")
        os.makedirs(pkg_dir)
        shutil.copytree(std_dir, os.path.join(pkg_dir, "std"))
        rc, out = run_pe(altr_pkg, ["--version"], pkg_dir, args.runner)
        check("pkg_version", rc == 0 and "altr_pkg v1.0" in out, out)
        rc, out = run_pe(altr_pkg, ["init", "ci_app"], pkg_dir, args.runner)
        check("pkg_init", rc == 0 and "INIT OK" in out and os.path.isfile(os.path.join(pkg_dir, "altr.toml")), out)
        rc, out = run_pe(altr_pkg, ["info"], pkg_dir, args.runner)
        check("pkg_info", rc == 0 and "Project=ci_app" in out and "BuildCmd:" in out, out)
        rc, out = run_pe(altr_pkg, ["build", "--dry-run"], pkg_dir, args.runner)
        check("pkg_build_dry", rc == 0 and "DRY-RUN OK" in out, out)
        rc, out = run_pe(altr_pkg, ["test", "--dry-run"], pkg_dir, args.runner)
        check("pkg_test_dry", rc == 0 and "DRY-RUN OK" in out, out)
        if IS_WIN:
            shutil.copy(altrc, os.path.join(pkg_dir, "altrc_v46_0.exe"))
            rc, out = run_pe(altr_pkg, ["build"], pkg_dir, args.runner)
            check("pkg_win_live_build", rc == 0 and "BUILD OK" in out, out)
            rc, out = run_pe(altr_pkg, ["run"], pkg_dir, args.runner)
            check("pkg_win_live_run", rc == 0 and "sin(pi/2) = 1.000000" in out, out)
            rc, out = run_pe(altr_pkg, ["test"], pkg_dir, args.runner)
            check("pkg_win_live_test", rc == 0 and "TEST PASS" in out, out)
            rc, out = run_pe(altr_pkg, ["clean"], pkg_dir, args.runner)
            check("pkg_win_live_clean", rc == 0 and "CLEAN OK" in out, out)

        # 9b. Safe Memory & Containers (std_arena + std_vec + std_map)
        shutil.copy(os.path.join(root, "examples", "test_v41_containers.altr"), os.path.join(tmp, "t_cont.altr"))
        crc, cout = run_pe(altrc, ["t_cont.altr", "-I", std_dir, "-o", "t_cont_out.exe"], tmp, args.runner)
        check("containers_compile", crc == 0 and "Errors=0" in cout, cout)
        rrc, rout = run_pe(os.path.join(tmp, "t_cont_out.exe"), [], tmp, args.runner)
        kv = dict(line.strip().split("=", 1) for line in rout.splitlines() if "=" in line)
        expected_c = {
            "ARENA_USED": "304", "ARENA_OOM": "0", "ARENA_REUSE": "1",
            "VEC_LEN": "1000", "VEC_CAP": "1024", "VEC_SUM": "500500", "VEC_POP": "1000", "VEC_OOB": "0",
            "MAP_LEN": "201", "MAP_CAP": "512", "MAP_K70": "9999", "MAP_K14": "-1", "MAP_K1393": "19901", "MAP_STR": "41",
        }
        for ck, cv in expected_c.items():
            check(f"cont_{ck}", kv.get(ck) == cv, f"got={kv.get(ck)} exp={cv}")

        # 10. VS Code extension JSON integrity
        for jf in [
            "vscode-altron/package.json",
            "vscode-altron/language-configuration.json",
            "vscode-altron/syntaxes/altron.tmLanguage.json",
            "vscode-altron/snippets/altron.json",
        ]:
            fp = os.path.join(root, jf)
            try:
                with open(fp, "r", encoding="utf-8") as f:
                    json.load(f)
                check(f"json_{os.path.basename(jf)}", True)
            except Exception as e:
                check(f"json_{os.path.basename(jf)}", False, str(e))


        # 11. 1 MB .text2 Code Capacity (>300 KB) & >32 KB String Pool Stress Test
        big_lines = []
        big_exp = 0
        for k in range(850):
            big_lines.append(
                f"fn bf_{k}(x) {{ let a = x + {k+1}; let b = a * 3 + {k*7+5}; "
                f"let c = (b ^ {k*13+11}) + (a << 2); let d = c - (b >> 1) + {k*17+19}; "
                f"let e = d + a + b + c; if (e > 0) {{ e = e + {k+3}; }} else {{ e = e - 1; }} "
                f"let f = (e * 5 + {k+7}) ^ (d * 3 + {k+11}); return ((f + c - a * 2 + {k*23+29}) & 65535); }}"
            )
            a = k + (k + 1)
            bv = a * 3 + (k * 7 + 5)
            c = (bv ^ (k * 13 + 11)) + (a << 2)
            d = c - (bv >> 1) + (k * 17 + 19)
            e = d + a + bv + c
            e = e + (k + 3) if e > 0 else e - 1
            fv = (e * 5 + (k + 7)) ^ (d * 3 + (k + 11))
            big_exp += ((fv + c - a * 2 + (k * 23 + 29)) & 65535)
        big_lines.append("fn big_strs() { let t = 0;")
        big_str_exp = 0
        for s in range(360):
            pl = f"CI_1MB_STR_{s:04d}_" + ("Z" * 80)
            big_lines.append(f't = t + str_len("{pl}");')
            big_str_exp += len(pl)
        big_lines.append("return t; }")
        big_lines.append("fn main() { let acc = 0;")
        for k in range(850):
            big_lines.append(f"acc = acc + bf_{k}({k});")
        big_lines.append('print_str("ACC="); print_int(acc); print_str(" STR="); print_int(big_strs()); print_str("\n"); return 0; }')
        crc, cout, rrc, rout = compile_and_run(altrc, "\n".join(big_lines) + "\n", tmp, args.runner, "t11_1mb_stress.altr")
        check("pe1mb_compile_ok", crc == 0 and "Errors=0" in cout, cout.strip())
        check("pe1mb_run_ok", rrc == 0, rout.strip())
        check("pe1mb_code_checksum", f"ACC={big_exp}" in rout, rout.strip())
        check("pe1mb_str_pool_36kb", f"STR={big_str_exp}" in rout, rout.strip())
        big_exe = os.path.join(tmp, "t11_1mb_stress.exe")
        if os.path.exists(big_exe):
            raw_big = open(big_exe, "rb").read()
            code_span = max((i for i, b in enumerate(raw_big[270848:270848+983040]) if b != 0), default=0) + 1
            check("pe1mb_exceeds_300kb", code_span > 300000, f"code_span={code_span} B")


        # 12. burn fn (Self-Erasing Stack + RAM Wipe + ExitCode 78 Re-Entry Trap)
        burn_ok_src = """
namespace vault {
    burn fn unlock_key(seed) {
        let a = (seed ^ 23130) + 1337;
        let b = a * 3 - 777;
        if (seed == 42) { return b; }
        return a;
    }
}
burn fn one_shot(x) { return (x * 17 + 999) ^ 4660; }
fn main() {
    print_str("K="); print_int(vault::unlock_key(42));
    print_str(" T="); print_int(one_shot(100)); print_str("\n");
    return 0;
}
"""
        crc, cout, rrc, rout = compile_and_run(altrc, burn_ok_src, tmp, args.runner, "t12_burn_ok.altr")
        check("burn_ok_compile", crc == 0 and "[ALTRON v46.0 BURN OK] BurnFns=2" in cout, cout.strip())
        check("burn_ok_run", rrc == 0 and "K=72690" in rout and "T=6335" in rout, rout.strip())
        import struct as _st
        ch_burn = _st.unpack_from("<I", open(os.path.join(tmp, "t12_burn_ok.exe"), "rb").read(), 444)[0]
        ch_norm = _st.unpack_from("<I", open(altrc, "rb").read(), 444)[0]
        check("burn_pe_rwx_upgrade", ch_burn == 0xE0000020, hex(ch_burn))
        check("normal_pe_rx_wx", ch_norm == 0x60000020, hex(ch_norm))

        burn_re_src = """
burn fn ephemeral_auth(pin) { return (pin * 31337) ^ 65535; }
fn main() {
    let a = ephemeral_auth(1234);
    print_str("FIRST="); print_int(a); print_str("\n");
    let b = ephemeral_auth(1234);
    print_str("NEVER="); print_int(b); print_str("\n");
    return 0;
}
"""
        crc2, cout2, rrc2, rout2 = compile_and_run(altrc, burn_re_src, tmp, args.runner, "t12_burn_re.altr")
        check("burn_reentry_compile", crc2 == 0 and "Errors=0" in cout2, cout2.strip())
        check("burn_reentry_first_ok", "FIRST=38728157" in rout2 and "NEVER=" not in rout2, rout2.strip())
        check("burn_reentry_exit78", rrc2 == 78, f"got_rc={rrc2}")


        # 13. Compile-Time Capability Contracts (cap [...]) + --audit 128-bit ALCAP1 Seal
        cap_ok_src = """
cap [no_net, no_fs, no_exec];
burn fn secret_op(x) { return (x * 73 + 19) ^ 4095; }
fn main() { print_str("V="); print_int(secret_op(100)); print_str("\n"); return 0; }
"""
        crc, cout, rrc, rout = compile_and_run(altrc, cap_ok_src, tmp, args.runner, "t13_cap_ok.altr")
        check("cap_ok_compile", crc == 0 and "[ALTRON v46.0 CAP SEAL] ALCAP1 | Mask=7" in cout, cout.strip())
        check("cap_ok_run", rrc == 0 and "V=4968" in rout, rout.strip())

        sealed_exe = os.path.join(tmp, "t13_cap_ok.exe")
        arc, aout = run_pe(altrc, ["--audit", sealed_exe], tmp, args.runner)
        check("cap_audit_valid_rc", arc == 0, f"rc={arc} out={aout.strip()}")
        check("cap_audit_valid_flags", "Seal=ALCAP1 VERIFIED" in aout and "no_fs=ON | no_net=ON | no_exec=ON | no_ffi=OFF" in aout, aout.strip())

        # 1-bit tamper in .text2 code -> ExitCode 79
        raw_s = bytearray(open(sealed_exe, "rb").read())
        t_code = bytearray(raw_s); t_code[270848 + 40] ^= 0x01
        tc_path = os.path.join(tmp, "t13_tamper_code.exe")
        open(tc_path, "wb").write(t_code)
        trc1, tout1 = run_pe(altrc, ["--audit", tc_path], tmp, args.runner)
        check("cap_audit_tamper_code_79", trc1 == 79 and "TAMPER DETECTED" in tout1, f"rc={trc1} out={tout1.strip()}")

        # 1-bit tamper in cap_mask -> ExitCode 79
        t_cap = bytearray(raw_s); t_cap[456] ^= 0x02
        tp_path = os.path.join(tmp, "t13_tamper_cap.exe")
        open(tp_path, "wb").write(t_cap)
        trc2, tout2 = run_pe(altrc, ["--audit", tp_path], tmp, args.runner)
        check("cap_audit_tamper_cap_79", trc2 == 79 and "TAMPER DETECTED" in tout2, f"rc={trc2} out={tout2.strip()}")

        # Compile-time capability violations must fail compilation
        for cname, csrc, cmsg in [
            ("cap_viol_no_fs", 'cap [no_fs]; fn main() { let b = alloc(16); file_read("a", b, 16); return 0; }', "'no_fs' forbids file_read"),
            ("cap_viol_no_net", 'cap [no_net]; fn main() { let h = ffi_load("ws2_32.dll"); return 0; }', "'no_net' forbids loading network DLL"),
            ("cap_viol_no_exec", 'cap [no_exec]; fn main() { let k = ffi_load("kernel32.dll"); let f = ffi_sym(k, "CreateProcessA"); return 0; }', "'no_exec' forbids process execution API"),
            ("cap_viol_no_ffi", 'cap [no_ffi]; fn main() { let k = ffi_load("kernel32.dll"); return 0; }', "'no_ffi' forbids dynamic FFI"),
        ]:
            vc_rc, vc_out, _, _ = compile_and_run(altrc, csrc, tmp, args.runner, f"{cname}.altr")
            check(cname, vc_rc != 0 and cmsg in vc_out, vc_out.strip())


        # 14. Language-Level transact (arena) { ... abort; } on_abort { ... } O(1) Rollback
        tx_src = """
import "std_arena.altr";
fn main() {
    let a = arena::create(4096);
    let commit_oa = 0;
    let aborted = 0;
    transact (a) {
        let p0 = arena::alloc_bytes(a, 64);
        let p1 = arena::alloc_bytes(a, 128);
        mem_set64(p0, 0, 123456);
    } on_abort { commit_oa = 1; }
    let u1 = arena::used(a);
    let c1 = arena::count(a);

    let saved_p = 0;
    transact (a) {
        let tmp = arena::alloc_bytes(a, 256);
        saved_p = tmp;
        mem_set64(tmp, 0, 987654321);
        mem_set64(tmp, 1, 555555555);
        abort;
    } on_abort { aborted = 1; }
    let u2 = arena::used(a);
    let c2 = arena::count(a);
    let w0 = mem_get64(saved_p, 0);
    let w1 = mem_get64(saved_p, 1);
    let reused = 0;
    if (arena::alloc_bytes(a, 64) == saved_p) { reused = 1; }

    let in_ab = 0;
    let out_ab = 0;
    transact (a) {
        arena::alloc_bytes(a, 64);
        transact (a) {
            arena::alloc_bytes(a, 512);
            abort;
        } on_abort { in_ab = 1; }
    } on_abort { out_ab = 1; }
    let u3 = arena::used(a);
    let c3 = arena::count(a);

    print_str("TX_COA="); print_int(commit_oa);
    print_str("TX_U1="); print_int(u1);
    print_str("TX_C1="); print_int(c1);
    print_str("TX_AB="); print_int(aborted);
    print_str("TX_U2="); print_int(u2);
    print_str("TX_C2="); print_int(c2);
    print_str("TX_W0="); print_int(w0);
    print_str("TX_W1="); print_int(w1);
    print_str("TX_REUSE="); print_int(reused);
    print_str("TX_INAB="); print_int(in_ab);
    print_str("TX_OUTAB="); print_int(out_ab);
    print_str("TX_U3="); print_int(u3);
    print_str("TX_C3="); print_int(c3);
    arena::destroy(a);
    return 0;
}
"""
        crc, cout, rrc, rout = compile_and_run(altrc, tx_src, tmp, args.runner, "t14_transact.altr", extra_flags=["-I", std_dir])
        check("tx_compile_ok", crc == 0 and "[ALTRON v46.0 TRANSACT OK] Blocks=4" in cout, cout.strip())
        check("tx_run_ok", rrc == 0, rout.strip())
        tx_kv = {}
        for ln in rout.replace("\r", "").splitlines():
            if "=" in ln:
                k, v = ln.split("=", 1)
                tx_kv[k.strip()] = v.strip()
        for tk, tv in [
            ("TX_COA", "0"), ("TX_U1", "192"), ("TX_C1", "2"),
            ("TX_AB", "1"), ("TX_U2", "192"), ("TX_C2", "2"),
            ("TX_W0", "0"), ("TX_W1", "0"), ("TX_REUSE", "1"),
            ("TX_INAB", "1"), ("TX_OUTAB", "0"), ("TX_U3", "320"), ("TX_C3", "4"),
        ]:
            check(f"tx_{tk}", tx_kv.get(tk) == tv, f"got={tx_kv.get(tk)} exp={tv}")

        bad_ab_rc, bad_ab_out, _, _ = compile_and_run(altrc, "fn main() { abort; return 0; }", tmp, args.runner, "t14_bad_abort.altr")
        check("tx_abort_outside_err", bad_ab_rc != 0 and "outside 'transact'" in bad_ab_out, bad_ab_out.strip())


        # === Suite 15: ALTRON v46.0 All 7 Core Inventions ===
        print("\n--- Suite 15: ALTRON v46.0 7 Core Inventions ---")
        # 15a: ct fn + secret let + ct_select + budget(N) fn + resilient fn + embed_model + cap [no_net, no_fs, no_exec]
        model_path = os.path.join(tmp, "tiny_ci.l158")
        with open(model_path, "wb") as mf:
            mf.write(bytes([76, 49, 53, 56, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 128]))

        inv_src = f"""
cap [no_net, no_fs, no_exec];
embed_model "{model_path}" as ci_brain;

ct fn secret_pick(a, b, flag) {{
    secret let k = a;
    let res = ct_select(flag, k, b);
    return res;
}}

budget(cycles=5000000) fn fast_sum(n) {{
    let s = 0;
    let i = 1;
    while (i <= n) {{ s = s + i; i = i + 1; }}
    return s;
}}

resilient fn safe_div(a, b) {{ return a / b; }}
resilient fn safe_read(p) {{ return mem_get64(p, 0); }}

fn main() {{
    print_str("CT1="); print_int(secret_pick(777, 111, 1));
    print_str("CT0="); print_int(secret_pick(777, 111, 0));
    print_str("BUD="); print_int(fast_sum(100));
    print_str("R_OK="); print_int(safe_div(100, 4));
    print_str("R_DIV0="); print_int(safe_div(100, 0));
    print_str("R_NULL="); print_int(safe_read(0));
    print_str("EM_LEN="); print_int(ci_brain_len);
    print_str("EM_B0="); print_int(mem_get8(ci_brain, 0));
    print_str("EM_B15="); print_int(mem_get8(ci_brain, 15));
    return 0;
}}
"""
        crc, cout, rrc, rout = compile_and_run(altrc, inv_src, tmp, args.runner, "t15_inv.altr")
        check("v46_inv_compile_ok", crc == 0 and "[ALTRON v46.0 CORE INVENTIONS]" in cout and "ALCAP1 | Mask=7" in cout, cout.strip())
        check("v46_inv_run_ok", rrc == 0, rout.strip())
        kv = {}
        for ln in rout.replace("\r", "").splitlines():
            if "=" in ln:
                k, v = ln.split("=", 1)
                kv[k.strip()] = v.strip()
        for k, v in [("CT1", "777"), ("CT0", "111"), ("BUD", "5050"), ("R_OK", "25"), ("R_DIV0", "-999999"), ("R_NULL", "-999999"), ("EM_LEN", "16"), ("EM_B0", "76"), ("EM_B15", "128")]:
            check(f"v46_inv_{k}", kv.get(k) == v, f"got={kv.get(k)} exp={v}")

        inv_exe = os.path.join(tmp, "t15_inv.exe")
        arc, aout = run_pe(altrc, ["--audit", inv_exe], tmp, args.runner)
        check("v46_embed_audit_ok", arc == 0 and "Seal=ALCAP1 VERIFIED" in aout and "no_net=ON" in aout and "no_fs=ON" in aout, aout.strip())

        # 15b: CT-VIOLATION compile-time block on secret branch
        bad_ct = "ct fn leak(x) { secret let k = x; if (k == 1) { return 1; } return 0; } fn main() { return leak(1); }"
        bcrc, bcout, _, _ = compile_and_run(altrc, bad_ct, tmp, args.runner, "t15_bad_ct.altr")
        check("v46_ct_violation_blocked", bcrc != 0 and "CT-VIOLATION" in bcout, bcout.strip())

        # 15c: RDTSC budget(50) overrun -> ExitCode=80
        bad_bud = "budget(50) fn hog(n) { let s = 0; let i = 0; while (i < n) { s = s + i; i = i + 1; } return s; } fn main() { return hog(100000); }"
        brc, bcout2, brrc, _ = compile_and_run(altrc, bad_bud, tmp, args.runner, "t15_bad_bud.altr")
        check("v46_budget_trap_80", brc == 0 and brrc == 80, f"crc={brc} rrc={brrc}")

        # 15d: --morph 1337 vs --morph 9999
        m1_exe = os.path.join(tmp, "t15_m1337.exe")
        m2_exe = os.path.join(tmp, "t15_m9999.exe")
        inv_path = os.path.join(tmp, "t15_inv.altr")
        mc1, mo1 = run_pe(altrc, ["--morph", "1337", inv_path, "-o", m1_exe], tmp, args.runner)
        mc2, mo2 = run_pe(altrc, ["--morph", "9999", inv_path, "-o", m2_exe], tmp, args.runner)
        import hashlib
        h1 = hashlib.sha256(open(m1_exe, "rb").read()).hexdigest() if os.path.exists(m1_exe) else ""
        h2 = hashlib.sha256(open(m2_exe, "rb").read()).hexdigest() if os.path.exists(m2_exe) else ""
        r1c, r1o = run_pe(m1_exe, [], tmp, args.runner)
        r2c, r2o = run_pe(m2_exe, [], tmp, args.runner)
        am1c, am1o = run_pe(altrc, ["--audit", m1_exe], tmp, args.runner)
        check("v46_morph_distinct_sha", mc1 == 0 and mc2 == 0 and h1 != "" and h1 != h2, f"h1={h1[:12]} h2={h2[:12]}")
        check("v46_morph_same_behavior", r1c == 0 and r2c == 0 and r1o == r2o, "output mismatch")
        check("v46_morph_audit_pass", am1c == 0 and "Seal=ALCAP1 VERIFIED" in am1o, am1o.strip())

        # 15e: std_trace.altr + --replay
        cap_path = os.path.join(tmp, "t15_flight.cap")
        tr_src = f"""
import "std_trace.altr";
fn main() {{
    let t = trace::create(16);
    trace::log(t, 101, 42);
    trace::log(t, 202, 9999);
    trace::save(t, "{cap_path}");
    return 0;
}}
"""
        tcrc, tcout, trrc, _ = compile_and_run(altrc, tr_src, tmp, args.runner, "t15_trace.altr", extra_flags=["-I", std_dir])
        repc, repo = run_pe(altrc, ["--replay", cap_path], tmp, args.runner)
        check("v46_trace_replay_ok", tcrc == 0 and trrc == 0 and repc == 0 and "Capsule=ALTRC1 | Events=2" in repo and "tag=202" in repo and "val=9999" in repo, repo.strip())

        # 15f: --hotpatch + --audit
        hp_orig_src = "fn calc(x) { return x + 10; } fn main() { print_str(\"CALC=\"); print_int(calc(42)); return 0; }"
        hp_patch_src = "fn calc(x) { return x * 10; }"
        hp_patch_path = os.path.join(tmp, "t15_hp_patch.altr")
        with open(hp_patch_path, "w") as pf:
            pf.write(hp_patch_src)
        hcrc, _, hrrc, hrout = compile_and_run(altrc, hp_orig_src, tmp, args.runner, "t15_hp_orig.altr")
        hp_orig_exe = os.path.join(tmp, "t15_hp_orig.exe")
        hp_out_exe = os.path.join(tmp, "t15_hp_patched.exe")
        hpc, hpo = run_pe(altrc, ["--hotpatch", hp_orig_exe, "calc", hp_patch_path, "-o", hp_out_exe], tmp, args.runner)
        hpr2, hpo2 = run_pe(hp_out_exe, [], tmp, args.runner)
        hpa, hpao = run_pe(altrc, ["--audit", hp_out_exe], tmp, args.runner)
        check("v46_hotpatch_orig_52", hcrc == 0 and hrrc == 0 and "CALC=52" in hrout, hrout.strip())
        check("v46_hotpatch_apply_420", hpc == 0 and "HOTPATCH OK" in hpo and hpr2 == 0 and "CALC=420" in hpo2, f"hp={hpo.strip()} run={hpo2.strip()}")
        check("v46_hotpatch_audit_pass", hpa == 0 and "Seal=ALCAP1 VERIFIED" in hpao, hpao.strip())


        # 15g: Strict Win64 PE64 Loader Section Contiguity check
        import struct
        pe_d = open(altrc, "rb").read()
        e_lfa = struct.unpack_from("<I", pe_d, 0x3c)[0]
        _, nsec, _, _, _, optsz, _ = struct.unpack_from("<HHIIIHH", pe_d, e_lfa+4)
        opt = e_lfa + 24
        sa, fa = struct.unpack_from("<II", pe_d, opt+32)
        szimg = struct.unpack_from("<I", pe_d, opt+56)[0]
        prev = sa
        pe_ok = True
        for si in range(nsec):
            vsz, va, rsz, rptr = struct.unpack_from("<IIII", pe_d, opt + optsz + si*40 + 8)
            if va != prev or rptr % fa != 0 or rsz % fa != 0:
                pe_ok = False
            prev = va + ((vsz + sa - 1) & ~(sa - 1))
        check("v46_pe64_contiguous", pe_ok and prev == szimg, f"prev=0x{prev:x} szimg=0x{szimg:x}")

    total = PASSED + FAILED
    print(f"\n=== CI RESULT: {PASSED}/{total} ASSERTIONS PASSED ({FAILED} failed) ===")
    sys.exit(0 if FAILED == 0 else 1)


if __name__ == "__main__":
    main()
