from django import forms


class RegistrationForm(forms.Form):
    username = forms.CharField(
        label="Логін",
        min_length=3,
        max_length=150,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ваш логін"}),
    )
    email = forms.EmailField(
        label="Електронна пошта",
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "email@example.com"}),
    )
    password = forms.CharField(
        label="Пароль",
        min_length=8,
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Мінімум 8 символів"}),
    )
    password_confirm = forms.CharField(
        label="Підтвердження паролю",
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Повторіть пароль"}),
    )

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password")
        p2 = cleaned.get("password_confirm")
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Паролі не збігаються.")
        return cleaned


class LoginForm(forms.Form):
    username = forms.CharField(
        label="Логін",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ваш логін"}),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Пароль"}),
    )


FRAME_CHOICES = [
    ("Алюмінієва", "Алюмінієва"),
    ("Карбонова", "Карбонова"),
    ("Сталева", "Сталева"),
]

WHEEL_CHOICES = [
    ('26"', '26"'),
    ('27.5"', '27.5"'),
    ('29"', '29"'),
]

COLOR_CHOICES = [
    ("Чорний", "Чорний"),
    ("Білий", "Білий"),
    ("Червоний", "Червоний"),
    ("Синій", "Синій"),
    ("Зелений", "Зелений"),
]

GEAR_CHOICES = [(i, str(i)) for i in [1, 7, 21, 24, 27]]

BATTERY_CHOICES = [
    ("360 Вт·год", "360 Вт·год"),
    ("500 Вт·год", "500 Вт·год"),
    ("630 Вт·год", "630 Вт·год"),
]

MOTOR_CHOICES = [
    ("250 Вт", "250 Вт"),
    ("350 Вт", "350 Вт"),
    ("500 Вт", "500 Вт"),
]

RANGE_CHOICES = [
    ("40 км", "40 км"),
    ("60 км", "60 км"),
    ("100 км", "100 км"),
]


class OrderForm(forms.Form):
    bike_type = forms.ChoiceField(
        label="Тип велосипеда",
        choices=[("regular", "Звичайний велосипед"), ("electric", "Електровелосипед")],
        widget=forms.Select(attrs={"class": "form-select", "id": "bikeTypeSelect"}),
    )
    frame = forms.ChoiceField(
        label="Рама",
        choices=FRAME_CHOICES,
        widget=forms.Select(attrs={"class": "form-select", "id": "frameSelect"}),
    )
    wheel_size = forms.ChoiceField(
        label="Розмір коліс",
        choices=WHEEL_CHOICES,
        widget=forms.Select(attrs={"class": "form-select", "id": "wheelSelect"}),
    )
    gears = forms.ChoiceField(
        label="Кількість передач",
        choices=GEAR_CHOICES,
        widget=forms.Select(attrs={"class": "form-select", "id": "gearSelect"}),
    )
    color = forms.ChoiceField(
        label="Колір",
        choices=COLOR_CHOICES,
        widget=forms.Select(attrs={"class": "form-select", "id": "colorSelect"}),
    )

    # Електровелосипед
    battery_capacity = forms.ChoiceField(
        label="Ємність батареї",
        choices=BATTERY_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "batterySelect"}),
    )
    motor_power = forms.ChoiceField(
        label="Потужність мотора",
        choices=MOTOR_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "motorSelect"}),
    )
    max_range = forms.ChoiceField(
        label="Максимальний пробіг",
        choices=RANGE_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "rangeSelect"}),
    )

    def clean(self):
        cleaned_data = super().clean()
        bike_type = cleaned_data.get("bike_type")

        if bike_type == "electric":
            required_electric_fields = {
                "battery_capacity": "Це поле є обов'язковим для електровелосипеда.",
                "motor_power": "Це поле є обов'язковим для електровелосипеда.",
                "max_range": "Це поле є обов'язковим для електровелосипеда.",
            }
            
            for field, error_msg in required_electric_fields.items():
                if not cleaned_data.get(field):
                    self.add_error(field, error_msg)

        return cleaned_data
