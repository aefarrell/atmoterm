# AtmoTerm

[![CI](https://github.com/aefarrell/atmoterm/actions/workflows/ci.yml/badge.svg)](https://github.com/aefarrell/atmoterm/actions/workflows/ci.yml)
[![Codecov](https://codecov.io/gh/aefarrell/atmoterm/branch/main/graph/badge.svg)](https://codecov.io/gh/aefarrell/atmoterm)
[![License: MIT](https://img.shields.io/github/license/aefarrell/atmoterm)](https://github.com/aefarrell/atmoterm/blob/main/LICENSE)

![Screenshot of AtmoTerm](screenshot.svg)

AtmoTerm is a terminal interface for monitoring ambient air-quality readings
from a nearby Atmotube Pro. It listens for the device's Bluetooth Low Energy
advertisements and scan responses, then displays the measurements as they
arrive.

## What it displays

- **Ambient readings:** temperature (`°C`), pressure (`mbar`), humidity (`%`),
  and TVOC (`ppb`).
- **Particulate matter:** PM1, PM2.5, and PM10 in a bar chart.
- **Rolling averages:** each displayed value is averaged over its most recent
  10 readings (or fewer when fewer than 10 have arrived).

## Requirements

- Linux with Bluetooth LE and BlueZ available. Device scanning uses Bleak's
  BlueZ backend.
- Python 3.14 or newer
- pipx for a standalone `atmoterm` command, or Poetry 2.x to run from the
  project checkout.
- An Atmotube Pro powered on and nearby. The device must be discoverable under
  the Bluetooth name `ATMOTUBE`.

## Install as a command

Install pipx using your operating system's package manager, then run these
commands from the project directory:

```shell
pipx install --python python3.14 .
pipx ensurepath
```

Open a new shell if pipx updated your `PATH`. You can then launch AtmoTerm from
any directory:

```shell
atmoterm
```

The interface updates as readings arrive. Press **Ctrl+C** to exit.

## Run from the project checkout

To run without installing a standalone command:

```shell
poetry install
poetry run atmoterm
```

You can also launch it as a Python module:

```shell
poetry run python -m atmoterm
```

## Development

Install the test and development dependencies, then run the checks:

```shell
poetry install --with test,dev
poetry run pytest
poetry run ruff check tests
```
