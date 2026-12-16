# माँ जी और बाबू – रोज़ की रील बनाने का तरीका

## 1. सोचो (ट्रेंड + पिछला प्रदर्शन)
- Windsor (instagram, account 17841467839732235) से पिछली रील्स के views/likes/shares देखो (पहले get_fields, फिर get_data)। जो चला, वैसा और बनाओ।
- WebSearch से आज का ट्रेंड देखो: भारत में बच्चों और परिवारों में क्या चल रहा है (मौसम, त्योहार, स्कूल, परीक्षा, छुट्टियाँ, वायरल मीम, कार्टून, गेम)।
- दर्शक: बच्चे और परिवार। कहानी बच्चों के लिए साफ़-सुथरी: कोई गाली, मार-पीट, डर, रोमांस या बड़ों वाली बात नहीं। चप्पल सिर्फ़ उठाने का मज़ाक, मारना नहीं। पिछले एपिसोड (episodes.md) दोहराने नहीं।

## 2. स्क्रिप्ट (episode.json)
- फॉर्मूला: बाबू शरारत/बहाना/शेखी करता है, माँ जी उससे भी ज़्यादा शरारती निकलकर पलट देती हैं।
- पहली लाइन में ही हुक। 6-8 छोटी लाइनें, कुल बोलना ~18-22 सेकंड। आख़िरी लाइन माँ जी का पंच।
- `tool/episode_example.json` जैसा बनाओ। who: "M" या "B"; dir: आवाज़ की दिशा, जैसे "[शरारत से]"।
  - माँ जी के पोज़ (me): normal, eyebrow, hip, angry (angry में हाथ में चप्पल)
  - बाबू के पोज़ (be): smug, shy, sad, defiant, scared
  - आख़िरी लाइन: me "angry", be "scared"।
- stamp1/stamp2: आख़िर में पीला ठप्पा (छोटा, मज़ेदार)।
- subtitle: "एपिसोड N · नाम"। caption में "ये वीडियो अपनी मम्मी को भेजो!" और "माँ जी और बाबू को फॉलो कीजिए, कल की कहानी के लिए!" + 5-6 हैशटैग (#maajiaurbabu पहला)। title: "माँ जी और बाबू | … 😂 #shorts"।

## 3. आवाज़ (ElevenLabs, model eleven_v4, generations_count 1)
- माँ जी: voice_id wSMP2ehaozb5I36yi8vg — बाबू: voice_id psk8YLODv4ETdKheNwwz
- हर लाइन अलग से creative_generate_speech, prompt = "dir + टेक्स्ट"। कभी दोबारा मत चलाओ (हर कॉल क्रेडिट काटती है)। "busy" आए तो एक मिनट रुककर एक बार और।
- creative_get_generations से preview_url लो, curl से mp3, फिर `ffmpeg -i x.mp3 -ar 44100 -ac 1 lNN.wav` (l01, l02 … लाइनों के क्रम से)। outro अपने आप tool/audio/outro.wav से आता है।

## 4. वीडियो
- ज़रूरत: ffmpeg, और `pip install --break-system-packages pillow numpy opencv-python-headless fonttools` (Pillow में raqm होना चाहिए)।
- `python3 tool/make_video.py EP.json AUDIO_DIR OUT.jpg stills` से झलक देखो (बबल चेहरे पर न चढ़े), फिर `python3 tool/make_video.py EP.json AUDIO_DIR OUT.mp4`।

## 5. पोस्ट
- videos/epNN.mp4 में रखो, commit + push (main)। लिंक: https://raw.githubusercontent.com/vickycobextiger/maaji-babu/main/videos/epNN.mp4
- Instagram: instagram_create_video_post, account 17841467839732235, is_ai_generated true, share_to_feed true।
- YouTube: youtube_upload_video, account 207458, public, category_id 23, made_for_kids true। मुफ़्त प्लान: दिन में 1 अपलोड।
- episodes.md में एक लाइन जोड़ो (तारीख, नाम, ट्रेंड, Instagram media id, YouTube लिंक), commit + push।
