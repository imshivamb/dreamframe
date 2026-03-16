import asyncio
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

async def main():
    client = genai.Client(api_key=os.environ.get('GOOGLE_API_KEY'))
    print("Testing gemini-3-pro-image-preview")
    try:
        response = await client.aio.models.generate_content(
            model='gemini-3-pro-image-preview',
            contents='Generate a short 2-panel comic. For each panel, give me a JSON caption then the image.',
            config=genai.types.GenerateContentConfig(response_modalities=['TEXT', 'IMAGE'])
        )
        print("Success! Parts:")
        if response.candidates and response.candidates[0].content:
            for p in response.candidates[0].content.parts:
                if p.text:
                    print("- TEXT:", p.text[:50].replace('\n', ' '))
                if p.inline_data:
                    print("- IMAGE INLINE DATA:", p.inline_data.mime_type)
        print('Generated Images count:', len(getattr(response, 'generated_images', [])))
    except Exception as e:
        print("Error:", e)
        
    print("\nTesting gemini-2.5-flash-image")
    try:
        response = await client.aio.models.generate_content(
            model='gemini-2.5-flash-image',
            contents='Generate a short 2-panel comic. For each panel, give me a JSON caption then the image.',
            config=genai.types.GenerateContentConfig(response_modalities=['TEXT', 'IMAGE'])
        )
        print("Success! Parts:")
        if response.candidates and response.candidates[0].content:
            for p in response.candidates[0].content.parts:
                if p.text:
                    print("- TEXT:", p.text[:50].replace('\n', ' '))
                if p.inline_data:
                    print("- IMAGE INLINE DATA:", p.inline_data.mime_type)
        print('Generated Images count:', len(getattr(response, 'generated_images', [])))
    except Exception as e:
        print("Error:", e)

asyncio.run(main())
