import json
import os
import uuid
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from .mongo import lessons_collection
from .services import extract_text
from datetime import datetime



class UploadLessonView(APIView):
    def post(self, request):
        lesson_number = request.data.get("lesson_number")
        lesson_name = request.data.get("lesson_name")
        file = request.FILES.get("file")

        if not lesson_number or not lesson_name or not file:
            return Response({"error": "All fields required"}, status=400)

        # Validate lesson number
        try:
            lesson_number = int(lesson_number)
        except:
            return Response({"error": "lesson_number must be integer"}, status=400)

        # Ensure media folder exists
        os.makedirs(settings.MEDIA_ROOT, exist_ok=True)

        # Unique file name
        file_name = f"{uuid.uuid4()}_{file.name}"
        file_path = os.path.join(settings.MEDIA_ROOT, file_name)

        # Save file
        with open(file_path, "wb+") as f:
            for chunk in file.chunks():
                f.write(chunk)

        # Extract text safely
        try:
            text = extract_text(file_path)
        except Exception as e:
            return Response({"error": str(e)}, status=500)

        # Store in MongoDB
        lesson = {
            "lesson_number": lesson_number,
            "lesson_name": lesson_name,
            "file_path": file_name,
            "script": text,
            "uploaded_by": "staff_user",
            "created_at": datetime.now()
        }

        result = lessons_collection.insert_one(lesson)

        return Response({
            "message": "Lesson uploaded",
            "lesson_id": str(result.inserted_id)
        })
        
        
        
       
# # views.py
# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status
# from bson.objectid import ObjectId
# import json

# # Import your Mongo connection
# from .mongo import lessons_collection

# # Hugging Face imports for local AI MCQ generation
# from transformers import AutoModelForCausalLM, AutoTokenizer #type:ignore
# import torch #type:ignore

# # Load model once
# model_name = "google/flan-t5-small"
# tokenizer = AutoTokenizer.from_pretrained(model_name)
# model = AutoModelForCausalLM.from_pretrained(model_name)

# @api_view(["POST"])
# def generate_mcq(request):
#     """
#     Generate MCQs from a lesson number fetched from MongoDB
#     """
#     lesson_number = request.data.get("lesson_number")
#     if not lesson_number:
#         return Response({"error": "lesson_number is required"}, status=status.HTTP_400_BAD_REQUEST)

#     # Fetch lesson from MongoDB
#     lesson = lessons_collection.find_one({"number": lesson_number})
#     if not lesson:
#         return Response({"error": "Lesson not found"}, status=status.HTTP_404_NOT_FOUND)

#     lesson_content = lesson.get("content", "")
#     if not lesson_content:
#         return Response({"error": "Lesson content is empty"}, status=status.HTTP_400_BAD_REQUEST)

#     # Prepare prompt for AI model
#     prompt = f"""
#     Generate 5 multiple-choice questions (MCQs) from the following lesson:
#     {lesson_content}
#     Format the output as JSON:
#     [
#       {{
#         "question": "Question text",
#         "options": ["option1", "option2", "option3", "option4"],
#         "answer": "correct option"
#       }}
#     ]
#     """

#     # Generate using local transformer model
#     inputs = tokenizer(prompt, return_tensors="pt", max_length=1024, truncation=True)
#     outputs = model.generate(**inputs, max_new_tokens=512)
#     generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)

#     # Try parsing JSON
#     try:
#         mcqs = json.loads(generated_text)
#     except json.JSONDecodeError:
#         mcqs = {"raw_output": generated_text}  # fallback if parsing fails

#     return Response({"mcqs": mcqs})


from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .mongo import lessons_collection
import json

# Hugging Face imports
from transformers import AutoModelForCausalLM, AutoTokenizer #type:ignore

# Load model once (do not load every request)
model_name = "google/flan-t5-small"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

@api_view(["POST"])
def generate_mcq(request):
    """
    Generate MCQs from a lesson number fetched from MongoDB
    """
    lesson_number = request.data.get("lesson_number")
    if not lesson_number:
        return Response({"error": "lesson_number is required"}, status=status.HTTP_400_BAD_REQUEST)

    # Fetch lesson from MongoDB
    lesson = lessons_collection.find_one({"number": lesson_number})
    if not lesson:
        return Response({"error": "Lesson not found"}, status=status.HTTP_404_NOT_FOUND)

    lesson_content = lesson.get("content", "")
    if not lesson_content:
        return Response({"error": "Lesson content is empty"}, status=status.HTTP_400_BAD_REQUEST)

    # Prepare prompt for AI model
    prompt = f"""
    Generate 5 multiple-choice questions (MCQs) from the following lesson:
    {lesson_content}
    Format the output as JSON:
    [
      {{
        "question": "Question text",
        "options": ["option1", "option2", "option3", "option4"],
        "answer": "correct option"
      }}
    ]
    """

    # Generate MCQs using local model
    inputs = tokenizer(prompt, return_tensors="pt", max_length=1024, truncation=True)
    outputs = model.generate(**inputs, max_new_tokens=512)
    generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # Try parsing JSON
    try:
        mcqs = json.loads(generated_text)
    except json.JSONDecodeError:
        mcqs = {"raw_output": generated_text}  # fallback if parsing fails

    return Response({"mcqs": mcqs})