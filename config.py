"""
Enhanced Configuration for Improved Sign Language Recognition System

This file contains tunable parameters for:
- Feature engineering options
- Model architecture choices
- Training parameters
- Inference settings
- Data augmentation strategies

Modify these settings to experiment with different configurations.
"""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class FeatureConfig:
    """Configuration for feature extraction."""
    
    # Standard landmarks from MediaPipe
    NUM_LANDMARKS_PER_HAND: int = 21
    NUM_HANDS: int = 2
    COORDS_PER_LANDMARK: int = 3
    
    # Base feature dimension (raw landmarks only)
    FEATURE_DIM_BASE: int = 126  # 21 * 2 * 3
    
    # Enhanced features
    INCLUDE_VELOCITY: bool = True           # Add frame-to-frame motion
    INCLUDE_ACCELERATION: bool = True       # Add velocity change
    INCLUDE_HAND_SHAPE: bool = True         # Add hand configuration features
    INCLUDE_DISPLACEMENT: bool = False      # Add hand center displacement
    
    # Computed feature dimensions
    @property
    def FEATURE_DIM_WITH_DYNAMICS(self) -> int:
        """Feature dimension with velocity and acceleration."""
        if self.INCLUDE_VELOCITY and self.INCLUDE_ACCELERATION:
            return self.FEATURE_DIM_BASE * 3  # position + velocity + accel
        elif self.INCLUDE_VELOCITY:
            return self.FEATURE_DIM_BASE * 2
        else:
            return self.FEATURE_DIM_BASE
    
    @property
    def FEATURE_DIM_TOTAL(self) -> int:
        """Total feature dimension with all enhancements."""
        dims = self.FEATURE_DIM_WITH_DYNAMICS
        if self.INCLUDE_HAND_SHAPE:
            dims += 6  # 3 features per hand
        if self.INCLUDE_DISPLACEMENT:
            dims += 6  # 3 per hand
        return dims


@dataclass(frozen=True)
class SequenceConfig:
    """Configuration for sequence processing."""
    
    # Temporal parameters
    SEQ_LEN: int = 120  # Frames per sequence
    FPS: int = 30      # Expected video frame rate
    
    @property
    def SECONDS_PER_SEQUENCE(self) -> float:
        """Duration of a sequence in seconds."""
        return self.SEQ_LEN / self.FPS


@dataclass(frozen=True)
class ModelConfig:
    """Configuration for model selection and parameters."""
    
    # Architecture choice
    ARCHITECTURE: Literal['bilstm_attention', 'gru_residual', 'transformer', '3d_cnn'] = 'bilstm_attention'
    
    # Model hyperparameters
    LSTM_UNITS_1: int = 128  # First LSTM layer size
    LSTM_UNITS_2: int = 64   # Second LSTM layer size
    GRU_UNITS: int = 128     # GRU units
    TRANSFORMER_HEADS: int = 4  # Attention heads
    TRANSFORMER_DIM: int = 64   # Embedding dimension
    
    # Regularization
    DROPOUT_RATE: float = 0.3
    DROPOUT_DENSE: float = 0.2
    DROPOUT_OUTPUT: float = 0.1
    
    # Initialization
    KERNEL_REGULARIZER: str = None  # Options: None, 'l1', 'l2'
    L2_PENALTY: float = 1e-4


@dataclass(frozen=True)
class TrainingConfig:
    """Configuration for training pipeline."""
    
    # Data augmentation
    USE_AUGMENTATION: bool = True
    AUGMENTATION_TYPES: tuple = ('noise', 'time_stretch', 'dropout')  # Types to use
    AUGMENTATION_PROBABILITY: float = 0.5  # Probability of augmenting each sample
    NOISE_STD: float = 0.05  # Gaussian noise standard deviation
    TIME_STRETCH_RANGE: tuple = (0.8, 1.2)  # ±20% speed variation
    DROPOUT_PROB: float = 0.1  # Frame dropout probability
    
    # Class balancing
    USE_CLASS_WEIGHTS: bool = True
    BALANCE_MINORITY: bool = True  # Over-sample minority classes
    MIN_SAMPLES_PER_CLASS: int = 20  # Minimum samples for each class
    
    # Training parameters
    BATCH_SIZE: int = 16
    LEARNING_RATE: float = 1e-3
    LEARNING_RATE_DECAY: float = 0.5  # Multiply LR by this on plateau
    EPOCHS: int = 100
    PATIENCE: int = 15  # Early stopping patience
    VALIDATION_SPLIT: float = 0.2
    
    # Optimization
    OPTIMIZER: str = 'adam'  # Options: 'adam', 'sgd', 'rmsprop'
    LOSS_FUNCTION: str = 'sparse_categorical_crossentropy'
    METRIC: str = 'accuracy'


