// LED-Trenngitter fuer Wortuhr — generiert von createFrontPanel.py
// Parameter bei Bedarf hier direkt anpassen und in OpenSCAD neu rendern.
pitch = 10.0;        // LED-Abstand Mitte-Mitte in mm
cols = 8;
rows = 8;
wall = 1.2;         // Wandstaerke (1.2 = 3 Perimeter bei 0.4er Duese)
grid_height = 12.0; // Hoehe der Trennwaende

total_w = cols * pitch + wall;
total_h = rows * pitch + wall;
cell = pitch - wall;

difference() {
    cube([total_w, total_h, grid_height]);
    for (cx = [0 : cols - 1])
        for (cy = [0 : rows - 1])
            translate([cx * pitch + wall, cy * pitch + wall, -1])
                cube([cell, cell, grid_height + 2]);
}
