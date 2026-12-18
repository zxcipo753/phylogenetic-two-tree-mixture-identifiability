"""Exact finite certificates for the tree mixtures and network calculations."""

import json
import sys
from collections import Counter
from fractions import Fraction
from functools import lru_cache, reduce
from itertools import combinations, combinations_with_replacement, permutations, product
from math import gcd, isqrt, prod
from pathlib import Path


PRIME = 8191
STATES = range(4)
TRIPLES = list(product(STATES, repeat=3))


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


WITNESSES = {
    1: [1101, 4663, 6943, 6573, 6257, 517, 2090, 966, 4059, 6234, 3683, 3869, 5338, 3110, 6462, 1720, 769, 3997, 233, 7319, 6847, 3194, 3546, 4977, 6245, 6285, 18, 5701, 3649, 2182, 5911, 6569, 1875, 4843, 7744, 838, 7385, 2601, 251, 183, 209, 5322, 4436, 76, 7694, 7220, 3123, 5624, 1775, 7939, 3458, 5947, 238, 4323, 1817, 6257, 3588, 7694, 4062, 4530, 1910, 2832, 1892],
    2: [7832, 7071, 7765, 6956, 464, 751, 696, 2958, 6845, 1386, 6030, 6628, 5487, 6995, 2525, 2061, 4964, 1739, 4971, 293, 4762, 5581, 1298, 8190, 3529, 5231, 3224, 6584, 5923, 7048, 8150, 4171, 7778, 3048, 4458, 7666, 3645, 4113, 2198, 7383, 295, 7136, 225, 2983, 3809, 7634, 2609, 7437, 3114, 3471, 7306, 7243, 4307, 1348, 4592, 1454, 1935, 1890, 196, 1448, 2664, 1423, 1120],
    3: [1950, 4855, 4459, 1069, 3031, 7504, 4948, 3884, 5126, 4759, 537, 4962, 108, 7446, 6861, 3844],
    4: [1934, 2485, 846, 5909, 3245, 3923, 1270, 739, 545, 163, 3290, 4501, 7520, 2371, 6558, 8111],
    5: [5103, 2093, 6077, 2938, 6515, 5657, 7721, 6894, 6062, 5342, 7556, 4343, 238, 6885, 3815, 6357],
    11: [3706, 7093, 4586, 7020, 7572, 6400, 3815, 3702, 4161, 7005, 4812, 1556, 1513, 6586, 4194, 3898, 5160, 5030, 6497, 1526, 772, 3659, 2486, 1162, 743, 4413, 6633, 7294, 5681, 5198, 344, 4878, 8047, 3246, 7904, 3711, 5357, 6054, 5043, 5326, 1291, 5105, 123, 6814, 4329, 518, 488, 293, 1559, 7206, 1982, 4913, 247, 6375, 3801, 2673, 3609, 4842, 6902, 1601, 4253, 1915, 5246],
    12: [3888, 2204, 5387, 4335, 5460, 2866, 1169, 3127, 89, 8165, 3070, 3953, 2246, 5271, 6639, 3771, 5658, 7081, 4928, 1865, 4573, 14, 5418, 5114, 1191, 8013, 3605, 3012, 1330, 2783, 7422, 1723, 482, 4721, 6708, 1636, 612, 4207, 5628, 6712, 2761, 5583, 3315, 6537, 6901, 716, 153, 7528, 498, 6715, 7496, 5424, 4170, 1829, 746, 8106, 8087, 3472, 7756, 3636, 922, 5414, 3467],
    21: [1352, 3425, 5651, 3425, 5202, 2305, 3925, 6909, 1770, 8108, 6494, 3889, 6618, 7891, 4199, 1504],
    23: [7577, 6385, 7771, 2375, 7311, 6797, 685, 140, 4850, 2513, 3472, 3107, 4343, 2934, 1068, 5948, 1573, 2191, 3642, 116, 1811],
    41: [3122, 2722, 1891, 8132, 1361, 7390],
    42: [5239, 913, 205, 6075, 2254, 2007],
    141: [4238, 6380, 248, 4755, 6424, 3892, 1453, 4700, 5716, 3788, 14, 7579],
    142: [4773, 5678, 5573, 5242, 3990, 1355, 3982, 2340, 2829, 2932, 6830, 6497],
    241: [5638, 4373, 6171, 850, 2901, 7568, 5748, 6748, 5824, 528, 1935, 4886, 5321, 7144, 4469],
    242: [2748, 225, 4065, 4344, 7881, 8051, 5116, 3979, 4208, 5850, 6354, 1408, 6, 1664, 2095],
    341: [4771, 2433, 4654, 8058, 1232, 7219, 489, 291, 6948],
    342: [990, 1713, 4782, 602, 575, 587, 3954, 7655, 6173],
    500: [6532, 3782, 7779, 4315, 4738, 3839, 2095, 5207, 6193, 5715, 3080, 1744],
    501: [5239, 2317, 5151, 2898, 1974, 5238, 6610, 2687, 2757, 4345, 2982, 1407],
    502: [4142, 2978, 1381, 5163, 2883, 5982, 6613, 6019, 5717, 7925, 1391, 7856],
    503: [1401, 1244, 2900, 5920, 1574, 3093, 2548, 1126, 7327, 5302, 155, 337],
    504: [3793, 6745, 4677, 3007, 6600, 102, 6166, 6880, 1569, 414, 1247, 1506],
    505: [1226, 2105, 6917, 2453, 2298, 2770, 5748, 3853, 2408, 4373, 6513, 4371],
    506: [6205, 6421, 4018, 2198, 3141, 4696, 3397, 7248, 2212, 6435, 1934, 6369],
    600: [7706, 2168, 2819],
    601: [1579, 5615, 4647],
    602: [3288, 1516, 2743],
    603: [1351, 4514, 4662],
    604: [526, 1662, 7466],
    605: [1411, 7233, 4706],
    606: [6023, 7206, 463],
    1000: [6369, 3515, 5488, 6229, 813, 3225, 2892, 516, 3834, 1358, 4381, 8019],
    1001: [6527, 7607, 481, 6232, 6228, 1623, 7068, 7739, 748, 4552, 7394, 3091],
    1002: [4268, 4880, 3451, 7368, 1810, 1179, 1068, 2273, 3965, 1041, 5129, 4779],
    1003: [4075, 4578, 2950, 1815, 5916, 3795, 3660, 4418, 3714, 3311, 213, 5645],
    2000: [3674, 407, 7760, 6296],
    2001: [4805, 178, 2970, 6583],
    2002: [5960, 4, 4099, 2651],
    2003: [924, 5842, 7905, 4573],
    2004: [4298, 43, 6469, 4933],
    2005: [3690, 112, 626, 3987],
    2006: [4546, 3222, 584, 5317],
    2007: [1661, 6365, 5420, 6157],
    9000: [2818, 2752, 4878, 258, 4425, 1203, 7471, 3551, 3779, 6238, 6559, 1415, 3724, 2956, 4087],
    9001: [304, 2472, 2074, 559, 4621, 2056, 4664, 6715, 4966, 8075, 4203, 444, 5838, 5411, 7314],
}


