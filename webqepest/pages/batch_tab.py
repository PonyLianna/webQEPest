from nicegui import ui
from pythonQEPest import QEPest, QEPestInput
import json

from webqepest.pages.tab import Tab


class BatchTab(Tab):
    def __init__(self):
        super().__init__('Batch')
        self.textarea_ref = None

    def render(self):
        with ui.card().classes('w-full max-w-4xl mx-auto'):
            self.textarea_ref = ui.textarea(
                placeholder='[\n  {"smiles": "CC(=O)Oc1ccccc1C(=O)O", "name": "Aspirin"},\n  {"smiles": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C", "name": "Caffeine"}\n]'
            ).classes('w-full')

            ui.button(
                text="Calculate Batch (SMILES)",
                on_click=self._on_calculate
            ).classes('self-center')

    def _on_calculate(self):
        try:
            data = json.loads(self.textarea_ref.value or '[]')
            if not data:
                ui.notify('Please enter JSON data', type='warning')
                return

            qepest = QEPest()
            results = []

            for item in data:
                smiles = item.get('smiles')
                name = item.get('name', '')

                if not smiles:
                    continue

                qepest_input = QEPestInput.from_smiles(smiles)
                result = qepest.compute_params(qepest_input)

                results.append({
                    'name': name or smiles,
                    'smiles': smiles,
                    'qe_herb': result.data.qe_herb,
                    'qe_fung': result.data.qe_fung,
                    'qe_insect': result.data.qe_insect,
                })

            self._render_batch_results(results)

        except json.JSONDecodeError:
            ui.notify('Invalid JSON format', type='negative')
        except Exception as e:
            ui.notify(f'Error: {str(e)}', type='negative')

    def _render_batch_results(self, results: list):
        if self.results_container is None:
            self.results_container = ui.card().classes('w-full max-w-4xl mx-auto mt-6')

        with self.results_container:
            ui.label(f'Batch Results ({len(results)} items)').classes('text-lg font-bold mb-4')

            with ui.table(
                columns=[
                    {'name': 'name', 'label': 'Name', 'field': 'name', 'align': 'left'},
                    {'name': 'qe_herb', 'label': 'Herbicide', 'field': 'qe_herb', 'align': 'center'},
                    {'name': 'qe_fung', 'label': 'Fungicide', 'field': 'qe_fung', 'align': 'center'},
                    {'name': 'qe_insect', 'label': 'Insecticide', 'field': 'qe_insect', 'align': 'center'},
                ],
                rows=results,
            ).classes('w-full'):
                pass
