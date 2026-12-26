# superclass
# super().__init__(Shape) 
# super().describe() is to inheritate the functionality
# if we don't use super().describe it's gonna be covered by the children's describe method

from math import pi

class Shape:
    def __init__(self, color, is_filled):
        self.color = color
        self.is_filled = is_filled

    def describe(self):
        print(f"This is {self.color} and it's {'filled' if self.is_filled == True else 'not filled'}")

class Square(Shape):
    def __init__(self, color, is_filled, width):
        super().__init__(color, is_filled)
        self.width = width

    def describe(self):
        print(f"The area of the Square is {self.width**2}cm^2")
        super().describe()

class Circle(Shape):
    def __init__(self, color, is_filled, radius):
        super().__init__(color, is_filled)
        self.radius = radius

    def describe(self):
        print(f"The area of the Circle is {pi * self.radius**2}cm^2")
        super().describe()

class Triangle(Shape):
    def __init__(self, color, is_filled, width, height):
        super().__init__(color, is_filled)
        self.width = width 
        self.height = height 

    def describe(self):
        print(f"The area of the Triangle is {self.width * self.height / 2}cm^2")

square = Square(color="red", is_filled=True, width=6)
circle = Circle(color="yellow", is_filled=False, radius=5)
triangle = Triangle(color="blue", is_filled=True, width=7, height=9)

print(circle.color)
print(circle.is_filled)
print(circle.radius)
circle.describe()

print()

print(square.color)
print(square.is_filled)
print(square.width)
square.describe()

print()

print(triangle.color)
print(triangle.is_filled)
print(triangle.width)
print(triangle.height)
triangle.describe()