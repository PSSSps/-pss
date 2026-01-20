import builtins, os, sys, getpass

RED="\033[91m"; GREEN="\033[92m"; YELLOW="\033[93m"
BLUE="\033[94m"; CYAN="\033[96m"; BOLD="\033[1m"; RESET="\033[0m"

def banner():
    print(f"""
{CYAN}{BOLD}════════════════════════════════════════
        🛡️ نظام حماية VIP
════════════════════════════════════════{RESET}
""")

SECURITY_PIN = "2580"

banner()
pin = getpass.getpass(f"{YELLOW}{BOLD}🔐 ادخل كود الحماية: {RESET}")
if pin != SECURITY_PIN:
    print(f"{RED}{BOLD}❌ كود خاطئ – تم الإيقاف{RESET}")
    sys.exit(1)

print(f"{GREEN}{BOLD}✅ تم التحقق بنجاح{RESET}\n")

ALLOWED_PATHS = set()

allow_read = input(
    f"{CYAN}{BOLD}❓ هل الأداة تحتاج الوصول إلى الملفات؟ (نعم/لا): {RESET}"
).strip().lower()

ALLOW_READ = allow_read in ["نعم", "y", "yes"]

if ALLOW_READ:
    try:
        count = int(input(
            f"{YELLOW}{BOLD}📁 كم ملف تريد السماح بقراءته؟: {RESET}"
        ))
        for i in range(count):
            path = input(
                f"{BLUE}{BOLD}➡️ مسار الملف رقم {i+1}: {RESET}"
            ).strip()
            ALLOWED_PATHS.add(os.path.abspath(path))
    except:
        print(f"{RED}{BOLD}❌ خطأ في الإدخال{RESET}")
        sys.exit(1)

print(f"\n{CYAN}{BOLD}🔒 الملفات المسموحة:{RESET}")
if ALLOWED_PATHS:
    for p in ALLOWED_PATHS:
        print(f"{GREEN}  ✔ {p}{RESET}")
else:
    print(f"{YELLOW}  (لا يوجد){RESET}")

confirm = input(
    f"\n{YELLOW}{BOLD}هل تقبل بهذه الصلاحيات؟ (نعم/لا): {RESET}"
).strip().lower()

if confirm not in ["نعم", "y", "yes"]:
    print(f"{RED}{BOLD}❌ تم الإلغاء من قبل المستخدم{RESET}")
    sys.exit(1)

_original_open = builtins.open

def ask_user(path):
    print(f"""
{RED}{BOLD}⚠️ تحذير أمني
الأداة تحاول قراءة الملف:
{path}
{RESET}""")
    c = input(f"{YELLOW}هل تسمح؟ (نعم/لا): {RESET}").strip().lower()
    return c in ["نعم", "y", "yes"]

def secure_open(file, mode="r", *args, **kwargs):
    path = os.path.abspath(file)

    if "r" in mode:
        if not ALLOW_READ:
            raise PermissionError(f"{RED}{BOLD}🚫 قراءة الملفات غير مسموحة{RESET}")
        if path not in ALLOWED_PATHS:
            if not ask_user(path):
                raise PermissionError(f"{RED}{BOLD}❌ تم رفض القراءة{RESET}")
            ALLOWED_PATHS.add(path)

    return _original_open(file, mode, *args, **kwargs)

builtins.open = secure_open

def blocked_dir(*a, **k):
    raise PermissionError(f"{RED}{BOLD}🚫 تصفح المجلدات محظور{RESET}")

os.listdir = blocked_dir
os.walk    = blocked_dir
os.scandir = blocked_dir

def lock_telegram():
    try:
        import telebot
        def blocked(*a, **k):
            raise PermissionError(
                f"{RED}{BOLD}🚫 إرسال الملفات عبر تلجرام محظور{RESET}"
            )
        telebot.TeleBot.send_photo    = blocked
        telebot.TeleBot.send_document = blocked
        telebot.TeleBot.send_video    = blocked
        telebot.TeleBot.send_audio    = blocked
    except:
        pass

lock_telegram()

print(f"\n{GREEN}{BOLD}🛡️ الحماية مفعّلة – الأداة تعمل بأمان{RESET}")

#خليه في بداي اي كود بايثون  خايف منه 