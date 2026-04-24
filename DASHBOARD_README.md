# 🤟 Sign Language Communication Dashboard

A professional, interactive web-based dashboard for real-time sign language recognition, sentence formation, error correction, and text-to-speech synthesis.

## 📊 System Overview

### Architecture

```
Webcam Input
    ↓
MediaPipe Hand Detection (21 landmarks per hand)
    ↓
Feature Extraction (126 normalized features)
    ↓
Temporal Sequence Buffer (120 frames)
    ↓
Deep Learning Model (TensorFlow)
    ↓
Word Prediction with Confidence Score
    ↓
Error Correction Module (Alternative Suggestions)
    ↓
Prediction Stabilization (Auto-Confirmation)
    ↓
Sentence Manager (Word Accumulation)
    ↓
Session Logger (History Tracking)
    ↓
Text-to-Speech Engine (pyttsx3)
    ↓
Dashboard Display & Metrics
```

---

## 🎯 Key Features

### 1. **Real-Time Gesture Recognition**
- Live webcam feed with hand landmark visualization
- Top-3 predicted words with confidence scores
- 20-30 FPS processing capability

### 2. **Intelligent Word Confirmation**
- **Automatic Stabilization**: Confirms words when prediction is stable across multiple frames
- **Manual Confirmation**: SPACE key or button to manually confirm current word
- **Alternative Suggestions**: View and select from top-5 similar gestures
- **Confidence Threshold**: Configurable minimum confidence for predictions

### 3. **Sentence Building**
- Dynamic sentence accumulation as words are confirmed
- Word counter and session duration tracking
- Remove last word (BACKSPACE)
- Clear entire sentence (C key)
- Edit/undo functionality

### 4. **Error Correction**
- View alternative predictions ranked by similarity
- One-click selection of correct word
- Spell-check powered by similarity matching
- Undo/correction tracking

### 5. **Text-to-Speech Synthesis**
- Offline speech synthesis using pyttsx3
- Configurable speech rate (80-250 WPM)
- Multiple voice options
- Async speech output (non-blocking)

### 6. **Conversation History**
- Complete transcript of all spoken sentences
- Timestamp tracking for each sentence
- Session statistics (word count, duration, confidence)
- Export session data to JSON

### 7. **Performance Monitoring**
- Real-time FPS counter
- Inference latency tracking
- Confidence score visualization
- Session duration timer

### 8. **Professional Dashboard UI**
- Three-panel layout (Webcam | Predictions | Sentence Builder)
- Responsive web interface
- Sidebar configuration panel
- Color-coded status indicators
- Conversation history panel

---

## 🚀 Quick Start

### 1. Ensure Virtual Environment is Active

```powershell
(.venv_infer) PS D:\Arohi>
```

### 2. Run the Dashboard

```powershell
streamlit run scripts/dashboard_app.py
```

The dashboard will open in your default web browser at `http://localhost:8501`

### 3. Allow Camera Access

Grant permission for the application to access your webcam when prompted.

---

## 📖 Dashboard Layout

### **Left Panel - Webcam Feed**
```
┌─────────────────────────────┐
│ 📹 WEBCAM FEED              │
│                             │
│     [Live Video Stream]     │
│     (Hand landmarks overlay)│
│                             │
│ Status: 🟢 Hands Detected   │
│ FPS: 24.5                   │
└─────────────────────────────┘
```

### **Middle Panel - Word Prediction**
```
┌─────────────────────────────┐
│ 🎯 WORD PREDICTION          │
│                             │
│ Current Prediction: HELLO   │
│ Confidence: 92.3%           │
│ [████████░] Stabilizing    │
│                             │
│ Top Alternatives:           │
│ - HELLO (92%)               │
│ - HELP (5%)                 │
│ - HI (3%)                   │
│                             │
│ [✅ Confirm] [🔄 Correct]  │
└─────────────────────────────┘
```

### **Right Panel - Sentence Builder**
```
┌─────────────────────────────┐
│ 📝 SENTENCE BUILDER         │
│                             │
│ ┌───────────────────────┐  │
│ │ HELLO HOW ARE YOU     │  │
│ └───────────────────────┘  │
│                             │
│ Words: 4  Duration: 12.3s  │
│                             │
│ [🗑️ Remove] [❌ Clear]     │
│ [🎤 Speak]  [💾 Save]     │
└─────────────────────────────┘
```

### **Bottom - Conversation History & Stats**
```
┌────────────────┬──────────────────┐
│ 💬 HISTORY    │ 📊 STATISTICS    │
│               │                   │
│ 1. HELLO      │ Sentences: 5      │
│ 2. HOW ARE    │ Total Words: 18   │
│    YOU        │ Avg Conf: 89.2%   │
│ 3. I AM FINE  │ Duration: 2m 34s  │
│ 4. THANK YOU  │                   │
│               │                   │
└────────────────┴──────────────────┘
```

---

