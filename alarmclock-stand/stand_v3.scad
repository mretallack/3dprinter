// stand_v3 -- LIGHT, OPEN-BACK hourglass stand for the Waveshare
// ESP32-S3-Touch-LCD-1.54 alarm clock.
//
// Changes from v2:
//   * base 84 -> 76 mm  (lighter, and leaves raft clearance on the 100 mm bed)
//   * open back: the cable channel is a slot in the back face, not a sealed
//     bore. The front stays solid. You lay the plug in from behind.
//   * no hollow shell: the slicer's infill does the lightening. A hollow in
//     CAD created overhangs and a flat ceiling that would not print.
//
// NOTE: this file mirrors alarmclock-stand/build_v3.py. Docker/OpenSCAD was
// not available when v3 was made, so the STL was built and checked in Python.
// Re-render this SCAD before trusting it.

$fn = 48;

// ---------- device ----------
case_w = 46;  case_h = 46;  case_d = 18;  case_r = 5.8;
tilt   = 15;  clr = 0.4;

// ---------- body ----------
base_w   = 76;  base_r   = 16;
waist_w  = 28;  waist_r  = 8;
waist_z  = 42;
collar_w = 54;  collar_r = 12;
collar_z0 = 66; collar_z1 = 82;

// ---------- open back ----------
ch_w = 15;      // channel width
ch_d = 12;      // how deep the notch bites in from the back face

module rrect(w, r) { offset(r) square(w); }
module plate(w, r, z) { translate([0,0,z]) linear_extrude(1) rrect(w,r); }

module body() {
  hull() { plate(base_w, base_r, 0);      plate(waist_w, waist_r, waist_z); }
  hull() { plate(waist_w, waist_r, waist_z); plate(collar_w, collar_r, collar_z0); }
  translate([0,0,collar_z0]) linear_extrude(collar_z1-collar_z0) rrect(collar_w, collar_r);
}

// tilted device seat, cut into the collar
module pocket() {
  translate([0, -case_h/2*sin(tilt), collar_z0 + case_h/2*cos(tilt)])
    rotate([tilt,0,0])
      translate([0,0,-(case_d+2)/2])
        linear_extrude(case_d+2) rrect(case_w+2*clr, case_r+clr);
}

// slanted notch through the back face
module back_slot() {
  hull() {
    translate([-ch_w/2, -base_w/2,   -1]) cube([ch_w, ch_d, 1]);
    translate([-ch_w/2, -collar_w/2, collar_z1+1]) cube([ch_w, ch_d, 1]);
  }
}

// groove in the seat: port -> back, open at the top
module seat_groove() {
  translate([-ch_w/2, -40, collar_z0-11]) cube([ch_w, 52, collar_z1-collar_z0+13]);
}

difference() { body(); pocket(); back_slot(); seat_groove(); }
