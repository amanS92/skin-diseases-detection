
# Define symptom equivalences
equivalent_symptoms = {
    #Systemic Symptoms
    "fever": ["fever"],
    "fatigue/tiredness": ["tiredness", "fatigue"],
    "pain": ["pain", "burning pain", "nerve pain", "painful swelling"],
    
    #Inside-skin Symptoms
    "burning/itching": ["itching", "burning"],
    
    #On-skin Symptoms
    "sores": ["sores"],
    "crusting": ["crusting"],
    "swelling/inflammation": ["swelling", "painful swelling", "inflammation"],
    "blisters": ["blisters", "fluid-filled blisters"],
    "warm skin": ["warm skin"],
    
    #Over-skin Symptoms
    "redness": ["redness", "red ring-shaped patch"],
    "thread/ring like pattern": ["red ring-shaped patch", "red lines on skin"],
    "skin texture changes": ["peeling skin", "scaly skin", "cracks"],
    "nail changes": ["thickened nails", "nail discoloration", "brittle nails"],
    "bad odor": ["bad odor"]
}

def normalize_symptom(symptom):
    for key, values in equivalent_symptoms.items():
        if symptom in values:
            return key
    return symptom

# Disease symptom mapping
SYMPTOM_MAPPING = {
    "Cellulitis": ["redness", "swelling", "warm skin", "pain",   "fever"],
    "Impetigo": ["sores", "itching", "blisters", "crusting"],
    "Ringworm": ["red ring-shaped patch", "itching", "scaly skin",   "inflammation"],
    "Cutaneous-larva-migrans": ["itching", "red lines on skin",   "painful swelling"],
    "Chickenpox": ["fever", "tiredness", "itching",   "fluid-filled blisters"],
    "Shingles": ["burning pain", "itching", "blisters",   "nerve pain"],
    "Athlete-foot": ["itching", "cracks", "burning", "peeling skin",   "blisters"],
    "Nail-fungus": ["thickened nails", "nail discoloration", "brittle nails",   "bad odor"]
}

# Normalize disease symptoms
SYMPTOM_MAPPING = {
    disease: list(set(normalize_symptom(symptom) for symptom in symptoms))
    for disease, symptoms in SYMPTOM_MAPPING.items()
}

# Store pending symptom checks
pending_symptom_check = {}  

def confirm_disease_with_symptoms(top_3_predictions):
    """
    Sends symptom questions to the frontend for user input.
    Returns: (questions dict, disease_keys list)
    """
    disease_keys = [disease for disease, _ in top_3_predictions]
    
    print(f"Disease Keys: {disease_keys}")
    
    for disease, symptoms in SYMPTOM_MAPPING.items():
        print(disease," : ",symptoms)

    # Collect unique symptoms from the top diseases
    unique_symptoms = set()
    for disease in disease_keys:
        print(f"Checking disease: {disease}")
        if disease in SYMPTOM_MAPPING:
            symptoms_for_disease = SYMPTOM_MAPPING[disease]
            print(f"Symptoms for {disease}: {symptoms_for_disease}")
            unique_symptoms.update(symptoms_for_disease)
        else:
            print(f"Disease {disease} NOT found in SYMPTOM_MAPPING!")

    print(f"Unique Symptoms: {unique_symptoms}")

    # Convert unique symptoms into a dictionary with questions
    questions = {symptom: f"Do you have {symptom}?" for symptom in unique_symptoms}
    
    print(f"Questions Dict: {questions}")

    pending_symptom_check["diseases"] = disease_keys  # Store for later confirmation
    return questions, disease_keys

def process_user_responses(answers, disease_keys=None):
    """
    Processes user responses and confirms the most probable disease.
    Uses passed disease_keys instead of global state when available.
    """
    # Use passed disease_keys if provided, otherwise fall back to global state
    if disease_keys is None:
        disease_keys = pending_symptom_check.get("diseases", [])
    
    symptom_scores = {disease: 0 for disease in disease_keys}
    
    print(answers)

    for disease in disease_keys:
        if disease in SYMPTOM_MAPPING:
            for symptom in SYMPTOM_MAPPING[disease]:
                if symptom in answers and answers[symptom] == "1":
                    symptom_scores[disease] += 1  # Increase score if symptom matches
    
    confirmed_disease = max(symptom_scores, key=symptom_scores.get)
    confirmed_disease_tot_symptoms = len(SYMPTOM_MAPPING.get(confirmed_disease, []))
    severity_percentage = symptom_scores[confirmed_disease]/confirmed_disease_tot_symptoms
    
    if severity_percentage < 0.25:
        severity = "Out of Class"
    elif severity_percentage <= 0.50:
        severity = "Mild"
    elif severity_percentage < 0.75:
        severity = "Moderate"
    else:
        severity = "Severe"
    
    print("Disease Scores: ", symptom_scores)
    print("Confirmed Disease Scores: ", symptom_scores[confirmed_disease])
    print("Confirmed Disease Total Symptoms: ",confirmed_disease_tot_symptoms)
    print("Confirmed Disease Severity Percentage: ", severity_percentage)
    print("Confirmed Disease Severity: ", severity)
    return confirmed_disease, severity
