#!/usr/bin/env python3
import uvicorn
from fastapi import FastAPI

from nicegui import app, ui

# This example deliberately creates a separate FastAPI app and runs NiceGUI on top of it using `ui.run_with`.
# Please note that the `app` object from NiceGUI is also a FastAPI app.
# Often it is easier to stick to `ui.run` and use the `@app.get` etc. decorators to add normal FastAPI endpoints.
fastapi_app = FastAPI()


# @fastapi_app.get('/')
# def get_root():
#     return {'message': 'Hello, FastAPI! Browse to /gui to see the NiceGUI app.'}


@ui.page('/')
def show():
    with ui.column().classes('items-center w-full gap-6'):
        ui.label('Hello, NiceGUI!')

        with ui.tabs().classes('w-full max-w-5xl mx-auto justify-center') as tabs:
            one = ui.tab('SMILES')
            two = ui.tab('Manual')
            three = ui.tab('Batch')

        with ui.tab_panels(tabs, value=one).classes('w-full max-w-5xl mx-auto'):
            with ui.tab_panel(one):
                with ui.card().classes('w-full max-w-4xl mx-auto'):
                    i = ui.input(placeholder="Enter SMILES (e.g., CC(=O)Oc1ccccc1C(=O)O)").props('clearable').classes('w-full')
                    with ui.row().classes('w-full justify-center items-center gap-2 flex-wrap'):
                        ui.button(text="Aspirin", on_click=lambda: i.set_value('CC(=O)Oc1ccccc1C(=O)O'))
                        ui.button(text="Ibuprofen", on_click=lambda: i.set_value('CC(C)Cc1ccc(cc1)C(C)C(=O)O'))
                        ui.button(text="Caffeine", on_click=lambda: i.set_value('CN1C=NC2=C1C(=O)N(C(=O)N2C)C'))
                        ui.button(text="Anthracene", on_click=lambda: i.set_value('c1ccc2c(c1)ccc3c2cccc3'))
                        ui.button(text="Diclofenac", on_click=lambda: i.set_value('CC1=CC=C(C=C1)C2=C(C=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F'))
                        ui.button(text="2, 2-DPA", on_click=lambda: i.set_value('Clc1ccc(cc1)C(c2ccc(Cl)cc2)C(=O)O'))


                    ui.button(text="Calculate from SMILES").classes('self-center mt-6')

            with ui.tab_panel(two):
                with ui.card().classes('w-full max-w-4xl mx-auto'):
                    with ui.grid(columns=3).classes('w-full gap-4'):
                        ui.number(label='Molecular Weight')
                        ui.number(label='LogP')
                        ui.number(label='H-Bond Acceptors')
                        ui.number(label='H-Bond Donors')
                        ui.number(label='Rotatable Bonds')
                        ui.number(label='Aromatic Rings')

                    ui.button(text="Calculate").classes('self-center')
            with ui.tab_panel(three):
                with ui.card().classes('w-full max-w-4xl mx-auto'):
                    ui.textarea(placeholder="""[
  {"smiles": "CC(=O)Oc1ccccc1C(=O)O", "name": "Aspirin"},
  {"smiles": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C", "name": "Caffeine"}
]""").classes('w-full')
                    ui.button("Calculate Batch (SMILES)").classes('self-center')

        ui.dark_mode().bind_value(app.storage.user, 'dark_mode')
        ui.checkbox('dark mode').bind_value(app.storage.user, 'dark_mode')


ui.run_with(fastapi_app, storage_secret='change-me-to-something-secret')

if __name__ == '__main__':
    uvicorn.run('webqepest.main1:fastapi_app', host='127.0.0.1', port=8001, log_level='info', reload=True)
