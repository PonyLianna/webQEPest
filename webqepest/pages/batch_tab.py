from nicegui import ui

from webqepest.pages.tab import Tab


class BatchTab(Tab):
    def __init__(self):
        super().__init__('Batch')
        self.input_ref = None

    def render(self):
        with ui.card().classes('w-full max-w-4xl mx-auto'):
            ui.textarea(placeholder="""[
              {"smiles": "CC(=O)Oc1ccccc1C(=O)O", "name": "Aspirin"},
              {"smiles": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C", "name": "Caffeine"}
            ]""").classes('w-full')

            ui.button("Calculate Batch (SMILES)").classes('self-center')