def samples(seed, size):
    require(0 < size <= len(WITNESSES[seed]), 'witness size')
    return WITNESSES[seed][:size]


def paired(*columns):
    require(len({len(column) for column in columns}) == 1, 'unequal lengths')
    return zip(*columns)


def rank(rows):
    basis = {}
    width = None
    for row in rows:
        if width is None:
            width = len(row)
        require(len(row) == width, 'ragged matrix')
        for column, entry in enumerate(row):
            entry %= PRIME
            if not entry:
                continue
            if column not in basis:
                inverse = pow(entry, -1, PRIME)
                basis[column] = [value * inverse % PRIME for value in row[column:]]
                if len(basis) == len(row):
                    return len(basis)
                break
            pivot = basis[column]
            row[column:] = [(value - entry * coeff) % PRIME
                            for value, coeff in paired(row[column:], pivot)]
    return len(basis)


class Jet:
    """Value, gradient, and their derivatives in one fixed direction."""

    def __init__(self, value, gradient, speed, mixed):
        self.value = value % PRIME
        self.gradient = gradient
        self.speed = speed % PRIME
        self.mixed = mixed

    def __add__(self, other):
        if isinstance(other, int):
            return Jet(self.value + other, self.gradient, self.speed, self.mixed)
        return Jet(self.value + other.value,
                   [(left + right) % PRIME for left, right in paired(self.gradient, other.gradient)],
                   self.speed + other.speed,
                   [(left + right) % PRIME for left, right in paired(self.mixed, other.mixed)])

    __radd__ = __add__

    def __mul__(self, other):
        if isinstance(other, int):
            return Jet(self.value * other, [other * val % PRIME for val in self.gradient],
                       self.speed * other, [other * val % PRIME for val in self.mixed])
        left, right = self.value, other.value
        first, second = self.speed, other.speed
        return Jet(left * right,
                   [(right * grad + left * deriv) % PRIME
                    for grad, deriv in paired(self.gradient, other.gradient)],
                   first * right + left * second,
                   [(right * hess + left * cross + second * grad + first * deriv) % PRIME
                    for hess, cross, grad, deriv in paired(self.mixed, other.mixed,
                                                       self.gradient, other.gradient)])

    __rmul__ = __mul__

    def compose(self, value, first, second):
        return Jet(value, [first * grad % PRIME for grad in self.gradient],
                   first * self.speed,
                   [(first * mixed + second * self.speed * grad) % PRIME
                    for mixed, grad in paired(self.mixed, self.gradient)])

    def inverse(self):
        value = pow(self.value, -1, PRIME)
        return self.compose(value, -value**2, 2 * value**3)


def variables(values, direction):
    size = len(values)
    require(len(direction) == size, 'direction dimension')
    return [Jet(value, [int(index == slot) for slot in range(size)], speed, [0] * size)
            for index, (value, speed) in enumerate(paired(values, direction))]


def normalized(entries):
    return entries + [1 + (-1) * sum(entries)]


def terracini(components, observations, dimension):
    require(len(components) == 2, 'two endpoints')
    for component in components:
        require(len(component) == observations, 'observation count')
        require(all(len(jet.gradient) == len(jet.mixed) == dimension for jet in component),
                'jet width')
        mass = sum(component)
        require(mass.value == 1 and not mass.speed and not any(mass.gradient + mass.mixed),
                'mass-one jet')
    return [[left.value] + left.gradient + [right.value] + right.gradient
            for left, right in paired(*components)]


def certify(name, components, dimension, observations=64, report=True):
    tangent = terracini(components, observations, dimension)
    width = 2 * dimension + 2
    require(len(tangent[0]) == width, name + ' width')
    ranks = [rank([row[:] for row in tangent])]
    for component in components:
        ranks.append(rank([row + jet.mixed for row, jet in paired(tangent, component)]))
    if report:
        print(f'{name}: computed [J, J|H1, J|H2] ranks {ranks}', flush=True)
    require(dimension > 0 and ranks == [width, width + dimension, width + dimension],
            f'{name}: failed ranks {ranks}')


def gm_quartet(order, seed):
    params = variables(samples(seed, 63), samples(seed + 10, 63))
    joint = normalized(params[:15])
    pendant = [[normalized(params[start:start + 3])
                for start in range(offset, offset + 12, 3)] for offset in range(15, 63, 12)]
    output = []
    for pattern in product(STATES, repeat=4):
        emissions = [[pendant[slot][state][pattern[leaf]] for state in STATES]
                     for slot, leaf in enumerate(order)]
        left = [emissions[0][state] * emissions[1][state] for state in STATES]
        right = [emissions[2][state] * emissions[3][state] for state in STATES]
        output.append(sum(left[parent] * joint[4 * parent + child] * right[child]
                          for parent in STATES for child in STATES))
    return output


def flows(size):
    for prefix in product(STATES, repeat=size - 1):
        total = 0
        for state in prefix:
            total ^= state
        yield prefix + (total,)


