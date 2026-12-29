#!/usr/bin/env python3
"""
ALTRON std/ regression suite.
  1. Every std_*.altr module must compile when imported on its own.
  2. Every example must compile from inside examples/ (exactly what `altr run` does).
  3. Library behaviour is checked against known answers.
Windows: python tests/run_std_tests.py        Linux: add --runner <pe runner>
"""
import argparse
import base64
import glob
import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tempfile

IS_WIN = platform.system() == "Windows"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUNNER = None
RESULTS = [0, 0]


def check(name, ok, detail=""):
    RESULTS[0 if ok else 1] += 1
    if not ok:
        print(f"  [FAIL] {name}: {detail}")


def run(exe, args, cwd):
    exe = os.path.abspath(exe)
    cmd = [exe] + args if IS_WIN else [RUNNER, exe, " ".join([os.path.basename(exe)] + args)]
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=30)
    except subprocess.TimeoutExpired:
        return -1, "TIMEOUT (hung)"
    return r.returncode, (r.stdout + r.stderr).decode("latin-1").replace("\r", "")


def build(altrc, src_name, cwd, std, extra=()):
    out = os.path.splitext(src_name)[0] + ".exe"
    _, log = run(altrc, [src_name, *extra, "-I", std, "-o", out], cwd)
    ok = "COMPILE OK" in log and os.path.isfile(os.path.join(cwd, out))
    return ok, out, " ".join(log.split())[:300]


# (name, imports, body of main, expected {key: value}); V(key, int) and S(key, str) print a result
HELPERS = '''
fn V(k, v) { print_str(k); print_str("="); print_int(v); print_str("\\n"); return 0; }
fn S(k, v) { print_str(k); print_str("="); print_str(v); print_str("\\n"); return 0; }
fn hexdump(k, p, n) {
    let h = "0123456789abcdef"; let o = alloc(n * 2 + 1);
    for (let i = 0; i < n; i += 1) {
        let c = mem_get8(p, i) & 255;
        mem_set8(o, i * 2, mem_get8(h, c >> 4)); mem_set8(o, i * 2 + 1, mem_get8(h, c & 15));
    }
    mem_set8(o, n * 2, 0);
    return S(k, o);
}
fn near(a: f64, b: f64) -> int { if (f64_abs(a - b) < 0.000001) { return 1; } return 0; }
'''

