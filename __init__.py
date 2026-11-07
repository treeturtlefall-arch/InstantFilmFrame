"""
InstantFilmFrame - ComfyUI Custom Node
Simulates authentic instant film physical frames, 0-100 photochemical development emulation,
and expressive handwritten margin captions with pen ink physics.
"""
from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

__version__ = "1.2.0"
WEB_DIRECTORY = "./web"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY", "__version__"]
