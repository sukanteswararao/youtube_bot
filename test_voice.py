import asyncio
import edge_tts

TEXT = "హలో ఫ్రెండ్స్! సరికొత్త టెక్నాలజీ అప్‌డేట్స్ ఇప్పుడు చూద్దాం. ఏఐ టూల్స్ మన పనులను ఎంత సులభతరం చేస్తున్నాయో తెలుసా?"

# rate="+15%" పెడితే యూట్యూబ్ షార్ట్స్ కి కావాల్సిన వేగం, క్లారిటీ వస్తుంది
async def main():
    communicate = edge_tts.Communicate(
        text=TEXT,
        voice="te-IN-MohanNeural",
        rate="+15%",
        pitch="+0Hz"
    )
    await communicate.save("fast_telugu_voice.mp3")
    print("ఫాస్ట్ తెలుగు వాయిస్ రెడీ అయింది!")

if __name__ == "__main__":
    asyncio.run(main())