from nicegui import ui

from webqepest.config.constants import constants
from webqepest.pages.tab import Tab


class SmilesTab(Tab):
    def __init__(self):
        super().__init__('SMILES')
        self.input_ref = None

    def render(self):
        with ui.card().classes('w-full max-w-4xl mx-auto'):
            self.input_ref = ui.input(placeholder="Enter SMILES (e.g., CC(=O)Oc1ccccc1C(=O)O)").props('clearable').classes('w-full')
            with ui.row().classes('w-full justify-center items-center gap-2 flex-wrap'):
                for r in constants:
                    ui.button(text=r['text'], on_click=lambda v=r["value"]: self.input_ref.set_value(v))

            ui.button(text="Calculate from SMILES").classes('self-center mt-6')