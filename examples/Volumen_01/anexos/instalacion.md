# Installing Odix

Odix is distributed as a Python package and can be installed using the Python package installer, `pip`.

## Requirements

Before installing Odix, make sure that Python is available on your system.

The project requires Python 3.12 or later.

You can check the installed version with:

```bash
python --version
```

On systems where Python is invoked through `python3`, use:

```bash
python3 --version
```

## Installation with pip

Odix can be installed directly from the Python Package Index:

```bash
python -m pip install odix
```

This command installs the package and its required dependencies.

If you use a system with multiple Python installations, make sure that `pip` is associated with the interpreter you intend to use.

## Verifying the installation

After installation, check that the Odix command-line interface is available:

```bash
odix --help
```

The command displays the available operations and their usage.

The `build` command is used to generate a publication from a book configuration:

```bash
odix build book.yml --typus typus.yml
```

## Updating Odix

To install a newer version of the package, use:

```bash
python -m pip install --upgrade odix
```

The installed version can be inspected with:

```bash
python -m pip show odix
```

## Uninstalling Odix

If Odix is no longer required, it can be removed with:

```bash
python -m pip uninstall odix
```

This removes the installed package from the selected Python environment.

## Development installation

Users who want to inspect or modify the source code can obtain the project repository from GitHub:

```bash
git clone https://github.com/jmnavegomez/Odix.git
```

The repository contains the source code, examples and development resources.

For development work, installing the project in editable mode allows changes to the source code to be used without reinstalling the package:

```bash
python -m pip install -e .
```

Development dependencies and additional configuration may be required depending on the tasks being performed.

## Final considerations

Odix generates publication source files. Producing the final PDF therefore requires a compatible LaTeX distribution and the packages specified by the selected Typus configuration.

The installation of LaTeX is independent of the installation of Odix.

Once the required tools are available, the author can configure a book, select a Typus and generate the corresponding publication.