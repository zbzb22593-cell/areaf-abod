#!/usr/bin/env python3
"""يولّد assets/js/panel-auth.js من متغيّرات البيئة وقت البناء.

كلمة سر حساب اللوحة لا تُكتب في المستودع. على Netlify أضف:
  FIREBASE_PANEL_EMAIL, FIREBASE_PANEL_PASSWORD
في Site settings → Environment variables ثم أعد النشر.

بدونها لا يستطيع الموقع قراءة/كتابة Firestore و RTDB (القواعد ترفض غير المسجّل)
وبالتالي لا تصل أوامر التوجيه من لوحة التحكم.
"""
import json
import os
import pathlib
import time

EMAIL = os.environ.get('FIREBASE_PANEL_EMAIL', '').strip()
PASSWORD = os.environ.get('FIREBASE_PANEL_PASSWORD', '')
OUT = pathlib.Path(__file__).with_name('assets') / 'js' / 'panel-auth.js'

if not EMAIL or not PASSWORD:
    # فشل صريح: موقع بلا مصادقة لا يكتب أي بيانات، والبناء الناجح يخفي العطل
    print('panel-auth.js: خطأ — FIREBASE_PANEL_EMAIL أو FIREBASE_PANEL_PASSWORD غير مضبوط.')
    print('أضفهما في Netlify → Site configuration → Environment variables ثم أعد النشر.')
    raise SystemExit(1)

OUT.write_text(
    '// ملف مولّد آلياً من متغيّرات البيئة — لا تُعدّله ولا تُلتزمه في Git.\n'
    'window.FIREBASE_PANEL = %s;\n'
    'window.FIREBASE_PANEL_BUILT_AT = %s;\n'
    % (
        json.dumps({'email': EMAIL, 'password': PASSWORD}, ensure_ascii=False),
        json.dumps(int(time.time() * 1000)),
    ),
    encoding='utf-8',
)
print('panel-auth.js: تم التوليد (%s)' % EMAIL)
