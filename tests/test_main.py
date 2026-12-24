from decimal import Decimal
import unittest

from py3dbp import Bin, Item, Packer
from py3dbp.auxiliary_methods import intersect


def create_item(width, height, depth, position=(0, 0, 0)):
    """Return an item with the given dimensions and position."""
    item = Item("item", Decimal(width), Decimal(height), Decimal(depth), Decimal(1))
    item.position = position
    return item


def create_bin(width, height, depth):
    """Return a bin with the given dimensions."""
    return Bin("bin", Decimal(width), Decimal(height), Decimal(depth), Decimal(100))


class IntersectTest(unittest.TestCase):
    """Test finding items that overlap."""

    def test_intersect(self):
        """Test two items overlap only when they share some space on all three axes."""
        cases = [
            ("same place", (2, 2, 2), (0, 0, 0), True),
            ("part of the item", (2, 2, 2), (1, 1, 1), True),
            ("inside the item", (1, 1, 1), ("0.5", "0.5", "0.5"), True),
            ("larger than the item", (4, 4, 4), (-1, -1, -1), True),
            ("touches the width", (2, 2, 2), (2, 0, 0), False),
            ("touches the height", (2, 2, 2), (0, 2, 0), False),
            ("touches the depth", (2, 2, 2), (0, 0, 2), False),
            ("apart on one axis", (2, 2, 2), (0, 0, 5), False),
        ]
        item = create_item(2, 2, 2)

        for name, dimensions, position, expected in cases:
            other = create_item(*dimensions, [Decimal(value) for value in position])

            with self.subTest(name):
                self.assertIs(intersect(item, other), expected)
                self.assertIs(intersect(other, item), expected)


class HasVolumeForTest(unittest.TestCase):
    """Test comparing the volume of the items and the bin."""

    def test_volume(self):
        """Test the bin has volume for an exact fit, but not for one more item."""
        items = [create_item(1, 1, 1) for __ in range(8)]
        packing_bin = create_bin(2, 2, 2)

        self.assertTrue(packing_bin.has_volume_for([]))
        self.assertTrue(packing_bin.has_volume_for(items))
        self.assertFalse(packing_bin.has_volume_for(items + [create_item(1, 1, 1)]))

    def test_rounding(self):
        """Test each dimension is rounded as in `pack`, with an exact half to even."""
        packing_bin = create_bin("10.0001", "10.0001", "10.0001")

        for side, expected in (
            ("10.0004", True),
            ("10.0005", True),
            ("10.0006", False),
        ):
            item = create_item(side, side, side)
            packer = Packer()
            packer.add_bin(create_bin("10.0001", "10.0001", "10.0001"))
            packer.add_item(create_item(side, side, side))
            packer.pack()

            with self.subTest(side):
                self.assertIs(packing_bin.has_volume_for([item]), expected)
                self.assertIs(not packer.bins[0].unfitted_items, expected)


class PackTest(unittest.TestCase):
    """Test packing items into a bin."""

    def setUp(self):
        """Add a bin, and three items of which only the second one does not fit."""
        self.first, self.too_large, self.last = (
            create_item(1, 1, 1),
            create_item(3, 3, 3),
            create_item(1, 1, 1),
        )
        self.packing_bin = create_bin(2, 2, 2)
        self.packer = Packer()
        self.packer.add_bin(self.packing_bin)

        for item in (self.first, self.too_large, self.last):
            self.packer.add_item(item)

    def test_pack(self):
        """Test the items after one that does not fit are packed by default."""
        self.packer.pack()

        self.assertEqual(self.packing_bin.items, [self.first, self.last])
        self.assertEqual(self.packing_bin.unfitted_items, [self.too_large])

    def test_stop_on_unfitted(self):
        """Test packing stops at the first item that does not fit."""
        self.packer.pack(stop_on_unfitted=True)

        self.assertEqual(self.packing_bin.items, [self.first])
        self.assertEqual(self.packing_bin.unfitted_items, [self.too_large])


if __name__ == "__main__":
    unittest.main()
