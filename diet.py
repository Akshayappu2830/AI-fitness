from fastapi import APIRouter

router = APIRouter()

def calculate_bmi(weight, height):
    return weight / ((height / 100) ** 2)

def diet_plan(weight, height):
    bmi = calculate_bmi(weight, height)

    if bmi < 18:
        return {
            "BMI": round(bmi, 2),
            "category": "Underweight",
            "diet": "High calorie diet (milk, nuts, rice, banana)"
        }
    elif bmi < 25:
        return {
            "BMI": round(bmi, 2),
            "category": "Normal",
            "diet": "Balanced diet (protein, veggies, carbs)"
        }
    else:
        return {
            "BMI": round(bmi, 2),
            "category": "Overweight",
            "diet": "Low calorie diet (salads, fruits, avoid sugar)"
        }

@router.get("/diet")
def get_diet(weight: float, height: float):
    return diet_plan(weight, height)