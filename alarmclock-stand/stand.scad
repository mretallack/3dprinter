// =====================================================================
//  Bedside stand for the Waveshare ESP32-S3-Touch-LCD-1.54-EN alarm clock
// ---------------------------------------------------------------------
//  Problem it solves: the USB-C port is on the BOTTOM edge of the case and
//  points straight down, so a plugged cable is pinched against the table.
//  This stand:
//    * LIFTS the device so a straight USB-C plug isn't crushed, and
//    * ROUTES the cable through a curved conduit: in at the bottom (under
//      the port) and OUT THE BACK, holding a smooth >=90 deg bend so the
//      connector doesn't take the strain.
//
//  Fit: friction/ledge (device slides into an angled socket) -- no glue.
//  Print: single piece, flat on the bed, no supports, <=2h on the Tina2.
//
//  Source of truth for hardware: alarmclock repo design.md §3.1.
//  Case outline dims from the official Waveshare outline drawing:
//    46.00 x 46.00 mm face, R5.80 corners, USB-C on bottom edge.
//  >>> CASE DEPTH (case_d) IS ASSUMED 18 mm -- confirm with calipers. <<<
// =====================================================================

$fn = 64;

// ---------- Device (case) ----------
case_w = 46.0;      // width  (X)
case_h = 46.0;      // face height (along device axis)
case_d = 18.0;      // depth  (Y)   <-- ASSUMED, confirm with calipers
case_r = 5.8;       // corner radius

// ---------- How the device sits ----------
tilt = 15;          // lean-back angle (deg)
lift = 46;          // height of the device bottom face above the table
y0   = 0;           // Y of the device bottom-face centre
clr  = 0.4;         // socket clearance per side (sliding fit)

// ---------- Stand body ----------
bw   = 54;          // width
bd   = 58;          // depth
bh   = 64;          // height (holds ~18 mm of the device)
brad = 9;           // corner radius

// ---------- Cable conduit ----------
ch_r = 6.5;         // conduit radius (13 mm bore: straight USB-C plug ~8x25)
ex_z = 9;           // Z where the cable leaves the back face
ex_y = -(bd/2)+1;   // Y of the exit (just breaks through the back wall)

// =====================================================================
// helpers
// =====================================================================
module rrect(w,h,r){ offset(r=r) square([w-2*r, h-2*r], center=true); }

// rounded box: width w (X), height h (device axis, Z), depth d (Y)
module case_solid(w,h,d,r){
  rotate([90,0,0]) linear_extrude(height=d, center=true) rrect(w,h,r);
}

// the case, positioned in the stand (bottom face at y0,lift; leaning back)
module socket(cl){
  translate([0, y0, lift]) rotate([tilt,0,0]) translate([0,0,case_h/2])
    case_solid(case_w+2*cl, case_h+2*cl, case_d+2*cl, case_r);
}

// curved conduit: quadratic Bezier from just inside the port, down, then
// out the back. P0 tangent matches the (tilted) port axis.
function bez(P0,P1,P2,t) =
  (1-t)*(1-t)*P0 + 2*(1-t)*t*P1 + t*t*P2;

module conduit(){
  P0 = [0, y0,        lift+3];
  P1 = [0, y0+8,      lift/2];
  P2 = [0, ex_y,      ex_z];
  hull() for (i=[0:24]) translate(bez(P0,P1,P2,i/24)) sphere(r=ch_r);
}

// =====================================================================
// stand
// =====================================================================
module body(){ linear_extrude(height=bh) rrect(bw,bd,brad); }

module stand(){
  difference(){
    body();
    socket(clr);   // angled socket the device drops into
    conduit();     // cable channel (bottom -> back)
  }
}

stand();
