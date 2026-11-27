"""Phase 1 — Environment & dependency verification."""
import sys, importlib.metadata as meta

print("=" * 60)
print("  PHASE 1 — ENVIRONMENT VERIFICATION")
print("=" * 60)

# Python version
vi = sys.version_info
print(f"  Python          : {sys.version.split()[0]}")
print(f"  Executable      : {sys.executable}")
print(f"  Version PASS    : {vi.major == 3 and vi.minor == 13}")
print()

# Package versions
required = {
    "pandas":       "2.0.0",
    "numpy":        "1.24.0",
    "matplotlib":   "3.7.0",
    "seaborn":      "0.12.0",
    "scikit-learn": "1.3.0",
    "jupyter":      "1.0.0",
    "notebook":     "7.0.0",
    "ipykernel":    "6.0.0",
}

all_pass = True
print(f"  {'Package':<18} {'Installed':<12} {'Min':<10} Status")
print(f"  {'-'*55}")
for pkg, minimum in required.items():
    try:
        installed = meta.version(pkg)
        def vt(s): return tuple(int(x) for x in s.split(".")[:2])
        ok = vt(installed) >= vt(minimum)
        if not ok: all_pass = False
        print(f"  {pkg:<18} {installed:<12} >={minimum:<8} {'PASS' if ok else 'FAIL'}")
    except meta.PackageNotFoundError:
        all_pass = False
        print(f"  {pkg:<18} {'MISSING':<12} >={minimum:<8} FAIL")

print()
print(f"  All packages OK : {'YES' if all_pass else 'NO'}")

# Kernel check
print()
try:
    import jupyter_client
    specs = jupyter_client.kernelspec.KernelSpecManager().get_all_specs()
    print(f"  Registered kernels:")
    for name in specs:
        print(f"    {name}")
    print(f"  python3 available : {any('python' in n.lower() for n in specs)}")
except Exception as e:
    print(f"  Kernel check failed: {e}")

print()
print("=" * 60)
