// Rain gauge replacement cover, split into two halves for a 100 mm bed.
//
// Same shape as the original Misol WH-SP-RG cover: an open sleeve, open at the
// top and the bottom, that slides over the tipping bucket on the base plate.
// Sizes taken from the Misol drawing: cover 120 x 60 at the bottom,
// 115 x 55 at the top, 83 mm tall; base plate 150 x 60 x 11 mm; two Ø5 holes
// 136 mm apart.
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

// ---------- seam joint ----------
lip       = 1.2; // tongue thickness
lip_len   = 10;  // how far the tongue reaches across the seam
lip_clear = 0.2; // glue gap between tongue and the other half

// ---------- derived ----------
iw = base_w - 2 * wall; // inner bottom width
id_ = base_d - 2 * wall; // inner bottom depth
lip_eff = lip - lip_clear;

part = "assembly"; // assembly | left | right | left_print | right_print

module taper_solid(w0, d0, w1, d1, z0, z1) {
  hull() {
    translate([0, 0, z0]) cube([w0, d0, 0.01], center = true);
    translate([0, 0, z1]) cube([w1, d1, 0.01], center = true);
  }
}

module outer_solid() {
  taper_solid(base_w, base_d, top_w, top_d, 0, height);
}

module inner_solid() {
  taper_solid(iw, id_, top_w - 2 * wall, top_d - 2 * wall, 0, height);
}

module cover() {
  difference() {
    outer_solid();
    inner_solid();
  }
}

// thin strip hugging the inside of the wall, used as the seam tongue
module tongue() {
  intersection() {
    difference() {
      taper_solid(iw + 2 * lip_eff, id_ + 2 * lip_eff,
                  top_w - 2 * wall + 2 * lip_eff, top_d - 2 * wall + 2 * lip_eff,
                  0, height);
      inner_solid();
    }
    translate([lip_len / 2, 0, height / 2])
      cube([lip_len, 3 * base_d, height + 4], center = true);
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

// print orientation: open end on the bed, walls rise straight up
module for_print() {
  children();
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
  translate([base_w / 2 + 5, 0, 0]) for_print() right_half();
}
