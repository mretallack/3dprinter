include <pip_gear_module.scad>

// Extract just the robust 16-tooth cogs (Sun + 3 Planets) at their phased orientations
translate([0, 0, wall_t + pip_gap]) {
    difference() {
        robust_gear(16, r_sun);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}

translate([center_dist * cos(0), center_dist * sin(0), wall_t + pip_gap]) {
    rotate([0, 0, 191.25])
    difference() {
        robust_gear(16, r_planet);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}

translate([center_dist * cos(120), center_dist * sin(120), wall_t + pip_gap]) {
    rotate([0, 0, 311.25])
    difference() {
        robust_gear(16, r_planet);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}

translate([center_dist * cos(240), center_dist * sin(240), wall_t + pip_gap]) {
    rotate([0, 0, 431.25])
    difference() {
        robust_gear(16, r_planet);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}
