from decimal import Decimal


def intersect(item1, item2):
    """Return True when the items overlap. Items that only touch do not overlap."""
    x1, y1, z1 = item1.position
    x2, y2, z2 = item2.position
    width1, height1, depth1 = item1.get_dimension()
    width2, height2, depth2 = item2.get_dimension()

    return (
        x1 < x2 + width2
        and x2 < x1 + width1
        and y1 < y2 + height2
        and y2 < y1 + height1
        and z1 < z2 + depth2
        and z2 < z1 + depth1
    )


def get_limit_number_of_decimals(number_of_decimals):
    return Decimal("1.{}".format("0" * number_of_decimals))


def set_to_decimal(value, number_of_decimals):
    number_of_decimals = get_limit_number_of_decimals(number_of_decimals)

    return Decimal(value).quantize(number_of_decimals)


def get_rounded_volume(item_or_bin, number_of_decimals):
    """Return the exact volume, after rounding each dimension."""
    return (
        set_to_decimal(item_or_bin.width, number_of_decimals)
        * set_to_decimal(item_or_bin.height, number_of_decimals)
        * set_to_decimal(item_or_bin.depth, number_of_decimals)
    )
