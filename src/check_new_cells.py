"""Check execution state of the new Phase 8 cells."""
import json, os

ROOT    = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
nb_path = os.path.join(ROOT, "notebooks", "data_analysis.ipynb")

with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
print(f"Total code cells : {len(code_cells)}")
print()
print("Last 15 code cells — execution_count and first line of source:")
for c in code_cells[-15:]:
    ec  = c.get("execution_count")
    src = "".join(c.get("source", []))[:80].replace("\n", " ")
    out = len(c.get("outputs", []))
    err = sum(1 for o in c.get("outputs", []) if o.get("output_type") == "error")
    print(f"  ec={str(ec):<5}  outputs={out}  errors={err}  src: {src}")

# Check if featured_adult.csv was created
feat_path = os.path.join(ROOT, "outputs", "featured_adult.csv")
fe_dir    = os.path.join(ROOT, "outputs", "after_feature_engineering")
print()
print(f"featured_adult.csv exists         : {os.path.exists(feat_path)}")
print(f"after_feature_engineering/ exists : {os.path.isdir(fe_dir)}")
if os.path.isdir(fe_dir):
    print(f"  contents: {os.listdir(fe_dir)}")