def exponent(pattern, tree):
    colors = list(pattern)
    for split in tree:
        total = 0
        for leaf, state in enumerate(pattern):
            if split & (1 << leaf):
                total ^= state
        colors.append(total)
    return [1] + [int(color == state) for color in colors for state in (1, 2, 3)]


def dot(left, right):
    return sum(first * second for first, second in paired(left, right))


def tropical_k3p(second):
    matrices = [[exponent(pattern, (split,)) for pattern in flows(4)] for split in (3, second)]
    seed, cutoff = {3: (1, 13198), 5: (2, -18928)}[second]
    heights = [samples(2 * seed + side, 16) for side in range(2)]
    scores = [dot(row1, heights[0]) - dot(row2, heights[1]) for row1, row2 in paired(*matrices)]
    require(len(scores) == 64 and all(2 * score != cutoff for score in scores), 'flow split')
    results = []
    for side, matrix in enumerate(matrices):
        winners = [row for row, score in paired(matrix, scores) if int(2 * score > cutoff) == side]
        require(len(winners) == 32, 'winner count')
        direction = samples(9000 + side, 15)
        augmented = [row + [entry * dot(row[1:], direction) % PRIME for entry in row[1:]]
                     for row in winners]
        results.append(rank(augmented))
    require(results == [31, 31], 'tropical ranks')
    print(f'K3P 3/{second}, cutoff {cutoff}: computed {results}; deduced J,H1,H2 = 32,47,47')


def spectral_frame(seed, params):
    stationary = normalized(params[:3])
    data = samples(seed + 100, 12)
    raw = [data[start:start + 4] for start in (0, 4, 8)]
    first, second, third = params[3:6]
    vectors = [[1] * 4,
               [raw[0][state] + first * raw[1][state] + second * raw[2][state] for state in STATES],
               [raw[1][state] + third * raw[2][state] for state in STATES], raw[2]]
    dual = [stationary]
    for slot in (1, 2, 3):
        vector = vectors[slot]
        for previous in range(slot):
            coeff = dot(dual[previous], vector)
            vector = [val + (-1) * coeff * base for val, base in paired(vector, vectors[previous])]
        vectors[slot] = vector
        weighted = [val * prob for val, prob in paired(vector, stationary)]
        inverse = dot(weighted, vector).inverse()
        dual.append([val * inverse for val in weighted])
    return stationary, vectors, dual


def check_moments():
    stationary, vectors, _ = spectral_frame(41, variables(samples(41, 6), [0] * 6))
    for pattern in combinations_with_replacement((1, 2, 3), 3):
        moment = sum(stationary[state] * prod(vectors[color][state] for color in pattern)
                     for state in STATES)
        require(moment.value != 0, 'zero cubic moment')
    print('GTR network: all ten nonconstant cubic moments nonzero', flush=True)


def gamma_factor(argument, degree, shape):
    require(argument.value == degree % PRIME, 'spectral degree')
    constant = pow(17, degree, PRIME)
    factor = argument.compose(constant, -constant, constant)
    if shape is not None:
        square = argument * argument
        correction = square * pow(2, -1, PRIME)
        quadratic = square * square * pow(8, -1, PRIME) + (-pow(3, -1, PRIME)) * square * argument
        factor = factor * (1 + shape * correction + shape * shape * quadratic)
    return factor


def check_gamma_jet():
    for degree in (1, 0, 3, 5):
        inverse = pow(17, -degree, PRIME)
        for direction in ([0, 1], [1, 0]):
            argument, shape = variables([degree, 0], direction)
            jet = gamma_factor(argument, degree, shape) * inverse
            require(jet.value == 1 and jet.gradient[0] == PRIME - 1
                    and (2 * jet.gradient[1] - degree**2) % PRIME == 0,
                    'gamma value or gradient at z=0')
            require(jet.speed == dot(jet.gradient, direction) % PRIME, 'gamma speed')
            if direction[1]:
                cross, second = jet.mixed
                expected = -5 if degree == 1 else degree**3 * (3 * degree - 8)
                require((12 * second - expected) % PRIME == 0,
                        f'gamma Hessian zz at D={degree}, z=0: expected 12*g_zz/g = '
                        f'{expected} mod {PRIME}, got {12 * second % PRIME}')
            else:
                diagonal, cross = jet.mixed
                require(diagonal == 1, 'gamma Hessian DD at z=0')
            require((2 * cross - degree * (2 - degree)) % PRIME == 0,
                    f'gamma Hessian Dz at D={degree}, z=0')
    print('Gamma scalar jet: value, gradient, DD, Dz, zD and zz passed (g_zz/g = -5/12 at D=1)')


def tripod(seed, lengths, gamma, invariant, algebraic=False):
    require(len(lengths) == (0 if algebraic else 3), 'tripod length count')
    eigenvalues = [0, 1, 3, 5] if seed == 41 else [0, 1, 2, 7]
    values = samples(seed, 6) + eigenvalues[2:] + list(lengths)
    if gamma:
        values.append(0)
    if invariant:
        values.append(seed + 2)
    if algebraic:
        values = values[:6] + samples(seed + 300, 9)
    params = variables(values, samples(seed + 200, len(values)))
    stationary, vectors, dual = spectral_frame(seed, params)
    rates = [0, 1] + params[6:8]
    shape = params[11] if gamma else None
    proportion = params[-1] if invariant else 0
    tensor = {}
    for pattern in TRIPLES:
        moment = sum(stationary[state] * prod(vectors[color][state] for color in pattern)
                     for state in STATES)
        if algebraic:
            factor = prod(params[5 + 3 * axis + color] for axis, color in enumerate(pattern) if color)
        else:
            argument = sum(rates[color] * length for color, length in paired(pattern, params[8:11]))
            degree = sum(eigenvalues[color] * length for color, length in paired(pattern, lengths))
            factor = gamma_factor(argument, degree, shape)
        tensor[pattern] = moment * (proportion + (1 + (-1) * proportion) * factor)
    for axis in range(3):
        tensor = {pattern: sum(dual[color][pattern[axis]] *
                               tensor[pattern[:axis] + (color,) + pattern[axis + 1:]]
                               for color in STATES) for pattern in TRIPLES}
    return list(tensor.values())


