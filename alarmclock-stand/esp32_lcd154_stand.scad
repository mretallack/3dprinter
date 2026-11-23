// Desk stand for Waveshare ESP32-S3-Touch-LCD-1.54 (cased version)
// Holds 1 or 2 units tilted back in a single housing, with a USB-C tunnel
// under each so a charging cable can be plugged in while the device is docked.
//
// Device dimensions from the Waveshare drawing (mm):
//   46 x 46 face, 22.5 deep, R5.8 corners on the 46x46 outline.
//   USB-C on the bottom edge, centred, 8.6 from the screen face.
//   Buttons on the top edge, micro-SD on the left side (seen from the screen).
//
// Fitting: feed the USB-C cable in through the tunnel at the back and up out
// of the sleeve, plug it into the device, then lower the device into the
// sleeve. Its bottom edge pushes the back-plate hook out of the way, and the
// hook clicks over the rear strip of the top face (behind the buttons).
// (Plugging in from behind once the device is seated works, but there's
// little room for fingers in the tunnel.)
// Removing: push the top edge of the back plate back to free the hook and
// lift the device out with the cable attached; if it sticks, push it up
// through the opening under the device. Then unplug.
//
// Printing: flat on its base, no supports. Every downward-facing surface is
// 45° or steeper except the snap hook's underside, a 2.2 mm ledge that prints
// unsupported on most printers (any droop is taken up by hook_gap).

/* [Layout] */
count     = 1;     // 1 or 2 devices
gap       = 4;     // extra solid between the two devices (2-up)
tilt      = 15;    // degrees the screen leans back from vertical

/* [Device] */
dev_w     = 46;    // width and height of the face
dev_d     = 22.5;  // depth, screen to back
dev_r     = 5.8;   // corner radius of the face outline
port_y    = 8.6;   // USB-C centre distance from the screen face
sd_y      = 8.3;   // micro-SD slot centre distance from the screen face
clr       = 0.4;   // fit clearance per side

/* [Housing] */
wall      = 3;     // side wall thickness
wall_h    = dev_w - dev_r; // side wall height: up to where the top corners start to round
wrap      = 2.4;   // how far the side walls wrap onto the front face (case rim is 2.9)
open_r    = 3;     // corner radius of the front opening
ledge_t   = 3;     // thickness of the shelf the device sits on
lip_t     = 2.5;   // front wall thickness
lip_h     = 4;     // front lip height at the bottom of the screen
sd_window = true;  // narrow slot in the left wall over the micro-SD card
sd_win_w  = 4;     // slot width (front to back)
sd_win_z  = [15.5, 30.5]; // slot bottom and top (card slot is ~17-29)
back_t    = 2.5;   // back plate thickness (thin enough to flex for the snap)

/* [Snap hook] */
hook_d    = 2.2;   // how far the hook reaches forward from the back plate
hook_w    = 28;    // hook width, kept inside the flat part of the top face
hook_gap  = 0.3;   // vertical play between device top and hook
grip_h    = 1.5;   // back plate above the hook
slit      = 1;     // gap separating the housing from the back plate

/* [USB-C cable] */
// Size of the plug's plastic overmould. Measure your cable; 12.5 x 7 covers most.
plug_w    = 12.5;
plug_h    = 7;
// Room below the device for the plug + cable bend.
// ~30 for a straight cable, ~14 for a right-angle (L-shaped) cable.
plug_clear = 30;
tunnel_w  = 24;    // tunnel width, room for fingers to guide the plug
funnel    = 1.5;   // chamfer on the underside of the plug slot
floor_t   = 2;     // base thickness under the tunnel
foot      = 8;     // base footprint margin around the housing (stability)

/* [Debug] */
section   = false; // cut in half down the middle to inspect the slot/tunnel

$fn = 48;

