# parable_pal/verses/views.py

import os
import json
import requests
from dotenv import load_dotenv
from django.http import JsonResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt

load_dotenv()
YV_KEY = os.environ.get('YV_KEY')
OPENROUTER_KEY = os.environ.get('OPENROUTER_KEY')



@csrf_exempt
def index(request):
    return FileResponse(open('templates/index.html', 'rb'))



@csrf_exempt
def get_verses(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=400)
    
    info = json.loads(request.body)
    sermon = info.get('sermon', '')
    tone = info.get('tone', 'neutral')

    if not sermon or not tone:
        return JsonResponse({'error': 'Missing sermon or tone'}, status=400)
    
    headers = {

    'Authorization': f'Bearer {OPENROUTER_KEY}',

    'HTTP-Referer': '<YOUR_SITE_URL>',

    'X-OpenRouter-Title': '<YOUR_SITE_NAME>',

    'Content-Type': 'application/json',

    }

    response = requests.post('https://openrouter.ai/api/v1/chat/completions', headers=headers, json={

    'model': 'meta-llama/llama-3.3-70b-instruct',

    'messages': [{ 'role': 'user', 'content': f"""

    You are a sermon writing assistant. Someone has written this sermon with a {tone} tone:
    {sermon}

    Please suggest a list of Bible verses that would be relevant to this sermon, and that would fit the tone.
    Please reply with ONLY a JSON object with this format, nothing else:
    {{
        "verses": [
            {{
                "book": "JHN",
                "chapter": 3,
                "start_verse": 16,
                "end_verse": 18
            }},
            ...
        ]
    }}

    Use standard USFM book codes (GEN, EXO, PHP, PRO, ISA, MAT, MRK, LUK, JHN, ROM, PSA, etc.). Philippians is PHP, not PHI.
    """}],

    'provider': {

        'sort': 'throughput',

    },

    })

    data = response.json()
    result = json.loads(data['choices'][0]['message']['content'])

    print()
    print("===SUGGESTION RESPONSE===")
    print(result)
    print()
    print(result['verses'])
    print("===END RESPONSE===")
    print()

    return JsonResponse(result)



@csrf_exempt
def get_verse_info(request):
    book = request.GET.get('book', 'JHN')
    chapter = request.GET.get('chapter', '3')
    start_verse = request.GET.get('start_verse', '16')
    end_verse = request.GET.get('end_verse', '18')
    if start_verse == end_verse:
        verse_id = f"{book}.{chapter}.{start_verse}"
    else:
        verse_id = f"{book}.{chapter}.{start_verse}-{end_verse}"

    url = f"https://api.youversion.com/v1/bibles/3034/passages/{verse_id}"
    res = requests.get(url, headers={"X-YVP-App-Key": YV_KEY}).json()

    print()
    print("===VERSE INFO RESPONSE===")
    print(verse_id)
    print()
    print(res['content'])
    print("===END RESPONSE===")
    print()

    return JsonResponse(res, status=200)

@csrf_exempt
def get_full_chapter(request):
    book = request.GET.get('book', 'JHN')
    chapter = request.GET.get('chapter', '3')

    url = f"https://api.youversion.com/v1/bibles/3034/passages/{book}.{chapter}"
    res = requests.get(url, headers={"X-YVP-App-Key": YV_KEY}).json()

    print()
    print("===FULL CHAPTER RESPONSE===")
    print(f"{book}.{chapter}")
    print()
    print(res['content'])
    print("===END RESPONSE===")
    print()

    return JsonResponse(res, status=200)