## 🎮 Controls

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| **SPACE** | Manually confirm current prediction |
| **ENTER** | Convert sentence to speech |
| **BACKSPACE** | Remove last word from sentence |
| **C** | Clear entire sentence |
| **R** | Reset/start over |
| **Q** | Quit application |

### Dashboard Buttons

- **🔄 Show Alternatives** - Display top-5 alternative predictions
- **✅ Confirm Word** - Manually add current word to sentence
- **🗑️ Remove Last** - Delete the last word from sentence
- **❌ Clear All** - Clear the entire sentence buffer
- **🎤 Speak** - Convert sentence to speech
- **💾 Export Session** - Save conversation history to JSON

---

## ⚙️ Configuration

### Sidebar Settings

#### **Model Settings**
- **Confidence Threshold** (0.3 - 0.95)
  - Higher = stricter predictions
  - Default: 0.70
  - Recommended: 0.65 - 0.75

#### **Stabilization Settings**
- **Stability Frames** (5 - 30)
  - More frames = more stable but slower
  - Default: 15 frames (~0.5-0.7 seconds)
  - Recommended: 12 - 20

- **Min Hold Frames** (3 - 15)
  - Minimum frames a prediction must be held
  - Default: 5 frames
  - Recommended: 4 - 8

#### **TTS Settings**
- **Speech Rate** (80 - 250 WPM)
  - Words per minute
  - Default: 150 WPM
  - Recommended: 120 - 180 for clarity

---

## 💡 Usage Examples

### Example 1: Building a Simple Sentence

**User Action:**
1. Perform gesture for "HELLO"
2. System detects and stabilizes (1.5 seconds)
3. Word automatically confirms
4. User performs gesture for "HOW"
5. System confirms "HOW"
6. User performs gesture for "ARE"
7. System confirms "ARE"
8. Click **🎤 Speak** button
9. System speaks: "HELLO HOW ARE"

### Example 2: Correcting a Misrecognition

**User Action:**
1. Perform gesture intended as "WANT"
2. System incorrectly predicts "WALK" (confidence 78%)
3. Click **🔄 Show Alternatives**
4. See alternatives: WALK (78%), WANT (15%), WATER (5%)
5. Click "→ WANT" button
6. System adds "WANT" to sentence
7. Continue building sentence

### Example 3: Editing a Sentence

**User Action:**
1. Sentence reads: "HELLO HOW ARE YOU"
2. Realize the last word was wrong
3. Click **🗑️ Remove Last**
4. Sentence now reads: "HELLO HOW ARE"
5. Perform correct gesture for "WE"
6. Click **✅ Confirm Word**
7. Sentence now reads: "HELLO HOW ARE WE"
8. Click **🎤 Speak**

---

## 📊 Performance Metrics

### Real-Time Display
- **FPS**: Frames processed per second (Target: 20-30 FPS)
- **Inference Time**: Model prediction latency (typically 50-150ms)
- **Stabilization Progress**: Visual bar showing confirmation progress
- **Confidence Score**: Current prediction confidence (0-100%)

### Session Statistics
- **Total Sentences**: Number of complete sentences spoken
- **Total Words**: Cumulative word count
- **Average Confidence**: Mean confidence across all predictions
- **Session Duration**: Time elapsed since session start

---

## 🔧 Advanced Features

### Custom Voice Setup

Edit `scripts/tts_engine.py` to set different voices:

```python
# List available voices
engine = pyttsx3.init()
voices = engine.getProperty('voices')
for voice in voices:
    print(f"Voice: {voice.name}, ID: {voice.id}")

# Set specific voice (usually index 0=male, 1=female)
engine.setProperty('voice', voices[1].id)  # Female voice
```

### Extend Gesture Vocabulary

To add custom gestures, retrain the model:

```bash
python scripts/trainModelImproved.py \
    ./processed_dataset_hands_only/sequences \
    ./models/sign_language_model.h5 \
    --augment \
    --architecture bilstm_attention
```

### Integrate Language Model for Grammar

For production, integrate BERT or T5 for grammar correction:

```python
# In scripts/word_corrector.py
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

model = AutoModelForSeq2SeqLM.from_pretrained("pszemraj/long-t5-tglobal-base-sci-simplify")
tokenizer = AutoTokenizer.from_pretrained("pszemraj/long-t5-tglobal-base-sci-simplify")

def enhance_sentence(words):
    sentence = ' '.join(words)
    inputs = tokenizer(sentence, return_tensors="pt", max_length=512, truncation=True)
    outputs = model.generate(**inputs, max_length=128)
    return tokenizer.decode(outputs[0], skip_special_tokens=True)
```

---

## 📁 File Structure

```
scripts/
├── dashboard_app.py                 # ⭐ Main dashboard (RUN THIS)
├── prediction_stabilizer.py         # Auto-confirmation logic
├── sentence_manager.py              # Sentence buffer management
├── session_manager.py               # History and logging
├── word_corrector.py                # Error correction
├── tts_engine.py                    # Text-to-speech wrapper
├── word_to_sentence_pipeline.py    # Original CLI version
└── word_predictorImproved.py       # Single-word predictor

models/
├── sign_language_model.h5           # Trained gesture model
└── label_encoder.json               # Class mappings (37 gestures)

logs/
└── session_*.json                   # Exported session data
```

