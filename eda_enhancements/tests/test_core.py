import tempfile
from pathlib import Path
import unittest
from eda_enhancements import *

class CoreTests(unittest.TestCase):
  def test_preflight_and_timing(self):
    with tempfile.TemporaryDirectory() as d:
        r=Path(d)/"top.v"; s=Path(d)/"top.sdc"
        r.write_text("module top(input clk); endmodule"); s.write_text("create_clock -period 10 [get_ports clk]\nset_input_delay 1")
        self.assertEqual(validate_design({"rtl":[r],"sdc":s,"top":"top"})["status"], "pass")
    out=diagnose_timing("Startpoint: a\nEndpoint: z\nU1 (NAND2) 0.20\nslack (MET) -0.30")
    self.assertEqual(out["path_count"], 1); self.assertLess(out["paths"][0]["slack"], 0)

  def test_congestion_regression_scheduler_pareto(self):
    c=analyze_congestion("Total overflow: 20", density=.9, wirelength=100)
    self.assertGreater(c["risk_score"], 0); self.assertEqual(c["hotspots"], [])
    r=diagnose_regression({"place":{"timing":1,"area":100},"route":{"timing":1}}, {"place":{"timing":1.2,"area":100},"route":{"timing":1}})
    self.assertEqual(r["first_regression_stage"], "place")
    q=ResourceScheduler(1,100); q.submit("a",80); q.submit("b",80); self.assertEqual(q.plan()["deferred"], ["b"])
    self.assertEqual(len(pareto_frontier([{"id":"a","timing":1,"area":10,"power":5},{"id":"b","timing":2,"area":20,"power":8}])), 1)
    self.assertEqual(len(pareto_frontier([{"id":"a","timing":1,"area":10,"power":5},{"id":"bad","timing":0.1,"area":1,"power":1}], constraints={"timing":.5})), 1)
    self.assertEqual(experiment_fingerprint({"util":.6}), experiment_fingerprint({"util":.6}))

  def test_scheduler_subprocess_and_failure(self):
    q=ResourceScheduler(1,100); q.submit("ok",10); q.plan()
    result=q.run("ok", ["python", "-c", "print('flow')"])
    self.assertEqual(result["returncode"],0); self.assertEqual(result["state"],"done")

  def test_technology_and_sdc_semantics(self):
    lef="MACRO AND2\n  PIN A\n  END A\nEND AND2\nLAYER M1 TYPE ROUTING\n DIRECTION HORIZONTAL\n PITCH 0.2\nEND M1"
    lib="cell (AND2) {\n pin(A) { direction : input; }\n}\n"
    with tempfile.TemporaryDirectory() as d:
      lp=Path(d)/"a.lef"; cp=Path(d)/"a.lib"; lp.write_text(lef); cp.write_text(lib)
      t=analyze_technology(lp,cp)
    self.assertEqual(t["matched_cells"],1); self.assertEqual(t["routing_layers"][0]["direction"],"HORIZONTAL")
    s=analyze_sdc("create_clock -period 10 [get_ports clk]\nset_input_delay 2 [get_ports d]")
    self.assertEqual(s["clocks"][0]["period"],"10"); self.assertFalse(s["warnings"])
    bad=analyze_sdc("create_clock -name c -period 10 [get_ports clk]\ncreate_clock -name c -period 9 [get_ports clk]\nset_clock_latency 1 [get_clocks c]")
    self.assertIn("duplicate clock: c",bad["warnings"]); self.assertIn("set_clock_latency",bad["unsupported_commands"])

  def test_real_nangate45_cross_file_integration(self):
    if not Path("flow/platforms/nangate45/lef/NangateOpenCellLibrary.macro.lef").exists():
      self.skipTest("Nangate45 source files are not bundled in the independent release")
    t=analyze_technology("flow/platforms/nangate45/lef/NangateOpenCellLibrary.macro.lef", "flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib", tech_lef="flow/platforms/nangate45/lef/NangateOpenCellLibrary.tech.lef")
    self.assertEqual(t["matched_cells"],134); self.assertEqual(t["lib_only_cells"],["TAPCELL_X1"])
    self.assertEqual(t["lef_units_database_microns"],2000); self.assertEqual(len(t["routing_layers"]),10)
