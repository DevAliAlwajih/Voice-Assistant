# المساعد الصوتي الذكي — Smart Arabic Voice Assistant

تطبيق سطح مكتب بالعربية يتيح التفاعل الصوتي مع الحاسوب: تنفيذ أوامر مثل عرض الوقت والتاريخ، فتح المواقع والبرامج، وإجراء حسابات بسيطة، مع تسجيل كل الأوامر والردود في قاعدة بيانات SQLite وسجل نصي.

An Arabic desktop voice assistant built with Python and Tkinter. It recognizes spoken Arabic commands, opens websites and programs, answers with time/date, performs simple calculations, and logs every command and response to SQLite.

## إعداد الطلاب / Authors
- علي الوجيه (Ali Alwajih)
- عبدالله الاغبري (Abdullah Alaghbari)
- عدي الزيادي (Oday Alziadi)

## التقنيات / Tech Stack
- Python + Tkinter (واجهة رسومية)
- SpeechRecognition + PyAudio (تعرف على الكلام، العربية ar-AR)
- gTTS + playsound (نطق عربي، يتطلب إنترنت)
- pyttsx3 (نطق دون إنترنت للنصوص غير العربية)
- SQLite (تخزين الأوامر والردود)
- difflib (مطابقة تقريبية للأوامر)

## التشغيل / Run
```bash
pip install -r requirements.txt
python voice_assistant.py
```
يتطلب ميكروفونًا واتصال إنترنت للتعرف على الكلام والنطق العربي. مسارات برامج سطح المكتب (Word, Excel, Android Studio) مضبوطة لويندوز وقد تحتاج تعديلًا حسب جهازك.

## أمثلة أوامر / Example Commands
- «افتح جوجل» / «افتح يوتيوب» / «افتح فيسبوك»
- «كم الوقت» / «ما التاريخ»
- «افتح المفكرة» / «افتح وورد» / «افتح إكسل»
- «احسب ٥ زائد ٣» — الحساب يتم بمقيّم آمن دون `eval`
- «مرحبًا» / «وداعًا»

## ملفات المشروع / Files
- `voice_assistant.py` — كود التطبيق
- `project_report.ipynb` — تقرير المشروع
- `requirements.txt` — المكتبات المطلوبة

قاعدة البيانات `voice_assistant.db` والسجل `voice_assistant_log.txt` يُنشآن محليًا عند التشغيل ولا يُرفعان إلى المستودع.
