import os
import json
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

corn_model = load_model('model/corn_resnet50_model.keras')
pea_model = load_model('model/pea_resnet50_model.keras')

def predict_disease(img_path, crop):
    if crop == 'corn':
        class_labels = ['Bercak Daun','Daun_Sehat','Hawar Daun', 'Karat Daun']
        model = corn_model
    elif crop == 'pea':
        class_labels = ['DOWNY_MILDEW_LEAF','LEAFMINNER_LEAF','POWDERY_MILDEW','Healthy']
        model = pea_model
    else:
        return 'Unknown Crop', 'No remedy available', 0.0

    img = image.load_img(img_path, target_size=(224, 224))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0) / 255.0

    prediction = model.predict(img_array)
    confidence = np.max(prediction)
    class_index = np.argmax(prediction)
    predicted_class = class_labels[class_index]

    if confidence < 0.1:
        return "Uncertain", "Please upload a clear image of a plant leaf.", round(confidence * 100, 2)

    remedies_file = f"data/{crop}_remedies.json"
    try:
        with open(remedies_file) as f:
            remedies = json.load(f)
        remedy_info = remedies.get(predicted_class, {})
        remedy = remedy_info.get("home_remedy") or remedy_info.get("chemical_remedy") or ["No remedy available"]
    except Exception:
        remedy = ["Remedy data not found."]

    return predicted_class, ', '.join(remedy), round(confidence * 100, 2)
