import asyncio
from types import SimpleNamespace

from textual.app import App, ComposeResult
from textual.widgets import Digits, Label

from atmoterm.widgets import AmbientPanel, PMPanel, RollingDigit


class RollingDigitApp(App):
    def compose(self) -> ComposeResult:
        yield RollingDigit("reading", "mbar", window=2)


class AmbientPanelApp(App):
    def compose(self) -> ComposeResult:
        yield AmbientPanel("ambient")


def test_rolling_digit_averages_recent_values() -> None:
    async def check() -> None:
        app = RollingDigitApp()
        async with app.run_test():
            digit = app.query_one("#reading", RollingDigit)
            digit.update_data(10.0)
            digit.update_data(20.0)
            digit.update_data(30.0)

            assert list(digit._data) == [30.0, 20.0]
            assert app.query_one(Digits)._value == "25.0"

    asyncio.run(check())


def test_rolling_digit_aligns_unit_with_bottom_of_digits() -> None:
    async def check() -> None:
        app = RollingDigitApp()
        async with app.run_test():
            digits = app.query_one(Digits)
            unit = app.query_one(Label)
            digit_rows = [
                row
                for row in range(digits.size.height)
                if digits.render_line(row).text.strip()
            ]
            unit_rows = [
                row
                for row in range(unit.size.height)
                if unit.render_line(row).text.strip()
            ]

            assert unit_rows == [max(digit_rows)]

    asyncio.run(check())


def test_pm_panel_averages_data_within_rolling_window(
    monkeypatch,
) -> None:
    panel = PMPanel("pm", max_pm=100, window=2)
    monkeypatch.setattr(panel, "_update_plot", lambda: None)
    monkeypatch.setattr(panel, "_blink_light", lambda: None)

    for value in (1, 3, 9):
        panel.update_data(
            SimpleNamespace(pm1=value, pm2_5=value * 2, pm10=value * 3)
        )

    assert panel.pm_values == [6.0, 12.0, 18.0]
    assert list(panel.pm1_data) == [9, 3]


def test_ambient_panel_forwards_each_measurement() -> None:
    async def check() -> None:
        app = AmbientPanelApp()
        async with app.run_test():
            panel = app.query_one("#ambient", AmbientPanel)
            panel.update_data(
                SimpleNamespace(
                    temperature=22.5,
                    pressure=1013.0,
                    humidity=40.0,
                    tvoc=12.0,
                )
            )

            assert list(panel.query_one("#temp", RollingDigit)._data) == [22.5]
            assert list(panel.query_one("#press", RollingDigit)._data) == [1013.0]
            assert list(panel.query_one("#humid", RollingDigit)._data) == [40.0]
            assert list(panel.query_one("#tvoc", RollingDigit)._data) == [12.0]

    asyncio.run(check())