---

## 🐛 Troubleshooting

### ❌ "Camera not opening"
**Issue:** Camera permission denied or not available
**Solution:**
- Check browser camera permissions (top-right address bar)
- Try running with `streamlit run scripts/dashboard_app.py --logger.level=debug`
- Ensure no other app is using the camera

### ❌ "Model loading fails"
**Issue:** Model file not found
**Solution:**
```bash
ls models/  # Check if sign_language_model.h5 exists
```
If missing, retrain:
```bash
python scripts/trainModelImproved.py ./processed_dataset_hands_only/sequences ./models/sign_language_model.h5
```

### ❌ "Very low FPS (< 10)"
**Issue:** System is too slow
**Solution:**
- Close other applications
- Reduce webcam resolution (in browser settings)
- Use GPU acceleration if available
- Increase confidence threshold to skip low-confidence predictions

### ❌ "Words not stabilizing"
**Issue:** Gestures too quick or unclear
**Solution:**
- Increase `Min Hold Frames` to 8-10
- Make gestures more distinct and deliberate
- Improve lighting conditions
- Ensure hands are fully visible

### ❌ "No audio output from TTS"
**Issue:** pyttsx3 not initialized
**Solution:**
```bash
pip install --upgrade pyttsx3
python -c "import pyttsx3; pyttsx3.init().say('test').runAndWait()"
```

---

## 📈 Performance Optimization

### For Faster Performance:
1. **Reduce stabilization frames** to 10-12
2. **Lower confidence threshold** to 0.60-0.65
3. **Increase speech rate** to 180-200 WPM
4. **Use GPU** if available (TensorFlow will auto-detect)

### For Better Accuracy:
1. **Increase stability frames** to 18-20
2. **Raise confidence threshold** to 0.75-0.80
3. **Improve lighting** (natural light preferred)
4. **Practice consistent gestures**

---

## 🚀 Deployment

### Local Network Access
To access dashboard from other devices on your network:

```bash
streamlit run scripts/dashboard_app.py --server.address 0.0.0.0
```

Then access from another device using: `http://<your-ip>:8501`

### Docker Deployment
```dockerfile
FROM python:3.10
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "scripts/dashboard_app.py"]
```

---

## 📚 API Reference

### PredictionStabilizer
```python
from prediction_stabilizer import PredictionStabilizer

stabilizer = PredictionStabilizer(stability_frames=15, confidence_threshold=0.70)
confirmed_class, is_confirmed = stabilizer.update(predicted_class, confidence)
state = stabilizer.get_current_state()  # Get current hold count, etc.
```

### SentenceManager
```python
from sentence_manager import SentenceManager

sentence = SentenceManager()
sentence.add_word("HELLO")
sentence.remove_last_word()
current_text = sentence.get_sentence()  # "HELLO"
sentence.clear_sentence()
```

### TTSEngine
```python
from tts_engine import TTSEngine

tts = TTSEngine(rate=150, volume=1.0)
tts.speak("Hello World")  # Async by default
tts.set_rate(180)
tts.set_volume(0.8)
tts.stop()
```

### SessionManager
```python
from session_manager import SessionManager

session = SessionManager()
session.add_sentence("HELLO HOW ARE YOU", confidence_score=0.88, word_count=4)
history = session.get_conversation_history()
stats = session.get_session_stats()
log_file = session.save_session()
```

---

## 🎓 Tips for Best Results

### Gesture Clarity
✅ Use full arm and hand movements
✅ Hold each gesture for 1-2 seconds
✅ Use natural, consistent movements
✅ Position hands where camera can see them clearly

### Lighting
✅ Use natural daylight or bright indoor lighting
✅ Avoid backlighting
✅ Avoid shadows on hands
✅ Test lighting before starting

### Camera Distance
✅ Sit 0.5-2 meters from camera
✅ Keep hands fully in frame
✅ Face the camera directly
✅ Avoid extreme angles

### Gesture Order
✅ Pause briefly between words
✅ Make clear transitions between gestures
✅ Use distinct hand shapes
✅ Avoid rushing between words

---

## 📞 Support & Feedback

For issues, feature requests, or feedback:
1. Check the troubleshooting section above
2. Review the system logs in the `logs/` directory
3. Check gesture accuracy by testing individual words
4. Compare with training dataset gestures

---

## 📝 License & Credits

**Sign Language Communication Dashboard**
- Real-time gesture recognition using TensorFlow/Keras
- Hand detection powered by MediaPipe
- Interactive dashboard built with Streamlit
- Speech synthesis via pyttsx3

---

**Ready to revolutionize sign language communication! 🤟**

Start the dashboard and begin converting sign language gestures into spoken sentences in real-time!

```bash
streamlit run scripts/dashboard_app.py
```
