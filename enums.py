from enum import Enum, auto

class AIState(Enum):
    """Defines the possible AI states for an organism."""
    HUNTING = auto()
    FLEEING = auto()
    SEEKING_MATE = auto()
