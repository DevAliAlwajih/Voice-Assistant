
# ================================
# مشروع: المساعد الصوتي الذكي
# Python + Tkinter + SpeechRecognition + pyttsx3 + SQLite + difflib
# هذا البرنامج يتيح للمستخدم التفاعل صوتيًا مع الحاسوب باللغة العربية
# ينفذ أوامر مثل الوقت، التاريخ، فتح مواقع وبرامج، ويخزن كل الأوامر والردود
# يدعم مطابقة تقريبية للأوامر لتقليل الأخطاء
# ================================

import tkinter as tk
from tkinter import scrolledtext
import speech_recognition as sr
import pyttsx3
from gtts import gTTS
from playsound import playsound
import tempfile
import threading
import datetime
import webbrowser
import os
import sqlite3
import difflib

# ================= إعداد المحرك الصوتي =================
engine = pyttsx3.init()

# ================= إنشاء قاعدة البيانات =================
conn = sqlite3.connect("voice_assistant.db")
cursor = conn.cursor()

def init_db():
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS commands (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            command_text TEXT,
            response_text TEXT,
            datetime TEXT
        )
    """)
    conn.commit()

def save_to_db(command, response):
    cursor.execute("INSERT INTO commands (command_text, response_text, datetime) VALUES (?, ?, ?)",
                   (command, response, str(datetime.datetime.now())))
    conn.commit()

# ================= قائمة الأوامر المدعومة =================
COMMANDS = {
    "جوجل": "فتح جوجل",
    "يوتيوب": "فتح يوتيوب",
    "ويكيبيديا": "فتح ويكيبيديا",
    "وقت او الساعة": "عرض الوقت ",
    "تاريخ": "عرض التاريخ",
    "مفكرة": "فتح المفكرة",
    "تحية": "رد التحية",
    "مرحب": "رد التحية",
    "وداع": "إنهاء البرنامج",
    "انهاء": "إنهاء البرنامج",
    "اندرويد": "فتح اندرويد ستوديو",
    "وورد": "فتح وورد",
    "اكسل": "فتح اكسل",
    "آلة حاسبة": "فتح الحاسبة",
    "كالكوليتر": "فتح الحاسبة",
    "احسب": "عملية حسابية",
    "انستقرام انستجرام": " فتح انستقرام انستجرام",
    "فيسبوك": " فتح فيسبوك",
    "تلجرام": " فتح تلجرام",
    "تك توك": " فتح تك توك",

    
}

def safe_calculate(expression):
    """حساب آمن للعمليات الحسابية دون eval."""
    ops = {ast.Add: operator.add, ast.Sub: operator.sub,
           ast.Mult: operator.mul, ast.Div: operator.truediv,
           ast.USub: operator.neg, ast.UAdd: operator.pos}
    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            return ops[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in ops:
            return ops[type(node.op)](_eval(node.operand))
        raise ValueError("عملية غير مدعومة")
    return _eval(ast.parse(expression, mode="eval"))

# ================= وظائف المساعد =================
def speak(text):
    # إذا كان النص عربيًا استخدم gTTS
    def play_arabic_voice(txt):
        try:
            temp_path = os.path.join(tempfile.gettempdir(), "voice_temp.mp3")
            tts = gTTS(txt, lang='ar')
            tts.save(temp_path)
            playsound(temp_path)
            try:
                os.remove(temp_path)
            except Exception:
                pass
        except Exception as e:
            print(f"خطأ في تشغيل الصوت: {e}")

    try:
        if any(ord(c) >= 0x0600 and ord(c) <= 0x06FF for c in text):
            threading.Thread(target=play_arabic_voice, args=(text,), daemon=True).start()
        else:
            engine.say(text)
            engine.runAndWait()
    except Exception as e:
        print(f"خطأ في تشغيل الصوت: {e}")
    log_text(f"المساعد: {text}")
    save_to_db("النظام", text)

def log_text(text):
    text_area.config(state='normal')
    text_area.insert(tk.END, text + "\n")
    text_area.config(state='disabled')
    text_area.see(tk.END)
    with open("voice_assistant_log.txt", "a", encoding="utf-8") as file:
        file.write(f"{datetime.datetime.now()}: {text}\n")

def listen_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        log_text("استمع...")
        # تسريع المعايرة للضوضاء
        r.adjust_for_ambient_noise(source, duration=0.3)
        try:
            # زيادة مدة الاستماع قليلاً
            audio = r.listen(source, timeout=3, phrase_time_limit=4)
        except sr.WaitTimeoutError:
            speak(" حاول مرة أخرى.")
            return ""
    try:
        command = r.recognize_google(audio, language="ar-AR")
        log_text(f"أنت: {command}")
        save_to_db(command, "قيد التنفيذ")
        return command.lower()
    except Exception as e:
        print(f"خطأ في التعرف على الصوت: {e}")
        speak(f"لم أفهم ما قلت، حاول مرة أخرى. : {e})")
        return ""

def fuzzy_match(command):
    # دعم أوامر مثل "افتح المفكرة" أو "افتح جوجل"
    if command.startswith("افتح"):
        rest = command.replace("افتح", "", 1).strip()
        # مطابقة تقريبية للكلمة بعد "افتح" مع cutoff أقل
        matches = difflib.get_close_matches(rest, COMMANDS.keys(), n=1, cutoff=0.5)
        if matches:
            return matches[0]
        for key in COMMANDS.keys():
            if key in rest:
                return key
    # مطابقة تقريبية للأوامر كاملة
    matches = difflib.get_close_matches(command, COMMANDS.keys(), n=1, cutoff=0.5)
    if matches:
        return matches[0]
    # إذا لم يوجد تطابق تقريبي، جرب البحث عن كلمة مفتاحية داخل الجملة
    for key in COMMANDS.keys():
        if key in command:
            return key
    return None

def execute_command():
    command = listen_command()
    if not command:
        return

    # العمليات الحسابية
    if command.startswith("احسب"):
        try:
            operation = command.replace("احسب", "").strip()
            # استبدال الكلمات العربية بالرموز الرياضية
            operation = operation.replace("زائد", "+")
            operation = operation.replace("ناقص", "-")
            operation = operation.replace("ضرب", "*")
            operation = operation.replace("قسمة", "/")
            operation = operation.replace("على", "")  # دعم "قسمة على"
            result = safe_calculate(operation)
            speak(f"النتيجة هي {result}")
            save_to_db(command, f"النتيجة هي {result}")
        except Exception:
            speak("عذرًا، لم أتمكن من حساب العملية")
            save_to_db(command, "خطأ في الحساب")
        return

    matched = fuzzy_match(command)
    if not matched:
        speak("عذرًا، لا أستطيع تنفيذ هذا الأمر حاليًا.")
        save_to_db(command, "أمر غير معروف")
        return

    # تنفيذ الأوامر
    if matched == "وقت او الساعة":
        now = datetime.datetime.now().strftime("%H:%M:%S")
        speak(f"الوقت الآن هو {now}")
        save_to_db(command, f"الوقت الآن هو {now}")
    elif matched == "تاريخ":
        today = datetime.datetime.now().strftime("%d/%m/%Y")
        speak(f"تاريخ اليوم هو {today}")
        save_to_db(command, f"تاريخ اليوم هو {today}")
    elif matched == "جوجل":
        speak("جاري فتح جوجل...")
        webbrowser.open("https://www.google.com")
        save_to_db(command, "تم فتح جوجل")
    elif matched == "يوتيوب":
        speak("جاري فتح يوتيوب...")
        webbrowser.open("https://www.youtube.com")
        save_to_db(command, "تم فتح يوتيوب")
        
        
    elif matched == "ويكيبيديا":
        speak("جاري فتح ويكيبيديا...")
        webbrowser.open("https://www.wikipedia.org")
        save_to_db(command, "تم فتح ويكيبيديا")
    elif matched == "مفكرة" or matched == "notepad":
        speak("جاري فتح المفكرة...")
        os.system("notepad")
        save_to_db(command, "تم فتح المفكرة")
    elif matched == "اندرويد":
        speak("جاري فتح أندرويد ستوديو...")
        try:
            os.startfile(r"C:\Program Files\Android\Android Studio\bin\studio64.exe")
            save_to_db(command, "تم فتح أندرويد ستوديو")
        except Exception:
            speak("تعذر فتح أندرويد ستوديو")
            save_to_db(command, "تعذر فتح أندرويد ستوديو")
    elif matched == "وورد":
        speak("جاري فتح مايكروسوفت وورد...")
        try:
            os.startfile(r"C:\Program Files (x86)\Microsoft Office\root\Office16\WINWORD.EXE")
            save_to_db(command, "تم فتح وورد")
        except Exception:
            speak("تعذر فتح وورد")
            save_to_db(command, "تعذر فتح وورد")
    elif matched == "اكسل":
        speak("جاري فتح إكسل...")
        try:
            os.startfile(r"C:\Program Files (x86)\Microsoft Office\root\Office16\EXCEL.EXE")
            save_to_db(command, "تم فتح إكسل")
        except Exception:
            speak("تعذر فتح إكسل")
            save_to_db(command, "تعذر فتح إكسل")
    elif matched == "آلة حاسبة" or matched == "كالكوليتر":
        speak("جاري فتح الحاسبة...")
        os.system("calc")
        save_to_db(command, "تم فتح الحاسبة")
    elif matched == "انستقرام انستجرام":
        speak("جاري فتح انستقرام انستجرام...")
        webbrowser.open("https://www.instagram.com")
        save_to_db(command, "تم فتح انستقرام انستجرام")
    elif matched == "فيسبوك":
        speak("جاري فتح فيسبوك...")
        webbrowser.open("https://www.facebook.com")
        save_to_db(command, "تم فتح فيسبوك")
    elif matched == "تلجرام":
        speak("جاري فتح تلجرام...")
        webbrowser.open("https://web.telegram.org")
        save_to_db(command, "تم فتح تلجرام")
    elif matched == "تك توك":
        speak("جاري فتح تيك توك...")
        webbrowser.open("https://www.tiktok.com")
        save_to_db(command, "تم فتح تيك توك")
    elif matched == "تحية" or matched == "مرحب":
        speak("مرحبًا! كيف حالك؟")
        save_to_db(command, "رد التحية")
    elif matched == "وداع" or matched == "انهاء":
        speak("إلى اللقاء! شكرًا لاستخدامك المساعد.")
        save_to_db(command, "إغلاق البرنامج")
        root.destroy()
    else:
        speak("عذرًا، لا أستطيع تنفيذ هذا الأمر حاليًا.")
        save_to_db(command, "أمر غير معروف")

# ================= واجهة Tkinter =================
root = tk.Tk()
root.title("المساعد الصوتي الذكي")
root.geometry("600x500")

listen_button = tk.Button(root, text="🎤 تسجيل صوت", command=execute_command, font=("Arial", 14), bg="#4CAF50", fg="white")
listen_button.pack(pady=15)

text_area = scrolledtext.ScrolledText(root, width=70, height=20, state='disabled', font=("Arial", 12))
text_area.pack(pady=10)

exit_button = tk.Button(root, text="⛔ إنهاء البرنامج", command=root.destroy, font=("Arial", 12), bg="#f44336", fg="white")
exit_button.pack(pady=10)

# بدء البرنامج
init_db()
speak("مرحبا بك ")
root.mainloop()

# إغلاق قاعدة البيانات
conn.close()