from google import genai

API_KEY = "AQ.Ab8RN6LFzcGwuVJMyeaCbbR2AjM_o4sbvwLGKXxNvQayZk6Agw"

client = genai.Client(api_key=API_KEY)

def generate_short_script():
    # సర్వర్ సూచించిన మోడల్: gemini-3.8-flash
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents="Nuvvu oka Telugu YouTube Creator vi. AI gurinchi 2 lines Telugu lo cheppu."
    )
    return response.text

if __name__ == "__main__":
    print("AI Script rasthundi, wait cheyandi...")
    script = generate_short_script()
    print("\n--- GENERATED SCRIPT ---")
    print(script)