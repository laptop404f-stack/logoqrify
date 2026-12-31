from groq import Groq
import json, os, re,requests,base64,random,time

groq_api_key = os.getenv("GROQ_API_KEY") or os.getenv("groq_api_key") or os.getenv("qroq_api_key")
cf_acount_id = os.getenv("cf_acount_1")
cf_barear_token = os.getenv("cf_barear_1")
imgbb_key = os.getenv("imgbb_api_key")

client = Groq(api_key=groq_api_key)
pages = json.load(open("pages.json", "r", encoding="utf-8")) if os.path.exists("pages.json") else {}

for i in range(20):
    try:
        base = ["qr code for ","free qr code ","wifi qr ", "qr code generator ", "logo qr "," whatsapp qr ","qr code with logo ","create qr code ","make qr code ","custom qr code "]
        serch = random.choice(base) + random.choice("abcdefghijklmnopqrstuvwxyz")
        response = requests.get("https://google.com/complete/search",params={"client": "firefox","h1":"en","gl":"us", "q": serch},timeout=15)
        suggestion = response.json()[1]
        real_kw = random.choice(suggestion)
  
        purane_links = list(pages.keys())[-30:]

        prompt = f"""You are an SEO expert for 'LogoQRify' (a free custom QR code generator with logo and colors, no signup).
        Already used: {purane_links}
        Step 1: Look at "{real_kw}". If it is already a clean English keyword related to creating/using QR codes for our site 'logoQRify' (like 'make qr code google maps' or 'qr code for products'), keep it EXACTLY as it is! ONLY edit or replace bad word if it contains a competitor brand name (like Adobe, Monkey, Canva, Kotlin, Reddit) or non-English/URDU words (like kya, matlab).
        Step 2: Return ONLY valid JSON with these exact keys:
        "keyword": "3 to 5 words clean keyword",
        "title": "SEO title under 60 chars",
        "desc": "write a complete, engaging 155-to-165 character SEO meta description with action words for this exact QR code tool",
        "article": "350-to-400 words practical guide matching ONLY our features (Link, Wi-Fi, WhatsApp, Phone, Text, Custom Colors, Center Logo, (PNG,JPG,SVG,PDF) download)",
        "img_prompt": "Think creatively about the exact keyword above and write a completely unique, realistic 25-word DSLR photography prompt showing a real-world scene where that specific QR code is used (do NOT repeat objects; invent a fresh scene for every keyword—such as a smartphone WhatsApp chat screen, cozy cafe Wi-Fi wooden table tent, retail shop payment counter acrylic standee, luxury matte business card, restaurant leather menu folder, wedding invitation card, gym membership pass, product packaging box, event concert wristband, storefront glass sticker, laptop lid decal, delivery parcel box, hotel room keycard holder, real estate yard sign, or classroom poster) featuring a crisp custom QR code with center logo, natural depth of field, studio lighting, no text clutter, no watermarks",
        "faqs": [{{"q": "question", "a": "answer"}}, ... 5 FAQs total]"""

        res = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "user", "content": prompt}],reasoning_effort="low",max_tokens=2500)
        raw = (res.choices[0].message.content)
        clean_jason = raw[raw.find("{"):raw.rfind("}")+1]
        data = json.loads(clean_jason)

        slug = re.sub(r'[^a-z0-9]+', '-', data["keyword"].lower()).strip('-')
        if slug in pages:
            print("Duplicate mila, dubara koshish:", slug)
            continue

        os.makedirs("static/banners", exist_ok=True)
        img_prompt = data.pop("img_prompt", f"Realistic photo of {data['keyword']} on a smartphone")
        cf_url = f"https://api.cloudflare.com/client/v4/accounts/{cf_acount_id}/ai/run/@cf/black-forest-labs/flux-1-schnell"
        res_img = requests.post(cf_url, headers={"Authorization": f"Bearer {cf_barear_token}"}, json={"prompt": img_prompt})
        time.sleep(10)
        data["image"] = ""
        if res_img.status_code == 200 and "result" in res_img.json():
            b64 = res_img.json()["result"]["image"]
            imgbb = requests.post("https://api.imgbb.com/1/upload",data={"key": imgbb_key , "image": b64})
            data["image"] = imgbb.json()["data"]["url"]
                  
        related = random.sample(purane_links, min(4, len(purane_links)))
        data["article"] += "\n\nRelated QR Code Tools:\n" + "\n".join([f" {s.replace('-', ' ').title()}: https://logoqrify.pythonanywhere.com/qr/{s}" for s in related])
        
        pages[slug] = data

        with open("pages.json", "w", encoding="utf-8") as f:
            json.dump(pages, f, indent=2, ensure_ascii=False)
        print("Naya page ban gaya:", f"http://127.0.0{slug}")
        idx_url = "https://api.indexnow.org/indexnow"
        page_link = "https://logoqrify.pythonanywhere.com/qr/" + slug
        requests.post(idx_url, json={"host": "logoqrify.pythonanywhere.com","key": "logoqrifyindexnow2026","urlList": [page_link]}, timeout=10)
    except Exception as error:
        print("Error: ",error)
