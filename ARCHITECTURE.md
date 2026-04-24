# 🏗️ System Architecture & Developer Guide

Complete technical documentation for the Sign Language Communication System.

---

## 📐 System Architecture

### High-Level Data Flow

```
┌────────────────────────────────────────────────────────────────────┐
│                    Sign Language Communication System              │
└────────────────────────────────────────────────────────────────────┘

Input Layer:
┌─────────────────────────────────────────┐
│ Webcam (30 FPS @ 1280x720)               │
│ Frame Capture & RGB Processing           │
└────────────────────┬────────────────────┘
                     │
Detection Layer:
     ┌───────────────▼────────────────────┐
     │ MediaPipe Hand Detector             │
     │ - 21 landmarks per hand             │
     │ - Normalized coordinates (0-1)      │
     │ - Confidence scores                 │
     └───────────────┬────────────────────┘
                     │
     Feature extraction
                     │
Processing Layer:
     ┌───────────────▼────────────────────────────────┐
     │ Temporal Sequence Buffer (120 frames)          │
     │ - Sliding window of hand landmarks             │
     │ - 126-dimensional feature vectors              │
     │ - Wrist-relative normalization                 │
     └───────────────┬────────────────────────────────┘
                     │
                     │ Every 120 frames
                     │
Prediction Layer:
 ┌───────────────────▼────────────────────────────┐
 │ TensorFlow/Keras BiLSTM + Attention Model      │
 │ - Input: (1, 120, 126) tensor                  │
 │ - 256 LSTM units (bidirectional)               │
 │ - Attention mechanism                          │
 │ - Output: softmax over 37 classes              │
 │ - Latency: 50-150ms per prediction             │
 └───────────────────┬────────────────────────────┘
                     │
Post-Processing:
 ┌───────────────────▼────────────────────────────┐
 │ Stabilization Module                           │
 │ - Confidence tracking (deque, maxlen=15)       │
 │ - Requires 12+ frames of agreement             │
 │ - Min confidence threshold (default 0.70)      │
 │ - Outputs: confirmed_class, is_confirmed      │
 └───────────────────┬────────────────────────────┘
                     │
Sentence Building:
 ┌───────────────────▼────────────────────────────┐
 │ Sentence Manager                               │
 │ - Word buffer (list)                           │
 │ - Timestamps (deque)                           │
 │ - Metadata (word_count, duration)              │
 └───────────────────┬────────────────────────────┘
                     │
Session Logging:
 ┌───────────────────▼────────────────────────────┐
 │ Session Manager                                │
 │ - Conversation history                         │
 │ - Statistics calculation                       │
 │ - JSON export (logs/session_*.json)            │
 └───────────────────┬────────────────────────────┘
                     │
Speech Synthesis:
 ┌───────────────────▼────────────────────────────┐
 │ TTS Engine (pyttsx3)                           │
 │ - Text-to-speech conversion                    │
 │ - Configurable rate (80-250 WPM)               │
 │ - Async threading (non-blocking)               │
 │ - Offline (no API calls)                       │
 └───────────────────┬────────────────────────────┘
                     │
Output:
     ┌───────────────▼────────────────────┐
     │ Audio Playback to System Speaker    │
     └────────────────────────────────────┘
```

---

## 🗂️ Module Breakdown

### 1. **word_predictorImproved.py** - Core Recognition Engine

**Purpose:** Load model and predict gesture from hand landmarks

**Key Classes:**
```python
class WordPredictor:
    __init__(model_path, label_encoder_path)
    predict(landmarks)  # → (predicted_class, confidence)
    get_classes()       # → list of 37 gesture names
```

**Input:** Hand landmarks (42 total = 21 landmarks × 2 hands)
- Each landmark: x, y, z coordinates + confidence
- Normalized to (-1, 1) range
- Wrist-relative coordinates

**Output:**
```python
{
    "class": "HELLO",  # Gesture name
    "confidence": 0.94,  # 0.0-1.0
    "alternatives": [
        {"name": "HI", "confidence": 0.04},
        {"name": "HELP", "confidence": 0.02}
    ]
}
```