// ---- derived ----
pw = dev_w + 2*clr;           // pocket width/height
pd = dev_d + 2*clr;           // pocket depth
pr = dev_r + clr;
ow = pw + 2*wall;             // outer width of one cradle
sw = plug_w + 2*clr;          // plug slot
sh = plug_h + 2*clr;
py = clr + port_y;            // port position inside pocket
roof = (tunnel_w - sw) / 2;   // 45° tunnel roof rise
tun_front = py - sh/2;        // tunnel starts flush with the front of the plug slot
tun_back  = pd;
rear_box  = plug_clear - 1.5 - tunnel_w/2;  // rear tunnel wall height under its 45° peak
lift = floor_t + tun_back*sin(tilt) + (ledge_t + plug_clear)*cos(tilt);
pitch = ow + gap;
hook_z = dev_w + hook_gap;    // underside of the hook (device rests on z = 0)
back_top = hook_z + 0.4 + hook_d + grip_h;

function unit_x(i, n) = (i - (n - 1)/2) * pitch;
function total_w(n) = (n - 1)*pitch + ow;

// All geometry is built in "device space": x across, y from screen (0) to
// back (pd), z up from the bottom face of the device (0).
// place() tilts it back and lifts it onto the base.
module place() {
    translate([0, 0, lift]) rotate([-tilt, 0, 0]) children();
}

// Shift to unit i of n (also used by the test and preview scripts).
module unit(i, n) translate([unit_x(i, n), 0, 0]) children();

// Extrude a 2D shape drawn in (x, z) along y, from y0 to y1.
module xz_extrude(y0, y1) {
    translate([0, y1, 0]) rotate([90, 0, 0]) linear_extrude(y1 - y0) children();
}

// Extrude a 2D shape drawn in (y, z) along x, from x0 to x1.
module yz_extrude(x0, x1) {
    translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();
}

// Rounded square in the x/z plane, extruded along y from y0 to y1.
module rsq_xz(w, r, y0, y1, zlo = 0) {
    xz_extrude(y0, y1)
        translate([-w/2, zlo]) offset(r) offset(-r) square([w, w]);
}

module slab(n) {
    // shelf under the devices, full outer footprint
    translate([-total_w(n)/2, -lip_t, -ledge_t]) cube([total_w(n), lip_t + pd + back_t, ledge_t]);
}

module housing(n) {
    // one block around all the pockets; rounded bottom corners match the pockets
    w = total_w(n);
    r = pr + wall;
    xz_extrude(-lip_t, pd + back_t)
        translate([-w/2, -ledge_t]) intersection() {
            offset(r) offset(-r) square([w, 2*r + wall_h + ledge_t]);
            square([w, wall_h + ledge_t]);
        }
}

module pocket() {
    rsq_xz(pw, pr, 0, pd, 0);
    translate([-pw/2 + pr, 0, pr]) cube([pw - 2*pr, pd, 200]);
}

module front_opening() {
    // screen window: leaves the bottom lip and a narrow wrap on each side
    xz_extrude(-lip_t - 1, 0.01)
        translate([-(pw/2 - wrap), lip_h])
            offset(open_r) offset(-open_r) square([pw - 2*wrap, 200]);
}

module plate_clearance() {
    // frees the back plate from the housing so it can flex
    translate([-ow/2 - slit, pd - slit, 0]) cube([ow + 2*slit, back_t + slit + 1, 200]);
}

module sd_slot() {
    // narrow window over the micro-SD card in the left wall; on the 2-up it
    // runs through the middle so the right-hand device's card is reachable
    if (sd_window)
        yz_extrude(-pw/2 - 2*wall - gap - 1, -pw/2 + 1)
            hull() {
                for (z = sd_win_z) translate([clr + sd_y, z]) circle(d = sd_win_w);
                // pointed top (teardrop) so the slot prints without support
                translate([clr + sd_y, sd_win_z[1] + sd_win_w/2*sqrt(2)]) square(0.01, center = true);
            }
}


module back_plate() {
    // rounded top corners
    translate([0, pd + back_t, -ledge_t]) rotate([90, 0, 0])
        linear_extrude(back_t)
            hull() {
                translate([-ow/2, 0]) square([ow, 1]);
                for (s = [-1, 1]) translate([s*(ow/2 - 6), back_top + ledge_t - 6]) circle(6);
            }
    hook();
}

