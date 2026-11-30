from pathlib import Path

import joblib

MODEL_PATH = Path(__file__).resolve().parent / "modelo" / "classificador_intencoes.joblib"

if not MODEL_PATH.exists():
    raise RuntimeError(
        f"Modelo não encontrado em {MODEL_PATH}. "
        "Execute a seção 4 do notebook eda/eda_tp3.ipynb para gerá-lo."
    )

modelo = joblib.load(MODEL_PATH)
CLASSES: list[str] = [str(classe) for classe in modelo.classes_]


def classificar(texto: str) -> dict:
    probabilidades = modelo.predict_proba([texto])[0]
    indice = int(probabilidades.argmax())

    return {
        "intent": CLASSES[indice],
        "probability": round(float(probabilidades[indice]), 4),
        "probabilities": {
            classe: round(float(valor), 4)
            for classe, valor in zip(CLASSES, probabilidades)
        },
    }
