registry = [
    'webqepest.pages.smiles_tab.SmilesTab',
    'webqepest.pages.manual_tab.ManualTab',
    'webqepest.pages.batch_tab.BatchTab',
    'webqepest.pages.history_tab.HistoryTab',
]


def get_registry():
    from importlib import import_module

    tabs = []
    for path in registry:
        module_path, class_name = path.rsplit('.', 1)
        module = import_module(module_path)
        tabs.append(getattr(module, class_name))
    return tabs
