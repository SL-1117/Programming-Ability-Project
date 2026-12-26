# class variables = Shared among all instances of a class 
#                   Defined outside the the constructor
#                   Allow u to share data among all objects created from that class

class Student:
    
    class_year = 2028
    numOfStudents = 0

    def __init__(self, name, age):
        self.name = name
        self.age = age
        Student.numOfStudents += 1

student1 = Student("Spongebob", 35)
student2 = Student("Patrick", 35)
student3 = Student("Squidward", 45)
student4 = Student("Sandy", 60)

print(f"My graduating class of {Student.class_year} has {Student.numOfStudents} students")
print(student1.name)
print(student2.name)
print(student3.name)
print(student4.name)