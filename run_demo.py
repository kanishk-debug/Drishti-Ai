from google import genai
from google.genai import types
from PIL import Image
import json
from ecl import get_blank_ecl, update_ecl_from_vision, print_ecl

client = genai.Client()

image = Image.open('C:\\HAL_idex\\cessna_engine\\cessna_engine1.jpg')

prompt = """You are a licensed aircraft maintenance engineer 
inspecting a Cessna 172 engine compartment.

Respond in this exact JSON format only, no other text:
{
  "component_identified": "description",
  "condition": "Good/Fair/Poor",
  "protective_caps_present": false,
  "fluid_lines_condition": "description",
  "fasteners_condition": "description",
  "surface_condition": "description",
  "cleanliness": "description",
  "defects_found": ["defect 1", "defect 2"],
  "severity": 3,
  "ecl_status": "PASS or FLAG or FAIL",
  "recommended_action": "description"
}"""

print("Analysing image with Gemini Vision...")
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=[image, prompt],
    config=types.GenerateContentConfig(
        response_mime_type="application/json"
    )
)

vision_data = json.loads(response.text)
print("\nVision output received.")
print(f"Component: {vision_data['component_identified']}")
print(f"Condition: {vision_data['condition']}")
print(f"ECL Status: {vision_data['ecl_status']}")
print(f"Severity: {vision_data['severity']}/10")

ecl = get_blank_ecl()
ecl = update_ecl_from_vision(ecl, vision_data)
print_ecl(ecl)