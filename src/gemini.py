import google.generativeai as genai

def generate_summary(prompt, api_key):
    """Generates a summary using the Gemini API."""
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    response = model.generate_content(prompt)
    return response.text