**Latency:** 50-150ms per prediction

**GPU Support:** Auto-detects NVIDIA GPU via CUDA

---

### 2. **prediction_stabilizer.py** - Confidence Validator

**Purpose:** Prevent false positives by requiring stable predictions

**Key Classes:**
```python
class PredictionStabilizer:
    __init__(stability_frames=15, confidence_threshold=0.70)
    update(predicted_class, confidence)  # → (confirmed_class, is_confirmed)
    get_current_state()  # → dict with hold_count, min_conf, etc.
    reset()  # Clear history
```

**Algorithm:**
1. Track last 15 predictions in deque
2. Track confidence scores in separate deque
3. Check if all recent predictions are same class
4. Confirm only if:
   - All 12+ recent predictions same
   - Average confidence ≥ threshold
   - Hold at least min_hold_frames

**Parameters:**
- `stability_frames`: 5-30 (higher = slower but more accurate)
- `confidence_threshold`: 0.3-0.95 (lower = more lenient)
- `min_hold_frames`: 3-15 (minimum frames to hold prediction)

**Typical Flow:**
```
Frame 1: "HELLO" (0.92) → Not confirmed (only 1 frame)
Frame 2: "HELLO" (0.90) → Not confirmed (only 2 frames)
...
Frame 12: "HELLO" (0.88) → CONFIRMED! ✅
```

---

### 3. **sentence_manager.py** - Word Accumulation

**Purpose:** Collect confirmed words into sentences with metadata

**Key Classes:**
```python
class SentenceManager:
    __init__()
    add_word(word, confidence, timestamp)
    remove_last_word()
    clear_sentence()
    get_sentence()  # → str
    get_state()  # → dict with stats
```

**Data Structure:**
```python
{
    "words": ["HELLO", "HOW", "ARE", "YOU"],
    "timestamps": [1.2, 5.3, 8.1, 11.4],  # seconds
    "confidences": [0.94, 0.87, 0.91, 0.88],
    "word_count": 4,
    "duration": 10.2  # seconds
}
```

**Methods:**
- `add_word()` - Append word + timestamp to buffers
- `remove_last_word()` - Pop from lists
- `clear_sentence()` - Reset all buffers
- `get_sentence()` - Join words with spaces
- `get_state()` - Return current metadata

---

### 4. **tts_engine.py** - Speech Synthesis

**Purpose:** Convert text to speech using offline synthesis

**Key Classes:**
```python
class TTSEngine:
    __init__(rate=150, volume=1.0)
    speak(text)  # Async - returns immediately
    wait_until_complete()  # Blocking - waits for audio
    set_rate(wpm)  # Words per minute
    set_volume(vol)  # 0.0-1.0
    stop()  # Stop current speech
```

**Implementation:**
- Uses `pyttsx3` (offline, no API calls)
- Runs speech in daemon thread (non-blocking)
- Supports multiple voices (Windows, macOS, Linux)

**Parameters:**
- `rate`: 50-300 WPM (words per minute)
  - 80 = slow/clear
  - 150 = normal (default)
  - 250 = fast
- `volume`: 0.0-1.0 (1.0 = maximum)

**Example:**
```python
tts = TTSEngine(rate=150, volume=0.9)
tts.speak("Hello, how are you?")  # Returns immediately
# ... do other work ...
tts.wait_until_complete()  # Wait for audio
```

---

### 5. **session_manager.py** - Conversation Logging

**Purpose:** Track conversation history and export session data

**Key Classes:**
```python
class SessionManager:
    __init__()
    add_sentence(text, confidence_score, word_count)
    get_conversation_history()  # → list
    get_session_stats()  # → dict
    save_session()  # → log file path
```

