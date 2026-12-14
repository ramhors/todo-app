import random
import hangman_words
import hangman_art

lives = 6
# Generate a random word from hangman
word_list = hangman_words.word_list

chosen_word = random.choice(word_list)

# print the random word generated
print(f"The computer picked the word: {chosen_word}")

# Print hangman logo
print(hangman_art.logo)

# Creating an empty list
display = []
for _ in range(len(chosen_word)):
    display += "_"
print(display)

end_of_game = False

while not end_of_game:
    guess = input("Choose a letter: ").lower()
    # Check guessed letter
    if guess in display:
        print(f"You already entered {guess}")
    # Adding the letter in the display list
    for position in range(len(chosen_word)):
        letter = chosen_word[position]
        if letter == guess:
            display[position] = letter

    # Check is user is wrong
    if guess not in chosen_word:
        print(f"You guess letter {guess} is not in the word")
        lives -= 1
        if lives == 0:
            end_of_game = True
            print("You lose")

    # Join all the elements in the list and turn it into a string
    print(f" {' '.join(display)}")

    # Check if user has got all letters
    if "-" not in display:
        end_of_game = True
        print("You win the game")

    # Importing stage from hangman.art
    print(hangman_art.stages[lives])
