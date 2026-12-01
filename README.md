# رادار التليماتكس

موقع ثابت (HTML + JSON) يعرض المنافسين والعملاء في سوق تتبع المركبات في السعودية، مع **agent** يحدّث البيانات بضغطة زر.

```
site/            الموقع (index.html, data.json, config.js) والنسخ القديمة في history/
agent/update.py  الـ agent: يبحث بالويب عبر Claude ثم يقترح تعديلات
worker/worker.js وسيط صغير يربط الزر بـ GitHub بدون كشف أي مفتاح
.github/workflows/update-data.yml  يشغّل الـ agent على GitHub
tests/           اختبار منطق الدمج بدون API
```

## كيف يعمل التحديث
1. تضغط «حدّث البيانات» في الموقع (أو Run workflow في GitHub).
2. يشتغل `agent/update.py` على GitHub Actions، ويبحث بالويب (حد أقصى 20 بحثًا افتراضيًا).
3. يرسل تعديلات محددة: **إضافة** أو **تعديل** فقط، وكل تعديل معه سبب ورابط مصدر. لا حذف.
4. قبل أي تعديل تُحفظ نسخة كاملة من البيانات القديمة في `site/history/` ويُضاف سطر في سجل التحديثات.
5. الوضع الافتراضي **طلب دمج (Pull Request)**: تراجع التعديلات في GitHub ثم تدمجها، فيتحدث الموقع تلقائيًا.

حمايات في الكود: التعديلات تُرفض إن كان فيها حذف، أو رابط غير https، أو حقل غير معروف، أو بلا سبب ومصدر. حالة «معتمد من الهيئة» لا تُقبل إلا بمصدر من tga.gov.sa أو elm.sa.

## الإعداد (مرة واحدة)
**1) GitHub.** أنشئ مستودعًا (عام مقبول) وارفع محتوى هذا المجلد. ثم Settings ← Actions ← General ← فعّل «Allow GitHub Actions to create and approve pull requests».

**2) مفتاح الـ API.** من console.anthropic.com أنشئ مفتاحًا، وفعّل أداة بحث الويب لمؤسستك هناك. الرصيد منفصل عن اشتراك Claude. ضعه في Settings ← Secrets and variables ← Actions باسم `ANTHROPIC_API_KEY`. لا تضعه في أي ملف.

**3) الاستضافة (Cloudflare Pages).** Create project ← Connect to Git ← اختر المستودع. Build command اتركه فارغًا، وOutput directory اكتب `site`. كل دمج جديد ينشر تلقائيًا.

**4) زر التحديث (اختياري).** في Cloudflare: Workers ← Create ← الصق `worker/worker.js` ثم أضف المتغيرات:
- `GITHUB_TOKEN` (Secret): توكن fine-grained لهذا المستودع فقط، صلاحية Actions: Read and write ولا شيء غيرها.
- `RADAR_KEY` (Secret): كلمة سر تختارها.
- `REPO` = `اسمك/اسم-المستودع`، و`ALLOW_ORIGIN` = رابط موقعك.
ثم ضع رابط الـ Worker في `site/config.js` (`WORKER_URL`) وارفعه. الـ Worker يمنع تشغيلين متقاربين (30 دقيقة افتراضيًا).
بدون Worker: الزر يختفي، وتشغّل التحديث من تبويب Actions ← update-data ← Run workflow.

## التكلفة وكيف تضبطها
- كل بحث ويب يُحسب 10 دولارات لكل 1,000 بحث (حسب وثائق Anthropic)، أي حد أقصى نحو 0.20 دولار لـ 20 بحثًا، **زائد** تكلفة الرموز وهي الجزء الأكبر عادةً.
- للتخفيض: متغير `RADAR_MAX_SEARCHES` (مثلًا 10) ومتغير `RADAR_MODEL` بنموذج أرخص، من Settings ← Variables ← Actions. اجعل التحديث مرة أو مرتين في الشهر.
- لتحديث شهري تلقائي: أزل التعليق عن `schedule` في ملف الـ workflow.

## بدون Claude
`agent/update.py` مستقل. أي شخص أو أداة تقدر تعطيه ملف تعديلات بنفس الشكل:
`python agent/update.py --patch patch.json` (لا يحتاج API، ويطبّق نفس التحقق وحفظ النسخ القديمة).
الشكل: `{"summary":"...","ops":[{"op":"add|update","collection":"competitors|clients|news|unverified","id":"...","item":{...}|"fields":{...},"reason":"...","source_url":"https://..."}],"sources":[["عنوان","https://..."]]}`

## إضافة عملاء من الموقع إلى البيانات الدائمة
1. أضف العميل من نموذج «أضف عميلًا» في الموقع (يُحفظ في متصفحك).
2. يظهر مربع «تصدير إضافاتك»: اضغط «تحميل الملف» واحفظه `patch.json` (أو انسخ النص).
3. شغّل `python agent/update.py --patch patch.json` ثم `git add . && git commit -m "عملاء جدد" && git push`.
4. بعد النشر تختفي نسختك المحلية المكررة تلقائيًا لأن الاسم صار في `data.json`.

## اختبار محلي
```
python tests/test_merge.py            # اختبار الدمج والرفض والنسخ القديمة
cd site && python -m http.server 8000 # ثم افتح localhost:8000
```

## ملاحظات صريحة
- الأرقام المنشورة من الشركات ادعاءات ولم تُدقَّق مستقلًا. قائمة الهيئة الرسمية لم أستطع قراءتها آليًا، فتحقق منها يدويًا.
- العملاء الذين تضيفهم من الموقع يُحفظون في متصفحك فقط (localStorage). لإدخالهم في البيانات الدائمة أضفهم عبر ملف تعديلات أو عدّل `data.json` في GitHub.
- ما لم يُختبر هنا: الاستدعاء الحي لـ Claude API، وWorker بمفاتيحك. اختُبر منطق الدمج والصفحة والزر بـ Worker وهمي.
