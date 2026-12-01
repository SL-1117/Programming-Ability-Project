# exception = An event that interrurpts the flow of program 
#             (ZeroDivisionError, TypeError, ValueError)
#              1.try, 2.except, 3.finally

# 1 + "1"
# int("pizza")


# finally executes regradless if there's an exception or not.
try:
    number = int(input("Enter a number: "))
    print(1 / number)
except ZeroDivisionError:
    print("You can't divide by zero IDIOT!")
except ValueError:
    print("Enter only numbers pls.")
except Exception:
    print("Something went wrong!")
finally:
    print("Do some clean up here")



# # Bad practice actually, Microsoft dude
# try:
#     number = int(input("Enter a number: "))
#     print(1 / number)
# except Exception:
#     print("Something went wrong!")