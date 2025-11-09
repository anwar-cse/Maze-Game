# 🧪 Quick Testing Guide for New Features

## 🔒 **Test Level Progression (2 minutes)**

### **First Run:**
1. **🚀 Start game** - Only "Easy" is clickable (blue/green)
2. **👀 Observe** - "Medium" and "Hard" are gray with 🔒
3. **🎮 Play Easy Manual** - Complete the maze quickly
4. **🏆 Win screen** - Look for "🔓 NEW LEVEL UNLOCKED!" message
5. **🔄 Return to menu** - "Medium" is now unlocked!

### **Progression Test:**
1. **🎮 Complete Medium** - Unlocks "Hard"
2. **📂 Check files** - `progress.json` shows `"unlocked_levels": [1, 2, 3]`
3. **🔄 Restart game** - All levels remain unlocked (persistence test)

## 🏆 **Test Scoring System (3 minutes)**

### **Score Mechanics:**
1. **🎮 Play Easy Manual**
2. **👀 Watch HUD** - "Steps: X" counter increases with movement
3. **🏃‍♂️ Complete with ~30 steps in ~40 seconds**
4. **📊 Note score** - Should be around 400+ points

### **High Score Test:**
1. **🔄 Play Easy again**
2. **🐌 Complete with ~60 steps in ~80 seconds** 
3. **📊 Compare scores** - Should be lower (~200 points)
4. **📂 Check** - `high_scores.json` saves the higher score

### **Different Difficulties:**
1. **🎮 Play Medium** - Notice 1.5x score multiplier
2. **🎮 Play Hard** - Notice 2.0x score multiplier
3. **📊 Compare** - Same performance = higher score on harder levels

## ⚡ **Quick Verification Checklist**

### **🔒 Level Progression:**
- [ ] Start with only Easy unlocked
- [ ] Medium unlocks after completing Easy
- [ ] Hard unlocks after completing Medium  
- [ ] Locked levels show 🔒 and are unclickable
- [ ] Progress persists after restarting game

### **🏆 Scoring System:**
- [ ] Steps counter shows during gameplay
- [ ] Score displayed on win screen
- [ ] Higher scores for faster completion
- [ ] Higher scores for fewer steps
- [ ] Difficulty multiplier affects final score
- [ ] "NEW HIGH SCORE!" appears when appropriate
- [ ] High scores persist between sessions

### **💾 File Creation:**
- [ ] `progress.json` created after first completion
- [ ] `high_scores.json` created after first completion
- [ ] Both files update correctly

## 🎯 **Expected File Contents**

### **After completing Easy:**
**`progress.json`:**
```json
{
  "unlocked_levels": [1, 2]
}
```

**`high_scores.json`:**
```json
{
  "Easy_M": {
    "score": 425,
    "time": 45.67,
    "steps": 32
  }
}
```

## 🚨 **Troubleshooting**

### **If levels don't unlock:**
1. Check console for error messages
2. Verify `progress.json` is created in game directory
3. Ensure you're completing levels (reaching red goal)

### **If scores aren't saved:**
1. Check `high_scores.json` exists
2. Verify you're playing single-player modes (M or A)
3. Multiplayer mode doesn't track scores

**Total test time: ~5 minutes for full feature verification!** ⚡