**Tracked Data:**
```python
{
    "session_id": "abc123def456",
    "session_start": "2024-01-15 14:23:45",
    "sentences": [
        {
            "text": "HELLO HOW ARE YOU",
            "timestamp": "14:23:52",
            "confidence": 0.90,
            "word_count": 4,
            "duration": 10.2
        },
        ...
    ],
    "statistics": {
        "total_sentences": 5,
        "total_words": 18,
        "average_confidence": 0.887,
        "total_duration": 45.3,
        "words_per_minute": 23.9
    }
}
```

**Export Locations:**
```
logs/
├── session_abc123def456_20240115_142345.json
├── session_xyz789uvw012_20240115_150000.json
└── ...
```

---

### 6. **word_corrector.py** - Error Correction

**Purpose:** Suggest alternative words and improve accuracy

**Key Classes:**
```python
class WordCorrector:
    __init__()
    get_top_suggestions(word, all_words, k=5)
        # → list of (word, similarity_score)
    add_custom_correction(wrong, correct)

class GrammarEnhancer:
    __init__()
    enhance_sentence(words)  # Stub for future NLP
```

**Algorithm:**
- Uses `difflib.SequenceMatcher` for similarity
- Compares input word against all 37 gesture classes
- Returns top-K matches with scores

**Example:**
```python
corrector = WordCorrector()

# Suggest alternatives for misrecognized "HELO"
suggestions = corrector.get_top_suggestions("HELO", all_gesture_classes)
# Output: [("HELLO", 0.88), ("HELP", 0.55), ("HE", 0.40), ...]
```

**Similarity Scoring:**
- 1.0 = exact match
- 0.8-0.99 = very similar (likely typo)
- 0.5-0.79 = somewhat similar
- < 0.5 = not similar

---

### 7. **dashboard_app.py** - Professional UI

**Purpose:** Streamlit-based web interface for real-time interaction

**Architecture:**

```
┌─────────────────────────────────────────────────────┐
│              Streamlit Dashboard                     │
├─────────────────────────────────────────────────────┤
│                                                      │
│  Sidebar (Configuration Panel)                      │
│  ├─ Confidence Threshold: 0.70 (slider)             │
│  ├─ Stability Frames: 15 (slider)                   │
│  ├─ Min Hold Frames: 5 (slider)                     │
│  ├─ Speech Rate: 150 WPM (slider)                   │
│  └─ Session ID & Export Button                      │
│                                                      │
│  ┌─────────────────┬──────────────┬────────────────┐│
│  │  Webcam Feed    │ Predictions  │ Sentence       ││
│  │  (col1)         │ (col2)       │ Builder (col3) ││
│  │                 │              │                ││
│  │ [Video Stream]  │ HELLO        │ ┌────────────┐││
│  │ 🟢 Detected     │ 0.94%        │ │ HELLO HOW  │││
│  │ FPS: 24.5       │ ────────     │ │ ARE YOU    │││
│  │                 │ Top 3:       │ └────────────┘││
│  │                 │ - HI: 0.04   │ Words: 4      ││
│  │                 │ - HELP: 0.02 │ Duration: 10s ││
│  │                 │              │              ││
│  │                 │ [Confirm]    │ [Remove][Clr]││
│  │                 │ [Correct?]   │ [Speak]      ││
│  └─────────────────┴──────────────┴────────────────┘│
│                                                      │
│  ┌──────────────────────────────────────────────────┐│
│  │ Conversation History │      Session Stats       ││
│  │ 1. HELLO            │ Sentences: 5             ││
│  │ 2. HOW ARE YOU      │ Words: 18                ││
│  │ 3. I AM FINE        │ Avg Conf: 88.7%          ││
│  │ 4. THANK YOU        │ Duration: 2m 34s         ││
│  └──────────────────────────────────────────────────┘│
│                                                      │
└─────────────────────────────────────────────────────┘
```

**Key Components:**

1. **Page Configuration**
   - Title: "Sign Language Communication System"
   - Layout: "wide" (full width)
   - Icon: 🤟 (sign language emoji)

2. **State Management**
   ```python
   # Streamlit session_state for persistence
   st.session_state.sentence  # SentenceManager instance
   st.session_state.stabilizer  # PredictionStabilizer instance
   st.session_state.tts  # TTSEngine instance
   ```

