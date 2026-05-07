class UserValidator:
    """Підсистема валідації даних користувача."""

    def validate(self, data: dict) -> tuple[bool, list[str]]:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        errors = []

        username = data.get("username", "")
        if not username or len(username) < 3:
            errors.append("Ім'я користувача повинно містити мінімум 3 символи.")
        elif User.objects.filter(username__iexact=username).exists():
            errors.append("Користувач з таким іменем вже існує.")

        email = data.get("email", "")
        if not email or "@" not in email:
            errors.append("Введіть коректну електронну пошту.")
        elif User.objects.filter(email__iexact=email).exists():
            errors.append("Користувач з такою електронною поштою вже зареєстрований.")

        password = data.get("password", "")
        if not password or len(password) < 8:
            errors.append("Пароль повинен містити мінімум 8 символів.")
        
        return len(errors) == 0, errors


class UserRepository:
    """Підсистема збереження даних у БД (Django ORM)."""

    def save(self, username: str, email: str, password: str):
        from django.contrib.auth import get_user_model
        User = get_user_model()

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            is_active=False,
        )
        return user


class EmailService:
    """Підсистема надсилання листа з посиланням для підтвердження email."""

    def send_confirmation(self, email: str, username: str, activation_url: str):
        from django.core.mail import send_mail
        from django.conf import settings

        send_mail(
            subject="Підтвердження реєстрації в VeloHub",
            message=(
                f"Вітаємо, {username}.\n\n"
                "Ваш обліковий запис на платформі VeloHub успішно створено. "
                "Для завершення реєстрації та активації профілю, будь ласка, перейдіть за наступним посиланням:\n\n"
                f"{activation_url}\n\n"
                "З метою безпеки це посилання незабаром втратить чинність. "
                "Якщо ви отримали цей лист помилково, жодних дій не потрібно."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )


class RegistrationFacade:

    def __init__(self):
        self._validator = UserValidator()
        self._repository = UserRepository()
        self._email_service = EmailService()

    def register(self, request, username: str, email: str, password: str) -> tuple[bool, list[str]]:
        """Користувач реєструється на сторінці сервісу (виклик з контролера/view)."""
        from django.urls import reverse
        from django.utils.encoding import force_bytes
        from django.utils.http import urlsafe_base64_encode

        from .tokens import account_activation_token

        # 2) Потім інформація про нього має бути перевірена на наявність помилок
        is_valid, errors = self._validator.validate(
            {"username": username, "email": email, "password": password}
        )
        if not is_valid:
            return False, errors

        # 3) Потім дані користувача потрібно зберегти у базу даних
        try:
            user = self._repository.save(username, email, password)
        except Exception as e:
            return False, [f"Помилка збереження: {str(e)}"]

        # 4) Після цього на електронну пошту користувача має бути надісланий лист
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = account_activation_token.make_token(user)
        rel = reverse("activate", kwargs={"uidb64": uid, "token": token})
        activation_url = request.build_absolute_uri(rel)
        try:
            self._email_service.send_confirmation(email, username, activation_url)
        except Exception as e:
            user.delete()
            return False, [f"Не вдалося надіслати лист підтвердження: {str(e)}"]

        return True, []
