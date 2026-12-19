"""2020 census resident population by state, in millions, rounded to 0.01.

entered by hand from the 2020 census (api.census.gov is not reachable from this
environment). only used to rank states per capita, so rounding does not matter.
"""
POP_2020_M_DICT = {
    "Alabama": 5.02, "Alaska": 0.73, "Arizona": 7.15, "Arkansas": 3.01, "California": 39.54,
    "Colorado": 5.77, "Connecticut": 3.61, "Delaware": 0.99, "District of Columbia": 0.69,
    "Florida": 21.54, "Georgia": 10.71, "Hawaii": 1.46, "Idaho": 1.84, "Illinois": 12.81,
    "Indiana": 6.79, "Iowa": 3.19, "Kansas": 2.94, "Kentucky": 4.51, "Louisiana": 4.66,
    "Maine": 1.36, "Maryland": 6.18, "Massachusetts": 7.03, "Michigan": 10.08,
    "Minnesota": 5.71, "Mississippi": 2.96, "Missouri": 6.15, "Montana": 1.08,
    "Nebraska": 1.96, "Nevada": 3.10, "New Hampshire": 1.38, "New Jersey": 9.29,
    "New Mexico": 2.12, "New York": 20.20, "North Carolina": 10.44, "North Dakota": 0.78,
    "Ohio": 11.80, "Oklahoma": 3.96, "Oregon": 4.24, "Pennsylvania": 13.00,
    "Rhode Island": 1.10, "South Carolina": 5.12, "South Dakota": 0.89, "Tennessee": 6.91,
    "Texas": 29.15, "Utah": 3.27, "Vermont": 0.64, "Virginia": 8.63, "Washington": 7.71,
    "West Virginia": 1.79, "Wisconsin": 5.89, "Wyoming": 0.58,
}

# regions used to test the prediction: coasts vs midwest vs arid west.
# east coast = census northeast + south atlantic, minus inland wv
REGION_DICT = {
    **{s: "East Coast" for s in [
        "Maine", "New Hampshire", "Vermont", "Massachusetts", "Rhode Island", "Connecticut",
        "New York", "New Jersey", "Pennsylvania", "Delaware", "Maryland",
        "District of Columbia", "Virginia", "North Carolina", "South Carolina", "Georgia",
        "Florida"]},
    **{s: "West Coast" for s in ["California", "Oregon", "Washington"]},
    **{s: "Midwest" for s in [
        "Ohio", "Indiana", "Illinois", "Michigan", "Wisconsin", "Minnesota", "Iowa",
        "Missouri", "North Dakota", "South Dakota", "Nebraska", "Kansas"]},
    **{s: "Arid / Mountain West" for s in [
        "Arizona", "Nevada", "New Mexico", "Utah", "Colorado", "Idaho", "Montana", "Wyoming"]},
    **{s: "Inland South" for s in [
        "West Virginia", "Kentucky", "Tennessee", "Alabama", "Mississippi", "Arkansas",
        "Louisiana", "Oklahoma", "Texas"]},
    **{s: "Alaska / Hawaii" for s in ["Alaska", "Hawaii"]},
}
