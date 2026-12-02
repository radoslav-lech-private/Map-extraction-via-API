import subprocess

CITY = "LAGO DI COMO"
SCOPE = "MEDIUM"
TEMPLATE = "template_60x40_ver"


# processes = [
#     ["python", "script1_get_geodata.py", CITY, SCOPE, TEMPLATE],
#     ["python", "script2_get_svg_map.py", CITY, SCOPE, TEMPLATE],
#     ["python", "script3_embed_in_template.py", CITY, SCOPE, TEMPLATE]
# ]

processes = [
    ["python", "script2_get_svg_map.py", CITY, SCOPE, TEMPLATE],
    ["python", "script3_embed_in_template.py", CITY, SCOPE, TEMPLATE]
]

for cmd in processes:
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print(f"❌ {cmd[1]} failed, stopping.")
        break