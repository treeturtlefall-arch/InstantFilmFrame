"""
InstantFilmFrame - ComfyUI Custom Node
インスタント写真（ポラロイド・チェキ風）の物理フレーム、0〜100の化学現像エミュレーション、
および書き手の個性を表現する余白の手書きキャプション・日付記入ノード。
"""
from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

__version__ = "0.10.0"
WEB_DIRECTORY = "./web"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY", "__version__"]
