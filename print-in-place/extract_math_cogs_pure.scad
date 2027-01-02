include <pip_gear_module.scad>

// Standalone script for ONLY the mathematically verified cogs (zero case code)
translate([0, 0, 0]) {
    difference() {
        precise_gear(teeth_count, r_pitch);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}

translate([center_dist * cos(0), center_dist * sin(0), 0]) {
    rotate([0, 0, 191.25])
    difference() {
        precise_gear(teeth_count, r_pitch);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}

translate([center_dist * cos(120), center_dist * sin(120), 0]) {
    rotate([0, 0, 311.25])
    difference() {
        precise_gear(teeth_count, r_pitch);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}

translate([center_dist * cos(240), center_dist * sin(240), 0]) {
    rotate([0, 0, 431.25])
    difference() {
        precise_gear(teeth_count, r_pitch);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}
