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

## Content pattern (updated: reach first)

**Mix per week on Instagram:** 4 reels + 1 carousel. Single images only when there is nothing better.

**Every reel (hook rules, after the first reel had a 100% skip rate)**
- Frame 1 shows the full hook instantly: huge, high-contrast text, no fade-in. A bright gold background works for the hook frame.
- The hook names a specific moment the viewer recognises ("Stop saying 'just checking in'"), never an abstract idea ("Confusion is expensive").
- Something changes within the first second: a strike-through, a cut, a slow zoom.
- 7 to 9 seconds. The last line points back to the start so the reel loops.
- Trending audio added in the app.
- Built to be sent: end with a line like "Send this to someone who..." (DM sends are the strongest signal for reaching new people).
- Caption names the topic in plain words (search) + 3 to 5 niche hashtags.

**Reel formats (rotate)**
1. "Stop saying X. Say Y." (sales and business scripts)
2. Myth vs truth
3. POV / relatable moment ("POV: the client says 'send me a proposal'")
4. 3-step framework
5. "Save this before your next meeting / interview / negotiation"

**Carousel (for saves):** 6 to 8 slides, one idea per slide, last slide asks for a save.

**Daily routine (by hand, about 20 minutes)**
- Reply to every comment in the first hour after posting.
- Leave useful comments on 10 accounts in the same niche.

**Source material:** the expertise in the CV is the base for topics (skills, industries, lessons). Never use anything from it that could identify a person: no employer names, job titles, dates, projects, places or numbers that can be traced.

**Judge results after 3 weeks** of this pattern, not after single posts.

## Growth roadmap (Instagram)

| Stage | Main levers |
|---|---|
| 0 to 200 followers | 4 reels a week with trending audio; reply to every comment in the first hour; 10 useful comments a day on niche accounts; Instagram Stories daily (polls and questions) to warm up followers; profile optimised (name field with keywords, clear bio, pinned best 3 reels) |
| 200 followers | **Trial reels** unlock (public professional account, 200+ followers, eligible for recommendations): post every new hook as a trial first, share to followers only if it performs |
| 200 to 1,000 | Repeat the formats that win; collab posts with small accounts in the same niche (brand-only, no faces); carousels that answer common questions for saves |
| 1,000+ | Broadcast channel for loyal followers; lead magnet (free checklist via DM keyword) |

Check **Settings > Account Status** monthly: an account that is not eligible for recommendations loses reach to non-followers and trial reels.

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
