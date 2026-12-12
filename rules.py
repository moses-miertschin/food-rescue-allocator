"""Food rules for matching pallets to partners (owner: Moses).

Planning rules, not food-safety rules: anything at or past its date goes to staff.
"""

# A pallet is near-date when it has this many days left or fewer.
URGENT_DAYS = 3


def is_past_date(est_days_left):
    """Less than one day left: staff make the food-safety call, we never match it."""
    return est_days_left < 1


def space_kind(storage):
    """Which storage count a pallet uses up: 'cold' (cooler or freezer) or 'dry'."""
    return "dry" if storage == "Dry" else "cold"


def storage_fits(storage, agency):
    """Refrigerated needs a cooler, Frozen needs a freezer, Dry fits anywhere with dry space."""
    if storage == "Refrigerated":
        return agency.has_cooler == "yes"
    if storage == "Frozen":
        return agency.has_freezer == "yes"
    return True


def space_words(storage):
    return {"Refrigerated": "cooler space", "Frozen": "freezer space"}.get(storage, "dry storage space")
