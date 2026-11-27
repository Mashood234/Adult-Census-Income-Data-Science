"""Phase 2 — Project file existence and path verification."""
import os, json

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

print("=" * 60)
print("  PHASE 2 — PROJECT FILE VERIFICATION")
print("=" * 60)

required_files = {
    "dataset/adult.csv":             "Original dataset",
    "notebooks/data_analysis.ipynb": "Main notebook",
    "outputs/before_cleaning":       "Before-cleaning chart folder",
    "outputs/after_cleaning":        "After-cleaning chart folder",
    "outputs/cleaned_adult.csv":     "Cleaned dataset",
    "README.md":                     "README",
    "requirements.txt":              "Requirements",
}

all_ok = True
for rel, label in required_files.items():
    full = os.path.join(ROOT, rel)
    exists = os.path.exists(full)
    if not exists:
        all_ok = False
    if os.path.isdir(full):
        n = len(os.listdir(full))
        print(f"  {'OK' if exists else 'MISSING':7}  {rel}  ({n} files)")
    else:
        size_kb = os.path.getsize(full) // 1024 if exists else 0
        print(f"  {'OK' if exists else 'MISSING':7}  {rel}  ({size_kb} KB)")

print()
print(f"  All required files present: {'YES' if all_ok else 'NO'}")

# Verify notebook paths
print()
print("  Notebook path references:")
nb_path = os.path.join(ROOT, "notebooks", "data_analysis.ipynb")
with open(nb_path, "r", encoding="utf-8") as f:
    nb_text = f.read()

checks = {
    "dataset/adult.csv"       : "DATASET_PATH" in nb_text or "adult.csv" in nb_text,
    "outputs/before_cleaning" : "before_cleaning" in nb_text,
    "outputs/after_cleaning"  : "after_cleaning"  in nb_text,
    "outputs/cleaned_adult.csv": "cleaned_adult.csv" in nb_text,
    "os.path.join (dynamic)"  : "os.path.join" in nb_text,
}
for path_ref, present in checks.items():
    print(f"  {'FOUND' if present else 'MISSING':7}  {path_ref}")

# Confirm PROJECT_ROOT calculation
if "os.path.join(os.getcwd(), '..')" in nb_text:
    print()
    print("  Path strategy: os.getcwd() + '..'  — correct for notebooks/ subdirectory")

print()
print("=" * 60)