GRID = 10**120


class Enclosure:
    __slots__ = ('low', 'high')

    def __init__(self, low, high):
        require(low <= high, 'empty interval')
        self.low, self.high = low, high

    def __add__(self, other):
        other = enclose(other)
        return Enclosure(self.low + other.low, self.high + other.high)

    __radd__ = __add__

    def __neg__(self):
        return Enclosure(-self.high, -self.low)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        other = enclose(other)
        endpoints = (self.low * other.low, self.high * other.low,
                     self.low * other.high, self.high * other.high)
        return Enclosure(min(endpoints) // GRID, -(-max(endpoints) // GRID))

    __rmul__ = __mul__

    def inverse(self):
        require(self.low * self.high > 0, 'division through zero')
        return Enclosure(GRID**2 // self.high, -(-GRID**2 // self.low))


def enclose(value):
    if isinstance(value, Enclosure):
        return value
    scaled = value * GRID
    return Enclosure(scaled // 1, -(-scaled // 1))


@lru_cache(None)
def log_interval(low, high):
    base = Enclosure(low, high)
    ratio = (base - 1) * (base + 1).inverse()
    require(5 * max(abs(ratio.low), abs(ratio.high)) <= 4 * GRID, 'log range')
    square = ratio * ratio
    total = enclose(0)
    for index in reversed(range(700)):
        total = total * square + Fraction(1, 2 * index + 1)
    return 2 * ratio * total + Enclosure(-1, 1)


class Series:
    """Univariate Taylor coefficients through order two, independently of Jet."""

    def __init__(self, base, linear=0, quadratic=0):
        self.base, self.linear, self.quadratic = map(enclose, (base, linear, quadratic))

    def __add__(self, other):
        if not isinstance(other, Series):
            other = Series(other)
        return Series(self.base + other.base, self.linear + other.linear,
                      self.quadratic + other.quadratic)

    __radd__ = __add__

    def __mul__(self, other):
        if not isinstance(other, Series):
            other = Series(other)
        return Series(self.base * other.base, self.linear * other.base + self.base * other.linear,
                      self.quadratic * other.base + self.linear * other.linear + self.base * other.quadratic)

    __rmul__ = __mul__

    def inverse(self):
        reciprocal = self.base.inverse()
        slope = self.linear * reciprocal
        return Series(reciprocal, -slope * reciprocal,
                      (slope * slope - self.quadratic * reciprocal) * reciprocal)

    def logarithm(self):
        reciprocal = self.base.inverse()
        slope = self.linear * reciprocal
        return Series(log_interval(self.base.low, self.base.high), slope,
                      self.quadratic * reciprocal - slope * slope * Fraction(1, 2))


def physical_tripod(side, direction):
    masses = ((1, 2, 3, 4), (3, 5, 4, 2))[side]
    angles = ((1, 2, 3), (2, 4, 1))[side]
    tenths = ((11, 12, 2, 5, 8), (12, 13, 4, 9, 6))[side]
    values = [Fraction(mass, sum(masses)) for mass in masses[:3]] + list(angles)
    values += [Fraction(num, 10) for num in tenths] + [1, Fraction(1, 3 + side)]
    params = [Series(value, speed) for value, speed in paired(values, direction)]
    stationary = normalized(params[:3])
    vectors = [[Series(1)] * 4]
    for index in (1, 2, 3):
        vectors.append([stationary[index]] * index + [-1 * sum(stationary[:index])]
                       + [Series(0)] * (3 - index))

    def norm(vector):
        return sum(mass * entry * entry for mass, entry in paired(stationary, vector))

    for (first, second), angle in paired([(1, 2), (1, 3), (2, 3)], params[3:6]):
        left, right = vectors[first], vectors[second]
        ratio = norm(right) * norm(left).inverse()
        scale = ratio * angle * angle
        diagonal = 1 + (-1) * scale
        factor = (1 + scale).inverse()
        vectors[first] = [(diagonal * entry + 2 * angle * other) * factor
                          for entry, other in paired(left, right)]
        vectors[second] = [(diagonal * other + (-2) * ratio * angle * entry) * factor
                           for entry, other in paired(left, right)]
    dual = [[mass * entry * norm(vector).inverse() for mass, entry in paired(stationary, vector)]
            for vector in vectors]
    rates = [Series(0), Series(1)] + params[6:8]
    for source, target in permutations(STATES, 2):
        generator = sum(-1 * rates[slot] * vectors[slot][source] * dual[slot][target]
                        for slot in STATES)
        require(generator.base.low > 0, 'not a positive generator')
    shape, proportion = params[11:]
    require(shape.base.low == shape.base.high == GRID, 'interior base shape')
    tensor = {}
    for pattern in TRIPLES:
        moment = sum(stationary[state] * prod(vectors[color][state] for color in pattern)
                     for state in STATES)
        if all(pattern):
            require(moment.base.low * moment.base.high > 0, 'interior cubic zero')
        argument = sum(rates[color] * length for color, length in paired(pattern, params[8:11]))
        base = 1 + shape * argument
        decay = base.logarithm() * shape.inverse()
        multiplier = Series(base.base.inverse()) * Series(1, -decay.linear,
                         decay.linear * decay.linear * Fraction(1, 2) - decay.quadratic)
        tensor[pattern] = moment * (proportion + (1 + (-1) * proportion) * multiplier)
    for axis in (2, 1, 0):
        tensor = {pattern: sum(dual[color][pattern[axis]] *
                               tensor[pattern[:axis] + (color,) + pattern[axis + 1:]]
                               for color in STATES) for pattern in TRIPLES}
    return [tensor[pattern] for pattern in TRIPLES]


def interior_gamma():
    require(2 * 4**1401 * 25 * GRID < 1401 * 9 * 5**1401, 'log tail')
    directions = [(1, 1, 2, -3, -2, -4, -1, -2, 2, -4, 2, -1, 1),
                  (-4, 4, 3, -1, -1, -3, -1, 0, 1, -3, -2, 0, 1)]
    tangent = []
    blocks = [[], []]
    for side, direction in enumerate(directions):
        original = physical_tripod(side, direction)
        tangent.append([entry.base for entry in original])
        for slot in range(13):
            unit = [int(index == slot) for index in range(13)]
            partial = physical_tripod(side, unit)
            together = physical_tripod(side, [speed + step for speed, step in paired(direction, unit)])
            tangent.append([entry.linear for entry in partial])
            blocks[side].append([both.quadratic - single.quadratic - fixed.quadratic
                                 for both, single, fixed in paired(together, partial, original)])
    common = [63, 0, 21, 42, 41, 62, 61, 40, 60, 47, 59, 20, 54, 43, 25, 4, 29, 7,
              34, 12, 58, 55, 32, 26, 5, 31, 33, 8]
    extras = [[22, 53, 17, 46, 51, 57, 48, 11, 38, 13, 15, 56, 39],
              [10, 22, 6, 23, 17, 50, 51, 49, 48, 44, 3, 46, 53]]
    for block, extra in paired(blocks, extras):
        columns = tangent + block
        indices = common + extra
        require(len(tangent) == 28 and len(columns) == len(set(indices)) == 41
                and all(len(column) == 64 for column in columns), 'interval minor shape')
        rows = [[column[index] for column in columns] for index in indices]
        for slot, row in enumerate(rows):
            pivot = row[slot]
            require(max(pivot.low, -pivot.high) * 10**5 > GRID, 'unresolved interval pivot')
            inverse = pivot.inverse()
            for other in rows[slot + 1:]:
                factor = other[slot] * inverse
                for index in range(slot + 1, len(columns)):
                    other[index] = other[index] - factor * row[index]
    print('Interior Gamma+I: both interval minors pass, ranks 28,41,41')


def shared_tripod():
    def determinant2(matrix):
        return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]

    def square_root(value):
        root = Fraction(isqrt(value.numerator), isqrt(value.denominator))
        require(root * root == value, 'non-square discriminant')
        return root

    lengths = [(1, 3, 4), (3, 2, 1)]
    weights = [Fraction(2, 5), Fraction(3, 5)]
    moments = {pattern: sum(weight * Fraction(1, 2**dot(path, pattern))
                            for weight, path in paired(weights, lengths))
               for pattern in product((10, 11, 12), repeat=3)}
    slices = [[[moments[first, second, last] for second in (10, 11)] for first in (10, 11)]
              for last in (10, 11)]
    leading, constant = map(determinant2, slices)
    require(leading != 0, 'singular reference slice')
    middle = determinant2([[entry - other for entry, other in paired(row, alt)]
                           for row, alt in paired(*slices)]) - leading - constant
    radical = square_root(middle**2 - 4 * leading * constant)
    roots = [(-middle + sign * radical) / (2 * leading) for sign in (-1, 1)]
    require(roots[0] != roots[1], 'coincident third-mode ratios')
    pieces = []
    for root, other in permutations(roots):
        def part(first, second):
            return (moments[first, second, 11] - other * moments[first, second, 10]) / (root - other)

        coefficient = part(10, 10)
        ratios = (part(11, 10) / coefficient, part(10, 11) / coefficient, root)
        require(all(0 < value < 1 for value in ratios), 'nonphysical ratio')
        pieces.append((coefficient, ratios))
    for pattern, moment in moments.items():
        require(moment == sum(coefficient * prod(value**(rate - 10)
                                                for value, rate in paired(ratios, pattern))
                              for coefficient, ratios in pieces), 'normalized CP factors')

    def mass(power):
        return sum(coefficient / prod(ratios)**power for coefficient, ratios in pieces)

    require(mass(9) < mass(10) == 1 < mass(11), 'common-rate scale')
    recovered = {(coefficient / prod(ratios)**10, ratios) for coefficient, ratios in pieces}
    expected = {(weight, tuple(Fraction(1, 2**entry) for entry in path))
                for weight, path in paired(weights, lengths)}
    require(recovered == expected, 'shared-generator recovery')
    print('Shared GTR: rational pencil, all 27 moments, scale and both weighted triples passed')


def graft(trees, size):
    new_bit = 1 << size
    twigs = tuple(1 << leaf for leaf in range(1, size))
    result = set()
    for tree in trees:
        for edge in tree + twigs + (new_bit - 2,):
            splits = [split | new_bit if split != edge and split & edge == edge else split
                      for split in tree]
            splits.append(edge if edge == new_bit - 2 else edge | new_bit)
            result.add(tuple(sorted(splits)))
    require(len(result) == len(trees) * (2 * size - 3), 'graft count')
    return result


def check_separation(tree, size, quads):
    edges = tuple(1 << leaf for leaf in range(size)) + tree
    require(len(set(edges)) == 2 * size - 3, 'bad split list')
    isolated = set()
    for mask in quads:
        restricted = [min(mask & edge, mask & ~edge) for edge in edges]
        require(len(set(restricted) - {0}) == 5, 'bad quartet')
        isolated.update(edge for edge, part in paired(edges, restricted)
                        if part and restricted.count(part) == 1)
    require(isolated == set(edges), 'non-isolated edge')
    paths = [[((edge >> left) ^ (edge >> right)) & 1 for edge in edges]
             for left, right in combinations(range(size), 2)]
    require(rank(paths) == len(edges), 'path incidence')


def gm_basis(split):
    patterns = [(state,) * 4 for state in STATES]
    for edge in (1, 2, 4, 8, split):
        patterns.extend(tuple(left if edge & (1 << leaf) else right for leaf in STATES)
                        for left in STATES for right in STATES if left != right)
    require(len(set(patterns)) == 64, 'GM basis')
    return patterns


def gm_star_check():
    transitions = []
    for leaf in range(7):
        data = samples(500 + leaf, 12)
        matrix = [[val % PRIME for val in normalized(data[start:start + 3])]
                  for start in range(0, 12, 3)]
        require(rank([row[:] for row in matrix]) == 4, 'pendant matrix')
        transitions.append(matrix)
    bases = [gm_basis(split) for split in (3, 5, 9)]
    blacklist = [set(basis) for basis in bases]
    for leaves in combinations(range(7), 4):
        matrices = [transitions[leaf] for leaf in leaves]
        for basis in bases:
            rows = {pattern: [prod(matrix[source][target] for matrix, source, target in
                                   paired(matrices, column, pattern)) % PRIME for column in basis]
                    for pattern in product(STATES, repeat=4)}
            for excluded in blacklist:
                remaining = (row[:] for pattern, row in rows.items() if pattern not in excluded)
                require(rank(remaining) == 64, 'GM star intersection')
    print('GM star tangent intersections: 35 quartets x 9 ordered pairs trivial', flush=True)


def k3p_star_check():
    values = [[1] + samples(600 + leaf, 3) for leaf in range(7)]
    patterns = list(flows(4))
    require(len(set(patterns)) == len(patterns) == 64, 'K3P flow count')
    bases = [[exponent(pattern, (split,)) for pattern in patterns] for split in (3, 5, 9)]
    for leaves in combinations(range(7), 4):
        factors = [prod(values[leaf][state] for leaf, state in paired(leaves, pattern)) % PRIME
                   for pattern in patterns]
        for left, right in product(bases, repeat=2):
            rows = [row1 + [value * factor % PRIME for value in row2]
                    for row1, row2, factor in paired(left, right, factors)]
            require(rank(rows) == 32, 'K3P star intersection')
    print('K3P star tangent intersections: 35 quartets x 9 ordered pairs trivial', flush=True)


def gtr_star_check(gamma, invariant):
    pendants = ((2, 5, 9, 14, 21, 26, 32), (7, 3, 8, 19, 23, 29, 39))
    for leaves in combinations(range(7), 3):
        components = [tripod(41 + side, [lengths[leaf] for leaf in leaves], gamma, invariant)
                      for side, lengths in enumerate(pendants)]
        if leaves == (0, 1, 2):
            certify(f'GTR tripod gamma={gamma} I={invariant}', components, 11 + gamma + invariant)
        else:
            require(rank(terracini(components, 64, 11 + gamma + invariant)) == 24 + 2 * (gamma + invariant),
                    f'GTR tripod {leaves} gamma={gamma} I={invariant}')
    print(f'Computed full J on all 35 triples: gamma={gamma} I={invariant}')


def verify_all_pairs():
    gm_star_check()
    k3p_star_check()
    for gamma, invariant in product((False, True), repeat=2):
        gtr_star_check(gamma, invariant)
    certify('Algebraic common-frame tripod',
            [tripod(seed, (), False, False, True) for seed in (41, 42)], 15)
    trees = {()}
    for size in range(4, 8):
        trees = graft(trees, size - 1)
        quads = [sum(1 << leaf for leaf in leaves) for leaves in combinations(range(size), 4)]
        for tree in trees:
            check_separation(tree, size, quads)
        count = len(trees)
        edges = 2 * size - 3
        print(f'n={size}: {count} trees, {count * (count + 1) // 2} unordered pairs; '
              f'deduced cone J ranks GM={2 * (4 + 12 * edges)}, K3P={2 * (1 + 3 * edges)}, '
              f'GTR={2 * (9 + edges)}, +I or +Gamma={2 * (10 + edges)}, '
              f'+Gamma+I={2 * (11 + edges)}', flush=True)


def gm_triangle():
    joint = samples(21, 16)
    data = samples(23, 21)
    profiles = [[0] * 4] + [normalized(data[start:start + 3]) for start in range(0, 21, 3)]
    for row in profiles[1:4]:
        row[-1] -= 1
    tensor = {(left, right, color): joint[4 * left + right] *
              (profiles[left][color] + profiles[4 + right][color]) % PRIME
              for left, right, color in TRIPLES}
    rows = []
    for left, right, color in TRIPLES:
        index = 4 * left + right
        row = [tensor[left, right, color] * (index == slot) for slot in range(16)]
        row.extend(joint[index] * (slot in (left, right + 4)) * ((color == place) - (color == 3))
                   % PRIME for slot in range(1, 8) for place in range(3))
        row.extend(tensor[state, right, color] * (left == target)
                   for state, target in permutations(STATES, 2))
        row.extend(tensor[left, state, color] * (right == target)
                   for state, target in permutations(STATES, 2))
        row.extend(tensor[left, right, state] * (color == target)
                   for state, target in product(STATES, repeat=2))
        rows.append(row)
    require(len(rows) == 64 and all(len(row) == 77 for row in rows), 'triangle shape')
    ranks = [rank([row[:61] for row in rows]), rank(rows)]
    require(ranks == [61, 63], 'triangle leaf action')
    print(f'GM triangle: tangent, enlarged by GL on hybrid leaf {ranks}', flush=True)


def determinant(first, second, third):
    return (first[0] * (second[1] * third[2] - second[2] * third[1])
            + first[1] * (second[2] * third[0] - second[0] * third[2])
            + first[2] * (second[0] * third[1] - second[1] * third[0]))


def cubic_rows(tensor, middle, hybrid, extended=False):
    require(len(tensor) == 256, 'four-port shape')
    axes = [axis for axis in STATES if axis not in (middle, hybrid)] + [middle, hybrid]
    entries = {tuple(pattern[axis] for axis in axes): val for pattern, val in tensor.items()}
    words = [sorted(set(permutations(word))) for word in combinations_with_replacement(STATES, 3)]
    vectors_to_try = [samples(2000 + trial, 4) for trial in range(8)]
    if extended:
        vectors_to_try.extend([[int(color == slot) for color in STATES] for slot in STATES])
    for vector in vectors_to_try:
        matrix = {(left, right, center): sum(entries[left, right, center, color] * vector[color]
                                             for color in STATES) % PRIME
                  for left, right, center in TRIPLES}
        for rows, cols in product(combinations(STATES, 3), repeat=2):
            vectors = {(row, state): [matrix[row, col, state] for col in cols]
                       for row in rows for state in STATES}
            yield [sum(determinant(*(vectors[row, state] for row, state in paired(rows, word)))
                       for word in orbit) % PRIME for orbit in words]
    if extended:
        marginal = {index: sum(entries[index + (color,)] for color in STATES) for index in TRIPLES}
        for (top, bottom), (left, right) in product(combinations(STATES, 2), repeat=2):
            for slot in STATES:
                yield [sum(marginal[top, left, first] * marginal[bottom, right, second]
                           - marginal[top, right, first] * marginal[bottom, left, second]
                           for first, second, third in orbit if third == slot) % PRIME
                       for orbit in words]


def gm_sunlet():
    left, right, first, second = [[val for start in range(0, 12, 3)
                                   for val in normalized(data[start:start + 3])]
                                  for data in (samples(1000 + number, 12) for number in STATES)]
    tensor = {(side, mid, end, color): left[4 * mid + side] * right[4 * mid + end] *
              (first[4 * side + color] + second[4 * end + color]) % PRIME
              for side, mid, end, color in product(STATES, repeat=4)}
    for mid, hybrid in permutations(STATES, 2):
        result = rank(cubic_rows(tensor, mid, hybrid))
        require(result == (16 if (mid, hybrid) == (1, 3) else 20), '4-sunlet cubics')
    print('GM 4-sunlet: cubic ranks 16 at (middle,hybrid), 20 at all 11 alternatives', flush=True)
    tree = {(side, mid, end, color): (1 + (side == mid)) * (side == end and mid == color)
            for side, mid, end, color in product(STATES, repeat=4)}
    results = []
    for data in (tensor, tree):
        rows = list(cubic_rows(data, 1, 3, True))
        require(len(rows) == 336 and all(len(row) == 20 for row in rows), 'extended rows')
        results.append(rank(rows))
    require(results == [16, 20], 'extended cubic ranks')
    print(f'GM extended cubics, computed sunlet / non-displayed tree: {results}')


def sunlet_fiber(histograms):
    hybrid, left, middle, right = [list(counts) for counts in histograms]
    colors = [state for state, count in enumerate(hybrid) for _ in range(count)]

    def extend(prefix):
        if len(prefix) == len(colors):
            yield prefix
            return
        color = colors[len(prefix)]
        for first in STATES:
            if not left[first]:
                continue
            for last in STATES:
                center = color ^ first ^ last
                variable = (color, first, center, last)
                if not right[last] or not middle[center] or (prefix and prefix[-1] > variable):
                    continue
                left[first] -= 1
                middle[center] -= 1
                right[last] -= 1
                yield from extend(prefix + (variable,))
                left[first] += 1
                middle[center] += 1
                right[last] += 1

    return list(extend(()))


def sunlet_column(monomial):
    powers = [32**slot for slot in range(12)]
    terms = {0: 1}
    for color, first, center, last in monomial:
        if color == 0:
            continue
        shifts = (powers[color] + powers[4 + (first ^ color)] - powers[4 + first],
                  powers[8 + (last ^ color)] - powers[8 + last])
        updated = {}
        for key, coefficient in terms.items():
            for shift in shifts:
                updated[key + shift] = updated.get(key + shift, 0) + coefficient
        terms = updated
    return terms


def direct_sunlet_column(monomial):
    active = [variable for variable in monomial if variable[0]]
    terms = Counter()
    for choices in product(range(2), repeat=len(active)):
        exponents = [0] * 12
        for color, first, center, last in monomial:
            require(color ^ first ^ center ^ last == 0, 'not a flow')
            if not color:
                exponents[4 + first] += 1
                exponents[8 + last] += 1
        for (color, first, _, last), route in paired(active, choices):
            exponents[color] += route
            exponents[4 + (first ^ color if route else first)] += 1
            exponents[8 + (last if route else last ^ color)] += 1
        terms[tuple(exponents)] += 1
    return terms


def combine(vector, pivot, first, second):
    result = {key: first * value for key, value in vector.items()}
    for key, value in pivot.items():
        result[key] = result.get(key, 0) - second * value
        if result[key] == 0:
            del result[key]
    return result


def relations(columns, track=True):
    columns = list(columns)
    if track:
        frequency = Counter(key for _, column in columns for key in column)
        order = {key: index for index, key in enumerate(sorted(frequency, key=frequency.get))}
    pivots = {}
    for index, column in columns:
        combination = {index: 1} if track else {}
        while column:
            lead = min(column, key=order.get) if track else max(column)
            if lead not in pivots:
                pivots[lead] = column, combination
                break
            pivot, representation = pivots[lead]
            divisor = gcd(pivot[lead], column[lead])
            first, second = pivot[lead] // divisor, column[lead] // divisor
            column = combine(column, pivot, first, second)
            if track:
                combination = combine(combination, representation, first, second)
            if max(abs(first), abs(second)) > 128:
                divisor = reduce(gcd, combination.values(), reduce(gcd, column.values(), 0))
                if divisor > 1:
                    column = {key: val // divisor for key, val in column.items()}
                    combination = {key: val // divisor for key, val in combination.items()}
        else:
            yield combination


def separate_nine(fiber, lower, full):
    pivots = {}
    for index, relation in enumerate(lower + full):
        residual = relation
        while residual:
            lead = max(residual)
            if lead not in pivots:
                pivots[lead] = residual
                break
            pivot = pivots[lead]
            residual = combine(residual, pivot, pivot[lead], residual[lead])
            if residual:
                divisor = reduce(gcd, residual.values(), 0)
                residual = {key: value // divisor for key, value in residual.items()}
        if index >= len(lower) and residual:
            break
    require(len(pivots) == 86 and residual, 'degree-nine complement')
    dual = {}
    for key, row in sorted(pivots.items()):
        target = int(key == lead)
        dual[key] = Fraction(target - sum(val * dual.get(slot, 0) for slot, val in row.items()),
                             row[key])

    def evaluate(vector):
        return sum(coefficient * dual.get(slot, 0) for slot, coefficient in vector.items())

    require(all(not evaluate(vector) for vector in lower), 'lower annihilation')
    require(evaluate(relation) == 1, 'degree-nine pairing')

    def terms(vector):
        return {' '.join(''.join(map(str, flow)) for flow in fiber[slot]): str(value)
                for slot, value in vector.items() if value}

    distinguished = '0303 0303 0303 1010 1023 2103 2112 3012 3120'
    generator = terms(relation)
    functional = terms(dual)
    require(len(generator) == 164 and generator.get(distinguished) == '-1'
            and functional == {distinguished: '-1'}, 'degree-nine support')
    return {'order': 'HIMJ', 'generator': generator, 'functional': functional,
            'pairing': str(evaluate(relation)), 'lower_relations': len(lower)}


def sunlet_degrees(histograms, export=False):
    degree = sum(histograms[0])
    require(2 * degree < 32 and all(sum(hist) == degree for hist in histograms), 'degree')
    fiber = sunlet_fiber(histograms)
    require(len(set(fiber)) == len(fiber), 'duplicate monomial')
    for monomial in fiber:
        require(len(monomial) == degree and all(len(flow) == 4 for flow in monomial), 'fiber shape')
        require([tuple(colors.count(state) for state in STATES) for colors in paired(*monomial)]
                == histograms, 'fiber grade')
    columns = [sunlet_column(monomial) for monomial in fiber]
    variables_used = {variable for monomial in fiber for variable in monomial}
    lower = []
    for variable in sorted(variables_used):
        lower.extend(relations((index, columns[index]) for index, monomial in enumerate(fiber)
                               if variable in monomial))
    full = list(relations(enumerate(columns)))
    if degree == 9:
        direct = [direct_sunlet_column(monomial) for monomial in fiber]
        for relation in full:
            residual = Counter()
            for index, coefficient in relation.items():
                for term, multiplicity in direct[index].items():
                    residual[term] += coefficient * multiplicity
            require(not any(residual.values()), 'degree-nine direct expansion')
    lower.sort(key=len)
    lower_dim = len(lower) - sum(1 for _ in relations(enumerate(lower), track=False))
    require(len(lower) == {5: 27, 6: 117, 7: 22, 8: 741, 9: 368}[degree], 'raw lower total')
    if degree == 9:
        certificate = separate_nine(fiber, lower, full)
        canonical = (json.dumps(certificate, sort_keys=True, indent=2) + '\n').encode('ascii')
        if export:
            sys.stdout.buffer.write(canonical)
        else:
            stored = Path(__file__).resolve().with_name('DEGREE9.json')
            require(stored.read_bytes() == canonical,
                    'DEGREE9.json differs from the reconstructed polynomial and separator')
            print('DEGREE9.json: all 164 terms, direct expansion, pairing 1 and 368 lower relations passed')
    return len(fiber), len(full), lower_dim, len(full) - lower_dim


def verify_ideal(export=False):
    cases = [
        ([(2, 2, 1, 0), (2, 1, 1, 1), (1, 1, 2, 1), (0, 3, 1, 1)], (62, 17, 16, 1)),
        ([(2, 1, 2, 1), (1, 1, 3, 1), (2, 1, 1, 2), (0, 4, 1, 1)], (171, 36, 35, 1)),
        ([(3, 1, 1, 2), (2, 3, 0, 2), (3, 2, 2, 0), (2, 0, 1, 4)], (116, 8, 7, 1)),
        ([(4, 2, 1, 1), (2, 3, 2, 1), (1, 0, 4, 3), (4, 0, 2, 2)], (368, 143, 142, 1)),
        ([(3, 2, 2, 2), (3, 3, 0, 3), (4, 3, 2, 0), (2, 0, 2, 5)], (781, 86, 85, 1)),
    ]
    for histograms, expected in (cases[-1:] if export else cases):
        result = sunlet_degrees(histograms, export)
        degree = sum(histograms[0])
        require(result == expected, f'K3P degree {degree}')
        if not export:
            print(f'K3P 4-sunlet d={degree}: (monomials, kernel, lower, new) = {result}', flush=True)


def negative_controls(first):
    left, right = [tripod(seed, lengths, True, True)
                   for seed, lengths in ((41, [2, 5, 9]), (42, [7, 3, 8]))]
    broken = [Jet(jet.value, jet.gradient, jet.speed, [0] * 13) for jet in right]
    points = [[Fraction(1, 4), Fraction(3, 4)], [Fraction(3, 4), Fraction(1, 4)]]
    midpoint = [sum(pair) / 2 for pair in paired(*points)]
    weight = Fraction(3, 4)
    require(all(weight * left_mass + (1 - weight) * right_mass
                == (2 * weight - 1) * left_mass + 2 * (1 - weight) * center
                for left_mass, right_mass, center in paired(*points, midpoint)), 'midpoint identity')
    point_charts = [[Jet(mass.numerator * pow(mass.denominator, -1, PRIME), [], 0, [])
                     for mass in point] for point in points]
    for components, dimension, observations, reason in (
            (point_charts, 0, 2, 'failed ranks [2, 2, 2]'),
            ([first, first], 63, 256, 'failed ranks [64, 127, 127]'),
            ([left, broken], 13, 64, 'failed ranks [28, 41, 28]'),
            ([left, right[:-1]], 13, 64, 'observation count')):
        try:
            certify('control', components, dimension, observations, False)
        except ArithmeticError as failure:
            require(reason in str(failure), 'unexpected rejection: ' + str(failure))
        else:
            raise ArithmeticError('accepted bad certificate')
    print('Rejected d=0 despite ranks 2,2,2, duplicate GM, missing Hessian, and truncated tensor')


def main():
    if sys.argv[1:] == ['--export-nine']:
        verify_ideal(True)
        return
    require(len(sys.argv) == 1, 'usage: python3 verify.py [--export-nine]')
    require(all(PRIME % divisor for divisor in range(2, isqrt(PRIME) + 1)), 'nonprime')
    check_gamma_jet()
    first = gm_quartet((0, 1, 2, 3), 1)
    for order in ((0, 1, 2, 3), (0, 2, 1, 3)):
        certify(f'GM quartet 0123/{order}', [first, gm_quartet(order, 2)], 63, 256)
    negative_controls(first)
    for split in (3, 5):
        tropical_k3p(split)
    verify_all_pairs()
    interior_gamma()
    shared_tripod()
    check_moments()
    gm_triangle()
    gm_sunlet()
    verify_ideal()
    print('All certificates passed.')


if __name__ == '__main__':
    main()
