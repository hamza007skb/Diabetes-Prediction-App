import pickle
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel, Field
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

app = FastAPI()

# ----------------- STATIC FILES -----------------
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def home():
    return FileResponse("templates/index.html")

# ----------------- LOAD MODEL -----------------
model = pickle.load(open("pkl_models/Random_Forest_model.pkl", "rb"))
FEATURES = pickle.load(open("pkl_models/features.pkl", "rb"))

# ----------------- INPUT SCHEMA -----------------
class InputData(BaseModel):
    age: int = Field(ge=18, le=100)
    gender: str
    height: float = Field(gt=0)
    weight: float = Field(gt=0)
    high_bp: str
    high_chol: str
    chol_check: str
    smoker: str
    stroke: str
    heart_disease: str
    fruits: str
    veggies: str
    alcohol: str
    healthcare: str
    education: str
    income: str
    gen_health: str
    mental_health: int = Field(ge=0, le=30)
    physical_health: int = Field(ge=0, le=30)
    phys_activity: str
    diff_walk: str
    no_doc_cost: str

# ----------------- HELPERS -----------------
def yes_no(x): return 1 if x == "Yes" else 0
def sex(x): return 1 if x == "Male" else 0

def age_bin(age):
    return min(13, max(1, (age - 18) // 5 + 1))

income_map = {
    "< $10,000": 1, "$10k–$15k": 2, "$15k–$20k": 3,
    "$20k–$25k": 4, "$25k–$35k": 5, "$35k–$50k": 6,
    "$50k–$75k": 7, "≥ $75k": 8,
}

edu_map = {
    "No school": 1, "Grades 1–8": 2, "Grades 9–11": 3,
    "High school graduate": 4, "Some college": 5, "College graduate": 6,
}

gen_map = {
    "Excellent": 1, "Very good": 2, "Good": 3, "Fair": 4, "Poor": 5
}

def bmi_category(bmi):
    if bmi < 18.5: return "Underweight"
    if bmi < 25: return "Normal"
    if bmi < 30: return "Overweight"
    return "Obese"

# ----------------- PREDICTION -----------------
@app.post("/predict")
def predict(data: InputData):
    bmi = data.weight / ((data.height / 100) ** 2)

    row = {
        "HighBP": yes_no(data.high_bp),
        "HighChol": yes_no(data.high_chol),
        "CholCheck": yes_no(data.chol_check),
        "BMI": bmi,
        "Smoker": yes_no(data.smoker),
        "Stroke": yes_no(data.stroke),
        "HeartDiseaseorAttack": yes_no(data.heart_disease),
        "PhysActivity": yes_no(data.phys_activity),
        "Fruits": yes_no(data.fruits),
        "Veggies": yes_no(data.veggies),
        "HvyAlcoholConsump": yes_no(data.alcohol),
        "AnyHealthcare": yes_no(data.healthcare),
        "NoDocbcCost": yes_no(data.no_doc_cost),
        "GenHlth": gen_map[data.gen_health],
        "MentHlth": data.mental_health,
        "PhysHlth": data.physical_health,
        "DiffWalk": yes_no(data.diff_walk),
        "Sex": sex(data.gender),
        "Age": age_bin(data.age),
        "Education": edu_map[data.education],
        "Income": income_map[data.income],
    }

    X = np.array([[row[f] for f in FEATURES]])
    X = np.array(X).reshape(1, -1)
    y_pred = model.predict(X)
    prob = model.predict_proba(X)[0][1]
    # prediction = "Yes" if y_pred[0] == 1 else "No"

    return {
    "prediction": y_pred[0],
    "probability": round(float(prob) * 100, 2),  # percentage
    "risk_level": "High" if prob >= 0.5 else "Low",
    "risk_class": "high" if prob >= 0.5 else "low",
    "bmi": round(bmi, 2),
    "bmi_category": (
        "Underweight" if bmi < 18.5 else
        "Normal" if bmi < 25 else
        "Overweight" if bmi < 30 else
        "Obese"
    ),
}
