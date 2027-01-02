// Standalone script for ONLY the case/frame (showing the internal stub pins and hollow cavity)

gear_thickness = 6;
pip_gap = 0.2;
wall_t = 1.6;

r_sun = 5.0;
r_planet = 5.0;
center_dist = r_sun + r_planet + pip_gap;

frame_size = 38; 
total_height = wall_t + gear_thickness + pip_gap + 4.0;

module case_only() {
    difference() {
        union() {
            translate([-frame_size/2, -frame_size/2, 0])
                cube([frame_size, frame_size, total_height]);
            
            translate([frame_size/2, -4, 0])
                cube([2.5, 8, total_height]);
            translate([-frame_size/2 - 2.5, -4, 0])
                cube([2.5, 8, total_height]);
        }
        
        // Internal gear cavity
        translate([0, 0, wall_t])
            cylinder(h=gear_thickness + pip_gap, r=16.0, $fn=60);
            
        // Support-Free 45° Chamfered Dome Roof
        translate([0, 0, wall_t + gear_thickness + pip_gap])
            cylinder(h=12.0, r1=16.0, r2=3.0, $fn=60);
            
        // Top viewing window opening
        translate([0, 0, total_height - 3])
            cylinder(h=5.0, r=6.0, $fn=40);
            
        // Finger push hole in bottom floor
        translate([0, 0, -1])
            cylinder(h=wall_t + 2, r=3.5, $fn=30);
    }

    // Central stub axle pin rising from the bottom floor
    translate([0, 0, wall_t])
        cylinder(h=gear_thickness + pip_gap, r=2.0, $fn=30);

    // Planet stub axle pins rising from the bottom floor
    for (angle = [0, 120, 240]) {
        rotate([0, 0, angle])
            translate([center_dist, 0, wall_t])
                cylinder(h=gear_thickness + pip_gap, r=2.0, $fn=30);
    }
}

case_only();
