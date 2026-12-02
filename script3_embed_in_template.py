import xml.etree.ElementTree as ET
import re
import json
import cairosvg
from functions import *
import sys

# CITY = 'Bucuresti'
# SCOPE = 'BIG'
# TEMPLATE = 'template_B2_hor'

CITY = sys.argv[1]
SCOPE = sys.argv[2]
TEMPLATE = sys.argv[3]

TEMPLATE_DIR = 'templates'
SVG_MAP_DIR = 'maps_svg'
OUT_SVG_DIR = 'ready_svg'
OUT_PDF_DIR = 'ready_pdf'
CANVAS = TEMPLATE.replace('template','canvas')




with open('template_params.json') as f:
     config = json.load(f)
    
SVG_NS = "http://www.w3.org/2000/svg"
FRAME_W = config[TEMPLATE]["FRAME_W"]
FRAME_H = config[TEMPLATE]["FRAME_H"]
FRAME_X0 = config[TEMPLATE]["FRAME_X0"]
FRAME_Y0 = config[TEMPLATE]["FRAME_Y0"]

ET.register_namespace("", SVG_NS)


# Load target
canvas_tree = ET.parse(f"{TEMPLATE_DIR}/{CANVAS}.svg")
canvas_root = canvas_tree.getroot()
canvas_w = float(canvas_root.attrib['width'].replace('pt','').replace('mm',''))
canvas_h = float(canvas_root.attrib['height'].replace('pt','').replace('mm',''))
# print(f'Template sheet width: {template_root.attrib['width']}')
# print(f'Template sheet height: {template_root.attrib['height']}')



# Load matplotlib SVG
plot_tree = ET.parse(f"{SVG_MAP_DIR}/{standardize(CITY)}_{SCOPE.lower()}_{TEMPLATE.lower()}.svg")
plot_root = plot_tree.getroot()
# print(f'Plot width: {plot_root.attrib['width']}')
# print(plot_root.attrib['height'])
plot_w = float(plot_root.attrib['width'].replace('pt','').replace('mm',''))
plot_h = float(plot_root.attrib['width'].replace('pt','').replace('mm',''))

# Compute uniform scale to fit
scale = FRAME_W/plot_w
print(f'scale: {scale}')

# Create a proper namespaced <g> element
map_group = ET.Element(f"{{{SVG_NS}}}g", attrib={"transform": f"scale({scale}) translate({FRAME_X0/scale},{FRAME_Y0/scale})"})

# Copy all children except <defs>
for child in list(plot_root):
    if not child.tag.endswith("defs"):
        map_group.append(child)


template_tree = ET.parse(f"{TEMPLATE_DIR}/{TEMPLATE}.svg")
template_root = template_tree.getroot()
# template_w = float(template_root.attrib['width'].replace('pt','').replace('mm',''))
# template_h = float(template_root.attrib['height'].replace('pt','').replace('mm',''))

ns_uri = re.match(r"\{(.*)\}", template_root.tag).group(1) if template_root.tag.startswith("{") else ""
ns = {"svg": ns_uri} if ns_uri else {}

target = "MIASTO"
for elem in template_root.iter():
    full_text = "".join(elem.itertext()).strip()
    if target in full_text:
        tag = re.sub(r"\{.*\}", "", elem.tag)
        if elem.text and target in elem.text:
                    elem.text = elem.text.replace(target, CITY)


template_group = ET.Element(f"{{{SVG_NS}}}g")
# Copy all children except <defs>
for child in list(template_root):
    if not child.tag.endswith("defs"):
        template_group.append(child)


# Insert group into target
canvas_root.append(map_group)
canvas_root.append(template_group)


# Save
out_svg_path = f"{OUT_SVG_DIR}/{standardize(CITY)}_{SCOPE.lower()}_{TEMPLATE.lower()}.svg"
out_pdf_path = f"{OUT_PDF_DIR}/{standardize(CITY)}_{SCOPE.lower()}_{TEMPLATE.lower()}.pdf"
canvas_tree.write(out_svg_path)



# #Convert to pdf
cairosvg.svg2pdf(url=out_svg_path, write_to=out_pdf_path)
