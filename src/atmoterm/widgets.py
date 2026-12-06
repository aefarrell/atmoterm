from atmotube import AtmotubeProBLEScanResponse, AtmotubeProBLEAdvertising
from rich.text import Text
from statistics import mean
from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widget import Widget
from textual.widgets import Digits, Label, Static

import collections
import plotext as plt

class BlinkyLight(Static):
    DEFAULT_CSS = """
    BlinkyLight {
        height: 5;
        width: 1;
        color: green;
        content-align: center middle;
        padding-top: 1;
    }
    """

    def __init__(self, id: str, opacity: float = 0.1, duration: float = 5.0) -> None:
        super().__init__("●", id=id)
        self._opacity = opacity
        self._duration = duration

    def on_mount(self) -> None:
        self.styles.opacity = self._opacity

    def blink_light(self) -> None:
        # blink to show that data was just refreshed
        self.styles.animate(
            "opacity",
            value=1.0,
            duration=0.05,
            on_complete=lambda: self.styles.animate("opacity", 
                value=self._opacity, duration=self._duration
            ),
        )

class PMPanel(Widget):
    DEFAULT_CSS = """
    PMPanel{
        layout: horizontal;
        width: 1fr;
        height: 2fr;
    }

    PMPanel BlinkyLight{
        width: 5%;
        height: 100%;
        content-align: left top;
    }

    PMPanel Text{
        width: 95%;
        height: 100%;
        content-align: left middle;
    }
    """
    pm_labels = ["PM 1", "PM 2.5", "PM 10"]
    pm_values = [0.0, 0.0, 0.0]

    def __init__(self, id: str, max_pm: float, window: int = 10) -> None:
        super().__init__(id=id)
        self.max_pm = max_pm
        self.pm1_data = collections.deque(maxlen=window)
        self.pm25_data = collections.deque(maxlen=window)
        self.pm10_data = collections.deque(maxlen=window)

    def compose(self) -> ComposeResult:
        yield BlinkyLight("pm_blinker")
        yield Static(id="pm_bars")

    def on_show(self) -> None:
        self._update_plot()

    def on_resize(self) -> None:
        self._update_plot()

    def update_data(self, packet: AtmotubeProBLEScanResponse) -> None:
        if packet.pm1 is not None:
            self.pm1_data.appendleft(packet.pm1)

        if packet.pm2_5 is not None:
            self.pm25_data.appendleft(packet.pm2_5)

        if packet.pm10 is not None:
            self.pm10_data.appendleft(packet.pm10)

        self.pm_values = [mean(self.pm1_data), mean(self.pm25_data), mean(self.pm10_data)]
        self.query_one("#pm_blinker").blink_light()
        self._update_plot()

    def _update_plot(self) -> None:
        plt.clf()
        plt.simple_bar(self.pm_labels, self.pm_values, width=0.8*self.size.width)
        self.query_one("#pm_bars").update(Text.from_ansi(plt.build()))

class RollingDigit(Widget):
    DEFAULT_CSS = """
    RollingDigit {
        layout: horizontal;
        width: 1fr;
        height: auto;
    }
    RollingDigit Digits {
        padding: 1;
        width: 80%;
        align: right top;
        text-align: right;
    }
    RollingDigit Label {
        width: 20%;
        height: 100%;
        padding-bottom: 2;
        content-align: left bottom;
    }
    """
    def __init__(self, id: str, units: str, window: int = 10) -> None:
        super().__init__(id=id)
        self._data = collections.deque(maxlen=window)
        self._units = units

    def compose(self) -> ComposeResult:
        yield Digits("0")
        yield Label(self._units)

    def update_data(self, value:float) -> None:
        if value is not None:
            self._data.appendleft(value)
            result = f"{mean(self._data):.1f}"
            self.query_one(Digits).update(result)

class AmbientPanel(Widget):
    DEFAULT_CSS = """
    AmbientPanel {
        height: auto;
        align: left top;
    }
    AmbientPanel Horizontal,
    AmbientPanel Vertical {
        height: auto;
    }
    """
    def __init__(self, id: str, window: int = 10) -> None:
        super().__init__(id=id)
        self._data_window = 10

    def compose(self) -> ComposeResult:
        with Horizontal():
            yield BlinkyLight("blinker")
            with Vertical():
                yield RollingDigit("temp", "°C", window=self._data_window)
                yield RollingDigit("press", "mbar", window=self._data_window)
            with Vertical():
                yield RollingDigit("humid", "%", window=self._data_window)
                yield RollingDigit("tvoc", "ppb", window=self._data_window)

    def update_data(self, packet: AtmotubeProBLEAdvertising) -> None:
        self.query_one("#temp").update_data(packet.temperature)
        self.query_one("#press").update_data(packet.pressure)
        self.query_one("#humid").update_data(packet.humidity)
        self.query_one("#tvoc").update_data(packet.tvoc)
        self.query_one("#blinker").blink_light()
