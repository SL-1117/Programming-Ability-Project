def deposit():
    amount = float(input("Pls enter the num that is gonna be deposited: "))

    if amount <= 0:
        print("The depoit can't be less than or equals to 0.")
        return 0
    else:
        return amount

def withdraw(balance):
    amount = float(input("Pls enter the num that is gonna be deposited: "))\

    if amount > balance:
        print("Your deposit is not enough.")
        return 0
    elif amount < 0:
        print("Pls enter a positive num.")
        return 0
    else:
        return amount

def show_Balance(balance):
    print(f"Your balance is {balance:.2f}")
    return 0

def main():
    balance = 100
    is_running = True

    print("===========================")
    print("===== Bankint Program =====")
    print("===========================")

    print("1. Show balance")
    print("2. Deposit")
    print("3. Withdraw")
    print("4. Exit")

    while is_running:
        choice = input("Pls enter ur choice(1-4): ")
        
        match choice:
            case "1":
                show_Balance(balance)
            case "2":
                balance += deposit()
            case "3":
                balance -= withdraw(balance)
            case "4":
                is_running = False 
            case _:
                print("Invalid input.")

if __name__ == '__main__':
    main()

print("Thanks for doint this tdy!")