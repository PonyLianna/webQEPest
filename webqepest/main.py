#!/usr/bin/env python3
import os
import secrets

import uvicorn
from fastapi import FastAPI
from nicegui import ui

from webqepest.config.registry import get_registry

fastapi_app = FastAPI()


@ui.page("/")
def show():
    with ui.column().classes("items-center w-full gap-6"):
        ui.markdown("""
        ## WebQEPest

        Calculate pesticide properties for molecules
        """)

        instances = [cls() for cls in get_registry()]

        with ui.tabs().classes("w-full max-w-5xl mx-auto justify-center") as tabs:
            for tab in instances:
                tab.create_tab()

        with ui.tab_panels(tabs, value=instances[0].tab).classes(
            "w-full max-w-5xl mx-auto"
        ):
            for page in instances:
                page.create_panel(tabs)


storage_secret = os.getenv("WEBQEPEST_STORAGE_SECRET") or secrets.token_urlsafe(32)
ui.run_with(fastapi_app, storage_secret=storage_secret)

if __name__ == "__main__":
    uvicorn.run(
        "webqepest.main:fastapi_app",
        host="127.0.0.1",
        port=8001,
        log_level="info",
        reload=True,
    )
