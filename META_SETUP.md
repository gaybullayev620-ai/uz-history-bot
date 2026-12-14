# Meta Instagram + AI analytics integration (staged)

This branch adds the first integration modules without changing the live workflow.

## What is included
- `meta_instagram.py`: create/publish Reels using Meta's official Graph API and collect Reel Insights.
- `performance_ai.py`: ask Gemini to summarize Reel performance and produce future-content guidance.

## Required setup (not configured yet)
1. Create a Meta developer app using the account owner's eligible/authorized details.
2. Configure the Instagram Graph API / Facebook Login product and request the permissions Meta currently requires for publishing and insights.
3. Obtain a Page access token through the official authorization flow. Do not paste tokens into chat or commit them.
4. Store secrets in GitHub Actions:
   - `IG_USER_ID`
   - `META_ACCESS_TOKEN`
   - existing `GEMINI_API_KEY`
5. Reels publishing needs a publicly reachable HTTPS MP4 URL. The current renderer writes to `output/reels.mp4`; this branch does not yet upload that file to object storage. Configure a private bucket and a short-lived/public fetch URL before enabling publishing.

## Important
- The modules are not wired into `main.py` or the scheduled workflow yet.
- Keep the existing Upload-Post workflow unchanged until Meta authorization, storage upload, and a dry-run test all succeed.
- Meta API permissions, metric names, publishing limits, and account eligibility can vary. Verify them in the app dashboard and current Meta documentation.
- Never commit access tokens, app secrets, or bucket credentials.
