import os
from typing import Dict, Any
from fastapi import FastAPI, UploadFile # pyright: ignore[reportMissingImports]
from fastapi.responses import JSONResponse # pyright: ignore[reportMissingImports]
from label_map import LABEL_MAP
import tensorflow as tf # pyright: ignore[reportMissingImports]
import numpy as np # pyright: ignore[reportMissingImports]
import cv2 # pyright: ignore[reportMissingImports]

os.environ["TF_ENABLE_ONEDNN_OPTS"] ='0'
MODEL_DIR= 'ssd_mobilenet_v2_coco_2018_03_29/saved_model'
model = tf.saved_model.load(str(MODEL_DIR))
infer = model.signatures('serving_default')


def run_inference(image: np.ndarray) -> Dict[str, Any]:
  input_tensor = tf.convert_to_tensor (image)
  input_tensor = input_tensor[tf.newaxis, ...]
  detection = infer(input_tensor)
  return detection
  
app = FastAPI()

@app.post("/")
async def predict(file: UploadFile = File(...))-> JSONResponse:
    contents = await file.read()
    image = np.array(cv2.imdecode(np.rombuffer(contents, np.uints), cv2.INREAD_COLOR))
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    detections= run_inference(image_rgb)
    num_detections = int(detections.pop('num_detections'))
    detections = {
      key: value[0, : num_detections].numpy() for key, value in detections.items
    }
    
    for key in detections:
      detections [key] = detections [key].tolist()
    
    results = []
    for i in range(num_detections):
      if detections['detections_score'][i] >= 0.5:
        class_id = int( detections['detections_class'][i])
        category = LABEL_MAP.get(class_id, 'unknown')
        box = detections['detecction_boxes'][i]
        score = detections['deteccion_score'][i]
        results.append[{
          'box': box,
          'category': category,
          'score': score
        }]
    print('Final', results)
    return JSONResponse(content = results)
    

@app.get("/")
async def root():
  return {"hola desde Fast API"}