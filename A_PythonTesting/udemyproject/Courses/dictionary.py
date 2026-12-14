user = {
    'basket': [1, 2, 3],
    'greet': 'Hello',
    'age': 20
}

#Printing a value that is not in the dictionary, with default value
print(user.get('mana'), 55)
#Dictionary method
print(user.items())
user.copy(),  user.popitem(), user.update({'age': 55})

#SET
my_set = {1, 3 ,4, 5,5 ,7, 9}
your_set = {3, 5, 7, 12, 4, 1, 20}
# print(set(my_set))
# new_set = set(my_set)
# print(new_set)

#Set function: difference(), discard(), intersection(),isdisjoint()
# issubset(), update(), union(), difference_update()
print(my_set.difference(your_set))
print(my_set.difference_update(your_set))
print(my_set)