3. **Sidebar Controls**
   - All sliders for real-time parameter adjustment
   - Configuration persists during session

4. **Three-Column Layout**
   - `col1`: Webcam feed with hand detection overlay
   - `col2`: Word prediction with alternatives
   - `col3`: Sentence builder with management buttons

5. **Camera Loop**
   ```python
   cap = cv2.VideoCapture(0)
   while True:
       ret, frame = cap.read()
       # → Hand detection
       # → Feature extraction
       # → Model prediction
       # → Stabilization
       # → Update UI
   ```

6. **Real-Time Updates**
   - Uses `st.empty()` placeholders
   - Updates on every camera frame
   - Refresh rate: 20-30 FPS

---

## 🧠 Deep Learning Model Details

### Architecture: BiLSTM + Attention

```
Input: (batch_size, 120, 126)
         │
         ├─ Embedding Layer (optional)
         │
         ├─ Bidirectional LSTM (256 units)
         │  ├─ Forward: 128 units
         │  └─ Backward: 128 units
         │  Memory capacity: stores temporal patterns
         │
         ├─ Attention Weight Calculation
         │  ├─ Query: LSTM output (1, 256)
         │  ├─ Key: LSTM output (1, 256)
         │  └─ Value: LSTM output (1, 256)
         │  Result: (1, 1) attention weights per timestep
         │
         ├─ Attention-Weighted Output
         │  Element-wise multiply + sum
         │
         ├─ Dense Layers
         │  ├─ 128 units, ReLU activation
         │  ├─ Dropout (0.5)
         │  └─ 37 units (gesture classes)
         │
         └─ Softmax Output: (37,) probability distribution
```

**Training Parameters Used:**
```python
model.compile(
    optimizer=Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy', 'top_k_categorical_accuracy']
)

model.fit(
    X_train, y_train,
    epochs=100,
    batch_size=32,
    validation_split=0.2,
    callbacks=[EarlyStopping(patience=20)]
)
```

**Model Statistics:**
- Total parameters: ~250K
- Trainable parameters: ~250K
- Inference latency: 50-150ms (CPU)
- Input: 120 frames × 126 features
- Output: 37 gesture classes

---

## 📊 Data Format Specifications

### Hand Landmarks Format

**MediaPipe provides 21 landmarks per hand:**
```
0:  Wrist
1-4:  Thumb (base → tip)
5-8:  Index (base → tip)
9-12: Middle (base → tip)
13-16: Ring (base → tip)
17-20: Pinky (base → tip)
```

**Per landmark:**
- x: 0-1 (left-right)
- y: 0-1 (top-bottom)
- z: -1 to 1 (depth, relative to wrist)
- confidence: 0-1 (detection confidence)

**Total dimensions:**
- 2 hands × 21 landmarks = 42 landmarks
- Per landmark: x, y, z = 3 dimensions
- Total: 42 × 3 = 126 features ✓

### Feature Extraction Process

```
Raw landmarks: (42, 3) = 126 dims
         │
         ├─ Normalize by wrist position
         │  (make hand position-independent)
         │
         └─ Feature vector: (126,)
```

### Sequence Format for Model

```
Temporal Buffer:
┌─────────────────────────────────┐
│ Frame 1:  (126,) feature vector │
│ Frame 2:  (126,) feature vector │
│ ...                             │
│ Frame 120: (126,) feature vector│
└─────────────────────────────────┘
       │
       └─ Stack into tensor: (120, 126)
                │
                └─ Add batch dimension: (1, 120, 126)
                        │
                        └─ Model input ready!
```

---

## 🔄 Real-Time Processing Pipeline

### Frame-by-Frame Execution (30 FPS)

**Timeline (assuming 33ms per frame):**

