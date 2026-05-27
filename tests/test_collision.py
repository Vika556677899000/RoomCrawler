from src.physics.collision import AABB


def test_aabb_intersects_when_overlapping():
    a = AABB(0, 0, 10, 10)
    b = AABB(5, 5, 10, 10)
    assert a.intersects(b)
    assert b.intersects(a)


def test_aabb_no_intersect_when_apart():
    a = AABB(0, 0, 10, 10)
    b = AABB(20, 0, 5, 5)
    assert not a.intersects(b)


def test_aabb_no_intersect_when_touching_edge():
    a = AABB(0, 0, 10, 10)
    b = AABB(10, 0, 10, 10)
    assert not a.intersects(b)


def test_aabb_contains_point_inside():
    a = AABB(0, 0, 10, 10)
    assert a.contains_point(5, 5)


def test_aabb_contains_point_outside():
    a = AABB(0, 0, 10, 10)
    assert not a.contains_point(15, 5)
    assert not a.contains_point(5, 15)
