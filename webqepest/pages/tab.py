from abc import ABC, abstractmethod

from nicegui import ui


class Tab(ABC):
    def __init__(self, name: str):
        self.name = name
        self.tab = None
        self.results_container = None
        self.results = {}

    @abstractmethod
    def render(self):
        pass

    def create_tab(self):
        self.tab = ui.tab(self.name)
        return self.tab

    def create_panel(self, tabs):
        with ui.tab_panel(self.tab if self.tab else self.name):
            self.render()


    def render_results(self):
        if not self.results:
            return

        if self.results_container is None:
            self.results_container = ui.card().classes('w-full max-w-4xl mx-auto mt-6')
            with self.results_container:
                ui.button(text="Clear results", on_click=self.clear_results)

        with self.results_container:
            ui.label('Results').classes('text-lg font-bold mb-2')

            with ui.row().classes('w-full justify-center gap-6'):
                self._render_result_card('Herbicide', self.results.get('qe_herb', 0), '#dcfce7', '#16a34a')
                self._render_result_card('Fungicide', self.results.get('qe_fung', 0), '#dbeafe', '#2563eb')
                self._render_result_card('Insecticide', self.results.get('qe_insect', 0), '#fef3c7', '#d97706')

    def _render_result_card(self, label: str, value: float, bg_color: str, text_color: str):
        with ui.card().classes(f'p-6 text-center').style(f'background-color: {bg_color}'):
            ui.label(label).classes('text-sm text-gray-600 mb-1')
            ui.label(f'{value:.3f}').classes('text-2xl font-bold').style(f'color: {text_color}')

    def set_results(self, results: dict):
        self.results = results
        self.render_results()

    def clear_results(self):
        self.results = {}
        if self.results_container:
            self.results_container.delete()
            self.results_container = None
