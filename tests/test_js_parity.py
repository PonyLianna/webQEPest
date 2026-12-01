import json
from pathlib import Path
import shutil
import subprocess

import pytest
from pythonQEPest import QEPest, QEPestInput

from webqepest.config.constants import constants

DOCS_DIR = Path(__file__).resolve().parents[1] / "docs"
QEPEST_JS = DOCS_DIR / "qepest.js"
APP_JS = DOCS_DIR / "app.js"

NODE = shutil.which("node")


@pytest.mark.skipif(NODE is None, reason="Node.js is not installed")
class TestStaticJsParity:
    def test_static_js_files_have_valid_syntax(self):
        for path in (QEPEST_JS, APP_JS):
            proc = subprocess.run([NODE, "--check", str(path)], capture_output=True, text=True)
            assert proc.returncode == 0, proc.stderr

    def test_js_scoring_matches_pythonqepest_on_reference_and_presets(self):
        pytest.importorskip("rdkit")
        model = QEPest()

        cases = [
            ("mol1", [240.2127, 3.2392, 5, 1, 4, 1]),
            ("mol2", [249.091, 3.0273, 3, 1, 5, 1]),
            ("mol3", [308.354, 2.1086, 1, 0, 7, 1]),
            ("mol4", [360.444, 4.0137, 3, 0, 8, 0]),
            ("mol5", [295.335, 4.9335, 2, 0, 1, 1]),
        ]
        for preset in constants:
            inp = QEPestInput.from_smiles(preset["value"], name=preset["text"])
            cases.append(
                (
                    preset["text"],
                    [
                        inp.mol_weight,
                        inp.log_p,
                        inp.hbond_acceptors,
                        inp.hbond_donors,
                        inp.rotatable_bonds,
                        inp.aromatic_rings,
                    ],
                )
            )

        payload = []
        for name, vec in cases:
            py_res = model.compute_params(QEPestInput.from_array([name, *vec])).data.model_dump()
            payload.append({"name": name, "vec": vec, "expected": py_res})

        script = (
            f"import {{ scoreVector }} from {json.dumps(QEPEST_JS.as_uri())};"
            f"const cases = {json.dumps(payload)};"
            "for (const c of cases) {"
            "  const got = scoreVector(c.vec);"
            "  for (const k of ['qe_herb', 'qe_insect', 'qe_fung']) {"
            "    if (got[k] !== c.expected[k]) {"
            "      console.error('MISMATCH', c.name, k, got[k], c.expected[k]);"
            "      process.exit(1);"
            "    }"
            "  }"
            "}"
            "console.log('PARITY_OK', cases.length);"
        )
        proc = subprocess.run(
            [NODE, "--input-type=module", "-e", script],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, proc.stderr or proc.stdout
        assert f"PARITY_OK {len(cases)}" in proc.stdout
