# Changelog

All notable changes to DX are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [2.1.0-beta] - 2026-12-08

First public beta, on the Cardano Pre-Production testnet (preprod).
Official app: <https://gamechangerfinance.github.io/dx/>

Expect rough edges and test sandbox "resets". While the protocol evolves, later betas may bring breaking changes
that leave data saved with this one unreadable in DX (it stays on Cardano).

### Added

- **DX protocol 2 over GCFS** ([PROTOCOL.md](PROTOCOL.md)): handles, profiles, posts, replies, likes, reposts and
  follows as files in each user's own GCFS disks on Cardano. No backend, indexer or database: only GameChanger
  Wallet and a GCFS server.
- **Local-first saving**: every change works on the device at once and is saved to Cardano later, all pending
  changes with one wallet approval. The Storage page lets you choose what to save and discard the rest, and DX
  notices changes that are already on Cardano so you never pay twice.
- **Wallet launch modes**: popup, new tab, this tab, or a QR code for your phone. A helper prepares wallet funds
  for bigger saves.
- **Posts and replies** with threads, quotes (and a page listing them), likes, reposts, follows, undo, delete,
  transparent edits with full edit history, and scheduled posts.
- **Safe Markdown** in posts (lists, tables, code, links, pictures) and **articles** with headings and covers.
- **Pictures**: unlimited per post, album and full-screen viewer, a crop tool, compression on the device, and IPFS
  pictures for profile photos, banners and article covers.
- **Link cards** built on the reader's device from each site's own social tags.
- **Hashtags, cashtags and mentions**: hashtags in any language and with emoji; mentions stored as the account
  itself, with handles shown next to a short code and an identicon.
- **Explore**: combined #tag, $cashtag and @person search, time travel to any date, and search by content
  fingerprint.
- **Notifications** for replies, likes, reposts, follows and mentions.
- **Profiles** with photo, banner, bio, location, website, followers, following, posts, replies and likes.
- **Blocklist on the device**, with backup, restore and import.
- **Picture privacy setting** (load automatically, on a click, or never) for every picture and preview from other
  websites.
- **Security hardening**: strict Content Security Policy with Trusted Types and pinned scripts, sanitized Markdown,
  no scripts or web pages loaded from content, protected links, and no requests to private networks. Every server
  answer is checked against the request and the protocol before it is shown.
- **Fewer server requests**: shared monthly indexes, counts that cover the whole history without extra searches,
  retries with backoff, and failures that never block the rest of the app.
- **Mobile layout** with a bottom bar, three themes (Lights out, Dim, Light), app icons and share cards.
- **Hosting configs** for Netlify, Vercel, Azure Static Web Apps, Apache, nginx and GitHub Pages, with the same
  security headers.
- **GitHub Pages deployment** on every push to `main`, with optional Google Analytics when a `GA_TOKEN` is set.

[2.1.0-beta]: https://github.com/GameChangerFinance/dx/releases/tag/v2.1.0-beta
