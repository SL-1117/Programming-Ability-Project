# Match-case 
#
#

# def day_check(day):

#     match day:
#         case 1:
#             print("It's Monday.")
#         case 2:
#             print("It's Tuesday.")
#         case 3:
#             print("It's Wednesday.")
#         case 4:
#             print("It's Thursday.")
#         case 5:
#             print("It's Friday.")
#         case 6:
#             print("It's Saturday.")
#         case 7:
#             print("It's Sunday.")
#         case _:
#             print("It's not even a day.")

# def day_check(day):

#     match day:
#         case "Monday":
#             print("It's Monday.")
#         case "Tuesday":
#             print("It's Tuesday.")
#         case "Wednesday":
#             print("It's Wednesday.")
#         case "Thursday":
#             print("It's Thursday.")
#         case "Friday":
#             print("It's Friday.")
#         case "Saturday":
#             print("It's Saturday.")
#         case "Sunday":
#             print("It's Sunday.")
#         case _:
#             print("It's not even a day.")

def day_check(day):

    match day:
        case "Saturday" | "Sunday":
            print("It's Weekend.")
        case "Monday" | "Tuesday" | "Wednesday" | "Thursday" | "Friday":
            print("It's normal day.")
        case _:
            print("It's not even a day.")


days = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

for day in days:
    day_check(day)