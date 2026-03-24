import json

from nicegui import ui


class JSStorage:
    def __init__(self):
        self.key = 'qepest_history'

    def save_record(self, record: dict):
        ui.run_javascript(f"""
        const KEY = '{self.key}';
        
        const history = JSON.parse(localStorage.getItem(KEY) || '[]');
        history.unshift({json.dumps(record, default=str)});
        localStorage.setItem(KEY, JSON.stringify(history.slice(0, 100)));
        
        console.log('save_record', '{self.key}', JSON.stringify(JSON.parse(localStorage.getItem(KEY) || '[]')));
        """)

    async def load_history(self) -> list:
        result = await ui.run_javascript(f"""
        const KEY = '{self.key}';
        return JSON.parse(localStorage.getItem(KEY) || '[]');
        
        console.log('load_history', '{self.key}', JSON.stringify(JSON.parse(localStorage.getItem(KEY) || '[]')));
        """)
        return result or []

    def clear(self):
        ui.run_javascript(f"""
        const KEY = '{self.key}';
        localStorage.removeItem(KEY);
        
        console.log('clear', KEY, JSON.stringify(JSON.parse(localStorage.getItem(KEY) || '[]')));
        """)

    # async def delete_item(self, index: int):
    #     await ui.run_javascript(f"""
    #     const KEY = '{self.key}';
    #     const history = JSON.parse(localStorage.getItem(KEY) || '[]');
    #     history.splice({index}, 1);
    #     localStorage.setItem(KEY, JSON.stringify(history));
    #
    #     return true;
    #
    #     console.log('delete_item', KEY, JSON.stringify(history));
    #     """)

    async def delete_item(self, timestamp: str):
        return await self.delete_items([timestamp])

    async def delete_items(self, timestamps: list[str]):
        timestamps_json = json.dumps(timestamps)
        return await ui.run_javascript(f"""
        const KEY = '{self.key}';
        const json_delete = {timestamps_json};
        const history = JSON.parse(localStorage.getItem(KEY) || '[]');
        const filtered = history.filter((el) => !json_delete.includes(el.timestamp));
        localStorage.setItem(KEY, JSON.stringify(filtered));
        """)

    def export_json(self):
        ui.run_javascript(f"""
        const KEY = '{self.key}';
        const history = JSON.parse(localStorage.getItem(KEY) || '[]');
        const blob = new Blob([JSON.stringify(history, null, 2)], {{type: 'application/json'}});
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'qepest_history.json';
        a.click();
        URL.revokeObjectURL(url);
        """)
