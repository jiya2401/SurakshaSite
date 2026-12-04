"""Pure-Python image-space geometry helpers (no ML dependencies)."""
def point_in_polygon(point, polygon):
    """Ray-casting test. point=(x,y), polygon=[(x,y), ...] in pixels."""
    x, y = point
    inside = False
    j = len(polygon) - 1
    for i in range(len(polygon)):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        crosses = ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi
        )
        if crosses:
            inside = not inside
        j = i
    return inside
