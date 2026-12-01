import json
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from pythonQEPest import QEPest, QEPestInput

from webqepest.config.constants import constants
from webqepest.config.registry import get_registry
from webqepest.pages.batch_tab import BatchTab
from webqepest.pages.history_tab import HistoryTab
from webqepest.pages.manual_tab import ManualTab
from webqepest.pages.smiles_tab import SmilesTab


class TestRegistryAndConstants:
    def test_registry_loads_all_four_tabs_in_order(self):
        classes = get_registry()
        assert classes == [SmilesTab, ManualTab, BatchTab, HistoryTab]

    def test_all_preset_molecules_score_cleanly(self):
        pytest.importorskip("rdkit")
        model = QEPest()
        for preset in constants:
            inp = QEPestInput.from_smiles(preset["value"], name=preset["text"])
            out = model.compute_params(inp)
            assert 0.0 <= out.data.qe_herb <= 1.5
            assert 0.0 <= out.data.qe_fung <= 1.5
            assert 0.0 <= out.data.qe_insect <= 1.5


class TestManualTab:
    def test_on_calculate_computes_exact_scores_and_history_record(self):
        tab = ManualTab()
        tab.fields = {
            "mol_weight": SimpleNamespace(value=240.2127),
            "log_p": SimpleNamespace(value=3.2392),
            "hbond_acceptors": SimpleNamespace(value=5),
            "hbond_donors": SimpleNamespace(value=1),
            "rotatable_bonds": SimpleNamespace(value=4),
            "aromatic_rings": SimpleNamespace(value=1),
        }
        tab.set_results = MagicMock()

        tab._on_calculate()

        tab.set_results.assert_called_once_with(
            {"qe_herb": 0.8511, "qe_fung": 0.6224, "qe_insect": 0.5339}
        )
        tab.results = tab.set_results.call_args[0][0]
        record = tab.build_history_record()
        assert record["type"] == "manual"
        assert "timestamp" in record
        assert record["descriptors"]["mol_weight"] == 240.2127


class TestSmilesTab:
    def test_on_calculate_scores_aspirin(self):
        pytest.importorskip("rdkit")
        tab = SmilesTab()
        tab.input_ref = SimpleNamespace(value="CC(=O)Oc1ccccc1C(=O)O")
        tab.set_results = MagicMock()

        tab._on_calculate()

        tab.set_results.assert_called_once()
        scores = tab.set_results.call_args[0][0]
        assert scores == {"qe_herb": 0.6225, "qe_fung": 0.5928, "qe_insect": 0.4456}

    def test_empty_smiles_notifies_warning(self):
        tab = SmilesTab()
        tab.input_ref = SimpleNamespace(value="")
        with patch("webqepest.pages.smiles_tab.ui.notify") as mock_notify:
            tab._on_calculate()
        mock_notify.assert_called_once()

    def test_copy_current_result_copies_tsv_to_clipboard(self):
        tab = SmilesTab()
        tab.input_ref = SimpleNamespace(value="CC(=O)Oc1ccccc1C(=O)O")
        tab.results = {"qe_herb": 0.6225, "qe_fung": 0.5928, "qe_insect": 0.4456}
        with (
            patch("webqepest.pages.tab.ui.run_javascript") as mock_js,
            patch("webqepest.pages.tab.ui.notify") as mock_notify,
        ):
            tab.copy_current_result()
        mock_js.assert_called_once()
        js_arg = mock_js.call_args[0][0]
        assert "navigator.clipboard.writeText" in js_arg
        assert "0.6225" in js_arg
        mock_notify.assert_called_once_with("Result copied to clipboard", type="positive")


class TestBatchTab:
    def test_display_name_preserves_explicit_name_for_short_smiles(self):
        assert BatchTab._display_name("Aspirin", "CC(=O)Oc1ccccc1C(=O)O") == "Aspirin"
        assert BatchTab._display_name("", "CCO") == "CCO"
        long_smi = "C" * 35
        assert BatchTab._display_name("", long_smi) == ("C" * 30 + "...")

    def test_on_calculate_saves_timestamped_history_and_renders_rows(self):
        pytest.importorskip("rdkit")
        tab = BatchTab()
        tab.textarea_ref = SimpleNamespace(
            value=json.dumps(
                [
                    {"smiles": "CC(=O)Oc1ccccc1C(=O)O", "name": "Aspirin"},
                    {"smiles": "C1=CC(=NC(=C1Cl)C(=O)O)Cl", "name": "Clopyralid"},
                ]
            )
        )
        tab.js_storage = MagicMock()
        tab._render_batch_results = MagicMock()

        tab._on_calculate()

        assert tab.js_storage.save_record.call_count == 2
        saved_first = tab.js_storage.save_record.call_args_list[0][0][0]
        assert saved_first["name"] == "Aspirin"
        assert saved_first["timestamp"]
        rendered_rows = tab._render_batch_results.call_args[0][0]
        assert rendered_rows[0]["name"] == "Aspirin"
        assert rendered_rows[1]["name"] == "Clopyralid"

    def test_invalid_json_notifies_negative(self):
        tab = BatchTab()
        tab.textarea_ref = SimpleNamespace(value="{not valid json")
        with patch("webqepest.pages.batch_tab.ui.notify") as mock_notify:
            tab._on_calculate()
        mock_notify.assert_called_once_with("Invalid JSON format", type="negative")


class TestMainConfig:
    def test_storage_secret_is_not_hardcoded_placeholder(self):
        from webqepest import main as web_main

        assert web_main.storage_secret
        assert web_main.storage_secret != "change-me-to-something-secret"
