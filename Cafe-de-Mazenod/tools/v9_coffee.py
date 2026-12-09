"""V9 bar furniture and single-group equipment within the V8 footprint."""
import math

from v9_finishes import Pieces, bsdf, material, remove_matching

FRONT_X, REAR_X, BAR_Y = 3.92, 5.43, 6.78
FRONT_DEPTH, REAR_DEPTH = .760, .590
OSCAR = (.300, .408, .400)
AISLE = REAR_X - FRONT_X - (FRONT_DEPTH + REAR_DEPTH) / 2


def build_bar(collection, oak, black, stone, work, porcelain):
    remove_matching(collection, (
        "Espresso", "Grinder", "Inset sink", "Faucet", "Fixed backbar storage",
        "Backbar washable worktop", "Honed stone accent backsplash tile", "Cup",
        "Backbar concealed warm task strip", "Bar geometric diagonal inlay",
    ))
    pieces = Pieces(collection)
    box, spin, tube = pieces.box, pieces.lathe, pieces.tube
    steel = material("Brushed food-grade stainless steel", "C4C3B9", .27, .93)
    chrome = material("Polished chromed group and controls", "D6D6D4", .18, .99)
    case = material("Dark black moulded appliance shell", "2B2C2B", .33, .10)
    rubber = material("Black rubber feet and grips", "171713", .72)
    coffee = material("Roasted beans", "533222", .40)
    hopper = material("Semi-transparent smoked hopper", "9A8475", .13)
    bsdf(hopper).inputs["Transmission Weight"].default_value = .92
    pad = material("Knock-box and mat", "302C25", .84)

    # All are measured from the front working edge of the rear countertop.
    xlo, xhi = REAR_X - REAR_DEPTH / 2, REAR_X + REAR_DEPTH / 2
    ylo, yhi = BAR_Y - .995, BAR_Y + .995
    sink_x, sink_y = 5.416, 7.354
    hx, hy = .160, .174

    def top(name, a, b, c, d):
        box(name, ((a + b) / 2, (c + d) / 2, .925),
            (b - a, d - c, .050), work, .002)

    top("Backbar worktop machine and grinder", xlo, xhi, ylo, sink_y - hy)
    top("Backbar worktop sink end", xlo, xhi, sink_y + hy, yhi)
    top("Backbar worktop sink lip", xlo, sink_x - hx, sink_y - hy, sink_y + hy)
    top("Backbar worktop behind sink", sink_x + hx, xhi, sink_y - hy, sink_y + hy)
    for x in (sink_x - hx, sink_x + hx):
        box("Stainless sink side with rolled edge", (x, sink_y, .886), (.026, .375, .138), steel)
    for y in (sink_y - hy, sink_y + hy):
        box("Stainless sink end with rolled edge", (sink_x, y, .886), (.320, .026, .138), steel)
    box("Sink bowl bottom", (sink_x, sink_y, .824), (.336, .365, .020), steel)
    spin("Sink drain", (sink_x, sink_y, .837), ((.001, 0), (.037, 0), (.039, .003)), rubber)
    tube("Curved brushed mixer spout", [(5.641, sink_y, .949), (5.641, sink_y, 1.174),
         (5.534, sink_y, 1.206), (5.493, sink_y, 1.153)], .014, steel)
    tube("Mixer handle", [(5.641, sink_y+.021, .994), (5.641, sink_y+.075, 1.015)], .010, chrome)

    fridge_center = 6.122
    for y in (5.81, 6.393, 7.72):
        box("Backbar cabinet vertical oak gable", (5.447, y, .464), (.53, .028, .87), oak)
    box("Backbar cabinet plinth", (5.444, 7.05, .067), (.51, 1.29, .080), black)
    for y in (6.70, 7.35):
        box("Backbar oak cupboard door", (5.157, y, .499), (.028, .605, .702), oak)
        box("Backbar horizontal steel cupboard pull", (5.126, y, .769), (.045, .145, .023), black)
    box("Black undercounter refrigerator case", (5.425, fridge_center, .414), (.497, .460, .790), case, .014)
    box("Front venting undercounter refrigerator door", (5.163, fridge_center, .452),
        (.049, .464, .697), case, .016)
    tube("Refrigerator pull", [(5.133, fridge_center-.144, .733),
         (5.110, fridge_center-.144, .733), (5.109, fridge_center+.141, .733),
         (5.134, fridge_center+.142, .733)], .008, steel)
    for n in range(13):
        box("Fridge toe-kick air slot", (5.159, fridge_center-.18+n*.030, .082), (.009, .019, .042), rubber, .001)
    box("Rear backbar finish panel", (5.710, BAR_Y, 1.483), (.020, 1.89, 1.061), stone, .001)
    return_top = collection.objects["Short return top"]
    return_top.location.x = 4.570
    return_top.dimensions.x = .539
    for obj in collection.objects:
        if obj.name.startswith("Backbar wall shelf"):
            obj.location.z += .16
        elif obj.name.startswith(("Backbar framed menu", "Backbar menu")):
            obj.location.z += .12
        elif obj.name.startswith("Backbar graphite frame"):
            obj.scale.z *= 1.18
            obj.location.z += .09
    for z in (1.59, 1.98):
        box("Backbar oak apron conceals LED channel", (5.277, BAR_Y, z-.036),
            (.026, 1.91, .062), oak, .003)

    # Oscar II size envelope. The casing and trim are original V9 geometry.
    mx, my, mz = 5.401, 6.133, .950
    width, depth, height = OSCAR
    box("Single-group machine dark curved shell", (mx+.026, my, mz+.210),
        (depth-.052, width, .363), case, .037)
    box("Stainless steel cup warming deck", (mx+.026, my, mz+height-.021),
        (.306, .281, .016), steel, .008)
    for side in (-1, 1):
        box("Recessed brushed stainless side insert", (mx+.041, my+side*.151, mz+.216),
            (.250, .009, .229), steel, .019)
    box("Stainless control fascia", (mx-.156, my, mz+.331), (.073, .294, .115), steel, .016)
    box("Dark fascia inset around controls", (mx-.196, my, mz+.347), (.014, .167, .055), rubber, .010)
    for i in range(4):
        disc = spin("Electronic volumetric dose key", (mx-.206, my-.056+i*.037, mz+.348),
                    ((.001, 0), (.012, 0), (.013, .006), (.001, .006)), chrome)
        disc.rotation_euler.y = -math.pi / 2
    for dy in (-.123, .123):
        dial = spin("Steam and function dial", (mx-.200, my+dy, mz+.333),
                    ((.001, 0), (.021, 0), (.024, .012), (.021, .018), (.001, .018)), case)
        dial.rotation_euler.y = -math.pi / 2
    box("Stainless drip tray with radiused front", (mx-.102, my, mz+.064),
        (.200, .290, .051), steel, .013)
    for i in range(13):
        box("Drip tray black slotted grill", (mx-.182+i*.012, my, mz+.091),
            (.003, .233, .002), rubber, .0003)
    for dx in (-.132, .142):
        for dy in (-.111, .111):
            spin("Espresso machine rubber foot", (mx+dx, my+dy, mz),
                 ((.001, 0), (.018, 0), (.017, .025), (.001, .025)), rubber)
    spin("Single polished coffee group", (mx-.160, my, mz+.215),
         ((.001, .002), (.037, .002), (.044, .014), (.044, .040), (.038, .054)), chrome)
    tube("Portafilter lock arm", [(mx-.181, my, mz+.225),
         (mx-.233, my-.022, mz+.222), (mx-.254, my-.033, mz+.216)], .010, chrome)
    tube("Portafilter black bakelite handle", [(mx-.242, my-.029, mz+.219),
         (mx-.325, my-.064, mz+.215)], .018, rubber)
    for dy in (-.016, .016):
        tube("Dual spout beneath single group", [(mx-.166, my, mz+.211),
             (mx-.170, my+dy, mz+.204), (mx-.173, my+dy, mz+.188)], .006, chrome)
    tube("Steam wand stainless with articulated bend", [(mx-.176, my+.121, mz+.300),
         (mx-.186, my+.140, mz+.255), (mx-.219, my+.131, mz+.148),
         (mx-.234, my+.099, mz+.109)], .007, chrome)
    tube("Steam wand heat grip", [(mx-.188, my+.139, mz+.248),
         (mx-.198, my+.137, mz+.210)], .011, rubber)

    gx, gy = 5.437, 6.716
    spin("Professional grinder die-cast base", (gx, gy, mz),
         ((.001, .006), (.100, .006), (.104, .019), (.090, .040), (.001, .040)), case)
    spin("Grinder tapered die-cast body", (gx+.026, gy, mz),
         ((.001, .036), (.084, .036), (.077, .103), (.071, .240), (.061, .275), (.001, .275)), case)
    spin("Transparent grinder bean hopper", (gx+.026, gy, mz),
         ((.045, .267), (.053, .299), (.075, .391), (.095, .429), (.094, .448),
          (.090, .448), (.091, .429), (.071, .391), (.048, .299), (.041, .267)), hopper)
    spin("Hopper filled with roasted coffee", (gx+.026, gy, mz),
         ((.001, .278), (.042, .278), (.066, .383), (.001, .388)), coffee)
    spin("Grinder hopper lid", (gx+.026, gy, mz),
         ((.001, .442), (.096, .442), (.100, .448), (.098, .460), (.001, .460)), case)
    box("Grinder digital face", (gx-.054, gy, mz+.204), (.023, .087, .055), steel, .006)
    box("Grinder display", (gx-.067, gy, mz+.204), (.004, .061, .028), rubber, .003)
    tube("Grinder portafilter support", [(gx-.061, gy-.048, mz+.113),
         (gx-.096, gy-.042, mz+.113), (gx-.112, gy-.022, mz+.113)], .006, steel)
    tube("Grinder second portafilter support", [(gx-.061, gy+.048, mz+.113),
         (gx-.096, gy+.042, mz+.113), (gx-.112, gy+.022, mz+.113)], .006, steel)

    box("Tamping mat", (5.413, 6.975, 1.002-.046), (.196, .208, .011), pad, .004)
    spin("Espresso tamper with stainless foot and timber handle", (5.358, 6.927, .964),
         ((.001, 0), (.029, 0), (.030, .011), (.013, .015), (.016, .042),
          (.015, .062), (.001, .067)), chrome)
    box("Counter knock box", (5.451, 7.035, .983), (.120, .121, .059), case, .010)
    tube("Knock bar", [(5.393, 7.035, 1.016), (5.504, 7.035, 1.016)], .008, rubber)
    for y in (6.75, 6.90):
        spin("Stainless milk pitcher", (5.443, y, 1.613),
             ((.001, 0), (.043, 0), (.047, .012), (.040, .099), (.037, .098),
              (.044, .012), (.001, .004)), steel)
        tube("Milk pitcher handle", [(5.482, y, 1.686), (5.504, y, 1.678),
             (5.505, y, 1.654), (5.482, y, 1.640)], .004, steel)
    for z, row in ((1.614, (6.12, 6.28, 6.44, 7.19, 7.35)),
                   (2.004, (6.07, 6.24, 6.41, 6.64, 6.81, 7.02)),
                   (1.337, (6.085, 6.172))):
        for y in row:
            x = 5.386 if z > 1.4 else mx
            spin("Wheel-thrown espresso cup", (x, y, z),
                 ((.001, 0), (.029, 0), (.039, .030), (.041, .053),
                  (.038, .053), (.036, .031), (.027, .005), (.001, .005)), porcelain)
            tube("Ceramic espresso cup handle", [(x+.037, y, z+.015),
                 (x+.055, y, z+.026), (x+.054, y, z+.041), (x+.039, y, z+.045)],
                 .004, porcelain)
    assert math.isclose(AISLE, .835)
    assert mx - depth/2 > xlo and mx + depth/2 < xhi
    assert 5.110 > xlo - .035
