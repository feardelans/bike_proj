from abc import ABC, abstractmethod


class Product:
    """Базовий клас для велосипедів"""

    def __init__(self):
        self.bike_type: str = ""
        self.frame: str = ""
        self.wheel_size: str = ""
        self.gears: int = 0
        self.color: str = ""
        self.price: float = 0.0

        self.battery_capacity: str = ""
        self.motor_power: str = ""
        self.max_range: str = ""

    def __str__(self):
        base = (
            f"{self.bike_type} | Рама: {self.frame} | "
            f"Колеса: {self.wheel_size} | Передачі: {self.gears} | "
            f"Колір: {self.color} | Ціна: {self.price} грн"
        )
        if self.battery_capacity:
            base += (
                f" | Батарея: {self.battery_capacity} | "
                f"Мотор: {self.motor_power} | Пробіг: {self.max_range}"
            )
        return base


class BikeBuilder(ABC):
    """Абстрактний будівник велосипеда."""

    def __init__(self):
        self.product = Product()

    @abstractmethod
    def set_frame(self, frame: str): ...

    @abstractmethod
    def set_wheel_size(self, size: str): ...

    @abstractmethod
    def set_gears(self, gears: int): ...

    @abstractmethod
    def set_color(self, color: str): ...

    @abstractmethod
    def set_price(self, price: float): ...

    def get_product(self) -> Product:
        return self.product


class RegularBikeBuilder(BikeBuilder):
    """Будівник звичайного велосипеда."""

    def __init__(self):
        super().__init__()
        self.product.bike_type = "Звичайний велосипед"

    def set_frame(self, frame: str):
        self.product.frame = frame
        prices = {"Карбонова": 15000, "Алюмінієва": 8000}
        self.product.price += prices.get(frame, 5000)
        return self

    def set_wheel_size(self, size: str):
        self.product.wheel_size = size
        prices = {'29"': 2000, '27.5"': 1500}
        self.product.price += prices.get(size, 1000)
        return self

    def set_gears(self, gears: int):
        self.product.gears = gears
        self.product.price += (gears * 100)
        return self

    def set_color(self, color: str):
        self.product.color = color
        return self

    def set_price(self, price: float):
        self.product.price += 2000
        return self


class ElectricBikeBuilder(BikeBuilder):
    """Будівник електровелосипеда."""

    def __init__(self):
        super().__init__()
        self.product.bike_type = "Електровелосипед"

    def set_frame(self, frame: str):
        self.product.frame = frame
        prices = {"Карбонова": 18000, "Алюмінієва": 10000}
        self.product.price += prices.get(frame, 6000)
        return self

    def set_wheel_size(self, size: str):
        self.product.wheel_size = size
        prices = {'29"': 2500, '27.5"': 2000}
        self.product.price += prices.get(size, 1500)
        return self

    def set_gears(self, gears: int):
        self.product.gears = gears
        self.product.price += (gears * 150)
        return self

    def set_color(self, color: str):
        self.product.color = color
        return self

    def set_price(self, price: float):
        self.product.price += 4000
        return self

    def set_battery(self, capacity: str, motor_power: str, max_range: str):
        self.product.battery_capacity = capacity
        self.product.motor_power = motor_power
        self.product.max_range = max_range
        
        motor_prices = {"500 Вт": 12000, "350 Вт": 9000}
        self.product.price += motor_prices.get(motor_power, 7000)
            
        battery_prices = {"630 Вт·год": 15000, "500 Вт·год": 10000}
        self.product.price += battery_prices.get(capacity, 7000)

        return self


class BikeDirector:


    def __init__(self, builder: BikeBuilder):
        self._builder = builder

    def set_builder(self, builder: BikeBuilder):
        self._builder = builder

    def build_order(self, frame: str, wheel_size: str, gears: int,
                    color: str, **kwargs) -> Product:
        """
        Один уніфікований метод для створення замовлення як електровелосипеду,
        так і звичайного ровера.
        """
        self._builder.set_frame(frame)
        self._builder.set_wheel_size(wheel_size)
        self._builder.set_gears(gears)
        self._builder.set_color(color)
        self._builder.set_price(0.0)

        if isinstance(self._builder, ElectricBikeBuilder):
            self._builder.set_battery(
                kwargs.get("battery_capacity") or "500 Вт·год",
                kwargs.get("motor_power") or "250 Вт",
                kwargs.get("max_range") or "60 км",
            )

        return self._builder.get_product()
