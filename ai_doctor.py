# ai_doctor.py

# --------------------------------------------------
# AI Doctor Explanation
# --------------------------------------------------

def generate_ai_explanation(age, gender, df, risks):

    explanation = f"Patient Age: {age}, Gender: {gender}.\n\n"

    explanation += "Based on the blood report analysis:\n"

    for _, row in df.iterrows():

        param = row["Parameter"]
        value = row["Value"]
        status = row["Prediction"]

        if status == "High":
            explanation += f"- {param} is high ({value}). This may require medical attention.\n"

        elif status == "Low":
            explanation += f"- {param} is low ({value}). This may indicate deficiency or health issues.\n"

        else:
            explanation += f"- {param} is normal ({value}).\n"

    explanation += "\nHealth Risk Summary:\n"

    for r in risks:
        explanation += f"- {r}\n"

    explanation += "\nGeneral Advice:\n"
    explanation += "Maintain a balanced diet, exercise regularly, and consult a doctor if needed."

    return explanation


# --------------------------------------------------
# Smart AI Chatbot (WITH REASONS)
# --------------------------------------------------

def ai_chatbot(question):

    question = question.lower()

    # Hemoglobin
    if "hemoglobin" in question or "hb" in question:

        if "low" in question:
            return "Low hemoglobin is usually caused by iron deficiency, poor diet, or blood loss. It may cause weakness and fatigue. Include iron-rich foods like spinach and dates."

        elif "high" in question:
            return "High hemoglobin may be due to dehydration, smoking, or lung issues. Drink enough water and consult a doctor if needed."

        else:
            return "Hemoglobin carries oxygen in the blood. Abnormal levels may indicate anemia or other conditions."

    # Glucose / Diabetes
    elif "glucose" in question or "sugar" in question or "diabetes" in question:

        if "high" in question:
            return "High glucose levels can be caused by high sugar intake, lack of exercise, stress, or diabetes. Reduce sugar, exercise regularly, and monitor levels."

        elif "low" in question:
            return "Low glucose may occur due to skipping meals or excessive physical activity. Eat balanced meals regularly."

        else:
            return "Glucose represents blood sugar levels. Keeping it normal is important to prevent diabetes."

    # Cholesterol
    elif "cholesterol" in question:

        if "high" in question:
            return "High cholesterol is caused by oily food, lack of exercise, obesity, or genetics. It increases heart disease risk."

        elif "low" in question:
            return "Low cholesterol may be due to poor nutrition or underlying health issues. Consult a doctor."

        else:
            return "Cholesterol is a fat in the blood. Maintaining healthy levels is important."

    # Triglycerides
    elif "triglycerides" in question:

        if "high" in question:
            return "High triglycerides are caused by excess sugar, alcohol, or overeating. It increases heart risk."

        else:
            return "Triglycerides are fats in the blood that store energy."

    # WBC
    elif "wbc" in question or "white blood cells" in question:

        if "high" in question:
            return "High WBC indicates infection or inflammation."

        elif "low" in question:
            return "Low WBC may weaken immunity and increase infection risk."

        else:
            return "WBC helps fight infections in the body."

    # RBC
    elif "rbc" in question or "red blood cells" in question:

        if "low" in question:
            return "Low RBC is caused by anemia or iron deficiency."

        elif "high" in question:
            return "High RBC may be due to dehydration or lung conditions."

        else:
            return "RBC carries oxygen throughout the body."

    # Platelets
    elif "platelet" in question:

        if "low" in question:
            return "Low platelets may cause bleeding issues and can be due to infections."

        elif "high" in question:
            return "High platelets may occur due to inflammation or other conditions."

        else:
            return "Platelets help in blood clotting."

    # General WHY question
    elif "why" in question:
        return "Abnormal levels may be caused by diet, lifestyle, stress, infections, or medical conditions. Consult a doctor for accurate diagnosis."

    # Default
    else:
        return "Please ask specific questions like 'Why is my glucose high?' or 'Why is hemoglobin low?' for better answers."
