# object = a bundle of related attributes (variables) and methods (functions)
#          Ex. phone, cup, book
#          You need a "class" to create many objects

from car import Car

car1 = Car("Mustang", 2024, "red", True)
car2 = Car("Corvette", 2025, "blue", False)
car3 = Car("Charger", 2030, "Gray", True)

print(car1.model)
print(car1.year)
print(car1.color)
print(car1.for_sale)

car2.describe()
