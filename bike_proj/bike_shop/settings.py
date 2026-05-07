from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DJANGO_DEBUG=(bool, False),
)

env_file = BASE_DIR / ".env"
if env_file.is_file():
    environ.Env.read_env(env_file)

SECRET_KEY = env("DJANGO_SECRET_KEY")
DEBUG = env("DJANGO_DEBUG")
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "shop",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "bike_shop.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "bike_shop.wsgi.application"

DATABASE_URL = env("DATABASE_URL", default=None)
if DATABASE_URL:
    DATABASES = {"default": env.db("DATABASE_URL")}
else:
    _sqlite_raw = env("SQLITE_PATH", default=str(BASE_DIR / "db.sqlite3"))
    _sqlite_path = Path(_sqlite_raw)
    if not _sqlite_path.is_absolute():
        _sqlite_path = BASE_DIR / _sqlite_path
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": _sqlite_path,
        }
    }

AUTH_PASSWORD_VALIDATORS = []

AUTH_USER_MODEL = "shop.CustomUser"

LANGUAGE_CODE = "uk"
TIME_ZONE = "Europe/Kyiv"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

EMAIL_BACKEND = env(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.console.EmailBackend",
)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="noreply@vladbike.ua")


def _env_strip_outer_quotes(raw: str) -> str:
    s = (raw or "").strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1].strip()
    return s


def _env_smtp_password(raw: str) -> str:
    """Gmail app password: 16 символів; прибираємо пробіли між групами та зовнішні лапки в .env."""
    s = _env_strip_outer_quotes(raw)
    return s.replace(" ", "")



EMAIL_HOST = env("EMAIL_HOST", default="")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
EMAIL_USE_SSL = env.bool("EMAIL_USE_SSL", default=False)
EMAIL_HOST_USER = _env_strip_outer_quotes(env("EMAIL_HOST_USER", default=""))
EMAIL_HOST_PASSWORD = _env_smtp_password(env("EMAIL_HOST_PASSWORD", default=""))
EMAIL_TIMEOUT = env.int("EMAIL_TIMEOUT", default=30)

if EMAIL_BACKEND == "django.core.mail.backends.smtp.EmailBackend":
    import warnings

    if (
        EMAIL_HOST == "smtp.gmail.com"
        and EMAIL_PORT == 587
        and not EMAIL_USE_TLS
    ):
        warnings.warn(
            "Gmail:587 потребує EMAIL_USE_TLS=True (EMAIL_USE_SSL=False).",
            stacklevel=1,
        )
    if EMAIL_PORT == 465 and not EMAIL_USE_SSL:
        warnings.warn(
            "SMTP-порт 465 потребує EMAIL_USE_SSL=True (інакше з’єднання різко обривається).",
            stacklevel=1,
        )
