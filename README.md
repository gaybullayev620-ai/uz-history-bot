# Uzbek AI Reels Bot

Gemini yordamida qiziqarli o'zbekcha mavzular va 35-45 soniyalik ssenariylar yaratadi, Cloudflare AI rasm yoki Pixabay videolaridan 9:16 Reels tayyorlaydi, Sardor ovozida gapirtiradi va Instagram'ga joylaydi.

## Nimalar bor?
- Turli yo'nalishlardan avtomatik mavzu tanlash; ishlatilgan mavzular takrorlanmaydi.
- Kuchli boshlanish (hook), qisqa jumlalar, muntazam qiziqish uyg'otadigan faktlar va yakuniy savol.
- O'zbekcha `uz-UZ-SardorNeural` ovozi; Gemini TTS ishlamasa Edge TTS zaxira bo'ladi.
- Cloudflare AI rasmlari, ishlamasa Pixabay videolari.
- 1080x1920 vertikal video.
- Meta API orqali to'g'ridan-to'g'ri Reels joylash; Meta sozlanmagan bo'lsa Upload-Post zaxira yo'li.
- Instagram professional akkauntining so'nggi media statistikasi olinadi. Keyingi ssenariylar bu natijalardan yumshoq signal sifatida foydalanadi.
- Statistik ma'lumotlar video yaratishni to'xtatmaydi: Meta ruxsati yoki token bo'lmasa, bot video yaratishda davom etadi.

## GitHub Actions Secrets

Repository → Settings → Secrets and variables → Actions → New repository secret.

Majburiy:
- `GEMINI_API_KEY`
- `PIXABAY_API_KEY`

AI rasm yaratish uchun (ixtiyoriy, bo'lmasa Pixabay video ishlatiladi):
- `CLOUDFLARE_API_TOKEN`
- `CLOUDFLARE_ACCOUNT_ID`

### Instagram — tavsiya etilgan rasmiy Meta API yo'li
Instagram akkaunt Business yoki Creator (Professional) bo'lishi, Meta ilovaga ulangan bo'lishi va kerakli ruxsatlar berilgan bo'lishi kerak.

Secrets:
- `INSTAGRAM_USER_ID` — Instagram professional account ID.
- `INSTAGRAM_ACCESS_TOKEN` — Meta ilovadan olingan access token.

Variables (ixtiyoriy):
- `META_GRAPH_API_VERSION` — Meta ilovangda qo'llab-quvvatlanadigan Graph API versiyasi. Bo'sh bo'lsa `v26.0` ishlatiladi.

Unified Login konfiguratsiyangda ilovaga mos Instagram ruxsatlari, jumladan kontent joylash va statistikani o'qish ruxsatlari yoqilgan bo'lishi kerak. Tokenni hech qachon kodga, README'ga yoki chatga yozma; faqat GitHub Secrets ichiga joyla.

Agar Meta API ma'lumotlari bo'lmasa, bot Upload-Post yo'lidan foydalanishi mumkin:
- `UPLOAD_POST_API_KEY`
- `UPLOAD_POST_USER`

Meta rasmiy API yo'li Upload-Post vositachisiga bog'liqlikni kamaytiradi, ammo Instagram/Meta nashr limitlari, ruxsatlar va token muddati baribir amal qiladi. Hech bir API cheksiz yoki kafolatlangan joylashni va'da qilmaydi.

## Ishga tushirish
1. GitHub Actions → Daily Uzbek Reels → Run workflow.
2. Dastlab `dry_run=true` qilib sinov qil: video tayyorlanadi, Instagram'ga joylanmaydi.
3. `output/reels.mp4`, `output/script.json`, `output/sources.txt` va `output/instagram_insights.json` fayllarini Artifacts bo'limidan tekshir.
4. Video, faktlar va caption to'g'ri bo'lsa, `dry_run=false` bilan ishga tushir.

Rejalashtirilgan ishga tushirish: har kuni Toshkent vaqti bilan 11:00.

## Muhim
- Instagram statistikasi faqat o'zing ulangan professional akkaunting ma'lumotlaridan olinadi; boshqa odamlarning yopiq statistikasi olinmaydi.
- Statistikalar kechikishi yoki ayrim metrikalar Meta tomonidan berilmasligi mumkin.
- Avtomatik yaratilgan tarixiy/ilmiy faktlarni joylashdan oldin tekshirish kerak.
- Meta API ishlashi uchun Instagram akkaunt turi, token, account ID va ruxsatlar to'g'ri bo'lishi shart.
