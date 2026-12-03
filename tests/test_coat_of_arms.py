import unittest

import numpy as np
import pymupdf

from coat_of_arms import canonical_country, country_match, header_country


def unit(*values):
    vector = np.asarray(values, dtype=float)
    return vector / np.linalg.norm(vector)


class CountryNameTests(unittest.TestCase):
    def test_long_forms_spellings_and_lost_spaces(self):
        cases = {"The Republic of Portugal": "Portugal", "Commonwealth ofAustralia": "Australia",
                 "United Kingdom of Great Brittain and Northern Ireland": "United Kingdom",
                 "The Republic of South Sudan": "South Sudan", "Republic of the Sudan": "Sudan",
                 "Democratic Republic of the Congo": "DR Congo", "Republic of the Congo": "Republic of the Congo",
                 "Islamic Republic of Iran (IRI)": "Iran", "The Sultanate of Oman": "Oman"}
        for text, country in cases.items():
            self.assertEqual(canonical_country(text), country, text)

    def test_names_are_matched_as_whole_words(self):
        self.assertEqual(canonical_country("Arirang TV"), "Arirang Tv")  # contains "iran"

    def test_delegations_and_representations_are_standardised_like_countries(self):
        for header, expected in [("Delegation: The French Republic", "France"),
                                 ("Representation: Kingdom of Spain", "Spain")]:
            document = pymupdf.open()
            page = document.new_page()
            page.insert_text((72, 60), header + "\nName of Committee: WHO")
            self.assertEqual(header_country(page), expected)

    def test_outlets_and_clubs_are_never_mapped_to_countries(self):
        for header, expected in [("Country Name: Republic of Portugal", "Portugal"),
                                 ("News Outlet: NHK World-Japan", "Nhk World Japan"),
                                 ("Club: FC Barcelona", "Fc Barcelona")]:
            document = pymupdf.open()
            page = document.new_page()
            page.insert_text((72, 60), header + "\nName of Committee: WHO")
            self.assertEqual(header_country(page), expected)


class MatchTests(unittest.TestCase):
    def setUp(self):
        self.bank = np.asarray([unit(1, 0, 0), unit(.9, .1, 0), unit(0, 1, 0), unit(0, 0, 1)])
        self.countries = ["Spain", "Spain", "Portugal", "Ireland"]

    def test_matching_and_mismatched_emblems(self):
        result = country_match(unit(1, .05, 0), "Spain", self.bank, self.countries)
        self.assertEqual((result["emblem_status"], result["own_rank"]), ("matches", 1))
        result = country_match(unit(1, .05, 0), "Portugal", self.bank, self.countries)
        self.assertEqual(result["emblem_status"], "review")
        self.assertIn("Spain", result["emblem_flag"])

    def test_own_emblem_is_left_out_and_unknown_countries_are_not_judged(self):
        result = country_match(self.bank[3], "Ireland", self.bank, self.countries, exclude=3)
        self.assertEqual(result["emblem_status"], "no reference for this country")
        self.assertEqual(country_match(self.bank[0], None, self.bank, self.countries)["emblem_status"],
                         "no country label")


if __name__ == "__main__":
    unittest.main()
