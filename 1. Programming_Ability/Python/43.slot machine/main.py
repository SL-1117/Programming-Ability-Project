# slot machine

import random as r
import time

def spin_rows():
    symbols = ['😒', '😁', '😂', '😘', '😍']

    # results = []

    # for symbol in range(3):
    #     results.append(r.choice(symbols))

    # return results

    return [r.choice(symbols) for symbol in range(3)]

def print_rows(row):
    print("*************")
    print(" | ".join(row))
    print("*************")

def get_payout(bet, row):
    if row[0] == row[1] == row[2]:
        if row[0] == '😒':
            return bet * 3
        elif row[0] == '😁':
            return bet * 4
        elif row[0] == '😂':
            return bet * 5
        elif row[0] == '😘':
            return bet * 10
        elif row[0] == '😍':
            return bet * 100
    return 0

def main():
    balance = 100
    is_running = True

    print("****************************")
    print("Welcome to Slot Machine")
    print("Symbols: 😒 😁 😂 😘 😍")
    print("****************************")

    while balance > 0:
        print(f"Your balance is {balance:.2f}")
        bet = input("Pls enter ur bet: ")

        if not bet.isdigit():
            print("Pls enter a valid number.")
            continue

        bet = int(bet)

        if bet > balance:
            print("Insufficient funds.")
            continue

        if bet <= 0:
            print("Bet needs to be greater than 0.")
            continue
        
        balance -= bet

        row = spin_rows()
        print("Spinning...")
        time.sleep(1)
        print_rows(row)

        payout = get_payout(bet, row)

        if payout > 0:
            balance += payout
            print(f"You won {payout} dollors!")
        else:
            print("Sorry, u didn't win.")

        play_again = input("Do u want to spin again (y/n): ").lower()

        if play_again != 'y':
            break
        

    print("Thanks for playing!")
    print(f"Your final balance is {balance:.2f}")
        

if __name__ == '__main__':
    main()

