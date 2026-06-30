# Terminal Command to install the modern library:
# pip install google-genai

from google import genai
from google.genai import types
from PIL import Image

# 1. Initialize the modern client object
client = genai.Client()

# 2. Open your maintenance photo
image = Image.open('C:\\HAL_idex\\cessna_engine\\cessna_engine1.jpg')

# 3. Define your prompt (keep your exact engineering string here)
prompt = """You are a licensed aircraft maintenance engineer 
inspecting a Cessna 172 aircraft engine during routine maintenance.

Examine every visible detail carefully and report:
1. What components/sections are visible
2. Condition of fluid lines and hoses
3. Condition of fasteners and safety wire
4. Any protective caps present
5. Surface condition - rust, corrosion, oil staining
6. Cleanliness - grime, FOD risk, tools or rags left behind

Respond in this exact JSON format only, no other text:
{
  "component_identified": "specific section name",
  "condition": "Good/Fair/Poor",
  "protective_caps_present": true or false,
  "fluid_lines_condition": "description",
  "fasteners_condition": "description",
  "surface_condition": "description",
  "cleanliness": "description",
  "defects_found": ["defect 1", "defect 2"],
  "severity": 3,
  "ecl_status": "PASS or FLAG or FAIL",
  "recommended_action": "specific action"
}"""


# 4. Generate content using the client models module
response = client.models.generate_content(
    model='gemini-2.5-flash', # Upgraded to the faster, sharper 2.5 architecture
    contents=[image, prompt],
    config=types.GenerateContentConfig(
        response_mime_type="application/json" # Enforces strict JSON output
    )
)

# 5. Print the result
print(response.text)