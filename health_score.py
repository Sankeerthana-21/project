# health_score.py

def calculate_health_score(df):

    score = 100

    for _, row in df.iterrows():

        status = row["Prediction"]

        if status == "High":
            score -= 10

        elif status == "Low":
            score -= 10

    if score < 0:
        score = 0

    return score


def health_status(score):

    if score >= 90:
        return "Excellent Health"

    elif score >= 70:
        return "Good Health"

    elif score >= 50:
        return "Moderate Risk"

    else:
        return "High Health Risk"
