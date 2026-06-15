from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.conf import settings
from .models import Detection
import pandas as pd
import os
from ultralytics import YOLO

# ✅ NEW Gemini SDK (Stable 2025 Version)
from google import genai

# ================= LOAD YOLO MODEL =================
model = YOLO("yolov8n.pt")

# ================= CONFIGURE GEMINI =================
client = genai.Client(api_key=settings.GEMINI_API_KEY)


# ================= HOME (AI DETECTION) =================
def home(request):
    if request.method == "POST":
        image = request.FILES.get("image")

        if image:
            detection = Detection.objects.create(
                image=image,
                detected_objects="Processing...",
                total_objects=0
            )

            image_path = detection.image.path
            results = model(image_path)

            detected_names = []

            for r in results:
                boxes = r.boxes
                for box in boxes:
                    class_id = int(box.cls[0])
                    name = model.names[class_id]
                    detected_names.append(name)

            total = len(detected_names)

            result_folder = os.path.join(settings.MEDIA_ROOT, "results")
            os.makedirs(result_folder, exist_ok=True)

            result_path = os.path.join(result_folder, f"result_{detection.id}.jpg")
            results[0].save(filename=result_path)

            detection.detected_objects = ", ".join(detected_names)
            detection.total_objects = total
            detection.result_image = f"results/result_{detection.id}.jpg"
            detection.save()

            return redirect("result", id=detection.id)

    return render(request, "home.html")


# ================= RESULT =================
def result(request, id):
    detection = get_object_or_404(Detection, id=id)
    return render(request, "result.html", {"d": detection})


# ================= HISTORY =================
def history(request):
    data = Detection.objects.all().order_by("-created_at")
    return render(request, "history.html", {"data": data})


# ================= DELETE =================
def delete_record(request, id):
    detection = get_object_or_404(Detection, id=id)
    detection.delete()
    return redirect("history")


# ================= EXPORT CSV =================
def export_csv(request):
    data = Detection.objects.all().values()
    df = pd.DataFrame(data)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="detections.csv"'

    df.to_csv(path_or_buf=response, index=False)
    return response


# ================= CHATBOT =================
def chatbot(request):
    response_text = None

    if request.method == "POST":
        user_message = request.POST.get("message")

        if user_message:
            try:
                response = client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=user_message
                )

                response_text = response.text

            except Exception as e:
                response_text = f"⚠ Error: {str(e)}"

    return render(request, "chatbot.html", {"response": response_text})