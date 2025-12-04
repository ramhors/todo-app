import pandas as pd

mydataset = {
  'cars': ["BMW", "Volvo", "Ford"],
  'passings': [3, 7, 2]
}

myvar = pd.DataFrame(mydataset)
print(myvar)
print('*************************')

#A Pandas Series is like a column in a table.
#It is a one-dimensional array holding data of any type.
a = [3, 45, 23]
nums = pd.Series(a)
print(nums)
#Creating labels for the Series
mylabel = pd.Series(a, index=["x", "y", "z"])
print(mylabel["x"])

#Other way of creating Series
calories = {"day1": 420, "day2": 380, "day3": 390}
myseries = pd.Series(calories)
print(myseries)

#A Pandas DataFrame is a 2 dimensional data structure, like a 2 dimensional array,
# or a table with rows and columns.
data = {
  "calories": [420, 380, 390],
  "duration": [50, 40, 45]
}
#Load data into dataframe
df = pd.DataFrame(data)
print("Dataframe printed:")
print(df)

#Use 'loc' to return one or more specified row
print(df.loc[0])
print(df.loc[[0, 1]])
#Naming the index
indexDf = pd.DataFrame(data, index = ["day1", "day2", "day3"])
print(indexDf)
#Locating name index
print(indexDf.loc["day2"])

#Load files into Dataframe
datf = pd.read_csv('data.csv')
print(datf)

#
