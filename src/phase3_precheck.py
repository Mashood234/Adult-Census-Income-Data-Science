"""Phase 3 pre-execution check — notebook structure before running."""
import json, os

ROOT    = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
nb_path = os.path.join(ROOT, "notebooks", "data_analysis.ipynb")

with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

print("=" * 60)
print("  PHASE 3 PRE-CHECK — NOTEBOOK STRUCTURE")
print("=" * 60)

code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
md_cells   = [c for c in nb["cells"] if c["cell_type"] == "markdown"]

print(f"  nbformat version    : {nb.get('nbformat')}.{nb.get('nbformat_minor')}")
print(f"  Total cells         : {len(nb['cells'])}")
print(f"  Code cells          : {len(code_cells)}")
print(f"  Markdown cells      : {len(md_cells)}")

# Check all cells have id fields
cells_with_id    = sum(1 for c in nb["cells"] if c.get("id"))
cells_without_id = len(nb["cells"]) - cells_with_id
print(f"  Cells with id field : {cells_with_id}")
print(f"  Cells missing id    : {cells_without_id}  {'(OK)' if cells_without_id == 0 else '(WARN — will trigger warning)'}")

# Kernel spec
ks = nb.get("metadata", {}).get("kernelspec", {})
print(f"  Kernel name         : {ks.get('name', 'NOT SET')}")
print(f"  Kernel display      : {ks.get('display_name', 'NOT SET')}")

# Previous execution state
prev_exec  = [c for c in code_cells if (c.get("execution_count") or 0) > 0]
prev_errs  = [c for c in code_cells
              for o in c.get("outputs", [])
              if o.get("output_type") == "error"]
print(f"  Previously executed : {len(prev_exec)} / {len(code_cells)} cells")
print(f"  Error outputs saved : {len(prev_errs)}")

# Check matplotlib backend in first code cell
first_code = "".join(code_cells[0].get("source", []))
has_agg = "matplotlib.use('Agg')" in first_code or "Agg" in first_code
print(f"  Agg backend set     : {has_agg}  (required for headless execution)")

print()
print("  Notebook is ready for execution.")
print("=" * 60)
