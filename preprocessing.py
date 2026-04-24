"""
Preprocessing utilities for AROHi sign-language sequences.

This module is responsible for:
- Loading per-video .npy sequences saved by the extractor
- Ensuring every sequence is exactly SEQ_LEN frames
- Basic resampling / padding / truncation logic
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import numpy as np

from config import CFG


# === Normalization functions for real-time inference ===
def compute_scale(multi_hand_landmarks):
    """
    Compute scale factor based on hand landmarks for normalization.
    """
    if not multi_hand_landmarks:
        return 1.0
    h0 = multi_hand_landmarks[0]
    wrist = h0.landmark[0]
    if len(multi_hand_landmarks) > 1:
        h1 = multi_hand_landmarks[1]
        wrist2 = h1.landmark[0]
        dx, dy, dz = wrist2.x - wrist.x, wrist2.y - wrist.y, wrist2.z - wrist.z
    else:
        mid_mcp = h0.landmark[9]
        dx, dy, dz = mid_mcp.x - wrist.x, mid_mcp.y - wrist.y, mid_mcp.z - wrist.z
    dist = np.sqrt(dx*dx + dy*dy + dz*dz)
    return float(dist) if dist > 1e-6 else 1.0


def landmarks_to_feature_vector(multi_hand_landmarks):
    """
    Convert MediaPipe hand landmarks to feature vector.
    Returns a 1D numpy array of shape (FEATURE_DIM,).
    """
    if not multi_hand_landmarks:
        return np.zeros((CFG.FEATURE_DIM,), dtype=np.float32)
    
    scale = compute_scale(multi_hand_landmarks)
    primary = multi_hand_landmarks[0]
    ref = primary.landmark[0]
    
    hands_coords = []
    for hand_lms in multi_hand_landmarks[:CFG.NUM_HANDS]:
        coords = []
        for lm in hand_lms.landmark[:CFG.NUM_LANDMARKS_PER_HAND]:
            cx = (lm.x - ref.x) / scale
            cy = (lm.y - ref.y) / scale
            cz = (lm.z - ref.z) / scale
            coords.append((cx, cy, cz))
        hands_coords.append(coords)
    
    if len(hands_coords) == 1:
        hands_coords.append([(0.0, 0.0, 0.0)] * CFG.NUM_LANDMARKS_PER_HAND)
    
    flat = []
    for hand in hands_coords[:CFG.NUM_HANDS]:
        for x, y, z in hand:
            flat.extend([x, y, z])
    
    feat = np.array(flat, dtype=np.float32)
    return feat


def _resample_indices(src_len: int, target_len: int) -> np.ndarray:
    """
    Compute (float) indices to sample src_len frames into target_len positions.
    Uses simple linear interpolation in index-space.
    """
    if src_len == target_len:
        return np.arange(target_len, dtype=np.float32)

    # Evenly spaced indices over [0, src_len - 1]
    return np.linspace(0, max(src_len - 1, 0), num=target_len, dtype=np.float32)


def resample_sequence(sequence: np.ndarray, target_len: int | None = None) -> np.ndarray:
    """
    Resample a (T, F) sequence to exactly target_len frames using index interpolation.

    - If T == target_len: returned as-is
    - If T > target_len: uniformly downsample
    - If T < target_len: linearly interpolate between frames (edge-replicated)
    """
    if target_len is None:
        target_len = CFG.SEQ_LEN

    if sequence.ndim != 2:
        raise ValueError(f"Expected sequence shape (T, F), got {sequence.shape}")

    src_len, feat_dim = sequence.shape

    if src_len == 0:
        # No frames at all → return zeros
        return np.zeros((target_len, feat_dim), dtype=np.float32)

    if src_len == target_len:
        return sequence.astype(np.float32, copy=False)

    idx_f = _resample_indices(src_len, target_len)

    # For each target frame index, pick nearest source frame
    idx = np.clip(np.round(idx_f).astype(int), 0, src_len - 1)
    return sequence[idx].astype(np.float32, copy=False)


def load_npy_sequences(sequences_root: str | Path) -> Tuple[np.ndarray, np.ndarray]:
    """
    Load all .npy sequences under `sequences_root`.

    Directory layout is assumed to be:
        sequences_root/
          sign_name_1/
            video1.npy
            video2.npy
          sign_name_2/
            ...

    Returns:
        X: np.ndarray of shape (N, SEQ_LEN, FEATURE_DIM)
        y: np.ndarray of shape (N,) of string labels (sign names)
    """
    root = Path(sequences_root)
    if not root.exists():
        raise FileNotFoundError(f"Sequences root not found: {root}")

    X_list = []
    y_list = []

    npy_files = sorted(root.rglob("*.npy"))
    if not npy_files:
        raise RuntimeError(f"No .npy sequence files found under: {root}")

    for npy_path in npy_files:
        seq = np.load(npy_path)

        # Ensure shape (T, F)
        if seq.ndim == 1:
            # Single frame flattened
            seq = seq.reshape(1, -1)
        elif seq.ndim != 2:
            raise ValueError(f"Unexpected sequence shape in {npy_path}: {seq.shape}")

        # Resample / pad / truncate to SEQ_LEN
        seq = resample_sequence(seq, CFG.SEQ_LEN)

        # Sanity-check feature dimension
        if seq.shape[1] != CFG.FEATURE_DIM:
            raise ValueError(
                f"Feature dim mismatch in {npy_path}: "
                f"expected {CFG.FEATURE_DIM}, got {seq.shape[1]}"
            )

        X_list.append(seq.astype(np.float32))

        # Label = parent directory name (sign label)
        label = npy_path.parent.name
        y_list.append(label)

    X = np.stack(X_list, axis=0)
    y = np.array(y_list, dtype=str)
    return X, y

