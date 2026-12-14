student_heights = [112, 156, 189, 144, 190]
total = 0
number = 1
for n in range(0, len(student_heights)):
    number = number + 1
    total = total + student_heights[n]

average = round(total / number)
print(f"number of students = {number}")
print(f"total weights = {total}")
print(f"average weight = {average}")

# PRINT THE MAX SCORE
max_height = 0

for x in student_heights:
    if x > max_height:
        max_height = x

print(f"\nThe maximum height is: {max_height}")

# PRINT EVEN NUMBER
even_total = 0
for x in range(2, 101, 2):
    if x % 2 == 0:
        even_total += x
    
print(f"The total of the even number:  {even_total}")
