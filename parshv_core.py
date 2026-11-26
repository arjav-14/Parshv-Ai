"""
Parshv AI Core Neural Synthesis Framework
100% Native, Standalone, Self-Contained Neural Engine
Powered exclusively by native neural architecture with ZERO external model package dependencies.
"""

import os
import sys
import logging
import warnings

# Suppress PyTorch internal warnings (RNN dropout, weight_norm deprecations)
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

import torch
import soundfile as sf
import numpy as np

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

# Import strictly from native vendored neural architecture
from parshv_nn import ParshvModel, ParshvPipeline

# Backward compatibility aliases
DhvaniModel = ParshvModel
DhvaniPipeline = ParshvPipeline

__all__ = ["ParshvModel", "ParshvPipeline", "DhvaniModel", "DhvaniPipeline"]
