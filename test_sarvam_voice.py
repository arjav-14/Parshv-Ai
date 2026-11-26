import asyncio
import edge_tts
import os

async def generate_samples():
    output_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Marathi test sample
    mr_text = "नमस्कार! मी आहे आप्पा, तुमचा कृषी आणि तंत्रज्ञान सहाय्यक. मी शेतीविषयक सर्व प्रश्नांची अचूक उत्तरे देतो."
    mr_wav = os.path.join(output_dir, "appa_marathi_neural.wav")
    print(f"[*] Generating Marathi voice with mr-IN-ManoharNeural...")
    communicate = edge_tts.Communicate(mr_text, "mr-IN-ManoharNeural", rate="+0%", pitch="+0Hz")
    await communicate.save(mr_wav)
    print(f"[SUCCESS] Saved Marathi sample: {mr_wav} (Size: {os.path.getsize(mr_wav)} bytes)")
    
    # 2. Hindi test sample
    hi_text = "नमस्ते! मैं आप्पा हूँ, आपका अपना एआई सहायक। आज मैं आपकी क्या मदद कर सकता हूँ?"
    hi_wav = os.path.join(output_dir, "appa_hindi_neural.wav")
    print(f"[*] Generating Hindi voice with hi-IN-MadhurNeural...")
    communicate_hi = edge_tts.Communicate(hi_text, "hi-IN-MadhurNeural", rate="+0%", pitch="+0Hz")
    await communicate_hi.save(hi_wav)
    print(f"[SUCCESS] Saved Hindi sample: {hi_wav} (Size: {os.path.getsize(hi_wav)} bytes)")

    # 3. Indian English test sample
    en_text = "Hello! I am Appa, your dedicated AI assistant. I can help you with agricultural mandi prices, coding, and problem solving."
    en_wav = os.path.join(output_dir, "appa_english_neural.wav")
    print(f"[*] Generating Indian English voice with en-IN-PrabhatNeural...")
    communicate_en = edge_tts.Communicate(en_text, "en-IN-PrabhatNeural", rate="+0%", pitch="+0Hz")
    await communicate_en.save(en_wav)
    print(f"[SUCCESS] Saved English sample: {en_wav} (Size: {os.path.getsize(en_wav)} bytes)")

if __name__ == "__main__":
    asyncio.run(generate_samples())
