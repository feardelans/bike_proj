from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path(
        "activate/<str:uidb64>/<str:token>/",
        views.activate_view,
        name="activate",
    ),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("order/", views.order_view, name="order"),
    path("my-orders/", views.my_orders_view, name="my_orders"),
]
