# parable_pal/enhance_writing/views.py

import os
import json
import requests
from dotenv import load_dotenv
from django.http import JsonResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render

load_dotenv()
OPENROUTER_KEY = os.environ.get('OPENROUTER_KEY')

@csrf_exempt
def new_sentence(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=400)

    info = json.loads(request.body)
    sermon = info.get('sermon', '')
    section = info.get('section', '')
    index = info.get('index', 0)
    tone = info.get('tone', 'neutral')

    if not section or not tone:
        return JsonResponse({'error': 'Missing section or tone'}, status=400)
    
    headers = {
        'Authorization': f'Bearer {OPENROUTER_KEY}',
        'HTTP-Referer': '<YOUR_SITE_URL>',
        'X-OpenRouter-Title': '<YOUR_SITE_NAME>',
        'Content-Type': 'application/json',
    }

    response = requests.post('https://openrouter.ai/api/v1/chat/completions', headers=headers, json={
        'model': 'meta-llama/llama-3.3-70b-instruct',
        'messages': [{ 'role': 'user', 'content': f"""
        You are a sermon writing assistant. Someone has written this sermon with a target tone of {tone}:
        {sermon}

        Within this sermon, they wish to imrove this section, located at index {index} in the string:
        {section}

        Please reply with an adjusted version of this section that fits the target tone, and that will substitute cleanly for this section of the sermon.
        The result should be close in length to the original section. This will be used in a sermon, so it should be appropriate for a wide audience and not contain any jargon.
        Reply with a JSON object with this format, and nothing else:
        {{
            "updated_sermon": "The old sermon with the new section substituted in. Change only the section provided, and keep the rest of the sermon the same.",
            "new_section": "adjusted section"
        }}
        """}]
    })

    if response.status_code != 200:
        return JsonResponse({'error': 'Error from OpenRouter API'}, status=500)
    
    data = response.json()
    result = data['choices'][0]['message']['content']

    print()
    print("===SENTENCE RESPONSE===")
    print(result)
    print("===END RESPONSE===")
    print()
    
    return JsonResponse(json.loads(result))
