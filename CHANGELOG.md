# Changelog

## [1.2.42] / Badoo [1.1.12] - 2026-12-14

### Fixed
- Badoo → Discord: `_last_directional_bubble` pri novej prichádzajúcej bubline
  **bez ešte hydratovaného smeru** skákalo na staršiu „out“ správu a poller
  to bral ako „naša“ — preview cache sa posunula a Discord notifikácia
  **natrvalo vypadla**. Teraz sa berie najnovšia obsahová bublina; neznámy
  smer = retry (cache ostáva).
- Poller: ak Discord už prebehlo (`seen`), ale `commit_preview` zlyhalo,
  ďalší cyklus preview znova commitne (neskáče ticho).

## [1.2.41] / Badoo [1.1.11] - 2026-12-07

### Fixed
- Badoo → Discord: nové správy sa niekedy **stratili** — keď chat ešte nemal
  načítané bubliny / smer bol neznámy, poller to bral ako „naša správa“ a
  **natrvalo** zapísal nový preview do cache. Teraz sa cache posunie len pri
  istom „out“ bubble; inak sa retryuje. `_wait_for_chat_messages` už nekončí
  na samotnom composerí (ako Tinder — čaká na bubliny).
- Detekcia smeru bublín: tokenizácia class (nie substring `in`/`out`), geometria
  voči chat panelu (nie `window.innerWidth`), filter vnorených DOM node.
- Voice preview v inboxe (samotné `0:42`) sa už nevyprázdni time-stripom.
- `/api/badoo/incoming` znova forwarduje `message_type` / audio payload (prepis).
- Discord Kontext: späť jedna primárna bublina (bez zlepeného staršieho quote).

## [1.2.40] / Badoo [1.1.10] / Tinder [1.2.22] - 2026-11-18

### Fixed
- Badoo / Tinder noVNC login: CAPTCHA puzzle bez obrázkov — Chrome mal
  `images: block` aj pri `headless=false`. Obrázky sa blokujú len v headless poll režime.

## [1.2.39] / Badoo [1.1.9] - 2026-10-08

### Fixed
- Dating Discord (ED / Tinder / Badoo): po výbere `1`–`5` a odoslaní sa znova
  **postol** prompt pre ďalšiu konverzáciu vo fronte (duplicitná „Nová správa“ /
  správa z minulosti). Teraz sa existujúca Discord správa len **upraví**
  (`edit_existing`).

### Changed
- Badoo incoming (extrakcia správ / Discord Kontext pri príchode) vrátené na stav
  pred 1.1.8 — pri novej správe ostáva pôvodné správanie; mení sa len post-send.

## [1.2.38] / Badoo [1.1.8] - 2026-10-08

### Fixed
- Discord Kontext (Badoo): do „Posledná odpoveď“ sa lepila zbytočná staršia správa
  (join po sebe idúcich bublín / vnorený quote v DOM). Bot berie jednu bublinu
  (preferuje zhodu s inbox preview), odfiltruje vnorené node a orchestrátor
  v Discord prompte ukáže len primárny blok aj pri starom zlepenom payloade.
  *(1.1.9: incoming časť revertnutá — pozri vyššie.)*

## [1.2.37] / Tinder [1.2.21] / Badoo [1.1.7] / Elite Date [1.3.18] - 2026-09-29

### Fixed
- Discord `1`–`4` na Tinderi: orchestrátor hlásil **timeout po 90s**, hoci Selenium odpoveď
  medzičasom odoslal (false-negative). Príčina: `_find_message_input` / `_find_send_button`
  čakali **30 s na každý** CSS selektor namiesto jedného spoločného deadline.
- Poll teraz **ustúpi** `/send` (`send_waiters`), timeout orchestrátora → bot je **180 s**
  a chybová hláška upozorní, že odpoveď sa mohla aj tak odoslať (Tinder / Badoo / ED).

## [1.2.36] - 2026-08-18

### Changed
- Dating návrhy default **GPT `gpt-4.1`** (starý default `gpt-4o` sa pri generovaní berie ako `gpt-4.1`)
- Teplota návrhov znížená z 0.85/0.95 na **0.55** (regenerácia 0.65) — stabilnejšie slovenské skloňovanie
- System prompt: tvrdé pravidlá na pády / predložkové väzby + dodržiavanie skillu z dashboardu

## [1.2.35] / Badoo [1.1.6] - 2026-08-18

### Added
- **Badoo audio správy:** bot vytiahne audio z chatu, orchestrátor ho prepíše do textu a pošle do Discordu spolu s AI návrhmi
- **Gemini pre Badoo návrhy:** `DATING_REPLY_PROVIDER=gemini` + `GEMINI_API_KEY`; v Discorde aj `6 gemini` / `6 gpt`
- HA Nastavenia orchestrátora: provider, Gemini kľúč a model pre dating návrhy / audio prepis

