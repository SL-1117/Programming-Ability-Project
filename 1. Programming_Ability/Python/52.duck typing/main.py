# duck typing
#
#

class Animal:
    is_alive = True

class Rat(Animal):
    def speak(self):
        print("Squeek!")

class Cat(Animal):
    def speak(self):
        print("Meow!")

class Dog(Animal):
    def speak(self):
        print("Wolf!")

class Car:
    is_alive = False
    
    def speak(self):
        print("Honk!")

animals = [Rat(), Cat(), Dog(), Car()]

for animal in animals:
    animal.speak()
    print(animal.is_alive)