#!/usr/bin/env python3
"""Execute the canonical notebook cells sequentially, without Jupyter."""
import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "Sorghum_GxE_FA_pipeline.ipynb"

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, help="Four-column plot CSV; omit for simulation.")
    ap.add_argument("--output-dir", type=Path, default=ROOT / "runs" / "demo",
                    help="Fresh directory for met_outputs/ and the generated ZIP.")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--yield-weight", type=float, default=0.65)
    ap.add_argument("--selection", choices=["AIC", "BIC"], default="AIC")
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()
    if args.seed < 0 or args.bootstrap < 1 or not 0 <= args.yield_weight <= 1 or args.dpi < 1:
        ap.error("Invalid seed, bootstrap count, yield weight or DPI.")
    data = args.data.expanduser().resolve() if args.data else None
    if data is not None and not data.is_file():
        ap.error(f"CSV not found: {data}")
    out = args.output_dir.expanduser().resolve()
    if (out / "met_outputs").exists() or (out / "met_gxe_outputs.zip").exists():
        ap.error("Output already exists; choose a fresh --output-dir to preserve prior results.")
    out.mkdir(parents=True, exist_ok=True)
    os.environ.update(MET_DATA_CSV=str(data) if data else "", MET_SEED=str(args.seed),
                      MET_N_BOOT=str(args.bootstrap), MET_THETA_Y=str(args.yield_weight),
                      MET_SEL_CRIT=args.selection, MET_DPI=str(args.dpi), MPLBACKEND="Agg")
    # Small BLAS problems benefit from a modest thread count; set before imports.
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ.setdefault(variable, "1")
    os.chdir(out)
    def display(*objects):
        for obj in objects:
            print(obj.to_string(max_rows=15, max_cols=12) if hasattr(obj, "to_string") else obj)
    namespace = {"__name__": "__main__", "display": display}
    cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    for i, cell in enumerate(cells):
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            print(f"\n--- Notebook cell {i + 1}/{len(cells)} ---", flush=True)
            exec(compile(source, f"{NOTEBOOK.name}:cell-{i + 1}", "exec"), namespace)
    print(f"\nFinished. Outputs: {out / 'met_outputs'}")
    print(f"ZIP: {out / 'met_gxe_outputs.zip'}")

if __name__ == "__main__":
    main()
