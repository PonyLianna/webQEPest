from nicegui import ui
from pythonQEPest import QEPest, QEPestInput

from webqepest.pages.tab import Tab


class ManualTab(Tab):
    def __init__(self):
        super().__init__('Manual')
        self.fields = {}

    def render(self):
        with ui.card().classes('w-full max-w-4xl mx-auto'):
            with ui.grid(columns=3).classes('w-full gap-4'):
                self.fields['mol_weight'] = ui.number(label='Molecular Weight')
                self.fields['log_p'] = ui.number(label='LogP')
                self.fields['hbond_acceptors'] = ui.number(label='H-Bond Acceptors')
                self.fields['hbond_donors'] = ui.number(label='H-Bond Donors')
                self.fields['rotatable_bonds'] = ui.number(label='Rotatable Bonds')
                self.fields['aromatic_rings'] = ui.number(label='Aromatic Rings')

            ui.button(
                text='Calculate',
                on_click=self._on_calculate
            ).classes('self-center')

    def _on_calculate(self):
        try:
            qepest = QEPest()
            qepest_input = QEPestInput(
                name='manual',
                mol_weight=self.fields['mol_weight'].value or 0,
                log_p=self.fields['log_p'].value or 0,
                hbond_acceptors=self.fields['hbond_acceptors'].value or 0,
                hbond_donors=self.fields['hbond_donors'].value or 0,
                rotatable_bonds=self.fields['rotatable_bonds'].value or 0,
                aromatic_rings=self.fields['aromatic_rings'].value or 0,
            )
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
        record['descriptors'] = {key: field.value or 0 for key, field in self.fields.items()}
        return record
