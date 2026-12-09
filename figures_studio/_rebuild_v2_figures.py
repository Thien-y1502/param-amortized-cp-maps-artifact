"""Rebuild all V2 publication figures for 22_J22_Param_Amortized_CP_Maps."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PAPER_DIR = ROOT.parent
SHARED = PAPER_DIR.parent / "_SHARED_Q1_STUDIO_V2"
COMPILE_TIKZ = SHARED / "compile_tikz.py"
OV = PAPER_DIR / "overleaf_package"


def main() -> None:
    for stem in ("fig1", "fig2", "fig3"):
        tex_p = ROOT / stem / f"{stem}.tikz.tex"
        subprocess.run(
            [
                sys.executable,
                str(COMPILE_TIKZ),
                str(tex_p),
                str(ROOT / stem),
                stem,
                "--overleaf-pdf", str(OV / f"{stem}.pdf"),
                "--dpi", "600",
            ],
            check=True,
        )
    for stem in ("fig4", "fig5", "fig6", "fig7"):
        subprocess.run([sys.executable, str(ROOT / stem / "script.py")], check=True)


if __name__ == "__main__":
    main()
