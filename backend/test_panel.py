import asyncio
import os
import base64
from dotenv import load_dotenv
from google import genai

load_dotenv()

async def test_panel():
    client = genai.Client(api_key=os.environ.get('GOOGLE_API_KEY'))
    print("Testing generate_panel")
    response = await client.aio.models.generate_content(
        model='gemini-3-pro-image-preview',
        contents='A lone detective walks into a neon-lit Tokyo alley',
        config=genai.types.GenerateContentConfig(
            response_modalities=['IMAGE'],
            temperature=0.8,
            max_output_tokens=4096,
        ),
    )
    
    parts = response.candidates[0].content.parts
    print('Parts len:', len(parts))
    
    image_b64 = None
    for p in parts:
        if p.inline_data:
            print('Got image! size:', len(p.inline_data.data), 'mime:', p.inline_data.mime_type)
            raw = base64.b64encode(p.inline_data.data).decode("utf-8")
            mime = p.inline_data.mime_type or "image/png"
            image_b64 = f"data:{mime};base64,{raw}"
            print("Extracted base64 string length:", len(image_b64))
        if p.text:
            print('Got text:', p.text[:50])

    print("generated_images attr exists:", hasattr(response, 'generated_images'))
    if hasattr(response, 'generated_images'):
        images = getattr(response, 'generated_images')
        print("generated_images len:", getattr(images, '__len__', lambda: 'unknown')() if images else 0)

asyncio.run(test_panel())
