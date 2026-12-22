"""Regression tests for the published CLI. Run in Calibrated-Limits with python3 -B."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE=Path(__file__).resolve().parent


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


class PublicRunner(unittest.TestCase):
    def invoke(self,output,*args,failed=False):
        p=subprocess.run([sys.executable,"-B","simulate.py","--out",str(output),*args],
                         cwd=HERE,capture_output=True,text=True)
        if failed:
            self.assertNotEqual(p.returncode,0)
            return
        self.assertEqual(p.returncode,0,p.stderr)
        settings=json.loads((output/"scenario.json").read_bytes())
        self.assertNotIn(str(HERE),str(settings))
        return read(output/"summary.csv")

    def test_both_matrices(self):
        expected=read(HERE/"review4_11/results/bridge.csv")
        self.assertEqual(len(expected),20)
        with TemporaryDirectory() as tmp:
            for tag,rate in [("actual","observed"),("fixed75","0.75")]:
                dest=Path(tmp)/tag
                rows=self.invoke(dest,"--mtp",rate)
                self.assertEqual(len(rows),20)
                self.assertEqual(len(read(dest/"candidates.csv")),87)
                for r,b in zip(rows,expected):
                    self.assertEqual(r["status"],"pass")
                    for k in ["model","hw","case"]:
                        self.assertEqual(r[k],b[k])
                    self.assertAlmostEqual(float(r["tps"]),float(b[tag]),delta=2.e-5)
                    self.assertLess(float(r["mean_ms"]),float(r["gate_ms"]))
                    prefix="actual" if tag=="actual" else "fixed"
                    self.assertEqual(r["layout"],b[prefix+"_layout"])
                    self.assertEqual(r["clients"],b[prefix+"_clients"])

    def test_changes_and_bounds(self):
        with TemporaryDirectory() as tmp:
            dest=Path(tmp)
            q4=["--model","Q4","--platform","A3"]
            p=q4+["--case","P1"]
            d=q4+["--case","D1"]
            r,=self.invoke(dest/"d",*d,"--mtp","0.8")
            self.assertAlmostEqual(float(r["tps"]),6879.028,delta=.001)
            self.assertEqual(r["clients"],"129")
            r,=self.invoke(dest/"p",*p,"--time-scale","HC=1.30","--time-scale","GMM1=1.20",
                           "--graphs-dir",str(HERE/"rerun4"))
            self.assertAlmostEqual(float(r["tps"]),35865.996,delta=.001)
            r,=self.invoke(dest/"ep","--model","Q38","--platform","A5","--case","D2",
                           "--mtp","0.75","--gate-ms","50","--no-ep-overlap")
            self.assertAlmostEqual(float(r["tps"]),2166.634,delta=.001)
            for c in (p,d):
                r,=self.invoke(dest/c[-1],*c,"--gate-ms","1")
                self.assertEqual(r["status"],"no_feasible_layout")
            self.invoke(dest/"d",*d,failed=True)
            for args in [["--mtp","nan"],["--mtp","75"],["--gate-ms","0"],["--time-scale","GMM1=-1"],
                         ["--time-scale","X=2"],["--time-scale","HC=1","--time-scale","HC=2"]]:
                self.invoke(dest/"bad",*d,*args,failed=True)
                self.assertFalse((dest/"bad").exists())


if __name__=="__main__":
    unittest.main()
