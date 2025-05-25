from abc import abstractmethod
import math


class MatchFunction:
    @abstractmethod
    def calculate_match(self, distance_1: float, distance_2: float, distance_diff: float) -> float:
        pass


class LinearMatchFunction(MatchFunction):
    def calculate_match(self, distance_1: float, distance_2: float, distance_diff: float) -> float:
        return (distance_diff - abs(distance_1 - distance_2)) / distance_diff


class QuadraticMatchFunction(MatchFunction):
    def calculate_match(self, distance_1: float, distance_2: float, distance_diff: float) -> float:
        expression = math.pow((abs(distance_1 - distance_2) - distance_diff), 2)
        correction_factor = math.pow(1.0 / distance_diff, 2)
        return correction_factor * expression


class ExponentialMatchFunction(MatchFunction):
    def calculate_match(self, distance_1: float, distance_2: float, distance_diff: float) -> float:
        gradient = 0.4
        zeros_component = math.exp(-1 * gradient * distance_diff)
        distance_component = math.exp(-1 * gradient * abs(distance_1 - distance_2))
        return (distance_component - zeros_component) / (1 - zeros_component)
