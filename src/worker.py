"""One (seed, method, alpha) cell. Usage: worker.py <seed> <method> <alpha> <out_json>"""
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cpstress  # noqa: E402


def main():
    seed, method, alpha, out = int(sys.argv[1]), sys.argv[2], float(sys.argv[3]), sys.argv[4]
    t0 = time.time()
    rec = cpstress.run_seed(seed, method, alpha)
    rec["seconds"] = round(time.time() - t0, 2)
    with open(out, "x") as f:
        json.dump(rec, f)


if __name__ == "__main__":
    main()
