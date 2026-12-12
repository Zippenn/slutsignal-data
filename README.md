# slutsignal-data

Siffror till Sportsikt: tabeller, matcher, trupper, spelare och artiklar.
Filerna i `data/` uppdateras automatiskt och hämtas av servern.

`site/index.html` är sidan som ligger på servern (sportsikt.se). Servern hämtar den också.

## Bilder (data/bilder.json och news.json)

Bara fritt licensierade bilder (t.ex. CC BY, CC BY-SA, CC0 från Wikimedia Commons), egna bilder eller bilder med tillstånd.

- Artikel i data/news.json: lägg till `"img": {"file": "Filnamn_på_Commons.jpg", "by": "Fotograf", "lic": "CC BY-SA 4.0", "alt": "Beskrivning"}`.
- Spelare, förare eller stall i data/bilder.json: `{"indycar:alex-palou": {"file": "...", "by": "...", "lic": "..."}}`. Nyckeln är liga-id och samma slug som i sidans adress.
- I stället för "file" går det att ange "src" (bildadress) och "url" (länk till källan).

Bilderna visas på sportsikt.se. Claude-versionen av sidan kan inte ladda bilder från andra webbplatser och hoppar över dem.
