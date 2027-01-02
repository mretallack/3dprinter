#!/bin/bash
set -u
cd "$(dirname "$0")"
START="$(cat start.gcode)"

slice() {
  local in="$1" out="$2"
  docker run --rm -v "$(pwd):/data:z" -e CURA_ENGINE_SEARCH_PATH=/definitions:/extruders \
    markretallackhome/curaengine5 slice \
    -j /definitions/entina_tina2.def.json \
    -o "/data/$out" \
    -s roofing_layer_count=0 -s flooring_layer_count=0 \
    -s layer_height=0.2 -s infill_sparse_density=20 \
    -s material_print_temperature=200 -s material_print_temperature_layer_0=210 \
    -s speed_print=25 -s speed_wall_0=20 -s speed_travel=65 \
    -s machine_width=100 -s machine_depth=100 -s center_object=true \
    -s raft_margin=8 -s raft_base_margin=8 -s raft_interface_margin=8 -s raft_surface_margin=8 \
    -s raft_airgap=0.30 \
    -s "machine_start_gcode=$START" \
    -l "/data/$in" >/dev/null 2>&1
  sed -i 's/M109 S{material_print_temperature_layer_0}/M109 S210/' "$out" 2>/dev/null
}

for f in "Christmas Tree Bottom" "Christmas Tree Layer 1" "Christmas Tree Layer 2" \
         "Christmas Tree Layer 3" "Christmas Tree Layer 4" "Christmas Tree Layer 5" \
         "Christmas Tree Layer 6" "Christmas Tree Layer 7" "Christmas Tree Stick" \
         "Christmas Tree Top"; do
  safe=$(echo "$f" | tr ' ' '_' | tr -cd 'A-Za-z0-9_-')
  echo "=== $f"
  slice "$f.stl" "$safe.gcode"
done

echo "=== plate_a"
slice plate_a.stl plate_a.gcode
echo "=== plate_b"
slice plate_b.stl plate_b.gcode
echo DONE
