import subprocess
import os
import sys

# usage: slice_coin.py [model.stl] [out.gcode]
model = sys.argv[1] if len(sys.argv) > 1 else "coin/trolley_coin.stl"
output = sys.argv[2] if len(sys.argv) > 2 else "trolley_coin_closed.gcode"

cmd = [
    "docker", "run", "--rm",
    "-v", f"{os.getcwd()}:/data:z",
    "-e", "CURA_ENGINE_SEARCH_PATH=/definitions:/extruders",
    "markretallackhome/curaengine5", "slice",
    "-j", "/definitions/entina_tina2.def.json",
    "-o", f"/data/{output}",
    "-s", "roofing_layer_count=0",
    "-s", "flooring_layer_count=0",
    "-s", "layer_height=0.2",
    "-s", "infill_sparse_density=20",
    "-s", "material_print_temperature=200",
    "-s", "material_print_temperature_layer_0=210",
    "-s", "speed_travel=65",
    "-s", "speed_print=25",
    "-s", "speed_wall_0=20",
    "-s", "machine_width=100",
    "-s", "machine_depth=100",
    "-s", "center_object=true",
    "-s", "raft_margin=8",
    "-s", "raft_base_margin=8",
    "-s", "raft_interface_margin=8",
    "-s", "raft_surface_margin=8",
    "-s", "raft_airgap=0.25",
    "-s", "machine_start_gcode=;MachineType:ENTINA TINA2\n;FilamentType:PLA\n;InfillDensity:20\n;Extruder0Temperature:200\n\n;(**** start.gcode for tina2****)\nM203 Z15\nM104 S150\nG28 Z\nG28 X Y\nG1 X55 Y55 F1000\nG29\nM107\nG90\nM82\nM109 S210\nG92 E0\nG1 X90 Y6 Z0.27 F2000\nG1 X20 Y6 Z0.27 E15 F1000\nG92 E0\nM203 Z5",
    "-l", f"/data/{model}"
]

subprocess.run(cmd, check=True)
print("Sliced successfully via python script!")
