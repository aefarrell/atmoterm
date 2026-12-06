from atmotube import AtmotubeProBLEAdvertising, AtmotubeProBLEScanResponse
from rich.text import Text
from textual.app import App, ComposeResult
from textual.color import Gradient
from textual.containers import Vertical, Horizontal, Center
from textual.widget import Widget
from textual.widgets import Header, Footer, Label, ProgressBar, Static
from textual.reactive import reactive

from .device import collect_data
from .widgets import AmbientPanel, PMPanel, BlinkyLight

import asyncio
import logging
import pyfiglet

class AtmoApp(App):
    """App to display what the Atmotube Pro is measuring"""

    CSS = """
    #content {
        align: center top;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header()
        title_text = pyfiglet.figlet_format("AtmoTerm").rstrip()
        title_rich = Text.from_ansi(title_text)
        title_rich.stylize("bold magenta")
        title_width = max(Text.from_ansi(line).cell_len for line in title_text.splitlines())

        with Vertical(id="content"):
            title = Label(title_rich, id="title")
            title.styles.width = title_width
            title.styles.text_align = "center"
            yield title
            
            ambient_panel = AmbientPanel("amb_panel")
            ambient_panel.styles.width = title_width
            yield ambient_panel

            pm_panel = PMPanel("pm_panel", 10, 10)
            pm_panel.styles.width = title_width
            yield pm_panel

        yield Footer()

    def on_mount(self) -> None:
        self.title = "AtmoTerm"
        self.sub_title = "Most Recent Air Quality"

    def on_ready(self) -> None:
        self.q = asyncio.Queue()
        self.stop_event =  asyncio.Event()
        self.collector = asyncio.create_task(
                collect_data(self.q, self.stop_event)
           )
        self.run_worker(self.update_panels, exclusive=True)

    async def update_panels(self) -> None:
        pm_panel = self.query_one("#pm_panel")
        amb_panel = self.query_one("#amb_panel")
        while True:
            packet = await self.q.get()
            match packet:
                case AtmotubeProBLEScanResponse():
                    pm2_5 = packet.pm2_5
                    if pm2_5 is not None:
                        pm_panel.update_data(packet)
                case AtmotubeProBLEAdvertising():
                    amb_panel.update_data(packet)
                case _:
                    logging.info("Something else")
            self.q.task_done()
