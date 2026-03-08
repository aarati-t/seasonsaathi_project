import math

def vectorize(farm):
    soil_map = {"low_potassium":0, "clay":1, "sandy":2}
    crop_map = {"cotton":0, "rice":1, "groundnut":2}
    water_map = {"low":0, "medium":1, "high":2}

    return [
        soil_map.get(farm["soil"],0),
        crop_map.get(farm["crop"],0),
        water_map.get(farm["irrigation"],0)
    ]

def similarity(a,b):
    return 1 / (1 + math.dist(a,b))

def confidence_from_neighbors(input_farm, dataset):

    input_vec = vectorize(input_farm)

    scored = []

    for farm in dataset:
        vec = vectorize(farm)
        score = similarity(input_vec,vec)
        scored.append((score,farm))

    #top = sorted(scored, reverse=True)[:3]
    top = sorted(scored, key=lambda x: x[0], reverse=True)[:3]
    success_rate = sum(f["success"] for _,f in top)/len(top)

    if success_rate > 0.66:
        return "High"
    elif success_rate > 0.33:
        return "Medium"
    else:
        return "Low"

dataset = [
 {"soil":"low_potassium","crop":"cotton","irrigation":"medium","success":1},
 {"soil":"low_potassium","crop":"cotton","irrigation":"low","success":0},
 {"soil":"clay","crop":"rice","irrigation":"high","success":1},
 {"soil":"sandy","crop":"groundnut","irrigation":"low","success":0},
 {"soil":"clay","crop":"rice","irrigation":"medium","success":1}
]