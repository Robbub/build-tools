import time
import os
import firebase_admin
from firebase_admin import credentials, firestore

# 👇 THIS is what you're missing
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)

db = firestore.client()

model_doc = db.collection("model_control").document("active")

print("👀 Watching for build requests...")

while True:
    doc = model_doc.get().to_dict()

    if doc and doc.get("pendingBuild") == True:
        print("🚀 Build triggered!")

        model_doc.update({"pendingBuild": False})

        os.system("bash scripts/run_pipeline.sh")

    time.sleep(5)