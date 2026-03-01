import pandas as pd
import numpy as np
import re
import datetime
import json



with open('super_dirty_students.csv', 'r') as f:
    content = pd.read_csv('super_dirty_students.csv')

#step 1 -------------------------------------------

#print first 10 rows

print(content.head(10))

#column names and number

print(f'{content.columns}, number of columns : {content.shape[1]}')

#number of missing values on each column

print(content.isna().sum())

print(content.dtypes)

#Data turlari (string, numeric, date, json) haqida tushuncha hosil qilish.



print(content[['gender', 'course', 'status']])




#step 2 -------------------------------------------

#strip all string columns
string_columns = content.select_dtypes(include=["object", "string"]).columns
content[string_columns] = content[string_columns].apply(
    lambda col: col.astype("string").str.strip()
)
#replace empty rows with nan
content[string_columns] = content[string_columns].replace(r'^\s*$', np.nan, regex=True)

#convert student id to int
content['student_id'] = content['student_id'].astype('Int64')






#step 3 -------------------------------------


#age col
age_col_repl_errors = {
    '18 years' : '18',
    'twenty' : '20'
}

content['age'] = content['age'].replace(age_col_repl_errors)
content['age'] = pd.to_numeric(content['age'], errors='coerce')#turn values to numeric while other values become nan

#score col
score_col_repl_errors = {'ninety': '90'}
content['score'] = content['score'].replace(score_col_repl_errors)
content['score'] = pd.to_numeric(content['score'], errors='coerce')

#gpa col
content['gpa'] = content['gpa'].str.replace(r',', '.', regex=True)
content['gpa'] = content['gpa'].str.replace(r'four point five', '4.5', regex=True)
content['gpa'] = pd.to_numeric(content['gpa'])
content['gpa'] = content['gpa'].fillna(np.NaN)
content['gpa'] = content['gpa'].replace(-2, np.NaN)

#attebdance col
content['attendance'] = content['attendance'].str.replace(r'[%]', '', regex=True)
content['attendance'] = content['attendance'].fillna(pd.NA)
content['attendance'] = pd.to_numeric(content['attendance'])

#money_spent col
content['money_spent'] = content['money_spent'].str.replace(r'\$|USD', '', regex=True)
content['money_spent'] = content['money_spent'].str.replace(r',', '.', regex=True)
content['money_spent'] = pd.to_numeric(content['money_spent'])



#date_of_join col
numeric_date = content['date_of_join'].str.match(r'-?\d+$', na=False)
string_date = content['date_of_join'].str.contains(r"\d{4}\W\d{1,2}\W\d{1,2}", regex=True, na=False)

content['date_of_join'] = content['date_of_join'].astype('object')
content.loc[numeric_date, 'date_of_join'] = pd.to_datetime(content.loc[numeric_date, 'date_of_join'].astype('Int64'), unit='s')
content.loc[string_date, 'date_of_join'] = pd.to_datetime(content.loc[string_date, 'date_of_join'], format='mixed')
content['date_of_join'] = pd.to_datetime(content['date_of_join'],errors='coerce')


#event_time col
numeric_date = content['event_time'].str.match(r'-?\d+$', na=False)
string_date = content['event_time'].str.contains(r"\d{4}\W\d{1,2}\W\d{1,2}", regex=True, na=False)

content['event_time'] = content['event_time'].astype('object')
content.loc[numeric_date, 'event_time'] = pd.to_datetime(content.loc[numeric_date, 'event_time'].astype('Int64'), unit='s')
content.loc[string_date, 'event_time'] = pd.to_datetime(content.loc[string_date, 'event_time'], format='mixed')
content['event_time'] = pd.to_datetime(content['event_time'],errors='coerce')








#step 4 ------------------------------------



#email col
content['email'] = content['email'].str.lower()
content['email'] = content['email'].fillna(np.NaN)

content.loc[content['email'].str.find('@') == -1, 'email'] = np.NaN
content['email'] = content['email'].str.replace(r'([.]{2,})', '.', regex=True)
content['email'] = content['email'].str.replace(r'([@]{2,})', '@', regex=True)
content['email'] = content['email'].str.replace(r'.*[^a-zA-z0-9-_.@]+.*', '', regex=True)

#phone col
content['phone'] = content['phone'].fillna(np.NaN)
content['phone'] = content['phone'].str.replace(r'[+]?(\d{1,3})\W(\d{1,3})\W(\d{1,3})\W(\d{4})', r'+\1-\2-\3-\4', regex=True)
content['phone'] = content['phone'].str.replace(r'^[(]?(\d{1,3})[)]?\W?(\d{1,3})\W?(\d{4})', r'+998-\1-\2-\3', regex=True)#assumed that it si native numbers
content['phone'] = content['phone'].str.replace(r'^[+]0{1,2}', r'+', 1, regex=True)



