"""FIFA Player Database & Analysis package."""

from .data import Player, load_players, default_data_path

__all__ = ["Player", "load_players", "default_data_path"]
__version__ = "2.0.0"
