# 📋 Batch Files Guide - คู่มือไฟล์ .bat

## 🎯 ไฟล์ที่ควรใช้ (แนะนำ!)

### **1. start.bat** ⭐ (แนะนำที่สุด!)
```batch
start.bat
```
**จุดประสงค์:**
- รัน app_stable.py (เวอร์ชันล่าสุด)
- ตรวจสอบ Python และ packages
- Auto-install ถ้าขาด
- แสดงข้อมูลระบบ

**ใช้เมื่อ:**
- ✅ ใช้งานทั่วไป (แนะนำ!)
- ✅ เริ่มต้นใช้งาน
- ✅ ต้องการ UI ภาษาไทย
- ✅ ต้องการความเสถียรสูง

---

### **2. compare_versions.bat** 🔄
```batch
compare_versions.bat
```
**จุดประสงค์:**
- เปรียบเทียบเวอร์ชันต่างๆ
- เลือกรันเวอร์ชันที่ต้องการ
- ดู feature comparison

**ใช้เมื่อ:**
- ✅ ต้องการเปรียบเทียบ
- ✅ ทดสอบเวอร์ชันเก่า
- ✅ ดู features ต่างๆ

---

### **3. test_all.bat** 🧪
```batch
test_all.bat
```
**จุดประสงค์:**
- รันทดสอบทั้งหมด
- ตรวจสอบระบบ
- Verify installation

**ใช้เมื่อ:**
- ✅ ทดสอบระบบ
- ✅ ตรวจสอบ setup
- ✅ Verify components

---

## ⚠️ ไฟล์เก่า (ไม่แนะนำ)

### **4. RUN.bat** ❌ (เก่า - ไม่แนะนำ)
```batch
RUN.bat
```
**ปัญหา:**
- เป็น menu system เก่า
- ซับซ้อน
- มี options เยอะเกินไป
- ไม่ได้ update

**ทำไมไม่ใช้:**
- ❌ เก่า ไม่ได้ maintenance
- ❌ ซับซ้อนเกินไป
- ❌ มี bugs
- ✅ **ใช้ start.bat แทน**

---

### **5. RUN_FIXED.bat** ❌ (เก่า)
```batch
RUN_FIXED.bat
```
**ปัญหา:**
- รัน app_fixed.py (เวอร์ชันเก่า)
- Performance ต่ำ
- ไม่มี optimization

**ทำไมไม่ใช้:**
- ❌ เวอร์ชันเก่ามาก
- ❌ ช้ากว่า
- ✅ **ใช้ start.bat แทน**

---

### **6. start_training_ui.bat** ❌ (เก่า)
```batch
start_training_ui.bat
```
**ปัญหา:**
- รัน app เวอร์ชันเก่า
- ไม่ได้ update

**ทำไมไม่ใช้:**
- ❌ Deprecated
- ✅ **ใช้ start.bat แทน**

---

### **7. start_optimized.bat** ❌ (เก่า)
```batch
start_optimized.bat
```
**ปัญหา:**
- รัน app_optimized.py
- UI ภาษาอังกฤษ
- ไม่มี features ใหม่

**ทำไมไม่ใช้:**
- ❌ UI เก่า
- ❌ ไม่มี error notifications
- ✅ **ใช้ start.bat แทน**

---

### **8. start_stable.bat** ⚠️ (ใช้ได้ แต่ start.bat ดีกว่า)
```batch
start_stable.bat
```
**จุดประสงค์:**
- รัน app_stable.py
- เหมือน start.bat แต่ไม่มี checks

**ทำไมไม่ใช้:**
- ⚠️ ไม่มี system checks
- ⚠️ ไม่ auto-install
- ✅ **ใช้ start.bat แทน (ดีกว่า)**

---

## 🛠️ ไฟล์ Utility

### **9. cleanup_unused.bat** 🗑️
```batch
cleanup_unused.bat
```
**จุดประสงค์:**
- ลบไฟล์เก่าที่ไม่ใช้
- ย้ายไป archive
- ทำความสะอาด

**ใช้เมื่อ:**
- ✅ ต้องการทำความสะอาด
- ✅ ลบไฟล์เก่า
- ✅ จัดระเบียบ

---

### **10. cleanup_docs.bat** 🗑️
```batch
cleanup_docs.bat
```
**จุดประสงค์:**
- ลบ documentation เก่า
- จัดระเบียบ docs

**ใช้เมื่อ:**
- ✅ เอกสารเยอะเกินไป
- ✅ ต้องการทำความสะอาด

---

### **11. fix_model.bat** 🔧
```batch
fix_model.bat
```
**จุดประสงค์:**
- แก้ไข model issues
- ดาวน์โหลด model ใหม่

**ใช้เมื่อ:**
- ✅ Model มีปัญหา
- ✅ ต้องการ re-download

---

## 📊 สรุปแบบตาราง

