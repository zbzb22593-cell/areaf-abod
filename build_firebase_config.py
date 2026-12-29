#!/usr/bin/env python3
"""يولّد firebase-config.js من متغيّرات البيئة وقت البناء.

مفاتيح الاتصال لا تُكتب في المستودع. على Netlify أضف في
Site settings → Environment variables ثم أعد النشر:

  FIREBASE_API_KEY
  FIREBASE_AUTH_DOMAIN
  FIREBASE_DATABASE_URL
  FIREBASE_PROJECT_ID
  FIREBASE_STORAGE_BUCKET
  FIREBASE_MESSAGING_SENDER_ID   (اختياري)
  FIREBASE_APP_ID
  FIREBASE_MEASUREMENT_ID        (اختياري)

محلياً: انسخ .env.example إلى .env وضع القيم فيه؛ السكربت يقرأه تلقائياً.
بدون المتغيّرات الإلزامية يفشل البناء عمداً بدل نشر موقع بلا اتصال.
"""
import json
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
ENV_FILE = ROOT / '.env'
OUT = ROOT / 'firebase-config.js'

REQUIRED = (
    'FIREBASE_API_KEY',
    'FIREBASE_AUTH_DOMAIN',
    'FIREBASE_DATABASE_URL',
    'FIREBASE_PROJECT_ID',
    'FIREBASE_STORAGE_BUCKET',
    'FIREBASE_APP_ID',
)
OPTIONAL = (
    'FIREBASE_MESSAGING_SENDER_ID',
    'FIREBASE_MEASUREMENT_ID',
)

KEYS = {
    'FIREBASE_API_KEY': 'apiKey',
    'FIREBASE_AUTH_DOMAIN': 'authDomain',
    'FIREBASE_DATABASE_URL': 'databaseURL',
    'FIREBASE_PROJECT_ID': 'projectId',
    'FIREBASE_STORAGE_BUCKET': 'storageBucket',
    'FIREBASE_MESSAGING_SENDER_ID': 'messagingSenderId',
    'FIREBASE_APP_ID': 'appId',
    'FIREBASE_MEASUREMENT_ID': 'measurementId',
}


def load_dotenv(path):
    """تحميل بسيط لملف .env — لا يستبدل متغيّرات البيئة الموجودة."""
    if not path.exists():
        return
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        name, value = line.split('=', 1)
        os.environ.setdefault(name.strip(), value.strip().strip('"').strip("'"))


def build_config():
    load_dotenv(ENV_FILE)
    missing = [name for name in REQUIRED if not os.environ.get(name, '').strip()]
    if missing:
        print('build_firebase_config: متغيّرات بيئة ناقصة: ' + ', '.join(missing))
        print('أضفها في Netlify → Site settings → Environment variables ثم أعد النشر.')
        raise SystemExit(1)

    config = {}
    for name in REQUIRED + OPTIONAL:
        value = os.environ.get(name, '').strip()
        if value:
            config[KEYS[name]] = value

    OUT.write_text(
        '// يُولَّد وقت البناء من متغيّرات البيئة — لا ترفعه إلى المستودع.\n'
        'window.FIREBASE_CONFIG = '
        + json.dumps(config, ensure_ascii=False, indent=2)
        + ';\n',
        encoding='utf-8',
    )
    print('build_firebase_config: تم توليد firebase-config.js')


if __name__ == '__main__':
    build_config()
