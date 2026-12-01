from nicegui import ui

from webqepest.pages.tab import Tab


class HistoryTab(Tab):
    def __init__(self):
        super().__init__('History')
        self.history_items = []

    def render(self):
        with ui.card().classes('w-full max-w-4xl mx-auto'):
            with ui.row().classes('w-full justify-between items-center'):
                ui.label('Browser history').classes('text-lg font-bold')
                with ui.row().classes('gap-2'):
                    ui.button('Refresh', on_click=self.refresh_history)
                    ui.button('Export JSON', on_click=self.js_storage.export_json)
                    ui.button('Clear history', on_click=self.clear_history, color='secondary')

        self.render_history_list()
        ui.timer(0.1, self.refresh_history, once=True)

    async def refresh_history(self):
        self.history_items = await self.js_storage.load_history()
        self.render_history_list.refresh()

    @ui.refreshable
    def render_history_list(self):
        with ui.column().classes('w-full max-w-4xl mx-auto gap-3'):
            if not self.history_items:
                with ui.card().classes('w-full'):
                    ui.label('History is empty').classes('text-gray-500')
                return

            for index, item in enumerate(self.history_items):
                self._render_history_item(index, item)

    def _render_history_item(self, index: int, item: dict):
        result = item.get('result', {})
        with ui.card().classes('w-full'):
            with ui.row().classes('w-full justify-between items-start'):
                with ui.column().classes('gap-1'):
                    ui.label(item.get('name') or item.get('type', 'entry').title()).classes('font-medium')
                    if item.get('smiles'):
                        ui.label(item['smiles']).classes('text-xs text-gray-600 break-all')
                    if item.get('timestamp'):
                        ui.label(item['timestamp']).classes('text-xs text-gray-500')
                timestamp = item.get('timestamp', '')
                ui.button(
                    'Delete',
                    on_click=lambda _=None, ts=timestamp: self.delete_item(ts),
                    color='secondary',
                ).props('flat')

            with ui.row().classes('w-full gap-4 mt-3'):
                self._render_result_card('Herbicide', float(result.get('qe_herb', 0)), '#dcfce7', '#16a34a')
                self._render_result_card('Fungicide', float(result.get('qe_fung', 0)), '#dbeafe', '#2563eb')
                self._render_result_card('Insecticide', float(result.get('qe_insect', 0)), '#fef3c7', '#d97706')

    async def delete_item(self, item):
        await self.js_storage.delete_item(item)
        await self.refresh_history()

    def clear_history(self):
        self.js_storage.clear()
        self.history_items = []
        self.render_history_list.refresh()
