student_scores = {"Harry": 81, "Ron": 78, "Hermino": 99, "Draco": 74, "Neville": 62}

# Create any empty dictionary
student_grades = {}

for student in student_scores:
    score = student_scores[student]
    if 91 <= score <= 100:
        student_grades[student] = "Outstanding"
    elif 81 <= score <= 90:
        student_grades[student] = "Exceeds Expectations"
    elif 71 <= score <= 80:
        student_grades[student] = "Acceptable"
    else:
        student_grades[student] = "Fail"

print(student_grades)

country = input("Add country name: ")
visits = int(input("Number of visits: "))
list_of_cities = eval(input("Enter cities visited: "))

travel_log = [
    {
        "country": "France",
        "visits": 12,
        "cities": ["Paris", "Lille", "Dijon"]
    },
    {
        "country": "Germany",
        "visits": 5,
        "cities": ["Berlin", "Hamburg", "Stuttgart"]
    }
]


def add_new_country(name, num_visits, new_cities):
    new_country = {"country": name, "visits": num_visits, "cities": new_cities}
    travel_log.append(new_country)


add_new_country(country, visits, list_of_cities)
print(f"I've been to {travel_log[2]['country']} {travel_log[2]['visits']} times")
print(f"My favorite city was {travel_log[2]['cities'][0]}.")

print(travel_log)