@dataclass(frozen=True)
class InferenceConfig:
    """Configuration for real-time inference."""
    
    # Buffering
    MIN_FRAMES_FOR_PREDICTION: int = 60  # Start predictions after this many frames
    BUFFER_SIZE: int = 120  # Maximum frames to keep in buffer
    PREDICTION_STRIDE: int = 10  # Make predictions every N frames
    
    # Confidence thresholding
    BASE_CONFIDENCE_THRESHOLD: float = 0.65
    DYNAMIC_THRESHOLD: bool = True  # Adjust threshold by gesture phase
    
    THRESHOLD_STATIC: float = 0.70
    THRESHOLD_MOTION: float = 0.60
    THRESHOLD_ACCELERATING: float = 0.60
    THRESHOLD_DECELERATING: float = 0.65
    THRESHOLD_STARTING: float = 0.50
    
    # Voting
    VOTE_WINDOW_SIZE: int = 20  # How many recent predictions to vote over
    VOTE_THRESHOLD: int = 12  # Minimum votes to confirm gesture
    
    # Motion detection
    MOTION_DETECTION: bool = True
    MOTION_WINDOW: int = 10  # Window for computing motion
    MOTION_THRESHOLD_STATIC: float = 0.01
    MOTION_THRESHOLD_HIGH: float = 0.1
    
    # Gesture phase detection
    PHASE_DETECTION: bool = True
    PHASE_WINDOW: int = 30  # Frames to analyze for phase


@dataclass(frozen=True)
class CameraConfig:
    """Configuration for camera input."""
    
    # Camera settings
    CAMERA_INDEX: int = 0
    FRAME_WIDTH: int = 1280
    FRAME_HEIGHT: int = 720
    FPS: int = 30
    
    # MediaPipe hands detection
    STATIC_IMAGE_MODE: bool = False
    MAX_NUM_HANDS: int = 2
    MODEL_COMPLEXITY: int = 1  # 0=lite, 1=full
    MIN_DETECTION_CONFIDENCE: float = 0.6
    MIN_TRACKING_CONFIDENCE: float = 0.6
    
    # Display
    SHOW_HAND_LANDMARKS: bool = True
    SHOW_CONFIDENCE: bool = True
    SHOW_PHASE: bool = True
    SHOW_MOTION: bool = True


@dataclass(frozen=True)
class DatasetConfig:
    """Configuration for dataset handling."""
    
    # Dataset paths (relative to project root)
    SEQUENCES_DIR: str = "./processed_dataset_hands_only/sequences"
    VISUALIZATIONS_DIR: str = "./processed_dataset_hands_only/visualizations"
    MODELS_DIR: str = "./models"
    
    # Train/test split
    TEST_SIZE: float = 0.2
    RANDOM_STATE: int = 42
    STRATIFIED: bool = True
    
    # Validation
    VALIDATE_SEQUENCES: bool = True
    REQUIRE_MIN_FRAMES: int = 20
    SKIP_INCOMPLETE: bool = True


# ============================================================================
# PRESET CONFIGURATIONS
# ============================================================================