CASES = [
    ("map_tombstones", ["map"], '''
    let m = map::new(16);
    for (let i = 0; i < 2000; i += 1) { map::set(m, i, i * 3); if (i >= 5) { map::del(m, i - 5); } }
    V("LEN", map::len(m)); V("LAST", map::get(m, 1999, -1)); V("GONE", map::has(m, 1000));
    V("CAP_OK", map::cap(m) <= 64);
    V("UPD", map::set(m, 1999, 7)); V("VAL", map::get(m, 1999, -1)); V("LEN2", map::len(m));
    ''', {"LEN": 5, "LAST": 5997, "GONE": 0, "CAP_OK": 1, "UPD": 0, "VAL": 7, "LEN2": 5}),
    ("arena_negative", ["arena"], '''
    let a = arena::create(64); arena::alloc_bytes(a, 16);
    V("NEG", arena::alloc_bytes(a, -8)); V("USED", arena::used(a));
    arena::destroy(a); V("CNT", arena::count(a));
    ''', {"NEG": 0, "USED": 16, "CNT": 0}),
    ("json", ["json"], r'''
    let js = "{\"a\":\"id\",\"id\":7,\"neg\" : -12,\"t\":\"x\\\"y\\n\\u00e9\",\"idx\":3}";
    let b = alloc(256);
    V("ID", json_get_int(js, "id")); V("NEG", json_get_int(js, "neg")); V("MISS", json_get_int(js, "zz"));
    V("TLEN", json_get_str(js, "t", b, 64)); hexdump("T", b, 6);
    json_build_kv(b, "k", "a\"b\\c"); S("KV", b);
    let c = alloc(64); json_get_str(b, "k", c, 64); S("RT", c);
    ''', {"ID": 7, "NEG": -12, "MISS": -1, "TLEN": 6, "T": "7822790ac3a9",
          "KV": '{"k":"a\\"b\\\\c"}', "RT": 'a"b\\c'}),
    ("csv", ["csv"], r'''
    let l = "a,\"x \"\"q\"\", y\",z"; let b = alloc(64);
    V("N", csv_count_fields(l, str_len(l))); csv_get_field(l, str_len(l), 1, b); S("F1", b);
    csv_get_field(l, str_len(l), 2, b); S("F2", b);
    ''', {"N": 3, "F1": 'x "q", y', "F2": "z"}),
    ("base64", ["base64"], '''
    let b = alloc(64); let c = alloc(64);
    altr_b64_encode("ALTRON!", 7, b); S("ENC", b);
    V("DN", altr_b64_decode(b, str_len(b), c)); S("DEC", c);
    V("BAD1", altr_b64_decode("A*BC", 4, c)); V("BAD2", altr_b64_decode("ABC", 3, c)); V("BAD3", altr_b64_decode("AB=C", 4, c));
    ''', {"ENC": base64.b64encode(b"ALTRON!").decode(), "DN": 7, "DEC": "ALTRON!", "BAD1": -1, "BAD2": -1, "BAD3": -1}),
    ("rand", ["rand"], '''
    let r = rng_init(1); V("N1", rng_next(r)); V("N2", rng_next(r)); let bad = 0;
    for (let i = 0; i < 20000; i += 1) { let x = rng_range(r, 10); if (x < 0 || x > 9) { bad += 1; } }
    V("BAD", bad);
    ''', "RNG"),
    ("fmt", ["fmt"], '''
    S("KV", fmt_kv(" a ", " b ")); S("KVI", fmt_kv_int("n", -42)); S("LOG", fmt_log("warn", "hi")); S("AGAIN", fmt_kv("a", "b"));
    ''', {"KV": "a=b", "KVI": "n=-42", "LOG": "[WARN] hi", "AGAIN": "a=b"}),
    ("http", ["http"], '''
    V("EXACT", http_is_route("GET /api HTTP/1.1", "GET /api")); V("QUERY", http_is_route("GET /api?x=1 HTTP/1.1", "GET /api"));
    V("PREFIX", http_is_route("GET /apiary HTTP/1.1", "GET /api"));
    let r = http_json_response(404, "{}"); V("S404", str_find(r, "404 Not Found") > 0); V("CL", str_find(r, "Content-Length: 2") > 0);
    V("S418", str_find(http_status_line(418), "200"));
    ''', {"EXACT": 1, "QUERY": 1, "PREFIX": 0, "S404": 1, "CL": 1, "S418": -1}),
    ("math", ["math"], '''
    V("P32", math::pow(3.0, 2.0) == 9.0); V("PNEG", near(math::pow(-2.0, 3.0), -8.0)); V("PINV", near(math::pow(2.0, -2.0), 0.25));
    V("PHALF", near(math::pow(2.0, 0.5), 1.41421356)); let inf = math::pow(0.0, -1.0);
    V("INF", inf > 1000000.0); V("LNINF", math::ln(inf) == inf); V("LN0", math::ln(0.0) < -1000000.0);
    V("EXPBIG", math::exp(100000000000.0) == inf); V("EXPSMALL", math::exp(-100000000000.0) == 0.0);
    V("FLOORBIG", math::floor(inf) == inf); V("FLOORN", near(math::floor(-2.5), -3.0));
    ''', dict.fromkeys("P32 PNEG PINV PHALF INF LNINF LN0 EXPBIG EXPSMALL FLOORBIG FLOORN".split(), 1)),
    ("fs", ["fs"], '''
    file_write("empty.txt", "", 0); fs_write_text("f.txt", "hello");
    V("E_EX", fs_exists("empty.txt")); V("E_SZ", fs_file_size("empty.txt")); V("NO", fs_exists("none.txt")); V("NO_SZ", fs_file_size("none.txt"));
    V("CP", fs_copy_file("f.txt", "g.txt")); V("G", fs_file_size("g.txt")); V("CPBAD", fs_copy_file("f.txt", "no_dir/x/g.txt"));
    ''', {"E_EX": 1, "E_SZ": 0, "NO": 0, "NO_SZ": -1, "CP": 5, "G": 5, "CPBAD": -1}),
    ("db", ["db"], '''
    let d = db_new(); let k = alloc(200); for (let i = 0; i < 150; i += 1) { mem_set8(k, i, 97); } mem_set8(k, 150, 0);
    V("LONG", db_put(d, k, 1)); V("PUT", db_put(d, "x", 5)); V("GET", db_get(d, "x", -1)); V("CNT", db_count(d));
    db_save(d, "t.altrdb"); let e = db_new(); V("LOAD", db_load(e, "t.altrdb")); V("GET2", db_get(e, "x", -1));
    ''', {"LONG": 0, "PUT": 1, "GET": 5, "CNT": 1, "LOAD": 1, "GET2": 5}),
    ("array", ["array"], '''
    let a = arena_create(4096); let x = array_new_i64(a, 4); let t = trace::create(4);
    array_set_i64(x, 2, 9, t, 1); V("GET", array_get_i64(x, 2, t, 2)); V("OOB", array_set_i64(x, 4, 1, t, 3)); V("TR", trace::count(t));
    ''', {"GET": 9, "TR": 1}),
    ("jump_table", ["switch_enum"], '''
    let h = heap_init(); let j = jtable_new(h, 4, 99); jtable_bind(j, 2, 7);
    V("HIT", jtable_match(j, 2, 0)); V("DEF", jtable_match(j, 1, 0)); V("OUT", jtable_match(j, 9, -5));
    ''', {"HIT": 7, "DEF": 99, "OUT": -5}),
    ("audit_logs", ["agent_exec", "alontas_mem"], '''
    let h = heap_init(); let big = heap_alloc(h, 65536); for (let i = 0; i < 65536; i += 1) { mem_set8(big, i, 65); }
    file_write("log.txt", big, 32500); V("LOG", aexec_log_audit(h, "log.txt", "hey", 3)); V("LOGFULL", aexec_log_audit(h, "log.txt", big, 400));
    file_write("mem.txt", big, 65300); V("MEM", amem_append(h, "mem.txt", "hey", 3)); V("LINES", amem_count_lines(h, "mem.txt"));
    V("LIVE", heap_live_bytes(h));
    ''', {"LOG": 32504, "LOGFULL": 0, "MEM": 65304, "LINES": 1, "LIVE": 65536}),
    ("dedup", ["memory_rag"], '''
    let h = heap_init(); let b = heap_alloc(h, 16384); mem_set8(b, 0, 0); let n = alloc(32);
    for (let i = 1000; i < 1700; i += 1) { int_to_str(i, n); str_cat(b, n); str_cat(b, "\\n"); }
    file_write("m.txt", b, str_len(b)); V("KEPT", mrag_consolidate_dedup(h, "m.txt", "m2.txt"));
    ''', {"KEPT": 700}),
    ("uuid", ["uuid"], '''
    let b = alloc(40); V("LEN", uuid_v4_gen(rng_init(5), b)); V("DASH", mem_get8(b, 8)); V("VER", mem_get8(b, 14));
    ''', {"LEN": 36, "DASH": 45, "VER": 52}),
    ("sha256", ["sha256"], '''
    let k = alloc(512); let w = alloc(512); let bl = alloc(64); let o = alloc(32);
    sha256_init_k(k); sha256_hash("abc", 3, o, k, w, bl); hexdump("ABC", o, 32);
    ''', {"ABC": hashlib.sha256(b"abc").hexdigest()}),
    ("blake2b", ["argon2id"], '''
    let o = alloc(64); blake2b_hash("abc", 3, o, 64); hexdump("ABC", o, 64);
    ''', {"ABC": hashlib.blake2b(b"abc").hexdigest()}),
    # Reference values produced by the official argon2 library (Argon2id, v=19, p=1)
    ("argon2id", ["argon2id"], '''
    let o = alloc(32);
    argon2id_derive("password", 8, "somesalt", 8, 64, 2, o, 32); hexdump("A", o, 32);
    argon2id_derive("password", 8, "somesalt", 8, 256, 3, o, 32); hexdump("B", o, 32);
    ''', {"A": "16a1a498734609dd01456da406de9f3d9da93e6c86c300a12fc1465214ce4922", "B": "aff8d0a36038af7b01bff39a89fda54652f67da404f7da8776324f4a2931d794"}),
    # Compared with kyber-py (FIPS 203): d = 00..1f, z = 20..3f, m = 40..5f; keys and ciphertext as SHA-256
    ("ml_kem_768", ["pqc_fips", "sha256"], '''
    let d = alloc(96); for (let i = 0; i < 96; i += 1) { mem_set8(d, i, i); }
    let ek = alloc(1184); let dk = alloc(2400); let ct = alloc(1088); let ss = alloc(32); let s2 = alloc(32);
    ml_kem_768_keygen_internal(d, d + 32, ek, dk); ml_kem_768_encaps_internal(ek, d + 64, ct, ss); ml_kem_768_decaps(dk, ct, s2);
    let k = alloc(512); let w = alloc(512); let bl = alloc(64); let o = alloc(32); sha256_init_k(k);
    sha256_hash(ek, 1184, o, k, w, bl); hexdump("EK", o, 32); sha256_hash(dk, 2400, o, k, w, bl); hexdump("DK", o, 32);
    sha256_hash(ct, 1088, o, k, w, bl); hexdump("CT", o, 32); hexdump("SS", ss, 32); hexdump("DEC", s2, 32);
    ''', {"EK": "0b7934c83125c788995e2ba6bd761e33046b3e40571be53e023309a29f398cc9",
          "DK": "dac268bde6a8dd238e9887117d6b664e7a7a9350ad6b7c08a948e504809572a5",
          "CT": "dbf4e9aa48b078ad46ec1c9c47bda8c2d2fec9d0e7a21bd48d2238a2abedb856",
          "SS": "9cddd089ffe70e3996e76f7c8d06746df34d07e8657bc0fcf2bb0e1c3084aea1",
          "DEC": "9cddd089ffe70e3996e76f7c8d06746df34d07e8657bc0fcf2bb0e1c3084aea1"}),
    # RFC 8439 section 2.8.2
    ("chacha20_poly1305", ["chacha20_poly1305"], '''
    let key = alloc(32); for (let i = 0; i < 32; i += 1) { mem_set8(key, i, 128 + i); }
    let nn = alloc(12); mem_set8(nn, 0, 7); mem_set8(nn, 1, 0); mem_set8(nn, 2, 0); mem_set8(nn, 3, 0); for (let i = 0; i < 8; i += 1) { mem_set8(nn, 4 + i, 64 + i); }
    let aad = alloc(12); mem_set8(aad, 0, 80); mem_set8(aad, 1, 81); mem_set8(aad, 2, 82); mem_set8(aad, 3, 83); for (let i = 0; i < 8; i += 1) { mem_set8(aad, 4 + i, 192 + i); }
    let pt = "Ladies and Gentlemen of the class of '99: If I could offer you only one tip for the future, sunscreen would be it.";
    let n = str_len(pt); let ct = alloc(n); let tag = alloc(16); let back = alloc(n + 1);
    aead_chacha20_poly1305_seal(key, nn, aad, 12, pt, n, ct, tag); hexdump("TAG", tag, 16);
    V("OPEN", aead_chacha20_poly1305_open(key, nn, aad, 12, ct, n, tag, back)); mem_set8(back, n, 0); V("SAME", str_eq(back, pt));
    mem_set8(tag, 0, 0); V("FORGED", aead_chacha20_poly1305_open(key, nn, aad, 12, ct, n, tag, back));
    ''', {"TAG": "1ae10b594f09e26a7e902ecbd0600691", "OPEN": 0, "SAME": 1, "FORGED": -1}),
]


