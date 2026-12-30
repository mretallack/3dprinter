// Rain gauge replacement cover, split into two halves for a 100 mm bed.
//
// The half seam is the x = 0 plane. The left half carries a thin tongue that
// sits inside the right half's wall so the two halves line up when glued.

$fn = 64;

// ---------- gauge body dimensions (mm) ----------
body_w  = 110;   // gauge body width  (X)
body_d  = 55;    // gauge body depth  (Y)
clear   = 0.5;   // clearance per side over the body
wall    = 2.4;   // printed wall thickness
height  = 84;    // cover height (it rests on the gauge base plate)
taper_w = 6;     // the top is this much narrower than the bottom
taper_d = 4;     // the top is this much shallower than the bottom

// ---------- funnel opening (0 = closed roof) ----------
top_hole_w = 90;  // throat width
top_hole_d = 36;  // throat depth
flare      = 4;   // extra opening per side at the roof surface

// ---------- seam joint ----------
lip       = 1.2; // tongue thickness
lip_len   = 10;  // how far the tongue reaches across the seam
lip_clear = 0.2; // glue gap between tongue and the other half

// ---------- derived ----------
bw = body_w + 2 * clear + 2 * wall; // outer bottom width
bd = body_d + 2 * clear + 2 * wall; // outer bottom depth
tw = bw - taper_w;                  // outer top width
td = bd - taper_d;                  // outer top depth
iw = bw - 2 * wall;                 // inner bottom width
id_ = bd - 2 * wall;                // inner bottom depth
lip_eff = lip - lip_clear;

part = "assembly"; // assembly | left | right | left_print | right_print

module taper_solid(w0, d0, w1, d1, z0, z1) {
  hull() {
    translate([0, 0, z0]) cube([w0, d0, 0.01], center = true);
    translate([0, 0, z1]) cube([w1, d1, 0.01], center = true);
  }
}

module outer_solid() {
  taper_solid(bw, bd, tw, td, 0, height);
}

module inner_solid() {
  taper_solid(iw, id_, tw - 2 * wall, td - 2 * wall, 0, height - wall);
}

// flared cut through the roof: wider at the outside, throat at the inside
module hole_cut() {
  hull() {
    translate([0, 0, height - 0.05])
      cube([top_hole_w + 2 * flare, top_hole_d + 2 * flare, 0.1], center = true);
    translate([0, 0, height - wall - 1])
      cube([top_hole_w, top_hole_d, 0.1], center = true);
  }
}

module cover() {
  difference() {
    outer_solid();
    inner_solid();
    if (top_hole_w > 0 && top_hole_d > 0) hole_cut();
  }
}

// the strip of wall the tongue occupies, kept clear of the funnel opening
module tongue_zone() {
  difference() {
    translate([lip_len / 2, 0, height / 2])
      cube([lip_len, 3 * bd, height + 4], center = true);
    if (top_hole_w > 0 && top_hole_d > 0) hole_cut();
  }
}

// thin strip hugging the inside of the wall, used as the seam tongue
module tongue() {
  intersection() {
    difference() {
      taper_solid(iw + 2 * lip_eff, id_ + 2 * lip_eff,
                  tw - 2 * wall + 2 * lip_eff, td - 2 * wall + 2 * lip_eff,
                  0, height - wall + lip_eff);
      inner_solid();
    }
    tongue_zone();
  }
}

module left_half() {
  union() {
    intersection() {
      cover();
      translate([-bw, 0, height / 2]) cube([2 * bw, 3 * bd, height + 4], center = true);
    }
    tongue();
  }
}

module right_half() {
  intersection() {
    cover();
    translate([bw, 0, height / 2]) cube([2 * bw, 3 * bd, height + 4], center = true);
  }
}

// lay a half upside down so the roof sits flat on the print bed
module for_print() {
  translate([0, 0, height]) rotate([180, 0, 0]) children();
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
  translate([bw / 2 + 5, 0, 0]) for_print() right_half();
}
