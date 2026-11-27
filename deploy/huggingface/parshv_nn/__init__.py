"""
Parshv Neural Network Architecture (parshv_nn)
100% Self-Contained, Proprietary Neural Speech Synthesis Architecture.
Zero external library dependencies.
"""

from loguru import logger
logger.disable("parshv_nn")

from .model import DhvaniModel as ParshvModel
from .pipeline import DhvaniPipeline as ParshvPipeline

# Backward compatibility alias
DhvaniModel = ParshvModel
DhvaniPipeline = ParshvPipeline

__all__ = ["ParshvModel", "ParshvPipeline", "DhvaniModel", "DhvaniPipeline"]
