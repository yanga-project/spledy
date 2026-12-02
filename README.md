# SPLED: Software Product Line Engineering Demo

This demo repository contains a tiny but fully fledged [SPL](https://en.wikipedia.org/wiki/Software_product_line) for SW development. It is capable of holding a set of software modules that are differently used and configured among the variants. The build environment is based on [YANGA](https://github.com/cuinixam/yanga).

[![CI](https://github.com/cuinixam/spled/actions/workflows/test.yml/badge.svg)](https://github.com/cuinixam/spled/actions/workflows/test.yml)

Documentation: <https://yanga-project.dev/spledy/>

## Start developing

### Windows (PowerShell)

For installing the dependencies run:

```powershell
.\build.ps1 -install
```

To build a variant from the command line run:

```powershell
.\yanga.ps1 run
```

It is recommended to start VS Code using the `build.ps1` script to make sure all dependencies and environment variables are properly configured.

```powershell
.\build.ps1 -startVSCode
```

### Linux/Unix (Bash)

Install pypeline runner and create virtual environment:

```bash
pip install pipx
pipx install pypeline-runner
pypeline run --config-file yanga.yaml --step CreateVEnv --single
```

Activate the virtual environemt and run `yanga`:

```bash
source .venv/bin/activate
yanga run
```

### Devcontainer

The devcontainer has all dependencies pre-installed (including yanga). Simply run:

```bash
yanga run
```

Driving the same image from the terminal (podman on macOS, a local yanga under test) is in [doc/how-to/build-in-a-container.md](doc/how-to/build-in-a-container.md).

Building the SPL overview page from the built variants is in [doc/how-to/build-the-spl-overview.md](doc/how-to/build-the-spl-overview.md).

How every push to `develop` publishes the overview to <https://yanga-project.dev/spledy/> is in [doc/how-to/publish-the-spl-overview.md](doc/how-to/publish-the-spl-overview.md).

What to do when a macOS host build stops with `ld: tapi error: malformed file` is in [doc/how-to/fix-the-macos-tapi-error.md](doc/how-to/fix-the-macos-tapi-error.md).

What the Traceability Report page of a report shows and which rules it checks is in [doc/how-to/check-traceability.md](doc/how-to/check-traceability.md).

How to use each platform (the Python shared library, the Zephyr simulator, flashing the ESP32-H2) is in [doc/platforms](doc/platforms/index.md).

## Credits

The original implementation of this demo using [SPL Core](https://github.com/avengineers/spl-core) CMake modules can be found [here](https://github.com/avengineers/SPLed).
