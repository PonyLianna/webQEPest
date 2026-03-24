from nicegui import ui
from pythonQEPest import QEPest, QEPestInput

from webqepest.config.constants import constants
from webqepest.pages.tab import Tab


class SmilesTab(Tab):
    def __init__(self):
        super().__init__('SMILES')
        self.input_ref = None

    def render(self):
        with ui.card().classes('w-full max-w-4xl mx-auto'):
            self.input_ref = ui.input(
                placeholder='Enter SMILES (e.g., CC(=O)Oc1ccccc1C(=O)O)'
            ).props('clearable').classes('w-full')

            with ui.row().classes('w-full justify-center items-center gap-2 flex-wrap'):
                for preset in constants:
                    ui.button(
                        text=preset['text'],
                        on_click=lambda value=preset['value']: self.input_ref.set_value(value)
                    )

            ui.button(
                text='Calculate from SMILES',
                on_click=self._on_calculate
            ).classes('self-center mt-6')

    def _on_calculate(self):
        smiles = self.input_ref.value
        if not smiles:
            ui.notify('Please enter a SMILES string', type='warning')
            return

        try:
            qepest = QEPest()
            qepest_input = QEPestInput.from_smiles(smiles)
            result = qepest.compute_params(qepest_input)

            self.set_results({
                'qe_herb': result.data.qe_herb,
                'qe_fung': result.data.qe_fung,
                'qe_insect': result.data.qe_insect,
            })
        except Exception as e:
            ui.notify(f'Error: {str(e)}', type='negative')

    def build_history_record(self) -> dict:
        record = super().build_history_record()
        record['smiles'] = self.input_ref.value or ''
        return record
