// Rain gauge replacement cover, split into two halves for a 100 mm bed.
//
// Same shape as the original Misol WH-SP-RG cover: a sleeve that slides over
// the tipping bucket on the base plate. Its top is closed, set 20 mm down
// below the top rim, so the rim forms a lip around a shallow recess.
// Sizes from the Misol drawing: cover 120 x 60 at the bottom, 115 x 55 at the
// top, 83 mm tall; base plate 150 x 60 x 11 mm; two O5 holes 136 mm apart.
//
// The half seam is the x = 0 plane. The left half carries a thin spigot ring
// that sits inside the right half's cavity with a small glue gap, so the two
// halves line up when glued and the seam faces meet.

$fn = 64;

// ---------- cover dimensions (mm) ----------
base_w = 120;    // outer width at the bottom
base_d = 60;     // outer depth at the bottom
top_w  = 115;    // outer width at the top
top_d  = 55;     // outer depth at the top
height = 83;     // cover height (it rests on the gauge base plate)
wall   = 2.4;    // printed wall thickness
lip_h  = 20;     // depth of the recess below the top rim
drain_w = 12;    // drain hole width in the funnel floor
drain_d = 8;     // drain hole depth in the funnel floor
hole_rim = 1.2;  // least roof thickness around the drain hole. The funnel
                 // cone reaches the hole at zero thickness (a knife edge the
                 // slicer drops), so the roof is thickened from underneath
                 // there to give the hole a clean, printable wall.

// ---------- seam joint ----------
lip       = 1.2; // spigot ring thickness
lip_len   = 10;  // how far the spigot reaches into the other half
neck_len  = 4;   // how far the neck runs back along the left half's wall
lip_clear = 0.2; // glue gap per side between spigot and the other half

// ---------- derived ----------
iw = base_w - 2 * wall;    // inner bottom width
id_ = base_d - 2 * wall;   // inner bottom depth
cav_top = height - lip_h;  // underside of the closed top
roof_top = cav_top + wall; // upper side of the closed top
// spigot ring: outer face just inside the right half's cavity, thickness lip
spig_z1 = cav_top - lip_clear;   // stop short of the right half's roof
spig_w0 = iw - 2 * lip_clear;
spig_d0 = id_ - 2 * lip_clear;
spig_w1 = in_w(spig_z1) - 2 * lip_clear;
spig_d1 = in_d(spig_z1) - 2 * lip_clear;
spig_iw0 = spig_w0 - 2 * lip;
spig_id0 = spig_d0 - 2 * lip;
spig_iw1 = spig_w1 - 2 * lip;
spig_id1 = spig_d1 - 2 * lip;

part = "assembly"; // assembly | left | right | left_print | right_print

module taper_solid(w0, d0, w1, d1, z0, z1) {
  hull() {
    translate([0, 0, z0]) cube([w0, d0, 0.01], center = true);
    translate([0, 0, z1]) cube([w1, d1, 0.01], center = true);
  }
}

// outer shape of the whole cover
module outer_solid() {
  taper_solid(base_w, base_d, top_w, top_d, 0, height);
}

// inner shape at height z
function in_w(z) = iw + (top_w - 2 * wall - iw) * z / height;
function in_d(z) = id_ + (top_d - 2 * wall - id_) * z / height;

// hollow under the closed top (open at the bottom)
module cavity_solid() {
  taper_solid(iw, id_, in_w(cav_top), in_d(cav_top), 0, cav_top);
}

// shallow recess above the closed top (open at the rim)
module recess_solid() {
  taper_solid(in_w(roof_top), in_d(roof_top),
              top_w - 2 * wall, top_d - 2 * wall, roof_top, height);
}

// shallow pyramid funnel: floor slopes from the recess edge down to the drain
module funnel_cut() {
  taper_solid(in_w(roof_top), in_d(roof_top), drain_w, drain_d,
              roof_top, cav_top);
}

// drain hole through the funnel floor into the bucket
module drain_hole() {
  translate([0, 0, cav_top + 1])
    cube([drain_w, drain_d, 8], center = true);
}

// the funnel cone's spread per mm of height
function funnel_dx() = (in_w(roof_top) - drain_w) / (roof_top - cav_top);
function funnel_dy() = (in_d(roof_top) - drain_d) / (roof_top - cav_top);

