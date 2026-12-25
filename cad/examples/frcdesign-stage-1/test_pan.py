import unittest
from bellypan import settings, study, tube_holes


class PanChecks(unittest.TestCase):
    def test_local_material(self):
        from shapely import Point, union_all
        c = settings()
        _, slots, cuts, drills, _, pads = study(c)
        relief = union_all([cut.shape for cut in cuts])
        for name, pad in pads:
            self.assertGreater(relief.intersection(pad).area, .25*pad.area, name)
        for x,y,d in drills:
            self.assertGreaterEqual(relief.distance(Point(x,y))-d/2, c["hole_margin"]-1e-6)
        for slot in slots:
            self.assertGreaterEqual(relief.distance(slot.shape), c["hole_margin"]-1e-6)

    def test_custom_frame(self):
        c = settings()
        c["frame"].update(custom_outline=[[-15,-13],[15,-13],[15,10],[12,13],[-15,13]],
                          rail_pattern=None,cross_pattern=None,additional_holes=[[-14.5,0,.196]])
        c["equipment"][3][3] = 90
        blank, slots, cuts, drills, _, _ = study(c)
        self.assertEqual(blank.shape.bounds,(-15,-13,15,13))
        self.assertEqual(len(drills),15)
        self.assertTrue(cuts)

    def test_grid_and_cross(self):
        c = settings()
        rows = list(tube_holes(c,(-13,-13,13,13)))
        self.assertEqual(len(rows),25)
        for name,s,x,y,d in rows:
            if name != "cross":
                self.assertEqual((s-.25)%.5,0)
                self.assertEqual(max(abs(x),abs(y)),12.5)
                self.assertEqual(abs(s-8.25)%3,0)
        f = c["frame"]
        f["cross_tube_y"] = 1
        f["cross_pattern"].update(offset=.25,pitch=5)
        cross = [row for row in tube_holes(c,(-14,-13,14,13)) if row[0]=="cross"]
        self.assertEqual([row[2] for row in cross],[-10,-5,0,5,10])
        self.assertTrue(all(row[3]==1.25 for row in cross))
        f["cross_pattern"]["offset"] = .99
        with self.assertRaisesRegex(ValueError,"cross tube"):
            list(tube_holes(c,(-14,-13,14,13)))

    def test_keepout(self):
        c = settings()
        c["robot_keepouts"] = [[[-6,4],[-4,4],[-4,6],[-6,6]]]
        with self.assertRaisesRegex(ValueError,"radio conflicts"):
            study(c)

    def test_tool(self):
        c = settings()
        c["cutter_diameter"] = .35
        with self.assertRaisesRegex(ValueError,"strap"):
            study(c)

    def test_overlap(self):
        c = settings()
        c["equipment"][2][1] = 3
        with self.assertRaisesRegex(ValueError,"breaker conflicts"):
            study(c)

    def test_no_equipment(self):
        c = settings()
        c.update(equipment=[],battery=None)
        c["frame"].update(width=24,length=30)
        self.assertEqual(len(study(c)[3]),29)


if __name__ == "__main__":
    unittest.main()


