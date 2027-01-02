// Scout woggle (neckerchief slide)
// Prints upright on its end: no supports needed.
// 22 mm high, 24 mm across, 3 mm walls.

$fn = 128;

height      = 22;    // mm, total height
outer_d     = 24;    // mm, outside diameter
wall        = 3;     // mm, wall thickness
chamfer     = 1;     // mm, edge break so it prints clean

outer_r = outer_d / 2;        // 12
inner_r = outer_r - wall;     // 9

rotate_extrude(angle = 360, convexity = 4)
    polygon(points = [
        [inner_r + chamfer, 0],              // inner edge, bottom
        [outer_r - chamfer, 0],              // outer edge, bottom
        [outer_r,           chamfer],        // outer bottom chamfer
        [outer_r,           height - chamfer],// outer top chamfer
        [outer_r - chamfer, height],
        [inner_r + chamfer, height],
        [inner_r,           height - chamfer],// inner top chamfer
        [inner_r,           chamfer]          // inner bottom chamfer
    ]);
