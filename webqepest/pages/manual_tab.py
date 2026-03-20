from nicegui import ui

from webqepest.pages.tab import Tab


class ManualTab(Tab):
    def __init__(self):
        super().__init__('Manual')
        self.input_ref = None

    def render(self):
        with ui.card().classes('w-full max-w-4xl mx-auto'):
            with ui.grid(columns=3).classes('w-full gap-4'):
                ui.number(label='Molecular Weight')
                ui.number(label='LogP')
                ui.number(label='H-Bond Acceptors')
                ui.number(label='H-Bond Donors')
                ui.number(label='Rotatable Bonds')
                ui.number(label='Aromatic Rings')

            ui.button(text="Calculate").classes('self-center')
