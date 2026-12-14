from question import Question

question_prompts = {
    "Lazao ny anaran'ny zanaky Jacob telo voalohany?\n(a) Reuben\n(b) Levi\n (c) Joseph",
    "Firy taona ny andro niainan'ny Adama? \n (a) 700\n(b) 234\b (c) 879"
    "Firy taona ny taraky Israely no nandevozina tany Egypt? \n (a) 430\n(b) 123\n (c) 1234"
}

questions = [
    Question(question_prompts[0], 'a'),
    Question(question_prompts[1], 'c'),
    Question(question_prompts[2], 'a'),
]

def run_test(questions):
    score = 0
    for question in questions:
        answer = input(question.prompt)
        if answer == question.answer:
            score += 1
    print(f"You got : {score} / {len(questions)} correct ")

run_test(questions)
