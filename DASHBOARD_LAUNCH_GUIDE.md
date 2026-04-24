# 🎯 Dashboard Quick Launch Guide

Get your professional sign language communication dashboard running in less than 5 minutes!

---

## ✅ Pre-Launch Checklist

### Step 1: Verify Virtual Environment

Open PowerShell and navigate to the project directory:

```powershell
cd D:\Arohi
```

**Check if .venv_infer is already set up:**

```powershell
dir .venv_infer
```

If the folder exists, activate it:

```powershell
.\.venv_infer\Scripts\Activate.ps1
```

You should see:
```
(.venv_infer) PS D:\Arohi>
```

**If .venv_infer doesn't exist, create it:**

```powershell
python -m venv .venv_infer
.\.venv_infer\Scripts\Activate.ps1
```

---

## 📦 Step 2: Install Dashboard Dependencies

With the virtual environment activated, install all required packages:

```powershell
pip install streamlit streamlit-webrtc av pillow opencv-python opencv-contrib-python
```

**Expected output:**
```
Successfully installed streamlit-1.x.x streamlit-webrtc-0.x.x av-x.x.x pillow-x.x.x
```

---

## 🎮 Step 3: Verify Model Files Exist

Check that the trained model is in place:

```powershell
ls models/
```

You should see:
```
sign_language_model.h5
label_encoder.json
```

If missing, you need to train the model first:

```powershell
python scripts/trainModelImproved.py ./processed_dataset_hands_only/sequences ./models/sign_language_model.h5
```

---

## 🚀 Step 4: Launch the Dashboard

With everything in place, start the dashboard:

```powershell
streamlit run scripts/dashboard_app.py
```

**Expected output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501

  For better performance, install Watchdog.
```

Your default web browser should automatically open to `http://localhost:8501`

---

## 🎥 Step 5: Initialize Camera

Once the dashboard loads:

1. **Allow Camera Access**: Click "Allow" when the browser asks for camera permission
2. **Check Hand Detection**: You should see your webcam feed in the left panel
3. **Move Your Hands**: Confirm that green hand landmarks appear when hands are visible
4. **Check Status**: Look for 🟢 "Hands Detected" indicator

**If camera doesn't open:**
- Go to browser settings (address bar icon) → Camera → Allow for localhost
- Restart the page (press F5)
- Try a different port: `streamlit run scripts/dashboard_app.py --server.port 8502`

---

## 🎭 Step 6: Test Your First Gesture

1. **Make a hand gesture** (from your trained vocabulary)
2. **Hold the gesture** for about 1 second
3. **Wait for stabilization** - you'll see the blue progress bar fill up
4. **Watch the word appear** in the middle panel
5. **See alternatives** - top-3 predictions with confidence scores

---

## 🔊 Step 7: Test Text-to-Speech

1. **Build a sentence** - perform 2-3 gestures in sequence
2. **See words accumulate** in the right panel
3. **Click the 🎤 Speak button**
4. **Hear sentence spoken aloud**

If no audio, check:
```powershell
python -c "import pyttsx3; pyttsx3.init().say('test').runAndWait()"
```

---

## 📊 Dashboard Status Indicators

| Indicator | Meaning |
|-----------|---------|
| 🟢 Hands Detected | Camera is capturing hands correctly |
| 🔵 Stabilizing | Building confidence in prediction |
| 🔴 Low Confidence | Increase gesture clarity |
| ⚙️ Processing | Model is predicting |
| ✅ Confirmed | Word automatically added to sentence |

---

## 🎮 Quick Reference: Controls

### Dashboard Buttons (Right Panel)
- **🔄 Show Alternatives** → View top-5 predictions
- **✅ Confirm Word** → Manually add current word
- **🗑️ Remove Last** → Delete last word from sentence
- **❌ Clear All** → Clear entire sentence
- **🎤 Speak** → Convert to speech
- **💾 Export** → Save conversation to JSON

### Sidebar Settings (Left Side)
- **Confidence Threshold** → Adjust prediction sensitivity
- **Stability Frames** → How long to confirm words
- **Speech Rate** → Words per minute for TTS

---

## 🔧 Common Tasks

### ❓ "Prediction not working"
**Check:**
1. Are hands visible in camera feed? (Look for white dots = landmarks)
2. Is confidence threshold too high? (Try lowering to 0.60)
3. Is the gesture in your training vocabulary? (37 classes trained)

