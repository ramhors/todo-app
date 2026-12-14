import pandas as pd

df = pd.read_json('data.json')
print(df.to_string())

#To Load dictionary which is the same as Json file
data = {
  "Duration":{
    "0":60,
    "1":60,
    "2":60,
    "3":45,
    "4":45,
    "5":60
  },
  "Pulse":{
    "0":110,
    "1":117,
    "2":103,
    "3":109,
    "4":117,
    "5":102
  }
}
df = pd.DataFrame(data)