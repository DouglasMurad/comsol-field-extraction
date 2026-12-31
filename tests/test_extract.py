import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

import extract


class ExtractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.model = self.base / "test.mph"
        self.model.touch()
        self.a = extract.parser().parse_args([
            str(self.model), "--out", str(self.base / "out"), "--dataset", "dset1",
            "--offset", "4", "--bounds", "1", "2", "-2", "2", "--shape", "2", "3",
            "--reference", "2", "--unit", "um"])

    def test_planes(self):
        for plane, fixed in [("xy", 2), ("xz", 1), ("yz", 0)]:
            self.a.plane = plane
            xyz, u, v = extract.axes(self.a)
            self.assertEqual(u.shape, (3, 2))
            np.testing.assert_equal(xyz[fixed], 4)
            np.testing.assert_equal(xyz["xyz".index(plane[1])], v.ravel())

    def test_outer_matches(self):
        model = Mock()
        model.outer.return_value = ([1, 2, 3], [4e-7, 5e-7, 5e-7])
        self.a.wavelength_nm = 500
        self.assertEqual(extract.select(model, self.a), [2, 3])
        self.a.wavelength_nm = 510
        with self.assertRaises(ValueError):
            extract.select(model, self.a)

    def test_coordinate_guard(self):
        xyz, u, v = extract.axes(self.a)
        with self.assertRaises(ValueError):
            extract.export(self.a, self.a.out, xyz, u, v, np.zeros((4, 1, 6)))
        self.assertFalse(self.a.out.exists())

    def test_batch_output(self):
        a = self.a
        a.bin = self.base
        a.models *= 2
        a.chirality = "signed"
        a.unit = "nm"

        def sample(args, path, outer, expr, points, work):
            xyz = points / 1000
            return np.vstack([xyz, xyz[0], xyz[1]])[:, None, :]

        with patch("extract.compile_bridge"), patch("extract.batch", side_effect=sample):
            extract.run(a)
        self.assertEqual(len(list(a.out.glob("*/*.png"))), 10)
        for file in a.out.glob("*/*.csv"):
            d = np.loadtxt(file, delimiter=",", skiprows=1)
            np.testing.assert_allclose(d[:, 6], (d[:, 0] / 2)**2)
            np.testing.assert_allclose(d[:, 7], d[:, 1])