```
t=0ms   : Read frame from webcam
t=5ms   : Hand detection (MediaPipe)
t=15ms  : Landmark extraction
t=18ms  : Feature normalization
t=21ms  : Add to sequence buffer (120-frame window)
t=25ms  : If buffer full: trigger model prediction
         Else: display current prediction
t=180ms : Model inference for prediction
t=185ms : Check stabilization (history of 15 frames = 500ms)
t=190ms : Update UI with current state
t=195ms : Display frame with landmarks
t=210ms : Ready for next frame

Total per frame: ~33ms target (30 FPS)
Actual: 20-25 FPS typical (bottleneck = model inference)
```

**Throughput Analysis:**

| Component | Time | % of Budget |
|-----------|------|------------|
| Capture | 5ms | 15% |
| Detection | 10ms | 30% |
| Feature Extraction | 3ms | 9% |
| Model Inference | 100-150ms | 300-450% ⚠️ |
| Stabilization | 5ms | 15% |
| UI Update | 10ms | 30% |
| **Total** | **133-183ms** | **400-550%** |

**Solution:** Process every other frame or use frame skipping
```python
if frame_counter % 2 == 0:  # Only predict every 2 frames
    # Model prediction
    pass
```

---

## 🔐 Security & Privacy

### No Data Collection
- All processing happens locally
- No cloud uploads
- No API calls (except optional grammar correction)
- Session data saved to local `logs/` folder only

### Safe Practices
1. Don't share logs with sensitive information
2. Privacy breach risk: low (gesture = hand shape only)
3. Can run on air-gapped systems

---

## 📈 Performance Benchmarks

### System Requirements

**Minimum:**
- CPU: Intel Core i5 or equivalent
- RAM: 4 GB
- GPU: Optional (CPU-only will work at 10-15 FPS)
- Webcam: 720p @ 30 FPS

**Recommended:**
- CPU: Intel Core i7/i9 or Ryzen 7
- RAM: 8-16 GB
- GPU: NVIDIA RTX 2060+ (CUDA)
- Webcam: 1080p @ 30 FPS

**For Best Performance:**
- CPU: Threadripper or Ryzen 9
- RAM: 32 GB+
- GPU: NVIDIA RTX 4090
- Webcam: 4K @ 60 FPS

### Expected FPS by Hardware

| Configuration | FPS | Notes |
|---------------|-----|-------|
| CPU only (i5) | 15-20 | Acceptable |
| CPU (i7/i9) | 20-25 | Good |
| GPU (RTX 3060) | 25-30+ | Excellent |
| GPU (RTX 4090) | 30+ | Optimal |

### Latency

| Component | Latency | Bottleneck? |
|-----------|---------|------------|
| Camera → Prediction | 100-200ms | No |
| Prediction → Stabilization | 500-700ms | No (by design) |
| Word → TTS Output | 200-500ms | No |
| Gesture → Speech | **Total 1-2s** | ✓ (acceptable) |

---

## 🚀 Optimization Strategies

### For Speed:
1. **Lower inference frequency** - Every 2nd or 3rd frame
2. **Reduce model complexity** - Use MobileNetV2 instead of BiLSTM
3. **Batch processing** - Process multiple frames at once
4. **GPU acceleration** - NVIDIA CUDA support

### For Accuracy:
1. **Increase stabilization** - More frames of agreement
2. **Higher confidence threshold** - Stricter predictions
3. **Better lighting** - More robust hand detection
4. **Retrain model** - With your own gesture data

---

## 🔧 Customization Guide

### Add New Gesture

1. **Record training data:**
   ```bash
   mkdir processed_dataset/NewGesture
   # Create 30+ video sequences of your gesture
   ```

2. **Extract landmarks:**
   ```bash
   python scripts/extract_landmarks.py \
       path/to/videos \
       processed_dataset/NewGesture \
       --hand_only
   ```

3. **Retrain model:**
   ```bash
   python scripts/trainModelImproved.py \
       ./processed_dataset/sequences \
       ./models/new_model.h5
   ```

4. **Update label_encoder.json**
   (Done automatically by training script)

### Integrate Custom NLP

In `word_corrector.py`:

