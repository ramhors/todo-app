print("Thank you for choosing Python Pizza Deliveries!")
size = input("What size pizza do you want? S, M, or L ").upper()

add_pepperoni = input("Do you want pepperoni? Y or N ").upper()
extra_cheese = input("Do you want extra cheese? Y or N ").upper()

s_bill = 15
m_bill = 20
l_bill = 25

if size == "S":
    if add_pepperoni == "Y" and extra_cheese == "Y":
        total_bill = s_bill + 2 + 1
        print(f"Your total bill is ${total_bill}")
    if add_pepperoni == "N" and extra_cheese == "N":
        total_bill = s_bill
        print(f"Your total bill is ${total_bill}")
    if add_pepperoni == "N" and extra_cheese == "Y":
        total_bill = s_bill + 1
        print(f"Your total bill is ${total_bill}")
    if add_pepperoni == "Y" and extra_cheese == "N":
        total_bill = s_bill + 2
        print(f"Your total bill is ${total_bill}")
if size == "M":
    if add_pepperoni == "Y" and extra_cheese == "Y":
        total_bill = m_bill + 3 + 1
        print(f"Your total bill is ${total_bill}")
    if add_pepperoni == "N" and extra_cheese == "N":
        total_bill = m_bill
        print(f"Your total bill is ${total_bill}")
    if add_pepperoni == "N" and extra_cheese == "Y":
        total_bill = m_bill + 1
        print(f"Your total bill is ${total_bill}")
    if add_pepperoni == "Y" and extra_cheese == "N":
        total_bill = m_bill + 3
        print(f"Your total bill is ${total_bill}")
if size == "L":
    if add_pepperoni == "Y" and extra_cheese == "Y":
        total_bill = l_bill + 3 + 1
        print(f"Your total bill is ${total_bill}")
    if add_pepperoni == "N" and extra_cheese == "N":
        total_bill = l_bill
        print(f"Your total bill is ${total_bill}")
    if add_pepperoni == "N" and extra_cheese == "Y":
        total_bill = l_bill + 1
        print(f"Your total bill is ${total_bill}")
    if add_pepperoni == "Y" and extra_cheese == "N":
        total_bill = l_bill + 3
        print(f"Your total bill is ${total_bill}")
