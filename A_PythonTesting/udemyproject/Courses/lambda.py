# Lambda in function is only used once
from functools import reduce

my_list = [1, 2, 3]
# lambda param: action(param)
print(list(map(lambda item: item * 2, my_list)))

# Filter
print(list(filter(lambda item: item % 2 != 0, my_list)))

# Reduce
print(reduce(lambda acc, item: acc + item, my_list))
