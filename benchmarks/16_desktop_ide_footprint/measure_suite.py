import hashlib
import os
import sys

SUITE_DIR = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\alokv\Downloads\ALTRON_v2_0_EngineV74_NextCore_Win64\ALTRON_v2_0_EngineV74_NextCore_Win64"

TARGETS = [
    ("AlontasStudio.exe", "Native Direct2D Win64 IDE (Alontas Studio v5.0)"),
    ("ALTRON-PULSE.exe", "Native Direct2D GPU Task Manager (120 FPS)"),
    ("ALONTAS-ONE.exe", "Native Direct2D AI Command Center"),
    ("altrc_v74_0.exe", "Self-Hosted ALTRON Engine v74.0 Compiler (0% LLVM)"),
    ("altron-mcp.exe", "Zero-Dep Dual-Transport MCP JSON-RPC Server"),
    ("altr-lsp.exe", "Native ALTRON Language Server (LSP)"),
]

def sha256_short(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]

def main():
    print("=== #16 NATIVE DESKTOP IDE & SUITE FOOTPRINT (0% Electron / 0% JVM / 0% LLVM) ===")
    total = 0
    for fname, desc in TARGETS:
        p = os.path.join(SUITE_DIR, fname)
        if os.path.exists(p):
            sz = os.path.getsize(p)
            total += sz
            print(f"  {fname:<20} | {sz:>10,} B ({sz/1048576:.2f} MiB) | sha256={sha256_short(p)}... | {desc}")
        else:
            print(f"  {fname:<20} | MISSING")
    print(f"  TOTAL (6 full native apps + compiler + IDE + LSP + MCP): {total:,} B ({total/1048576:.2f} MiB)")

if __name__ == "__main__":
    main()