// collar under the roof around the drain hole: its underside is the funnel
// cone moved down by hole_rim, so the floor stays at least hole_rim thick
// right up to the hole wall. Without it the cone meets the cavity ceiling at
// the hole rim in a knife edge, which the slicer cannot print: the printed
// hole came out about 14 x 10 mm and off centre.
module drain_collar() {
  taper_solid(drain_w, drain_d,
              drain_w + funnel_dx() * hole_rim,
              drain_d + funnel_dy() * hole_rim,
              cav_top - hole_rim, cav_top);
}

module cover() {
  difference() {
    union() {
      difference() {
        outer_solid();
        cavity_solid();
        recess_solid();
        funnel_cut();
      }
      drain_collar();
    }
    drain_hole();
  }
}

// how far the neck stands proud of the left half's inner wall, and how fast
// the inner wall moves in y with height (the cover tapers)
neck_protrusion = lip + lip_clear;
wall_d_slope = (top_d - 2 * wall - id_) / (2 * height);
// The neck is clipped back so it ramps from flush with the inner wall at
// x = -neck_len to full depth at the seam. Otherwise its end at x = -neck_len
// is a 1.4 mm horizontal ledge facing the bed (an overhang, unsupported when
// the left half is printed on its end wall); the ramp is ~20 deg from
// vertical and prints cleanly.
module neck_ramp_cut() {
  shear = [
    [1, 0, 0, 0],
    [-neck_protrusion / neck_len, 1, wall_d_slope, 0],
    [0, 0, 1, 0],
    [0, 0, 0, 1]
  ];
  for (s = [1, -1]) scale([1, s, 1]) multmatrix(shear)
    translate([-neck_len, 0, -2])
      cube([neck_len, id_ / 2 - neck_protrusion, cav_top + 4]);
}

// spigot ring: thin strip just inside the right half's cavity, running lip_len
// past the seam, plus a short neck that joins it to the left half's wall.
module tongue() {
  // spigot: reaches across the seam into the right half's cavity
  intersection() {
    difference() {
      taper_solid(spig_w0, spig_d0, spig_w1, spig_d1, 0, spig_z1);
      taper_solid(spig_iw0, spig_id0, spig_iw1, spig_id1, 0, spig_z1);
    }
    translate([lip_len / 2, 0, spig_z1 / 2])
      cube([lip_len, 3 * base_d, spig_z1 + 4], center = true);
  }
  // neck: runs back from the seam and fuses into the left half's wall
  difference() {
    intersection() {
      difference() {
        taper_solid(iw + 2, id_ + 2, in_w(cav_top) + 2, in_d(cav_top) + 2,
                    0, cav_top);
        taper_solid(spig_iw0, spig_id0, spig_iw1, spig_id1, 0, cav_top);
      }
      translate([-neck_len / 2, 0, cav_top / 2])
        cube([neck_len, 3 * base_d, cav_top + 4], center = true);
    }
    neck_ramp_cut();
  }
}

module left_half() {
  union() {
    intersection() {
      cover();
      translate([-base_w, 0, height / 2])
        cube([2 * base_w, 3 * base_d, height + 4], center = true);
    }
    tongue();
  }
}

module right_half() {
  intersection() {
    cover();
    translate([base_w, 0, height / 2])
      cube([2 * base_w, 3 * base_d, height + 4], center = true);
  }
}

// print orientation: stand each half on its outer end wall, so the funnel
// floor becomes a near-vertical wall and no supports are needed.
// Each half is on its own side: left half on the left (x = -60) wall, right
// half on the right (x = +60) wall. The ends taper 1.7 deg, so tilt the part
// by that much about Y so the wall lies flat on the bed.
tilt = atan(((base_w - top_w) / 2) / height);
// left half on its left (x = -60) end wall
module for_print_left_side() {
  translate([0, 0, base_w / 2 * sin(90 + tilt)])
    rotate([0, -(90 + tilt), 0]) children();
}
// right half on its right (x = +60) end wall
module for_print_right_side() {
  translate([0, 0, base_w / 2 * sin(90 + tilt)])
    rotate([0, 90 + tilt, 0]) children();
}

if (part == "assembly") {
  color("white") left_half();
  color("orange") right_half();
} else if (part == "left") {
  left_half();
} else if (part == "right") {
  right_half();
} else if (part == "left_print") {
  for_print_left_side() left_half();
} else if (part == "right_print") {
  for_print_right_side() right_half();
}
