[![Hits](https://hits.sh/github.com/GameChangerFinance/dx.svg)](https://hits.sh/github.com/GameChangerFinance/dx/)

<p align="center">
  <a href="https://gamechangerfinance.github.io/dx/"><img src="assets/readme/banner.jpg" alt="DX: the social network you own. A decentralized X on Cardano." width="100%" /></a>
</p>

<h1 align="center">DX: a decentralized X on Cardano</h1>

<p align="center">
  <b>You love X.com. You love Cardano. You'll love DX, a decentralized X over Cardano.</b><br />
  No sign-up: your wallet is your account. Your data lives on Cardano, not on third-party servers, in storage only
  you can write to.
</p>

<p align="center">
  <a href="https://gamechangerfinance.github.io/dx/"><img src="https://img.shields.io/badge/Open_DX-1D9BF0?style=for-the-badge" alt="Open DX" height="44" /></a>
</p>

<p align="center">
  <a href="#-public-beta-come-and-own-it">Join the beta</a> ·
  <a href="#-how-it-works">How it works</a> ·
  <a href="#-run-it-yourself">Run it yourself</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>


---

<p align="center">
  <img src="assets/readme/demo.gif" alt="DX demo: editing a profile" width="800" />
</p>

## ✊ Why DX

DX is an X clone, made because we love X. We love its look, its speed and the way it brings people together, so DX
copies its look and feel while keeping our own distinctiveness. What DX adds is a new, rock-solid foundation we also love: **Cardano**.

DX is built on cypherpunk and Web3 values. Code and math replace permission:

- 🔑 **Self-sovereign.** Your identity (policyId) is linked to your wallet's key, not an email, phone number or username someone else
  approves. No account to create, no profile to verify, nothing to sign up for.
- 💾 **You own your data.** Every post, reply, like and follow is a file in *your own* storage on Cardano, not on
  third-party servers. Only your keys can write there.
- 🌐 **Permissionless.** Anyone can post, read, build a new client, and will be able to run a server that hosts and 
mirrors the whole network. No API keys, no app store approval.
- 🧱 **Censorship-resistant.** Your posts live on a public blockchain, where nobody can make them vanish from the
  network. You can block content you don't want to have on your own feed without imposing censorship to others.
- 🏠 **Local-first.** DX works on your device first. Write, like, reply and follow instantly, then save everything to
  Cardano in one go, when *you* decide.
- 🔍 **Open and verifiable.** The protocol is public ([PROTOCOL.md](PROTOCOL.md)), the data is public, and the app
  is one portable HTML file you can read, audit, host and fork. No complex installing required.
- 🛡️ **You decide what you see.** Your Following timeline shows the people you follow. You choose
  whom to block, and your blocklist stays on your device without inform, nor affect other peers.
- 💸 **Cheap and accessible.** The underlying protocol design, **GCFS**, does several efforts to keep costs as low as possible, you may spend around 4 ADAs per usual write on-chain, you only need to have a higher balance (UTXOs) on your wallet to meet Cardano requirements. **Democratized access**

---

## ✨ Features

### Posting

- **Posts and replies** with full threads. An opened reply shows the whole conversation above it, the X way.
- **Quotes**: quote any post or reply, and see every post that quotes it.
- **Likes, reposts and follows**, which you can undo at any time.
- **#hashtags, $cashtags and @mentions.** Hashtags work in any language and with emoji. Mentions point to the
  *account*, never only to a name someone could take later.
- **Rich text** with safe Markdown: **bold**, *italic*, lists, tables, code, quotes and links.
- **Articles**: attach long-form Markdown articles with headings and cover pictures to any post.
- **Pictures**: as many as you like per post, shown in an album with a full-screen viewer. A built-in crop tool
  handles posts, profile photos and banners, and images are compressed on your device before they're saved.
- **IPFS pictures**: use a picture already on IPFS for your photo, banner or article cover.
- **Link previews**: cards for web links, built on your device. Nobody can fake what a link card says.
- **Long posts**: no character limit. Long posts fold behind "Show more".
- **Edit any time, transparently.** Edits are marked "Edited", and anyone can browse the full edit history.
- **Scheduled posts**: pick a future time and your post appears exactly then.
- **Delete** your posts and undo your actions.

### Finding people and posts

- **Home** timeline of the accounts you follow, plus their reposts.
- **Explore**: search by #tag, $cashtag and @person, combined (every term must match).
- **Time travel**: browse any hashtag or search as it was on any past date.
- **Content search**: find a file by the fingerprint of its exact content.
- **Notifications** for replies, likes, reposts, follows and mentions, starting from people you follow.
- **Profiles** with photo, banner, bio, location, website, and lists of followers, following, posts, replies and likes.
- **Handles** with a short code and a unique visual fingerprint (identicon), so look-alike accounts are easy to spot.

### Privacy and safety

- **Picture privacy**: pictures and previews from other websites load automatically, on a click, or never. Your
  choice applies everywhere in DX.
- **Block** accounts on your device. Back up your blocklist, restore it, or move it to another browser.
- **Hardened by design**: strict content security, sanitized Markdown, no scripts or web pages ever loaded from
  posts, protected links, and no requests to your local network.
- **No tracking of your wallet**: DX only asks your wallet for what it needs, and you approve every save.

### Saving to Cardano

- **One approval for everything**: all your pending changes are saved together, with a single wallet approval.
- **Storage page**: review every change still on your device, pick what to save now, and discard what you don't want.
- **Never pay twice**: DX notices changes that are already on Cardano and clears them for you.
- **Wallet your way**: open the wallet as a popup, in a new tab, in this tab, or scan a **QR code** with your phone.
- **Shared accounts**: your identity isn't tied to one address or one device, so multisig and jointly held accounts
  work too.

### Everywhere

- **Phones, tablets and desktops**, with a mobile bottom bar.
- **Three themes**: Lights out, Dim and Light.
- **App icons and rich share cards** when you share a link to DX.

---

## 💙 Inspired by X, built on Cardano

DX isn't here to compete with X.com. It's a tribute: the X experience we love, rebuilt on a decentralized
foundation.

| What DX keeps from X | What Cardano adds |
|---|---|
| The familiar look and feel | **Your account is your wallet key**: no sign-up |
| Posts, replies, threads and quotes | **Your posts live in your own storage on Cardano** |
| Likes, reposts and follows | **An open protocol**: anyone can build a client |
| Hashtags, cashtags and mentions | **Anyone can host or mirror** the network |
| Pictures, link cards and articles | **A public, permanent history**, edits included |
| Home, Explore, Notifications and profiles | **Local-first**: save to Cardano when you decide |

---

## 🧬 How it works

DX exists thanks to three pieces of technology: **Cardano**, **GCFS** and **GCScript DSL**. Without them,
none of this would be possible.

<p align="center">
  <img src="assets/readme/screenshot-feed.jpg" alt="A hashtag feed in DX with an article, a link card and a quote" width="32%" />
  <img src="assets/readme/screenshot-post.jpg" alt="An opened DX post with a table, code, lists, links, tags and mentions" width="32%" />
  <img src="assets/readme/screenshot-profile.jpg" alt="A DX profile with banner, photo, bio and posts" width="32%" />
</p>

### 🔷 Cardano

[Cardano](https://cardano.org) is a proof-of-stake blockchain known for its research-driven design, security and
decentralization. It is DX's permanent, public and neutral foundation: what's written there can't be taken down or
quietly changed. Your account is the key of your Cardano wallet.

### 📂 GCFS: the GameChanger File System

**GCFS is the great protocol behind DX.** Created by [GameChanger Finance](https://gamechanger.finance), it is a
**fully on-chain file system on Cardano**: think of a perpetual Google Drive that lives on the blockchain instead of
on someone's servers. DX uses the GCFS web server and API that GameChanger
[announced publicly](https://x.com/GameChangerOk/status/1834062592060322161).

- **Disks you own.** Each GCFS disk is identified by a Cardano token (a disk token) of your own minting policy. Only
  the holder of that policy's key can write to it: your disks, your rules.
- **Real files and folders.** Files have paths, names and contents, like on your computer, and they are written
  on-chain in Cardano transactions.
- **History for free.** Every write adds a new *layer*. The latest version is what you normally see, and every
  earlier layer stays readable forever. That is how DX shows edit history.
- **Built-in search.** GCFS protocol index file names, keywords, owners and content fingerprints, so apps can find
  files across the whole network without a private database.
- **Anyone can serve it.** A GCFS server is a plain web server that reads the chain and serves its files. Anyone can
  run one, host the network, or mirror it. The data always comes from Cardano, so no server can fake it.
- **Universal addresses.** Every file has a URI like
  `gcfs://<policyId>.<assetName|namespace>@latest://path/to/file`, which works across apps and servers pointing to their latest on-chain versions (layers, versioned write events cryptographically signed by you - *Github on Cardano*).

DX is a **protocol on top of GCFS protocol**: posts, replies, likes, reposts, follows, handles and profiles are small files
with well-defined names, so **any app can read and write the same network**. DX itself needs no specialized backend and no custom
indexer: only a Cardano wallet and a GCFS web server ([PROTOCOL.md](PROTOCOL.md) has the details).

> [!NOTE]
> **GCFS needs your support.** For 5 years, we at GameChanger Finance have built and maintained GCFS for free.
> Despite all our efforts, it hasn't received support from the Cardano ecosystem, including 4 Project Catalyst
> proposals:
> [Fund 10](https://projectcatalyst.io/funds/10/development-and-infrastructure/gamechanger-file-storage-protocol-over-cardano-enhancements-and-http-api-servers),
> [Fund 13](https://projectcatalyst.io/funds/13/cardano-open-developers/gamechanger-open-sourcing-gcfs-to-put-dapps-fully-on-chain-not-in-centralized-nor-external-infrastructure),
> [Fund 14](https://projectcatalyst.io/funds/14/cardano-open-developers/gamechanger-on-chain-file-storage-on-cardano-gcfs)
> and [Fund 15](https://projectcatalyst.io/funds/15/cardano-use-cases-prototype-and-launch/gamechanger-earn-with-on-chain-file-storage-as-a-service)
> (Fund 15 was cancelled). See also
> [all our Catalyst proposals](https://github.com/GameChangerFinance/gamechanger.wallet/blob/main/catalyst/CATALYST.md).
> There is plenty of room for improvement, and we would love more support from the community to keep GCFS growing.
> Using DX is a good way to support us.

### ⚡ GCScript DSL and GameChanger Wallet

**[GCScript DSL](https://gamechangerfinance.github.io/gamechanger.wallet/)** is a language for describing what a wallet
should do (intents) to create open dapps and protocols on Cardano and other ecosystems: build transactions, write GCFS files, sign, submit and return results. It was created and first
implemented in **[GameChanger Wallet](https://wallet.gamechanger.finance)**, by
[GameChanger Finance](https://gamechanger.finance).

- **The dapp suggests, the wallet decides.** DX never touches your keys. It writes a readable GCScript that says
  "save these files to my disks" and hands it to your wallet. You review it, and only you approve it.
- **No extensions or SDKs needed.** A GCScript travels as a plain inspectable (open) link or QR code, so DX stays one HTML file and
  works in any browser, with your wallet as a popup, a tab or on your phone.
- **One approval, many transactions.** One script builds every GCFS write of a save (several disks, uploads and
  actions), then signs and submits them together.
- **Bring your own wallet.** GameChanger Wallet can work with other wallets too: browser extensions, hardware
  wallets, QR, burner, recovery phrases, multisigs, and more.

Learn more in the [official GCScript DSL documentation](https://gamechangerfinance.github.io/gamechanger.wallet/)
and the [GCScript examples](https://github.com/GameChangerFinance/gamechanger.wallet/blob/main/examples/README.md).

---

## 🧪 Public beta: come and own it

DX is young, and **we want the Cardano community to shape it.** This is your chance to help build a social
network that nobody can ever take away from us.

1. **Open DX:** <https://gamechangerfinance.github.io/dx/>
2. **Get a wallet:** open [GameChanger Wallet](https://wallet.gamechanger.finance) on the preprod network (or
   connect the wallet you already use through it, yes even browser extensions or hardware wallets).
3. **Get free test ADA** from the [Cardano testnet faucet](https://docs.cardano.org/cardano-testnets/tools/faucet)
   (choose *Preprod*) or wait some seconds on wallet dashboard for an airdrop offer.
4. **Connect**, create your profile and handle, and post!
5. **Tell us what you think.** Report bugs, ideas and wishes in
   [GitHub Issues](https://github.com/GameChangerFinance/dx/issues), and spread the word with **#DX** and
   **$ADA** on DX itself, and also X of course.

Builders are welcome too: help us improve the protocol, test it, fix bugs or send a pull
request!

> [!IMPORTANT]
> **DX is in public beta on the Cardano Pre-Production testnet (preprod).** Everything you post uses free test
> ADA (tADA) and lives on the testnet. Expect rough edges, help us find them!

> [!NOTE]
> While the protocol is still evolving, we will introduce breaking changes. After one, posts and other data saved
> with an earlier protocol version may no longer show up in DX. They stay on Cardano, but DX may stop reading them.


> [!NOTE]
> Everything on Cardano is public and permanent. Editing or deleting a post takes the old version "off the list",
> but earlier versions stay readable on-chain. Post as you would in a public square.

> [!NOTE]
> Each save to Cardano is a blockchain transaction and costs a small fee. Storing arbitrary data on Cardano is expensive but GCFS clever design saves around 70-80 ADA per transaction. You still have to have that minimum balance your address specially if you are going to save big files on-chain. On Pre-Production Testnet you use free test ADA and GameChanger Wallet provides you with a built-in airdrop.

---

## 🔧 Run it yourself

DX is a **single HTML file** with no local dependencies to install, no build step and no custom backend. Everything is in [`public/`](public/).

**Run it on your computer** with the included [`serve.sh`](serve.sh). It needs Python 3 and serves only the
`public/` folder:

```bash
git clone https://github.com/GameChangerFinance/dx.git
```

```bash
cd dx && ./serve.sh
```

Then open <http://localhost:8000>. To use another port, pass it: `./serve.sh 8787`. Any static web server works
too, as long as it serves `public/` over `http://` or `https://` (not `file://`).

**Host it anywhere.** Serve only the `public/` folder. Ready-made configs with strict security headers are included
for Netlify and Cloudflare Pages ([`_headers`](public/_headers)), Vercel ([`vercel.json`](public/vercel.json)),
Azure Static Web Apps ([`staticwebapp.config.json`](public/staticwebapp.config.json)), Apache
([`.htaccess`](public/.htaccess)), nginx ([`deploy/nginx.conf`](deploy/nginx.conf)) and GitHub Pages.

**Your network, your settings.** In **Settings → Technical** you can point DX at another GCFS server (yours, or a
mirror) and another wallet URL.

**Editing the app?** After any change to `public/index.html`, refresh its security hashes:

```bash
python3 tools/update-csp.py
```

The official site is deployed to GitHub Pages from `main` by
[`.github/workflows/pages.yml`](.github/workflows/pages.yml). The official site may count visits with Google
Analytics. 

---

## 📚 Learn more

- [PROTOCOL.md](PROTOCOL.md): the DX protocol over GCFS, file by file.
- [CHANGELOG.md](CHANGELOG.md): what changed, version by version.
- [GameChanger Finance](https://gamechanger.finance), the team behind GameChanger Wallet, GCFS and GCScript DSL.
- [GameChanger Wallet](https://wallet.gamechanger.finance).
- [GCScript DSL documentation](https://gamechangerfinance.github.io/gamechanger.wallet/).
- [GCFS web server and API announcement](https://x.com/GameChangerOk/status/1834062592060322161).
- [GameChanger's Project Catalyst proposals](https://github.com/GameChangerFinance/gamechanger.wallet/blob/main/catalyst/CATALYST.md).
- [Cardano](https://cardano.org).

## License

DX is licensed under the [MIT License](LICENSE). 

<p align="center"><b>Your keys. Your posts. Your network.</b><br />Built on Cardano · GCFS · GCScript DSL</p>
