# SPDX-License-Identifier: MIT
import importlib.util, math, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from goldend import web3node, agi, pythonsuite, crispy
# local: juniorcloud/repos; sandbox sibling layout: /repos
_r = Path(__file__).resolve().parents[2]
REPOS = _r / "repos" if (_r / "repos").is_dir() else _r
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
class TestParity(unittest.TestCase):
    def test_web3_msb_commit_rate(self):
        src = load("jts", REPOS/"web3node/juniors_trit_side.py")
        t=[1,0,-1,-1,1,0,1]
        self.assertEqual(web3node.msb_pack(t), src.pack(t))
        self.assertEqual(web3node.msb_unpack(src.pack(t),7), src.unpack(src.pack(t),7))
        self.assertEqual(web3node.side_commit("0"*16,src.pack(t),"juniors"),
                         src.side_commit("0"*16,src.pack(t),"juniors"))
        self.assertEqual(web3node.rate_step(2.0), src.rate_step(2.0))
        # MSB labelled distinct from gaia LSB
        self.assertNotEqual(web3node.inference()["msb_hex"], web3node.inference()["gaia_hex"])
    def test_web3_qmark_phase_splash(self):
        cfg = load("scfg", REPOS/"web3node/JuniorCloud_Omni/jc_omni/sandbox_config.py").SandboxConfig("A")
        self.assertEqual((cfg.q_threshold,cfg.z_buy,cfg.z_sell), web3node.BRANCHES["A"])
        z,cur,base=1.6463,0.30,0.20
        psi=(2*math.pi)**-0.25*math.exp(-z**2/4)
        a=max(cur-base,0)/base+abs(cfg.z_buy)*0.1
        q=1-math.exp(-abs(z)*a)
        got=web3node.quantum_mark(z,cur,base)
        self.assertEqual(got,{"q_mark":round(q,4),"psi_amplitude":round(psi,4),"horizon":q>=cfg.q_threshold})
        self.assertEqual(web3node.entropy_phase([1,2,3],[0.1,0.2],1.0,1.0)[1:],
                         ("BULL_MARKET",1))
        self.assertEqual(web3node.liquidity_splash([1,2],[1,1]),
                         {"splash_ratio":0.0,"viscosity":0.0})
        self.assertEqual(len(web3node.trajectory_matrix(list(range(100)))), 61)
    def test_agi_route_energy(self):
        src = load("mr", REPOS/"AGI_SDK/core/ModelRouter.py")
        r=src.ModelRouter()
        self.assertEqual(agi.list_ports(), r.list_ports())
        for task in ("goldend companion","compile kernel",""):
            self.assertEqual(agi.route(task), r.route(task))
        self.assertEqual(agi.route("x","jetson"), r.route("x","jetson"))
        xs=[((ord(c)%5)-2)/2.0 for c in "AGI_SDK"[:32]]
        gamma=sum(abs(x) for x in xs)/len(xs)
        zeros=sum(1 for x in xs if int(round(x/gamma))==0)
        self.assertEqual(agi.trit_energy()["energy"], round(1-zeros/len(xs),3))
        self.assertFalse(agi.trit_energy()["svd_1024"])
    def test_suite_workflow_guard(self):
        src = load("wfe", REPOS/"JuniorPython-Suite/src/workflow_engine.py")
        for Eng in (src.WorkflowEngine, pythonsuite.WorkflowEngine):
            e=Eng(); e.add_step("inc",lambda d:{"v":d["v"]+1})
            e.add_step("dbl",lambda d:{"v":d["v"]*2})
            self.assertEqual(e.run_workflow({"v":20})[-1]["result"],{"v":42})
            self.assertEqual(e.get_ui_state()["steps"],["inc","dbl"])
        with self.assertRaises(PermissionError):
            pythonsuite.DataPipeline("x/01_Legal/cache")
        with self.assertRaises(PermissionError):
            pythonsuite.enforce_security("y/02_Assets/z")
        p=pythonsuite.DataPipeline(); p.cache_tensor([{"v":1}],"a")
        self.assertEqual(p.load_tensor("a"),[{"v":1}])
        self.assertTrue(p.append_log("s",{"v":1}).endswith("\n"))
    def test_crispy_fusion_projection(self):
        src = load("mof", REPOS/"crispy-mouse/src/sensing/multi_optical_fusion.py")
        self.assertEqual(crispy.MultiOpticalFusion().get_spatial_state(),
                         src.MultiOpticalFusion().get_spatial_state())
        self.assertTrue(crispy.MultiOpticalFusion().calibrate())
        proj=crispy.project_telemetry([0.8,-0.6,0.1,0.0])
        self.assertTrue(proj["ternary_projected"]); self.assertFalse(proj["bitnet_mlx"])
        self.assertEqual(crispy.gaze_trit(0.9,0.1),(1,-1))
        self.assertTrue(crispy.calibration_check(crispy.CAL_POINTS)["valid"])
        self.assertFalse(crispy.calibration_check([(0,0)]*5)["valid"])
    def test_inference_receipts_gates(self):
        for mod in (web3node,agi,pythonsuite,crispy):
            r=mod.inference(); self.assertEqual(r["receipt"]["votes_passed"],6)
            self.assertEqual(r["receipt"]["rate"],0.05)
            self.assertFalse(any(r["receipt"]["flags"][k] for k in
                ("mint","socket","fetch","model_pull","ue5_launch","ml_kem")))
        self.assertFalse(web3node.generate_side(lambda c:[0,0,0,1])["accepted"])
        self.assertTrue(web3node.generate_side(lambda c:[1,0,0,0])["accepted"])
        self.assertFalse(agi.generate_route(lambda c:[0,0,1,0])["accepted"])
        self.assertFalse(pythonsuite.generate_workflow(lambda c:[0,0,0,1])["accepted"])
        self.assertFalse(crispy.generate_gaze(lambda c:[0,0,0,1])["accepted"])
        self.assertTrue(crispy.generate_gaze(lambda c:[0,0,0,1],calibrated=True)["accepted"])
        # float generator path
        self.assertIn("trits", web3node.generate_side(lambda c:[0.9,-0.8,0.1,0.0]))
if __name__=="__main__": unittest.main()
