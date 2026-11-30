raportti katselmoinnista

Päätyikö Copilot toimivaan ja hyvään ratkaisuun
- mielestäni päätyi ainakin osittain, koodi toimi ja esim html oli helposti luettavaa

Miten varmistit, että ratkaisu toimii?
- testasin manuaalisesti sovelluksen toimintaa ja tarkistin eri tilanteita ja error viestit
- testikoodin ajaminen oli jotenkin hankalaa

Tekikö agentti testit, ja olivatko ne hyviä?
- teki testit vaikuttivat ainakin hyviltä

Oliko koodi selkeää
- koodista saa lähes kaikista kohdista helposti selville mitä se tekee, esim metodien nimet ovat suoraviivaisia
- koodissa oli jotain mielenkiintoisia kohtia, joita en itse olisi tehnyt. esim app.py funktiossa virhe_muutoksessa(...) käytettiin math kirjastoa ja muuttujien nimet ovat outoja

Opitko jotain uutta Copilotin tekemää koodia lukiessasi
- Copilot tekee redirect pyynnöt vähän eri tavalla. se käyttää flaskin url_for tyyliä:
	- esim return redirect(url_for("index"))
