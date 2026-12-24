# पप्पू का घर – रोज़ की रील बनाने का तरीका

"माँ जी और बाबू" सीरीज़ 2026-12-24 को यूज़र के कहने पर बंद हुई (पुराना तरीका: RUNBOOK_maaji_babu_old.md)। अब माँ जी और बाबू को किसी एपिसोड में मत लाना।

## 1. कहानी का मूड
- पप्पू: कंगाल पर बेफ़िक्र, हर बात एकदम सीरियस चेहरे से बोलता है। हँसी उसकी शांति से निकलती है।
- फॉर्मूला: हर दिन कोई पप्पू के घर कुछ लेने आता है (चोर, किराया माँगने वाला मकान मालिक, लोन रिकवरी वाला, पड़ोसी) और उल्टा खुद फँसकर या कुछ देकर जाता है। आख़िरी लाइन में पप्पू का ट्विस्ट।
- माँ-बेटे वाली डाँट, चप्पल, नहाना, होमवर्क जैसे पुराने मज़ाक नहीं। मेहमान और ट्विस्ट रोज़ बदलो। episodes.md देखो, दोहराना नहीं।
- परिवार के लिए साफ़: गाली, मार-पीट, डर, शराब, अश्लीलता, धर्म/जाति/राजनीति या असली लोगों पर मज़ाक नहीं।
- पिछली रील्स का प्रदर्शन (Windsor: get_fields, फिर get_data) और आज का ट्रेंड (WebSearch) देखो। ट्रेंड तभी डालो जब कहानी में सहज बैठे।

## 2. स्क्रिप्ट (episodes/pappuNN.json) – नमूना: episodes/pappu01.json
- 6-8 छोटी लाइनें, बोलने में ~20-25 सेकंड। पहली लाइन में हुक।
- who: "P" (पप्पू) या "G" (मेहमान)। dir: आवाज़ की दिशा।
- p (पप्पू का पोज़): deadpan, smirk, sad, shock, phone
- g (मेहमान का पोज़): normal, shock, sad, cry (हाथ में 500 का नोट), angry, smirk, gone (चला गया)
- guest: chor, malik, recovery, padosi। guest_name: नाम का टैग। scene: night या day
- एक लाइन बबल में ज़्यादा से ज़्यादा 3 पंक्तियों में आए। stamp1/stamp2: आख़िरी ठप्पा।
- subtitle: "एपिसोड N · नाम"। title: "पप्पू का घर | … 😂 #shorts"। caption में "ये वीडियो अपने कंजूस दोस्त को भेजो!" और "पप्पू के घर कल कौन फँसेगा? फॉलो कीजिए!" + 5-6 हैशटैग (#pappukaghar पहला)।

## 3. आवाज़ (ElevenLabs, model eleven_v4, generations_count 1)
- पप्पू: e7ZLhtmSbbkWc2nP51X6 — मेहमान: wDWBkGduwZWh8SMaxiZ2
- हर लाइन अलग creative_generate_speech से, prompt = "dir + टेक्स्ट"। दोबारा मत चलाओ (हर कॉल क्रेडिट काटती है)। "busy" आए तो एक मिनट रुककर एक बार और।
- creative_get_generations से preview_url, curl से mp3, फिर `ffmpeg -i x.mp3 -ar 44100 -ac 1 lNN.wav` (l01, l02 …)। outro अपने आप tool/audio/outro_pappu.wav से आता है।

## 4. वीडियो
- `pip install --break-system-packages pillow numpy opencv-python-headless fonttools` (Pillow में raqm होना चाहिए), और ffmpeg।
- `python3 tool/make_pappu.py EP.json AUDIO_DIR OUT.jpg stills` से झलक देखो, फिर `python3 tool/make_pappu.py EP.json AUDIO_DIR OUT.mp4`।

## 5. पोस्ट
- videos/pappuNN.mp4 में रखो, commit + push (main)। लिंक: https://raw.githubusercontent.com/vickycobextiger/maaji-babu/main/videos/pappuNN.mp4
- Instagram: instagram_create_video_post, account 17841467839732235, is_ai_generated true, share_to_feed true।
- YouTube: youtube_upload_video, account 207458, public, category_id 23, made_for_kids true। मुफ़्त प्लान: दिन में 1 अपलोड।
- episodes.md की "पप्पू का घर" तालिका में लाइन जोड़ो/भरो, commit + push।
