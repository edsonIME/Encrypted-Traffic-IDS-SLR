"""Recompute supported results and generate human-readable outputs offline."""
from scripts.compute_results import main as compute
from scripts.export_results import main as export


def main():
    # Stop on a numerical mismatch; do not publish new visual outputs on failure.
    compute()
    export()


if __name__ == "__main__":
    main()
