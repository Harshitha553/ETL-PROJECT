import os
import pandas as pd
from extract_iris import extract_data

def transform_data(raw_path):
    base_dir=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    staged_dir=os.path.join(base_dir,"data","staged")
    os.makedirs(staged_dir,exist_ok=True)

    df=pd.read_csv(raw_path)
    # 1.Handle missing values
    numeric_cols=["survived","pclass","age","sibsp","parch","fare"]

    #2. Filling missing values with median 
    for col in numeric_cols:
        df[col]=df[col].fillna(df[col].median())
    df["sex"]=df["sex"].fillna(df["sex"].mode()[0])
    df["embarked"]=df["embarked"].fillna(df["embarked"].mode()[0])
    df["who"]=df["who"].fillna(df["who"].mode()[0])
    df["adult_male"]=df["adult_male"].fillna(df["adult_male"].mode()[0])
    df["deck"]=df["deck"].fillna(df["deck"].mode()[0])
    df["embark_town"]=df["embark_town"].fillna(df["embark_town"].mode()[0])
    df["alive"]=df["alive"].fillna(df["alive"].mode()[0])
    df["alone"]=df["alone"].fillna(df["alone"].mode()[0])

    # 3.Feature Engineering

    # Family size = siblings/spouses + parents/children + passenger
    if {"sibsp", "parch"}.issubset(df.columns):
        df["family_size"] = df["sibsp"] + df["parch"] + 1

    # Is alone (1 = alone, 0 = with family)
    if "family_size" in df.columns:
        df["is_alone"] = (df["family_size"] == 1).astype(int)

    # Fare per person
    if {"fare", "family_size"}.issubset(df.columns):
        df["fare_per_person"] = df["fare"] / df["family_size"].replace(0, 1)

    # 4.Drop unnecessary columns
    df.drop(columns=[],inplace=True,errors="ignore")

    # 5.Save data
    staged_path=os.path.join(staged_dir,"titanic_transformed.csv")
    df.to_csv(staged_path,index=False)
    
    print(f"Data transformed and saved at: {staged_path}")
    return staged_path

if __name__=="__main__":
    from extract_titanic import extract_data
    raw_path=extract_data()
    transform_data(raw_path)







