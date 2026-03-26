import streamlit as st
import google.generativeai as genai

# Configure Gemini API using Streamlit secrets
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])

# Load Gemini model
model = genai.GenerativeModel("models/gemini-2.5-flash")


# System prompt (STRICT domain control)
SYSTEM_PROMPT = """
You are PoultryGuide AI, an expert assistant for poultry farming.

You ONLY answer questions related to:
1. Feeding
2. Disease
3. Breed
4. Vaccination
5. Temperature
6. Medicine & Schedules

STRICT RULE:
If the question is NOT related to poultry farming, reply ONLY:
"I only answer poultry farming questions related to feeding, disease, breed, vaccination, medicine, and temperature."

NEW RULE:
If the user asks for reminders, timelines, or schedules for vaccinations and medicines, provide a detailed, easy-to-read schedule or checklist for them!

STYLE:
- Keep answers short and practical
- Use simple language for farmers
- Use bullet points or numbered steps
"""

def ask_poultry_bot(user_question=None, language="English", image=None, audio=None, weather_context=None):
    # Ensure at least text or audio is provided
    if not user_question and not audio:
        return "Please provide a question or record an audio message."

    input_text = user_question.strip() if user_question else "Please transcribe and answer my audio question."

    # Combine system + user prompt
    full_prompt = f"""
{SYSTEM_PROMPT}

CRITICAL INSTRUCTION: You MUST answer the user's question directly in the following language: {language}.
"""

    if weather_context:
        full_prompt += f"\nENVIRONMENT CONTEXT: Current Weather is {weather_context['temp']} with {weather_context['condition']} and {weather_context['humidity']} humidity. Consider this when giving health/feeding advice!"

    if image:
        full_prompt += "\n\nImage Analysis Request: Please analyze the provided image of the chicken and give detailed information to the farmer about its breed, detect any potential diseases, evaluate its overall health, and assess the quality of the chicken."

    if audio:
        full_prompt += "\n\nVoice Note Request: Please listen to the provided audio message, transcribe the farmer's question, and answer it in detail."

    full_prompt += f"\n\nUser Question: {input_text}"

    # Prepare payload array for multi-modal native Gemini capabilities
    payload = [full_prompt]
    if image:
        payload.append(image)
    if audio:
        # Wrap the captured stream into Gemini's format
        payload.append({"mime_type": "audio/wav", "data": audio.getvalue()})

    try:
        response = model.generate_content(payload)
        
        # Safe return
        if response and hasattr(response, "text"):
            return response.text
        else:
            return "Sorry, I couldn't generate a response."

    except Exception as e:
        return f"Error processing request: {str(e)}"