## [1.2.34] - 2026-08-11

### Fixed
- Discord bot: načítava posledných **~5 výmen** priamo z Discord kanála (nie len RAM po
  reštarte). Router aj chat vidia históriu správ v chate.

## [1.2.33] - 2026-08-05

### Fixed
- Dating Discord: **4 AI návrhy** boli nestabilné — user prompt stále žiadal „dve“ odpovede,
  chýbajúce `option_3/4` sa dopĺňali `(prázdna odpoveď)` a dlhý kontext sa orezal na 1900 znakov
  (zmizli 3–4). Návrhy sú teraz hore v správe, GPT retry pri <4 variantách, `6` upraví pôvodnú správu.

## [1.2.32] - 2026-08-04

### Changed
- Dating Discord handoff (Elite Date / Tinder / Badoo): **4 AI návrhy** (`1`–`4`),
  **5** = voľná odpoveď (`5 text`), **6** = nové návrhy od AI (predtým `1/2` + `3` + `4`).

## [1.2.31] - 2026-08-03

### Fixed
- Orchestrátor → Badoo `/send`: DNS hash mismatch (`8c003d88-haos-badoo` vs live store hash
  `03146090-…`) — `addon_dns.resolve_url` prepíše `badoo_bot_url` / Tinder / ED pri štarte.
  Bez update orchestrátora ostávala stará URL v Nastaveniach a Discord odpovede padali na Errno -5.

## [1.2.30] / Badoo [1.1.0] - 2026-08-03

### Added
- **Badoo inbox + Discord handoff** (ako Tinder): poll → `POST /api/badoo/incoming` → GPT návrhy →
  Discord `1/2/3/4` → `POST /send`
- `badoo_dispatch` / `badoo_state.json` / `badoo_reply_provider`; Discord routing podľa „Badoo“ v prompte
- Default `poll_enabled=true` po overení loginu; Elite Date a Tinder bezo zmeny

## [1.2.29] / Badoo [1.0.0] - 2026-08-03

### Added
- **HAOS Badoo Bot** (`badoo_bot/`, slug `haos_badoo`): tretia zoznamka popri Elite Date a Tinder —
  prvé prihlásenie cez noVNC **6081** + Google, Chrome profil `/data/chrome-profile`, API **8602**
- Orchestrátor: `badoo_bot_url` / `badoo_auto_send`, DNS resolve; `dating_status` teraz ED + Tinder + Badoo
- Elite Date a Tinder ostávajú bez zmeny (8600 / 8601). Inbox/Discord pre Badoo až po overení loginu

## [1.2.28] / Elite Date [1.3.17] / Tinder [1.2.20] - 2026-07-25

### Added
- **DOCS.md** for all three add-ons (HA Documentation tab): setup, peer DNS, links to public GitHub README, optional PayPal tip

## Elite Date [1.3.16] - 2026-07-22

### Fixed
- Chrome štart: reset profilu + fallback `/tmp`, Dockerfile knižnice (libgbm, nss3…)
- **Rebuild Docker image** add-onu po update

## Elite Date [1.3.15] / [1.3.14] / [1.3.13] - 2026-07-20

### Fixed
- Morning greet + poll: obnova Chromium session po páde, viac pokusov
- Poll: scroll inboxu, detekcia správ ako Tinder

## Tinder [1.2.19] / [1.2.18] - 2026-07-20

### Fixed
- Tinder poll: scroll inboxu, rebuild session, Discord retry po timeoute

## [1.2.26] - 2026-07-19

### Fixed
- **Čierna obrazovka v noVNC (:6082):** Pri štarte sa automaticky otvorí Chromium
  s návodom. Tlačidlo „Obnoviť VNC“ na dashboarde. Google login až po
  „Prihlásiť cez VNC“.

## [1.2.25] - 2026-07-19

### Fixed
- **Konflikt portu 6080 s Tinder botom:** Orchestrátor noVNC (Google login) beží na
  **6082**, Tinder si ponecháva **6080**. Oba add-ony môžu bežať súčasne.

## [1.2.24] - 2026-07-19

### Changed
- **Google login cez noVNC** (ako Tinder), nie web redirect:
  - Switch `google_accounts_enabled` → po Reštarte beží noVNC na porte **6082**.
  - Otvor `http://<IP_HA>:6082/vnc.html` → dashboard „Prihlásiť cez VNC“ →
    Chromium na VNC displeji → Google consent → tokeny Gmail + Kalendár.
  - Image: Chromium + Xvfb + x11vnc + noVNC. OAuth client typu **Desktop**.

## [1.2.23] - 2026-07-19

