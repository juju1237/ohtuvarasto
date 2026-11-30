import unittest

from app import app, tyhjenna, varastot


class TestApp(unittest.TestCase):
    def setUp(self):
        tyhjenna()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def luo(self, nimi="Mehu", tilavuus="100"):
        return self.client.post(
            "/varastot",
            data={"nimi": nimi, "tilavuus": tilavuus},
            follow_redirects=True,
        )

    def muuta(self, toiminto, maara, varasto_id=1):
        return self.client.post(
            f"/varastot/{varasto_id}/{toiminto}",
            data={"maara": maara},
            follow_redirects=True,
        )

    def saldo(self):
        return varastot[1]["varasto"].saldo

    def test_empty_list(self):
        self.assertIn("Ei varastoja", self.client.get("/").get_data(True))

    def test_create_and_list(self):
        vastaus = self.luo()
        self.assertEqual(vastaus.status_code, 200)
        teksti = vastaus.get_data(True)
        self.assertIn("Mehu", teksti)
        self.assertIn("100.0", teksti)
        self.assertEqual(len(varastot), 1)

    def test_post_redirects_to_index(self):
        vastaus = self.client.post(
            "/varastot", data={"nimi": "Mehu", "tilavuus": "100"}
        )
        self.assertEqual(vastaus.status_code, 302)
        self.assertEqual(vastaus.headers["Location"], "/")

        vastaus = self.client.post("/varastot/1/lisaa", data={"maara": "1"})
        self.assertEqual(vastaus.status_code, 302)
        self.assertEqual(vastaus.headers["Location"], "/")

    def test_create_invalid(self):
        for nimi, tilavuus in [("", "10"), ("A", "0"), ("A", "-5"),
                               ("A", "abc"), ("A", "nan"), ("A", "")]:
            self.luo(nimi, tilavuus)
        self.assertEqual(len(varastot), 0)

    def test_create_error_message(self):
        self.assertIn("positiivinen", self.luo("A", "-1").get_data(True))
        self.assertIn("Nimi", self.luo("  ", "1").get_data(True))

    def test_add_and_take(self):
        self.luo()
        self.muuta("lisaa", "40")
        self.assertEqual(self.saldo(), 40)
        self.muuta("ota", "15.5")
        self.assertEqual(self.saldo(), 24.5)

    def test_overfill_rejected(self):
        self.luo(tilavuus="10")
        vastaus = self.muuta("lisaa", "11")
        self.assertIn("ei mahdu", vastaus.get_data(True))
        self.assertEqual(self.saldo(), 0)

    def test_decimal_capacity_after_multiple_additions(self):
        self.luo(tilavuus="0.3")
        self.muuta("lisaa", "0.1")
        vastaus = self.muuta("lisaa", "0.2")
        self.assertNotIn("ei mahdu", vastaus.get_data(True))
        self.assertAlmostEqual(self.saldo(), 0.3)

    def test_overtake_rejected(self):
        self.luo()
        self.muuta("lisaa", "5")
        vastaus = self.muuta("ota", "6")
        self.assertIn("ei ole näin paljon", vastaus.get_data(True))
        self.assertEqual(self.saldo(), 5)

    def test_decimal_overtake_rejected_with_tolerance(self):
        self.luo(tilavuus="0.3")
        self.muuta("lisaa", "0.1")
        self.muuta("lisaa", "0.2")
        vastaus = self.muuta("ota", "0.31")
        self.assertIn("ei ole näin paljon", vastaus.get_data(True))
        self.assertAlmostEqual(self.saldo(), 0.3)

    def test_invalid_amounts(self):
        self.luo()
        for toiminto in ("lisaa", "ota"):
            for maara in ("-1", "0", "x", "inf", ""):
                vastaus = self.muuta(toiminto, maara)
                self.assertIn("positiivinen", vastaus.get_data(True))
        self.assertEqual(self.saldo(), 0)

    def test_unknown_warehouse(self):
        vastaus = self.muuta("lisaa", "1", varasto_id=99)
        self.assertIn("ei löytynyt", vastaus.get_data(True))
