"""
Phase 1 — Environment Verification
Checks Python version, venv, and all required packages.
"""
import sys
import importlib.metadata as meta

print("=== PHASE 1: ENVIRONMENT VERIFICATION ===")
print()

# Python version
v = sys.version_info
print(f"Python version  : {sys.version}")
print(f"Version check   : {'PASS' if v.major == 3 and v.minor == 13 else 'FAIL (expected 3.13)'}")
print(f"Executable      : {sys.executable}")
print()

# Required packages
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

print(f"{'Package':<20} {'Installed':<15} {'Min Required':<15} {'Status'}")
print("-" * 70)
all_ok = True
for pkg, min_ver in required.items():
    try:
        installed = meta.version(pkg)
        # Simple version check: compare major.minor
        inst_parts = tuple(int(x) for x in installed.split(".")[:2])
        min_parts  = tuple(int(x) for x in min_ver.split(".")[:2])
        ok = inst_parts >= min_parts
        if not ok:
            all_ok = False
        print(f"  {pkg:<18} {installed:<15} >={min_ver:<13} {'PASS' if ok else 'FAIL'}")
    except meta.PackageNotFoundError:
        all_ok = False
        print(f"  {pkg:<18} {'NOT FOUND':<15} >={min_ver:<13} FAIL")

print()
print(f"All packages OK : {'YES' if all_ok else 'NO — see failures above'}")
print()

# Jupyter kernel check
try:
    import jupyter_client
    km = jupyter_client.kernelspec.KernelSpecManager()
    specs = km.get_all_specs()
    print(f"Available Jupyter kernels:")
    for name, spec in specs.items():
        print(f"  {name}")
    has_python3 = any("python" in n.lower() for n in specs)
    print(f"\n  python3 kernel available: {has_python3}")
except Exception as e:
    print(f"  Kernel check error: {e}")

print()
print("=== ENVIRONMENT VERIFICATION COMPLETE ===")
