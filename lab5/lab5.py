
"""Manage cars, parking spaces and parking fees."""

from datetime import datetime, timedelta
from enum import Enum
from math import ceil

SECONDS_IN_HOUR = 3600


class Brand(Enum):
    """Represent supported car brands."""

    BMW = "BMW"
    AUDI = "Audi"
    TOYOTA = "Toyota"
    FORD = "Ford"
    VOLKSWAGEN = "Volkswagen"


class Car:
    """Represent a car and its parking arrival time."""

    def __init__(self, brand: Brand, age: int, max_speed: int, horse_power: int,
                 number: str):
        if not isinstance(brand, Brand):
            raise ValueError("Марка повинна бути значенням Brand")
        if age < 0 or max_speed <= 0 or horse_power <= 0:
            raise ValueError("Некоректні характеристики автомобіля")
        self._brand = brand
        self._age = age
        self._max_speed = max_speed
        self._horse_power = horse_power
        self._number = number
        self._arrival_time = None

    def get_brand(self) -> Brand:
        """Return the car brand."""
        return self._brand

    def get_age(self) -> int:
        """Return the car age."""
        return self._age

    def get_max_speed(self) -> int:
        """Return the maximum speed."""
        return self._max_speed

    def get_horse_power(self) -> int:
        """Return the engine horsepower."""
        return self._horse_power

    def get_number(self) -> str:
        """Return the car registration number."""
        return self._number

    def get_arrival_time(self) -> datetime | None:
        """Return the parking arrival time."""
        return self._arrival_time

    def set_arrival_time(self, arrival_time: datetime | None) -> None:
        """Set or reset the parking arrival time."""
        self._arrival_time = arrival_time

    def __str__(self):
        return (f"{self._brand.value} | номер: {self._number} | "
                f"вік: {self._age} р. | швидкість: {self._max_speed} км/год | "
                f"потужність: {self._horse_power} к. с.")


class Parking:
    """Manage parking spaces, parked cars and parking fees."""

    def __init__(self, max_places: int, price_per_hour: float):
        if max_places <= 0 or price_per_hour < 0:
            raise ValueError("Некоректна кількість місць або тариф")
        self.__max_places = max_places
        self.__price_per_hour = price_per_hour
        self.__cars = []

    def get_max_places(self) -> int:
        """Return the maximum number of parking spaces."""
        return self.__max_places

    def get_price_per_hour(self) -> float:
        """Return the hourly parking rate."""
        return self.__price_per_hour

    def get_free_places(self) -> int:
        """Return the number of available parking spaces."""
        return self.__max_places - len(self.__cars)

    def set_price_per_hour(self, price: float) -> None:
        """Set the hourly parking rate."""
        if price < 0:
            raise ValueError("Тариф не може бути від'ємним")
        self.__price_per_hour = price

    def park_car(self, car: Car, arrival_time=None):
        if len(self.__cars) >= self.__max_places:
            print("Паркінг переповнений! Вільних місць немає.")
            return False
        if any(parked.get_number() == car.get_number() for parked in self.__cars):
            print(f"Автомобіль {car.get_number()} вже на паркінгу.")
            return False
        if arrival_time is None:
            arrival_time = datetime.now()
        if arrival_time > datetime.now():
            print("Час прибуття не може бути в майбутньому.")
            return False
        car.set_arrival_time(arrival_time)
        self.__cars.append(car)
        print(f"Автомобіль {car.get_number()} припарковано.")
        return True

    def duration(self, car: Car, current_time=None) -> float:
        """Return the parking duration in hours."""
        if current_time is None:
            current_time = datetime.now()
        arrival_time = car.get_arrival_time()
        if arrival_time is None:
            raise ValueError("Автомобіль ще не був припаркований")
        seconds = (current_time - arrival_time).total_seconds()
        if seconds < 0:
            raise ValueError("Час завершення передує часу прибуття")
        return seconds / SECONDS_IN_HOUR

    def calculate_price(self, car: Car, current_time=None):
        hours = self.duration(car, current_time)
        return ceil(hours) * self.__price_per_hour

    def sort_by_duration(self, current_time=None):
        return sorted(self.__cars,
                      key=lambda car: self.duration(car, current_time),
                      reverse=True)

    def show_cars(self, current_time=None):
        if current_time is None:
            current_time = datetime.now()
        print("\nАвтомобілі за тривалістю стоянки (від найдовшої):")
        if not self.__cars:
            print("Паркінг порожній.")
            return
        for car in self.sort_by_duration(current_time):
            print(f"{car} | {self.duration(car, current_time):.2f} год | "
                  f"вартість: {self.calculate_price(car, current_time):.2f} грн")

    def leave_parking(self, number: str, departure_time=None) -> bool:
        """Remove a parked car and display its parking fee."""
        if departure_time is None:
            departure_time = datetime.now()
        for car in self.__cars:
            if car.get_number() == number:
                try:
                    price = self.calculate_price(car, departure_time)
                except ValueError as error:
                    print(error)
                    return False
                self.__cars.remove(car)
                car.set_arrival_time(None)
                print(f"Автомобіль {number} виїхав. До сплати: {price:.2f} грн")
                return True
        print(f"Автомобіля {number} немає на паркінгу.")
        return False


def main():
    parking = Parking(max_places=3, price_per_hour=40)
    now = datetime.now()

    car1 = Car(Brand.BMW, 5, 250, 190, "BC1234AA")
    car2 = Car(Brand.TOYOTA, 3, 200, 150, "BC5678BB")
    car3 = Car(Brand.AUDI, 7, 240, 210, "BC9012CC")
    car4 = Car(Brand.FORD, 2, 190, 125, "BC3456DD")

    parking.park_car(car1, now - timedelta(hours=2, minutes=20))
    parking.park_car(car2, now - timedelta(hours=1, minutes=10))
    parking.park_car(car3, now - timedelta(hours=3, minutes=5))
    parking.park_car(car4)

    print(f"Вільних місць: {parking.get_free_places()}")
    parking.show_cars(now)

    print("\nВиїзд автомобіля:")
    parking.leave_parking("BC1234AA", now)
    print(f"Вільних місць: {parking.get_free_places()}")
    print("\nПриїзд нового автомобіля:")
    parking.park_car(car4)
    parking.show_cars()


if __name__ == "__main__":
    main()
