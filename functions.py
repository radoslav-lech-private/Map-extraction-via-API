import json

def get_tag_val(row, key):
    tags = row.get("tags", {})
    return tags.get(key, None)


def standardize(str):
    return str.lower().replace('ł','l').replace('ź','z').replace('ż','z').replace('ó','o').replace('ą','a').replace('ę','a').replace('ć','c').replace('ń','n').replace('í','i').replace('ș','s')

def get_coords(city, scope):
    with open('coords.json') as f:
        cities_coords = json.load(f)
    std_name = standardize(city).capitalize()
    return tuple(cities_coords[std_name][scope])

def mm_to_pt(mm):
    return mm * 2.83465  # 1 mm ≈ 2.83465 pt

def pt_to_mm(pt):
    return pt/2.83465