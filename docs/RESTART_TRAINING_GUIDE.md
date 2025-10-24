# 🔄 Restart Training Guide - After Loss Explosion Fix

## 🚨 Current Situation

**Training failed due to loss explosion:**
```
Step 30: loss = 381835622 ❌
         grad_norm = nan   ❌
```

**Root cause:** Learning rate too high (2e-4)

**Fix applied:** Reduced to 1e-5 ✅

---

## 🚀 How to Restart (Step-by-Step)

### **Step 1: Stop Current Training**

```
1. Go to terminal running training
2. Press Ctrl+C
3. Wait for training to stop
```

---

### **Step 2: Restart Application**

```batch
# In terminal:
start_optimized.bat
```

**Wait for:**
```
* Running on local URL: http://127.0.0.1:7860
```

---

### **Step 3: Import Dataset (Quick - Cached)**

**In Browser → Tab 📁 Dataset:**

1. Dataset Path: `datasets\sample_lao` (same as before)
2. Click **"📥 Import Dataset"**
3. **Will load from cache** - very fast! ✅

**Expected:**
```
✅ Dataset loaded!
91750 train, 11468 val, 11470 test
(Loaded from cache in 1 second)
```

---

### **Step 4: Configure with NEW Learning Rate**

**In Browser → Tab 🤖 Model:**

**IMPORTANT - Change these:**

| Setting | OLD (Wrong) | NEW (Correct) |
|---------|-------------|---------------|
| **Learning Rate** | ~~2e-4~~ ❌ | **1e-5** ✅ |
| Batch Size | 12 | 12 ✅ |
| Epochs | 3 | 3 ✅ |
| Max Seq Length | 512 | 512 ✅ |
| Gradient Accum | 24 | 24 ✅ |
| Workers | 6 | 6 ✅ |
| torch.compile | False | False ✅ |
| Cache Images | False | False ✅ |

**Click:** **"💾 Save Configuration"**

---

### **Step 5: Start Training Again**

**In Browser → Tab 🎯 Training:**

1. Click **"▶️ Start Training"**
2. Wait 2-3 minutes for model loading
3. Watch for first loss values

---

## ✅ What to Expect (Correct Behavior)

### **First 10 Steps:**
```
Step 1:  loss = 2.5-3.0   ✅ Normal starting point
Step 2:  loss = 2.4-2.9   ✅ Slight decrease
Step 5:  loss = 2.3-2.7   ✅ Continuing down
Step 10: loss = 2.2-2.5   ✅ Stable decrease
```

### **Gradient Norms:**
```
grad_norm = 0.5-2.0  ✅ Healthy range
grad_norm = nan      ❌ NEVER (means explosion)
```

### **GPU Utilization:**
```
GPU-Util: 95-99%  ✅
Memory: 21-22GB   ✅
Temp: 45-55°C     ✅
```

---

## ⚠️ Warning Signs

### **If You See These - STOP IMMEDIATELY:**

❌ **Loss > 10** at any step
❌ **grad_norm > 10**
❌ **grad_norm = nan**
❌ **Loss increasing** instead of decreasing

**If this happens:**
1. Stop training (Ctrl+C)
2. Reduce learning rate to **5e-6**
3. Restart again

---

## 📊 Training Timeline

### **With Correct Settings (LR=1e-5):**

```
Time 0:      Model loading (2-3 min)
Time 5 min:  Step 10-20 (warmup phase)
Time 10 min: Step 50-60 (stable phase)
Time 30 min: Step 200+ (full speed)
Time 2 hrs:  Training complete ✅
```

### **Expected Speed:**
```
Steps 1-100:   Slower (warmup)
Steps 100+:    220-280 samples/sec
Total time:    ~2 hours
```

---

## 🎯 Monitoring Checklist

### **Every 5 Minutes, Check:**

- [ ] Loss is decreasing (not increasing)
- [ ] Loss is < 5 (not > 10)
- [ ] grad_norm is 0.5-2.0 (not nan)
- [ ] GPU utilization 95%+
- [ ] No error messages

### **Every 30 Minutes, Check:**

- [ ] Checkpoint saved
- [ ] Loss continuing to decrease
- [ ] No memory issues
- [ ] Temperature < 85°C