// Hook on the back plate: flat underside holds the device down, the 45° ramp
// on top lets the device push the plate back as it goes in.
module hook() {
    z0 = hook_z;
    translate([hook_w/2, 0, 0]) rotate([0, -90, 0])
        linear_extrude(hook_w)
            polygon([[z0, pd + 0.01], [z0, pd - hook_d], [z0 + 0.4, pd - hook_d],
                     [z0 + 0.4 + hook_d, pd + 0.01]]);
}

module plug_slot() {
    // One opening through the shelf: the plug slot at the front, widening
    // behind it into a push-up hole for removing the device. Keeping them as
    // one opening leaves no thin strip of shelf to sag when printed.
    // The slot sides are chamfered underneath to guide the plug; the front
    // edge isn't (that chamfer would be a 60° overhang) - push the plug
    // forward against it to line up with the port.
    y0 = py - sh/2;
    y1 = py + sh/2;
    hull() {
        translate([-sw/2, y0, -0.01]) cube([sw, sh, 0.1]);
        translate([-sw/2 - funnel, y0, -ledge_t - 0.01]) cube([sw + 2*funnel, sh, 0.1]);
    }
    translate([-sw/2, y0, -1]) cube([sw, sh, 1.1]);
    translate([-sw/2 - funnel, y1 - 0.01, -ledge_t - 1]) cube([sw + 2*funnel, pd - y1 + 0.01, ledge_t + 1.1]);
}

module tunnel_section() {
    // x/z profile of the tunnel: wide box with a 45° roof up to the slot
    zb = -(ledge_t + plug_clear);
    hull() {
        translate([-tunnel_w/2, 0, zb]) cube([tunnel_w, 0.01, plug_clear - roof]);
        translate([-sw/2 - funnel, 0, zb]) cube([sw + 2*funnel, 0.01, plug_clear]);
    }
}

module tunnel_rear_section() {
    // behind the device there's shelf and back plate overhead, so the roof
    // peaks at 45° instead of ending in a flat ceiling
    zb = -(ledge_t + plug_clear);
    hull() {
        translate([-tunnel_w/2, 0, zb]) cube([tunnel_w, 0.01, rear_box]);
        translate([-0.01, 0, zb]) cube([0.02, 0.01, rear_box + tunnel_w/2]);
    }
}

module tunnel() {
    // under the device: full height, open above through the plug slot/push hole
    hull() {
        translate([0, tun_front, 0]) tunnel_section();
        translate([0, tun_back, 0]) tunnel_section();
    }
    // behind it: out through the back of the stand
    hull() {
        translate([0, tun_back - 0.01, 0]) tunnel_rear_section();
        translate([0, tun_back + 80, 0]) tunnel_rear_section();
    }
}

module base_shape(n) {
    hull() {
        place() slab(n);
        linear_extrude(0.01)
            offset(r = foot) projection() place() slab(n);
    }
}

module stand(n = count) {
    difference() {
        union() {
            base_shape(n);
            place() housing(n);
        }
        place() {
            for (i = [0 : n - 1]) unit(i, n) {
                pocket();
                plug_slot();
                front_opening();
                plate_clearance();
                sd_slot();
            }
        }
        for (i = [0 : n - 1]) unit(i, n) intersection() {
            place() tunnel();
            translate([-500, -500, floor_t]) cube(1000);
        }
        // flatten the bottom
        translate([-500, -500, -100]) cube([1000, 1000, 100]);
    }
    // added after the cuts, which would otherwise remove the hook
    for (i = [0 : n - 1]) unit(i, n) place() back_plate();
}

// Ghost of the device for checking fit in preview (F5 only).
module device_ghost() {
    %place() translate([0, clr, 0])
        rsq_xz(dev_w, dev_r, 0, dev_d, 0);
}

if (section) intersection() { stand(); translate([0, -150, -1]) cube(300); }
else stand();
if ($preview) for (i = [0 : count - 1]) unit(i, count) device_ghost();
