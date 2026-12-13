import os
import runpy
import sys

root = os.getcwd()
sys.argv = [
    "def2stream.py",
    "--design-name=gcd",
    "--in-def=" + os.path.join(root, "flow/results/nangate45/gcd/base/6_final.def"),
    "--in-files=" + os.path.join(root, "flow/platforms/nangate45/gds/NangateOpenCellLibrary.gds"),
    "--out-file=" + os.path.join(root, "flow/results/nangate45/gcd/base/6_final.gds"),
    "--tech-file=" + os.path.join(root, "flow/objects/nangate45/gcd/base/klayout.lyt"),
    "--layer-map=",
]
runpy.run_path(os.path.join(root, "flow/util/def2stream.py"), run_name="__main__")
