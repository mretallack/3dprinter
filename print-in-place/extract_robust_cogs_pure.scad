// Standalone script for ONLY the robust 16-tooth cogs (zero case code)

gear_thickness = 7.0;
pip_gap = 0.3;
r_sun = 8.0;
r_planet = 8.0;
center_dist = r_sun + r_planet + pip_gap;

module robust_gear(teeth, r_pitch) {
    union() {
        difference() {
            cylinder(h=gear_thickness, r=r_pitch - 0.8, $fn=80);
            translate([0, 0, -0.01])
                cylinder(h=0.8, r1=r_pitch, r2=r_pitch - 0.8, $fn=80);
        }
        
        for (j = [0 : teeth - 1]) {
            rotate([0, 0, j * (360 / teeth)])
                translate([r_pitch - 0.6, 0, 0])
                    linear_extrude(height=gear_thickness)
                        polygon(points=[
                            [0, -1.2],
                            [1.8, -0.6],
                            [1.8, 0.6],
                            [0, 1.2]
                        ]);
        }
    }
}

// Central Sun Gear
translate([0, 0, 0]) {
    difference() {
        robust_gear(16, r_sun);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}

// Planet 0 (Bottom) -> 191.25 deg
translate([center_dist * cos(0), center_dist * sin(0), 0]) {
    rotate([0, 0, 191.25])
    difference() {
        robust_gear(16, r_planet);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}

// Planet 1 (Top-Left) -> 311.25 deg
translate([center_dist * cos(120), center_dist * sin(120), 0]) {
    rotate([0, 0, 311.25])
    difference() {
        robust_gear(16, r_planet);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}

// Planet 2 (Top-Right) -> 431.25 deg
translate([center_dist * cos(240), center_dist * sin(240), 0]) {
    rotate([0, 0, 431.25])
    difference() {
        robust_gear(16, r_planet);
        cylinder(h=gear_thickness + 2, r=2.5 + pip_gap, $fn=30);
    }
}
