# Sign Language to Speech Pipeline - User Guide

## Overview

The **Sign Language to Speech Pipeline** is a complete real-time system that converts hand gestures into spoken sentences. It combines:

1. **Real-time Hand Detection** (MediaPipe)
2. **Gesture Recognition** (Deep Learning Model)
3. **Prediction Stabilization** (Confidence-based confirmation)
4. **Sentence Building** (Word buffer management)
5. **Text-to-Speech** (pyttsx3 offline synthesis)

---

## How It Works

### Workflow

```
1. User performs hand gesture in front of webcam
         ↓
2. System detects hand landmarks (MediaPipe)
         ↓
3. Deep learning model predicts gesture word
         ↓
4. Prediction stabilizer confirms word if confidence is high
         ↓
5. Confirmed word is added to sentence buffer
         ↓
6. User continues gesturing to add more words
         ↓
7. User presses ENTER to convert sentence to speech
         ↓
8. TTS engine speaks the complete sentence
```

### Prediction Stabilization

Your gesture needs to be held stable for **~12 frames** before the system confirms it as a word. This prevents false positives and ensures accurate recognition.

**Indicators:**
- Orange box shows current predicted word
- Green progress bar shows stabilization progress
- Word is confirmed when bar reaches 100%

---

## Quick Start

### 1. Ensure Environment is Active

```powershell
(.venv_infer) PS D:\Arohi>
```

### 2. Run the Pipeline

```powershell
python scripts/word_to_sentence_pipeline.py --model models/sign_language_model.h5
```

The system will:
- Load the trained gesture recognition model
- Initialize the camera
- Display real-time hand landmarks
- Show sentence building interface

---

## Controls

| Key | Action |
|-----|--------|
| **SPACE** | Manually confirm current word and add to sentence |
| **ENTER** | Convert sentence to speech (TTS) |
| **BACKSPACE** | Remove last word from sentence |
| **C** | Clear entire sentence |
| **Q** | Quit the application |

---

## On-Screen Display

The interface shows:

```
┌─ STATUS ─────────────────────────────────────┐
│ 🖐️ HANDS DETECTED                            │
│ (or 👋 SHOW HANDS when no hands detected)   │
└───────────────────────────────────────────────┘

┌─ CURRENT PREDICTION ──────────────────────────┐
│ Predicted: Hello                              │
│ Confidence: 85.3%                             │
│ Stabilizing: 4/5 [████░░░░░░]                │
└───────────────────────────────────────────────┘

┌─ SENTENCE BUFFER ─────────────────────────────┐
│ Sentence (3 words):                           │
│ Hello how are                                 │
└───────────────────────────────────────────────┘

┌─ CONTROLS ────────────────────────────────────┐
│ SPACE: Confirm  | ENTER: Speak  | BKSP: Del │
│ C: Clear  |  Q: Quit                         │
└───────────────────────────────────────────────┘
```

---

## Supported Gestures

The system recognizes **37 sign language gestures**:

**Common gestures:**
- Ball, Book, Come, Drink, Eat, Family, Food, Friend
- Go, He, Help, Home, I, Later, Like, Need, No
- Now, Play, Please, Read, Run, School, She, Sleep
- Student, Study, Teacher, Thankyou, They, Walk
- Want, Water, We, Write, Yes, You

---

## Tips for Best Results

### ✅ Do's

1. **Perform gestures clearly** - Use full arm and hand movements
2. **Hold gestures steady** - Keep the hand position stable for 1-2 seconds
3. **Good lighting** - Ensure adequate lighting for hand detection
4. **Face the camera** - Position hands where MediaPipe can see them
5. **Natural speed** - Gesture at a natural, comfortable pace
6. **Use space after words** - Pause briefly between words

### ❌ Don'ts

1. Don't cover hands with other objects
2. Don't gesture too quickly (system needs time to stabilize)
3. Don't have hands in shadow or poor lighting
4. Don't make multiple hand shapes rapidly without pausing
5. Don't position hands too far from camera (>2 meters)

---

## Workflow Examples

### Example 1: Building a Simple Sentence

```
User performs gesture:  "Hello"
System detects:         "Hello" (Confidence: 88%)
System stabilizes:      Waiting... ✓ Confirmed after 1.5 sec
Sentence buffer:        "Hello"

User performs gesture:  "Friend"
System detects:         "Friend" (Confidence: 92%)
System stabilizes:      Waiting... ✓ Confirmed after 1.2 sec
Sentence buffer:        "Hello Friend"

User presses ENTER:
System speaks:          "Hello Friend" (via TTS)
```

### Example 2: Correcting Mistakes

```
User performs gesture:  "Walk"
System detects:         "Walk" (Confidence: 75%)
System stabilizes:      ✓ Confirmed
Sentence buffer:        "Walk"

- User realizes: "I meant Want, not Walk"
- User presses BACKSPACE
- Sentence buffer:      "" (cleared)
- User re-does gesture: "Want"
- System detects:       "Want" (Confidence: 89%)
- Sentence buffer:      "Want"
```

---

## Configuration

### Adjusting Stabilization Sensitivity

Edit `scripts/word_to_sentence_pipeline.py` line ~175:

```python
stabilizer = PredictionStabilizer(
    stability_frames=15,          # Increase for stricter (15-20)
    confidence_threshold=0.70,    # Increase to 0.75+ for stricter
    min_hold_frames=5             # Increase to 8+ for stricter
)
```

**Higher values = More stable but slower confirmation**

