import random

def get_simulated_vitals():
    return {
        "heart_rate": random.randint(60, 130),
        "temperature": round(random.uniform(36.0, 39.5), 1),
        "oxygen_saturation": random.randint(90, 100),
        "respiratory_rate": random.randint(12, 30),
    }
