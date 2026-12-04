# Odix - Open-source publishing system for technical books
# Copyright (C) 2026 José Manuel Naveiro
#
# This file is part of Odix.
#
# Odix is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.

from dataclasses import dataclass


@dataclass
class BibliographyEntry:
    """Represents a bibliographic entry."""

    key: str
    entry_type: str
    fields: dict[str, str]
