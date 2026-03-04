def coach_recommendation(predicted_passengers, coaches):
    
    seats_per_coach = 72
    capacity = coaches * seats_per_coach

    if predicted_passengers > capacity:

        extra = (predicted_passengers - capacity) / seats_per_coach
        extra = int(extra) + 1

        return f"Add {extra} extra coaches"

    return "Current coaches are sufficient"


def demand_level(passengers):

    if passengers < 400:
        return "Low"

    elif passengers < 800:
        return "Medium"

    else:
        return "High"


def platform_congestion(df):

    congestion = df["Platform_Number"].value_counts()

    high = congestion[congestion > 50]

    return high