"""Run the whole analysis end to end:  python analysis/run_all.py"""
import runpy, sys, pathlib
here = pathlib.Path(__file__).parent
sys.path.insert(0, str(here))
for step in ["fetch_data", "geometry", "horizons_check", "locate_earth", "photometry", "render_earth", "probability", "crosscheck_ratio", "figures"]:
    print(f"\n=== {step} ===")
    runpy.run_path(str(here / f"{step}.py"), run_name="__main__")
