import json
from pathlib import Path
import tempfile
import unittest

from reconcile_uv_draws_0002 import digest, reconcile


class Receipts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.models = self.root / "Models"
        self.model = self.models / "001" / "specimen"
        self.job = dict(dex=1, folder=str(self.model), gains=["Body", "Eye"])
        self.a = self.root / "UV_Mix"
        self.b = self.root / "UV_World_Mix"
        self.loc = self.a / "001"
        self.cap = self.loc / "run"
        self.w = self.loc / "Witness.json"
        self.r = self.cap / "DX11Receipt.json"
        self.put(self.root / "Audit.json", dict(stats=dict(supported_subgraphs=2, materials=4),
                 unsupported=[dict(reason="synthetic", items=[dict(dex=1, material=m)
                              for m in self.job["gains"]])]))
        self.queue(self.a, self.job)
        self.queue(self.b)
        self.model.mkdir(parents=True)
        self.cap.mkdir(parents=True)
        (self.cap / "B").mkdir()
        for p in (self.model / "Asset.glb", self.model / "MaterialSidecar.json",
                  self.loc / "BiochaoMaterial.hlsli", self.cap / "native_biochao_b.cpp",
                  self.cap / "TextureBindings.json", self.cap / "test.dll"):
            p.write_text(p.name)
        geo = digest(self.model / "Asset.glb")
        self.put(self.model / "Asset.json", dict(dex=1, source_sha256="b"*64,
                 glb=dict(sha256=geo, materials=[dict(name=m) for m in self.job["gains"]])))
        graph = dict(source_sha256="b"*64, glb_sha256=geo,
                     sidecar_sha256=digest(self.model / "MaterialSidecar.json"),
                     hlsl_sha256=digest(self.loc / "BiochaoMaterial.hlsli"),
                     compiled={"Body": {}, "Eye": {}})
        self.put(self.loc / "MaterialGraphReceipt.json", graph)
        self.build = dict(dll="test.dll", dll_sha=digest(self.cap / "test.dll"),
                         render_source_sha=digest(self.cap / "native_biochao_b.cpp"),
                         texture_contract_sha=digest(self.cap / "TextureBindings.json"),
                         materials={"Body": 1, "Eye": 2}, sidecar_sha=graph["sidecar_sha256"],
                         generated_shader_sha=graph["hlsl_sha256"], geometry_sha=geo)
        self.put(self.cap / "RouteB_Build.json", self.build)
        (self.cap / "B/scene.log").write_text("[biochao-graph] material=Body program=1\n"
                                              "[biochao-graph] material=Eye program=2\n")
        self.witness = dict(status="candidate_dx11", dex=1, receipt="run/DX11Receipt.json")
        self.put(self.w, self.witness)
        frames = dict(frames=[dict(label="0_0", dex0="1", foreground="999")])
        self.receipt = dict(dex="1", geometry_sha=geo, visible_graph_programs=["Body", "Eye"],
                            A=frames, B=frames)
        self.put(self.r, self.receipt)

    def put(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))

    def queue(self, path, *jobs):
        self.put(path / "Queue.json", {"jobs": jobs})

    def output(self):
        return reconcile(self.root, self.models)

    def check(self, key, job=0):
        self.assertEqual(self.output()["jobs"][job]["status"], key)

    def change_w(self, **kw):
        self.put(self.w, dict(self.witness, **kw))

    def change_r(self, **kw):
        self.put(self.r, dict(self.receipt, **kw))

    def reuse(self, **kw):
        self.queue(self.b, self.job)
        self.put(self.b / "001-retained.json", dict({"dex": 1, "receipt": str(self.w)}, **kw))

    def test_valid(self):
        self.check("valid_program_receipt")
        self.assertEqual(self.output()["gains_with_runtime_binding"], 2)
        self.assertEqual(self.output()["draw_certified_per_material"], 0)

    def test_no_runtime_binding_for_eye(self):
        (self.cap / "B/scene.log").write_text("[biochao-graph] material=Body program=1\n")
        self.assertEqual(self.output()["pair_statuses"],
                         {"runtime_binding_confirmed": 1, "binding_not_observed": 1})

    def test_valid_receipt_material_not_configured(self):
        self.change_r(visible_graph_programs=["Body"])
        self.put(self.cap / "RouteB_Build.json", dict(self.build, materials={"Body": 1}))
        (self.cap / "B/scene.log").write_text("[biochao-graph] material=Body program=1\n")
        self.assertEqual(self.output()["pair_statuses"],
                         {"runtime_binding_confirmed": 1, "valid_receipt_not_drawn": 1})

    def test_missing_witness(self):
        self.w.unlink()
        self.check("missing_witness")

    def test_invalid_witness(self):
        self.w.write_text("{")
        self.check("invalid_witness_json")

    def test_wrong_status(self):
        self.change_w(status="held")
        self.check("wrong_witness_status")

    def test_wrong_species(self):
        self.change_w(dex=5)
        self.check("witness_dex_mismatch")

    def test_relative_path(self):
        self.check("valid_program_receipt")

    def test_path_escape(self):
        self.change_w(receipt="../run/DX11Receipt.json")
        self.check("receipt_path_rejected")

    def test_absolute_path_escape(self):
        self.change_w(receipt=str(self.root / "untrusted.json"))
        self.check("receipt_path_rejected")

    def test_missing_receipt(self):
        self.r.unlink()
        self.check("missing_receipt")

    def test_invalid_receipt(self):
        self.r.write_text("{")
        self.check("invalid_receipt_json")

    def test_invalid_list(self):
        self.change_r(visible_graph_programs={"Body": True})
        self.check("invalid_receipt_json")

    def test_wrong_geo(self):
        self.change_r(geometry_sha="a"*64)
        self.check("receipt_identity_mismatch")

    def test_valid_reuse(self):
        self.reuse()
        self.check("reused_receipt", 1)
        self.assertEqual(self.output()["gains_with_runtime_binding"], 2)
        self.assertEqual(len(self.output()["overall"][0]["provenance"]), 2)

    def test_wrong_model_reuse(self):
        self.reuse(receipt=str(self.a / "002/Witness.json"))
        self.check("receipt_identity_mismatch", 1)

    def test_duplicate(self):
        self.queue(self.a, self.job, self.job)
        self.check("duplicate_queue_entry", 1)
        self.assertEqual(self.output()["gains_with_runtime_binding"], 2)

    def test_conflict(self):
        from shutil import copytree
        copytree(self.a, self.b, dirs_exist_ok=True)
        loc = self.b / "001"
        (loc / "BiochaoMaterial.hlsli").write_text("different")
        h = digest(loc / "BiochaoMaterial.hlsli")
        g = json.loads((loc / "MaterialGraphReceipt.json").read_text())
        self.put(loc / "MaterialGraphReceipt.json", dict(g, hlsl_sha256=h))
        self.put(loc / "run/RouteB_Build.json", dict(self.build, generated_shader_sha=h))
        self.assertEqual(self.output()["pair_statuses"], {"conflicting_receipts": 2})
        self.assertEqual(self.output()["gains_with_runtime_binding"], 0)

    def test_empty_job(self):
        self.queue(self.a, dict(self.job, gains=[]))
        self.check("not_applicable")

    def test_blank_with_zero_exit(self):
        self.change_w(status="error", reason="candidate: 1; underlying child incomplete A: 0; blank=['0_0']")
        self.check("invalid_frame_or_capture")

    def test_bad_dll(self):
        (self.cap / "test.dll").write_text("changed")
        self.check("receipt_identity_mismatch")

    def test_receipt_digest(self):
        self.change_w(receipt_sha256="f"*64)
        self.check("receipt_identity_mismatch")


if __name__ == "__main__":
    unittest.main()