#step 5 ----------------------------------

def parse_json(x):

    if pd.isna(x) or x == "INVALID_JSON_DATA":
        return None

    #hobbies -> "hobbies"
    x = re.sub(r'([{,]\s*)(\w+)\s*:', r'\1"\2":', x)

    #change ' to "
    x = x.replace("'", '"')

    try:
        return json.loads(x)
    except:
        return None


profile_json = content['profile_json']

profile_json = profile_json.apply(parse_json)


flattened_profile_json = pd.json_normalize(profile_json)

flattened_profile_json.columns = flattened_profile_json.columns.str.replace(".", "_")

content = content.join(flattened_profile_json)


content["hobbies"] = content["hobbies"].apply(
    lambda x: ", ".join(x) if isinstance(x, list) else pd.NA
)

content["skills_soft"] = content["skills_soft"].apply(
    lambda x: ", ".join(x) if isinstance(x, list) else pd.NA
)

def flatten_devices(devs):
    if not isinstance(devs, list):
        return pd.NA

    parts = []

    for d in devs:
        if isinstance(d, dict):
            item = f"{d.get('type')} {d.get('brand')} {d.get('year')}"
            parts.append(item)

    return ", ".join(parts) if parts else pd.NA


content["devices"] = content["devices"].apply(flatten_devices)


content['devices'] = content['devices'].astype('string')
content['hobbies'] = content['hobbies'].astype('string')
content['skills_soft'] = content['skills_soft'].astype('string')


print(content.columns)
print(content['devices'])












#step 6 ----------------------------------

content['addr_postal'] = content['address_raw'].str.extract(r'(\d{6})')

content['addr_city'] = content['address_raw'].str.extract(r'(Tashkent)')

district = content['address_raw'].str.extract(
    r'([A-Za-z ]+)(?= district)|Tashkent ([A-Za-z ]+)'
)

content['addr_district'] = district[0].fillna(district[1]).str.strip()



#step 7 ----------------------------------

content = content.drop_duplicates(subset=['student_id'], keep='first')
content = content.dropna(subset=['name'])


print(len(content))


#step 8 ------------------------


#gender col
content['gender'] = content['gender'].astype('string')
content['gender'] = content['gender'].fillna('Other')
content['gender'] = content['gender'].apply(lambda x: x.lower())
content.loc[content['gender'].str.startswith('f', na=False), 'gender'] = 'Female'
content.loc[content['gender'].str.startswith('m'), 'gender'] = 'Male'
content['gender'] = content['gender'].astype('string')


#course col
content['course'] = content['course'].fillna('Other')
content.loc[content['course'].str.lower().str.strip().str.contains(r'^d.*s'), 'course'] = 'Data Science'
content.loc[content['course'].str.lower().str.strip().str.contains(r'^p'), 'course'] = 'Python'

#status col
content['status'] = content['status'].str.lower()

#remarks col - complete overhaul
content.loc[content['gpa'] > 4.5, 'remarks'] = 'Excellent'
content.loc[content['gpa'].between(3.5, 4.49, inclusive='both'), 'remarks'] = 'Good'
content.loc[content['gpa'].between(2.5, 3.49, inclusive='both'), 'remarks'] = 'Average'
content.loc[content['gpa'].between(2.0, 2.49, inclusive='both'), 'remarks'] = 'Satisfactory'
content.loc[content['gpa'] < 2.0, 'remarks'] = 'Fail'
content.loc[content['gpa'] == -1, 'remarks'] = 'Not Rated'

#name col
content['name'] = content['name'].fillna('unknown')

content['city'] = content['city'].fillna('unkown')


#step 9 -------------------------

print(content.dtypes)
print(len(content))







print(content.loc[content['score'] > 100, 'score'])

#to_csv
content.to_csv('super_dirty_students_cleaned.csv', index=True)



#step 10 ----------------------------
print(content[['skills_soft']])

print(f'number of rows before: 1000, now: {content.shape[0]}')
print(f'number of missing emails {len(content.loc[content['email'].isna(), 'email'])}')
print(f'number of missing phone number {len(content.loc[content['phone'].isna(), 'phone'])}')
print(content.loc[content['gpa'] > 5.0, 'gpa'])
print(content.loc[content['gpa'] < 0.0, 'gpa'])
content['gpa'] = content['gpa'].replace(15.5, 1.55)
content.loc[content['gpa'] == 1.55, 'remarks'] = 'Fail'
print(content.loc[content['attendance'] > 100, 'attendance'])
content.loc[content['attendance'] > 100, 'attendance'] = np.NaN





































