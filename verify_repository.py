#!/usr/bin/env python3
"""Check reference integrity, input structure and optional regenerated output."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "results" / "simulated_reference"

def require(test, message):
    if not test:
        raise ValueError(message)

def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def check_tables(base, expect_reference=False):
    tables = base / "tables"
    plots = rows(tables / "plot_data.csv")
    genotypes = {r["genotype"] for r in plots}
    envs = {r["env"] for r in plots}
    require(len(genotypes) == 10 and len(envs) == 12, "Expected fixed 10×12 design")
    keys = {(r["env"], r["genotype"], int(r["rep"])) for r in plots}
    require(len(keys) == len(plots), "Duplicate plot identifiers")
    require(all(math.isfinite(float(r["yield"])) for r in plots), "Non-finite yields")
    if expect_reference:
        require(len(plots) == 352, "Reference retained-plot count differs")
    comparisons = rows(tables / "gxe_model_comparison.csv")
    models = {r["model"] for r in comparisons}
    require(models == {"Identity", "Diagonal", "FA1", "FA2", "FA3"}, "Model set mismatch")
    require(all(math.isfinite(float(r["LOEO_RMSE"])) for r in comparisons), "Missing RMSE")
    predictions = rows(tables / "loeo_predictions.csv")
    require(len(predictions) == 600, "Expected 5 models × 12 environments × 10 genotypes")
    require(len({(r["model"], r["env"], r["genotype"]) for r in predictions}) == 600,
            "Duplicate LOEO predictions")
    corr = rows(tables / "genetic_correlations.csv")
    require(len(corr) == 12, "Genetic correlation matrix wrong length")
    index = {r["env"]: r for r in corr}
    for a, r in index.items():
        require(abs(float(r[a]) - 1) < 1e-8, "Correlation diagonal differs from 1")
        for b in index:
            v = float(r[b])
            require(math.isfinite(v) and abs(v) <= 1 + 1e-8, "Invalid correlation")
            require(abs(v - float(index[b][a])) < 1e-8, "Asymmetric genetic correlation")
    require(len(rows(tables / "genotype_blup_stability.csv")) == 10, "Missing genotype summary")
    return len(list((base / "figures").glob("*.png"))), len(list(tables.glob("*.csv")))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, help="A directory containing regenerated met_outputs/ and ZIP.")
    args = parser.parse_args()
    notebook = json.loads((ROOT / "notebooks" / "Sorghum_GxE_FA_pipeline.ipynb").read_text(encoding="utf-8"))
    require(notebook["nbformat"] == 4, "Unexpected notebook format")
    for n, cell in enumerate(notebook["cells"], 1):
        if cell["cell_type"] == "code":
            compile("".join(cell["source"]), f"notebook:cell-{n}", "exec")
    manifest = (REF / "SHA256SUMS.txt").read_text().splitlines()
    expected = set()
    for line in manifest:
        digest, name = line.split("  ", 1)
        p = REF / name
        require(p.is_file(), f"Missing file: {name}")
        require(hashlib.sha256(p.read_bytes()).hexdigest() == digest, f"Checksum mismatch: {name}")
        expected.add(name)
    actual = {p.relative_to(REF).as_posix() for p in REF.glob("*/*") if p.is_file()}
    require(len(expected) == 60 and expected == actual, "Reference snapshot differs from manifest")
    require(check_tables(REF, expect_reference=True) == (39, 21), "Wrong reference output counts")
    demo = rows(ROOT / "data" / "simulated_plot_yield.csv")
    original = rows(REF / "tables" / "plot_data.csv")
    require(demo == [{k: r[k] for k in ("env", "genotype", "rep", "yield")} for r in original],
            "Input example differs from reference plot data")
    require(len(rows(ROOT / "data" / "genotype_metadata.csv")) == 10, "Genotype metadata count")
    require(len(rows(ROOT / "data" / "environment_metadata.csv")) == 12, "Environment metadata count")
    print("PASS: notebook compiles, example data and reference tables are consistent, 60 SHA-256 checks match.")
    if args.run_dir:
        run = args.run_dir.resolve()
        base = run / "met_outputs"
        fg, tb = check_tables(base)
        require(tb == 21 and fg in {38, 39}, "Unexpected regenerated figure/table count")
        with zipfile.ZipFile(run / "met_gxe_outputs.zip") as z:
            require(z.testzip() is None, "Corrupt regenerated ZIP")
            names = set(z.namelist())
            for p in base.rglob("*"):
                if p.is_file():
                    entry = p.relative_to(run).as_posix()
                    require(entry in names and z.read(entry) == p.read_bytes(), f"ZIP mismatch: {entry}")
        meta = json.loads((base / "run_metadata.json").read_text())
        require(meta["plots"] > 0 and meta["selected_model"] in {"Identity","Diagonal","FA1","FA2","FA3"},
                "Invalid run metadata")
        print(f"PASS: regenerated run has {fg} figures, {tb} CSVs, metadata and matching archive.")

if __name__ == "__main__":
    main()
