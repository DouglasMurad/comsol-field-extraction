import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import numpy as np

import fields


class FieldTests(unittest.TestCase):
    data = np.array([[1, 2, 8], [0, 2, 6], [1, 0, 4], [0, 0, 2]], float)

    def test_coordinate_order(self):
        x, y, field = fields.grid(self.data)
        np.testing.assert_array_equal(field, [[2, 4], [6, 8]])

    def test_missing(self):
        with self.assertRaises(ValueError):
            fields.grid(self.data[:-1])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            fields.grid(self.data[[0, 1, 2, 2]])

    def test_invalid_values(self):
        for value in [-1, np.inf, np.nan]:
            rows = self.data.copy()
            rows[0, 2] = value
            with self.assertRaises(ValueError):
                fields.grid(rows)

    def test_reference(self):
        for v in [0, -1, np.nan, np.inf]:
            with self.assertRaises(ValueError):
                fields.positive(v)

    def test_examples(self):
        for name in ["spots", "fringes"]:
            _, _, a = fields.grid(fields.synthetic(name))
            self.assertEqual(a.shape, (121, 121))
            np.testing.assert_allclose(a, a[:, ::-1], atol=1e-12)

    def test_csv_cli(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "grid.csv"
            np.savetxt(path, self.data, delimiter=",", header="x,y,f", comments="% ")
            out = path.parent / "out"
            with patch.object(sys, "argv", ["fields.py", "csv", str(path), "--reference",
                                            "2", "--out", str(out)]):
                fields.main()
            rows = np.loadtxt(out / "fields.csv", delimiter=",", comments="%")
            np.testing.assert_array_equal(rows[:, 3], [1, 4, 9, 16])
            self.assertTrue((out / "map.png").read_bytes().startswith(b"\x89PNG"))

    def test_existing_folder(self):
        with TemporaryDirectory() as tmp, self.assertRaises(FileExistsError):
            fields.analyse(self.data, 1, Path(tmp), "test")

    def test_native_cleanup_on_error(self):
        client = Mock()
        loaded = client.load.return_value
        loaded.java.result.return_value.dataset.return_value.tags.return_value = ["solution"]
        with TemporaryDirectory() as tmp, patch.dict(sys.modules, {
                "mph": Mock(start=Mock(return_value=client)), "jpype": Mock()}):
            model = Path(tmp) / "placeholder.mph"
            model.touch()
            with self.assertRaisesRegex(ValueError, "Unknown dataset"):
                fields.native(model, Path(tmp) / "out", "missing", "f", 1, 1)
            client.remove.assert_called_once_with(loaded)
            loaded.save.assert_not_called()
            loaded.solve.assert_not_called()