### Added
- **Google účty (multi-account Gmail + Kalendár):**
  - Prepínač, registry `google_accounts.json` + `google_tokens/`, viac účtov.
  - API `/api/google/*`, router param `account`.

## [1.2.21] / Elite Date [1.3.11] / Tinder [1.2.17] - 2026-07-18

### Added
- Discord pri novej ED/Tinder správe: bot stiahne fotku profilu a webhook ju zobrazí
  ako prílohu (embed). Ak sa fotka nestiahne, ostane textová správa.

## [1.2.20] / Elite Date [1.3.10] / Tinder [1.2.16] - 2026-07-18

### Added
- Morning greet: Discord súhrn **vždy** (úspech, 0 pozdravov aj zlyhanie).
- AI návrhy ED/Tinder: bot pošle **históriu konverzácie** (nie len poslednú správu);
  GPT z nej skladá 2 odpovede.


## [1.2.19] - 2026-07-17

### Added
- Nastavenie **Model pre AI návrhy (ED + Tinder)** (`dating_reply_model`, default `gpt-4o`) —
  oddelené od lacného `openai_model` (routing/chat = `gpt-4o-mini`).

## [1.2.18] - 2026-07-17

### Added
- Dashboard: veľký viacriadkový editor **Skill pre AI návrhy (ED + Tinder)** + `GET/PUT /api/dating-skill`
  (HA Nastavenia majú len jednoriadkové `str?` — editor na webe je zdroj pravdy).

### Changed
- Silnejší system prompt + bundled skills pre návrhy odpovedí (menej klišé, nadväznosť na detail).
- Prázdne HA pole `dating_reply_skill` už **nevymazáva** skill uložený cez dashboard.

### Fixed
- Auto odoslať z Orchestrátora: pri výbere `1/2/3` v Discorde sa rešpektuje
  `elitedate_auto_send` / `tinder_auto_send` (predtým `submit=false` z queue blokovalo nastavenie).

## [1.2.17] / Tinder [1.2.15] / Elite Date [1.3.9] - 2026-07-17

### Added
- Tinder bot: prepínač **Auto odoslať odpoveď** v Nastaveniach add-onu (nielen v Orchestrátore).

### Fixed
- Discord kontext: celá posledná správa (všetky odseky/bubliny jedného ťahu), nie len posledné 2–3 slová.

## Tinder [1.2.14] / Elite Date [1.3.8] - 2026-07-17

### Fixed
- Chrome 150 crash loop (`Unable to receive message from renderer` / `invalid session id`) — odstránené `--single-process`.
- Tinder `/send`: spoľahlivejšie čakanie na textarea + jasnejšie chyby.

## [1.2.16] / Tinder [1.2.13] / Elite Date [1.3.7] - 2026-07-16

### Fixed
- Discord výber `1/2` na Tinderi: orchestrátor mal timeout **10 s** na `/send` → prázdna chyba
  `Nepodarilo sa vložiť odpoveď cez bota:` (`httpx.ReadTimeout` bez textu).
  Teraz 90 s + čitateľná správa (URL, auto_send, typ chyby).

## [1.2.15] - 2026-07-16

### Added
- Discord Tinder/Elite Date: voľba **4️⃣ nové návrhy odpovedí** (alebo text „Navrhni ďalšie odpovede“) —
  vygeneruje nové AI návrhy a znova pošle prompt so rovnakým ID vlákna.

## [1.2.14] - 2026-07-16

### Fixed
- AI návrhy: providers čítajú `dating_reply_skill` (oprava AttributeError po zlúčení polí).

## [1.2.13] - 2026-07-16

### Changed
- Jeden spoločný textbox **Skill pre AI návrhy (ED + Tinder)** namiesto dvoch polí.

## [1.2.12] - 2026-07-16

### Added
- Nastavenia: skill pre AI návrhy odpovedí v Discorde (GPT zohľadní pri 2 návrhoch).

## Elite Date [1.3.6] - 2026-07-15

### Added
- Ranné pozdravy: paginácia **Ďalšie** na Noví členovia — po prvej stránke načíta ďalšie karty.

## Elite Date [1.3.5] / Orchestrátor [1.2.11] - 2026-07-15

### Added
- ED: nastavenie **Max. prehľadaných profilov** (`morning_greet_max_opens`, default 20).
- ED → Orchestrátor → Discord: ranný súhrn s menami a počtom pozdravených / prehľadaných.
- Endpoint `POST /api/elitedate/morning_greet`.

## Elite Date [1.3.4] - 2026-07-15

### Changed
- Ranné pozdravy: `morning_greet_max_profiles` počíta len **odoslané** „Ahoj :-)“.
  Profily s históriou sa preskakujú, kým sa nenájde cieľový počet prázdnych chatov.

