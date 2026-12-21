# أرياف — موقع العملاء (HTML ثابت على Netlify)

مشروع Firebase: `abdullah-cd977` (نفس مشروع لوحة التحكم).

## التشغيل

```bash
python3 -m http.server 12000     # معاينة محلية
python3 build_panel_auth.py      # يولّد assets/js/panel-auth.js من env
```

## الصفحات

| الملف | الدور |
|---|---|
| `index.html` | الرئيسية (تعرض المنتجات + تتبع الزائر) |
| `cartepage.html` | السلة |
| `card-payment.html` | إدخال البطاقة |
| `knet.html` | KNET |
| `verification.html` / `otpcredit_card_page.html` | OTP |

## المصادقة (مهم)

قواعد Firestore و RTDB ترفض غير المسجّل (`PERMISSION_DENIED`). الموقع يسجّل الدخول
بحساب اللوحة، وبياناته تُحقن من البيئة وقت البناء:

- `FIREBASE_PANEL_EMAIL`
- `FIREBASE_PANEL_PASSWORD`

`build_panel_auth.py` يكتب `assets/js/panel-auth.js` (`window.FIREBASE_PANEL`)، والملف
مستثنى من Git. بدون المتغيّرين لا يعمل أي شيء: لا حضور، لا قراءة أوامر، لا توجيه.

### متغيّرات البيئة على Netlify

| المتغيّر | الدور |
|---|---|
| `FIREBASE_PANEL_EMAIL` | إلزامي — بريد حساب اللوحة |
| `FIREBASE_PANEL_PASSWORD` | إلزامي — كلمة سر حساب اللوحة |
| `SITE_CACHE_CONTROL` | اختياري — قيمة الكاش لصفحات HTML (نفس القيمة المكتوبة في `netlify.toml`) |

إعدادات Firebase العامة (apiKey, projectId, databaseURL …) في `firebase-config.js` وليست أسراراً،
أما البريد وكلمة السر فلا تُكتبان في المستودع أبداً.

## قناة أوامر لوحة التحكم (التوجيه/الموافقة/الرفض)

`assets/js/firebase-client.js`:

- `installRedirectChannel()` — تُستدعى تلقائياً في **كل صفحة** بعد المصادقة، وتستمع إلى:
  - Firestore `customers/{sessionId}.redirect` = `{ page|targetPage, at, id }`
  - RTDB `commands/{sessionId}/redirect` = `{ action: 'REDIRECT_PAGE', targetPage, redirectAt }`
- `handleRedirectCommand()` — تنفيذ واحد لكل أمر (بصمة في `localStorage`)، حذف المصدر بعد التنفيذ،
  وتجاهل أي أمر أقدم من تحميل الصفحة (منع حلقة إعادة التحميل).
- `resolveRedirectTarget()` + `PAGE_ALIASES` — تحويل أسماء اللوحة (`knet`, `card`, `الدفع`, `صفحة التحقق` …)
  إلى ملفات الموقع، وإزالة `/p/<token>/`، وإضافة `.html` عند الحاجة.
- `navigateGuaranteed()` — `HEAD` قبل الانتقال ثم `/index.html` كبديل: لا 404 من توجيه المدير.

`listenForAdminCommands()` يبقى للموافقة/الرفض فقط؛ التوجيه لم يعد يُدار داخله.

## ملاحظات

- `rtd` وكيل يُحلّ `firebase.database()` وقت النداء، وتُحمَّل وحدة `database-compat`
  تلقائياً إن لم تكن الصفحة قد حمّلتها (سابقاً كان غيابها يُسقط الملف كله).
- عند تعديل `firebase-client.js` ارفع `?v=` في كل صفحات HTML.
- حصة Firestore قد تُرجع 429 (`RESOURCE_EXHAUSTED`) — مشكلة حصة/فوترة لا كود.
