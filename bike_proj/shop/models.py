from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.lower()
        if self.username:
            self.username = self.username.lower()
        super().save(*args, **kwargs)


class BikeOrder(models.Model):
    BIKE_TYPE_CHOICES = [
        ("regular", "Звичайний велосипед"),
        ("electric", "Електровелосипед"),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="orders")
    bike_type = models.CharField(max_length=10, choices=BIKE_TYPE_CHOICES)
    frame = models.CharField(max_length=100)
    wheel_size = models.CharField(max_length=50)
    gears = models.PositiveIntegerField()
    color = models.CharField(max_length=50)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    battery_capacity = models.CharField(max_length=50, blank=True)
    motor_power = models.CharField(max_length=50, blank=True)
    max_range = models.CharField(max_length=50, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Замовлення"
        verbose_name_plural = "Замовлення"

    def __str__(self):
        return f"Замовлення #{self.pk} — {self.get_bike_type_display()} ({self.user.username})"
