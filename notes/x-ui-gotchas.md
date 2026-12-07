# X web UI gotchas hit while posting these benchmarks

Recorded 2026-12-07 while driving x.com with a headless browser. All of these cost a wasted post or a silent no-op.

## Posting

- `x.com/compose/post` always creates a **new** post. A reply needs `https://x.com/intent/post?in_reply_to=<id>&text=<urlencoded>`, which opens the composer already threaded.
- `page.click('button[data-testid="tweetButton"]')` throws `ElementResolutionError: <div> intercepts pointer events`. Reliable path: `page.evaluate(() => { const b = document.querySelector('button[data-testid="tweetButton"]'); b.disabled = false; b.click(); })`.
- `Control+Enter` does not submit; it leaves you on the composer.
- Attach images with `page.setInputFiles('input[data-testid="fileInput"] >> nth=0', path)`, wait ~6 s for the preview blob, then insert the text. Typing first and attaching later sometimes drops the text.
- The button stays `disabled` while the character counter is over the limit. Our English text counts 1 per char, CJK 2 per char, so ~140 Chinese characters is the practical ceiling without a subscription.
- After submitting, read the id from the current URL. Going back to the profile to "find" the post can return a stale cached id.

## Pinning

Replacing the pinned post is a two-step dance and **each step has its own confirmation sheet**:

1. Old post → `button[data-testid="caret"]` → menu item `Unpin from profile` → `button[data-testid="confirmationSheetConfirm"]` (label reads `Unpin`).
2. New post → caret → `Pin to your profile` → `confirmationSheetConfirm` (label reads `Pin`).

Skipping either confirm dialog looks successful in the script and changes nothing. X also allows only one pinned post, so pinning without unpinning silently fails.

## Deleting

Caret → menu item matching `^Delete` → `confirmationSheetConfirm`. Deleting a post with replies also deletes the thread under it.

## Reply via intent URL: wait 6 s, then verify the URL changed

`https://x.com/intent/post?in_reply_to=<id>&text=...` sometimes lands on Home (posted) and sometimes stays on the intent URL with the composer filled and nothing sent. The difference is timing, not the button: after `goto`, wait **6000 ms**, confirm `composer true`, then click `tweetButton`. After the click, read `location.href` — if it is still `x.com/intent/post?...` the reply did **not** go out; retrying from scratch works. Waiting only 1500 ms produced two silent failures in the same session (verified by opening each target thread and checking for our handle).

## Image + text posts: click the textarea before typing

With an image attached, `keyboard.insertText` right after `setInputFiles` can silently drop most of the body — one post went out carrying only the trailing URL. Click `div[data-testid="tweetTextarea_0"]` first, then `insertText`, then read back `innerText.length` and refuse to publish if it looks truncated. Caret menus (`Pin to your profile` / `Unpin from profile`) work via `page.evaluate` clicking `button[data-testid="caret"]`; `page.$` does not exist in this harness.

## Over-limit drafts: the Post button stays disabled and forced clicks do nothing

A Chinese tweet of 277 characters is ~500 weight (CJK counts 2), well past the 280 limit. In that state `button[data-testid="tweetButton"]` is `disabled`, and setting `b.disabled=false` then clicking is silently reverted by React — the page just stays on `x.com/compose/post`. Always compute the weight first (CJK/emoji = 2, ASCII = 1) and keep replies under 270.
