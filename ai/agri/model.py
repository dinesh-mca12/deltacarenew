from typing import Dict
import io
from PIL import Image
import numpy as np
import torch

MODEL_VERSION = "agri-cnn-v1"

class DummyModel:
    def __call__(self, tensor):
        return torch.tensor([[0.1, 0.2, 0.7]])


def load_model():
    # Replace with actual model loading
    return DummyModel()


def preprocess_image(data: bytes):
    image = Image.open(io.BytesIO(data)).convert("RGB")
    image = image.resize((224, 224))
    arr = np.array(image) / 255.0
    tensor = torch.tensor(arr).permute(2, 0, 1).unsqueeze(0).float()
    return tensor


async def predict_image(model, raw: bytes) -> Dict:
    tensor = preprocess_image(raw)
    logits = model(tensor)
    probs = torch.softmax(logits, dim=1).detach().numpy()[0]
    idx = int(np.argmax(probs))
    diseases = ["Leaf Blight", "Rust", "Healthy"]

    return {
        "diseaseName": diseases[idx],
        "confidenceScore": float(probs[idx]),
        "riskLevel": "HIGH" if idx != 2 else "LOW",
        "treatmentSteps": ["Apply recommended bio-fungicide", "Reduce irrigation"],
        "modelVersion": MODEL_VERSION,
    }
