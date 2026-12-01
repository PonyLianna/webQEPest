from abc import ABC, abstractmethod
from datetime import datetime
import json

from nicegui import ui

from webqepest.javascript.js_storage import JSStorage


class Tab(ABC):
    def __init__(self, name: str):
        self.name = name
        self.tab = None
        self.results_container = None
        self.results = {}
        self.js_storage = JSStorage()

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
        else:
            self.results_container.clear()

        with self.results_container:
            ui.label('Results').classes('text-lg font-bold mb-2')

            with ui.row().classes('w-full justify-center gap-6'):
                self._render_result_card('Herbicide', self.results.get('qe_herb', 0), '#dcfce7', '#16a34a')
                self._render_result_card('Fungicide', self.results.get('qe_fung', 0), '#dbeafe', '#2563eb')
                self._render_result_card('Insecticide', self.results.get('qe_insect', 0), '#fef3c7', '#d97706')

            with ui.row().classes('w-full justify-center gap-3 mt-4'):
                ui.button('Copy result', on_click=self.copy_current_result, color='secondary')
                ui.button('Save to history', on_click=self.save_current_result)
                ui.button('Clear results', on_click=self.clear_results, color='secondary')

    def _render_result_card(self, label: str, value: float, bg_color: str, text_color: str):
        with ui.card().classes('p-6 text-center').style(f'background-color: {bg_color}'):
            ui.label(label).classes('text-sm text-gray-600 mb-1')
            ui.label(f'{value:.3f}').classes('text-2xl font-bold').style(f'color: {text_color}')

    def set_results(self, results: dict):
        self.results = results
        self.render_results()

    def build_history_record(self) -> dict:
        return {
            'type': self.name.lower(),
            'name': f'{self.name} calculation',
            'result': self.results,
            'timestamp': datetime.now().isoformat(timespec='seconds'),
        }

    def copy_current_result(self):
        if not self.results:
            ui.notify('No results to copy', type='warning')
            return
        record = self.build_history_record()
        label = (
            f"{record['name']} ({record['smiles']})"
            if record.get('smiles')
            else record['name']
        )
        text = (
            "Name\tQEH\tQEF\tQEI\n"
            f"{label}\t{float(self.results.get('qe_herb', 0)):.4f}\t"
            f"{float(self.results.get('qe_fung', 0)):.4f}\t"
            f"{float(self.results.get('qe_insect', 0)):.4f}"
        )
        ui.run_javascript(f"navigator.clipboard.writeText({json.dumps(text)});")
        ui.notify('Result copied to clipboard', type='positive')

    def save_current_result(self):
        if not self.results:
            ui.notify('No results to save', type='warning')
            return
        self.js_storage.save_record(self.build_history_record())
        ui.notify('Saved to browser history', type='positive')

    def clear_results(self):
        self.results = {}
        if self.results_container:
            self.results_container.delete()
            self.results_container = None
