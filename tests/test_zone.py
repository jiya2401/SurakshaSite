from src.safety_twin.vision.geometry import point_in_polygon

def test_point_inside_polygon():
    polygon = [(0,0),(10,0),(10,10),(0,10)]
    assert point_in_polygon((5,5), polygon)

def test_point_outside_polygon():
    polygon = [(0,0),(10,0),(10,10),(0,10)]
    assert not point_in_polygon((15,5), polygon)