## Elite Date [1.3.3] - 2026-07-15

### Fixed
- Ranné pozdravy: reálne DOM selektory (`btn-partner-filter`, `#search_filter_form_*`,
  `#search_filter_form_submit`, `a.c-card`, `a.send-message-btn`) — oprava
  „Filtrovať button not found“ (text v nested span + omylom zatvorený filter panel).

## Elite Date [1.3.2] - 2026-07-15

### Fixed
- ED poll ako Tinder: detekcia nových správ cez plain preview cache + otvorenie chatu podľa ID (oprava stale DOM / stratených notifikácií).

## Elite Date [1.3.1] - 2026-07-15

### Fixed
- Docker image teraz obsahuje `morning_greet.py` (inak import crash pri štarte).
- `TZ=Europe/Bratislava` pre ranný beh o 07:00 lokálne.

## [1.2.10] / Elite Date [1.2.9] / Tinder [1.2.12] - 2026-07-15

### Added
- Elite Date: prepínač **Automatické sledovanie správ** (`poll_enabled`) — rovnako ako Tinder.
  VYPNUTÉ pri používaní webu; Discord `/send` ostáva aktívny.
- `dating_status` zobrazí, keď je ED poll vypnutý.

## [1.2.9] / Elite Date [1.2.8] / Tinder [1.2.11] - 2026-07-15

### Fixed
- DNS hash sa berie zo **Supervisor** (skutočný slug, napr. `03146090-haos-*`), nie z hardcoded `8c003d88`.
- Ak je v Nastaveniach iný hash než na HA, pri štarte sa prepíše podľa nainštalovaných add-onov.
- Tip: nepoužívaj Elite Date / Tinder **web naraz** so zapnutým botom — server často vyhodí Selenium session.

## [1.2.8] / Elite Date [1.2.7] / Tinder [1.2.10] - 2026-07-15

### Fixed
- Stuck `http://haos_elitedate:8600` / `haos_tinder` v Nastaveniach: pri štarte sa prepíšu cez Supervisor API na `http://8c003d88-haos-*`.
- Discord: „správy na ed?“ / „elite dáte“ už nejde do Gmailu (keyword intercept → `dating_status`).
- Pri štarte Discord alert, ak dating boty majú zlú URL alebo sú nedostupné.

## [1.2.7] / Elite Date [1.2.6] / Tinder [1.2.9] - 2026-07-15

### Fixed
- Vrátené predvolené URL `http://8c003d88-haos-*` (ako v 1.2.5) — prázdne „auto“ polia z 1.2.6 späť neplatia.
- Ak už máš fill-in hostname a boty bežia, nič nemen. Po update stačí restart orchestratora.

## 1.2.5

- **GitHub DNS fix:** hostname je `{repo_hash}-haos-*` (u nás `8c003d88-…`), nie `local-haos-*`
- Auto-resolve cez Supervisor API + oprava `options.json` pri štarte
- `local-haos-*` / `haos_*` sa považujú za neplatné a prepíšu sa

## 1.2.4

- Force DNS migrácia + startup banner `image version=…`
- Refuse start pri zjavne zlých dating URL

## 1.2.3

- Elite Date: detekcia správ cez JSON preview cache (ako Tinder)
- Perzistentné `.conversation_previews.json` pre ED aj Tinder v `/data`
- Aktualizácia len cez GitHub Obchod (`deploy/UPDATE_VIA_GITHUB.md`) — bez `/addons` sync

## 1.2.2

- Robustná DNS migrácia hostnamov (`haos_*` → `local-haos-*`) pri každom štarte
- Startup probe Elite Date / Tinder (`/health`) — jasný log ak DNS/URL zlyhá
- Nový tool `dating_status` (Discord: „správy na ed?“ už nejde do Gmailu)

## 1.2.1

- Oprava DNS medzi add-onmi: `local-haos-*` namiesto neplatného `haos_*`
- Auto-migrácia starých URL pri štarte (`run.sh`)

## 1.2.0

- Možnosti v HA UI: OpenAI, HA token, Discord, ED/Tinder URL, počasie
- Sync `/data/options.json` → `/data/orchestrator/config/.env` pri štarte
- Slovenské popisy polí v Nastaveniach (`translations/sk.yaml`)

## 1.1.1

- Oprava Docker buildu: žiadny `COPY .env` (súbor nie je v gite)
- `.dockerignore` vylučuje ED/Tinder/chrome-profile z kontextu orchestrátora

## 1.1.0

- Ľahký image bez Chromium — Elite Date a Tinder sú samostatné add-ony
- Orchestrátor nespúšťa Selenium procesy

## 1.0.1

- Monolitický image s Chromium a oboma botmi (zastarané)
