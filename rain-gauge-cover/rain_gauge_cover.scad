// Rain gauge replacement cover, split into two halves for a 100 mm bed.
//
// Same shape as the original Misol WH-SP-RG cover: a sleeve that slides over
// the tipping bucket on the base plate. Its top is closed, set 20 mm down
// below the top rim, so the rim forms a lip around a shallow recess.
// Sizes from the Misol drawing: cover 120 x 60 at the bottom, 115 x 55 at the
// top, 83 mm tall; base plate 150 x 60 x 11 mm; two O5 holes 136 mm apart.
//
// The half seam is the x = 0 plane. The left half carries a thin tongue that
// sits inside the right half's wall so the two halves line up when glued.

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

// ---------- seam joint ----------
lip       = 1.2; // tongue thickness
lip_len   = 10;  // how far the tongue reaches across the seam
lip_clear = 0.2; // glue gap between tongue and the other half

// ---------- derived ----------
iw = base_w - 2 * wall;    // inner bottom width
id_ = base_d - 2 * wall;   // inner bottom depth
cav_top = height - lip_h;  // underside of the closed top
roof_top = cav_top + wall; // upper side of the closed top
lip_eff = lip - lip_clear;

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

module cover() {
  difference() {
    outer_solid();
    cavity_solid();
    recess_solid();
    funnel_cut();
    drain_hole();
  }
}

// thin strip hugging the inside of the wall, used as the seam tongue
module tongue() {
  intersection() {
    difference() {
      taper_solid(iw + 2 * lip_eff, id_ + 2 * lip_eff,
                  in_w(cav_top) + 2 * lip_eff, in_d(cav_top) + 2 * lip_eff,
                  0, cav_top);
      cavity_solid();
    }
    translate([lip_len / 2, 0, cav_top / 2])
      cube([lip_len, 3 * base_d, cav_top + 4], center = true);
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

// print orientation: lie the half on its long outer side (y = -30 wall on the
// bed). The funnel floor becomes a near-vertical wall, so no supports needed.
// The sides taper 1.7 deg, so tilt the part by that much to lay the wall flat.
tilt = atan(((base_d - top_d) / 2) / height);
// roll the top toward the back (-90 anticlockwise about X): y = -30 wall down
module for_print() {
  translate([0, 0, base_d / 2 * sin(90 + tilt)])
    rotate([90 + tilt, 0, 0]) children();
}
// roll the top the other way (90 clockwise about X): y = +30 wall down
module for_print_mirror() {
  translate([0, 0, base_d / 2 * sin(90 - tilt)])
    rotate([90 - tilt, 0, 0]) children();
}

if (part == "assembly") {
  color("white") left_half();
  color("orange") right_half();
} else if (part == "left") {
  left_half();
} else if (part == "right") {
  right_half();
} else if (part == "left_print") {
  for_print() left_half();
} else if (part == "right_print") {
  for_print_mirror() right_half();
}
