# ytbeforeai-config

Live operator configuration for the **YTbeforeAi** Chrome extension.

The extension polls `config.json` in this repo every 6 hours (or instantly when a user clicks **refresh** in the popup). Any change you commit here propagates to every installed user with no rebuild and no Chrome Web Store review.

**Raw URL the extension fetches:**
`https://raw.githubusercontent.com/albatros827/ytbeforeai-config/main/config.json`

---

## Schema

```jsonc
{
  "schemaVersion": 1,            // must match what the shipped extension understands
  "killSwitch": false,           // true = disable filtering globally
  "message": null,               // optional banner shown in every popup
  "minExtensionVersion": "1.0.0",// informational; not enforced
  "adapters": {
    "youtube": {
      "enabled": true,           // false = pause YouTube filtering
      "itemSelector": null,      // null = use the version baked into the extension
      "textSelector": null       // null = use the version baked into the extension
    }
  }
}
```

`null` selector values fall back to the defaults in `src/adapters/youtube.js`. Setting a string here **completely replaces** the default — so when overriding, include both the new YouTube components *and* the existing ones you still want to match.

---

## Operator playbook

### Kill switch
Something is badly broken; stop filtering for everyone.
```jsonc
{ "killSwitch": true, /* ... */ }
```
Users who already have the popup open will see "Filtering temporarily disabled by operator." within 6 hours, or immediately if they hit refresh.

### Broadcast a message
```jsonc
{ "message": "We fixed the sidebar bug — open the popup and click refresh.", /* ... */ }
```

### Patch a YouTube selector after a markup change

1. Open YouTube DevTools on a card that's leaking through.
2. Find the outermost tag of the card (e.g. `yt-new-thing-view-model`).
3. Grab the existing default from the shipped extension's `src/adapters/youtube.js` → `DEFAULTS.itemSelector`.
4. Append the new tag to that list and put it here:

```jsonc
"adapters": {
  "youtube": {
    "itemSelector": "ytd-rich-item-renderer,ytd-video-renderer,ytd-grid-video-renderer,ytd-compact-video-renderer,ytd-reel-item-renderer,ytd-playlist-video-renderer,ytd-radio-renderer,ytd-compact-radio-renderer,ytd-movie-renderer,yt-lockup-view-model,ytm-shorts-lockup-view-model,yt-new-thing-view-model"
  }
}
```

5. Commit. Done.

### Pause a single site
```jsonc
"adapters": { "youtube": { "enabled": false } }
```

---

## Safety

- The GitHub Action in `.github/workflows/validate.yml` runs on every push and validates the JSON against the schema. **A malformed config will fail CI and you'll know before users see it.**
- The extension also validates `schemaVersion` and ignores configs it doesn't understand — older builds won't crash on a newer schema.
- If the fetch fails for any reason, the extension keeps using the last good config it cached. There is no "no config = broken" state.

## Bumping `schemaVersion`

Only bump if you ship a new extension version that introduces a config field older versions don't understand:

1. Ship the new extension version with `schemaVersion: 2` understood in `src/core/config.js`.
2. Wait until most users have updated.
3. Then bump `schemaVersion` here.

Older installs will store a "unsupported schemaVersion" notice and keep using their cached config.