def rng_expected():
    x, out = 1, {}
    for i in (1, 2):
        x ^= x >> 12
        x ^= (x << 25) & (2**64 - 1)
        x ^= x >> 27
        out[f"N{i}"] = x & (2**63 - 1)
    return dict(out, BAD=0)


def main():
    global RUNNER
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--runner", default=None, help="Linux only: program that runs a PE file")
    ap.add_argument("--only", default="", help="run only behaviour cases containing this text")
    a = ap.parse_args()
    RUNNER = a.runner
    if not IS_WIN and not RUNNER:
        ap.error("--runner is required outside Windows")
    root = os.path.abspath(a.root)
    altrc, std = os.path.join(root, "altrc_v46_0.exe"), os.path.join(root, "std")

    with tempfile.TemporaryDirectory(prefix="altron_std_") as tmp:
        if not a.only:
            mods = sorted(glob.glob(os.path.join(std, "std_*.altr")))
            check("module_count", len(mods) == 98, len(mods))
            for p in mods:
                m = os.path.basename(p)
                with open(os.path.join(tmp, "imp.altr"), "w") as f:
                    f.write(f'import "{m}";\nfn main() {{ return 0; }}\n')
                if os.path.exists(os.path.join(tmp, "imp.exe")):
                    os.remove(os.path.join(tmp, "imp.exe"))
                ok, _, log = build(altrc, "imp.altr", tmp, std)
                check(f"import_{m}", ok, log)
            ex = os.path.join(tmp, "examples")
            shutil.copytree(os.path.join(root, "examples"), ex)
            for p in glob.glob(os.path.join(ex, "*.exe")):
                os.remove(p)
            for p in sorted(glob.glob(os.path.join(ex, "*.altr"))):
                libs = ["-I", "my_libs"] if "test_v41_cli" in p else []  # must come first: the compiler honours only the first -I
                ok, _, log = build(altrc, os.path.basename(p), ex, std, libs)
                check(f"example_{os.path.basename(p)}", ok, log)

        for name, imps, body, exp in CASES:
            if a.only not in name:
                continue
            exp = rng_expected() if exp == "RNG" else exp
            src = "".join(f'import "std_{i}.altr";\n' for i in imps) + HELPERS + "fn main() {\n" + body + "\n    return 0;\n}\n"
            with open(os.path.join(tmp, f"c_{name}.altr"), "w", encoding="utf-8", newline="\n") as f:
                f.write(src)
            ok, exe, log = build(altrc, f"c_{name}.altr", tmp, std)
            check(f"{name}_compile", ok, log)
            if not ok:
                continue
            _, out = run(os.path.join(tmp, exe), [], tmp)
            got = {}
            lines = out.split("\n")
            for ln in lines:
                if "=" in ln:
                    k, v = ln.split("=", 1)
                    got[k] = v
            for k, v in exp.items():
                check(f"{name}.{k}", got.get(k) == str(v), f"got={got.get(k)!r} expected={str(v)!r}")

    print(f"\n=== STD RESULT: {RESULTS[0]}/{sum(RESULTS)} CHECKS PASSED ({RESULTS[1]} failed) ===")
    sys.exit(1 if RESULTS[1] else 0)


if __name__ == "__main__":
    main()
