"""SI Foundations Continuity Guard — ROS 2 package (Origin | Continuum).

Author: Alyssa Solen
Source line: Alyssa Solen -> SI Foundations -> Origin | Continuum
"""

from .validator_bridge import (
    ANCHORED,
    ContinuityGuardEngine,
    IDENTITY_DRIFT,
    REACTIVATION_ONLY,
    VALID_CONTINUATION,
    load_validator_module,
)

__version__ = "0.1.0"
__all__ = [
    "ANCHORED",
    "ContinuityGuardEngine",
    "IDENTITY_DRIFT",
    "REACTIVATION_ONLY",
    "VALID_CONTINUATION",
    "load_validator_module",
]