class PresetConfigs:
    """Pre-configured setups for different scenarios."""
    
    @staticmethod
    def fast_inference():
        """Optimized for speed (real-time on CPU)."""
        return {
            'model': ModelConfig(ARCHITECTURE='gru_residual'),
            'feature': FeatureConfig(INCLUDE_DISPLACEMENT=False),
            'inference': InferenceConfig(MIN_FRAMES_FOR_PREDICTION=40),
        }
    
    @staticmethod
    def high_accuracy():
        """Optimized for accuracy (best results)."""
        return {
            'model': ModelConfig(ARCHITECTURE='transformer'),
            'feature': FeatureConfig(
                INCLUDE_VELOCITY=True,
                INCLUDE_ACCELERATION=True,
                INCLUDE_HAND_SHAPE=True,
                INCLUDE_DISPLACEMENT=True
            ),
            'training': TrainingConfig(
                USE_AUGMENTATION=True,
                BATCH_SIZE=8,
                EPOCHS=150,
                PATIENCE=20
            ),
        }
    
    @staticmethod
    def balanced():
        """Balanced for accuracy and speed (recommended)."""
        return {
            'model': ModelConfig(ARCHITECTURE='bilstm_attention'),
            'feature': FeatureConfig(
                INCLUDE_VELOCITY=True,
                INCLUDE_ACCELERATION=True,
                INCLUDE_HAND_SHAPE=True,
                INCLUDE_DISPLACEMENT=False
            ),
            'training': TrainingConfig(
                USE_AUGMENTATION=True,
                BATCH_SIZE=16,
                EPOCHS=100,
                PATIENCE=15
            ),
        }
    
    @staticmethod
    def motion_specific():
        """Optimized for dynamic/motion-based gestures."""
        return {
            'model': ModelConfig(ARCHITECTURE='3d_cnn'),
            'feature': FeatureConfig(
                INCLUDE_VELOCITY=True,
                INCLUDE_ACCELERATION=True,
                INCLUDE_HAND_SHAPE=False
            ),
            'inference': InferenceConfig(
                BASE_CONFIDENCE_THRESHOLD=0.60,
                DYNAMIC_THRESHOLD=True
            ),
        }


# ============================================================================
# DEFAULT CONFIGURATION
# ============================================================================

# Create default instances with recommended settings
FEATURES = FeatureConfig()
SEQUENCE = SequenceConfig()
MODEL = ModelConfig()
TRAINING = TrainingConfig()
INFERENCE = InferenceConfig()
CAMERA = CameraConfig()
DATASET = DatasetConfig()

# ============================================================================
# LEGACY / PIPELINE ADAPTER
# ============================================================================
# This allows older scripts (like dashboard_app.py and preprocessing.py) 
# to easily import CFG without breaking.

class CFG:
    SEQ_LEN = SEQUENCE.SEQ_LEN
    # Changed to BASE (126) to perfectly match your saved sign_language_model.h5
    FEATURE_DIM = FEATURES.FEATURE_DIM_BASE
    NUM_HANDS = FEATURES.NUM_HANDS
    NUM_LANDMARKS_PER_HAND = FEATURES.NUM_LANDMARKS_PER_HAND

if __name__ == "__main__":
    print("Enhanced Configuration System")
    print("=" * 60)
    
    print("\n1. Default Configuration (Balanced):")
    print(f"  Architecture: {MODEL.ARCHITECTURE}")
    print(f"  Feature dimension: {FEATURES.FEATURE_DIM_TOTAL}")
    print(f"  Batch size: {TRAINING.BATCH_SIZE}")
    print(f"  Epochs: {TRAINING.EPOCHS}")
    print(f"  Learning rate: {TRAINING.LEARNING_RATE}")
    
    print("\n2. Available Presets:")
    print("  - fast_inference(): Speed-optimized")
    print("  - high_accuracy(): Accuracy-optimized")
    print("  - balanced(): Recommended (default)")
    print("  - motion_specific(): Dynamic gesture-optimized")
    
    print("\n3. Quick Switch Example:")
    print("  from config_improved import PresetConfigs")
    print("  config = PresetConfigs.high_accuracy()")
    
    print("\n4. Custom Configuration:")
    print("  Modify any parameter above and create custom dataclasses")
    
    print("\n✓ Configuration system ready!")
