from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

from .forms import RegistrationForm, LoginForm, OrderForm
from .models import BikeOrder
from .tokens import account_activation_token
from .facade import RegistrationFacade
from .builder import (
    RegularBikeBuilder,
    ElectricBikeBuilder,
    BikeDirector,
)


def home(request):
    steps = []
    return render(request, "shop/home.html", {"steps": steps})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegistrationForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        facade = RegistrationFacade()
        success, errors = facade.register(
            request,
            username=form.cleaned_data["username"],
            email=form.cleaned_data["email"],
            password=form.cleaned_data["password"],
        )
        if success:
            messages.success(
                request,
                "На вашу електронну пошту надіслано лист із посиланням. "
                "Підтвердіть реєстрацію, перш ніж входити в систему.",
            )
            return redirect("login")
        else:
            for err in errors:
                messages.error(request, err)

    return render(request, "shop/register.html", {"form": form})


def activate_view(request, uidb64, token):
    User = get_user_model()
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True
        user.save(update_fields=["is_active"])
        messages.success(
            request,
            "Електронну пошту підтверджено. Тепер можете увійти в обліковий запис.",
        )
        return redirect("login")

    messages.error(
        request,
        "Посилання для підтвердження недійсне або прострочене. Спробуйте зареєструватися ще раз.",
    )
    return redirect("register")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = LoginForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data["username"],
            password=form.cleaned_data["password"],
        )
        if user:
            login(request, user)
            return redirect("order")

        username = form.cleaned_data["username"]
        password = form.cleaned_data["password"]
        User = get_user_model()
        inactive = User.objects.filter(username__iexact=username).first()
        if inactive and inactive.check_password(password) and not inactive.is_active:
            messages.error(
                request,
                "Обліковий запис ще не підтверджено. Перевірте пошту та перейдіть за посиланням з листа.",
            )
        else:
            messages.error(request, "Невірне ім'я користувача або пароль.")

    return render(request, "shop/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("home")


@login_required(login_url="login")
def order_view(request):
    form = OrderForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        bike_type = data["bike_type"]

        builder_classes = {
            "electric": ElectricBikeBuilder,
            "regular": RegularBikeBuilder,
        }
        builder_class = builder_classes.get(bike_type, RegularBikeBuilder)
        builder = builder_class()

        # Один уніфікований метод для обох типів велосипедів (Паттерн Builder)
        director = BikeDirector(builder)
        product = director.build_order(
            frame=data["frame"],
            wheel_size=data["wheel_size"],
            gears=int(data["gears"]),
            color=data["color"],
            battery_capacity=data.get("battery_capacity", ""),
            motor_power=data.get("motor_power", ""),
            max_range=data.get("max_range", ""),
        )

        order = BikeOrder.objects.create(
            user=request.user,
            bike_type=bike_type,
            frame=product.frame,
            wheel_size=product.wheel_size,
            gears=product.gears,
            color=product.color,
            price=product.price,
            battery_capacity=product.battery_capacity,
            motor_power=product.motor_power,
            max_range=product.max_range,
        )

        messages.success(request, f"Замовлення #{order.pk} успішно оформлено!")
        return redirect("my_orders")

    return render(request, "shop/order.html", {"form": form})


@login_required(login_url="login")
def my_orders_view(request):
    orders = BikeOrder.objects.filter(user=request.user)
    return render(request, "shop/my_orders.html", {"orders": orders})