```python
# Option 1: Grammar correction via T5
from transformers import T5ForConditionalGeneration, T5Tokenizer

class GrammarEnhancer:
    def __init__(self):
        self.model = T5ForConditionalGeneration.from_pretrained("t5-base")
        self.tokenizer = T5Tokenizer.from_pretrained("t5-base")
    
    def enhance_sentence(self, words):
        text = " ".join(words)
        inputs = self.tokenizer("Fix grammar: " + text, return_tensors="pt")
        outputs = self.model.generate(**inputs)
        return self.tokenizer.decode(outputs[0], skip_special_tokens=True)

# Option 2: Language model via GPT
from transformers import GPT2Tokenizer, GPT2LMHeadModel

# Option 3: BERT for semantic understanding
from transformers import BertTokenizer, BertModel
```

### Deploy Using Docker

```dockerfile
FROM python:3.10

WORKDIR /app
COPY . .

RUN pip install -r requirements.txt
RUN pip install streamlit tensorflow mediapipe

EXPOSE 8501

CMD ["streamlit", "run", "scripts/dashboard_app.py", "--server.address=0.0.0.0"]
```

Build & run:
```bash
docker build -t sign-language-dashboard .
docker run -p 8501:8501 --device /dev/video0 sign-language-dashboard
```

---

## 📚 API Documentation

### WordPredictor.predict()

```python
def predict(self, landmarks: np.ndarray) -> Dict:
    """
    Args:
        landmarks: (42, 3) array from MediaPipe
                   - 42 = 21 landmarks × 2 hands
                   - 3 = (x, y, z) coordinates
    
    Returns:
        {
            "class": str,           # Gesture name (e.g., "HELLO")
            "confidence": float,    # 0.0-1.0
            "all_predictions": {    # All 37 classes with scores
                "class_name": float,
                ...
            }
        }
    """
```

### PredictionStabilizer.update()

```python
def update(self, predicted_class: str, confidence: float) -> Tuple[str, bool]:
    """
    Args:
        predicted_class: Current prediction (e.g., "HELLO")
        confidence: Confidence score (0.0-1.0)
    
    Returns:
        (confirmed_class, is_confirmed)
        - confirmed_class: Stabilized word or None
        - is_confirmed: True if word should be added to sentence
    """
```

### SentenceManager.get_state()

```python
def get_state(self) -> Dict:
    """
    Returns:
        {
            "words": ["HELLO", "HOW"],
            "word_count": 2,
            "duration": 12.5,  # seconds
            "last_word": "HOW",
            "sentence": "HELLO HOW"
        }
    """
```

---

## 🎓 References & Resources

### Papers & Algorithms
- **MediaPipe Hands**: https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker
- **BiLSTM**: Graves & Schmidhuber (2005) "Framewise phoneme classification with bidirectional LSTM and other neural network architectures"
- **Attention Mechanism**: Bahdanau et al. (2015) "Neural Machine Translation by Jointly Learning to Align and Translate"

### Libraries
- TensorFlow: https://www.tensorflow.org/
- MediaPipe: https://mediapipe.dev/
- Streamlit: https://streamlit.io/
- pyttsx3: https://pyttsx3.readthedocs.io/

### Related Projects
- Google MediaPipe Gesture Recognizer: https://ai.google.dev/edge/mediapipe/solutions/vision/gesture_recognizer
- TensorFlow Sign Language: https://github.com/tensorflow/examples/blob/master/tensorflow_examples/models/asl_recognizer/

---

## 📞 Support & Contribution

### Reporting Issues
1. Check `TROUBLESHOOTING.md` first
2. Gather system info (`python --version`, GPU status, etc.)
3. Screenshot of error
4. Recreate minimal example

### Contributing Improvements
1. Fork repository
2. Create feature branch: `git checkout -b feature/improvement`
3. Test thoroughly
4. Submit pull request with description

---

**This system demonstrates real-time gesture recognition at scale with professional UX!** 🤟

---

Generated: 2024
Version: 1.0
Last Updated: 2024