---

## 📈 Expected Loss Curve

### **Correct Training:**
```
Epoch 0.0: loss = 2.5
Epoch 0.1: loss = 2.2
Epoch 0.2: loss = 1.9
Epoch 0.5: loss = 1.5
Epoch 1.0: loss = 1.2
Epoch 2.0: loss = 0.8
Epoch 3.0: loss = 0.5  ✅ Good!
```

### **Wrong Training (Explosion):**
```
Epoch 0.0: loss = 20
Epoch 0.01: loss = 162
Epoch 0.01: loss = 381835622  ❌ EXPLODED!
```

---

## 🔧 Troubleshooting

### **Issue 1: Loss Still Explodes**

**Symptoms:**
```
loss > 10 at step 10
```

**Solution:**
```python
# Use even lower learning rate
learning_rate = 5e-6  # Half of 1e-5
```

---

### **Issue 2: Loss Not Decreasing**

**Symptoms:**
```
loss stays at 2.5 for 100+ steps
```

**Solution:**
```python
# Check if learning rate too low
# Or increase to 2e-5 (but monitor carefully)
```

---

### **Issue 3: Out of Memory**

**Symptoms:**
```
CUDA out of memory
```

**Solution:**
```python
gradient_accumulation_steps = 32  # From 24
# Or reduce max_seq_length to 256
```

---

## 📚 Learning Rate Reference

### **Safe Ranges for Qwen2-VL:**

| Learning Rate | Risk | Use Case |
|---------------|------|----------|
| **1e-5** | ✅ Safe | **Recommended** |
| 2e-5 | ⚠️ Medium | If 1e-5 too slow |
| 5e-5 | ⚠️ High | Advanced users |
| 1e-4 | ❌ Risky | Not recommended |
| 2e-4 | ❌ Dangerous | Will explode |

---

## ✅ Success Criteria

### **Training is Successful If:**

✅ Loss starts at 2-3 (not 20+)
✅ Loss decreases steadily
✅ grad_norm is 0.5-2.0 (not nan)
✅ No explosions for 100+ steps
✅ GPU utilization 95%+
✅ Checkpoints saving regularly

### **Training is Failed If:**

❌ Loss > 10 at any point
❌ grad_norm = nan
❌ Loss increases instead of decreases
❌ Training crashes
❌ Out of memory errors

---

## 🎉 Final Checklist

### **Before Starting:**

- [ ] App restarted (`start_optimized.bat`)
- [ ] Dataset imported (cached - fast)
- [ ] Learning rate set to **1e-5** ✅
- [ ] Configuration saved
- [ ] Ready to start training

### **After Starting:**

- [ ] First loss is 2-3 (not 20+)
- [ ] Loss decreasing
- [ ] No nan gradients
- [ ] GPU at 95%+
- [ ] No errors

### **During Training:**

- [ ] Monitor every 5-10 minutes
- [ ] Check loss curve
- [ ] Verify checkpoints
- [ ] Watch for warnings

---

## 🚀 Quick Commands

### **Restart App:**
```batch
start_optimized.bat
```

### **Monitor GPU:**
```batch
nvidia-smi -l 1
```

### **Check Logs:**
```batch
type logs\app.log
```

---

## 📞 Summary

### **What Happened:**
- ❌ Training exploded (loss = 381M)
- ❌ Learning rate too high (2e-4)

### **What We Fixed:**
- ✅ Reduced LR: 2e-4 → 1e-5 (20x safer)
- ✅ Increased warmup: 100 → 500 steps
- ✅ More stable settings

### **What To Do:**
1. **Stop** current training
2. **Restart** app
3. **Import** dataset (cached)
4. **Set LR** to 1e-5
5. **Start** training
6. **Monitor** first 10 steps

### **Expected:**
- ✅ Loss starts at 2-3
- ✅ Decreases steadily
- ✅ No explosions
- ✅ Completes in ~2 hours

---

**Ready to restart with stable settings! 🚀**

---

**Guide Created:** 2025-10-05 12:21  
**Status:** ✅ Ready to use  
**New Learning Rate:** 1e-5 (safe)
