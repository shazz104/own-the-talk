# Own The Talk: content strategy and rules

## Hard rules (never break these)
1. **Anonymous, always.** Never use any real person's name anywhere: captions, images, alt text, hashtags, file names, commit messages or emails. Speak only as the brand, "Own The Talk".
2. **Never signal job seeking.** Never write "open to work", "open for work", "#OpenToWork", "looking for opportunities", "available for hire", "hire me" or anything with the same meaning, on any platform.
3. **No faces, no personal details.** No photos of people behind the brand, no locations, employers, job titles or personal stories that could identify them.
4. **Approval first.** Nothing is published without approval given the day before.
5. **LinkedIn and X never link to the brand.** No "Own The Talk", "@ownthetalk", logo, brand colours or "Talk Up" on LinkedIn or X, in text or images. They use their own unbranded images (`share_image`) in a different look (light background).
6. **No pill or badge labels** on post images. Use the small kicker line above the headline instead.

`scripts/post_social.py` blocks any post that breaks rules 1, 2 or 5 automatically.

## Platform goals

| Platform | Goal | What to post | Posting |
|---|---|---|---|
| **Instagram** | Build the brand | Branding, business and life lessons; Talk Up series; reels | Automatic, every 2 days at 7:00 PM IST |
| **LinkedIn** | Show business strategy thinking, so the right people notice the expertise and reach out | Business strategy only: growth, sales strategy, pricing, positioning, decision making, lessons from markets and trends | By hand, from the emailed copy |
| **X** | Network | Short takes, questions to the audience, replies and threads that start conversations | By hand, from the emailed copy |

### LinkedIn: how the expertise gets noticed (without asking for work)
- Write like an operator: a clear point of view, a framework, a real-world example.
- Show depth through analysis of trends (rates, AI, markets), not through talking about yourself.
- End with a question that invites discussion from senior people, not a call to "connect for opportunities".
- Life and mindset posts are **not** posted on LinkedIn.

### X: how to network
- One sharp idea per post, under 280 characters.
- Ask questions and reply to others in business, sales and startup conversations.
- Turn the best Instagram ideas into short threads.

## Voice
- Direct, calm, practical. No hype, no emojis in headlines.
- "You" focused. The brand speaks; no "I" stories.
- Every post gives one idea the reader can use the same day.

## Look
- Colours: deep green-charcoal background, cream text, gold highlight, emerald kicker line.
- Font: Montserrat.
- Logo: TT inside the emerald O ring.

## Post file format
```
date: 2026-12-14
approved: no
image: assets/posts/04-topic.png
share_image: assets/share/04-topic.png
x: Short version for X (under 280 characters)

Instagram caption...

---linkedin---

LinkedIn version, business strategy angle (leave this section out to skip LinkedIn)
```
