// =====================================================================
//  Bedside stand v2 -- STYLISED HOURGLASS for the Waveshare
//  ESP32-S3-Touch-LCD-1.54-EN alarm clock
// ---------------------------------------------------------------------
//  v1 was a chunky solid block. v2 is a light, stylised hourglass:
//    * wide flared base (large bottom)
//    * pinched waist (slim, light look)
//    * straight collar at the top holding the device in an angled socket
//  Still solves the original problem: lifts the device so the bottom
//  USB-C port isn't pinched, and routes the cable down through the waist
//  and OUT THE BACK in a smooth curve.
//
//  Fit: friction/ledge (device slides into the angled socket) -- no glue.
//  Print: single piece, flat on the bed, no supports.
//
//  >>> CASE DEPTH (case_d) IS ASSUMED 18 mm -- confirm with calipers. <<<
// =====================================================================

$fn = 48;

// ---------- Device (case) ----------
case_w = 46.0;      // width  (X)
case_h = 46.0;      // face height (along device axis)
case_d = 18.0;      // depth  (Y)   <-- ASSUMED, confirm with calipers
case_r = 5.8;       // corner radius

// ---------- How the device sits ----------
tilt = 15;          // lean-back angle (deg)
y0   = 0;           // Y of the device bottom-face centre
clr  = 0.4;         // socket clearance per side (sliding fit)

// ---------- Hourglass body ----------
base_w   = 84;      // base width  (large bottom)
base_r   = 18;
waist_w  = 28;      // waist width (slim)
waist_r  = 8;
waist_z  = 42;
collar_w = 54;      // top collar width (holds the device)
collar_r = 12;
collar_z0 = 66;     // collar bottom
collar_z1 = 82;     // collar top  (socket depth = collar_z1-collar_z0)
lift = collar_z0;   // device bottom face sits at the collar bottom

// ---------- Cable conduit ----------
ch_r = 6.5;         // conduit radius (13 mm bore)
ex_z = 12;          // Z where the cable leaves the back
ex_y = -(base_w/2)+4; // Y of the exit (just breaks through the back wall)

// =====================================================================
// helpers
// =====================================================================
module rrect(w,h,r){ offset(r=r) square([w-2*r, h-2*r], center=true); }

// thin rounded-square plate at height z (used for hull sections)
module plate(w,r,z){ translate([0,0,z]) linear_extrude(height=1) rrect(w,w,r); }

// rounded box: width w (X), height h (device axis, Z), depth d (Y)
module case_solid(w,h,d,r){
  rotate([90,0,0]) linear_extrude(height=d, center=true) rrect(w,h,r);
}

// the case, positioned in the stand (bottom face at y0,lift; leaning back)
module socket(cl){
  translate([0, y0, lift]) rotate([tilt,0,0]) translate([0,0,case_h/2])
    case_solid(case_w+2*cl, case_h+2*cl, case_d+2*cl, case_r);
}

// curved conduit: cubic Bezier. Stays central down through the waist,
// then bends out the back only near the bottom so it never breaches the
// waist/back wall until the intended exit.
function bez(P0,P1,P2,P3,t) =
  (1-t)*(1-t)*(1-t)*P0 + 3*(1-t)*(1-t)*t*P1
  + 3*(1-t)*t*t*P2 + t*t*t*P3;

module conduit(){
  P0 = [0, y0,   lift+3];
  P1 = [0, y0,   30];
  P2 = [0, y0,   14];
  P3 = [0, ex_y, ex_z];
  // hull CONSECUTIVE spheres only -> a tube that follows the curve
  for (i=[0:23])
    hull(){
      translate(bez(P0,P1,P2,P3, i   /24)) sphere(r=ch_r);
      translate(bez(P0,P1,P2,P3,(i+1)/24)) sphere(r=ch_r);
    }
}

// =====================================================================
// hourglass body
// =====================================================================
module body(){
  // base -> waist  (large bottom sloping up)
  hull(){ plate(base_w,base_r,0); plate(waist_w,waist_r,waist_z); }
  // waist -> collar bottom
  hull(){ plate(waist_w,waist_r,waist_z); plate(collar_w,collar_r,collar_z0); }
  // straight collar (holds the device)
  translate([0,0,collar_z0])
    linear_extrude(height=collar_z1-collar_z0) rrect(collar_w,collar_w,collar_r);
}

module stand(){
  difference(){
    body();
    socket(clr);   // angled socket the device drops into
    conduit();     // cable channel (collar -> waist -> back)
  }
}

stand();
