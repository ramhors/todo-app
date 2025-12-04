import pandas as pd

df = pd.read_csv('people.csv')
#print(df.to_string()) #Use to_String to print the entire DataFrame
print(df)

#Check the system maximum row return
print(pd.options.display.max_rows)

#To increase the maximum number of rows to be displayed
pd.options.display.max_rows = 9999