### ❓ "Words not staying in sentence"
**Check:**
1. Are words actually being predicted? (Check middle panel)
2. Is stabilization set too high? (Try 10-12 frames)
3. Are gestures being held long enough? (Hold 1-2 seconds minimum)

### ❓ "TTS not working"
**Fix:**
```powershell
pip install --upgrade pyttsx3
python -c "import pyttsx3; engine = pyttsx3.init(); engine.say('test'); engine.runAndWait()"
```

### ❓ "Dashboard running slowly"
**Optimize:**
1. Lower stability frames (reduce from 15 to 10)
2. Increase confidence threshold (0.75 instead of 0.70)
3. Reduce webcam resolution (browser settings)
4. Close other applications

---

## 📈 Advanced: Running Tests

### Test Individual Components

**Test gesture recognition only:**
```powershell
python scripts/word_predictorImproved.py
```

**Test sentence pipeline (CLI version):**
```powershell
python scripts/word_to_sentence_pipeline.py
```

**Test model loading:**
```python
python
>>> from word_predictorImproved import WordPredictor
>>> wp = WordPredictor(model_path='models/sign_language_model.h5')
>>> print("✓ Model loaded successfully")
>>> wp.get_classes()  # Should show 37 gesture classes
```

---

## 💾 Working with Session Logs

### Export Your Session

The dashboard automatically saves sessions to `logs/` folder:

```powershell
ls logs/
```

Each file contains:
- Timestamp of session
- All spoken sentences
- Word count and duration
- Average confidence scores

### View Session Data

```bash
cat logs/session_*.json
```

---

## 🌐 Access Dashboard from Different Device

Want to use the dashboard from your phone while signing?

**Step 1:** Find your computer's IP:
```powershell
ipconfig
```
Look for "IPv4 Address" (e.g., 192.168.1.100)

**Step 2:** Start dashboard with network access:
```powershell
streamlit run scripts/dashboard_app.py --server.address 0.0.0.0
```

**Step 3:** Open from your phone:
```
http://192.168.1.100:8501
```

---

## 🎓 Training Tips for Better Recognition

### Gesture Tips
✅ **Be consistent** - Use the same hand movements
✅ **Be clear** - Make exaggerated, distinct gestures
✅ **Hold still** - Keep gestures steady for ~1 second
✅ **Face camera** - Position yourself straight to camera
✅ **Good light** - Use bright, natural lighting

### Accuracy Tips
✅ Test individual gestures first
✅ Build short 2-3 word sentences initially
✅ Increase stability frames if getting false positives
✅ Lower confidence threshold if getting misses

### Common Issues
❌ Hands not visible → Move closer to camera
❌ Low confidence → Better lighting needed
❌ Wrong word predicted → Gesture doesn't match training data
❌ Words not stabilizing → Make gestures slower, clearer

---

## 📚 Full Documentation

For complete documentation with advanced features:

```bash
# View the comprehensive dashboard guide
notepad DASHBOARD_README.md
```

---

## ⏱️ Typical Session Flow

1. **Launch** (30 seconds)
   ```powershell
   streamlit run scripts/dashboard_app.py
   ```

2. **Initialize** (10 seconds)
   - Dashboard loads
   - Camera activates
   - Model loads
   - Shows green "Hands Detected"

3. **Perform Gestures** (varies)
   - Each gesture takes 1-2 seconds
   - Auto-stabilizes (0.5-1 second)
   - Word appears in sentence

4. **Build Sentence** (1-3 minutes)
   - Perform 4-10 gestures
   - Watch sentence build
   - Edit with Remove/Clear buttons

5. **Speak Sentence** (5-10 seconds)
   - Click 🎤 Speak
   - Listen to spoken sentence
   - See in conversation history

6. **Export Session** (5 seconds)
   - Click 💾 Export
   - Conversation saved to `logs/`

---

## ✨ You're Ready!

Everything is set up. Launch the dashboard now:

```powershell
(.venv_infer) PS D:\Arohi> streamlit run scripts/dashboard_app.py
```

**The future of sign language communication starts here! 🤟**

---

## 🆘 Still Having Issues?

1. **Dashboard won't start?** → Check Python version: `python --version` (need 3.8+)
2. **Camera not opening?** → Grant browser permissions + restart page
3. **Model not found?** → Check: `ls models/sign_language_model.h5`
4. **Dependencies missing?** → Reinstall: `pip install -r requirements.txt`
5. **Low FPS?** → Close other apps + try different video codec

**For debugging:**
```powershell
streamlit run scripts/dashboard_app.py --logger.level=debug
```

---

Happy signing! 🤟
