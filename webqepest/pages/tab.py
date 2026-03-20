from abc import ABC, abstractmethod

from nicegui import ui


class Tab(ABC):
    def __init__(self, name: str):
        self.name = name
        self.tab = None

    @abstractmethod
    def render(self):
        pass

    def create_tab(self):
        self.tab = ui.tab(self.name)
        return self.tab

    def create_panel(self, tabs):
        with ui.tab_panel(self.tab):
            self.render()