
class Car:
    def __init__(self, model, year, color, for_sale):
        self.model = model
        self.year = year 
        self.color = color
        self.for_sale = for_sale

    def drive(self):
        print(f"You drive the {self.color} {self.model} is {self.for_sale}")

    def stop(self):
        print(f"You stop the {self.color} {self.model}")

    def describe(self):
        if self.for_sale:
            print(f"{self.year} {self.color} {self.model} is for sale")
        else:
            print(f"{self.year} {self.color} {self.model} is not for sale")