| ไฟล์ | สถานะ | ใช้งาน | แนะนำ |
|------|-------|--------|-------|
| **start.bat** | ✅ ใหม่ | ใช้งานหลัก | ⭐⭐⭐⭐⭐ |
| **compare_versions.bat** | ✅ ใหม่ | เปรียบเทียบ | ⭐⭐⭐⭐ |
| **test_all.bat** | ✅ ใหม่ | ทดสอบ | ⭐⭐⭐⭐ |
| **cleanup_unused.bat** | ✅ ใหม่ | ทำความสะอาด | ⭐⭐⭐ |
| **cleanup_docs.bat** | ✅ ใหม่ | ทำความสะอาด | ⭐⭐⭐ |
| **fix_model.bat** | ✅ ใหม่ | แก้ไข model | ⭐⭐⭐ |
| **start_stable.bat** | ⚠️ เก่า | ใช้ได้ | ⭐⭐ |
| **RUN.bat** | ❌ เก่า | ไม่แนะนำ | ⭐ |
| **RUN_FIXED.bat** | ❌ เก่า | ไม่แนะนำ | ⭐ |
| **start_training_ui.bat** | ❌ เก่า | ไม่แนะนำ | ⭐ |
| **start_optimized.bat** | ❌ เก่า | ไม่แนะนำ | ⭐ |

---

## 🎯 คำแนะนำการใช้งาน

### **สำหรับการใช้งานทั่วไป:**

```batch
# 1. เริ่มใช้งาน (แนะนำ!)
start.bat

# 2. ถ้าต้องการเปรียบเทียบ
compare_versions.bat

# 3. ถ้าต้องการทดสอบ
test_all.bat
```

---

### **สำหรับทำความสะอาด:**

```batch
# 1. ลบไฟล์เก่า
cleanup_unused.bat

# 2. ลบเอกสารเก่า
cleanup_docs.bat
```

---

### **สำหรับแก้ปัญหา:**

```batch
# 1. แก้ไข model
fix_model.bat

# 2. ทดสอบระบบ
test_all.bat
```

---

## 🗑️ ไฟล์ที่ควรลบ

### **ลบได้เลย (เก่า ไม่ใช้):**

```batch
del RUN_FIXED.bat
del start_training_ui.bat
del start_optimized.bat
```

**หรือใช้:**
```batch
cleanup_unused.bat
```

---

### **เก็บไว้ (อาจใช้):**

- ✅ **start.bat** - ใช้หลัก
- ✅ **compare_versions.bat** - เปรียบเทียบ
- ✅ **test_all.bat** - ทดสอบ
- ✅ **cleanup_unused.bat** - ทำความสะอาด
- ⚠️ **RUN.bat** - เก็บไว้ก่อน (legacy)

---

## 📝 สร้าง Launcher ใหม่

ให้ผมสร้าง launcher หลักที่ง่ายขึ้น:

### **MAIN.bat** (ใหม่!)

```batch
@echo off
cls
color 0B
echo.
echo ============================================================
echo          OCR Fine-tuning - Main Launcher
echo ============================================================
echo.
echo   เลือกการทำงาน:
echo.
echo   1. เริ่มใช้งาน (Start Training UI)
echo   2. เปรียบเทียบเวอร์ชัน
echo   3. ทดสอบระบบ
echo   4. ทำความสะอาด
echo   5. ออก
echo.
echo ============================================================
echo.

set /p choice="เลือก (1-5): "

if "%choice%"=="1" goto start
if "%choice%"=="2" goto compare
if "%choice%"=="3" goto test
if "%choice%"=="4" goto cleanup
if "%choice%"=="5" goto end

:start
start.bat
goto end

:compare
compare_versions.bat
goto end

:test
test_all.bat
goto end

:cleanup
cleanup_unused.bat
goto end

:end
```

---

## ✅ สรุป

### **ใช้ไฟล์เหล่านี้:**

1. **start.bat** ⭐⭐⭐⭐⭐
   - ใช้งานหลัก
   - รัน app_stable.py
   - ตรวจสอบระบบ

2. **compare_versions.bat** ⭐⭐⭐⭐
   - เปรียบเทียบเวอร์ชัน
   - เลือกรันเวอร์ชันต่างๆ

3. **test_all.bat** ⭐⭐⭐⭐
   - ทดสอบระบบ
   - Verify installation

4. **cleanup_unused.bat** ⭐⭐⭐
   - ทำความสะอาด
   - ลบไฟล์เก่า

---

### **ไม่ต้องใช้:**

- ❌ RUN.bat (เก่า)
- ❌ RUN_FIXED.bat (เก่า)
- ❌ start_training_ui.bat (เก่า)
- ❌ start_optimized.bat (เก่า)

---

### **Quick Start:**

```batch
# เริ่มใช้งาน
start.bat

# หรือ
compare_versions.bat
```

---

**ใช้ start.bat เป็นหลัก! ง่ายและครบที่สุด! 🚀**

---

**Created:** 2025-10-05 12:59  
**Status:** ✅ Complete guide  
**Recommendation:** Use start.bat
