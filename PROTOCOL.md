# DX protocol 2 — decentralized X over GCFS

> Status: **simplified design (A94–A185), implemented in [public/index.html](public/index.html), tested on-chain
> on the custom namespace `dx_test1`** (2026-12-08). No open decisions (§12).
> `dx` is the production namespace; every other namespace is custom (A11). On-chain tests use a custom one.
> Owner rules live in [AGENTS.md → Anchors](AGENTS.md#anchors) and win over anything in this file.

## 0. Goal and design rule

DX only ever needs **GameChanger Wallet** (each user writes only their own disks) and **a GCFS web server**
(direct reads, `/search/`, layer history). No indexer, backend, database or relay (A19).

**File URIs are the single source of truth for unicity (A168).** Handles, posts, replies and future entities are
identified by their GCFS file URI (or its hash), which pins the protocol, the policyId, the namespace/assetName, the
app, the version, the file and sometimes its content. Inside a file's content a URI may be serialized in a shorter
form a client can rebuild, but identity always comes from the URI.

**Few moving parts, one source of truth per fact (A94):**

| Fact | Its only source |
|---|---|
| Author | the policyId in the file's URI |
| Kind (protocol files) | the file extension |
| Creation time | posts/replies: the time tokens in the name (to the minute); `createdAt` only orders files inside one minute. Actions: `updatedAt` in the file (A103) |
| Post identity | the post's URI, bound to its first content by FILE_HASH |
| What an action or reply targets | TARGET_HASH in the name; the `target` URI in the content must hash to it (A105) |
| Action state | the action file: `{target, updatedAt}` = on, `{}` = deleted (A103–A105) |
| Handle | the content of `dx/v2/dx.handle` |
| Account identity | the handle file URI `gcfs://<policy>.<ns>@latest://dx/v2/dx.handle`, one per namespace; a policyId is its short form, rebuilt into that URI (active namespace) before anything is derived from it (A171) |
| Mentioned account | the `@<policyId>` in the text (A169, §4.3.1) |
| An uploaded file (image, article) | its own file, named by the hash of its bytes (§2.1, A131) |

### Glossary
| Term | Meaning |
|---|---|
| Disk | A GCFS file system: `policyId` + `assetName` |
| Layer | One write to a disk, readable forever at `/gcfs/<p>/<asset>/<n>/<path>` |
| URI | `gcfs://<policyId>.<assetName>@latest://<path>`, exact form in §4.2 |
| `ns` | namespace = the stable disk's assetName. `dx` is the production namespace; every other valid name is a custom one typed in Settings (A11) |
| Family | the disks of a namespace: `<ns>` and `<ns>.<N>` |
| User key | TARGET_HASH of a user's handle URI `gcfs://<policy>.<ns>@latest://dx/v2/dx.handle` |
| Identicon | the small three-color pattern next to a handle, drawn from the handle file URI (§4.3.2, A171) |
| E*, X*, I*, D* codes | items from the owner's review rounds; the binding text is the anchor each one cites. Open D items are in §12 |

---

## 1. Verified GCFS facts

| Fact | Source |
|---|---|
| Read `/gcfs/<policy>/<asset>/latest/<path>`; history `/<n>/` (0-based); past the last layer → 404 | live |
| Layer history works: disk `90bf…05db.dx.disk_test` answers 200 on `/0/`…`/5/` and 404 on `/6/`. Probe with the browser's default cache (a `no-cache` listing is rebuilt in 8–13 s) | live 2026-12-04 |
| A path read at layer `n` returns the file as merged at that layer, so layers that didn't touch the file repeat its bytes | live |
| Search ANDs filter objects: `keyWord`, `fileName` (exact, case-sensitive), `assetName` (exact), `policyId`, `fingerprint`, `fileHash` (SHA-512), `absPath`. No OR, no paging, no count-only, ~150 B per result | live + owner |
| Search answers carry `Cache-Control: max-age=3600`; CORS `*` | live |
| A search answer is `{items, count}`. No cap on the number of hits was seen (largest answer tested: 31 items). `absPath` matches the exact path only (no folder prefix). A `policyId`-only search lists every file of that identity on every disk of every namespace | live 2026-12-05 |
| The server keeps its own cache of reads. A request with `Cache-Control: no-cache` or `Pragma: no-cache` gets the current disk; `Cache-Control: max-age=0` (what a browser `cache:"no-cache"` fetch sends) can still get the cached answer. Example: a removed `dx/profile` answered 404 to `no-cache` and 200 (old bytes) to `max-age=0` | live 2026-12-05 |
| Names may not contain `+ / \ ? < > ( ) : * \| " ! # $ % ^ = &`, U+0000–001F, U+0080–009F | owner |
| Keywords: name lowercased, split at dots (extensions keep their dot, e.g. `.like`) and at any character outside `[0-9a-z.!?@#$]`. So keyword characters are `[0-9a-z@]`, and `-` separates them | owner + live |
| Folder names are not keywords. Long tokens (65 chars) work | live |
| Two-character keywords work (`[{"keyWord":"00"}]` found 17 files). A keyword-only search also returns other apps' files with that keyword, sometimes the same address twice, so every hit passes §3 and §4.5 | live 2026-12-08 |
| A keyword longer than 16 characters also matches its last 16 characters: searching a 16-char hash `T` returns `…-q<T>.post` quote posts, and a user key `K` returns `…-m<K>-…` mention posts. DX drops those hits (§6.2) | live 2026-12-07 |
| `fileHash` = SHA-512 of the bytes, same on any disk, and matches **latest content only** (an overwritten file's old hash → 0 hits) | live |
| Zero-byte files can't be written; a 1-byte file works | owner |
| DX always writes with `noAppend:false` (merge; `true` is destructive), `noIndexFileData:false` (needed by `fileHash`, A74) and `noIndexFileNames:false` (needed by keywords) | owner |
| Overwrite = new datum at the same path; identical datums are reused; deletion is coming as omission of the entry | owner |
| One script may call `buildFsTxs` several times and sign + submit all txs in one approval (A75) | owner |
| Header ≈ 1.4 KB + Σ(~142 B per entry + ~110 B per kept entry + name) + ~10 B per keyword label | measured |
| Official wallet message ≤ ~4 040 chars; in practice a 31 000-char link worked in Chrome (A121) | live + owner |
| The server sends each file with the type of its extension: `.webp` → `image/webp`, `.png` → `image/png`, `.jpg` → `image/jpeg`, `.svg` → `image/svg+xml`, `.html` → `text/html`; no extension → `text/plain`. v1's `dx/v1/media/*.webp` uploads on `90bf…05db.dx.disk_test` are served as `image/webp` | live 2026-12-05 |

---

## 2. Files

Seven protocol kinds, no others (A101, A102). Handle and profile live on the stable disk `<ns>`; everything else on
content disks `<ns>.N`. Uploaded files (§2.1) are not a protocol kind (A131).

| Kind | Path | Content |
|---|---|---|
| Handle | `dx/v2/dx.handle` | JSON string, e.g. `"dx_pioneer"` |
| Profile | `dx/v2/dx.profile` | JSON object |
| Post | `dx/v2/dx-<FILE_HASH>-<time>[-<tags>].post` | JSON wrapper |
| Reply | `dx/v2/dx-<TARGET_HASH>-<time>[-<tags>]-<FILE_HASH>.reply` | JSON wrapper with `target` |
| Like | `dx/v2/dx-<TARGET_HASH>-<time>.like` | `{"target":"<post URI>","updatedAt":<ms>}` or `{}` (§5.3) |
| Repost | `dx/v2/dx-<TARGET_HASH>-<time>.repost` | `{"target":"<post URI>","updatedAt":<ms>}` or `{}` |
| Follow | `dx/v2/dx-<user key>-<time>.follow` | `{"target":"<handle URI>","updatedAt":<ms>}` or `{}` |

Every protocol name starts with the segment `dx`, so one keyword finds every DX file (§6). `<time>` is the five
time tokens of §4.1; an action's `<time>` is when its file was first created and never changes (§5.3).

Examples (cameron = `90bf…05db`, posting 2026-12-04 15:42 UTC on `dx.1`):

```
post    dx/v2/dx-naodu0qk-00-00c-00c4-00c4f-00c4f42-t@@2r9c-tgcfs-cada.post
reply   dx/v2/dx-hvthfbqt1w1umkme-00-00c-00c4-00c4g-00c4g03-ma32zlqwibhiwkngj-bwhrjmpl.reply
like    dx/v2/dx-hvthfbqt1w1umkme-00-00c-00c4-00c4g-00c4g05.like
repost  dx/v2/dx-hvthfbqt1w1umkme-00-00c-00c4-00c4g-00c4g06.repost
follow  dx/v2/dx-a32zlqwibhiwkngj-00-00c-00c4-00c4g-00c4g07.follow
```
`hvthfbqt1w1umkme` = TARGET_HASH of the post's URI; `a32zlqwibhiwkngj` = cameron's user key (TARGET_HASH of
`gcfs://90bf…05db.dx@latest://dx/v2/dx.handle`). The like's content:
`{"target":"gcfs://90bf…05db.dx.1@latest://dx/v2/dx-naodu0qk-00-00c-00c4-00c4f-00c4f42-t@@2r9c-tgcfs-cada.post","updatedAt":1796400490120}`.


### 2.1 Uploaded files (A131–A133)
Avatars, banners, post images, article covers and articles are uploaded as **standalone files**, never embedded
in a JSON entity file. The same applies to any future attachment or upload. A picture picked from IPFS instead
(avatar, banner, cover; A143) is not uploaded: it stays an `ipfs://` link.

| | Rule |
|---|---|
| Path | `dx/media/<UPLOAD_HASH>.<ext>`, `UPLOAD_HASH` = `h(file bytes, 16)` (§4.2) |
| Bytes | the raw file, after the client-side resize and compression (no base64, no JSON wrapper); `UPLOAD_HASH` is taken over these bytes |
| `ext` | matches the real type, because the GCFS server picks the content type from it (§1, A132): `webp`, `jpg`, `png`, `gif` for images (checked from the bytes' signature, not the picked file's claim), `md` for articles (UTF-8 Markdown) |
| Disk | the current content disk (§3); each upload counts as one path towards the files-per-disk limit (12 by default, Settings, A156), so a save can roll it over to `<ns>.N+1` like any new file |
| Reuse | before uploading, `[{"policyId":me},{"keyWord":UPLOAD_HASH}]` as a fresh read (§6.1); the first hit that passes the URI check (§3), belongs to me and has the same path is reused, so the same bytes are never uploaded twice. Identical bytes in one save are uploaded once |
| Referenced by | its URI, from `avatar`/`banner` (§5.1) and `attach` entries (§5.2) |
| Lifetime | never overwritten (the name is the content). An edit that changes an image or article uploads a new file; the old file stays on its disk, no longer referenced |
| Failure | if any part of a change fails while the save is prepared, none of that change's uploads are sent |

- `dx/media/` is not a `dx/v<M>/` folder, so §4.5 ignores these files in every protocol query. Their only keywords
  are the hash and the extension.
- An unsynced image stays on the device (as a `data:` URI) and is uploaded at sync; an unsynced article keeps its
  Markdown in the local change. Neither form is ever written into a file.
- **Reading (A133).** A bad value drops only that field or entry, never the post (A37):
  - An image ref is loaded only into `<img>`. A `gcfs://` image must pass the URI check (§3), be on the server's
    origin, and end in `.webp`, `.jpg`, `.jpeg`, `.png`, `.gif` or `.avif` (no SVG). Readers accept these extra
    raster extensions for links typed into posts; a writer only ever creates the four of the table above.
  - An article `ref` must be an `@latest` URI that passes §3, on the server's origin, ending in `.md`. It may name
    any account's file, so a post can attach someone else's article. The text is fetched as text and rendered only
    through the article Markdown rules and sanitiser (A25, §9); it is never opened as a page.
  - An entry without a valid `ref`, an article without `title` text, or bad `w`/`h` (read as 0) is handled the
    same way: the bad part is dropped.
  - `data:` values in GCFS files are ignored (A134).
  - No download size limit (A50).

---

## 3. Identity, namespaces, disks

- **Wallet identity:** the policyId of `getMainIdentity()`; all of a user's disks share it (A4). The account identity built from it is the handle file URI (§0, A171).
- **Namespace (A11, A66):** `dx` is the production namespace. Everything else is a custom namespace, typed in
  Settings → Technical. During the beta an empty Settings field means `dx_test1` (owner order 2026-12-08). The only
  rule: it must be a valid Cardano asset name (1–32 bytes). Settings warns when a name is too long to leave room
  for extra storage disks (`<ns>.N`).
  A saved name that is no longer valid is never replaced silently: Settings shows a notice and saves are blocked
  until a valid one is chosen.
- **URI check (A99):** every URI found (search hit, `target`, `quote`, profile field, attachment) is kept
  only if its assetName is `<ns>` or `<ns>.N` (`N` = `[1-9]\d*`) of the **active** namespace. Anything else is discarded silently.
- **No manifest (A100).** Readers never need a disk list: every per-user query filters by `policyId`.
- **My disks (writer only, A167):** one fresh search `[{"policyId":me}]` (§6.1) before each save lists every path on
  every `<ns>.N` disk, plus the files this device wrote in the last 30 minutes (the search can lag). No scan, no cap.
- **Disk choice (A40, A51, A79, A167):** a path that already exists stays on its disk. A new path goes to the lowest
  disk that still has room (Settings → Technical → Files per storage disk, default 12, A156), else to the lowest
  unused `N`.
- **Before each save** the same search gives every touched disk's current paths; paths written by another device are
  merged into the local tree, so no header drops them.

---

## 4. Names

### 4.1 Time tokens (A96)
Every post, reply and action carries five tokens, UTC, each one extending the previous one. For an action
they give the time its file was first created; its state time is `updatedAt` (A103, §5.3):

| Token | Built from | Length | 2026-12-04 15:42 UTC |
|---|---|---|---|
| Y | years since 2026, base36, 2 chars | 2 | `00` |
| M | Y + month (1–12) as 1 base36 char | 3 | `00c` |
| D | M + day (1–31) as 1 base36 char | 4 | `00c4` |
| H | D + hour (0–23) as 1 base36 char | 5 | `00c4f` |
| Min | H + minute as 2 decimal digits | 7 | `00c4f42` |

`00-00c-00c4-00c4f-00c4f42` = 25 bytes for five searchable tokens.

**Why no position matches another position:**
- The five lengths (2, 3, 4, 5, 7) all differ, so a day token never equals an hour token, in any year.
- Every time token starts with a digit (`0` until 2061, `1`…`9` until 2385). Tags start with a letter.
- Hashes are 8 and 16 chars long, a length no time token has.
- A tag can still have a hash's length (`#cardanonews2026` → `tcardanonews2026`, 16 chars). §4.5's positional check
  makes such a hit harmless.

**Reader validity (hostile names):** a name is dropped unless each time token is the exact prefix of the
next, the date is real and the minute is 00–59.

**Scheduled items (A109):** a time in the future is valid. The item is not rendered until that time is
reached, so authors can schedule posts.

**Writer:** the time is the one the author picked for a scheduled item (A109); otherwise the time the
item is built for a save (a draft saved days later gets the save time, so it lands in an open month).

**Order:** by Min; inside one minute by body `createdAt` (ignored if its minute differs from Min). Actions
sort by `updatedAt`; an action whose `updatedAt` is later than now is hidden (A109).

### 4.2 Hashes (A97)
`h(s, n)` (s a string, hashed as its UTF-8 bytes) = the first 16 bytes of SHA-512 of those bytes read as a big-endian unsigned integer, mod 36ⁿ, written
in base36, left-padded with `0` to exactly `n` chars. Test vectors: `h("1", 16)` = `07emendebq9jk2y2`,
`h("{}", 16)` = `kqstaid57ps34p40`.
```js
const d = new Uint8Array(await crypto.subtle.digest("SHA-512", new TextEncoder().encode(s)));
let x = 0n; for (let i = 0; i < 16; i++) x = (x << 8n) | BigInt(d[i]);
return (x % 36n ** BigInt(n)).toString(36).padStart(n, "0");
```

| Hash | Input | n | Purpose |
|---|---|---|---|
| FILE_HASH | the exact bytes written as the file's **first** version | 8 | unique post/reply name per account; consistency check of the original |
| TARGET_HASH | the UTF-8 bytes of the target's URI | 16 (A106) | the keyword every reply and action is found by |

- **Exact URI:** `"gcfs://" + policyId (56 lowercase hex) + "." + assetName + "@latest://" + path`, path with
  no leading `/` and nothing percent-encoded. Always rebuilt from parsed parts, never hashed as received.
- **Post/reply bytes:** `JSON.stringify` of an object built in this key order, absent fields left out:
  `target`, `createdAt`, `updatedAt`, `text`, `attach`, `deleted`, then unknown keys in their
  original order. No spaces, no BOM. FILE_HASH uses the first version, after attachments are final.
- **Unknown keys:** writers keep every key they don't know, in its original order and with its value as found
  (`null` included), when they rewrite a file (posts, replies, profiles), including retired ones such as `mentions`
  and a profile's `name` (A169). Readers never load or use them: only the known fields of §5 reach the app. This
  keeps DX compatible with other clients. Exception: deleting a post or reply writes a tombstone (§8) that keeps
  only `target`, `createdAt`, `updatedAt` and `deleted`.
- URIs never change (A65, A88), so TARGET_HASH survives edits of the target.
- FILE_HASH only has to be unique inside one account; `createdAt` (ms) makes identical texts differ.
- The original-content check (§8) only catches clients that rewrite history by mistake: at 8 chars an author
  can grind a second matching version, so it is not a proof.
- A target's URI includes its disk, so each target has exactly one TARGET_HASH (A108).
- TARGET_HASH at 16 chars (~82 bits): even grinding against a million popular posts at once takes ~2⁶³ tries.
  Views that read files also check the `target` URI itself (§5.0).

### 4.3 Tags (A98)
| Prefix | Meaning | Body | Example |
|---|---|---|---|
| `t` | hashtag | `tok(text)` | `#GCFS` → `tgcfs`, `#🚀` → `t@@2r9c` |
| `c` | cashtag, ASCII letters/digits only (A61) | `tok(text)` | `$ADA` → `cada` |
| `m` | mention: each `@<policyId>` in the text, found by the rule in §4.3.1 (A169) | user key | `ma32zlqwibhiwkngj` |
| `q` | quote (A185): the quoted post | TARGET_HASH of the quoted post's URI | `q07emendebq9jk2y2` |
| other letters | reserved for future indexed values (e.g. embeddings) | | |

- Order in a name: mentions, hashtags, cashtags, then `q`; each group sorted, duplicates removed. No cap (A38).
- Hashtags, cashtags and mentions are found by one rule (§4.3.1), used both for the name and for what is shown.
- A reply always carries `m<user key of the parent's author>`, so "replies to me" need no other index.

### 4.3.1 Mentions (A169, A171)
- **Form:** `@` followed by exactly 56 lowercase hex characters (a policyId). The character before `@` must not be
  a letter, a digit, `_`, `@` or `/`; the character after the hex must not be a letter, a digit or `_`. So
  `mail@<hex>`, `@<57 hex>` and `/@<hex>` are not mentions. `@word` that isn't a policyId (e.g. `@cameron` in
  older files) is plain text, no link.
- **Not scanned:** text inside backtick or tilde code fences (```` ``` ```` / `~~~`); inline code with one or two
  backticks (`` `…` ``, ``` ``…`` ```), which may span lines but not a blank line; and bare web addresses starting
  with `http://`, `https://` or `www.` in any letter case, up to the next space, `<` or `>`. This applies to
  mentions, hashtags and cashtags, and to the name tags and the display alike. Two cases are scanned even though
  Markdown shows them as code: a fence that is never closed, and an indented code block. Their mentions and tags are
  indexed (and notify), and inside code they show as plain labels, not links.
- **Identity:** the policyId is a short form of the account's handle file URI
  `gcfs://<policy>.<ns>@latest://dx/v2/dx.handle` in the active namespace (A66 as amended, A171). The user key (`m` tag)
  and the identicon are built from that URI.
- **Display:** a mention is a link to the profile showing the user label (§5.1: `<identicon>@handle·xxxx`),
  tooltip = the handle file URI. With no handle file, or when the account is blocked on this device (nothing of
  theirs is read, §6), the label is `@<first 4>…<last 4>` (e.g. `@90bf…05db`) and the link still opens the profile.
  Label, tooltip and identicon always come from the handle file URI built from the policyId, never from text the
  author wrote: only a real `@<policyId>` in the text gets the identicon and mention look. A mention of a blocked
  account keeps its link, in the warning color.
- **Two link colors:** links the author wrote in Markdown use one color (and are underlined); hashtags,
  cashtags and mentions DX made use another. An author link that points at a profile is still just an author
  link.
- **Writing (E3):** in any text box that allows mentions (posts, replies, quotes, bios), people type `@handle` or
  `@<policyId>`. While typing, DX says what each `@handle` will become: a mention of its only holder, a choice
  when several accounts use it (every holder, no cap: you and accounts you follow first, accounts you blocked last
  with a "Blocked" chip), a choice when its only holder is blocked, or plain text (no one has it, or it couldn't be
  checked). When you press Post or Save (before the change waits for the wallet sync), DX looks each `@handle` up
  again with a fresh read (§6.1): exactly one holder, not blocked → `@<policyId>`; otherwise it stays plain text
  and DX tells you which and why. Posting is never blocked. A typed `@<policyId>` is already a mention. Pasting a
  handle link of the active namespace (`gcfs://<policy>.<ns>@latest://dx/v2/dx.handle`) writes `@<policyId>`, with a
  space before it when the character before is not a space. Editing a post doesn't change its name, so the editor
  warns that a mention added by editing (as `@<policyId>` or `@handle`) won't notify anyone (A65).
- **Test cases** (`P` = a full policyId; "mention" means it is in the name's `m` tags and shown as a mention link):

  | Text | Mention? | Why |
  |---|---|---|
  | `hi @P` | yes | |
  | `(@P)` | yes | `(` may come before `@` |
  | `mail@P` | no | a letter comes before `@` |
  | `@P5` (57 hex) | no | a hex character follows |
  | `/@P` | no | `/` comes before `@` |
  | `` `@P` `` | no | inline code |
  | ``` ``@P`` ``` | no | inline code with two backticks |
  | ```` ```⏎@P⏎``` ```` | no | code fence |
  | `https://x.y/?u=@P` | no | web address |
  | `www.x.y/?u=@P` | no | web address |
  | `HTTPS://X.Y/?u=@P` | no | web address, any letter case |
  | `@cameron` | no | not a policyId; plain text |
  | `    @P` (indented code) | yes | indented code is scanned; shown as a plain label |
  | `#gm@P` | no (only the hashtag `#gm`) | the hashtag ends at `@`, and a letter comes before `@` |

- In examples, `90bf…05db` shortens the full 56-character policyId.

### 4.3.2 Identicon (A171)
Every client draws the same identicon for an account:
1. `d` = the 64 bytes of SHA-512 of the account's handle file URI (UTF-8), `gcfs://<policy>.<ns>@latest://dx/v2/dx.handle`.
2. Three hues: `h0 = (d[0]·256 + d[1]) mod 360` (background), `h1` from `d[2..3]` (color 1), `h2` from `d[4..5]`
   (color 2). DX uses `hsl(h0 40% 26%)`, `hsl(h1 80% 58%)` and `hsl(h2 90% 82%)`.
3. A 5×5 grid, mirrored left↔right. For row `r` (0–4) and column `c` (0–2), cell `i = r·3 + c` takes 2 bits:
   `v = (d[6 + ⌊i/4⌋] >> (2·(i mod 4))) & 3`. `v = 0` → background, `v = 2` → color 2, `v = 1` or `3` → color 1.
   Column `4 − c` repeats column `c`.
4. The letter avatar (an account without a picture) uses `h0` as its color.

That gives over 10¹⁴ different looks (3¹⁵ patterns × 360³ hue triples), against about 130,000 for the old two-color
square, so faking a look-alike of a given account takes far more work than generating keys for a matching `·xxxx`.

### 4.4 `tok()` (A54, A60)
1. `NFKC(lowercase(NFKC(s)))`, then remove variation selectors U+FE00–FE0F and U+E0100–E01EF.
2. `[0-9a-z]` stays; any other allowed code point < 46656 → `@` + 3 base36 digits; above → `@@` + 4.
3. Decoder: shape `^(?:[0-9a-z]|@[0-9a-z]{3}|@@[0-9a-z]{4})+$` and `tok(decode(t)) === t`, else ignored.

Hashtags allow letters, marks, numbers, `_` and emoji (pictographs, skin tones, regional indicators, keycaps,
ZWJ between pictographs), at least one non-digit. Never: controls, bidi controls, invisible characters,
surrogates, noncharacters, private use, unassigned.

### 4.5 Grammar and parsing
`dx/v<M>/<segment>(-<segment>)*.<kind>`, segments `[0-9a-z@]+`:

| Kind | Segments, in order |
|---|---|
| post | `dx` · FILE_HASH(8) · Y · M · D · H · Min · tags* |
| reply | `dx` · TARGET_HASH(16) · Y · M · D · H · Min · tags* · FILE_HASH(8) |
| like / repost / follow | `dx` · TARGET_HASH(16) · Y · M · D · H · Min |
| handle / profile | the whole name is `dx.handle` / `dx.profile` |

- A path that doesn't parse (other folder, no leading `dx` segment, wrong segment count, bad time tokens) is
  ignored. Readers carry no code for older name forms. Such files rarely match a protocol
  query anyway, because they lack the tokens it searches for (A110).
- Positional: a search hit is kept only if the searched value sits at its expected position.
- `M` ≥ 2; a newer major is still shown (A69). Unknown kinds and segments are ignored, never fatal (A37).

---

## 5. File contents

All protocol files are JSON (A95); uploaded files (§2.1) are raw bytes. A deleted action is `{}` (A104). A protocol file is valid only if its bytes equal `JSON.stringify(JSON.parse(bytes))`, so a
value that looks right but hashes differently (`"dx_pioneer" `, `1.0`) is invalid. Readers type-check each
field they use, ignore unknown fields and never merge untrusted objects into app state.

### 5.0 Target check (A105)
Every file that names a target (reply, like, repost, follow) carries the target URI in its content, and a
reader that reads the file keeps it only if:
1. `target` passes the URI check (§3), and `h(target, 16)` equals the TARGET_HASH in the file's name;
2. for a follow, `target`'s path is exactly `dx/v2/dx.handle` on the stable disk `<ns>`; for a like, repost or
   reply, it is a `.post` or `.reply` path.

On failure the file is skipped and `console.warn("dx: target mismatch", uri)` is logged; the UI shows nothing
(no error, no gap). DX is an open protocol and attacks are expected: one bad file never breaks a view.

### 5.1 Handle and profile
```json
// dx/v2/dx.handle
"dx_pioneer"
// dx/v2/dx.profile
{"firstName":"Ada","lastName":"Pioneer 🚀","bio":"Building on #Cardano $ADA with @90bf…05db","location":"…",
 // `@90bf…05db` stands for the full 56-character policyId (§4.3.1)
 "website":"https://…","avatar":"<image>","banner":"<image>",
 "pinned":"gcfs://<p>.dx.1@latest://dx/v2/dx-naodu0qk-00-00c-00c4-00c4f-00c4f42-t@@2r9c-tgcfs-cada.post"}
```
- Handle: a JSON string matching `^[a-z0-9_]{4,15}$` (A42). One path per stable disk ⇒ one handle per
  policy (A59). Handle → users: `[{"fileHash":"<sha512 of '\"dx_pioneer\"'>"},{"assetName":"<ns>"}]`, keep a
  hit only if its path is exactly `dx/v2/dx.handle`. Several policies with one handle: nobody wins; every label shows
  `·xxxx`, unique or not (A59, A72, A165). A handle lookup returns every holder, accounts blocked on this device
  included (only their policyIds; nothing of theirs is read, §6).
- Profile `firstName`, `lastName` (A170): both optional. DX writes the profile file on its own, whether or not the
  handle file exists. Before posting or any other write, DX checks that both the profile file and the handle file
  exist (on Cardano or waiting to be saved) and, if either is missing (files can be deleted), asks you to fill in
  the profile and save a handle, every time. Views show the two names joined by one space, or whichever exists.
  When both are missing the screen shows the user label instead; that fallback is display-only, and writers never
  fill a missing field. Older profiles may still carry `name` and `mentions`: readers ignore them (a legacy `name`
  is never shown), writers keep them (§4.2).
- Profile `bio`: plain text; `#hashtags`, `$cashtags` and `@<policyId>` mentions in it are shown as links like in
  posts (§4.3.1), and are not indexed (A138).
- **User label (A165):** `<identicon>@handle·xxxx`, where `·xxxx` is the first 4 characters of the policyId, always
  shown; tooltip = the handle file URI. No handle file (or a blocked account): `@<first 4>…<last 4>`. Post heads,
  user rows, notifications and quote cards show it after the name, or in its place when there is no name; the
  profile page and the blocklist add a button that copies the policyId.
- Profile: overwritten in place; writers keep unknown fields (§4.2). `<image>` = the URI of an uploaded image (§2.1), or an
  `ipfs://` / `https://` link. A writer drops an `avatar` or `banner` that isn't a valid image ref (A134).
  The profile editor offers both: upload (crop and resize, §2.1) or a picture already on IPFS, pasted as an
  `ipfs://` link, a CID or a gateway link (in its own window with a preview, A146) and stored as
  `ipfs://<cid>[/path]`, used as it is (A143). IPFS pictures load from `https://<cid>.ipfs.<gateway>/…`; the
  gateway is a setting, 4everland.io by default (A150). The article editor offers the same two choices for a cover (§5.2).

### 5.2 Post and reply
```json
// post
{"createdAt":1796398930120,"text":"Hello #GCFS $ADA 🚀"}
// reply
{"target":"gcfs://90bf…05db.dx.1@latest://dx/v2/dx-naodu0qk-00-00c-00c4-00c4f-00c4f42-t@@2r9c-tgcfs-cada.post",
 "createdAt":1796400190120,"text":"agreed @90bf…05db"}
// `90bf…05db` stands for the full 56-character policyId (§4.3.1)
```
| Field | Type | Rule |
|---|---|---|
| `target` | URI | **reply only, required**, never changes; checked per §5.0 |
| `createdAt` | ms since epoch | required (A67), never changes |
| `updatedAt` | ms | only after an edit (A67) |
| `text` | string | restricted Markdown (A26); mentions inside as `@<policyId>`, read and shown per §4.3.1 (A169) |
| `attach` | array | entries below |
| `deleted` | `true` | tombstone (§8) |
| `quote` | URI | quote of a post (A185), never changes. It is the only source of truth for what is quoted (A168); the `q` tag in the name is only an index built from it, and, when the name has a `q` tag, readers check that it equals `h(quote, 16)`. Written after the fields above, like any key outside the list in §4.2, so existing quote posts keep their FILE_HASH. Example: `{"createdAt":…,"text":"look at this","quote":"gcfs://90bf…05db.dx.1@latest://dx/v2/<name>.post"}` |

`attach` entries (unknown types and fields are ignored, A37):

| `type` | Fields |
|---|---|
| `image` | `ref` (uploaded image URI §2.1, `ipfs://` or `https://`), `alt`, `w`, `h` |
| `link` | `url` (`https://`) only. Any other field is ignored (A140) |
| `article` | `title`, `cover` (optional: uploaded image URI §2.1, `ipfs://` picked in the editor (A143), or `https://`; GCFS and IPFS covers always load, an `https://` cover follows the picture setting, A162), `ref` (URI of the article's uploaded `.md` file, §2.1) |

```json
{"createdAt":1796398930120,"text":"New article","attach":[
 {"type":"image","ref":"gcfs://90bf…05db.dx.1@latest://dx/media/0k3h7c2m9x4q1z8a.webp","alt":"","w":1024,"h":576},
 {"type":"article","title":"Why GCFS","ref":"gcfs://90bf…05db.dx.1@latest://dx/media/7ttq0w5n2b6r3c1e.md"}]}
```

**Link cards (A140):** a link entry stores only its URL. The card (title, description, picture, site name) is
built on the reader's device from the page's own social meta tags (`og:*`, `twitter:*`, `<title>`,
`description`), and is never stored on chain or editable by the author.
- **Reading:** the page is fetched directly (no cookies, no referrer). At most its first 512 kB are read, in the
  page's declared charset, and the tags are extracted with plain text matching, never by loading the page as a
  document (A133).
- **Privacy (A81, A142):** reading the page tells that site the reader's address, like a third-party image. So it
  follows the Settings option "Images and link previews from other sites": automatic (the default), on a click
  ("Show preview from <site>"), or never; Settings suggests the last two for more privacy. With "Click to load" a
  card shows the site and URL until the reader asks. The choice is stored as `previews`; the old `images` key
  (which held the old click-to-load default) is ignored.
  Addresses on the reader's own network (`localhost`, `.local`, private IPs) are never read.
- **Load:** only when the card comes into view, at most 3 pages at a time. Results stay a day in IndexedDB; a page
  that couldn't be read (blocked, offline) is retried after an hour.
- Many sites don't let other sites read their pages; their links show as a plain card with the site and URL.

- A thread view for post X keeps only replies whose `target` equals X's URI exactly.
- Orphan reply (target unreadable or deleted): "This post is unavailable" (A31).
- Edits never touch the name: tags added later are not indexed, removed ones stay indexed (A65).

### 5.3 Like, repost, follow (A103–A105)
| Exact bytes | Meaning |
|---|---|
| `{"target":"<URI>","updatedAt":<ms>}` (these two keys, this order, no spaces) | on; `target` checked per §5.0 |
| `{}` | deleted (undone) (A104) |
| anything else | treated as deleted by views that read the file |

- **One file per account, kind and target (M3):** `dx/v2/dx-<TARGET_HASH>-<time>.<kind>`, `<time>` = when the
  file was first created. Undo writes `{}`; redo writes a new object to the same file, so the name never changes.
- **`updatedAt`:** the scheduled time the author picked, or else the time the save is built; always later than the value already on chain. A future
  value is a scheduled action (A109): file views don't show it until that time. Name views (counts) can't see
  the time and count it at once; A113 corrects that from the local cache.
- **Writer:** at save time, `[{"policyId":me},{"keyWord":"dx"},{"keyWord":T}]` as a fresh read (§6.1), plus the files
  this device wrote in the last 30 minutes, finds my existing files of that kind and T, whatever their time tokens
  (matched by the parsed kind and T, never by a rebuilt name). The new state is written to **every** copy found
  (identical datums are reused, one approval); only when there is none is a new file created on the current disk.
  Two devices that save before the search catches up can each create one; counts use distinct policies, and the
  next save rewrites every copy, which heals it.
- **Live, per URI:** a hit is live if its URI is not in the matching `OFF` search. A policy counts once if
  any of its copies is live.
- **Two kinds of view (A105):**
  - *Name views* (counts, my state) never read files. They trust the name: a hand-made file with bad content
    adds at most one per policy, the same as a real action, and costs its writer funds, so counts are an
    upper bound (A113).
  - **Count correction (A113):** when the browser reads an action file (in any file view) and it is dropped
    by §5.0 or still scheduled, its URI is cached in IndexedDB with that verdict (live files are not stored:
    they never change a count). A policy counts if **any** of its live URIs is not in that cache. Entries
    are removed when the URI appears in an `OFF` hit, when a scheduled time passes, when the file is read
    again with a new verdict, and after a TTL knob; the store is capped by a `CONFIG` knob, oldest first.
  - **Wording:** every like, repost, reply and follower count carries a plain hint, shown as a tooltip and
    when the count is tapped: "This number may not be exact yet." No technical terms.
  - *File views* (who liked, followers list, following, Likes tab, reposts in Home) read each file and apply
    §5.0; dropped files are logged, never shown.
- `OFF` = `{"fileHash":"27c74670adb75075fad058d5ceaf7b20c4e7786c83bae8a32f626f9782af34c9a33c2046ef60fd2a7878d378e29fec851806bbd9a67878f3a9f1cda4830763fd"}` (SHA-512 of the 2 bytes `{}`).

---

## 6. Queries

`S(q) = <server>/search/?format=uri&query=encodeURIComponent(JSON.stringify(q))`. Every hit passes the A99
URI check (§3), the time validity rule (§4.1, posts and replies) and the positional check (§4.5).
**Scheduled items (A109)** are filtered when rendering, never when caching: a post or reply whose Min token is
later than now, and an action file whose `updatedAt` is later than now, are not shown in any view (feeds,
threads, profiles, notifications, file-view lists), and appear by themselves once the time is reached. `OFF` is the
§5.3 filter. "Live" = hits of a query whose URI is not in the same query with `OFF` added. The `OFF` search runs
only when the first answer holds a like, repost or follow (only actions can be deleted with `{}`, A181), right
after it with the same cache mode; the pair is kept in the entry of the count or list that asked for it (§6.1),
and if either fails (a broken pair), that entry fails as one.

Two central searches feed almost every view; the browser filters their answers, so views add no requests of their own:
- **Month index** of month `M` (its token, e.g. `00c`): `[{"keyWord":"dx"},{"keyWord":"<M>"}]`, plus
  `[{"keyWord":"dx"},{"keyWord":"<M>"},OFF]` when the answer holds an action. One answer holds every DX post, reply,
  like, repost and follow created that month, in every namespace (other namespaces' hits are dropped by the URI check).
- **Account index** of `U`: `[{"policyId":U}]`, plus `[{"policyId":U},OFF]` when it holds an action. One answer holds
  every file of that account, on every disk and namespace.

| Need | Query | Requests |
|---|---|---|
| Open a post or reply | direct read of its URI | 1 |
| Global feed, Home, hashtag, cashtag, Explore terms (A174) | the month index, filtered: posts and replies; for Home, of followed accounts; for a tag or an Explore search, names that carry every term (`t<tag>`, `c<cash>`, `m<user key>`). A typed `@handle` is resolved with the composer's picker first; a lone `#tag`/`$cashtag` opens that feed; a lone `@handle` lists its holders (handle query, fresh); a policyId, user id or handle link opens that profile; a `gcfs://` post link opens the post. A mention of a blocked account isn't searched (A166) | 1–2 per month loaded, shared by every view |
| Home reposts (A112) | `.repost` hits of the loaded month indexes from followed accounts, one per account and target; their files are read for `target` (read cap) | reads only |
| Replies, likes, reposts, quotes of post X (T = TARGET_HASH of X) | always X's whole history, never a partial count: from the month indexes when every month from X's month to now is loaded (an action is never older than its post). While one of those months is loading or failed, no search is sent per post: the count already shown stays (none if there is none yet) until that month's own retry succeeds (A189). When the post's own answer below is also in hand, the newer of the two shows (A190). Otherwise, and for an opened post (read fresh): `[{"keyWord":"dx"},{"keyWord":T}]` + OFF, and `[{"keyWord":"dx"},{"keyWord":"q"+T}]` for quotes. Likes and reposts count distinct policies, corrected per §5.3 (A113); replies count every reply, with no cap per account (A184); deleted replies stay counted until GCFS can delete paths. Every count shows the A113 hint. The quotes page lists quotes newest first and reads each file (A144) | 0, or 2–3 |
| Who liked / reposted X, newest first | the like (or repost) names X's counts already hold (row above, A186): no search of its own; then read the files (A107) | none of its own + 1 per live hit, capped |
| My state (liked, reposted, followed) | my account index, read fresh; follow files not already known are read (their `target`), then my `dx/v2/dx.profile` and `dx/v2/dx.handle`; cached between saves | 1–2 + 1 per new follow + 2 |
| Profile | read `dx/v2/dx.profile` and `dx/v2/dx.handle` on `<P>/<ns>`; posts, replies, Likes tab, Following and reposts from P's account index (action files read for `target`, A105) | 2 + 1–2, + 1 per listed action, capped |
| Followers count and list of U (K = user key) | live `[{"keyWord":"dx"},{"keyWord":K},{"keyWord":".follow"}]`, distinct policies, corrected per §5.3 (A113), with the hint; the list reuses that answer (A186) and reads the files | 1, or 2 with follows (+ 1 per live hit for the list, capped) |
| Notifications: mentions and replies (also the Mentions tab and the badge) | the month indexes, filtered to names with `m<my key>` from other accounts | none of its own |
| Notifications: likes, reposts | `.like`/`.repost` hits of the loaded month indexes whose T is one of my posts or replies (from my account index), grouped per post; cached dropped or scheduled URIs are skipped (A113) | none of its own + reads |
| Notifications: followers | the followers query; follow URIs not seen before on this device are read, newest-capped; a follow counts as seen only once its `updatedAt` is reached | 1, or 2 with follows, + reads |
| Mention labels (A181) | each mentioned account's `dx/v2/dx.handle` only (no profile), once per session; in one post's text only the first 15 distinct accounts (`mentionLabels` debug knob) are read; the rest show the label already loaded, else the short policyId, and still link | 1 per labeled account |
| Handle | §5.1 | 1 |
| Explore content search (A175) | A `=<SHA-512>` term (the full 128 hex characters of a file's current bytes, any case) makes the whole query ONE search, `[{"fileHash":"<sha512>"}]`, plus `{"keyWord":"dx"}` and the term keywords when there are other terms. Alone it lists every matching file in this namespace: posts and replies as cards, `dx/v2/dx.handle`/`dx/v2/dx.profile` as people, anything else as its plain address (never opened). With other terms or a date only posts and replies remain, checked in the browser. "Copy file hash" in the post, profile and Sync row menus copies a file's SHA-512 | 1 |
| Time travel (Explore, hashtags, cashtags) | behind a "⋯" button (A174). The same month indexes, starting from a chosen UTC hour (or day; the form starts at the current hour). Nothing newer than the chosen time is shown. In Explore the search's Go applies the date too | |

**Known limit (M5, owner 2026-12-08):** GCFS search has no paging, and each hit costs ~150 B. A month index grows
with all DX activity of that month in every namespace (10,000 files ≈ 1.5 MB), and an account index with that
account's whole history. No artificial cap (A38).

Views that start from the actor (Following, Likes tab, reposts) read the action files for `target` (A105);
views that start from the target (counts, followers) need only the hash.

- **One per account (D1, E7):** action lists and notifications keep one file per account (its lowest disk) before
  the read cap. Notifications group likes and reposts of one post: "@a and 12 others liked your post". Each
  Notifications tab (People you follow, Other, Mentions) shows how many unseen items it holds. Opening a tab marks
  its items seen once they have loaded and been checked, and highlights them as new with a fade that lasts `newFade`
  ms (debug knob, 30 s). A
  target search is `[{"keyWord":"dx"},{"keyWord":T},{"keyWord":".<kind>"}]`.
- **Self-follows (E9)** never count: a follow file whose `target` is the follower's own handle is left out of
  followers, following and my follows.
- **Quotes (E2)** list like replies: mine, people I follow and the post's author first; everyone else behind
  "More quotes (N)". Reply and quote counts say "From N people" in their hint.
- **Blocklist (E6, A166):** kept on this device only (`dx.blocked`), as policyIds, and applied in every namespace
  and on every network: one wallet key gives the same policyId everywhere, so a block follows the person (A171).
  Settings → Blocklist Manager lists the accounts (Unblock), blocks one from `@handle`, `@<policyId>`, a policyId,
  a user id or a handle link, copies every policyId (one per line) as a backup, and imports such a list (nothing is
  removed). An `@handle` is looked up fresh and every holder counts, even ones already blocked: if several accounts
  use it, DX asks you to block from the right profile's ⋯ menu; if the lookup fails, it says so and blocks nothing.
  Blocked accounts may be spam, so DX asks nothing about them and reads none of their files (no profile, handle,
  posts or actions; their label is the short policyId). Their hits are removed from every search answer (caches
  keep them, so unblocking is instant): their posts, replies, quotes, likes, reposts, follows, counts and
  notifications are hidden, and Explore's "People with the handle" leaves them out. Only handle lookups keep them
  (§5.1), so a mention or a block never picks the wrong holder. Their profile only says "You blocked this account"
  with Unblock.
- **Account input (Explore, blocklist, paste):** one parser accepts a policyId, `@<policyId>`, a user id
  `<policy>.<ns>` and a handle link `gcfs://<policy>.<ns>@latest://dx/v2/dx.handle` (valid namespace required). In
  Explore it opens that profile, except `@<policyId>`, which searches posts mentioning that account (A174); an
  `@handle` lists its holders, and a failed lookup says "Couldn't check", never
  "Nobody uses this handle".

### 6.1 Loading rules
- **Never an empty feed (A55, A78):** feeds load month indexes only: the current month, the previous one when the
  screen isn't full or in the first quarter of the month, and older ones on demand. After 2 months in a row that add
  nothing to that feed (a filter can leave a full month empty) it shows "Search older posts". The 2 is the
  `lookback` debug knob. Nothing exists before 2026 (`CONFIG.epoch`). A profile is the exception: its account
  index already holds the whole history, so it shows it at once and never pauses. Flood folding (A71: more than 3
  posts by one account) and tag ranking work per hour, from the hour token in each name.
- **Month freshness:** the current month index is refreshed on use (`ttlCounts`), never on a timer, whoever uses
  it: feeds, card counts and like/repost notifications. Refresh and saves expire it. A closed month's names are cached 24 h (rule below); its `OFF` search is still asked again on use,
  because an undo can turn an old action off.
- **Freshness:** the current month, counts and lists use `cache:"no-cache"` (search answers say `max-age=3600`). That
  revalidates the browser's copy but may still get the server's cached answer (§1), so feeds and counts can lag the
  disk for up to the server's `max-age`; bypassing it on every feed request would load the server far more. A closed
  month is read fresh the first time after it closes (an answer cached before the month ended, plus 2 minutes
  for late indexing, doesn't count), then cached 24 h. Files that show up in a closed month after this device
  already read it get an "Added later" mark (X3). A reply never shows an earlier time than its post (X3). Post and action files use the browser's default
  cache.
- **Fresh reads (A135):** reads that must be current use the browser's `cache:"reload"`, which sends
  `Cache-Control: no-cache` and so bypasses the server's cache too (§1): profiles and handles, every writer search
  and read (disk scan, action copies, upload reuse, latest file before an overwrite), my own state, and checks
  for already-stored changes, and the replies (and counts) of a post when its page is opened. Profiles are read once per session; when their page is opened, the profile file and the handle file
  are each read again if they were read more than a minute earlier (a handle first seen in a mention included);
  what is on screen stays until the new read succeeds. One fresh search answer is shared by every caller asking the
  same query within `freshShare` ms after it arrives (debug knob, 15 s; while it loads, the request queue merges
  identical requests and moves them forward for the open page): one save asks for all my files once, not
  three times (my state, the stored-change check, the disk scan). Refresh and saves end the sharing.
- **One rule for every read DX keeps (stale-while-revalidate):** posts, action files, profiles, handles, counts,
  lists and uploaded texts are all cache entries with the same rules. Only a "not found" answer means a file
  doesn't exist. A reload (Refresh, a save, refresh on use, an opened page) keeps what is on screen until the new
  answer arrives. A read that fails after its retries (§6.2) keeps what DX already had, and one toast says
  "Couldn't update some things. Showing what was loaded before." (at most once a minute); with nothing loaded it
  shows "Couldn't load …" (a number shows "?"). Either way it is read again only after 30 s, when the page asks for
  it, and a failure counts as a check for refresh on use, so an idle tab sends nothing while the server fails.
  A feed reloads behind the one on screen and replaces it once loaded; if that fails, the old one stays.
- **Partial results (S3):** reads that don't depend on each other never block each other. In a list (who liked,
  followers, a Likes tab, reposts), a file that can't be read is left out and the list says "1 person couldn't
  load" (or "N …"); in a feed, a month index that can't be read stops the feed there with Try again; in my state, a like, repost or follow search
  that fails keeps its last version and a follow file that can't be read is read again on the next load. Only when
  every read of the list fails does it show the error. The save flow's copy search and its handle check
  still fail the save instead of going on with nothing.
- **Refresh on use (A181):** counts, follower and following counts, action lists and like notifications already
  loaded are asked again only when they are older than `ttlCounts` (10 minutes, debug knob) **and** the person
  used the page since (a click, key, scroll, touch, the tab becoming visible, or a page change). An idle tab sends
  nothing. The one-minute redraw for scheduled items (A109) sends nothing by itself.
- **Wipe (A136):** Settings → "Wipe all app data" warns how many unsynced changes are lost, tells other open DX
  tabs to stop writing and reload, removes every `dx.` key from localStorage (this also clears the blocklist, `dx.blocked`; the warning says so and points to the Blocklist Manager backup), deletes the `dx` IndexedDB database,
  and reloads. A page can't clear the browser's HTTP cache, so for one hour after a wipe every read in that tab
  is a fresh read.
- **Flood control (A71, display only):** more than 3 posts from one policy in one month fold into "N more
  from @x"; posts with more than 10 tags rank lower; reply counts have no cap per account (A184).
- **Feed length (E5):** a feed shows 50 cards, then "Show more".
- **Large results:** no paging exists. A file view reads at most a knob of live hits (A80), sorts them once
  the reads finish (skeletons until then), and marks a longer list as partial.
- **My unsaved actions:** a local change overrides the chain state of its button. Counts = chain policies
  without me, plus me if my state is on. Pending items appear in Following and Likes as "Not saved yet" or
  "Saving…", sorted by local time, until a fresh search pair (§6.1) agrees after "Saved".
- **Scheduler (A78, A80):** URL dedupe, 6 parallel requests, visible cards first, abort on route change (queued
  requests of the old page end at once); knobs in `CONFIG`, shown in Settings → Technical when debug is on
  (`CONFIG.debug`, now `false`, A157). Files per disk is not a knob: it is a normal setting, shown always (A156).
  Request kinds and the pause after server failures: §6.2.

### 6.2 Request kinds, pause and response checks (A177, A178, A180)
- **Two kinds of request (page rule, S4):** a **page request** is anything the open page asks for: its feed, cards,
  counts, avatars and labels, an opened post, profile, list or article, Explore, Notifications while open, Refresh,
  Try again, Copy file hash, edit history. A **background request** is what a timer starts: the check of stored
  changes every 90 s, the check after Sync that the files are stored, and my state reloaded after a save. My state
  at start and when a write needs it, Sync and Storage → Check are page requests that don't belong to a page.
  Leaving a page cancels its page requests (queued, running or waiting for a retry); background requests and my
  own state go on.
- **Pause:** after a timeout, network error, 429 or 5xx answer, or a search answer that isn't a search answer,
  background requests wait: `backoffStart` (15 s), doubling while it keeps failing (30 s, 60 s, …) up to
  `backoffMax` (5 minutes); any success resets it. Requests already running when a pause starts don't count again,
  even if they fail after it ends, so one outage counts once. Waiting requests stay queued and go out when the
  pause ends. Page requests never wait for a pause and go ahead of background ones (still at most 6 at once).
- **Retries (A180):** a request that times out (`fetchTimeout`, 20 s), hits a network error, gets a 429 or 5xx
  answer, or gets a broken search answer is tried again `retries` (3) times with exponential backoff: page requests
  after `retryStart` (1 s), then 2 s and 4 s; background requests after `backoffStart` (15 s), then 30 s and 60 s,
  and they also wait for the pause. The page shows its error only after the last try, in plain words ("The server
  isn't answering right now", never a status code). A 404 or a file too large is never retried. All values are
  debug knobs.
- **Joining:** identical requests share one run. A page request for something a background request is already
  loading makes it a page request, and one for a request waiting for its next try sends that try now. My state and
  the check of stored changes run once at a time per account; a click joining a background run starts its waiting
  requests now; another account starts its own run, and a run for an account no longer signed in changes nothing.
- **One success count per answer:** an answer counts as a success only after its own check (the search check
  below); a broken answer counts as a failure, so a server that keeps sending broken answers backs off like one
  that keeps failing.
- **Search check (GCFS layer)**, on every search answer, including answers kept on this device, from the answer
  alone (never another request): it must be `{items: [...]}` (else it is a server failure: nothing is cached);
  each item must be text, listed once, pass the URI check (§3; other namespaces are left out silently), and obey
  the query: same `policyId`, same `assetName`, and each `keyWord` as a whole token of the file name (§1), so the
  16-character suffix matches are dropped. A query with two different `fileHash` values matches nothing.
- **File check (DX layer)**, one shared check for every protocol file read (posts, replies, actions, profiles,
  handles), from its bytes and address only: canonical JSON, the file kind's fields (§5), the target check (§5.0)
  and the quote tag. A post whose text no longer matches FILE_HASH stays, marked "Edited" (X2). In an Explore
  content search, a post whose read text doesn't have the searched SHA-512 is left out of that result only.
- Every dropped item or file is logged to the console (`dx: search mismatch`, `dx: file mismatch`) with the
  reason, and never shown.

---

## 7. Saving

One script, one approval: `getMainIdentity` → assert the expected policy → one `buildFsTxs` per touched disk
(`mintScriptHex` of the expected identity, flags of §1) → `signTxs` (`detailedPermissions:false`, A12) →
`submitTxs` `noWait` (A15). Link via the official gc library (`gc.encode.url`, A83); returnURL with a
single-use `runId` (A5), whose first 8 characters also ride in the return link, in the parameter's name: `?dxr_<8 chars>={result}`,
one parameter and no `&` (the wallet rejects a pattern whose `&` it has turned into `&amp;`) (I6): a reply whose
id doesn't match this device's pending run is never applied; QR via `gc.encode.qr` (A16); launch mode popup / tab / replace this tab / QR (A14). "Replace this tab" is a plain redirect: DX sets
`location.href` to the wallet link, and the wallet brings the same tab back with the reply. The wallet return follows
GameChanger's official examples (A155): the window the wallet reopens DX in stores the reply in localStorage, then,
once the page has loaded, tries `window.close()` once. Only the run's saved launch mode decides this: "replace this
tab" never closes (it is DX's own tab); every other return tries, including one with no saved run.
`window.opener` is never consulted and no other close trick is used. It never waits for the first tab: a phone freezes that tab in the background. The first tab picks the
reply up on the `storage` event, and again whenever it gets focus or becomes visible. Only if the browser keeps
the window open does it become DX itself, on the screen the run started from; whichever tab looks first handles
the reply, once. On phones the popup opens with `noopener`, like the examples, and always straight from the click
(the wallet link is built beforehand), so it isn't blocked. Hosting is not involved: routes are in the `#` part and
the return URL is the app's own `index.html`, so no host redirect rule applies.
Every script has a plain `title` and `description` for the person approving it (A137), e.g. "DX: sync your changes" /
"Saves 2 posts and your profile from DX to your own storage on Cardano…"; `signTxs` and `submitTxs` set
a `namePattern` in plain words, built by DX: "DX: <what> ({index})", e.g. "DX: your profile and your @handle (0)",
with no date or time (A141, A148); `{index}` (the wallet counts from 0) is the only placeholder, so the names
of one approval never collide. Wallet steps other than scripts
accept no title or description in the wallet schema.

1. Unsaved actions live in localStorage; unsaved undo pairs cancel (A13).
2. Find the current disk and fresh listings (§3); resolve action paths across disks (§5.3).
3. Build each item: stamp the time (§4.1), serialise the body (§4.2), compute FILE_HASH, name it, assign it to
   exactly one disk. A reply to an unsaved post in the same save gets its TARGET_HASH after the parent is named.
4. The user ticks which unsynced changes go now (A123). Wallet links are not split or warned about by size
   (A121; a 31 000-char link worked in Chrome). Only a QR code is split, since it has a real size limit; keep
   dependants with their parents. A stable file (handle, profile) whose new bytes equal what's on chain is
   dropped, so it's never paid for twice (A122).
5. When the wallet returns, the synced changes become "waiting for Cardano" and get no Sync button (A122).
   Write receipts export `runId` and `submitted: true` (plus `policyId` for saves) from the final step after
   `submitTxs`. They never export its transaction CBOR: DX only needs a boolean receipt, and verifies storage
   separately below. With `noWait`, this receipt does not mean ledger confirmation. Connection exports are unchanged.
   Poll per disk one path whose new bytes differ from its old ones (every save to a disk has one: a new file
   or a changed one) until its SHA-512 matches → "Saved".

**Prepare UTXOs (A151).** Every GCFS write needs a wallet input worth about a full transaction; with too few
inputs a save gets stuck asking for more funds. The sync window always has a "Prepare UTXOs…" button, and when a
sync writes more than 10 kB in total (the sum of the files' bytes) it suggests using it first. The button opens a
small window: how many (default 5) and how much each (default 80 ADA / tADA, up to 6 decimals, at least 1). It
launches one script, "DX: prepare your wallet": `getMainAddress` → one `buildTx` with that many outputs of that
amount to the wallet's own main address → `signTxs` → `submitTxs` `noWait`, exported as `dxUtxos` with the
`runId`. Only the fee is spent. No count limit is applied (A38); the wallet refuses a transaction that is too big.

## 8. Editing, deleting, history (A65–A68, A88, A91)

| Action | Now | When GCFS can delete |
|---|---|---|
| Edit post/reply | overwrite the same path, set `updatedAt`; name never changes | unchanged |
| Delete post | overwrite with `{"createdAt":C,"updatedAt":U,"deleted":true}` (key order of §4.2) | remove the path |
| Delete reply | overwrite with `{"target":T,"createdAt":C,"updatedAt":U,"deleted":true}` | remove the path |
| Undo like/repost/follow | overwrite with `{}` (A104) | remove the path |
| Profile, handle | overwrite | unchanged |

- **Edit history (A91, A111):** show the current version. Each "Load more" spends at most **3 reads**, one
  at a time, never in parallel. The search state (the disk's last known layer, and the low/high layer
  bounds) is kept for the session, so a click continues where the last one stopped:
  1. The disk's last layer L is cached per disk for the whole session and shared by every post on that disk
     (my own saves raise it). If it is unknown, probe `/<n>/` upward by doubling; this uses the same budget
     of 3 reads.
  2. Merged reads make each version a contiguous run of layers. Binary-search `/<n>/<path>` for the earliest
     layer that still has the current version's SHA-512; the layer below it holds the next older version,
     or 404 (this is the original).
  3. When a click's 3 reads end before the boundary is found, the button stays "Load more" and the next
     click continues. Each boundary found becomes the upper bound for the next older version. Cost: about
     ⌈log₂ L⌉ reads per older version, so about ⌈log₂ L⌉ / 3 clicks (a disk with 200 layers: ~3 clicks),
     plus the first-time probe for L.
  4. Assumption: a file that returns to exact earlier bytes (A → B → A) hides B. Honest edits always change
     `updatedAt`, so only a hand-made write can do this; accepted (A110).

  The original version's raw bytes are checked against FILE_HASH.
- **Edited mark (X2):** a post shows "Edited" when it states `updatedAt` ("Edited · author says <date>" on the
  opened post) or when its text no longer matches the FILE_HASH in its name. Every post's ⋯ menu has "Show edit
  history"; nothing is read until it opens. A Settings toggle, "Open internal files" (off by default), adds "Open file" (the GCFS file
  `@latest`, in a new tab, `noopener`), and "Open profile file" / "Open handle file" in the profile ⋯ menu when
  those files exist (A176). Profiles show no other link to their files.
- **Editing a changed file (X5):** before an edit, DX re-reads the file and checks it is still a valid post of the
  same minute, target and quote; otherwise it asks the user to check the edit history first.
- **Future renames (A88):** a rename changes the URI and so every TARGET_HASH pointing to it. When GCFS can
  rename, the old path must stay as a GCFS link to the same data so old URIs keep resolving.

## 9. Security (A27, A62, A83)
`htm` instead of Babel; every script SRI-pinned, the gc library included (`@gamechanger-finance/gc@1.2.6`, I1);
strict CSP with Trusted Types (`trusted-types dompurify`), `font-src 'none'`, and the one `<style>` block allowed by
its hash, never `'unsafe-inline'` (`tools/update-csp.py` writes both hashes); `marked` + DOMPurify for Markdown (A25, A26); URLs only `https:`, `gcfs://` on the server's origin
(after the A99 check) and checked `ipfs:`; third-party images and link cards follow the preview setting (automatic by default, A64, A81, A142); user text in `<bdi>`;
the app is never served from a GCFS server's origin.

**No JS or HTML is ever loaded (A133):** scripts come only from the CSP list; `frame-src`/`object-src` are
`'none'`; GCFS images load only as `<img>` and only with a raster extension (§2.1); articles are fetched as
text and sanitised; a Markdown link to a GCFS file ending in `.html`, `.htm`, `.xhtml`, `.xht`, `.shtml`, `.svg`,
`.svgz`, `.xml`, `.xsl`, `.xslt`, `.js`, `.mjs`, `.cjs` or `.wasm` is removed (a file with no extension is served
as `text/plain`, §1); uploads are written only with a checked type and extension (A132). Also removed: `.xsd`, `.rss`, `.atom`, `.rdf`,
`.mht`, `.mhtml` (I9). A Markdown link whose text names another host shows the real host after it, and its tooltip
is the real URL.

**Private addresses (A163, I5):** nothing DX fetches or shows may point at this device's own network: names without a
dot, `localhost`, `.local`, `.internal`, `.lan`, `.home.arpa`, `.localdomain`, IPv6 literals, private, loopback,
link-local, CGNAT, benchmark and multicast IPv4 ranges, and odd numeric forms. This covers the GCFS server, the
wallet URL, IPFS gateways, images, link cards (also after a redirect) and links. The debug knob `allowPrivate`
(off by default) allows them for local development.

**Pictures (A162):** the preview setting (Load automatically / Click to load / Never) rules every https picture and
link card in DX: posts, Markdown, article covers, avatars, banners. GCFS and IPFS pictures always load.

**Read limit (I9):** text reads (search answers, posts, profiles, actions, articles) stop at `readMaxMB` (debug
knob, default 4 MB, 0 = no limit); pictures and other media aren't read this way.

**Link-card parser (I4):** only the page's `<head>` (at most 64 KB) is parsed, with bounded patterns. Links to `https://`
and `ipfs://` pages only open in a new tab (`noopener`), on another origin: nothing from them is loaded into DX.

## 10. Deployment (A39, A82, A92)
Only `public/` is served, by the local preview and by every host (Netlify, Vercel, Azure, Apache, nginx,
GitHub Pages); never the project root.
Static brand files in `public/` (A153, A154): `logo.svg` (in-app logo), `favicon.svg`, `favicon.ico` (16/32/48),
`favicon-32.png`, `apple-touch-icon.png` (180), `icon-512.png` and `og-image.png` (1200×630, social share image).
Their sources are in `design/` (not served). The page's social meta tags (Open Graph and `twitter:` card
`summary_large_image`) use absolute URLs on `https://gamechangerfinance.github.io/dx/`; a deployment on another domain must
change `og:url`, `og:image` and `twitter:image`. The CSP allows `img-src 'self'` for these files.

**Official site:** GitHub Pages, `https://gamechangerfinance.github.io/dx/`, deployed on every push to `main` by
`.github/workflows/pages.yml`. The workflow fails if `tools/update-csp.py --check` does, then builds `_site/` from
`public/` with `tools/build-pages.py`. Optional Google Analytics: when the `github-pages` environment has a
`GA_TOKEN` variable or secret holding a GA4 measurement id (`G-…`) or Google Tag Manager container id (`GTM-…`),
that copy of `index.html` (never `public/`) gets `<meta name="dx-ga">`, `https://www.googletagmanager.com` in
`script-src` and Trusted Types policy names `dx-analytics` (the app's exact-URL loader) and `goog#html` (Google).
No id, or an id in another format, builds the site without analytics (a notice, never a failure). After the wallet
reply has left the address, the app initializes `dataLayer` and `gtag('js', new Date())`, then asynchronously loads
`gtag/js` for GA4 or `gtm.js` for GTM. Only GA4 receives `gtag('config', id)`; GTM destinations are configured and
published in Google Tag Manager. Neither loader runs in a reply-capture window. The CSP keeps inline scripts
hash-protected and does not enable `unsafe-inline` or `unsafe-eval`; tags requiring additional permissions need
an explicit CSP change. Google's current snippets and CSP guidance were checked on 2026-12-18:
https://developers.google.com/tag-platform/devguides/existing and
https://developers.google.com/tag-platform/security/guides/csp.

Pages deployment retries twice after waits of 20 and 60 seconds if deployment fails. The upload runs only once:
the artifact service may briefly return an empty listing after finalizing an upload
(https://github.com/actions/deploy-pages/issues/451, checked 2026-12-18). A failed final attempt fails the job;
a successful attempt supplies the environment URL. Cancellation skips retries.

## 11. Implementation phases
| Phase | Scope |
|---|---|
| P0 Verify on a custom namespace (e.g. `dx_test1`, A11) | the off value can be written and its `fileHash` search finds only deleted actions; keyword search on 16-char hash tokens and on `.like`, `.repost`, `.follow`, `.post`, `.reply`; `no-cache` search freshness; read-after-write lag; second-device merge |
| P1 Reader | positional parser, time validity, URI check, fold, §6 queries |
| P2 Writer | names, action files, disk scan, save-time resolve, tombstones, history |
| P3 | uploads per §2.1; quotes per A185; `public/`-only serving |

---

## 12. Open decisions for the owner

None. D4 was closed by A184 (no cap on reply counts) and D5 by A185 (quotes as built).
