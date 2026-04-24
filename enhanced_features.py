"""
Enhanced Feature Engineering for Sign Language Recognition

Extracts temporal and morphological features from hand landmarks:
- Velocity (frame-to-frame motion)
- Acceleration (change in velocity)
- Hand shape descriptors (finger spread, openness)
- Displacement vectors

This module transforms raw landmarks into richer feature representations
that capture both static hand configurations and dynamic motion patterns.
"""

import numpy as np
from typing import Tuple, Dict


def extract_velocity_acceleration(landmarks_sequence: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute velocity and acceleration from landmarks sequence.
    
    Args:
        landmarks_sequence: np.ndarray of shape (T, 126) - landmark features over time
        
    Returns:
        velocity: np.ndarray of shape (T, 126) - frame-to-frame change
        acceleration: np.ndarray of shape (T, 126) - velocity change
    """
    position = landmarks_sequence.copy()
    T, F = position.shape
    
    # Velocity: difference between consecutive frames
    velocity = np.zeros_like(position)
    velocity[1:] = position[1:] - position[:-1]
    velocity[0] = velocity[1]  # Forward fill first frame
    
    # Acceleration: change in velocity
    acceleration = np.zeros_like(velocity)
    acceleration[1:] = velocity[1:] - velocity[:-1]
    acceleration[0] = acceleration[1]
    
    return velocity, acceleration


def extract_hand_shape_features(landmarks_sequence: np.ndarray) -> np.ndarray:
    """
    Extract hand shape descriptors that indicate hand configuration.
    
    Features:
    - Finger spread (distance of fingertips from wrist)
    - Hand openness (variance in z-coordinates)
    - Finger angle diversity (angular spread)
    
    Args:
        landmarks_sequence: np.ndarray of shape (T, 126)
        
    Returns:
        shape_features: np.ndarray of shape (T, 6) - 3 features per hand
    """
    T = landmarks_sequence.shape[0]
    landmarks_reshaped = landmarks_sequence.reshape(T, 2, 21, 3)
    
    shape_features = np.zeros((T, 6), dtype=np.float32)
    
    for t in range(T):
        feature_idx = 0
        
        for hand_idx in range(2):
            hand = landmarks_reshaped[t, hand_idx]  # (21, 3)
            
            # Landmark indices: 0=wrist, 4/8/12/16/20=fingertips, 9=palm_center
            wrist = hand[0]
            finger_tips = hand[[4, 8, 12, 16, 20]]
            palm_center = hand[9]
            
            # Feature 1: Finger spread
            finger_distances = np.array([
                np.linalg.norm(tip - wrist) for tip in finger_tips
            ])
            finger_spread = np.mean(finger_distances)
            shape_features[t, feature_idx] = finger_spread
            feature_idx += 1
            
            # Feature 2: Hand openness (z-variance)
            z_variance = np.var(hand[:, 2])
            shape_features[t, feature_idx] = z_variance
            feature_idx += 1
            
            # Feature 3: Finger angle diversity
            angles = []
            for tip in finger_tips:
                vec = tip[:2] - palm_center[:2]
                angle = np.arctan2(vec[1], vec[0])
                angles.append(angle)
            
            angle_spread = np.max(angles) - np.min(angles)
            shape_features[t, feature_idx] = angle_spread
            feature_idx += 1
    
    return shape_features


def extract_hand_displacement(landmarks_sequence: np.ndarray) -> Dict[str, np.ndarray]:
    """
    Compute hand center displacement and scale changes.
    
    Distinguishes between body movement and gesture movement.
    
    Args:
        landmarks_sequence: np.ndarray of shape (T, 126)
        
    Returns:
        dict with keys:
        - 'left_displacement': (T, 3) displacement of left hand
        - 'right_displacement': (T, 3) displacement of right hand
        - 'left_scale_change': (T,) scale change of left hand
        - 'right_scale_change': (T,) scale change of right hand
    """
    T = landmarks_sequence.shape[0]
    landmarks_reshaped = landmarks_sequence.reshape(T, 2, 21, 3)
    
    results = {}
    hands_names = ['left', 'right']
    
    for hand_idx in range(2):
        hand_name = hands_names[hand_idx]
        hand_seq = landmarks_reshaped[:, hand_idx, :, :]  # (T, 21, 3)
        
        # Hand center: average of wrist (0) and palm center (9)
        hand_center = (hand_seq[:, 0, :] + hand_seq[:, 9, :]) / 2  # (T, 3)
        
        # Displacement from previous frame
        displacement = np.zeros((T, 3), dtype=np.float32)
        displacement[1:] = np.diff(hand_center, axis=0)
        
        # Hand scale: distance between finger tips (landmarks 8 and 12)
        scale = np.linalg.norm(
            hand_seq[:, 8, :] - hand_seq[:, 12, :],
            axis=1
        )  # (T,)
        
        # Scale change: derivative
        scale_change = np.zeros(T, dtype=np.float32)
        scale_change[1:] = np.diff(scale)
        
        results[f'{hand_name}_displacement'] = displacement
        results[f'{hand_name}_scale_change'] = scale_change
    
    return results


def enhance_features(landmarks_sequence: np.ndarray, 
                    include_velocity: bool = True,
                    include_acceleration: bool = True,
                    include_shape: bool = True,
                    include_displacement: bool = False) -> np.ndarray:
    """
    Enhance landmark features with temporal and morphological descriptors.
    
    Combines raw landmarks with:
    - Velocity (frame-to-frame change)
    - Acceleration (velocity change)
    - Hand shape features
    - (Optional) Displacement vectors
    
    Args:
        landmarks_sequence: np.ndarray of shape (T, 126)
        include_velocity: Add velocity features
        include_acceleration: Add acceleration features
        include_shape: Add hand shape features
        include_displacement: Add displacement features (slower)
        
    Returns:
        enhanced: np.ndarray of shape (T, feature_dim)
        - Default: (T, 378) = 126 + 126 + 126
        - With shape: (T, 384) = 126 + 126 + 126 + 6
    """
    T, F = landmarks_sequence.shape
    
    # Start with positions
    features = [landmarks_sequence]
    
    # Add temporal derivatives
    if include_velocity:
        vel, _ = extract_velocity_acceleration(landmarks_sequence)
        features.append(vel)
    
    if include_acceleration:
        _, acc = extract_velocity_acceleration(landmarks_sequence)
        features.append(acc)
    
    # Add shape features
    if include_shape:
        shape = extract_hand_shape_features(landmarks_sequence)
        features.append(shape)
    
    # Add displacement (optional - slower)
    if include_displacement:
        disp_dict = extract_hand_displacement(landmarks_sequence)
        left_disp = disp_dict['left_displacement']
        right_disp = disp_dict['right_displacement']
        combined = np.concatenate([left_disp, right_disp], axis=1)  # (T, 6)
        features.append(combined)
    
    enhanced = np.concatenate(features, axis=1)
    return enhanced.astype(np.float32)


def get_enhanced_feature_dimension(include_velocity: bool = True,
                                  include_acceleration: bool = True,
                                  include_shape: bool = True,
                                  include_displacement: bool = False) -> int:
    """
    Calculate the total feature dimension with all components.
    
    Base: 126 (landmarks)
    + 126 (velocity)
    + 126 (acceleration)
    + 6 (shape features)
    + 6 (displacement, optional)
    """
    dim = 126  # Base landmarks
    if include_velocity:
        dim += 126
    if include_acceleration:
        dim += 126
    if include_shape:
        dim += 6
    if include_displacement:
        dim += 6
    return dim


if __name__ == "__main__":
    # Demo: Load a sequence and enhance it
    print("Enhanced Features Module")
    print("=" * 60)
    
    # Create dummy sequence for testing
    dummy_seq = np.random.randn(120, 126).astype(np.float32)
    
    print(f"Original shape: {dummy_seq.shape}")
    
    # Standard enhancement (velocity + acceleration + shape)
    enhanced = enhance_features(
        dummy_seq,
        include_velocity=True,
        include_acceleration=True,
        include_shape=True,
        include_displacement=False
    )
    print(f"Enhanced shape: {enhanced.shape}")
    print(f"Feature dimension: {get_enhanced_feature_dimension()}")
    
    # With all features
    enhanced_full = enhance_features(
        dummy_seq,
        include_velocity=True,
        include_acceleration=True,
        include_shape=True,
        include_displacement=True
    )
    print(f"\nWith displacement: {enhanced_full.shape}")
    print(f"Full feature dimension: {get_enhanced_feature_dimension(include_displacement=True)}")
    
    print("\n✓ Enhanced features module ready for training!")
