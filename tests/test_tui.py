import asyncio
from unittest.mock import AsyncMock

import pyfiglet
from rich.text import Text

from atmoterm import tui
from atmoterm.widgets import AmbientPanel, PMPanel


def test_banner_and_panels_fit_and_center(monkeypatch) -> None:
    monkeypatch.setattr(tui, "collect_data", AsyncMock(return_value=None))

    async def check() -> None:
        app = tui.AtmoApp()
        async with app.run_test(size=(80, 24)):
            title = app.query_one("#title")
            ambient = app.query_one("#amb_panel", AmbientPanel)
            pm = app.query_one("#pm_panel", PMPanel)
            expected_width = max(
                Text.from_ansi(line).cell_len
                for line in pyfiglet.figlet_format("AtmoTerm").rstrip().splitlines()
            )

            assert title.size.width == ambient.size.width == pm.size.width
            assert title.size.width == expected_width
            assert title.region.x == ambient.region.x == pm.region.x
            assert ambient.region.y + ambient.size.height <= pm.region.y
            assert pm.region.y + pm.size.height <= 23

            for child in ambient.walk_children():
                assert child.region.x >= ambient.region.x
                assert child.region.y >= ambient.region.y
                assert child.region.x + child.size.width <= (
                    ambient.region.x + ambient.size.width
                )
                assert child.region.y + child.size.height <= (
                    ambient.region.y + ambient.size.height
                )

            plot_lines = app.query_one("#pm_bars").render().plain.splitlines()
            assert len(plot_lines) <= pm.size.height
            assert all(len(line) <= pm.size.width for line in plot_lines)

    asyncio.run(check())
