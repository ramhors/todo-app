amazon_cart = ['notebook',
               'sunglasses',
               'toy',
               'phone']

print(amazon_cart[0::2])

#Python keywords
basket = ['a', 'b', 'c', 'd','f']
print('a' in basket)

#Copy list without changing the original value
newbasket = basket[:]
basket.insert(2, 'g')
print(basket)

#Reversing
print(basket[::-1])

#Range
print(range(1, 100))
mylist = list(range(1, 101))
print(mylist)

#String method Join() combaning list into a string
sentence = ' '.join(['hi', 'my', 'name', 'is', 'JOJO'])
print(sentence)

#List Unpacking
a, b, c, *other = [1, 2, 3, 4, 5 ,6 ,7 ,8, 9, 10]
print(a)
print(other)
