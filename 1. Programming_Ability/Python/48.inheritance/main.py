#   inheritance 
#
#

class Being_living:
    def __init__(self, name):
        self.name = name 
        self.is_alive = True 


class Animal(Being_living):
    def sleep(self):
        print(f"{self.name} is sleeping")

    def walking(self):
        print(f"{self.name} is walking")

    def eating(self):
        print(f"{self.name} is eating")

class Human(Being_living):
    def kill(self):
        print(f"{self.name} is killing")


class Dog(Animal):
    def speak(self):
        print("Wolf!")

class Cat(Animal):
    def speak(self):
        print("Meeeeowwww!")

class Sheep(Animal):
    def speak(self):
        print("Meeeeeeee!")

class aHuman(Animal, Human):
    pass


sheep = Sheep("Job")
cat  = Cat("Bubble")
cat2 = Cat("Orange")
dog = Dog("Cola")
human1 = aHuman("Adam")
human2 = aHuman("Eva")

print(cat.is_alive)
dog.sleep()
cat2.eating()
cat.eating()
sheep.walking()

print()

cat.speak()
dog.speak()
sheep.speak()

print()

print(human1.is_alive)
print(human2.is_alive)
human1.kill()
human2.sleep()