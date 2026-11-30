import math

from flask import Flask, flash, redirect, render_template, request, url_for

from varasto import Varasto

app = Flask(__name__)
app.config["SECRET_KEY"] = "varasto-dev-key"

varastot = {}
laskuri = {"seuraava_id": 1}


def tyhjenna():
    varastot.clear()
    laskuri["seuraava_id"] = 1


def lue_positiivinen(arvo):
    try:
        luku = float(arvo)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(luku) or luku <= 0:
        return None
    return luku


def hae_varasto(varasto_id):
    return varastot.get(varasto_id)


@app.route("/")
def index():
    return render_template("index.html", varastot=varastot)


def virhe_luonnissa(nimi, tilavuus):
    if not nimi:
        return "Nimi ei saa olla tyhjä."
    if tilavuus is None:
        return "Tilavuuden tulee olla positiivinen luku."
    return None


@app.route("/varastot", methods=["POST"])
def luo_varasto():
    nimi = request.form.get("nimi", "").strip()
    tilavuus = lue_positiivinen(request.form.get("tilavuus"))
    virhe = virhe_luonnissa(nimi, tilavuus)
    if virhe:
        flash(virhe, "error")
        return redirect(url_for("index"))
    varastot[laskuri["seuraava_id"]] = {
        "nimi": nimi,
        "varasto": Varasto(tilavuus),
    }
    laskuri["seuraava_id"] += 1
    flash(f"Varasto '{nimi}' luotu.", "success")
    return redirect(url_for("index"))


def virhe_muutoksessa(varasto, maara, lisays):
    if maara is None:
        return "Määrän tulee olla positiivinen luku."
    if lisays and maara > varasto.paljonko_mahtuu() and not math.isclose(
        maara, varasto.paljonko_mahtuu(), rel_tol=0, abs_tol=1e-9
    ):
        return "Varastoon ei mahdu näin paljon."
    if not lisays and maara > varasto.saldo and not math.isclose(
        maara, varasto.saldo, rel_tol=0, abs_tol=1e-9
    ):
        return "Varastossa ei ole näin paljon tavaraa."
    return None


def suorita_muutos(tiedot, maara, lisays):
    if lisays:
        tiedot["varasto"].lisaa_varastoon(maara)
        return f"Lisättiin {maara:g} varastoon '{tiedot['nimi']}'."
    tiedot["varasto"].ota_varastosta(maara)
    return f"Otettiin {maara:g} varastosta '{tiedot['nimi']}'."


def kasittele_muutos(varasto_id, lisays):
    tiedot = hae_varasto(varasto_id)
    if tiedot is None:
        flash("Varastoa ei löytynyt.", "error")
        return redirect(url_for("index"))
    maara = lue_positiivinen(request.form.get("maara"))
    virhe = virhe_muutoksessa(tiedot["varasto"], maara, lisays)
    if virhe:
        flash(virhe, "error")
    else:
        flash(suorita_muutos(tiedot, maara, lisays), "success")
    return redirect(url_for("index"))


@app.route("/varastot/<int:varasto_id>/lisaa", methods=["POST"])
def lisaa(varasto_id):
    return kasittele_muutos(varasto_id, True)


@app.route("/varastot/<int:varasto_id>/ota", methods=["POST"])
def ota(varasto_id):
    return kasittele_muutos(varasto_id, False)


if __name__ == "__main__":
    app.run(debug=False)
