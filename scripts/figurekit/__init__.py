"""Paper-first programmable scene graph, micro-trace contract, and semantic components."""
from .styles import PaperStyle, auto_contrast_ink, lerp_hex
from .instance import load_instance, validate_instance
from .geometry import Anchor, BBox
from .scene import RelationBinding, Scene, SceneNode
from . import components
from . import mpl_bridge
from .components import ConceptState, ContrastPanel, MetricObservation

__all__ = [
    'Anchor',
    'BBox',
    'ConceptState',
    'ContrastPanel',
    'MetricObservation',
    'PaperStyle',
    'RelationBinding',
    'Scene',
    'SceneNode',
    'auto_contrast_ink',
    'components',
    'lerp_hex',
    'load_instance',
    'mpl_bridge',
    'validate_instance',
]