### Adjusting TTS Speed and Voice

Edit `scripts/word_to_sentence_pipeline.py` line ~176:

```python
tts_engine = TTSEngine(
    rate=150,     # Words per minute (100-200 recommended)
    volume=1.0    # Volume level (0.0-1.0)
)
```

---

## Troubleshooting

### ❌ "Model failed to load"
- **Issue**: Model file path is wrong
- **Solution**: Check that `models/sign_language_model.h5` exists
- **Command**: `python scripts/word_to_sentence_pipeline.py --model models/sign_language_model.h5`

### ❌ "Camera not opening"
- **Issue**: Camera not available or already in use
- **Solution**: Try `--camera 1` or `--camera 2` if using multiple cameras
- **Command**: `python scripts/word_to_sentence_pipeline.py --camera 1`

### ❌ "Predictions are unstable"
- **Issue**: Very different predictions each frame
- **Solution**: Better lighting, clearer gestures, practice holding steady
- **Adjust**: Increase `stability_frames` to 20-25 in code

### ❌ "No sound output"
- **Issue**: TTS engine not initialized
- **Solution**: Ensure pyttsx3 is installed: `pip install pyttsx3`
- **Restart**: Rerun the pipeline

### ❌ "Wrong words being triggered"
- **Issue**: Gestures too similar, stabilizer confirming false predictions
- **Solution**: Make wider, more distinct gestures; increase confidence_threshold to 0.75

---

## Performance Metrics

### System Performance

- **Detection FPS**: ~20-30 FPS (hardware dependent)
- **Latency**: ~2-3 seconds (from gesture to word confirmation)
- **TTS Latency**: ~1-2 seconds (depends on sentence length and speech rate)

### Accuracy

Expected accuracy depends on:
- Training data quality
- Gesture clarity and consistency
- Lighting conditions
- Hand size relative to image

---

## Advanced Features

### Batch Sentence Building

You can build multiple words before speaking:

```
Gesture 1 → "Hello" ✓
Gesture 2 → "How" ✓
Gesture 3 → "Are" ✓
Gesture 4 → "You" ✓
Press ENTER → "Hello How Are You" (spoken)
```

### Real-Time Feedback

The system provides visual feedback:
- Progress bar for stabilization
- Confidence percentage
- Word count in sentence
- Visual hand detection indicator

### Voice Customization

To list available voices:

```python
tts_engine.list_voices()  # Returns list of voice names
tts_engine.set_voice(0)   # Use first voice (usually male)
tts_engine.set_voice(1)   # Use second voice (usually female)
```

---

## System Architecture

```
┌─ INPUT LAYER ─────────────┐
│ Webcam Video Feed         │
└─────────────┬─────────────┘
              ↓
┌─ DETECTION LAYER ─────────────────────┐
│ MediaPipe Hand Pose Estimation        │
│ (Detects 21 keypoints per hand)       │
└─────────────┬───────────────────────┘
              ↓
┌─ FEATURE EXTRACTION ──────────────────┐
│ Convert landmarks to 126 features     │
│ Normalize and resample to 120 frames  │
└─────────────┬───────────────────────┘
              ↓
┌─ MODEL INFERENCE ─────────────────────┐
│ TensorFlow/Keras Deep Learning Model  │
│ Predicts gesture class + confidence   │
└─────────────┬───────────────────────┘
              ↓
┌─ STABILIZATION ───────────────────────┐
│ PredictionStabilizer Module           │
│ Confirms word only if stable (1-2s)   │
└─────────────┬───────────────────────┘
              ↓
┌─ SENTENCE BUILDING ───────────────────┐
│ SentenceManager Module                │
│ Accumulates confirmed words           │
└─────────────┬───────────────────────┘
              ↓
┌─ TEXT-TO-SPEECH ──────────────────────┐
│ pyttsx3 TTS Engine                    │
│ Converts sentence to audible speech   │
└───────────────────────────────────────┘
```

---

## File Structure

```
scripts/
├── word_to_sentence_pipeline.py    # Main pipeline (THIS IS WHAT YOU RUN)
├── prediction_stabilizer.py         # Gesture confirmation logic
├── sentence_manager.py              # Sentence buffer management
├── tts_engine.py                    # Text-to-Speech wrapper
└── word_predictorImproved.py        # (Original single-word predictor)

models/
├── sign_language_model.h5           # Trained gesture recognition model
└── label_encoder.json               # Gesture class mappings
```

---

## Next Steps

### Phase 1: Basic Testing (Current)
✅ Test real-time gesture recognition
✅ Build simple sentences
✅ Verify speech output

### Phase 2: Enhancement (Optional)
- Add gesture-based commands (Thumbs Up to confirm, Stop to speak)
- Implement spell-checking and autocorrect
- Add sentence templates
- Multi-language support for TTS

### Phase 3: Optimization (Optional)
- GPU acceleration for faster inference
- Model quantization for mobile deployment
- Custom voice training for better TTS quality
- Mobile app integration

---

## Support & Documentation

For detailed API documentation, see:
- `prediction_stabilizer.py` - Stabilization logic
- `sentence_manager.py` - Sentence buffer API
- `tts_engine.py` - TTS engine API

For model information:
- See `IMPROVEMENT_PLAN.md` - Architecture details
- See `trainModelImproved.py` - Training configuration

---

**Happy signing! 🤟** 

Your gesture→speech pipeline is ready to use. Start with simple gestures and build from there!
