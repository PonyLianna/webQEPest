import math

import pytest
from pydantic import BaseModel, ValidationError
from pythonQEPest import QEPest, QEPestData, QEPestInput, QEPestOutput


class TestQEPestIntegration:
    def make_input(self, name="test", mw=120.5, logp=3.1, hba=2, hbd=1, rb=4, ar=1):
        return QEPestInput(
            name=name,
            mol_weight=mw,
            log_p=logp,
            hbond_acceptors=hba,
            hbond_donors=hbd,
            rotatable_bonds=rb,
            aromatic_rings=ar,
        )

    def test_public_api_symbols_are_importable(self):
        assert QEPest is not None
        assert QEPestInput is not None
        assert QEPestOutput is not None
        assert QEPestData is not None

    def test_qepest_compute_params_basic(self):
        qepest = QEPest()
        inp = self.make_input()
        result = qepest.compute_params(inp)

        assert isinstance(result, QEPestOutput)
        assert isinstance(result.data, BaseModel)
        assert result.name == inp.name
        assert math.isfinite(result.data.qe_herb)
        assert math.isfinite(result.data.qe_insect)
        assert math.isfinite(result.data.qe_fung)

    def test_qepest_zero_input_raises_value_error(self):
        qepest = QEPest()
        inp = self.make_input(mw=0, logp=0, hba=0, hbd=0, rb=0, ar=0)
        with pytest.raises(ValueError):
            qepest.compute_params(inp)

    def test_qepest_nan_protection(self):
        with pytest.raises(ValidationError):
            self.make_input(
                mw=float("nan"),
                logp=float("nan"),
                hba=float("nan"),
                hbd=float("nan"),
                rb=float("nan"),
                ar=float("nan"),
            )

    @pytest.mark.parametrize(
        ("name", "args", "expected"),
        [
            ("mol1", (240.2127, 3.2392, 5, 1, 4, 1), (0.8511, 0.5339, 0.6224)),
            ("mol2", (249.091, 3.0273, 3, 1, 5, 1), (0.975, 0.6913, 0.731)),
            ("mol3", (308.354, 2.1086, 1, 0, 7, 1), (0.798, 0.9018, 0.732)),
            ("mol4", (360.444, 4.0137, 3, 0, 8, 0), (0.5839, 0.8382, 0.6594)),
            ("mol5", (295.335, 4.9335, 2, 0, 1, 1), (0.8099, 0.8118, 0.8742)),
        ],
    )
    def test_qepest_compare_with_original(self, name, args, expected):
        qepest = QEPest()
        result = qepest.compute_params(self.make_input(name, *args))
        assert result.name == name
        assert (
            result.data.qe_herb,
            result.data.qe_insect,
            result.data.qe_fung,
        ) == expected
        assert result.to_array() == [name, *expected]

    def test_qepest_from_smiles_clopyralid(self):
        pytest.importorskip("rdkit")
        inp = QEPestInput.from_smiles("C1=CC(=NC(=C1Cl)C(=O)O)Cl", name="Clopyralid")
        res = QEPest().compute_params(inp)
        assert res.data.qe_herb == 0.7258
        assert res.data.qe_insect == 0.5072
        assert res.data.qe_fung == 0.6809
