"""Model coordinates in metres, shared by Blender and the study drawings."""

MODULE = (0.57, 8.35, 1.84, 8.77)
STORAGE = (0.62, 8.37, 1.43, 8.77)
PORTAL_END = 6.65
BAR_FRONT = (3.54, 5.775, 4.30, 7.785)
BAR_DEPTH = (0.760, 0.590)
GUEST_ROUTE = BAR_FRONT[0] - MODULE[2]
SLAB = (1.35, 7.43, 5.73, 8.75, 2.90)
DISPLAY = (1.47, 9.23, 2.09, 10.41)
STOCK_TRAVEL = 0.35
DISPLAY_TRAVEL = 0.35
P1_BENCH = (0.57, 7.80, 1.79, 8.35)
P1_TABLE = (0.805, 7.055, 1.555, 7.805)
P1_CHAIRS = ((.85, 6.84), (1.40, 6.84))
P1_PULLED = ((.85, 6.59), (1.40, 6.59))
P2_TABLE = (.58, 7.82, 1.82, 8.35)
P2_STOOLS = ((.88, 7.54), (1.50, 7.54))
P2_PULLED = ((.88, 7.27), (1.50, 7.27))
P3_CHAIR = (.69, 7.57, 1.42, 8.29)
P3_SIDE = (1.46, 7.59, 1.82, 7.95)
MAIN_TABLE = .75
MODES = ("P1", "P2", "P3")
VIEWS = ("cafe", "shop", "overview", "detail", "plan")


def center(rect):
    a, b, c, d = rect
    return (a+c)/2, (b+d)/2


def spans(rect):
    a, b, c, d = rect
    return c-a, d-b
