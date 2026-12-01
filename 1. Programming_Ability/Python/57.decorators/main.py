# decorator = a function that 
#
#

def add_sprinkles(func):
    def wrapper(*args, **kargs):
        print("**You add sprinkles**")
        func(*args, **kargs)
    return wrapper

def add_fudge(func):
    def wrapper(*args, **kargs):
        print("**You add fudge**")
        func(*args, **kargs)
    return wrapper

@add_sprinkles
@add_fudge
def get_ice_cream(flavor):
    print(f"Here is ur {flavor} ice cream")

get_ice_cream("vanila")


# def add_sprinkles(func):
#     print("**You add sprinkles**")
#     func()

# @add_sprinkles
# def get_ice_cream():
#     print("Here is ur ice cream")
